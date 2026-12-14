# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises NotImplementedError).

**Why:** This is the single deliverable for Module 4. All the orchestration (loading rules, getting employee grade, fetching earlier claims) already exists in claim_decision.py.

**Changes:**
- Import `datetime.date` at the top (already imported, just use it)
- Helper to normalize vendor names (lowercase, collapse spaces, strip)
- Build a set of (normalized_vendor, expense_date) tuples from earlier_claims
- Check FIN-001: meal limit for the grade
- Check FIN-003: expense age in days
- Check FIN-008: duplicate lookup in the set
- Determine decision and decided_by based on rule results
- Return dict with decision, decided_by, and checks list

## Tests to Run

### 1. Module 4 tests
**Command:** `uv run pytest tests/test_module4.py`

**Expected:** All 11 tests pass, covering:
- All three rules passing → approved
- Boundary cases (exactly at limit, exactly 30 days)
- Failures (over limit, 31 days, duplicate)
- Grade variations and unknown grades
- Duplicate detection with vendor normalization
- Rule priority (duplicate beats deadline)
- Check trail completeness

### 2. Full test suite
**Command:** `uv run pytest`

**Expected:** All tests from earlier modules still pass (no regressions).

### 3. End-to-end test via ask.py
**Command:** 
```
uv run ask.py --receipt receipts/RC-14.png --as E012
uv run ask.py "Yes, file it" --as E012
```

**Expected:** Shows "Approved automatically (AUTO-001)" because RC-14 should be a valid meal receipt under limits.

### 4. Code quality
**Command:** `uv run check.py`

**Expected:** All lines pass (no linting errors, type checking passes).

## What We Will NOT Do

- Not changing claim_decision.py, receipt_reader.py, receipt_flow.py, claims_store.py, handler.py (all given)
- Not modifying tests/test_module4.py (locked)
- Not adding database schema changes
- Not adding new API endpoints
- Not implementing additional validation rules beyond the three specified
- Not building a UI for rule configuration
- Not adding logging (keep the function pure)
 
## Implementation Order

1. Write the vendor normalization helper
2. Build the duplicate detection set
3. Implement FIN-001 check (meal limit)
4. Implement FIN-003 check (deadline)
5. Implement FIN-008 check (duplicate)
6. Determine final decision based on check results
7. Format and return the result dict

This is one unit of work with no intermediate commits.
