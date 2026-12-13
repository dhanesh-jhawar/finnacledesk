# Module 4: Requirement Verification Questions

## Question 1: Rule execution order when multiple rules fail
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which decided_by code should be returned?

**Options:**
- A) FIN-008 (duplicate wins because it's checked last in the list)
- B) FIN-003 (deadline wins because it comes before duplicate in rule numbering)
- C) The first one that fails when checking in order: FIN-001, FIN-003, FIN-008 ✓ **Recommended**
- D) Other (please describe)

**Why:** The docstring says "in this order" and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 beats FIN-003, meaning we check duplicates last and it wins if it fails. This tells us: check in the order listed, and the last failure wins for "refused" decisions.

[Answer]:C

---

## Question 2: Exactly at the limit
The test shows amount=2500 passes for grade 3 (limit 2500). Should "at or under" mean `<=` or should there be any rounding consideration for rupees?

**Options:**
- A) Use `<=` for integer rupees and floating-point amounts ✓ **Recommended**
- B) Round amounts before comparing
- C) Use `<` (amounts must be strictly under the limit)
- D) Other (please describe)

**Why:** The docstring says "at or under" and the test confirms 2500 passes, 2501 fails for a 2500 limit. Simple `<=` comparison.

[Answer]:A

---

## Question 3: Empty or missing grade
If the employee's grade is "" (empty string) or not found in the meal_limit dictionary, what happens?

**Options:**
- A) Refused (no limit means no approval) 
- B) Manager review (can't verify the limit, so a person decides) ✓ **Recommended**
- C) Approved with decided_by ""
- D) Other (please describe)

**Why:** The docstring says "anything not clearly fine goes to manager_review" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms grade="" goes to manager review. A missing grade isn't a rule violation, it's uncertainty.

[Answer]:B

---

## Question 4: Vendor normalization details
"CAFE AROMA" should match "Cafe  Aroma " (ignoring capitals and extra spaces). Should we also strip leading/trailing spaces?

**Options:**
- A) Convert to lowercase, replace multiple spaces with single space, strip ends ✓ **Recommended**
- B) Only lowercase conversion
- C) Only collapse spaces, keep original case
- D) Other (please describe)

**Why:** The test shows "Cafe  Aroma " (with trailing space and double space) matching "CAFE AROMA". The claims_store.py has a `normalise_vendor()` helper that does exactly this pattern. We should do the same in decide_claim.

[Answer]:A

---

## Question 5: Date comparison boundary
The rule is "at most max_age_days old" where 30 days passes and 31 fails. If today is 2026-12-09 and expense_date is 2026-11-09, that's exactly 30 days. Should this pass?

**Options:**
- A) Yes, 30 days passes (today - 30 days = boundary date, passes) ✓ **Recommended**
- B) No, 30 days fails (must be less than 30)
- C) Calculate with time-of-day to get precise hours
- D) Other (please describe)

**Why:** The test `test_thirty_days_old_passes` has today=2026-12-09 and expense_date=2026-11-09, which is exactly 30 days ago, and it passes. The boundary is `(today - expense_date).days <= max_age_days`.

[Answer]:A

---

## Question 6: Check structure details
Each check needs {"rule_id", "name", "checked", "passed"}. Should "checked" describe what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3") or just the values?

**Options:**
- A) A human-readable sentence describing what was compared ✓ **Recommended**
- B) Just the raw values as a string
- C) A structured dictionary
- D) Other (please describe)

**Why:** The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` exists and is truthy. Looking at claim_decision.py, the desk's guardrail checks use readable sentences like "₹2,600 against the limit of ₹2,500". We should match that style for consistency.

[Answer]:A

---

## Assumptions

1. **Date format**: The `expense_date` arrives as a string "YYYY-MM-DD" and must be converted to `datetime.date` for comparison.
2. **Amount type**: The `amount` arrives as a number (int or float) and can be compared directly.
3. **Earlier claims**: The `earlier_claims` list may be empty (new employee) or very long; the set-based duplicate check handles both efficiently.
4. **Return structure**: All three fields (decision, decided_by, checks) are always present in the return dict.
5. **Check names**: I'll use descriptive names like "Meal limit for grade", "Expense age", "Duplicate check" so the audit trail is readable.
