import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("API KEY error")
client=Groq(api_key=my_api_key)
model='llama-3.3-70b-versatile'
role="user"
prompt="Suggest me a perfect Nepalese style brand name for my coffee shop. Just give the brand name, not the explanation of the origin. Just a brand name."
system_message={
    "role":"system",
    "content":"You a professional brand name designer."
}
message={
        'role':role,
        'content':prompt
        }
messages=[system_message,message]
# change temperature in the range of [0,2] and see the response it generates.
response=client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=2
        )
# print(response)

print("---------------------------------------------------------------")
print(response.choices[0].message.content)
print("---------------------------------------------------------------")