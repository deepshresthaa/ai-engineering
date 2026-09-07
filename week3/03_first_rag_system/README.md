# First RAG System

This project demonstrates a small Retrieval-Augmented Generation (RAG)
system for answering questions about IOE, Thapathali Campus. It combines a
sentence-embedding model for retrieval with a generative language model for
answer writing.

## What problem does RAG solve?

An LLM can generate fluent answers, but its answer may be incomplete, may not
contain the latest information, or may confidently invent details. One way to
reduce this problem is to provide relevant source information in the prompt
along with the user's question.

The simple approach is to send the entire document collection as context for
every question. That works for a very small collection, but it becomes
inefficient as the collection grows. It uses more input tokens, increases
latency and cost, and gives the model more unrelated information to process.

RAG improves this workflow by retrieving only the most relevant information
first, then giving that smaller piece of context to the LLM.

## Pipeline overview

This example follows the flow below:

```text
Campus documents
			 |
			 | embed once
			 v
Document embeddings ------------------+
																			|
User question -> query embedding -> similarity comparison
																			|
																			v
														Most relevant document
																			|
																			v
										Prompt: instructions + context + question
																			|
																			v
															 LLM-generated answer
```

## 1. Store the source documents

The `documents` list contains short factual statements about Thapathali
Campus. In a larger application, these could come from PDFs, web pages,
database records, or internal files. Each document should be stored together
with useful metadata such as its title, URL, page number, or source ID.

The current example keeps the documents directly in Python, so it is easy to
understand. A production system would usually persist the documents and their
embeddings in a vector database or a vector index.

## 2. Create document embeddings

The code loads a pretrained Sentence Transformer:

```python
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
```

It then converts every document into a numeric vector:

```python
documents_embedding = embedding_model.encode(documents)
```

This is the indexing or preparation phase. The model represents the meaning
of each document in vector space. Documents with related meaning should have
vectors that are close to one another, even when they do not use exactly the
same words.

These document embeddings can be created once and reused for many user
questions. Reusing them avoids running the embedding model over every stored
document on every request.

## 3. Embed the user query

When a user asks a question, the same embedding model converts the question
into a vector:

```python
query = "Does IOE Thapathali has Research and Development unit?"
query_embedding = embedding_model.encode(query)
```

Using the same model for documents and queries puts both types of text into a
compatible vector space. The system can therefore compare the user's intent
with the meaning of each stored document.

## 4. Retrieve relevant context

`find_context` compares the query embedding with every document embedding. The
comparison uses cosine similarity:

$$
\mathrm{similarity}(a,b) =
\frac{a \cdot b}{\|a\|\|b\|}
$$

Here, $a$ is a document vector and $b$ is the query vector. A larger score
means that the vectors point in a more similar direction. The function stores
each score with its original document, sorts the results from highest to
lowest, and returns the document with the highest score:

```python
context = find_context(query_embedding, documents_embedding)
```

For the example question, the expected retrieved context is the statement
that Thapathali Campus has a Research and Development unit. The important
point is that retrieval is based on semantic similarity, not just an exact
keyword match.

### Current retrieval scope

This first implementation retrieves one document, which keeps the example
small and clear. A more complete RAG system commonly retrieves the top `k`
documents, applies a relevance threshold, and includes their metadata. It may
also use a vector database for fast nearest-neighbor search when there are
many documents.

## 5. Insert the retrieved context into the LLM input

The `ask_llm` function receives both the original question and the retrieved
document:

```python
ans = ask_llm(query, context)
```

The retrieved document is inserted into the system prompt using the `context`
value:

```text
Answer ONLY from the provided context.
Here is the context: <retrieved document>
```

The LLM receives two messages:

1. A system message containing its role, answer constraints, and the retrieved
	 context.
2. A user message containing the original question.

The context is not the answer itself. It is evidence supplied to the LLM so
the LLM can formulate a natural-language answer from a relevant source.

## 6. How retrieval affects answer generation

Retrieval changes the LLM from answering only from its general learned
knowledge to answering with task-specific evidence in the prompt. In this
example, the system prompt tells the model to answer only from the provided
context and not to guess when the context is insufficient.

For the question about the Research and Development unit, the retrieved fact
gives the LLM a direct basis for its response. The LLM still decides how to
phrase the answer, but the factual material comes from the retrieved campus
document.

This improves grounding, but it is not a guarantee of correctness. If the
wrong document is retrieved, the context is incomplete, or the source itself
is wrong, the final answer can still be wrong. Retrieval quality and prompt
instructions both matter.

## RAG versus sending the full context

### Full-context approach

In a full-context approach, every question receives all available documents:

```text
System instructions + every campus document + user question
```

This is acceptable for a tiny collection, but it has several drawbacks:

 - **Token usage:** unrelated documents consume the model's context window.
 - **Cost:** larger prompts generally cost more to process.
 - **Latency:** the LLM must read more input before generating an answer.
 - **Noise:** irrelevant facts can distract the model or make the answer less
	 focused.
 - **Scaling limits:** eventually the full collection will exceed the model's
	 context window.

### Retrieved-context approach

With RAG, the input is closer to:

```text
System instructions + relevant document(s) + user question
```

The main advantages are:

 - **More focused answers:** the model receives evidence related to the query.
 - **Better scalability:** the source collection can grow without putting all
	 documents into every prompt.
 - **Lower token cost:** only selected context is sent to the LLM.
 - **Lower latency:** the generation step processes a smaller prompt.
 - **Easier updates:** changing or adding source documents does not require
	 retraining the LLM; the document index can be updated instead.
 - **Improved traceability:** the application can retain the retrieved source
	 and show where an answer came from.

RAG is therefore a retrieval-and-generation workflow: embeddings choose the
evidence, and the LLM turns that evidence into a useful response.

## Limitations and next improvements

This project is intentionally minimal. A production implementation should
consider:

 - retrieving the top few documents instead of only one
 - clearing or localizing the similarity-score collection for each query
 - adding a minimum similarity threshold and a no-result response
 - chunking long source documents before embedding them
 - storing document metadata and citations
 - using a vector index or vector database for larger collections
 - evaluating retrieval separately from answer generation
 - protecting confidential source content and API credentials

The current example is useful because it makes every RAG step visible: encode
the documents, encode the query, compare vectors, insert the retrieved context
into the prompt, and generate the final answer.
