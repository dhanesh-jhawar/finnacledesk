"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Helper: normalize vendor names for comparison
    def normalize_vendor(vendor: str) -> str:
        """Lowercase, strip, and collapse multiple spaces to one."""
        return " ".join((vendor or "").lower().split())
    
    # Build duplicate detection set once
    duplicates = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Extract claim fields
    grade = claim["grade"]
    amount = float(claim["amount"])
    vendor = claim["vendor"]
    expense_date_str = claim["expense_date"]
    expense_date = date.fromisoformat(expense_date_str)
    
    checks = []
    
    # FIN-001: Meal limit for grade
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        checked_msg = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}".replace(".00", "")
    else:
        fin001_passed = False
        checked_msg = f"grade '{grade}' has no known meal limit"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # FIN-003: Deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense age within deadline",
        "checked": f"{age_days} days old (limit: {max_age_days} days)",
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate check
    normalized_vendor = normalize_vendor(vendor)
    lookup_key = (normalized_vendor, expense_date_str)
    is_duplicate = lookup_key in duplicates
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        checked_msg = f"vendor '{vendor}' on {expense_date_str}: found in earlier claims"
    else:
        checked_msg = f"vendor '{vendor}' on {expense_date_str}: not a duplicate"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": checked_msg,
        "passed": fin008_passed
    })
    
    # Determine final decision
    # Check in reverse order: duplicate wins over deadline (FIN-008 checked last, wins if fails)
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed or limit is None:
        # Over limit or no known limit → manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
