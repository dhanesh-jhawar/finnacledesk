# Requirements: Module 3b — The Guard and the Agent

## Goal
Add two guardrails to FinnacleDesk: a pre-flight guard that refuses questions about other employees' data before any AI call, and an agent loop with a hard limit on AI calls to prevent runaway costs.

## Functional Requirements

### FR1: The Guard — Privacy Filter
`guard.refusal_for(text, asker_id)` examines the message text and refuses it if it names another employee's staff ID.

- **Staff ID pattern:** One letter E (case-insensitive) followed by digits: `E012`, `e012`, `E017`.
- **Refusal condition:** The message contains a staff ID that is NOT the asker's own ID.
- **Return value:** `{"title": "...", "reason": "..."}` for a refusal, or `None` to allow the message through.
- **Examples:**
  - Asker E017 asks "Show me E012's claims" → refused (names E012)
  - Asker E017 asks "What is the status of my last claim?" → allowed (no other ID)
  - Asker E017 asks "Show me E017's claims" → allowed (their own ID)

**How it's tested:** `test_the_guard_refuses_another_employees_id` checks three variations; `test_the_guard_lets_through_no_id_or_the_askers_own` checks three allowed cases; `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms zero AI calls and zero tool calls for a refusal.

### FR2: The Agent — LangGraph Loop
`agent.answer(session, text, asker_id)` is a LangGraph StateGraph with three parts:

1. **Model step (node):** Calls `call_model(contents, tools)` with the conversation so far. Appends Gemini's reply to `contents`. Records the step with `ai_step()`. Increments `ai_calls`. Accumulates tokens. Updates `reply` if the model gave text.

2. **Tool step (node):** For each tool call in the last model reply, calls `call_tool(session, name, arguments, asker_id)` and records the step with `tool_step()`. Appends the tool results to `contents` with `tool_reply()`. Saves tool results to `tool_results` for handler.py's citation logic.

3. **Routing edge (conditional):** After the model step, go to the tool step if the model asked for tools AND `ai_calls < MAX_AI_CALLS`; otherwise END. After the tool step, go back to the model step.

**State dictionary:**
- `contents`: list of Gemini `Content` objects (the conversation)
- `tools`: list of tool schemas (fetched once with `list_tools()`)
- `reply`: the final text answer (empty string if the agent hit the limit)
- `steps`: list of `{"kind": ..., "title": ..., ...}` dicts, in order
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: cumulative usage
- `tool_results`: list of `{"name": ..., "data": ...}` for handler.py
- `session`, `asker_id`: passed through for tool calls

**Initial state:** `contents` starts with one user message: `[types.Content(role="user", parts=[types.Part(text=text)])]`

**How it's tested:** `test_the_agent_calls_the_tool_then_answers` checks the reply and that the tool ran; `test_the_steps_are_in_the_order_they_happened` checks step order; `test_the_tokens_are_added_up` checks cumulative tokens.

### FR3: The Agent — Cost Guardrail
The agent stops after at most 4 AI calls for one message, even if the model keeps asking for tools.

- **Enforcement:** The routing edge checks `ai_calls < MAX_AI_CALLS` before allowing another model call.
- **Consequence:** If the limit is hit mid-loop, the agent returns whatever reply it has so far (possibly empty). `handler.py` replaces an empty reply with `FINANCE_TEAM_REPLY`.

**How it's tested:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and confirms `ai_calls <= 4`.

## Guardrails (What Must Never Happen)

### GR1: Privacy — No Cross-Employee Data Access
A question about another employee's claims must never reach the AI model or any tool.

**Enforcement in code:** `guard.refusal_for()` runs before `agent.answer()` (already wired in `handler.py`). If the guard returns a refusal, `handler.handle()` returns immediately with a refusal step and no AI call.

**How it's tested:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the fake model's `.calls` counter stays at 0 and the steps list contains only one "refusal" step.

### GR2: Cost — No Runaway AI Loops
A confused or misbehaving model must not make unlimited AI calls.

**Enforcement in code:** The routing edge checks `ai_calls < MAX_AI_CALLS` (where `MAX_AI_CALLS = 4`) before routing to the model step. After the 4th call, the edge goes to END.

**How it's tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times and confirms the agent stops at 4.

## Non-Requirements (Out of Scope)
- Conversation memory across messages (mentioned in rules; will be in the full build)
- Asking clarifying questions back to the user (full build only)
- An allow-list of questions in YAML (full build only)
- Validating that the asker_id exists in employees.csv (already done in `handler.py`)

## Success Criteria
1. `uv run pytest tests/test_module3b.py` — all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, steps show no AI call and no tool call
5. `uv run check.py` — every line passes
