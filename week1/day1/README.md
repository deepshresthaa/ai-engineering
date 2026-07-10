# Day 1: Understanding LLM Calls with Groq

## Overview
This project demonstrates how to call a Large Language Model (LLM) using the Groq Python SDK. It covers the basics of setting up an API key, creating a client, sending a prompt, and displaying the generated response.

## Prerequisites
Before running the example, make sure you have:
- Python 3.9 or higher
- A Groq API key from https://console.groq.com/keys
- The required Python packages installed

Install the dependencies with:

```bash
pip install groq python-dotenv
```

## Environment Setup
Create a `.env` file in the project folder and add your API key:

```env
GROQ_API_KEY=your_api_key_here
```

## Example: Sending a Prompt to the Model

```python
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("GROQ_API_KEY is missing")

client = Groq(api_key=my_api_key)
model = "llama-3.3-70b-versatile"

messages = [
    {
        "role": "user",
        "content": "Who is Virat Kohli?"
    }
]

response = client.chat.completions.create(
    model=model,
    messages=messages
)

print(response.choices[0].message.content)
```

## Key Components
- `Groq(...)`: creates the client connection to the Groq API
- `model`: specifies which model to use
- `role`: defines the role of the message, such as `user`, `assistant`, or `system`
- `content`: contains the actual prompt you want the model to answer
- `messages`: a list of message objects sent to the model

## What the Code Does
1. Loads the API key from the `.env` file.
2. Creates a Groq client.
3. Sends a user prompt to the selected model.
4. Prints the model's response.

## Project Files
- `main.py`: starter script
- `llm_call.py`: example implementation of an LLM API call