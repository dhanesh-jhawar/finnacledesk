# Execution Plan for Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `csv` and `pathlib.Path` for reading the CSV file
- Create a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body or only `pass`)
- Write the `get_my_expense_claims` function with the `@mcp.tool()` decorator
- Read asker_id from `ctx.request_context.meta` using `getattr()`
- Raise an error if asker_id is None
- Read `data/expense_claims.csv` using Python's csv module
- Filter claims where employee_id matches asker_id
- Sort by expense_date descending (newest first)
- Return eight fields per claim: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
- Log the call to stderr using `logger.info()`
- Return JSON using `json.dumps()`

**Why:** This is the only file that defines MCP tools. The pattern already exists in `search_handbook`.

## Tests to Write

No new test files needed. The module provides `tests/test_module3a.py` which is locked and comprehensive.

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - Verifies all functional and security requirements
2. `uv run tools_check.py --as E017` - Manual check that E017 sees only EXP-0033
3. `uv run tools_check.py --as E012` - Manual check that E012 sees EXP-0031 and EXP-0027
4. `uv run check.py` - Project-wide checks (likely linting and other validations)

## What We Will NOT Do

- **No changes to `mcp_runtime.py`**: It already passes asker_id in meta correctly
- **No changes to `tests/test_module3a.py`**: The test file is locked
- **No changes to data files**: `expense_claims.csv` and `employees.csv` are given
- **No changes to `handler.py` or the chat route**: Part 3b will integrate this tool with the agent
- **No additional tool parameters**: The tool takes zero inputs by design
- **No caching or optimization**: This is a learning module; keep it simple

## Order of Work

1. Add imports to `server.py`
2. Create the empty Pydantic input model
3. Write the tool function with proper decorator and docstring
4. Implement asker_id extraction and validation
5. Read and parse the CSV file
6. Filter and sort claims
7. Build the JSON response with the eight required fields
8. Add logging
9. Run all tests and verify success criteria

## Estimated Scope

One unit of work: a single tool function in one file, approximately 40-50 lines of code including docstring and error handling.
