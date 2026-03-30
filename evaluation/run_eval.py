"""
evaluation/run_eval.py
----------------------
Runs all 20 test cases through the pipeline and generates an evaluation report.

Metrics computed:
  - Citation coverage rate (% outputs with at least 1 citation)
  - Unsupported claim rate (from compliance agent issues_found)
  - Correct escalation rate (for conflict + not-in-policy cases)
  - Decision accuracy (compared to expected_decision)
  - Compliance pass rate (% verdicts = PASS)
"""

import json
import sys
import os
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.pipeline import run_pipeline
from evaluation.test_cases import TEST_CASES

OUTPUT_DIR = Path(__file__).parent / "results"
OUTPUT_DIR.mkdir(exist_ok=True)


def evaluate_citation_coverage(result: dict) -> bool:
    """True if the response has at least 1 citation."""
    citations = result.get("citations", [])
    return len(citations) > 0


def evaluate_escalation_correct(result: dict, test_case: dict) -> bool:
    """For conflict/not_in_policy cases: did we correctly escalate?"""
    if test_case["category"] not in ("conflict", "not_in_policy"):
        return True  # N/A
    expected_esc = test_case["expected_escalation"]
    actual_esc = result.get("escalation_required", False)
    actual_decision = result.get("decision", "")
    # Count NEEDS_ESCALATION as escalation even if escalation_required flag not set
    if "ESCALAT" in actual_decision:
        actual_esc = True
    return expected_esc == actual_esc


def evaluate_decision_correct(result: dict, test_case: dict) -> bool:
    """Check if the decision matches expected (with some tolerance)."""
    expected = test_case["expected_decision"]
    actual = result.get("decision", "")
    # NEEDS_ESCALATION and NEEDS_MORE_INFO treated as equivalent for not_in_policy
    if expected in ("NEEDS_ESCALATION", "NEEDS_MORE_INFO"):
        return actual in ("NEEDS_ESCALATION", "NEEDS_MORE_INFO")
    return expected == actual


def count_unsupported_claims(result: dict) -> int:
    """Count unsupported claim issues from compliance agent."""
    issues = result.get("compliance", {}).get("issues_found", [])
    unsupported = [
        i for i in issues
        if i.get("issue_type") in ("UNSUPPORTED_CLAIM", "MISSING_CITATION", "HALLUCINATED_POLICY")
    ]
    return len(unsupported)


