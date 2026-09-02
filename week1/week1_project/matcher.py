"""LLM-backed resume extraction and job-fit evaluation."""
import json
import os
from typing import BinaryIO
from docx import Document
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader

MODEL = "openai/gpt-oss-120b"

class JobDescription(BaseModel):
    role: str = "Not specified"
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    education_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)

class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)

class Evaluation(BaseModel):
    candidate_name: str | None = None
    score: float = Field(ge=0, le=100)
    verdict: str
    matching_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    experience_requirement_met: bool | None = None
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)

class UnsupportedResumeError(ValueError):
    pass

def extract_resume_text(file: BinaryIO, extension: str) -> str:
    try:
        if extension == ".pdf":
            return "\n".join(page.extract_text() or "" for page in PdfReader(file).pages)
        if extension == ".docx":
            document = Document(file)
            paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
            cells = [cell.text for table in document.tables for row in table.rows for cell in row.cells if cell.text.strip()]
            return "\n".join(paragraphs + cells)
    except Exception as exc:
        raise UnsupportedResumeError("The resume could not be read. Upload a valid PDF or DOCX file.") from exc
    raise UnsupportedResumeError("Resume must be a PDF or DOCX file.")

class ResumeMatcher:
    def __init__(self, client: Groq, model: str = MODEL):
        self.client, self.model = client, model

    @classmethod
    def from_environment(cls) -> "ResumeMatcher":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not configured on the server.")
        return cls(Groq(api_key=api_key))

    def _json_completion(self, system: str, user: str) -> dict:
        response = self.client.chat.completions.create(
            model=self.model, messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError("The model returned an empty response.")
        return json.loads(content)

    def parse_job_description(self, text: str) -> JobDescription:
        system = "Extract factual job requirements. Return only JSON matching this schema: " + json.dumps(JobDescription.model_json_schema()) + ". Do not invent requirements."
        return JobDescription(**self._json_completion(system, f"Job description:\n{text}"))

    def parse_resume(self, text: str) -> Resume:
        system = "You are a precise resume parser. Return only JSON matching this schema: " + json.dumps(Resume.model_json_schema()) + ". Extract skills throughout the document, include internships as experience, and never invent information."
        return Resume(**self._json_completion(system, f"Resume:\n{text}"))

    def evaluate(self, job_description_text: str, resume_text: str) -> Evaluation:
        job, resume = self.parse_job_description(job_description_text), self.parse_resume(resume_text)
        system = "You are an objective HR recruiter. Evaluate only evidence in the structured job and resume. Return only JSON matching this schema: " + json.dumps(Evaluation.model_json_schema()) + ". Score from 0 to 100. Explain the score in verdict. For low scores, give actionable missing qualifications in improvements. For high scores, identify concrete strengths."
        user = f"JOB:\n{job.model_dump_json(indent=2)}\n\nRESUME:\n{resume.model_dump_json(indent=2)}"
        result = Evaluation(**self._json_completion(system, user))
        return result.model_copy(update={"score": round(result.score, 1), "candidate_name": result.candidate_name or resume.name})
