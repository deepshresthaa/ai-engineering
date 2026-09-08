import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from sentence_transformers import SentenceTransformer
from groq import Groq


load_dotenv()

QDRANT_URL=os.getenv("QDRANT_URL")
QDRANT_API_KEY=os.getenv("QDRANT_API_KEY")
GROQ_API_KEY=os.getenv("GROQ_API_KEY")


##------------connect to qdrant-------------
client=QdrantClient(
                    url=QDRANT_URL,
                    api_key=QDRANT_API_KEY
                    )

print("Connected to Qdrant Cloud!")


## ------------create qdrant collection------------

collection_name="knowledge"
embedding_size=384

# delete collection if it already exists
if client.collection_exists(collection_name):
    print(f"Deleting existing collection: {collection_name}")
    client.delete_collection(collection_name)

# Create collection
client.create_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(
        size=embedding_size,
        distance=Distance.COSINE,
    ),
)

print(f"Create collection: {collection_name}")
print(f"Vector size: {embedding_size}")
print("Distance: COSINE")


### ---------------LOAD KNOWLEDGE-----------

with open("knowledge.txt", "r", encoding="utf-8") as f:
    documents=[
        line.strip() for line in f if line.strip()
    ]

print(f"Loaded {len(documents)} documents")
# print(documents)

### --------------------Create Embeddings------------------

print("Loading embedding model")
embedding_model=SentenceTransformer("all-MiniLM-L6-v2")
print("Embedding model ready!")

embeddings=embedding_model.encode(documents)

print(f"Generated {len(embeddings)} embedddings")
print(f"Embedding size: {len(embeddings[0])}")


### --------------create qdrant points---------------
points=[]
for i, embedding in enumerate(embeddings):
    point=PointStruct(
        id=i+1,
        vector=embedding.tolist(),
        payload={
            "text":documents[i]
        }
    )
    points.append(point)

### -----------upload to qdrant------------

client.upsert(
    collection_name=collection_name,
    points=points
)



print(f"Uploaded {len(points)} documents to Qdrant!!")

### -------------search qdrant-----------------

def search(query,top_k=3):

    query_vector=embedding_model.encode(query).tolist()

    results=client.query_points(
        collection_name=collection_name,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    ).points
    return results

### ---------Test search------------
query="How many vacation days do I get?"
results=search(query,top_k=3)

print("\nSearch results:")

for result in results:
    print(f"Score:{result.score: .3f}")
    print(result.payload["text"])

# -----------connect to groq


groq_client=Groq(api_key=GROQ_API_KEY)


#----------------ask llm-----------
def ask_llm(question, context):
    prompt = f"""
    Answer the question using only the information provided below.

    Context:
    {context}

    Question:
    {question}

    If the answer is not present in the context, say:
    "I don't know based on the provided information."
    """
    response=groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role":"user",
                "content":prompt
            }
        ]
    )

    return response.choices[0].message.content


## --------complete RAG pipeline------------
question= "How many vacation days do I get?"
results=search(question, top_k=3)

context="\n".join(result.payload["text"] for result in results)


answer=ask_llm(question,context)

print("\nFinal Answer:")
print(answer)


