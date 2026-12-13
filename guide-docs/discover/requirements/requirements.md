# Requirements for Module 3a: get_my_expense_claims Tool

## Goal

Add a secure MCP tool that returns an employee's own expense claims. The tool enforces data isolation: employees see only their own claims, never anyone else's, because the asker's identity comes from the system, not from the AI model.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns all expense claims where the employee_id in `data/expense_claims.csv` matches the asker_id from the request's `_meta`. Claims are sorted by expense_date, newest first. If the employee has no claims, return an empty list `[]`. If the asker_id is not in the employees list, return an empty list (no error).

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033. `test_claims_come_newest_first` verifies that E012 sees EXP-0031 before EXP-0027 (sorted by expense_date descending). `test_an_unknown_employee_gets_no_claims` verifies that E999 gets an empty list.

### FR2: Include all claims regardless of status
The tool returns all claims for the asker, including pending claims (where decided_by is empty). The status field tells the AI model whether the claim is approved, pending, or rejected.

**Test:** `test_an_employee_sees_only_their_own_claims` expects EXP-0033, which has status "pending" and no decided_by value.

### FR3: Return eight fields per claim
Each claim in the JSON response has these fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. The decided_by field is excluded (internal only). Dates stay in YYYY-MM-DD format, amounts are numbers (not strings).

**Test:** `test_each_claim_has_the_described_fields` checks that all eight fields are present and that expense_date is in the correct format.

### FR4: Accept no input parameters
The tool has no input parameters at all. A Pydantic model with no fields validates the empty input schema. This ensures the AI model cannot name an employee in the tool's arguments.

**Test:** `test_the_tool_takes_no_inputs` verifies that the tool's inputSchema has no properties.

### FR5: Write a clear description for the AI model
The tool's docstring describes what it returns (a JSON list of the asker's expense claims), lists each field and its format (expense_date and submitted_on as YYYY-MM-DD, amount in rupees), and states that it takes no input.

**Test:** Manual review of the docstring and verification that the model receives the description through MCP.

## Guardrails

### GR1: Asker identity comes from the system, never from the model
The tool reads the asker_id from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta object is set by `mcp_runtime.py` in the desk's backend. The tool has no input parameter for employee_id, so the AI model cannot specify whose claims to fetch.

**How enforced:** The Pydantic input model has no fields. The tool reads asker_id from meta only. If meta.asker_id is None, the tool raises a clear error.

**Test:** `test_the_tool_takes_no_inputs` verifies no input parameters exist. `test_a_call_with_no_asker_is_refused` verifies that a call without asker_id in meta fails with an error message mentioning "asker".

### GR2: No output to stdout
The MCP server communicates over stdout using JSON-RPC. Any print() statement breaks the protocol. The tool logs to stderr only (using Python's logging module).

**How enforced:** Use `logger.info()` or `logger.error()` for all logging. Never use `print()`.

**Test:** The tool runs successfully in `test_module3a.py`, which would fail if stdout were corrupted.

### GR3: Missing data file causes an error
If `data/expense_claims.csv` does not exist or cannot be read, the tool raises an exception. This surfaces the system problem rather than silently returning empty results, which could be mistaken for "no claims."

**How enforced:** File I/O exceptions (FileNotFoundError, PermissionError) propagate naturally; the tool does not catch them.

**Test:** Not explicitly tested (data file is present in the test environment), but the tool's exception will be visible in the MCP error response.

## Summary

This module adds one MCP tool that securely returns an employee's expense claims. The tool enforces data isolation by reading the asker's identity from the system-provided meta, never from the AI model's arguments. It returns claims newest first, includes all statuses, and provides eight fields in a clear JSON format. The tool has no inputs, logs only to stderr, and fails clearly if the asker is unknown or the data file is missing.
