# Module 4: Requirements for `decide_claim()`

## Goal
Implement `decide_claim()` in `claim_rules.py` that decides whether an expense claim is approved, refused, or needs manager review by applying three financial rules in plain Python code that cannot be fooled by text on receipts.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade.
- Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`
- Use `<=` comparison: exactly at the limit passes
- If the grade has no limit in the rules dict, go to manager review (uncertainty, not refusal)
- **Tested by:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Deadline check (FIN-003)
The function checks if the expense date is at most `max_age_days` old (30 days passes, 31 fails).
- Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date`
- Calculate age: `(today - expense_date).days`
- Compare using `<=`: age of exactly 30 days passes
- **Tested by:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate check (FIN-008)
The function refuses claims that duplicate an earlier claim (same vendor and expense date).
- Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start
- Normalize vendors by: converting to lowercase, collapsing multiple spaces to one, stripping ends
- Each duplicate check is then a single O(1) set lookup
- **Tested by:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Rule execution order and decision priority
Apply the three rules in this order: FIN-001, FIN-003, FIN-008.
- If FIN-008 fails (duplicate found), return `{"decision": "refused", "decided_by": "FIN-008"}`
- If FIN-003 fails (too old), return `{"decision": "refused", "decided_by": "FIN-003"}`
- If any rule is uncertain (like no known grade), return `{"decision": "manager_review", "decided_by": ""}`
- If all three pass, return `{"decision": "approved", "decided_by": "AUTO-001"}`
- When multiple rules fail, the last one checked wins (duplicate beats deadline)
- **Tested by:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Check trail
Return a list of three check dicts, one per rule, each with:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: human-readable rule name
- `checked`: a sentence describing what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- `passed`: boolean
- **Tested by:** `test_each_check_says_what_was_compared`

## Guardrails (what must never happen)

### G1: No external dependencies
`decide_claim()` must be a pure function with no AI calls, no file reads, no database queries, no system clock access. Everything it needs arrives as arguments. This makes it impossible to fool with receipt text and easy to test.
- **Enforced by:** Function signature takes all inputs as parameters
- **Tested by:** All tests run without keys, files, or database setup

### G2: Conservative approval
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over limit, unknown grade, missing data.
- **Enforced by:** Explicit checks for uncertain cases before approving
- **Tested by:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### G3: Accurate date comparison
Dates must be compared as `datetime.date` objects, never as strings, to avoid errors like "2026-11-09" < "2026-12-09" working only by luck.
- **Enforced by:** Parse expense_date with `datetime.date.fromisoformat()`
- **Tested by:** All date-based tests use real date arithmetic

### G4: Efficient duplicate detection
Build the duplicate set once, not per claim check, so the function scales to employees with hundreds of claims.
- **Enforced by:** Create set outside the check logic, reuse for lookup
- **Tested by:** Test performance is acceptable (not explicitly timed)

## Test Coverage

All requirements tested by the locked test file `tests/test_module4.py`:
- Passing all three rules → approved
- Exact boundary cases (at the limit, 30 days old) → pass
- One rupee over, 31 days old, duplicate → appropriate refusal or manager review
- Different grades → different limits
- Unknown grade → manager review
- Same vendor different day → not a duplicate
- Duplicate beats deadline when both fail
- Check trail completeness

Additional verification:
- `uv run pytest` - all earlier module tests still pass
- `uv run ask.py` with RC-14 receipt → automatic approval
- `uv run check.py` - code quality checks pass
