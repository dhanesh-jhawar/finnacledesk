# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()` - HMAC-SHA256 signature generation
- `make_token()` - token assembly
- `check_token()` - token validation (structure, signature, expiry)
- `record_decision()` - atomic database update for first-click detection

## Implementation Order

### Step 1: Implement `sign()`
Create the HMAC-SHA256 signature using `hmac` and `hashlib` modules. Convert the payload string to UTF-8 bytes, compute the HMAC, and return as 64 lowercase hex characters.

### Step 2: Implement `make_token()`
Join the three parts (claim_id, decision, expires_at) with dots, call `sign()` on that payload, and return the full four-part token.

### Step 3: Implement `check_token()`
Parse and validate the token in this order:
1. Split by dots and check for exactly 4 parts
2. Validate each part's format using regex or string methods
3. Compute the signature of the first three parts
4. Compare signatures using `hmac.compare_digest()`
5. Check expiry: if `now >= expires_at`, return expired
6. Return ok, invalid, or expired as appropriate

### Step 4: Implement `record_decision()`
Execute a single UPDATE statement with WHERE clause checking both `claim_id = ?` AND `status = 'manager_review'`. Use `cursor.rowcount` to determine if a row was updated (first click = True, already decided = False).

## Tests to Write

No additional tests needed. The locked test file `tests/test_module5.py` already provides complete coverage:
- Signature correctness and uniqueness
- Token creation and validation
- Changed character detection
- Wrong key detection
- Malformed token detection
- Expiry boundary checking
- First click records
- Second click ignored
- Non-waiting claims unchanged

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module5.py` - module-specific tests
2. `uv run pytest` - all tests including earlier modules
3. `uv run approvals.py list` - verify claim with links appears
4. `uv run approvals.py decide "<link>"` - verify decision recording and idempotency
5. `uv run check.py` - all project checks

## What We Will Not Do

- Modify `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked)
- Add logging to `links.py` (the calling code handles logging)
- Add transaction management to `record_decision()` (the caller manages transactions)
- Create additional test files (the existing tests are complete)
- Add input validation beyond what the requirements specify (the functions have clear contracts)
- Optimize for performance (correctness and security come first; these functions are called infrequently)
