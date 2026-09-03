import os
from groq import Groq
from dotenv import load_dotenv
from time import sleep

load_dotenv()

my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found!")
client=Groq(api_key=my_api_key)
model="openai/gpt-oss-20b"

JobDescription="""
We are hiring a Backend Python Developer.

Requirements:
- Strong Python
- FastAPI or Django
- PostgreSQL
- Docker
- AWS
- REST APIs
- 2+ years of experience
"""

resume="""
Name: Rahul Sharma

Experience:
3 years as a Software Developer.

Skills:
Python, FastAPI, MySQL, Docker,
REST APIs, Git

Projects:
Built a food delivery backend using
FastAPI and MySQL.

Deployed applications using Docker.
"""

def ask_llm(system_prompt,user_prompt):
    system_message={
        "role":"system",
        "content":system_prompt
    }
    user_message={
        "role":"user",
        "content":user_prompt
    }
    messages=[system_message,user_message]

    response=client.chat.completions.create(model=model,messages=messages)
    answer=response.choices[0].message.content

    return answer

def step1_res_extract(resume):
    print("step 1")
    system_prompt=f"""
    You are a professioinal HR Assisstant.

    Extract the skills from the candidates resume provided.
    Only return the skills no other information. Do not invent any skills by yourself.

    Output Format:
    Skills should be seperated by commas. Just return comma separated skills do no return any other filler information
    """
    user_prompt=f"""
    Extract the skills from this resume
    {resume}
    """
    return ask_llm(system_prompt,user_prompt)


def step2_JD_extract(JobDescription):

    system_prompt=f"""
    You are a professioinal HR Assisstant.

    Extract the skills from the candidates Job description provided.
    Only return the skills no other information. Do not invent any skills by yourself.

    Output Format:
    Skills should be seperated by commas. Just return comma separated skills do no return any other filler information
    """
    user_prompt=f"""
    Extract the skills from this resume
    {JobDescription}
    """

    return ask_llm(system_prompt, user_prompt)

def step3_match(candidate,JobDescription):
    system_prompt="""

    You are a professional HR Assistant.
    Compare the skills of candidate and the skills required in the Job description and evaluate the final score between 1 and 100. Also produce a short verdict about whether the candidate is a good fit for the role.
    """

    user_prompt=f"""
    Compare and match the skills
    Job Description
    {JobDescription}

    Candidate:
    {candidate}
    """

    return ask_llm(system_prompt, user_prompt)



candidate=step1_res_extract(resume)
print("\n20*-")
print(candidate)
print("20*-")

sleep(2) 

jd=step2_JD_extract(JobDescription)

print("\n20*-")
print(jd)
print("20*-")

sleep(2)

score=step3_match(candidate,jd)

print("\n20*-")
print(score)
print("20*-")