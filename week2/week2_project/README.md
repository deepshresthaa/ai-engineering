## Deep, virtually

A Flask-backed React chat interface for asking about Deep Shrestha's education,
projects, skills, and professional experience.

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

Every `/chat` call appends the UI message as a `user` role and the model reply as
an `assistant` role after streaming completes. The next model call receives the
system prompt plus all that history, so follow-up questions retain context.
History is held only in memory and is cleared when the server restarts.
