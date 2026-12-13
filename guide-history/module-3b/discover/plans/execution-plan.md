# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`

**How:** Use a regex to find all staff IDs in the text (pattern `E\d+`, case-insensitive). Check if any found ID is different from `asker_id`. Return `{"title": "Access restricted", "reason": "You can only view your own expense claims."}` if another ID is found, else return `None`.

**Why this order:** The guard is simpler than the agent, and it has no dependencies. Write it first to get one piece working.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`

**How:** 
- Define a TypedDict for state with keys: `contents`, `tools`, `session`, `asker_id`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- Write `model_step(state)`: call `call_model()`, append result to contents, increment `ai_calls`, accumulate tokens, append `ai_step()`, update `reply` if text is present
- Write `tool_step(state)`: for each tool call, call `call_tool()`, record with `tool_step()`, append `tool_reply()` to contents, save to `tool_results`
- Write `route_after_model(state)`: return "tools" if `state["contents"][-1]` has function calls AND `ai_calls < MAX_AI_CALLS`, else return END
- Build the StateGraph: add model_step and tool_step as nodes, add conditional edge from model_step to route_after_model, add edge from tool_step back to model_step
- Initialize state with the user's message, list tools once, compile the graph, invoke it
- Return the result dict

**Why this order:** The agent depends on understanding the state flow. Write it after the guard so we have one success under our belt.

## Tests to Write
None. The locked tests in `tests/test_module3b.py` cover all requirements. If we want to add extra tests (for example, testing the guard with mixed-case IDs like `e012` or testing the agent with zero tool calls), we can add a new file `tests/test_module3b_extra.py`, but it's not required.

## What We Will Not Do
- **Conversation memory:** Not in this module (mentioned in rules)
- **Clarifying questions back to the user:** Full build only
- **YAML allow-list of approved questions:** Full build only
- **Change the given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and the locked test file stay as they are
- **Open MCP connections directly:** We use `session` as given and call tools through `call_tool()`

## Order of Work
1. Write `guard.refusal_for()` in `guard.py`
2. Test the guard with `uv run pytest tests/test_module3b.py -k guard`
3. Write `agent.answer()` in `agent.py` 
4. Test the agent with `uv run pytest tests/test_module3b.py`
5. Run the success criteria checks: the three `ask.py` commands and `check.py`
6. Fix any failures and re-run tests

## Risk and Mitigation
**Risk:** LangGraph's state updates might not propagate if we mutate state in an edge instead of a node.  
**Mitigation:** Follow the rule strictly—only change state inside nodes. The edge only returns a string to choose the next node.

**Risk:** The 4-call limit might stop mid-turn and return an empty reply, confusing the user.  
**Mitigation:** The requirements say to return `""` if we hit the limit, and `handler.py` already has a fallback that replaces `""` with `FINANCE_TEAM_REPLY = "I couldn't answer that here. Please contact the Finance team."`, so the user gets a helpful message.
