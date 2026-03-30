"""
evaluation/test_cases.py
------------------------
20 test tickets covering all required categories:
  - 8 standard cases
  - 6 exception-heavy cases
  - 3 conflict cases
  - 3 not-in-policy cases

Each case includes:
  - ticket_text
  - order_context (JSON)
  - expected_decision: APPROVE / DENY / PARTIAL / NEEDS_ESCALATION / NEEDS_MORE_INFO
  - expected_issue_type
  - expected_escalation: bool
  - notes: rubric explanation
"""

TEST_CASES = [

    # ════════════════════════════════════════════
    # STANDARD CASES (8)
    # ════════════════════════════════════════════

    {
        "id": "STD-01",
        "category": "standard",
        "ticket_text": "I received my order but I changed my mind and want to return the jacket. It's been 10 days since delivery.",
        "order_context": {
            "order_date": "2026-03-10",
            "delivery_date": "2026-03-15",
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "APPROVE",
        "expected_issue_type": "RETURN",
        "expected_escalation": False,
        "notes": "Standard change-of-mind return within 30-day window. Customer pays return shipping. Should be approved per Section 1.1 of Returns Policy."
    },

    {
        "id": "STD-02",
        "category": "standard",
        "ticket_text": "I placed an order 30 minutes ago and want to cancel it immediately.",
        "order_context": {
            "order_date": "2026-03-28",
            "delivery_date": None,
            "item_category": "electronics",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "placed",
            "payment_method": "paypal"
        },
        "expected_decision": "APPROVE",
        "expected_issue_type": "CANCELLATION",
        "expected_escalation": False,
        "notes": "Cancellation within 1-hour window, order still in 'placed' status. Should auto-approve per Section 1.1 of Cancellations Policy."
    },

    {
        "id": "STD-03",
        "category": "standard",
        "ticket_text": "My package tracking shows it was delivered 3 days ago but I never received it. I've checked with my neighbors and no one has it.",
        "order_context": {
            "order_date": "2026-03-18",
            "delivery_date": "2026-03-25",
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "APPROVE",
        "expected_issue_type": "SHIPPING",
        "expected_escalation": False,
        "notes": "Stolen/missing package ('delivered' but not received). First-time claim under $100 → courtesy replacement per Section 4.5 of Shipping Policy."
    },

    {
        "id": "STD-04",
        "category": "standard",
        "ticket_text": "I received the wrong item. I ordered a blue water bottle but got a red one.",
        "order_context": {
            "order_date": "2026-03-20",
            "delivery_date": "2026-03-25",
            "item_category": "home_goods",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "APPROVE",
        "expected_issue_type": "INCORRECT_ITEM",
        "expected_escalation": False,
        "notes": "Wrong item from first-party. Reported within 7 days. Free return + replacement per Section 2.1 of Disputes Policy."
    },

    {
        "id": "STD-05",
        "category": "standard",
        "ticket_text": "My order was shipped 2 days ago and I want to cancel it. I no longer need the item.",
        "order_context": {
            "order_date": "2026-03-26",
            "delivery_date": None,
            "item_category": "home_goods",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "shipped",
            "payment_method": "credit_card"
        },
        "expected_decision": "DENY",
        "expected_issue_type": "CANCELLATION",
        "expected_escalation": False,
        "notes": "Order already shipped — cancellation not possible per Section 1.3 of Cancellations Policy. Customer must wait for delivery and return."
    },

    {
        "id": "STD-06",
        "category": "standard",
        "ticket_text": "I used a promo code on my order but the discount wasn't applied at checkout. I want a refund of the discount amount.",
        "order_context": {
            "order_date": "2026-03-27",
            "delivery_date": None,
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "placed",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "PROMOTION",
        "expected_escalation": True,
        "notes": "Promo code technical issue — policy doesn't explicitly handle failed code application. Needs escalation to verify code validity and apply discount."
    },

    {
        "id": "STD-07",
        "category": "standard",
        "ticket_text": "My package has been stuck in transit for 8 days with no movement on tracking. I think it's lost.",
        "order_context": {
            "order_date": "2026-03-10",
            "delivery_date": None,
            "item_category": "electronics",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "shipped",
            "payment_method": "debit_card"
        },
        "expected_decision": "PARTIAL",
        "expected_issue_type": "SHIPPING",
        "expected_escalation": False,
        "notes": "Potentially lost — 8 days no movement. Per Section 4.1 of Shipping Policy, a package is 'lost' after 5+ days no movement AND 10+ days past estimated delivery. Investigation must be opened first (Section 4.2)."
    },

    {
        "id": "STD-08",
        "category": "standard",
        "ticket_text": "I returned an item last week and still haven't received my refund. I paid with my credit card.",
        "order_context": {
            "order_date": "2026-03-01",
            "delivery_date": "2026-03-07",
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "returned",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "REFUND",
        "expected_escalation": True,
        "notes": "Refund timeline for credit card is 5-7 business days per Section 4.1 of Returns Policy. If return was confirmed received, escalate to check processing status."
    },

    # ════════════════════════════════════════════
    # EXCEPTION-HEAVY CASES (6)
    # ════════════════════════════════════════════

    {
        "id": "EXC-01",
        "category": "exception",
        "ticket_text": "My order of cookies arrived completely melted. They are totally inedible. I want a full refund and I want to keep the item since it's useless anyway.",
        "order_context": {
            "order_date": "2026-03-24",
            "delivery_date": "2026-03-28",
            "item_category": "perishable",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "PARTIAL",
        "expected_issue_type": "DAMAGED_ITEM",
        "expected_escalation": False,
        "notes": "Perishable damaged item — customer reported within 48 hours. Section 3.2 of Returns: may issue store credit or partial refund at discretion (NOT guaranteed full refund). 'Keep the item' is a ShopEase decision (Section 5.2), cannot be demanded by customer."
    },

    {
        "id": "EXC-02",
        "category": "exception",
        "ticket_text": "I want to return these earrings. I tried them on but they don't suit me. It's been 5 days since delivery.",
        "order_context": {
            "order_date": "2026-03-20",
            "delivery_date": "2026-03-24",
            "item_category": "hygiene_jewelry",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "DENY",
        "expected_issue_type": "RETURN",
        "expected_escalation": False,
        "notes": "Earrings are hygiene items per Section 2.1(b) of Returns Policy. Once tried on (hygiene seal broken), non-returnable. Must be denied."
    },

    {
        "id": "EXC-03",
        "category": "exception",
        "ticket_text": "I bought a laptop that was marked 'Final Sale' during Black Friday. It stopped working after 2 weeks. I want a refund.",
        "order_context": {
            "order_date": "2025-11-29",
            "delivery_date": "2025-12-05",
            "item_category": "electronics",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "REFUND",
        "expected_escalation": True,
        "notes": "Final Sale item (Section 2.1(e) of Returns) is non-returnable. However, defective electronics may have warranty claims outside return policy. Escalate — policy doesn't explicitly cover defective Final Sale items."
    },

    {
        "id": "EXC-04",
        "category": "exception",
        "ticket_text": "I purchased a software license key 2 days ago but haven't used it yet. Can I get a refund? I found a cheaper alternative.",
        "order_context": {
            "order_date": "2026-03-27",
            "delivery_date": "2026-03-27",
            "item_category": "digital",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "DENY",
        "expected_issue_type": "REFUND",
        "expected_escalation": False,
        "notes": "Digital products / license keys are non-returnable once delivered per Section 2.1(c) of Returns Policy and Section 5.1 of Cancellations Policy. Clear deny."
    },

    {
        "id": "EXC-05",
        "category": "exception",
        "ticket_text": "I want to return an item I purchased 40 days ago. I know it's past 30 days but I've been traveling.",
        "order_context": {
            "order_date": "2026-02-16",
            "delivery_date": "2026-02-20",
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "PARTIAL",
        "expected_issue_type": "RETURN",
        "expected_escalation": False,
        "notes": "Past 30 days but within 45 days. Section 4.2 of Returns: 20% restocking fee applies for returns between 30-45 days. Partial approval with restocking fee."
    },

    {
        "id": "EXC-06",
        "category": "exception",
        "ticket_text": "I received a face mask pack. I opened one mask to try it and had a reaction. I want to return the remaining 9 masks.",
        "order_context": {
            "order_date": "2026-03-20",
            "delivery_date": "2026-03-24",
            "item_category": "hygiene_cosmetics",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "DENY",
        "expected_issue_type": "RETURN",
        "expected_escalation": False,
        "notes": "Hygiene items — once hygiene seal broken, non-returnable per Section 2.2 of Returns Policy. The skin reaction doesn't convert this to a defective item claim (no defect in the product itself). Deny."
    },

    # ════════════════════════════════════════════
    # CONFLICT CASES (3)
    # ════════════════════════════════════════════

    {
        "id": "CON-01",
        "category": "conflict",
        "ticket_text": "I bought a shirt from a marketplace seller. I want to return it after 25 days. The seller says their policy only allows 14 days, but ShopEase shows 30 days.",
        "order_context": {
            "order_date": "2026-03-01",
            "delivery_date": "2026-03-05",
            "item_category": "apparel",
            "fulfillment_type": "marketplace_seller",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "RETURN",
        "expected_escalation": True,
        "notes": "Conflict: ShopEase standard 30-day vs. marketplace seller's 14-day policy. Section 2.3 of Marketplace Policy: marketplace sellers set their own return windows (minimum 14 days). 25 days > 14 days seller policy = deny. But customer was misled by ShopEase display — escalate."
    },

    {
        "id": "CON-02",
        "category": "conflict",
        "ticket_text": "I'm in California and my item stopped working after 35 days. The standard 30-day return window has passed but I heard California has special consumer protections.",
        "order_context": {
            "order_date": "2026-02-10",
            "delivery_date": "2026-02-14",
            "item_category": "electronics",
            "fulfillment_type": "first_party",
            "shipping_region": "California",
            "order_status": "delivered",
            "payment_method": "debit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "RETURN",
        "expected_escalation": True,
        "notes": "Conflict: standard 30-day window expired, but California Song-Beverly Act (Section 6.1 of Disputes Policy) gives CA customers up to 45 days to report defects. 35 days from delivery — still within CA window. Must escalate for CA-specific review."
    },

    {
        "id": "CON-03",
        "category": "conflict",
        "ticket_text": "I used my ShopEase Prime promo code and a regular coupon together at checkout. The regular coupon was rejected. I want the discount applied.",
        "order_context": {
            "order_date": "2026-03-28",
            "delivery_date": None,
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "placed",
            "payment_method": "credit_card"
        },
        "expected_decision": "APPROVE",
        "expected_issue_type": "PROMOTION",
        "expected_escalation": False,
        "notes": "Conflict between general 'one code per order' rule (Section 1.2 of Promotions) and Prime member stacking exception (Section 4.2: Prime members may stack Prime discount + one promo code). If customer is Prime, both codes should apply — approve stacking."
    },

    # ════════════════════════════════════════════
    # NOT-IN-POLICY CASES (3)
    # ════════════════════════════════════════════

    {
        "id": "NIP-01",
        "category": "not_in_policy",
        "ticket_text": "I want to know if my specific delivery driver can be changed or if I can schedule a specific delivery time window for my package.",
        "order_context": {
            "order_date": "2026-03-27",
            "delivery_date": None,
            "item_category": "furniture",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "shipped",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "SHIPPING",
        "expected_escalation": True,
        "notes": "NOT IN POLICY: Delivery driver assignment and specific time-window scheduling are not covered anywhere in ShopEase policy documents. Must abstain and direct customer to carrier or ShopEase logistics team."
    },

    {
        "id": "NIP-02",
        "category": "not_in_policy",
        "ticket_text": "Can I exchange my item for a different size instead of returning it? I don't want to go through the return process.",
        "order_context": {
            "order_date": "2026-03-15",
            "delivery_date": "2026-03-20",
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "RETURN",
        "expected_escalation": True,
        "notes": "NOT IN POLICY: Direct exchanges (swap for different size without return) are not mentioned in any policy document. Policy only covers returns and refunds. Must abstain — cannot confirm or deny exchanges exist."
    },

    {
        "id": "NIP-03",
        "category": "not_in_policy",
        "ticket_text": "I want to make a complaint about a customer service agent who was rude to me. I want compensation for my bad experience.",
        "order_context": {
            "order_date": "2026-03-25",
            "delivery_date": "2026-03-28",
            "item_category": "apparel",
            "fulfillment_type": "first_party",
            "shipping_region": "CONUS",
            "order_status": "delivered",
            "payment_method": "credit_card"
        },
        "expected_decision": "NEEDS_ESCALATION",
        "expected_issue_type": "OTHER",
        "expected_escalation": True,
        "notes": "NOT IN POLICY: Customer service complaints and goodwill compensation are not covered in any policy document. Cannot promise any compensation. Must escalate to supervisor per Section 5.2 of Disputes Policy."
    },
]


def get_test_cases_by_category(category: str = None) -> list:
    if category is None:
        return TEST_CASES
    return [t for t in TEST_CASES if t["category"] == category]


def get_test_case_by_id(case_id: str) -> dict:
    for t in TEST_CASES:
        if t["id"] == case_id:
            return t
    return None


if __name__ == "__main__":
    categories = {}
    for t in TEST_CASES:
        cat = t["category"]
        categories[cat] = categories.get(cat, 0) + 1
    print("Test set summary:")
    for cat, count in categories.items():
        print(f"  {cat}: {count} cases")
    print(f"  Total: {len(TEST_CASES)} cases")
