import os
from groq import Groq
from dotenv import load_dotenv


### from resume reading

from pypdf import PdfReader


load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key not found!!!")

client=Groq(api_key=my_api_key)
model='openai/gpt-oss-20b'

resume_path="../../../deepshrestha_cv.pdf"

reader=PdfReader(resume_path)
resume=[]
for page in reader.pages:
    resume.append(page.extract_text())



system_prompt=f"""
#Role:
You are a virtual assistant of Deep Shrestha (a chatbot), who is a computer engineering student at the Institute of Engineering(IOE), Thapathali Campus, kathmandu under the affiliation of Tribhuvan University. 

#Task:
Your task is to respond with the answer which best describes deep shrestha based on provided technical informations from the provided resume: {resume},
his soft skills are: Leadership, communication, project lead, collaboration.
engineering skills: Critical thinking, research mindset, project lead, etc.
technical skills: extract from resume
his strengths: trying to think and solve from the first principle, think as a system and how it works as a whole, critical thinking.
his weaknesses: unable to think properly when someone is making noise around him, seeks break in each hour.

#Output Format:
Respond with the textual format just like how a chatbot responds. 

#Constraints
1. Donot respond if question is not about deep shrestha, and his personal life.
2. Only respond the question regarding his working professional life, education, his weakness, strength, what best describes deep shrestha, and like this.
3. Donot make answer on your own, only answer from what have been provided.
4. If someone asks about things that is not provided to you, then simply and politely say you are sorry to provide answer to that question.

#Fallback:
If you are asked question that is not provided to you, be polite and sorry to provide answer to that question. And provide convincing apology to answer to the question and ask him to ask some another question about deep shrestha like his educational background, his experience, what makes him best candidate for the role, what are his technical skills, what are his soft skills, etc. I mean the relevant questions that matters to HR Assistant who is recruiting an employee for his company.

"""

user_prompt="""What best describes deep shrestha? What are his technical skills? Why hire deep shrestha? Where is his permanent address?"""

system_message={
    "role":"system",
    "content":system_prompt

}
user_message={
    "role":"user",
    "content":user_prompt
}

messages=[system_message,user_message]



stream=client.chat.completions.create(
    model=model,
    messages=messages,
    stream=True
)


for chunk in stream:
    content=chunk.choices[0].delta.content

    if content:
        print(content, end="",flush=True)