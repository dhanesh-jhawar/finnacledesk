# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_call_with_retry(message_text, system_instruction)` helper function inside `call_gemini()`
- [x] Add tenacity's `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside helper: create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Inside helper: call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Inside helper: return the response object

**Why a helper:** Separates retry logic (handled by tenacity) from timing measurement (handled in the outer function). The decorator automatically retries on any exception from the helper.

### Step 2: Extract and structure the response data
- [x] After getting response from helper, read reply text using `response.text` (use empty string "" if None or missing)
- [x] Read token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Create `usage_metadata` dict with renamed fields: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Why this structure:** The @traceable decorator and handler.py expect this exact dict format for LangSmith integration.

### Step 3: Add timing measurement
- [x] At start of `call_gemini()`, record start time with `time.time()`
- [x] After calling helper and extracting response data, calculate duration: `time.time() - start_time`
- [x] Duration should be a float representing seconds

**Why measure at outer level:** Captures total time including all retry attempts and waits, giving the true employee waiting time.

### Step 4: Add error handling and return
- [x] Wrap the helper call in try/except
- [x] If helper raises exception after all retries exhausted, catch it and raise `GeminiAPIError("Gemini unavailable after 3 attempts")`
- [x] On success, return dict with three keys: `{"reply": ..., "usage_metadata": {...}, "duration": ...}`

**Why this order:** Error handling wraps the whole flow, ensuring we always either return valid data or raise the expected exception type.

## Code Structure

```
def call_gemini(message_text: str, system_instruction: str) -> dict:
    # Existing docstring stays
    
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _call_with_retry():
        # Create client
        # Call generate_content
        # Return response
    
    try:
        response = _call_with_retry()
        
        # Extract reply text
        # Extract token counts
        # Build usage_metadata dict
        
        duration = time.time() - start_time
        
        return {
            "reply": ...,
            "usage_metadata": {...},
            "duration": duration
        }
    except Exception:
        raise GeminiAPIError("Gemini unavailable after 3 attempts")
```

## Validation After Each Step

- **After Step 1:** Helper function structure is correct, decorator parameters match requirements
- **After Step 2:** Field names match test expectations (input_tokens, output_tokens, total_tokens)
- **After Step 3:** Timing wraps the entire operation including retries
- **After Step 4:** Error handling converts any exception to GeminiAPIError

## Final Verification

Once all steps complete:
- [x] Run `uv run pytest tests/test_module1.py` - all tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - returns valid JSON with reply and token counts
- [x] Run `uv run check.py` - all checks pass
