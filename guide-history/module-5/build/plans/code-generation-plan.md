# Code Generation Plan - Module 5

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for token validation

## Step 2: Implement sign() function
- [x] Convert payload string to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest as lowercase (`.hexdigest()` returns lowercase by default)
- [x] Remove the `raise NotImplementedError` line

## Step 3: Implement make_token() function
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the joined payload and key
- [x] Return the payload with signature appended: `f"{payload}.{signature}"`
- [x] Remove the `raise NotImplementedError` line

## Step 4: Implement check_token() - structure validation
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check for exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: claim_id, decision, expiry_str, provided_signature
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`
- [x] Validate provided_signature is exactly 64 hex characters using regex `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement check_token() - signature verification
- [x] Reconstruct the payload from first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(provided_signature, expected_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() - expiry check
- [x] Convert expiry_str to int: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`
- [x] Remove the `raise NotImplementedError` line

## Step 7: Implement record_decision() function
- [x] Execute UPDATE with guarded WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor from execute: `cursor = conn.execute(...)`
- [x] Check rowcount: `return cursor.rowcount == 1`
- [x] Remove the `raise NotImplementedError` line

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run check.py` and verify all checks pass

## Step 9: Manual verification
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
