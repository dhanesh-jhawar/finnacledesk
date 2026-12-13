# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Import datetime utilities
- [x] Verify `from datetime import date` is already at the top of claim_rules.py
- [x] No additional imports needed (using only standard library)

### Step 2: Create vendor normalization helper
- [x] Write a helper function inside decide_claim() that:
  - Converts vendor string to lowercase
  - Strips leading/trailing whitespace
  - Collapses multiple spaces to single space using regex or split/join
  - Returns the normalized string

### Step 3: Build duplicate detection set
- [x] Create a set comprehension from earlier_claims
- [x] Each element is a tuple: (normalized_vendor, expense_date)
- [x] This is built once before any checks, O(n) where n = len(earlier_claims)

### Step 4: Implement FIN-001 meal limit check
- [x] Extract grade from claim["grade"]
- [x] Look up limit from rules["meal_limit"].get(grade)
- [x] Handle missing grade (not in dict) → check fails, reason is "no known limit"
- [x] Compare claim["amount"] <= limit if limit exists
- [x] Create check dict with:
  - rule_id: "FIN-001"
  - name: "Meal limit for grade"
  - checked: f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}" (or similar readable format)
  - passed: boolean result

### Step 5: Implement FIN-003 deadline check
- [x] Parse expense_date from string using date.fromisoformat(claim["expense_date"])
- [x] Calculate age_days = (today - expense_date).days
- [x] Compare age_days <= rules["max_age_days"]
- [x] Create check dict with:
  - rule_id: "FIN-003"
  - name: "Expense age within deadline"
  - checked: f"{age_days} days old (limit: {max_age_days} days)" (or similar)
  - passed: boolean result

### Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor
- [x] Create lookup key: (normalized_vendor, claim["expense_date"])
- [x] Check if key exists in the duplicate set: key in duplicate_set
- [x] Create check dict with:
  - rule_id: "FIN-008"
  - name: "Duplicate check"
  - checked: f"vendor '{vendor}' on {expense_date}" with result "found in earlier claims" or "not found"
  - passed: boolean (True if NOT a duplicate, False if duplicate found)

### Step 7: Determine final decision
- [x] Check FIN-008 first (duplicate): if check["passed"] is False, decision="refused", decided_by="FIN-008"
- [x] Then check FIN-003 (deadline): if check["passed"] is False, decision="refused", decided_by="FIN-003"
- [x] Then check FIN-001 (meal limit): if check["passed"] is False or we couldn't check (no grade), decision="manager_review", decided_by=""
- [x] If all three passed, decision="approved", decided_by="AUTO-001"
- [x] Return dict: {"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}

### Step 8: Verify implementation matches requirements
- [x] Read the function docstring again and confirm:
  - Three rules checked in order: FIN-001, FIN-003, FIN-008
  - Return structure matches exactly
  - No external dependencies (pure function)
  - Duplicate detection uses set lookup

## Code Quality Checks

After implementation:
- [x] Run `uv run pytest tests/test_module4.py` - all tests pass
- [x] Run `uv run pytest` - no regressions
- [x] Run `uv run check.py` - no linting errors
- [x] Test end-to-end with ask.py and RC-14.png
