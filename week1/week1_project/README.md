# Resume Match Analyzer

An AI-powered resume screening application that helps applicants understand how closely their resume matches a role before they apply.

The user uploads a PDF or DOCX resume and pastes a job description. The application returns a match percentage, a clear verdict, matched skills, missing skills, strengths, and actionable improvements.

## Problem it solves

Applicants often find it difficult to tell whether their resume highlights the skills and experience a job requires. Reading every requirement manually is slow and easy to miss.

Resume Match Analyzer compares the candidate's documented qualifications against the role requirements and explains *why* the fit is strong or weak. It is designed to support resume improvement, not to make an automated hiring decision.

## How it works

```mermaid
flowchart LR
    A[Applicant] -->|Uploads PDF/DOCX\nand pastes job description| B[Streamlit frontend]
    B -->|Multipart POST /evaluate| C[Flask API]
    C --> D{Validate input}
    D -->|Invalid file, missing text,\nor file over 10 MB| E[Clear error response]
    D -->|Valid request| F[Resume text extractor]
    F -->|PDF: PyPDF\nDOCX: python-docx| G[Groq LLM]
    G --> H[Extract job requirements]
    G --> I[Parse resume details]
    H --> J[Fit evaluation]
    I --> J
    J -->|Score, verdict, skills,\nstrengths, improvements| C
    C -->|JSON response| B
    B --> K[Applicant sees feedback]
```

### Evaluation flow

1. The frontend sends the uploaded resume and job description to the backend.
2. Flask validates that the resume is a readable PDF or DOCX under 10 MB.
3. The backend extracts resume text.
4. Groq parses the job description into requirements and the resume into skills, education, projects, and experience.
5. Groq compares only the extracted evidence and produces a score from 0–100 with explanatory feedback.
6. Streamlit presents the result in a simple applicant-facing interface.

## Features

- PDF and DOCX resume uploads
- Free-text job-description input
- Match score from 0–100%
- Short, evidence-based verdict
- Matching and missing skills
- Strengths for strong matches
- Resume-improvement suggestions for weaker matches
- API validation for missing inputs, unsupported file types, unreadable files, and oversized uploads

## Tech stack

| Area | Technology | Purpose |
| --- | --- | --- |
| Frontend | Streamlit | Collects resume and job description; displays the evaluation |
| Backend | Flask | Provides the `/health` and `/evaluate` REST endpoints |
| AI model | Groq (`openai/gpt-oss-120b`) | Extracts structured information and evaluates job fit |
| PDF extraction | PyPDF | Reads text from PDF resumes |
| DOCX extraction | python-docx | Reads paragraphs and tables from Word resumes |
| Data validation | Pydantic | Defines and validates structured job, resume, and evaluation data |
| Configuration | python-dotenv | Loads `GROQ_API_KEY` from a local environment file |
| Dependency management | uv | Installs reproducible locked dependencies |

## Project structure

```text
week1_project/
├── main.py             # Flask API and upload validation
├── matcher.py          # Text extraction, LLM parsing, and evaluation logic
├── streamlit_app.py    # Applicant-facing Streamlit interface
├── pyproject.toml      # Python dependencies
├── uv.lock             # Locked dependency versions
└── README.md
```

## API response

`POST /evaluate` accepts `multipart/form-data` with:

- `resume`: a `.pdf` or `.docx` file
- `job_description`: the pasted job-description text

Example successful response:

```json
{
  "candidate_name": "Deep Shrestha",
  "score": 82.5,
  "verdict": "Strong fit due to relevant Python and cloud project experience.",
  "matching_skills": ["Python", "AWS", "SQL"],
  "missing_skills": ["Docker"],
  "experience_requirement_met": true,
  "strengths": ["Relevant backend projects", "Cloud experience"],
  "improvements": ["Add Docker experience if applicable"]
}
```

## Run locally

### Prerequisites

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- A Groq API key

Create a `.env` file in this directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Install dependencies:

```powershell
uv sync
```

Start the Flask API in one terminal:

```powershell
uv run python main.py
```

Start the Streamlit frontend in a second terminal:

```powershell
uv run streamlit run streamlit_app.py
```

Open the local Streamlit URL shown in the terminal, normally `http://localhost:8501`.

## Privacy and responsible use

- Do not commit real resumes, API keys, or other personal data to GitHub.
- Uploaded resumes are sent to the configured Groq model for evaluation.
- The score is AI-generated guidance, not a guarantee of hiring suitability or an automated hiring decision.
- Review the output before using it to revise a resume or make any decision.

