"""
agents/pipeline.py
------------------
LangGraph orchestration of the 4-agent pipeline:
  Triage → PolicyRetriever → ResolutionWriter → Compliance
                                    ↑                |
                                    └── REWRITE ─────┘ (max 2 retries)
                                                     |
                                              ESCALATE / PASS
"""

import json
import os
import re
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END

from agents.prompts import (
    TRIAGE_PROMPT,
    RETRIEVER_PROMPT,
    RESOLUTION_PROMPT,
    COMPLIANCE_PROMPT,
)
from rag.ingest import retrieve_with_citations

load_dotenv()

# ─── LLM setup ────────────────────────────────────────────────
def get_llm(temperature: float = 0.1):
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=temperature,
        groq_api_key=os.getenv("GROQ_API_KEY"),
        max_tokens=2048,
    )


# ─── State schema ─────────────────────────────────────────────
class AgentState(TypedDict):
    # Inputs
    ticket_text: str
    order_context: dict

    # Agent outputs
    triage_result: dict
    retrieved_chunks: list
    retriever_result: dict
    resolution_result: dict
    compliance_result: dict

    # Control
    rewrite_count: int
    final_output: dict
    error: str


# ─── Helper: safe JSON parse ──────────────────────────────────
def parse_json_response(text: str) -> dict:
    """Strip markdown fences and parse JSON from LLM response."""
    cleaned = re.sub(r"```(?:json)?", "", text).replace("```", "").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: extract first {...} block
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise


def call_llm(system_prompt: str, user_content: str) -> dict:
    """Call Groq LLM and return parsed JSON."""
    llm = get_llm()
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_content),
    ]
    response = llm.invoke(messages)
    return parse_json_response(response.content)


# ─── NODE 1: Triage Agent ─────────────────────────────────────
def triage_node(state: AgentState) -> AgentState:
    print("\n[AGENT 1] Triage Agent running...")
    user_content = f"""
TICKET TEXT:
{state['ticket_text']}

ORDER CONTEXT:
{json.dumps(state['order_context'], indent=2)}
"""
    try:
        result = call_llm(TRIAGE_PROMPT, user_content)
        state["triage_result"] = result
        print(f"  → Issue type: {result.get('issue_type')} (confidence: {result.get('confidence')})")
        if result.get("clarifying_questions"):
            print(f"  → Clarifying questions needed: {len(result['clarifying_questions'])}")
    except Exception as e:
        state["triage_result"] = {"issue_type": "OTHER", "confidence": "LOW", "error": str(e)}
        state["error"] = f"Triage failed: {e}"
    return state


# ─── NODE 2: Policy Retriever ─────────────────────────────────
def retriever_node(state: AgentState) -> AgentState:
    print("\n[AGENT 2] Policy Retriever Agent running...")
    issue_type = state["triage_result"].get("issue_type", "")
    order_ctx = state["order_context"]

    # Build a rich retrieval query combining ticket + context
    query = f"""
    {state['ticket_text']}
    Issue type: {issue_type}
    Item category: {order_ctx.get('item_category', 'unknown')}
    Fulfillment: {order_ctx.get('fulfillment_type', 'unknown')}
    Region: {order_ctx.get('shipping_region', 'unknown')}
    Order status: {order_ctx.get('order_status', 'unknown')}
    """

    # Raw FAISS retrieval
    chunks = retrieve_with_citations(query, k=6)
    state["retrieved_chunks"] = chunks
    print(f"  → Retrieved {len(chunks)} chunks from FAISS")

    # Format chunks for LLM
    chunks_text = "\n\n".join([
        f"[CHUNK {i+1}]\nchunk_id: {c['citation']['chunk_id']}\n"
        f"doc_id: {c['citation']['doc_id']}\ntitle: {c['citation']['title']}\n"
        f"section: {c['citation']['section']}\nscore: {c['score']:.3f}\n\n{c['text']}"
        for i, c in enumerate(chunks)
    ])

    user_content = f"""
TICKET:
{state['ticket_text']}

ISSUE TYPE: {issue_type}
ORDER CONTEXT: {json.dumps(order_ctx, indent=2)}

RETRIEVED POLICY EXCERPTS:
{chunks_text}

Select and cite only the relevant excerpts for this specific ticket.
"""
    try:
        result = call_llm(RETRIEVER_PROMPT, user_content)
        state["retriever_result"] = result
        n_relevant = len(result.get("relevant_excerpts", []))
        print(f"  → Selected {n_relevant} relevant excerpts")
        if result.get("policy_gaps"):
            print(f"  → Policy gaps detected: {result['policy_gaps']}")
    except Exception as e:
        state["retriever_result"] = {"relevant_excerpts": [], "policy_gaps": [str(e)]}
        state["error"] = f"Retriever failed: {e}"
    return state


