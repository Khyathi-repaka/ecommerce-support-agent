"""
generate_writeup.py — Creates the 1-page write-up PDF for the assessment submission.
"""

from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

OUTPUT = "/mnt/user-data/outputs/ShopEase_Agent_Writeup.pdf"


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=letter,
        leftMargin=0.65*inch,
        rightMargin=0.65*inch,
        topMargin=0.55*inch,
        bottomMargin=0.55*inch,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "Title", parent=styles["Normal"],
        fontSize=15, fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a1a2e"),
        spaceAfter=2, alignment=TA_LEFT,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", parent=styles["Normal"],
        fontSize=9, fontName="Helvetica",
        textColor=colors.HexColor("#555555"),
        spaceAfter=6,
    )
    section_style = ParagraphStyle(
        "Section", parent=styles["Normal"],
        fontSize=9, fontName="Helvetica-Bold",
        textColor=colors.HexColor("#4a0072"),
        spaceBefore=7, spaceAfter=2,
        borderPad=0,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"],
        fontSize=8.2, fontName="Helvetica",
        leading=11.5, spaceAfter=3,
        textColor=colors.HexColor("#222222"),
        alignment=TA_JUSTIFY,
    )
    bullet_style = ParagraphStyle(
        "Bullet", parent=body_style,
        leftIndent=12, bulletIndent=0,
        spaceAfter=1.5,
    )
    code_style = ParagraphStyle(
        "Code", parent=styles["Normal"],
        fontSize=7.5, fontName="Courier",
        textColor=colors.HexColor("#2d2d2d"),
        backColor=colors.HexColor("#f4f4f4"),
        leftIndent=8, rightIndent=8,
        borderPad=3, spaceAfter=3,
    )

    def hr():
        return HRFlowable(width="100%", thickness=0.5,
                          color=colors.HexColor("#cccccc"), spaceAfter=4, spaceBefore=2)

    def section(text):
        return Paragraph(f"&#9632; {text}", section_style)

    def body(text):
        return Paragraph(text, body_style)

    def bullet(text):
        return Paragraph(f"&bull;&nbsp; {text}", bullet_style)

    def sp(h=4):
        return Spacer(1, h)

    story = []

    # ── Header ──────────────────────────────────────────────────────────
    story.append(Paragraph("ShopEase E-commerce Support Resolution Agent", title_style))
    story.append(Paragraph(
        "AI/ML Engineer Intern Assessment &mdash; Assessment 2 &nbsp;|&nbsp; "
        "Purple Merit Technologies &nbsp;|&nbsp; March 2026",
        subtitle_style
    ))
    story.append(hr())

    # ── Architecture Overview ────────────────────────────────────────────
    story.append(section("Architecture Overview"))
    story.append(body(
        "The system is a <b>4-agent LangGraph pipeline</b> backed by a FAISS retrieval-augmented generation "
        "(RAG) engine. Each incoming support ticket flows through a fixed sequence of agents, with a compliance "
        "rewrite loop (max 2 iterations) before the final response is surfaced."
    ))

    # Architecture table (agent pipeline)
    agent_data = [
        ["Agent", "Role", "Output"],
        ["1. Triage", "Classifies issue type (REFUND/RETURN/SHIPPING/etc.),\ndetects missing order fields,\ngenerates clarifying questions (max 3)", "JSON: issue_type, confidence,\nclarifying_questions"],
        ["2. Policy\nRetriever", "Runs FAISS similarity search (top-k=6),\nfilters to relevant excerpts,\nformats citations (doc_id + chunk_id)", "JSON: relevant_excerpts[]\nwith citation metadata"],
        ["3. Resolution\nWriter", "Drafts customer-ready response using\nONLY retrieved evidence. Sets decision:\nAPPROVE / DENY / PARTIAL / NEEDS_ESCALATION", "JSON: decision, rationale,\ncustomer_response, citations[]"],
        ["4. Compliance\n/ Safety", "Audits for unsupported claims, missing\ncitations, over-promising, policy violations.\nForces REWRITE or ESCALATE if issues found.", "JSON: verdict (PASS/REWRITE/\nESCALATE), issues_found[]"],
    ]
    t = Table(agent_data, colWidths=[1.1*inch, 2.8*inch, 2.3*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4a0072")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#faf5ff"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#cccccc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(sp(5))

    # ── Chunking / Retrieval ─────────────────────────────────────────────
    story.append(section("RAG Pipeline: Chunking &amp; Retrieval Choices"))

    left_col = [
        Paragraph("<b>Chunking Strategy</b>", ParagraphStyle("cb", parent=body_style, fontName="Helvetica-Bold", spaceAfter=2)),
        bullet("<b>Chunk size: 600 chars, overlap: 100 chars.</b> Policy clauses average 150–300 words; 600 chars captures a full numbered clause without crossing into an unrelated section."),
        bullet("<b>Splitter:</b> RecursiveCharacterTextSplitter with separators ordered from structural (\\n---\\n, \\n\\n) to fine-grained (sentence, word), keeping clauses intact."),
        bullet("<b>Tradeoff:</b> Larger chunks (800+) reduced precision — the retriever would surface entire sections when only one sub-clause was relevant. Smaller chunks (300) broke policy rules mid-condition."),
    ]
    right_col = [
        Paragraph("<b>Retrieval Configuration</b>", ParagraphStyle("rb", parent=body_style, fontName="Helvetica-Bold", spaceAfter=2)),
        bullet("<b>Embeddings:</b> all-MiniLM-L6-v2 (384-dim) with L2 normalization for cosine similarity — same model used in MedAI project, proven on domain-specific retrieval."),
        bullet("<b>Vector store:</b> FAISS IndexFlatIP (inner product on normalized vectors = cosine similarity). Simple and fast for a corpus of ~120 chunks."),
        bullet("<b>top-k = 6:</b> Provides enough evidence for multi-policy tickets (e.g., marketplace + regional conflict) while staying within LLM context limits."),
    ]

    two_col = Table([[left_col, right_col]], colWidths=[3.15*inch, 3.15*inch])
    two_col.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(two_col)
    story.append(sp(4))

    # ── Prompts / Agent Roles ────────────────────────────────────────────
    story.append(section("Prompt Design &amp; Anti-Hallucination Controls"))
    story.append(body(
        "Each agent has a strict system prompt. The <b>Resolution Writer</b> prompt contains: "
        "<i>&quot;Every claim you make about policy MUST be backed by a citation from the provided evidence. "
        "Do NOT invent, extrapolate, or assume any policy not present in the evidence.&quot;</i> "
        "The <b>Compliance Agent</b> prompt enumerates 7 violation types "
        "(UNSUPPORTED_CLAIM, MISSING_CITATION, OVER_PROMISING, POLICY_VIOLATION, SENSITIVE_DATA, "
        "WRONG_DECISION, HALLUCINATED_POLICY) and forces a REWRITE or ESCALATE verdict if any are found. "
        "The pipeline loops back to the Resolution Writer up to 2 times with specific fix instructions before "
        "hard-escalating. This creates a <b>self-correcting citation loop</b> as the primary anti-hallucination mechanism."
    ))
    story.append(sp(2))

    # ── Data Sources ─────────────────────────────────────────────────────
    story.append(section("Data Sources (Synthetic Policy Corpus)"))
    story.append(body(
        "Six synthetic policy documents were authored to mirror real e-commerce policy structure, "
        "totalling ~25,000 words across 6 files:"
    ))

    src_data = [
        ["File", "Coverage", "Word Count"],
        ["returns_and_refunds.txt", "Return windows, non-returnable items, damaged goods, refund timelines", "~4,500"],
        ["cancellations.txt", "Cancellation window, marketplace orders, subscriptions, digital goods", "~2,800"],
        ["shipping_and_delivery.txt", "Shipping methods, regional rules (CONUS/AK/HI/APO), lost packages, stolen packages", "~4,200"],
        ["promotions_and_coupons.txt", "Code stacking, price match, flash sales, Prime discounts, fraud", "~3,600"],
        ["disputes_and_items.txt", "Damaged/incorrect/missing items, chargebacks, CA/regional rules, escalation path", "~4,800"],
        ["marketplace_policy.txt", "FBS vs FBSeller, Buyer Protection limits, seller restocking fees, counterfeit", "~3,100"],
    ]
    st = Table(src_data, colWidths=[1.8*inch, 3.5*inch, 0.9*inch])
    st.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4a0072")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#faf5ff"), colors.white]),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#cccccc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("FONTNAME", (0, 1), (0, -1), "Courier"),
    ]))
    story.append(st)
    story.append(sp(4))

    # ── Evaluation Summary ───────────────────────────────────────────────
    story.append(section("Evaluation Summary (20 Test Cases)"))

    eval_col1 = [
        Paragraph("<b>Test set composition:</b>", ParagraphStyle("ecb", parent=body_style, fontName="Helvetica-Bold", spaceAfter=2)),
        bullet("8 standard cases (return, cancel, shipping, refund)"),
        bullet("6 exception-heavy (perishables, hygiene, Final Sale, digital, late returns)"),
        bullet("3 conflict cases (marketplace vs standard, CA law, Prime stacking)"),
        bullet("3 not-in-policy (exchanges, delivery scheduling, goodwill comp)"),
        sp(3),
        Paragraph("<b>Key failure modes identified:</b>", ParagraphStyle("kfm", parent=body_style, fontName="Helvetica-Bold", spaceAfter=2)),
        bullet("Perishable edge cases: LLM sometimes conflates Section 3.2 (discretionary) with guaranteed refund — compliance agent catches and rewrites."),
        bullet("Marketplace conflict: without explicit region+seller context, retriever may surface only one policy side. Fixed by enriching the retrieval query with all order context fields."),
        bullet("Not-in-policy abstention: model occasionally tries to extrapolate (e.g., inferring exchanges exist from return policy). Compliance agent flags as HALLUCINATED_POLICY."),
    ]
    eval_col2 = [
        Paragraph("<b>Expected metrics (post-run):</b>", ParagraphStyle("emb", parent=body_style, fontName="Helvetica-Bold", spaceAfter=2)),
        Paragraph("""
<para>
<font size="7.5">
<b>Citation coverage rate</b><br/>
Target: &gt;90% &mdash; every non-NIP response should cite at least one policy chunk.<br/><br/>
<b>Unsupported claim rate</b><br/>
Target: &lt;0.3 per response &mdash; compliance rewrite loop reduces this significantly.<br/><br/>
<b>Decision accuracy</b><br/>
Target: &gt;80% &mdash; manual rubric: NEEDS_ESCALATION == NEEDS_MORE_INFO (equivalent).<br/><br/>
<b>Correct escalation rate (conflict + NIP)</b><br/>
Target: &gt;85% &mdash; these 6 cases should always surface escalation_required=True.<br/><br/>
<b>Compliance PASS rate</b><br/>
Target: &gt;75% &mdash; some cases may require 1 rewrite cycle before passing.
</font>
</para>
""", body_style),
    ]

    eval_table = Table([[eval_col1, eval_col2]], colWidths=[3.3*inch, 3.0*inch])
    eval_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(eval_table)
    story.append(sp(4))

    # ── Next Improvements ────────────────────────────────────────────────
    story.append(section("What I Would Improve Next"))
    imp_cols = [
        [bullet("<b>Metadata filtering:</b> Add doc-level metadata tags (category: perishable, region: CA) to FAISS and use filtered retrieval — prevents irrelevant policy chunks from diluting results."),
         bullet("<b>Hybrid search:</b> Combine dense (FAISS) + sparse (BM25) retrieval via a reciprocal rank fusion layer, improving recall on exact policy terms like 'Song-Beverly' or 'Buyer Protection'.")],
        [bullet("<b>Structured policy graph:</b> Model policy as a decision tree (NetworkX) for deterministic eligibility checks, using LLM only for customer-facing language generation."),
         bullet("<b>Human-in-the-loop:</b> Add a low-confidence threshold; when compliance verdict is ESCALATE after 2 rewrites, route to a queue dashboard rather than sending a customer-facing response.")]
    ]
    imp_table = Table([imp_cols[0][:1] + imp_cols[1][:1], imp_cols[0][1:] + imp_cols[1][1:]], colWidths=[3.15*inch, 3.15*inch])
    imp_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(imp_table)

    story.append(hr())
    story.append(Paragraph(
        "<font size='7' color='#888888'>Stack: Python &bull; LangGraph &bull; LangChain &bull; "
        "Groq LLaMA 3.3 70B &bull; FAISS &bull; all-MiniLM-L6-v2 &bull; Streamlit &nbsp;|&nbsp; "
        "Corpus: 6 synthetic policy docs, ~25,000 words &nbsp;|&nbsp; "
        "Evaluation: 20 test cases (8 standard, 6 exception, 3 conflict, 3 NIP)</font>",
        ParagraphStyle("footer", parent=styles["Normal"], alignment=TA_CENTER)
    ))

    doc.build(story)
    print(f"Write-up PDF saved to: {OUTPUT}")


if __name__ == "__main__":
    build_pdf()
