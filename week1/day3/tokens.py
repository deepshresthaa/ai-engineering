import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key=os.getenv("GROQ_API_KEY")

client=Groq(api_key=my_api_key)
model='llama-3.3-70b-versatile'


system_prompt=f"""
You are an expert ai engineering interviewer who is hiring AI Engineers for leapfrog technology.
"""

system_message={
    "role":"system",
    "content":system_prompt
}

prompt=f"""
Hello, My name is Deep Shrestha. I am a computer science engineering student at the Institute of Engineering, Thapathali Campus.
"""
message={
    "role":"user",
    "content":prompt
}

messages=[system_message, message]
response=client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.7,
        max_tokens=256      )
print(response)
print("-------------------------")
print(response.usage)
print("-------------------------")
print(response.usage.completion_tokens)
print(response.usage.prompt_tokens)
