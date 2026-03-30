# ShopEase E-commerce Support Resolution Agent

**Purple Merit Technologies — AI/ML Engineer Intern Assessment 2**

A 4-agent LangGraph pipeline that resolves e-commerce support tickets using policy-grounded RAG. Every policy claim is citation-backed and audited by a Compliance/Safety agent before the response is finalized.

---

## Architecture

```
Ticket + Order Context
        │
        ▼
┌─────────────────┐
│  Triage Agent   │ ← Classifies issue, detects missing fields, asks clarifying Qs
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ Policy Retriever    │ ← FAISS top-6 search → selects relevant excerpts + citations
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Resolution Writer  │ ← Drafts response using ONLY retrieved evidence
└────────┬────────────┘
         │
         ▼
┌─────────────────────────┐      REWRITE (max 2x)
│  Compliance/Safety      │ ────────────────────────► Resolution Writer
│  Agent                  │
└────────┬────────────────┘
         │ PASS / ESCALATE
         ▼
  Structured Final Output
```

**Stack:** Python · LangGraph · LangChain · Groq LLaMA 3.3 70B · FAISS · all-MiniLM-L6-v2 · Streamlit

---

## Setup

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd ecommerce-support-agent
pip install -r requirements.txt
```

### 2. Configure API key

```bash
cp .env.example .env
# Edit .env and add your Groq API key:
# GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at: https://console.groq.com

### 3. Build the FAISS index

```bash
python rag/ingest.py
```

This ingests 6 policy documents → chunks (600 chars, 100 overlap) → embeds with all-MiniLM-L6-v2 → saves FAISS index to `data/faiss_index/`.

Expected output:
```
=== ShopEase Policy Ingestion Pipeline ===
Step 1: Loading policy documents...
  Loaded: cancellations.txt (3421 chars)
  Loaded: disputes_and_items.txt (5823 chars)
  ...
Step 2: Chunking (600 chars, 100 overlap)...
  Total chunks: ~118
Step 3: Building FAISS index...
Step 4: Saving index...
✓ Ingestion complete!
```

---

## Running the Agent

### CLI — single ticket

```bash
# Run default demo ticket (perishable damaged item)
python main.py

# Run a specific test case by ID
python main.py --case STD-01
python main.py --case EXC-01
python main.py --case CON-02
python main.py --case NIP-03

# Run a custom ticket
python main.py \
  --ticket "I want to return my earrings, I tried them on." \
  --ctx '{"order_date":"2026-03-20","delivery_date":"2026-03-24","item_category":"hygiene_jewelry","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered"}'

# Output raw JSON
python main.py --case EXC-02 --json
```

### Streamlit demo UI

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`. Includes 5 sample tickets (including conflict and NIP edge cases).

### Evaluation — run all 20 test cases

```bash
python evaluation/run_eval.py

# Filter by category
python evaluation/run_eval.py --category exception
python evaluation/run_eval.py --category not_in_policy

