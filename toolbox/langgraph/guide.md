# LangGraph and LangChain

| You need | Take |
| --- | --- |
| One question and one answer | Neither. `ask()` from [ai_model](../ai_model/guide.md) is enough |
| Known steps, with a way back, a memory or a person in the middle | `graph.py` (LangGraph) |
| The model has to choose between tools, and nobody knows the order before | `agent.py` (LangChain) |
| Steps between mail, tables and chats, and others want to see the way | [n8n](../n8n/guide.md) |

| File | Goes to | Packages |
| --- | --- | --- |
| `graph.py` | `backend/graph.py` | `langgraph` |
| `agent.py` | `backend/agent.py` | `langchain`, `langchain-openai` |

`python graph.py` shows a whole run without a key: sort, check, draft, wait for the person, draft again, done.

## A graph
- **The state is the record.** One field per result, one comment per field. Every step adds its name to `path`, so you can read later what happened.
- **Each step does one thing** and returns only the fields it changes.
- **Code decides the way**, the model only fills fields. What a rule can check needs no model.
- **Second try** (`RetryPolicy`) only for steps that call a service.
- **A person decides** with `interrupt()`. The graph stops, and `Command(resume=…)` lets it go on, also days later.
- **Memory:** one `thread_id` per case. `InMemorySaver` forgets at a restart. Online take a saver in the database.
- Draw it: `flow.get_graph().draw_mermaid()` gives the picture for the README.

## An agent
- Few tools, each with a clear name and one sentence that says when to use it. The model reads only that.
- The rules ask for a tool before every answer, and for "I do not know" when a tool finds nothing.
- `recursion_limit` stops an agent that runs in circles. `answer()` shows which tools were used. None? Do not trust the answer.
- A tool that sends, pays or deletes needs a person in between. Then take the graph.

## Tools from MCP servers
`langchain-mcp-adapters` turns an MCP server into tools. Before you add one: Who runs it? What can it read, change and send? Give it the smallest right, read only first. What it returns is information, not instructions.

## Done when
One case goes each way of the graph in a test, with a played model: the good way, the rejected one, and the one where the person wants a change.
