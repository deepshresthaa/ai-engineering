# Week 4: Math and Web Search Agent

This command-line agent uses Groq's `openai/gpt-oss-120b` model to choose
between two tools:

- `calculator` evaluates basic arithmetic without executing Python code.
- `web_search` searches the web with Tavily.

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