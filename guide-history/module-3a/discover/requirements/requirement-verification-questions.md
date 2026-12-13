# Requirement Verification Questions for Module 3a

## Question 1: How should the tool handle an employee who exists but has no claims?

**Options:**
A. Return an empty list `[]`
B. Return an error message saying "No claims found"
C. Return `null`
D. Other (please describe)

**Recommended:** A
**Reason:** An empty list is the most natural representation in JSON for "zero items" and is easier for the AI model to handle than distinguishing between error cases and no-data cases.

[Answer]:A

---

## Question 2: What should happen if the expense_claims.csv file is missing or cannot be read?

**Options:**
A. Return an empty list to avoid breaking the desk
B. Raise an exception that the caller will see as an error
C. Log the error and return an empty list
D. Other (please describe)

**Recommended:** B
**Reason:** A missing data file is a system problem, not a "no results" case. The error should surface so it can be fixed, rather than silently returning empty results.

[Answer]:B

---

## Question 3: Should the tool include claims with decided_by field empty (like EXP-0033, still pending)?

**Options:**
A. Yes, include all claims regardless of status
B. No, only return approved or decided claims
C. Add a filter parameter to let the model choose
D. Other (please describe)

**Recommended:** A
**Reason:** The test expects EXP-0033 (pending) to appear, and an employee would naturally want to see all their claims including pending ones. The tool already returns the status field, so the model can explain the state if needed.

[Answer]:A

---

## Question 4: What fields from the CSV should be included in the returned JSON?

**Options:**
A. All fields exactly as they appear in the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
B. All fields except decided_by (an internal field)
C. Only the fields the test checks (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on)
D. Other (please describe)

**Recommended:** C
**Reason:** The test explicitly checks these eight fields. The decided_by field is internal (AUTO-001 or empty) and doesn't help an employee understand their claim. Keeping the response focused reduces token usage.

[Answer]:C

---

## Question 5: How should the tool description explain the amount field's currency?

**Options:**
A. "amount: the claim amount in rupees"
B. "amount: the claim amount (currency: INR)"
C. "amount: the claim amount as a number"
D. Other (please describe)

**Recommended:** A
**Reason:** The prompt explicitly says "amounts in rupees" in the success criteria. The description should be clear for the AI model, and "in rupees" is simpler than "currency: INR".

[Answer]:A

---

## Assumptions

I am making these assumptions based on the prompt, tests, and existing code:

1. **CSV structure is stable:** The expense_claims.csv file has the exact columns shown in the sample, in that order, and uses standard CSV format.

2. **employee_id is the join key:** The tool filters claims where the CSV's employee_id column matches the asker_id from meta.

3. **Date sorting:** "Newest first" means sorting by the expense_date field in descending order (most recent date first), not by submitted_on. This matches natural language: "my most recent expenses."

4. **Data types in JSON:** The amount field stays as a number (650, not "650"), dates stay as strings in YYYY-MM-DD format, and status/category stay as strings exactly as in the CSV.

5. **Case-sensitive matching:** Employee IDs like "E017" match exactly; "e017" would not match (though the test only uses uppercase IDs).

6. **Standard library for CSV:** Python's built-in `csv` module is sufficient; no need for pandas or other dependencies.

If any of these assumptions are incorrect, please let me know in your answers.
