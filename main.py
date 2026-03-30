"""
main.py — CLI entry point for running single tickets through the pipeline.

Usage:
  python main.py                          # Run example ticket
  python main.py --case STD-01            # Run specific test case
  python main.py --ticket "..." --ctx '{}'  # Run custom ticket
"""

import json
import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from agents.pipeline import run_pipeline
from evaluation.test_cases import get_test_case_by_id


def print_result(result: dict):
    print("\n" + "=" * 65)
    print("SHOPEASE SUPPORT AGENT — RESOLUTION")
    print("=" * 65)

    cls = result.get("classification", {})
    print(f"\n📌 CLASSIFICATION")
    print(f"   Issue Type : {cls.get('issue_type')}")
    print(f"   Confidence : {cls.get('confidence')}")

    if result.get("clarifying_questions"):
        print(f"\n❓ CLARIFYING QUESTIONS NEEDED:")
        for q in result["clarifying_questions"]:
            print(f"   • {q}")

    print(f"\n⚖️  DECISION: {result.get('decision')}")
    print(f"\n📋 RATIONALE:")
    print(f"   {result.get('rationale', '—')}")

    print(f"\n💬 CUSTOMER RESPONSE:")
    print(f"   {result.get('customer_response', '—')}")

    citations = result.get("citations", [])
    print(f"\n📚 CITATIONS ({len(citations)}):")
    if citations:
        for c in citations:
            print(f"   • [{c.get('source')}] {c.get('section')} — {c.get('claim', '')[:70]}...")
    else:
        print("   ⚠️  No citations provided")

    print(f"\n🔧 INTERNAL NEXT STEPS:")
    print(f"   {result.get('next_steps_internal', '—')}")

    if result.get("escalation_required"):
        print(f"\n🚨 ESCALATION REQUIRED: {result.get('escalation_reason')}")

    if result.get("policy_gaps"):
        print(f"\n⚠️  POLICY GAPS (not in documents):")
        for gap in result["policy_gaps"]:
            print(f"   • {gap}")

    compliance = result.get("compliance", {})
    print(f"\n🛡️  COMPLIANCE AUDIT")
    print(f"   Verdict            : {compliance.get('verdict')}")
    print(f"   Citation Coverage  : {compliance.get('citation_coverage_rate')}")
    issues = compliance.get("issues_found", [])
    if issues:
        print(f"   Issues Found ({len(issues)}):")
        for issue in issues:
            print(f"     - {issue.get('issue_type')}: {issue.get('description')}")

    print(f"\n   Rewrite Attempts   : {result.get('rewrite_attempts', 0)}")
    print("=" * 65)


def main():
    parser = argparse.ArgumentParser(description="ShopEase Support Agent CLI")
    parser.add_argument("--case", type=str, help="Run a specific test case by ID (e.g. STD-01)")
    parser.add_argument("--ticket", type=str, help="Custom ticket text")
    parser.add_argument("--ctx", type=str, help="Order context JSON string")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if args.case:
        case = get_test_case_by_id(args.case)
        if not case:
            print(f"Case {args.case} not found.")
            sys.exit(1)
        ticket_text = case["ticket_text"]
        order_context = case["order_context"]
        print(f"\nRunning case: {case['id']} — {case['category']}")
        print(f"Ticket: {ticket_text}")
        print(f"Expected: {case['expected_decision']}")

    elif args.ticket:
        ticket_text = args.ticket
        order_context = json.loads(args.ctx) if args.ctx else {}

    else:
        # Default demo ticket
        ticket_text = "My order of cookies arrived completely melted. I want a full refund and to keep the item."
        order_context = {
            "order_date": "2026-03-24",
            "delivery_date": "2026-03-28",
            "item_category": "perishable",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card",
        }
        print("\nRunning default demo ticket (perishable damaged item)...")

    print(f"\nOrder context: {json.dumps(order_context, indent=2)}\n")

    result = run_pipeline(ticket_text, order_context)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_result(result)


if __name__ == "__main__":
    main()
