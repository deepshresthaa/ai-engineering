"""Flask API entry point for the resume matcher."""
import os
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge
from matcher import ResumeMatcher, UnsupportedResumeError, extract_resume_text

load_dotenv()
ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.post("/evaluate")
    def evaluate():
        job_description = request.form.get("job_description", "").strip()
        resume_file = request.files.get("resume")
        if not job_description:
            return jsonify({"error": "job_description is required."}), 400
        if resume_file is None or not resume_file.filename:
            return jsonify({"error": "A resume file is required."}), 400
        extension = os.path.splitext(resume_file.filename)[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            return jsonify({"error": "Resume must be a PDF or DOCX file."}), 400
        try:
            resume_text = extract_resume_text(resume_file.stream, extension)
            if not resume_text.strip():
                return jsonify({"error": "No readable text was found in the resume."}), 400
            result = ResumeMatcher.from_environment().evaluate(job_description, resume_text)
            return jsonify(result.model_dump())
        except UnsupportedResumeError as exc:
            return jsonify({"error": str(exc)}), 400
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 500
        except Exception:
            app.logger.exception("Resume evaluation failed")
            return jsonify({"error": "Unable to evaluate the resume. Please try again."}), 502

    @app.errorhandler(RequestEntityTooLarge)
    def file_too_large(_error):
        return jsonify({"error": "Resume must be smaller than 10 MB."}), 413
    return app

app = create_app()
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
