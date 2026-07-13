import os
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

load_dotenv()


## client formation and model selection

groq_api_key=os.getenv("GROQ_API_KEY")
client=Groq(api_key=groq_api_key)

model="llama-3.3-70b-versatile"

## pydantic schema formation
class Ticket(BaseModel):
    name:str
    email:str
    issue:str

schema=Ticket.model_json_schema()
response_format={
    "type":"json_object"
}

## system prompt

system_prompt=f"""
Extract the personal information from the ticket strictly based on this schema and give a json output:
{schema}

"""
message_system={
    "role": "system",
    "content": system_prompt
}


text="Hello, I'm deep shrestha. I am a Computer Science Engineering student at the Institute of Engineering, Thapathali Campus. My email is haribahadur@gmail.com.  My permanent address is chitwan. My laptop is not working properly. my contact number is 12321."
prompt=f"""
This is a customer ticket. Please extract the personal information from this.
{text}
"""


message={
    "role":"user",
    "content":prompt
}

messages=[message_system, message]
response=client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format
)

answer=response.choices[0].message.content
print(answer)

## json load
import json
raw_json=answer
data=json.loads(raw_json)

ticket=Ticket(**data)
print(ticket.name)
print(ticket.email)
print(ticket.issue)