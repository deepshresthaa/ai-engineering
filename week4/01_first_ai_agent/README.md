# Week 4: Math and Web Search Agent

This command-line agent uses Groq's `openai/gpt-oss-120b` model to answer
arithmetic and web-search questions. The model chooses which of the two tools
to call:

- `calculator` evaluates basic arithmetic without executing Python code.
- `web_search` searches the web with Tavily.

## Architecture

```mermaid
flowchart TD
    U[1. User enters a question] --> CLI[2. Command-line interface<br/>main]
    CLI --> AGENT[3. Agent orchestration<br/>run_agent]
    AGENT --> PROMPT[4. System prompt and tool definitions]
    PROMPT --> ROUTER[5. Groq API<br/>openai/oss-120b selects one tool]
    ROUTER -->|calculator call| CALC[6a. Safe calculator<br/>AST-based arithmetic]
    ROUTER -->|web search| SEARCH[6b. Tavily client]
    SEARCH --> WEB[7. Web search results]
    CALC --> RESULT[8. Tool result]
    WEB --> RESULT
    RESULT -->|9. Return result to agent| AGENT
    AGENT --> FINAL[10. Groq API generates final answer]
    FINAL -->|11. Print answer| CLI
    CLI -->|Next question| U

    ENV[Repository .env<br/>GROQ_API_KEY and TAVILY_API_KEY] -. credentials .-> AGENT
    ENV -. TAVILY_API_KEY .-> SEARCH
```

### Request lifecycle

1. `main()` displays the prompt, reads a question, and passes it to `run_agent()`.
   It continues until the user enters `exit` or `quit`.
2. `run_agent()` creates the Groq client and sends the question, system prompt,
   and the two tool definitions to `openai/oss-120b`. Tool calling is required,
   and parallel tool calls are disabled so the model selects exactly one tool.
3. `_run_tool()` parses the model's JSON arguments, checks that they have the
   expected shape, and dispatches to `calculator()` or `web_search()`.
4. `calculator()` parses the expression as Python's abstract syntax tree (AST)
   and evaluates only supported numeric operators. It does not use `eval()`;
   unsupported syntax, oversized expressions, and invalid results are rejected.
   `web_search()` calls Tavily and serializes its search results.
5. The selected tool's response is added to the conversation as a tool result.
   A second Groq request asks the model to turn that result into a user-facing
   answer. Tool calling is disabled for this final request.
6. `run_agent()` returns the answer to `main()`, which prints it.

### Components

| Component | Responsibility |
| --- | --- |
| `main()` | Interactive command-line input/output and exit handling. |
| `run_agent()` | Coordinates the model's tool selection, tool execution, and final response. |
| `SYSTEM_PROMPT` | Guides tool selection and tells the model how to use tool results. |
| `TOOLS` | Defines the `calculator` and `web_search` names, descriptions, and JSON argument schemas sent to Groq. |
| `_run_tool()` | Validates tool arguments and dispatches the selected function. |
| `calculator()` | Safely evaluates basic arithmetic using an AST allowlist. |
| `web_search()` | Queries Tavily and returns search results to the agent. |
| `.env` | Supplies `GROQ_API_KEY` and `TAVILY_API_KEY` without placing credentials in source code. |

The selected tool's result is sent back to the model to produce the final
answer. API credentials are loaded from the repository-root `.env` file:

```dotenv
GROQ_API_KEY=...
TAVILY_API_KEY=...
```

From this directory, install dependencies and start the agent:

```powershell
uv sync
uv run python 01_first_ai_agent.py
```

Enter a math or web-search question at the prompt. Type `exit` or `quit` to
stop.