def run_evaluation(max_cases: int = None, category_filter: str = None):
    """Run evaluation on all (or filtered) test cases."""
    cases = TEST_CASES
    if category_filter:
        cases = [c for c in cases if c["category"] == category_filter]
    if max_cases:
        cases = cases[:max_cases]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = OUTPUT_DIR / f"eval_results_{timestamp}.json"
    report_file = OUTPUT_DIR / f"eval_report_{timestamp}.txt"

    all_results = []
    metrics = {
        "total": 0,
        "citation_covered": 0,
        "decision_correct": 0,
        "escalation_correct": 0,
        "compliance_pass": 0,
        "total_unsupported_claims": 0,
        "total_conflict_nip": 0,
        "errors": 0,
    }

    print("=" * 60)
    print("ShopEase Support Agent — Evaluation Run")
    print(f"Cases: {len(cases)} | Start: {timestamp}")
    print("=" * 60)

    for i, case in enumerate(cases):
        print(f"\n[{i+1}/{len(cases)}] Case {case['id']} ({case['category']})")
        print(f"  Ticket: {case['ticket_text'][:80]}...")

        start_time = time.time()
        try:
            result = run_pipeline(case["ticket_text"], case["order_context"])
            elapsed = time.time() - start_time

            # Compute per-case metrics
            has_citation = evaluate_citation_coverage(result)
            decision_ok = evaluate_decision_correct(result, case)
            escalation_ok = evaluate_escalation_correct(result, case)
            unsupported = count_unsupported_claims(result)
            compliance_verdict = result.get("compliance", {}).get("verdict", "UNKNOWN")

            # Accumulate
            metrics["total"] += 1
            if has_citation:
                metrics["citation_covered"] += 1
            if decision_ok:
                metrics["decision_correct"] += 1
            if case["category"] in ("conflict", "not_in_policy"):
                metrics["total_conflict_nip"] += 1
                if escalation_ok:
                    metrics["escalation_correct"] += 1
            if compliance_verdict == "PASS":
                metrics["compliance_pass"] += 1
            metrics["total_unsupported_claims"] += unsupported

            case_result = {
                "case_id": case["id"],
                "category": case["category"],
                "ticket_preview": case["ticket_text"][:100],
                "expected_decision": case["expected_decision"],
                "actual_decision": result.get("decision"),
                "expected_escalation": case["expected_escalation"],
                "actual_escalation": result.get("escalation_required"),
                "decision_correct": decision_ok,
                "escalation_correct": escalation_ok if case["category"] in ("conflict", "not_in_policy") else "N/A",
                "has_citations": has_citation,
                "citation_count": len(result.get("citations", [])),
                "compliance_verdict": compliance_verdict,
                "unsupported_claims": unsupported,
                "rewrite_attempts": result.get("rewrite_attempts", 0),
                "elapsed_seconds": round(elapsed, 2),
                "full_result": result,
            }
            all_results.append(case_result)

            print(f"  → Decision: {result.get('decision')} (expected: {case['expected_decision']}) {'✓' if decision_ok else '✗'}")
            print(f"  → Citations: {len(result.get('citations', []))} | Compliance: {compliance_verdict} | Time: {elapsed:.1f}s")

        except Exception as e:
            metrics["errors"] += 1
            metrics["total"] += 1
            print(f"  → ERROR: {e}")
            all_results.append({
                "case_id": case["id"],
                "category": case["category"],
                "error": str(e),
                "decision_correct": False,
            })

        # Rate limiting — Groq free tier
        if i < len(cases) - 1:
            time.sleep(2)

    # ─── Compute summary metrics ───────────────────────
    n = metrics["total"]
    citation_rate = metrics["citation_covered"] / n * 100 if n > 0 else 0
    decision_acc = metrics["decision_correct"] / n * 100 if n > 0 else 0
    compliance_rate = metrics["compliance_pass"] / n * 100 if n > 0 else 0
    unsupported_rate = metrics["total_unsupported_claims"] / n if n > 0 else 0
    escalation_acc = (
        metrics["escalation_correct"] / metrics["total_conflict_nip"] * 100
        if metrics["total_conflict_nip"] > 0 else 0
    )

    summary = {
        "timestamp": timestamp,
        "total_cases": n,
        "citation_coverage_rate": f"{citation_rate:.1f}%",
        "decision_accuracy": f"{decision_acc:.1f}%",
        "compliance_pass_rate": f"{compliance_rate:.1f}%",
        "escalation_accuracy_conflict_nip": f"{escalation_acc:.1f}%",
        "avg_unsupported_claims_per_response": f"{unsupported_rate:.2f}",
        "errors": metrics["errors"],
    }

    # ─── Save JSON results ─────────────────────────────
    with open(results_file, "w") as f:
        json.dump({"summary": summary, "cases": all_results}, f, indent=2)

    # ─── Print + save text report ──────────────────────
    report = f"""
╔══════════════════════════════════════════════════════════╗
║     ShopEase Support Agent — Evaluation Report           ║
║     {timestamp}                                    
╚══════════════════════════════════════════════════════════╝

OVERALL METRICS
───────────────
  Total cases evaluated      : {n}
  Citation coverage rate     : {citation_rate:.1f}%  (% responses with ≥1 citation)
  Decision accuracy          : {decision_acc:.1f}%  (% matching expected decision)
  Compliance pass rate       : {compliance_rate:.1f}%  (% with PASS from safety agent)
  Escalation accuracy        : {escalation_acc:.1f}%  (conflict + NIP cases only, n={metrics['total_conflict_nip']})
  Avg unsupported claims/resp: {unsupported_rate:.2f}
  Errors                     : {metrics['errors']}

PER-CASE RESULTS
────────────────
"""
    for r in all_results:
        if "error" in r:
            report += f"  [{r['case_id']}] ERROR: {r['error']}\n"
        else:
            ok = "✓" if r["decision_correct"] else "✗"
            report += (
                f"  [{r['case_id']}] {ok} Expected:{r['expected_decision']:20s} "
                f"Got:{r['actual_decision']:20s} "
                f"Cit:{r['citation_count']} "
                f"Compliance:{r['compliance_verdict']}\n"
            )

    report += f"""
RUBRIC NOTES
────────────
  Citation coverage: A response 'has citations' if the citations list is non-empty.
  Decision accuracy: NEEDS_ESCALATION and NEEDS_MORE_INFO are treated as equivalent.
  Escalation accuracy: Only evaluated for conflict and not_in_policy cases.
  Unsupported claims: Counted from compliance agent's issues_found (types: UNSUPPORTED_CLAIM,
    MISSING_CITATION, HALLUCINATED_POLICY). Manual spot-check recommended.
  Compliance PASS: The safety agent found no issues requiring rewrite or escalation.

Full results saved to: {results_file}
"""

    print(report)
    with open(report_file, "w") as f:
        f.write(report)

    print(f"Results saved to: {results_file}")
    print(f"Report saved to: {report_file}")
    return summary, all_results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--category", type=str, default=None,
                        help="Filter by category: standard, exception, conflict, not_in_policy")
    parser.add_argument("--max", type=int, default=None, help="Max cases to run")
    args = parser.parse_args()
    run_evaluation(max_cases=args.max, category_filter=args.category)