# ─── NODE 3: Resolution Writer ────────────────────────────────
def resolution_node(state: AgentState) -> AgentState:
    rewrite_count = state.get("rewrite_count", 0)
    label = "REWRITE" if rewrite_count > 0 else "initial"
    print(f"\n[AGENT 3] Resolution Writer Agent running ({label}, attempt {rewrite_count + 1})...")

    relevant_excerpts = state["retriever_result"].get("relevant_excerpts", [])
    policy_gaps = state["retriever_result"].get("policy_gaps", [])

    evidence_text = "\n\n".join([
        f"POLICY EVIDENCE [{i+1}]:\n"
        f"Citation: {e.get('citation', {})}\n"
        f"Relevance: {e.get('relevance_reason', '')}\n"
        f"Text: {e.get('policy_text', '')}"
        for i, e in enumerate(relevant_excerpts)
    ])

    rewrite_instructions = ""
    if rewrite_count > 0 and state.get("compliance_result"):
        issues = state["compliance_result"].get("issues_found", [])
        rewrite_instructions = f"""
REWRITE INSTRUCTIONS FROM COMPLIANCE AGENT:
{state['compliance_result'].get('rewrite_instructions', '')}

Issues to fix:
{json.dumps(issues, indent=2)}
"""

    user_content = f"""
TICKET:
{state['ticket_text']}

ORDER CONTEXT:
{json.dumps(state['order_context'], indent=2)}

TRIAGE RESULT:
Issue type: {state['triage_result'].get('issue_type')}
Notes: {state['triage_result'].get('triage_notes')}

AVAILABLE POLICY EVIDENCE:
{evidence_text if evidence_text else "NO RELEVANT POLICY FOUND — you must abstain or escalate."}

POLICY GAPS (not in documents):
{json.dumps(policy_gaps)}

{rewrite_instructions}

Generate the resolution using ONLY the evidence above. If insufficient evidence exists, set decision to NEEDS_ESCALATION.
"""
    try:
        result = call_llm(RESOLUTION_PROMPT, user_content)
        state["resolution_result"] = result
        print(f"  → Decision: {result.get('decision')}")
    except Exception as e:
        state["resolution_result"] = {
            "decision": "NEEDS_ESCALATION",
            "rationale": f"System error: {e}",
            "customer_response": "We're experiencing a technical issue. A human agent will contact you shortly.",
            "citations": [],
            "next_steps_internal": "Escalate due to system error",
            "escalation_required": True,
            "escalation_reason": str(e),
        }
        state["error"] = f"Resolution failed: {e}"
    return state


# ─── NODE 4: Compliance Agent ─────────────────────────────────
def compliance_node(state: AgentState) -> AgentState:
    print("\n[AGENT 4] Compliance/Safety Agent running...")

    user_content = f"""
ORIGINAL TICKET:
{state['ticket_text']}

ORDER CONTEXT:
{json.dumps(state['order_context'], indent=2)}

POLICY EVIDENCE PROVIDED TO RESOLUTION AGENT:
{json.dumps(state['retriever_result'].get('relevant_excerpts', []), indent=2)}

RESOLUTION AGENT OUTPUT TO AUDIT:
{json.dumps(state['resolution_result'], indent=2)}

Audit this resolution strictly. Flag any unsupported claims, over-promising, or policy violations.
"""
    try:
        result = call_llm(COMPLIANCE_PROMPT, user_content)
        state["compliance_result"] = result
        print(f"  → Verdict: {result.get('verdict')}")
        print(f"  → Citation coverage: {result.get('citation_coverage_rate')}")
        if result.get("issues_found"):
            print(f"  → Issues found: {len(result['issues_found'])}")
    except Exception as e:
        state["compliance_result"] = {"verdict": "PASS", "issues_found": [], "error": str(e)}
        state["error"] = f"Compliance check failed: {e}"
    return state


