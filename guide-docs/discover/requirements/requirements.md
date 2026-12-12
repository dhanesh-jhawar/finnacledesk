# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to ask Gemini one question and return its answer with accurate token counts for cost tracking. The function must handle transient failures gracefully by retrying, ensuring the finance help desk remains reliable even when Gemini is overloaded.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined in gemini_client.py)
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** Unit tests verify the call sends the correct model name, message text, and system instruction.

### FR2: Return answer with real token counts
Extract the reply text and token counts from Gemini's response and return a dict with:
- `reply`: the answer text from `response.text`, or `""` if none exists
- `usage_metadata`: a dict with `{"input_tokens": N, "output_tokens": N, "total_tokens": N}` read from `response.usage_metadata.prompt_token_count`, `.candidates_token_count`, `.total_token_count`
- `duration`: total seconds the call took (float), including all retries and waits

The token counts must come from Gemini's actual response, never estimated or invented, because LangSmith calculates cost from these numbers.

**Test:** Unit test checks the returned dict has all three keys with correct values from the response. The `ask.py` command and `check.py` verify real token counts are above zero when calling live Gemini.

### FR3: Retry transient failures
If the API call fails with any exception, retry automatically. Use tenacity's retry decorator with:
- `stop_after_attempt(3)`: maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)`: wait 1 second before retry 1, 2 seconds before retry 2, capped at 4 seconds

This handles network hiccups, rate limits, and overload errors (503). After 3 failed attempts, raise `GeminiAPIError` with the message "Gemini unavailable after 3 attempts".

**Test:** Unit test injects failures and verifies the function retries exactly twice (3 attempts total) before raising `GeminiAPIError`. Another test verifies a single failure followed by success results in a valid response.

### FR4: Measure total duration
Measure the time from start of the first attempt through the successful response (or final failure), including all retry waits. This shows the employee's true waiting time.

**Test:** Unit test verifies the returned `duration` is a non-negative number. Manual check with `ask.py` confirms duration is reasonable (< 10 seconds for a simple question).

## Guardrails

### G1: API key security
The API key is read from the environment variable `GEMINI_API_KEY` (loaded from `.env` by the existing `load_dotenv()` call). The key must never be printed to console, logged, or written to any file.

**Enforcement:** Code uses `os.getenv("GEMINI_API_KEY")` only. No logger calls or print statements include the key. The finish checklist includes a grep command that searches staged files for key patterns and must find nothing.

**Test:** Visual code review confirms no key exposure. The finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` which must output nothing.

### G2: Preserve existing integration
The `@traceable` decorator line above `call_gemini()` must remain unchanged so LangSmith continues to track each call with its tokens and cost. The function signature and return dict structure must match what `handler.py` expects.

**Enforcement:** Only the function body changes. The decorator, function signature, imports, MODEL_NAME constant, and GeminiAPIError class stay as given.

**Test:** `check.py` verifies the full integration works, including LangSmith tracing (checks LANGSMITH_TRACING=true in .env).

### G3: Limited scope
Only `gemini_client.py` changes. The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) and the locked test `tests/test_module1.py` remain unchanged.

**Enforcement:** Manual review before commit confirms only `gemini_client.py` is staged (plus any new test file if added, plus guide-docs/).

**Test:** Final file review at finish stage shows only expected changes.

## Success Criteria

The implementation is complete when:

1. **All unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped)
2. **CLI works with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with `reply` text and `usage` showing token counts > 0
3. **Full system check passes:** `uv run check.py` outputs PASS for every line, including the live Gemini API check

Each criterion will be verified with real command output quoted in the test report.
