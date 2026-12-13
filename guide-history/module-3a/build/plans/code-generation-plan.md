# Code Generation Plan for Module 3a

## Steps

- [x] **Step 1:** Add necessary imports to `finnacle_mcp_server/server.py`
  - Import `csv` for reading the CSV file
  - Import `Path` from `pathlib` for file path handling

- [x] **Step 2:** Create the empty Pydantic input model
  - Define `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
  - Leave the class body empty (just `pass`) to enforce zero input parameters

- [x] **Step 3:** Write the tool function signature and decorator
  - Add `@mcp.tool()` decorator
  - Define `get_my_expense_claims(ctx: Context) -> str`
  - Write comprehensive docstring for the AI model describing return format

- [x] **Step 4:** Extract and validate the asker_id
  - Use `getattr(ctx.request_context.meta, "asker_id", None)` to read asker_id
  - Raise `ValueError` with message "No asker_id provided" if None
  - Log the call with `logger.info()` including the asker_id

- [x] **Step 5:** Read the expense_claims.csv file
  - Build path to `data/expense_claims.csv` relative to `server.py`
  - Open and read the file using `csv.DictReader`
  - Let file I/O exceptions propagate naturally (don't catch them)

- [x] **Step 6:** Filter claims for the asker
  - Create a list to hold matching claims
  - Iterate through CSV rows, keeping only where `employee_id` equals `asker_id`
  - Build each claim dict with the eight required fields (excluding `decided_by`)

- [x] **Step 7:** Sort claims by expense_date descending
  - Sort the claims list by `expense_date` field in reverse order
  - Use `sorted()` with `key=lambda c: c["expense_date"]` and `reverse=True`

- [x] **Step 8:** Convert amount field to number
  - Parse the amount field from string to int or float
  - Ensure the JSON response has numeric amounts, not string amounts

- [x] **Step 9:** Return JSON response
  - Use `json.dumps()` with `ensure_ascii=False` to serialize the claims list
  - Return the JSON string

- [x] **Step 10:** Run all tests and verify
  - Run `uv run pytest tests/test_module3a.py` and confirm all tests pass
  - Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
  - Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 appear
  - Run `uv run check.py` and confirm all checks pass
