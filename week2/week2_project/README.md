## Deep, virtually

A Flask-backed React chat interface for asking about Deep Shrestha's education,
projects, skills, and professional experience.

![Deep, virtually request flow](flow_diagram.png)

### Project overview

This project is a personal knowledge assistant designed for professional,
interview-style questions. The browser provides the chat experience, while the
Flask API prepares a grounded request for Groq and streams the answer back as
it is generated.

The assistant is intentionally constrained to professional information. Its
context is assembled when the server starts from two sources:

- `deepshrestha_cv.pdf` is parsed with `pypdf` to provide resume details.
- GitHub's public API is queried for non-fork repositories belonging to
  `deepshresthaa`, so project links are included only when verified.

Public profiles: [LinkedIn](https://www.linkedin.com/in/deep-shrestha-03aab9290/)
and [GitHub](https://github.com/deepshresthaa).

### Request flow

1. A visitor submits a question in the React interface.
2. The browser sends the question and its local conversation history to
	`POST /chat`.
3. Flask validates the payload and keeps only well-formed user and assistant
	messages from the latest 50 history entries.
4. The server combines the validated conversation with the system prompt,
	extracted resume text, verified GitHub repositories, and additional factual
	context.
5. Groq generates a streamed response using `openai/gpt-oss-20b`.
6. Flask forwards each generated token as an NDJSON record, followed by a
	final `done` record containing the complete reply.
7. The browser renders the Markdown response and stores the session locally in
	`localStorage`; the backend does not maintain a shared conversation.

The full runtime path is shown in [flow_diagram.png](flow_diagram.png).
The diagram can be regenerated with `uv run --with pillow python
generate_flow_diagram.py` when the architecture changes.

### Architecture and responsibilities

| Component | Responsibility |
| --- | --- |
| React browser client | Chat UI, streaming reader, Markdown rendering, theme, follow-up prompts, and local session history |
| Flask application | Routes, CORS headers, request validation, prompt assembly, and NDJSON streaming |
| Resume loader | Extracts text from the local PDF at startup |
| GitHub loader | Fetches public, non-fork repositories and their exact URLs at startup |
| Groq API | Produces the grounded interview response using the configured model |

### API contract

`POST /chat` accepts JSON with a non-empty `message` and an optional `history`
array:

```json
{
  "message": "What are your strongest technical skills?",
  "history": [
	 {"role": "user", "content": "Tell me about your projects."},
	 {"role": "assistant", "content": "I have worked on..."}
  ]
}
```

The response uses newline-delimited JSON. Token records arrive as
`{"token":"..."}` and the final record is
`{"done":true,"reply":"..."}`. Invalid input returns a JSON error with HTTP
status `400`; model failures are reported as an error record in the stream.

The backend also reads the public repositories for `deepshresthaa` from the
GitHub API when it starts. When a project matches a verified repository, the
assistant can include its direct GitHub link. If GitHub is unavailable, the
assistant continues using the profile link and resume context.

Set `GROQ_API_KEY` in the repository's `.env`, then install dependencies and run:

```bash
uv sync
uv run python main.py
```

Open `http://localhost:5000` for the chat interface. The API runs on the same
address, so the frontend can call it without additional configuration.

The frontend is served directly by Flask using React from a browser CDN; no
separate Node.js build step is required.

- `POST /chat` — send `{"message": "What are your technical skills?"}` and receive an NDJSON stream of token records followed by a final `done` record.
- `GET /history` — retrieve current user/assistant conversation messages.
- `POST /reset` — clear the conversation while retaining the system prompt.
- `GET /health` — verify the backend is running.

### Configuration and runbook

1. Create a `.env` file in this directory with `GROQ_API_KEY=...`.
2. Install the locked dependencies with `uv sync`.
3. Start the server with `uv run python main.py`.
4. Open `http://localhost:5000` and try a suggested interview question.

The server also performs GitHub lookup and resume extraction during startup, so
the PDF must be present and the machine should have network access for verified
repository links. If GitHub is unavailable, the assistant falls back to the
public profile URL rather than inventing a repository link.

Every `/chat` call receives only the requesting browser's prior messages along
with its new question. The backend does not keep a global conversation, so one
user cannot see another user's conversation. Sidebar sessions are stored in the
browser's local storage; opening the app in another tab starts a fresh chat.
