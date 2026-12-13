# Requirement verification questions: Module 3b

## Q1: Staff ID pattern matching
When checking if a message names another employee's staff ID, should the guard match only the exact pattern `E` followed by digits (E012, e012), or also catch variations like "employee 012" or "staff 012"?

**Options:**
- A. Match only E followed by digits (case-insensitive): `E012`, `e012`
- B. Also match "employee NNN" and "staff NNN"
- C. Match any mention of a number that happens to be a valid employee ID
- D. Other (please describe)

**Recommended:** A — The tests show `E012`, `e012`, and `E013`, so the pattern is the letter E followed by digits. Matching broader patterns could refuse innocent questions like "Show me 12 of my claims."

**[Answer]:** A (using recommended) A

---

## Q2: State dictionary structure
The LangGraph state needs to track the conversation (contents), the steps, the tool results, and the token counts. Should the state also track which AI call number we're on, or should the model step count the contents list?

**Options:**
- A. Keep `ai_calls` in state; the model step increments it
- B. Count the AI calls by filtering the contents list for role="model"
- C. Track both for redundancy
- D. Other (please describe)

**Recommended:** A — Explicit is clearer than counting, and it matches the test's expectation that `result["ai_calls"]` exists.

**[Answer]:** A (using recommended) A

---

## Q3: When the agent hits the 4-call limit
If the agent stops after 4 AI calls but the model's last call asked for tools (didn't give a text answer), what should the reply be?

**Options:**
- A. Return an empty reply `""`
- B. Return a message like "I ran out of thinking steps. Please contact Finance."
- C. Return the last text the model gave, even if it was from an earlier turn
- D. Other (please describe)

**Recommended:** A — The tests say `result["reply"]` can be `""`, and `handler.py` already has a fallback: it replaces empty replies with `FINANCE_TEAM_REPLY`.

**[Answer]:** A (using recommended) A

---

## Q4: Routing edge logic
After a tool step, the edge should go back to the model. After a model step, the edge should check: if the model asked for tools AND we haven't hit the limit, go to tool step; otherwise END. Should the edge also check for errors (like a tool that failed)?

**Options:**
- A. Check only: tool calls present AND ai_calls < MAX_AI_CALLS
- B. Also check: no tool errors occurred
- C. Continue even if a tool failed; let the model see the error and decide
- D. Other (please describe)

**Recommended:** C — The helpers already wrap tool errors into the result, and the model should see them to answer or try a different tool. Stopping on an error could leave the user with no reply.

**[Answer]:** C (using recommended) C

---

## Q5: Tools list in every AI call
Should we list the tools once at the start and reuse that list, or call `list_tools(session)` before every `call_model()`?

**Options:**
- A. Call `list_tools()` once and reuse the result
- B. Call it before every model call
- C. Hard-code the tool names (search_handbook, get_my_expense_claims)
- D. Other (please describe)

**Recommended:** A — The tools don't change during one message, and calling once is faster. The session is fresh for each message anyway (from `mcp_runtime`).

**[Answer]:** A (using recommended) A

---

## Q6: Assumptions to confirm
Here are the assumptions I'm making. Let me know if any are wrong:

1. **The guard's refusal format** matches what `handler._refusal()` expects: `{"title": "...", "reason": "..."}`.
2. **LangGraph version 1.2.16** supports `StateGraph`, `START`, `END`, and `.add_conditional_edges()` as I know them (I won't add new methods from later versions).
3. **The state keys** `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` are what `handler.py` and the tests expect; I won't rename them.
4. **The staff ID pattern** is exactly one letter E (case-insensitive) followed by digits, nothing else.
5. **Gemini's `Content` objects** from `call_model()` go into the state's `contents` list unchanged, as `model_tools.py` says.

Confirm these are correct, or tell me what to change.

**[Answer]:** All confirmed (using assumptions as stated) 

---