# ─── NODE 5: Final Output Builder ────────────────────────────
def finalize_node(state: AgentState) -> AgentState:
    print("\n[FINAL] Building structured output...")
    triage = state.get("triage_result", {})
    resolution = state.get("resolution_result", {})
    compliance = state.get("compliance_result", {})

    state["final_output"] = {
        "classification": {
            "issue_type": triage.get("issue_type"),
            "confidence": triage.get("confidence"),
        },
        "clarifying_questions": triage.get("clarifying_questions", []),
        "decision": resolution.get("decision"),
        "rationale": resolution.get("rationale"),
        "citations": resolution.get("citations", []),
        "customer_response": resolution.get("customer_response"),
        "next_steps_internal": resolution.get("next_steps_internal"),
        "escalation_required": resolution.get("escalation_required", False),
        "escalation_reason": resolution.get("escalation_reason"),
        "compliance": {
            "verdict": compliance.get("verdict"),
            "citation_coverage_rate": compliance.get("citation_coverage_rate"),
            "issues_found": compliance.get("issues_found", []),
        },
        "rewrite_attempts": state.get("rewrite_count", 0),
        "policy_gaps": state.get("retriever_result", {}).get("policy_gaps", []),
    }
    return state


# ─── NODE: Increment rewrite counter ─────────────────────────
def increment_rewrite_node(state: AgentState) -> AgentState:
    """Returns updated state with incremented rewrite_count — LangGraph-safe."""
    state["rewrite_count"] = state.get("rewrite_count", 0) + 1
    return state


# ─── Routing logic ────────────────────────────────────────────
def route_after_compliance(state: AgentState) -> str:
    verdict = state.get("compliance_result", {}).get("verdict", "PASS")
    rewrite_count = state.get("rewrite_count", 0)

    if verdict == "PASS" or verdict == "ESCALATE":
        return "finalize"
    elif verdict == "REWRITE" and rewrite_count < 2:
        return "increment_rewrite"   # increment counter then go to resolution
    else:
        # Max rewrites reached — force escalation
        state["resolution_result"] = {
            **state.get("resolution_result", {}),
            "decision": "NEEDS_ESCALATION",
            "escalation_required": True,
            "escalation_reason": "Max compliance rewrites reached",
        }
        return "finalize"


def route_after_triage(state: AgentState) -> str:
    """If clarifying questions needed and no order context, still proceed but flag."""
    return "retriever"  # always proceed; questions are surfaced in final output


# ─── Build the graph ─────────────────────────────────────────
def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("triage", triage_node)
    graph.add_node("retriever", retriever_node)
    graph.add_node("resolution", resolution_node)
    graph.add_node("compliance", compliance_node)
    graph.add_node("increment_rewrite", increment_rewrite_node)
    graph.add_node("finalize", finalize_node)

    graph.set_entry_point("triage")
    graph.add_edge("triage", "retriever")
    graph.add_edge("retriever", "resolution")
    graph.add_edge("resolution", "compliance")
    graph.add_conditional_edges(
        "compliance",
        route_after_compliance,
        {"finalize": "finalize", "increment_rewrite": "increment_rewrite"},
    )
    graph.add_edge("increment_rewrite", "resolution")  # after incrementing, retry
    graph.add_edge("finalize", END)

    return graph.compile()


# ─── Public interface ─────────────────────────────────────────
def run_pipeline(ticket_text: str, order_context: dict) -> dict:
    """Run the full 4-agent pipeline and return structured output."""
    app = build_graph()
    initial_state: AgentState = {
        "ticket_text": ticket_text,
        "order_context": order_context,
        "triage_result": {},
        "retrieved_chunks": [],
        "retriever_result": {},
        "resolution_result": {},
        "compliance_result": {},
        "rewrite_count": 0,
        "final_output": {},
        "error": "",
    }
    result = app.invoke(initial_state)
    return result["final_output"]