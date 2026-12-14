# Requirements Questions - Module 5

## Question 1: Token validation - malformed parts
When `check_token()` validates the token form (claim ID, decision, expiry, signature), should it check that the claim ID matches the pattern `EXP-\d+` exactly, or just check that the token has four dot-separated parts?

**A.** Check the exact pattern: claim ID is `EXP-` followed by digits, decision is `approve` or `reject`, expiry is digits only, signature is exactly 64 hex characters  
**B.** Only verify four dot-separated parts exist, let the caller handle validation  
**C.** Check structure but be lenient on claim ID format  
**D.** Other (please describe)

**Recommended:** A - The docstring says "claim IDs look like EXP-0035" and "the decision is approve or reject", so we should enforce these patterns to catch malformed tokens early.

[Answer]: A

---

## Question 2: Signature comparison - what to do after hmac.compare_digest
The rule requires using `hmac.compare_digest` for constant-time comparison. Should the function also validate that both signatures are the same length before comparing?

**A.** Yes, check length first, then use `hmac.compare_digest` only if lengths match  
**B.** No, just call `hmac.compare_digest` directly (it handles different lengths safely)  
**C.** Check that both are exactly 64 characters, then compare  
**D.** Other (please describe)

**Recommended:** B - `hmac.compare_digest` is designed to handle different-length inputs safely, and checking length first could leak timing information.

[Answer]: B

---

## Question 3: Expiry boundary - expired at exactly the expiry time?
When `now` equals `expires_at` exactly, should the token be considered expired or still valid?

**A.** Expired (now >= expires_at means expired)  
**B.** Valid (only now > expires_at means expired)  
**C.** Other (please describe)

**Recommended:** A - The docstring says "now is at or after the expiry" means expired, and the test confirms this: `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: A

---

## Question 4: record_decision - what gets set in decided_by
The `record_decision()` function sets `decided_by` to `'manager'`. Should this be a parameter, or is it always `'manager'` for this function?

**A.** Always `'manager'` - this function is only for manager decisions  
**B.** Make it a parameter so the function is more flexible  
**C.** Other (please describe)

**Recommended:** A - The docstring says to set it to `'manager'`, and `approvals.py` only uses this function for manager decisions. The function's purpose is specific to manager approvals.

[Answer]: A

---

## Question 5: Empty or whitespace token handling
Should `check_token()` handle empty strings, None, or whitespace-only tokens explicitly, or let them fail naturally when parsing?

**A.** Return `("invalid", "", "")` immediately for empty/None/whitespace tokens  
**B.** Let them fail naturally during parsing (they won't match the pattern)  
**C.** Other (please describe)

**Recommended:** B - The test `check_token("", KEY, NOW) == ("invalid", "", "")` shows empty strings should return invalid, and the natural parsing will handle this when the pattern doesn't match.

[Answer]: B

---

## Assumptions

I am assuming:

1. **The token format is strict**: exactly four parts separated by dots, with no leading/trailing whitespace after the token is extracted (though `approvals.py` calls `.strip()` before passing the token to our function).

2. **HMAC-SHA256 hex output**: The `sign()` function should return lowercase hex characters (the test checks this: `all(c in "0123456789abcdef" for c in sign("a", KEY))`).

3. **Database schema**: The `claims` table has columns `claim_id`, `status`, and `decided_by`, and the WHERE clause `status = 'manager_review'` correctly identifies waiting claims.

4. **Transaction isolation**: `approvals.py` manages transactions with `BEGIN IMMEDIATE`, so our `record_decision()` runs in that transaction and doesn't need its own locking beyond the WHERE clause.

5. **Return values for record_decision**: True means the update changed a row (first click), False means it didn't (already decided).

6. **No logging in links.py**: The functions in `links.py` don't log anything; `approvals.py` handles all logging.
