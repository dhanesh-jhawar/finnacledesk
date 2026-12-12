# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
**Current state:** The file contains all imports, `MODEL_NAME`, `GeminiAPIError` class, and `call_gemini()` with an empty body that raises `NotImplementedError`.

**Changes needed:**
- Replace the `NotImplementedError` body with the full implementation
- Add tenacity's `@retry` decorator above the internal helper function
- Implement timing measurement (record start time, make call, calculate duration)
- Create Gemini client with API key from environment
- Call `client.models.generate_content()` with correct parameters
- Extract reply text and token counts from response
- Return properly structured dict with reply, usage_metadata, and duration
- Raise `GeminiAPIError` after 3 failed attempts

**Lines affected:** Approximately lines 32-37 (the function body only)

## Implementation Order

### Step 1: Set up retry logic
Add a helper function decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to handle the actual API call. This separates retry logic from timing measurement.

**Why first:** The retry mechanism is core to reliability. Getting it right early ensures we handle failures correctly.

### Step 2: Implement the API call
Inside the retry-decorated helper, create the Gemini client and call `generate_content()` with the model name, message text, and system instruction config.

**Why second:** Once retry works, we can focus on calling Gemini correctly with the right parameters.

### Step 3: Extract and structure response data
Read `response.text` for the reply, and `response.usage_metadata` for token counts. Map the token count field names from Gemini's format (`prompt_token_count`, etc.) to the expected format (`input_tokens`, etc.).

**Why third:** Response handling needs the API call to work first. The field name mapping is critical for LangSmith integration.

### Step 4: Add timing and final assembly
Wrap the helper call with timing measurement (store start time, call helper, calculate duration). Return the final dict with reply, usage_metadata, and duration. If the helper raises an exception after 3 attempts, catch it and raise `GeminiAPIError`.

**Why last:** Timing wraps everything. Final assembly needs all pieces working.

## Tests to Write

No new test files will be created. The existing `tests/test_module1.py` contains all necessary tests:
- API call sends correct model, contents, and config
- Response extraction returns correct reply and token counts
- Single failure triggers retry and succeeds
- Three failures raise `GeminiAPIError` after exactly 3 attempts
- Duration is a non-negative number
- Live test calls real Gemini (skipped unless RUN_LIVE=1)

## Verification Steps

After implementation:

1. **Unit tests:** Run `uv run pytest tests/test_module1.py` - expect all tests pass (live test skipped)
2. **CLI test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect JSON with reply and usage showing token counts > 0
3. **Full check:** Run `uv run check.py` - expect all 7 checks pass

## What We Will Not Do

- **Not changing** any given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`
- **Not adding** new test files (the locked tests are sufficient)
- **Not adding** logging of the API key or response details (security guardrail)
- **Not adding** features beyond the requirements: no conversation history (Module 3), no image support (future), no response caching, no custom error types
- **Not changing** the `@traceable` decorator or its parameters
- **Not changing** library versions in `pyproject.toml`

## Estimated Complexity

**Low complexity:** One function body, ~25-35 lines of code. The retry library (tenacity) handles the hard parts. The main challenge is getting the response field mapping right for LangSmith integration.
