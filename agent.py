"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Literal, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as format_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    contents: list[types.Content]
    tools: list[dict]
    session: ClientSession
    asker_id: str
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


async def model_step(state: AgentState) -> AgentState:
    """Call the model with the current conversation and tools."""
    result = await call_model(state["contents"], state["tools"])
    
    # Append the model's reply to the conversation
    state["contents"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Record this step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update reply if the model gave text
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Call the tools the model requested."""
    # Get the last content (should be the model's reply with tool calls)
    last_content = state["contents"][-1]
    
    # Extract tool calls
    tool_calls = [p.function_call for p in last_content.parts if p.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            seconds = round(time.time() - start, 2)
            
            # Record the successful tool call
            state["steps"].append(format_tool_step(call.name, result, seconds))
            state["tool_results"].append({"name": call.name, "data": result})
            
            calls_and_results.append((call, result))
        except Exception as error:
            seconds = round(time.time() - start, 2)
            
            # Record the failed tool call
            state["steps"].append(format_tool_step(call.name, error, seconds))
            state["tool_results"].append({"name": call.name, "data": error})
            
            calls_and_results.append((call, error))
    
    # Append the tool results to the conversation
    state["contents"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: AgentState) -> Literal["tools", "__end__"]:
    """Decide where to go after a model call: to tools or to end."""
    # Get the last content (the model's reply)
    last_content = state["contents"][-1]
    
    # Check if the model asked for tools
    has_tool_calls = any(p.function_call for p in last_content.parts)
    
    # Check if we're under the limit
    under_limit = state["ai_calls"] < MAX_AI_CALLS
    
    # Go to tools if both conditions are true, otherwise end
    if has_tool_calls and under_limit:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # List tools once
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