# Limit cases (useful for quick smoke test)
python evaluation/run_eval.py --max 5
```

Results saved to `evaluation/results/eval_results_<timestamp>.json` and `eval_report_<timestamp>.txt`.

---

## Project Structure

```
ecommerce-support-agent/
├── data/
│   ├── policies/               # 6 synthetic policy documents (~25,000 words)
│   │   ├── returns_and_refunds.txt
│   │   ├── cancellations.txt
│   │   ├── shipping_and_delivery.txt
│   │   ├── promotions_and_coupons.txt
│   │   ├── disputes_and_items.txt
│   │   └── marketplace_policy.txt
│   └── faiss_index/            # Built by rag/ingest.py (git-ignored)
├── rag/
│   └── ingest.py               # Ingestion → chunking → FAISS pipeline
├── agents/
│   ├── prompts.py              # System prompts for all 4 agents
│   └── pipeline.py             # LangGraph orchestration + routing
├── evaluation/
│   ├── test_cases.py           # 20 test cases with expected decisions
│   └── run_eval.py             # Evaluation runner + metrics report
├── app.py                      # Streamlit demo
├── main.py                     # CLI entry point
├── generate_writeup.py         # Generates write-up PDF
├── requirements.txt
└── .env.example
```

---

## Output Format

Every ticket produces:

```json
{
  "classification": { "issue_type": "DAMAGED_ITEM", "confidence": "HIGH" },
  "clarifying_questions": [],
  "decision": "PARTIAL",
  "rationale": "Perishable items that arrive damaged may receive store credit or partial refund at ShopEase's discretion...",
  "citations": [
    {
      "claim": "Perishable damaged items reported within 48 hours may receive store credit or partial refund",
      "source": "ShopEase Internal Policy Document v3.2",
      "section": "Returns and Refunds",
      "chunk_id": "returns_and_refunds.txt::chunk_4"
    }
  ],
  "customer_response": "Thank you for reaching out. We're sorry your cookies arrived melted...",
  "next_steps_internal": "Request photo evidence within 48 hours; escalate to manager for refund approval",
  "escalation_required": false,
  "escalation_reason": null,
  "compliance": {
    "verdict": "PASS",
    "citation_coverage_rate": "100%",
    "issues_found": []
  },
  "rewrite_attempts": 0,
  "policy_gaps": []
}
```

---

## Evaluation Test Set (20 Cases)

| Category | Count | Examples |
|---|---|---|
| Standard | 8 | Change-of-mind return, cancellation within window, wrong item, lost package |
| Exception-heavy | 6 | Melted perishables, opened earrings, Final Sale defective, digital refund, late return |
| Conflict | 3 | Marketplace vs. standard return window, CA Song-Beverly Act, Prime stacking |
| Not-in-policy | 3 | Item exchanges, delivery scheduling, goodwill compensation |

### Evaluation Metrics

| Metric | Definition |
|---|---|
| **Citation coverage rate** | % of responses with ≥1 citation in citations[] |
| **Decision accuracy** | % matching expected_decision (NEEDS_ESCALATION ≡ NEEDS_MORE_INFO) |
| **Escalation accuracy** | % of conflict + NIP cases where escalation_required=True |
| **Compliance pass rate** | % of responses where compliance verdict = PASS |
| **Unsupported claim rate** | Avg UNSUPPORTED_CLAIM / MISSING_CITATION issues per response (from compliance agent) |

---

## RAG Design Decisions

### Chunking
- **Size: 600 chars, overlap: 100 chars** — captures full policy clauses (avg 150–300 words) without crossing section boundaries
- **Splitter:** `RecursiveCharacterTextSplitter` with separator priority: `\n---\n` → `\n\n` → `\n` → `. ` → ` `
- **Why not smaller?** 300-char chunks broke policy conditions mid-sentence, causing the retriever to surface incomplete rules

### Retrieval
- **top-k = 6** — enough for multi-policy tickets (marketplace + region) while fitting LLM context
- **Cosine similarity** via L2-normalized FAISS IndexFlatIP
- **Query enrichment:** retrieval query includes issue_type + item_category + fulfillment_type + region for better relevance

### Anti-Hallucination
1. Resolution Writer prompt explicitly forbids extrapolation beyond retrieved evidence
2. Compliance Agent audits 7 violation types and forces rewrite with specific fix instructions
3. Rewrite loop (max 2) before hard escalation
4. Policy gaps are explicitly surfaced in output (not silently ignored)

---

## Policy Documents (Data Sources)

All documents are synthetic, authored to cover the required policy categories:

| File | Covers | ~Words |
|---|---|---|
| returns_and_refunds.txt | Return windows, non-returnable items, damaged goods, refund timelines | 4,500 |
| cancellations.txt | Cancellation window, marketplace orders, digital goods | 2,800 |
| shipping_and_delivery.txt | Methods, regional rules, lost/stolen packages | 4,200 |
| promotions_and_coupons.txt | Code stacking, price match, Prime discounts, fraud | 3,600 |
| disputes_and_items.txt | Damaged/incorrect/missing items, chargebacks, CA law | 4,800 |
| marketplace_policy.txt | FBS vs FBSeller, Buyer Protection, counterfeit | 3,100 |
| **Total** | | **~23,000** |

*Note: Documents are synthetic (authored for this assessment). URLs/dates: internal policy documents, accessed March 2026.*

---

## Requirements

- Python 3.10+
- Groq API key (free tier: https://console.groq.com)
- ~500MB disk for sentence-transformers model download on first run
