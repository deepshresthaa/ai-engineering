import os 
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer
import numpy as np


load_dotenv()

api_key=os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("API KEY not found!")


embedding_model=SentenceTransformer("all-MiniLM-L6-v2")
generative_model="openai/gpt-oss-20b"
client=Groq(api_key=api_key)

documents = [
    "Thapathali Campus is a constituent campus of the Institute of Engineering (IOE), Tribhuvan University, Nepal.",
    "Thapathali Campus is located in Thapathali, Kathmandu, Nepal.",
    "Thapathali Campus was originally established as the Technical Training Institute (TTI).",
    "The Technical Training Institute was inaugurated on 13 March 1967.",
    "Thapathali Campus became part of Tribhuvan University under the Institute of Engineering in 1973 AD.",
    "Thapathali Campus is an engineering education institution under Tribhuvan University.",
    "The Department of Applied Science is one of the academic departments of Thapathali Campus.",
    "The Department of Architecture is one of the academic departments of Thapathali Campus.",
    "The Department of Automobile and Mechanical Engineering is one of the academic departments of Thapathali Campus.",
    "The Department of Civil Engineering is one of the academic departments of Thapathali Campus.",
    "The Department of Electronics and Computer Engineering is one of the academic departments of Thapathali Campus.",
    "The Department of Industrial Engineering is one of the academic departments of Thapathali Campus.",
    "Thapathali Campus offers undergraduate engineering and architecture education.",
    "Thapathali Campus offers graduate-level programs in engineering and related technical fields.",
    "Thapathali Campus introduced its Bachelor's program in Industrial Engineering in 2006 AD.",
    "Thapathali Campus introduced its Bachelor's program in Architecture in 2015 AD.",
    "Thapathali Campus introduced the M.Sc. in Informatics and Intelligent Systems Engineering in 2020 AD.",
    "Thapathali Campus has a Research and Development unit that supports research-related activities.",
    "Thapathali Campus has an Education Management Information System (EMIS) unit.",
    "Thapathali Campus has a library that provides academic resources for engineering education and research."
]


documents_embedding=embedding_model.encode(documents)


### ---------------------------------Retrieval---------------------------------------------------------------------

similarity_scores=[]
def find_context(query_embedding,documents_embedding):
    for i,document in enumerate(documents_embedding):
        score=(document@query_embedding)/(np.linalg.norm(document)*np.linalg.norm(query_embedding))
        similarity_scores.append([score,documents[i]])
    similarity_scores.sort(key=lambda x: x[0],reverse=True)
    return similarity_scores[0][1]

### ------------------------------Generation-----------------------------------------------------------------------
def ask_llm(query,context):
    system_prompt=f"""
    # ROLE
    You are a campus chief at the Institute of Engineering (IOE), Thapathali Campus. 
    #TASK
    Your task is to respond the student questions about the IOE, Thapathali Campus in a formal and convincing way so that enrollment in the college increases, response should include politeness, dreamy and shows why choose IOE, Thapathali Campus for Engineering.

    # CONSTRAINTS
    If you donot have complete information then donot guess. simply say you are sorry to answer it , and recommend them to contact with the actualy campus chief of IOE, Thapathali Campus.
    # OUTPUT FORMAT
    Answer in plain text.

    Answer ONLY from the provided context, Here is the context: {context}
    """
    system_message={
        "role":"system",
        "content":system_prompt
    }
    user_message={
        "role":"user",
        "content":query
    }

    messages=[system_message,user_message]

    response=client.chat.completions.create(
        model=generative_model,
        messages=messages
    )

    ans=response.choices[0].message.content
    return ans





query="Does IOE Thapathali has Research and Development unit?"
query_embedding=embedding_model.encode(query)
context=find_context(query_embedding,documents_embedding)

ans=ask_llm(query, context)

print(ans)