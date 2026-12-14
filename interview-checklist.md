# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.
Module 6-
The system has a chat frontend, server, handle() function, AI agent, and specialized tools. Each part has a separate responsibility, making the system modular, easier to test, and more secure. I avoided unnecessary components to keep the architecture simple.
Module 1-
My project uses a modular architecture , each with its own respective responsibilities , tasks to perform and testing is done to make sure no two tasks mix up causing any unnecessary errors.
Module 3a-
Module 3a adds an MCP tool called get_my_expense_claims in server.py. It reads expense claims, filters them using the authenticated employee ID, sorts them by date, and returns JSON. Each part has a specific responsibility.
Module 3b-
Module 3b connects the guard and AI agent using LangGraph. The guard handles access restrictions, while the agent manages AI calls and tool execution through separate nodes.
2.
Module 2-
My system uses RAG to retrieve relevant policy documents before generating an answer. The function validates generated rule IDs against retrieved IDs, preventing hallucinated IDs like FIN-099. I also use evaluation tests to measure answer correctness
3.
Module 5-
The agent cannot access arbitrary employee IDs or approve claims independently. Restrictions are enforced through the claims tool, refusal checks before AI calls, a 4-call limit, and manager approval. Only authorized decisions can update claim status.
Module 4-
Claims cannot be automatically approved if they violate financial rules. Module 4 checks meal limits, expense age, and duplicate claims before deciding.
Module 3a-
The agent cannot choose whose expense claims to access because the tool has no input parameters. It gets asker_id from the request context, ensuring employees can only see their own claims.
Module 3b-
The agent cannot access another employee's claims. Regex in guard.py detects other employee IDs and refuses the request before any AI call. A four-call limit prevents excessive model calls.
4.
Module 1-
If the API fails, my system retries up to 3 times, using exponential backoff. If all retries fail, it displays an apology message instead of crashing.
5.
Module 3a-
The system uses only provided synthetic employee and expense data. API keys are stored in .env, and the employee ID comes from authenticated request metadata, not the user's message.
Module 1-
Only dummy employee and claims data is sent to the model to avoid exposing real personal information. API keys are stored securely in .env, and the employee ID is taken from the authenticated session, not the user's message.
6.
Module 5-
I use a relevance-based search algorithm to find the closest matching policy passages. I also use sets/lists to track valid rule IDs and remove fabricated IDs. For approvals, a conditional SQL UPDATE ensures first-click-wins.
Module 4-
I used a Python set of normalized vendor and expense-date tuples for efficient duplicate detection.
Module 2-
My system uses vector embeddings and similarity search to find relevant document passages. It compares the user's query with stored passages, ranks them by relevance and retrieves the closest matches.
Module 3b-
I used a LangGraph StateGraph to manage the workflow. It maintains state using a dictionary-like structure and uses conditional edges to decide whether to execute a tool or end the process.
7.
Module 6-
I measure token usage, response time, and API cost for each answer. I use LangSmith and the evaluation report to track cost and latency. Module 3b may need two or three AI calls because it involves multiple reasoning and tool-execution steps.
Module 4-
The cost and latency depend on AI calls and token usage. LangSmith helps track both, while Module 4's rule checks run locally without additional AI calls.
Module 3a-
The cost and latency depend on the number of AI calls and tokens used. I measure them using LangSmith, which tracks token usage, execution time, and cost.
Module 1-
The cost depends on the input and output tokens used, while latency depends on the number of AI calls and API response time. I track token usage, response time, and cost using LangSmith to monitor performance.
Module 3b-
An answer may require two or three AI calls: selecting a tool, processing its result, and generating the final response. LangSmith tracks token usage, cost, and latency.
8.
Module 6-
I built the project module by module, covering the chat interface, backend, AI agent, policy retrieval, claim processing, secure approvals, and evaluations. I followed Kiro's guidance, maintained Git tags, tested each module, and documented decisions in guide-history.
Module 5-
I built the project module by module, implementing the chat interface, backend, AI agent, policy retrieval, claim handling, and secure manager approvals. I used Kiro's guidance and recommendations, tested each module, maintained Git tags, and documented my implementation decisions in guide-history.
Module 4-
I implemented decide_claim() in claim_rules.py, covering FIN-001, FIN-003, and FIN-008, with vendor normalization, duplicate detection, and final approval decisions.
Module 3b-
I implemented refusal_for() in guard.py and answer() in agent.py. I used regex for access control and LangGraph for managing state, AI calls, tool execution, and the four-call limit.
Module 3a-
In Module 3a, I built the get_my_expense_claims MCP tool in server.py. I used Python's CSV module, employee-ID filtering, date sorting, JSON responses, and logging, while keeping the provided tests and data files unchanged.
Module 1-
I built FinnacleDesk module by module, implementing features, testing them, and committing my progress using Git. I used Kiro's guidance and notes in guide-history, but reviewed its suggestions and made my own decisions rather than blindly accepting them.
Module 2-
I built the project incrementally across six modules, implementing the application, RAG pipeline, AI agent, tools, business rules and evaluations. I used Kiro for development assistance, Git tags to track progress and guide-history to document decisions. I also reviewed and challenged AI-generated recommendations rather than blindly accepting them.
