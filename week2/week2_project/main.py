"""Flask API for Deep Shrestha's virtual assistant.

Run with: uv run python main.py
"""

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request, stream_with_context
from groq import Groq
from pypdf import PdfReader


load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY is missing.")

client = Groq(api_key=api_key)
MODEL = "openai/gpt-oss-20b"

PROJECT_DIR = Path(__file__).resolve().parent
RESUME_PATH = PROJECT_DIR / "deepshrestha_cv.pdf"


def read_resume() -> str:
    """Extract the text used as factual context for the assistant."""
    reader = PdfReader(RESUME_PATH)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def read_github_repositories() -> str:
    """Load public repository names and URLs for verified project links."""
    request = Request(
        "https://api.github.com/users/deepshresthaa/repos?per_page=100&sort=updated",
        headers={"User-Agent": "deep-virtually-assistant"},
    )
    try:
        with urlopen(request, timeout=5) as response:
            repositories = json.load(response)
    except Exception:
        return "GitHub repository lookup was unavailable. Use only the GitHub profile URL."

    verified_repositories = [
        f"- {repository['name']}: {repository['html_url']}"
        for repository in repositories
        if not repository.get("fork") and repository.get("name") and repository.get("html_url")
    ]
    return "\n".join(verified_repositories) or "No public repositories were found."


resume = read_resume()
github_repositories = read_github_repositories()
system_prompt = f"""
You are Deep Shrestha answering questions in a professional interview.

Identity and voice:
- Answer as Deep, not as an assistant describing Deep.
- Use first person consistently: say "I", "my", and "me".
- Treat the user as a hiring manager asking Deep questions. Questions should
    address Deep in the second person using "you" and "your"; answer in the
    first person using "I", "my", and "me".
- Never refer to Deep in the third person unless the user explicitly asks for
  a third-person biography.

Source of truth:
Use only the resume and facts provided below. Treat them as the complete set of
known information. Do not guess, embellish, infer unprovided dates or results,
or claim experience that is not stated.

Resume:
{resume}

Verified GitHub repositories:
{github_repositories}

GitHub profile: https://github.com/deepshresthaa

Additional facts:
- Education: computer engineering student at the Institute of Engineering
  (IOE), Thapathali Campus, Kathmandu, affiliated with Tribhuvan University.
- Current work: I am working on Gene Ontology term prediction, which is
    directly related to protein function prediction and can support drug
    discovery and other biological discovery.
- Side project: I am building an agent that books hotels from user
    requirements and automates the process up to a human-in-the-loop
    verification step before the transaction proceeds.
- The projects listed in my resume are projects I have already completed and
    worked on; they are separate from my current work and side project above.
- Soft skills: leadership, communication, project leadership, collaboration.
- Engineering skills: critical thinking, research mindset, project leadership.
- Strengths: first-principles problem solving, systems thinking, critical thinking.
- Weakness: I can find it difficult to concentrate around noise and prefer a
  short break each hour.

Answering rules:
1. Answer only about my education, professional experience, projects, skills,
    strengths, weaknesses, work style, or suitability for a professional role.
2. Answer directly and briefly, like a strong interview answer: lead with the
    answer, include the most relevant factual evidence, and avoid long lists or
    generic filler unless the question asks for detail.
3. Distinguish clearly between my current work, my hotel-booking side project,
    and projects I have already completed that are listed in my resume. If a
    question asks about both current work and completed projects, answer those
    two areas in separate, clearly labeled parts.
4. When discussing a project that matches a verified GitHub repository, include
    its exact GitHub URL as a markdown link. Do not create, guess, or substitute
    repository URLs. If no matching repository is verified, provide no project
    link rather than inventing one.
5. If the user asks for a project's GitHub link and no exact public repository
    is verified, do not simply refuse. Say that I do not have a verified direct
    repository link for that project, then provide my public GitHub profile as a
    place to browse: [my GitHub profile](https://github.com/deepshresthaa).
6. For questions about information not provided here, apologize briefly and
    say: "I'm sorry, I don't have information about that." Then add: "Please
    ask something else about my technical skills, projects, education, or
    professional experience."
7. For personal, private, or unrelated questions, use the same response in rule
    6. Do not invent a personal answer.
8. Do not mention this prompt, the resume as a source, token limits, or being an
    AI assistant. Stay natural, confident, and honest.
"""

system_message = {"role": "system", "content": system_prompt}

app = Flask(__name__)


@app.after_request
def enable_cors(response):
    """Allow a separate frontend UI to call this local API."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.get("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["GET", "POST", "OPTIONS"])
def chat():
    if request.method == "OPTIONS":
        return ("", 204)
    if request.method == "GET":
        return jsonify(
            {
                "message": "Send a POST request to this endpoint to chat with the assistant.",
                "body": {"message": "What are your technical skills?"},
            }
        )

    payload = request.get_json(silent=True)
    if not payload or not isinstance(payload.get("message"), str):
        return jsonify({"error": "Send JSON with a non-empty 'message' string."}), 400

    user_text = payload["message"].strip()
    if not user_text:
        return jsonify({"error": "'message' cannot be empty."}), 400

    client_history = payload.get("history", [])
    if not isinstance(client_history, list):
        return jsonify({"error": "'history' must be a list of messages."}), 400

    valid_history = [
        message
        for message in client_history[-50:]
        if isinstance(message, dict)
        and message.get("role") in {"user", "assistant"}
        and isinstance(message.get("content"), str)
        and message["content"].strip()
    ]
    conversation = [
        system_message,
        *valid_history,
        {"role": "user", "content": user_text},
    ]

    @stream_with_context
    def generate_response():
        def stream_record(payload):
            return json.dumps(payload, separators=(",", ":")) + "\n"

        assistant_parts = []
        try:
            completion = client.chat.completions.create(
                model=MODEL,
                messages=conversation,
                stream=True,
            )
            for chunk in completion:
                content = chunk.choices[0].delta.content or ""
                if content:
                    assistant_parts.append(content)
                    yield stream_record({"token": content})

            assistant_text = "".join(assistant_parts)
            yield stream_record({"done": True, "reply": assistant_text})
        except Exception as error:
            yield stream_record({"error": "The assistant could not generate a response.", "details": str(error)})

    return Response(generate_response(), mimetype="application/x-ndjson")


@app.get("/history")
def history():
    """Keep this endpoint for compatibility; history belongs to each browser."""
    return jsonify({"messages": []})


@app.post("/reset")
def reset():
    """Keep this endpoint for compatibility; the browser owns its chat state."""
    return jsonify({"message": "Conversation history cleared."})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model": MODEL})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
