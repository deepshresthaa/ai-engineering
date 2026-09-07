import os
from dotenv import load_dotenv
from groq import Groq


load_dotenv()


api_key=os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("API key not found!!")


client=Groq(api_key=api_key)
model="openai/gpt-oss-20b"


### knowledge base
knowledge_base={
    "department":"Deep Shrestha works in IT department, specialized in AI engineering",
    "salary":"His annual salary is 1000 rupees"
}


def ask_llm(question,context):
    system_prompt=f"""
    You are an expert customer support assistant, who has information about all the employees working in the ABC organization.
    Only answer from the context provided, nothing more than that, and answer in just one line.
    context: {context}
    """
    system_message={
        "role":"system",
        "content":system_prompt
    }
    user_message={
        "role":"user",
        "content":question
    }
    messages=[system_message,user_message]

    response=client.chat.completions.create(
        model=model,
        messages=messages    )

    answer=response.choices[0].message.content

    return answer



question="What is his salary?"


### traditional way of searching context based on key searching, not semantic searching on vectorDB:
### Retrieval
def retrieve_information(question):
    if "department" in question:
        return knowledge_base["department"]
    elif "salary" in question:
        return knowledge_base["salary"]
    else:
        return None


context=retrieve_information(question)
### Augmentation: injecting relevant information searched from knowledge base into LLM request as context.
ans=ask_llm(question,context)

print(ans)