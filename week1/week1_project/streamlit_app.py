"""Streamlit user interface for the resume matcher API."""
import os
import requests
import streamlit as st

API_URL = os.getenv("RESUME_MATCHER_API_URL", "http://127.0.0.1:5000/evaluate")
st.set_page_config(page_title="Resume Match Analyzer", page_icon="📄")
st.title("Resume Match Analyzer")
st.write("Upload your resume and paste the job description to receive a percentage score and feedback.")
with st.form("resume_match_form"):
    resume = st.file_uploader("Resume (PDF or DOCX, up to 10 MB)", type=["pdf", "docx"])
    job_description = st.text_area("Job description", height=260, placeholder="Paste the complete job description here...")
    submitted = st.form_submit_button("Evaluate match", type="primary")
if submitted:
    if not resume or not job_description.strip():
        st.error("Please upload a resume and provide a job description.")
    else:
        with st.spinner("Reading your resume and evaluating the match..."):
            try:
                response = requests.post(API_URL, data={"job_description": job_description}, files={"resume": (resume.name, resume.getvalue(), resume.type)}, timeout=120)
                payload = response.json()
                if not response.ok:
                    st.error(payload.get("error", "Evaluation failed."))
                else:
                    st.metric("Match score", f"{payload['score']}%")
                    st.subheader("Verdict")
                    st.write(payload["verdict"])
                    left, right = st.columns(2)
                    with left:
                        st.subheader("Strong-fit evidence")
                        st.write("• " + "\n• ".join(payload["strengths"]) if payload["strengths"] else "No specific strengths identified.")
                        st.subheader("Matching skills")
                        st.write(", ".join(payload["matching_skills"]) or "None identified")
                    with right:
                        st.subheader("How to improve")
                        st.write("• " + "\n• ".join(payload["improvements"]) if payload["improvements"] else "No major gaps identified.")
                        st.subheader("Missing skills")
                        st.write(", ".join(payload["missing_skills"]) or "None identified")
                    if payload.get("experience_requirement_met") is not None:
                        st.caption(f"Experience requirement met: {'Yes' if payload['experience_requirement_met'] else 'No'}")
            except requests.RequestException:
                st.error("Could not reach the API. Start Flask first with: python main.py")
