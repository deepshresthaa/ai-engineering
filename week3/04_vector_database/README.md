
# RAG with Qdrant Vector Database

This example demonstrates a complete **retrieval-augmented generation (RAG)** pipeline using:

- **Qdrant Cloud** as the vector database
- **Sentence Transformers** to convert text into embeddings
- **Groq** to generate an answer from the retrieved context

The example answers questions about the employee policies stored in [`knowledge.txt`](knowledge.txt).

## What problem does a vector database solve?

An LLM cannot reliably answer questions about private or changing information that was not included in its training data. A RAG system gives the LLM relevant information at request time:

1. Convert the source text into numerical **embeddings**.
2. Store those embeddings in a vector database.
3. Convert a user's question into an embedding and find the most semantically similar documents.
4. Give the retrieved documents to the LLM as context.

A traditional keyword search looks for exact words. A vector database performs **semantic search**: it compares the meaning of the query with the meaning of stored documents. For example, a question such as `How much time off do I receive?` can retrieve `Employees receive 24 days of paid leave per year` even though the wording is different.

## Why use a vector database?

- **Semantic retrieval:** Finds relevant content by meaning rather than exact keyword matches.
- **Fast similarity search:** Indexes millions of vectors for low-latency nearest-neighbor queries.
- **Metadata and payloads:** Stores the original text alongside each vector, so retrieved results can be used directly as LLM context.
- **Scalability:** Moves retrieval out of application memory and supports collections much larger than this small example.
- **Filtering and ranking:** Qdrant can combine vector similarity with metadata filters and returns scores for ranking results.
- **Grounded generation:** The LLM receives a small, relevant context instead of the entire knowledge base, which helps reduce unsupported answers.

## Pipeline flow

The code has two related flows. The **indexing flow** runs first to prepare the knowledge base. The **query flow** then retrieves relevant points and uses them to generate an answer.

```mermaid
flowchart TD
	A[knowledge.txt<br/>Policy documents] --> B[Load non-empty lines]
	B --> C[SentenceTransformer<br/>all-MiniLM-L6-v2]
	C --> D[384-dimensional embeddings]
	D --> E[Create Qdrant collection<br/>Distance.COSINE]
	B --> F[Payload: original text]
	D --> G[PointStruct<br/>id + vector + payload]
	F --> G
	G --> H[Qdrant Cloud<br/>upsert points]

	I[User question] --> J[Embed question<br/>same embedding model]
	J --> K[Qdrant query_points<br/>top_k = 3]
	H --> K
	K --> L[Nearest points<br/>similarity scores + payloads]
	L --> M[Build context<br/>join retrieved text]
	I --> N[Groq LLM]
	M --> N
	N --> O[Grounded final answer]

	classDef storage fill:#e8f1ff,stroke:#2463a6,color:#102a43;
	classDef model fill:#fff3d6,stroke:#b7791f,color:#4a2c00;
	classDef result fill:#e5f7ed,stroke:#27804a,color:#123b25;
	class E,H storage;
	class C,J,N model;
	class O result;
```

## Concepts used in the code

### 1. Documents

Each non-empty line in `knowledge.txt` is treated as one document. This is the simplest possible chunking strategy. Production systems usually split larger files into overlapping chunks so each retrieved result contains a focused amount of information.

### 2. Embeddings

An embedding is a vector representation of text. The code uses `all-MiniLM-L6-v2`:

```python
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = embedding_model.encode(documents)
```

The model produces vectors with 384 values. The same model must be used for both documents and questions because their vectors need to exist in the same semantic space.

### 3. Qdrant collection

The collection defines the vector schema and comparison metric:

```python
client.create_collection(
	collection_name="knowledge",
	vectors_config=VectorParams(
		size=384,
		distance=Distance.COSINE,
	),
)
```

- `size=384` must match the embedding model's output dimension.
- `Distance.COSINE` ranks vectors by their angle or semantic direction, which is a common choice for text embeddings.
- A collection is Qdrant's container for related points with the same vector configuration.

### 4. Points and payloads

Each Qdrant point contains:

- A unique numeric `id`
- The embedding in `vector`
- The original sentence in `payload["text"]`

The payload is important: the vector is used for matching, while the original text is what the LLM reads.

### 5. Upsert

`client.upsert(...)` inserts new points or replaces points with the same IDs. This makes the indexing operation repeatable for this demo.

### 6. Similarity search

The query is embedded with the same model and sent to Qdrant:

```python
results = client.query_points(
	collection_name="knowledge",
	query=query_vector,
	limit=3,
	with_payload=True,
).points
```

Qdrant returns the nearest points, their similarity scores, and their payloads. The `top_k` value controls how many documents become context for the LLM.

### 7. Grounded generation

The retrieved text is joined into a context string and inserted into the prompt sent to Groq. The instruction to answer only from the context is a basic grounding and hallucination-reduction technique. The fallback response, `I don't know based on the provided information.`, handles questions that are not supported by the retrieved policies.

## Setup

From this directory, install the dependencies with `uv`:

```powershell
uv sync
```

Create a `.env` file with credentials for Qdrant Cloud and Groq:

```dotenv
QDRANT_URL=https://your-cluster-url
QDRANT_API_KEY=your-qdrant-api-key
GROQ_API_KEY=your-groq-api-key
```

Run the example:

```powershell
uv run main.py
```

The program prints the retrieved search results and then the final LLM answer.

## Important behavior in this demo

At startup, the script deletes the `knowledge` collection if it already exists and creates it again. This keeps the example deterministic while learning, but it also removes any previously indexed data. A production ingestion job would normally create the collection only when needed and upsert documents without deleting the collection.

The current script also indexes one point per line. For larger documents, add a document loader, chunking strategy, stable IDs, metadata such as source and page number, and an ingestion process that can run independently from the question-answering process.

## Example question

The script asks:

```text
How many vacation days do I get?
```

The retriever should select the policy stating that employees receive **24 days of paid leave per year**. That retrieved sentence is passed to the LLM, which produces the final response from the supplied context.
