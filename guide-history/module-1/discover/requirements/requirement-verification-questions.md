# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed responses
If Gemini returns a response object but with empty text or missing usage_metadata, should we:
- **A. Treat it as a valid response and return what we got** (Recommended)
- B. Treat it as a failure and retry
- C. Raise GeminiAPIError immediately without retry
- D. Other (please describe)

**Rationale:** The docstring says return "" if there's no text. This handles gracefully degraded responses without wasting retries.

[Answer]: A 

---

## Question 2: What exceptions should trigger a retry?
Should the retry logic catch and retry on:
- **A. All exceptions from the generate_content call** (Recommended)
- B. Only specific exceptions (e.g., network errors, 503 status)
- C. Only RuntimeError (as shown in tests)
- D. Other (please describe)

**Rationale:** Real Gemini can fail with various errors (network, rate limit, overload). Catching all exceptions makes the desk more resilient, and we stop after 3 attempts anyway.

[Answer]: A 

---

## Question 3: Error message content in GeminiAPIError
When all 3 retry attempts fail, the error message should:
- **A. Be a generic message like "Gemini unavailable after 3 attempts"** (Recommended)
- B. Include the last exception's message
- C. Include a list of all exception messages from the attempts
- D. Other (please describe)

**Rationale:** Generic message is safer (no key leakage risk) and sufficient since handler.py converts it to a friendly reply anyway.

[Answer]: A 

---

## Question 4: Timing measurement scope
The returned duration should include:
- **A. All retry attempts and waits combined** (Recommended)
- B. Only the final successful call's time
- C. Only the actual API call time, excluding tenacity's wait periods
- D. Other (please describe)

**Rationale:** Total time gives a true picture of how long the employee waited. LangSmith needs the full cost of getting an answer.

[Answer]: A 

---

## Question 5: Response text extraction
When extracting the reply text from Gemini's response, we should:
- **A. Use response.text directly** (Recommended)
- B. Access response.candidates[0].content.parts[0].text
- C. Check if response.text exists, fallback to candidates structure
- D. Other (please describe)

**Rationale:** The test file and google-genai SDK documentation show response.text is the standard way to get the generated text.

[Answer]: A 

---

## Question 6: Usage metadata field names
Based on the test file, the returned dict's usage_metadata should use:
- **A. "input_tokens", "output_tokens", "total_tokens"** (Recommended)
- B. "prompt_token_count", "candidates_token_count", "total_token_count"
- C. Both sets of names (original + renamed)
- D. Other (please describe)

**Rationale:** Test line 50 expects `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}`. The @traceable decorator needs this format for LangSmith.

[Answer]: A 

---

## Assumptions

1. The GEMINI_API_KEY in .env is valid and has quota remaining.
2. The tenacity library is already installed via pyproject.toml dependencies.
3. The MODEL_NAME constant in gemini_client.py is correct and available.
4. The @traceable decorator automatically reads usage_metadata from the returned dict.
5. Response timing should start before creating the client and end after getting the response.
