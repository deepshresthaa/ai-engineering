import os 

from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue, MatchAny, PayloadSchemaType
from sentence_transformers import SentenceTransformer

from groq import Groq
import json

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client=QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY
)

collection_name="knowledge"
embedding_size=384

if client.collection_exists(collection_name):
    print(f"Deleting existing collection: {collection_name}")
    client.delete_collection(collection_name)


client.create_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(
        size=embedding_size,
        distance=Distance.COSINE,
    ),
)

client.create_payload_index(
    collection_name=collection_name,
    field_name="category",
    field_schema=PayloadSchemaType.KEYWORD,
)


with open("knowledge.json", "r", encoding="utf-8") as f:
    documents=json.load(f)

model=SentenceTransformer("all-MiniLM-L6-v2")
texts=[document['text'] for document in documents]
embeddings=model.encode(texts)


points=[]
for i in range(len(documents)):

    point=PointStruct(
        id=i+1,
        vector=embeddings[i].tolist(),
        payload=documents[i]
    )
    points.append(point)

client.upsert(
    collection_name=collection_name,
    points=points
)

def search(query,top_k=3):
    query_vector=model.encode(query).tolist()
    results=client.query_points(
        collection_name=collection_name,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    ).points
    return results



def search_with_filter(query,query_filter=None,top_k=3):
    query_vector=model.encode(query).tolist()
    results=client.query_points(
        collection_name=collection_name,
        query=query_vector,
        limit=top_k,
        with_payload=True,
        query_filter=query_filter,
    ).points

    return results

reimbursement_filter=Filter(
    must=[
        FieldCondition(
            key="category",
            match=MatchValue(value="reimbursement")
        )
    ]
)

query="Hoe many vacationd days do I get?"
results=search_with_filter(query,reimbursement_filter,top_k=3)

print("\nSearch results:")
for result in results:
    print(f"Score: {result.score:.3f}")
    print("context--> ", result.payload["text"])


groq_client=Groq(api_key=GROQ_API_KEY)
decoder_model="openai/gpt-oss-20b"

def ask_llm(question,context):
    prompt = f"""
    Answer the question using only the information provided below.

    Context:
    {context}

    Question:
    {question}

    If the answer is not present in the context, say:
    "I don't know based on the provided information."
    """
    messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    response=groq_client.chat.completions.create(
        model=decoder_model,
        messages=messages
    )

    return response.choices[0].message.content


question="How many vacation days do I get?"

results=search(question,top_k=3)
context="\n".join(result.payload["text"] for result in results)


answer=ask_llm(question,context)
print("\nFinal Answer:")
print(answer)