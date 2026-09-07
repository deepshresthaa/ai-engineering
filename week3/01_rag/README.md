# Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation (RAG) is a pattern for giving a language model access to external or private knowledge at the time a user asks a question.

The name describes the three steps:

1. **Retrieval:** Find the pieces of information that are relevant to the user's question.
2. **Augmentation:** Add the retrieved information to the prompt as context.
3. **Generation:** Ask the language model to generate an answer using that context.

In this example, `knowledge_base` contains employee information. `retrieve_information()` selects a relevant value, and `ask_llm()` places that value in the system prompt before sending the question to the model.

## Why not put the entire knowledge base in the system prompt?

A straightforward approach is to insert every document or every piece of company knowledge into the system prompt for every request. This can work for a very small dataset, but it creates several problems as the knowledge base grows:

- **Large prompts:** Every request contains information that may be unrelated to the question. This increases input-token usage, latency, and cost.
- **Context-window limits:** Language models can process only a limited amount of text in one request. A large knowledge base can exceed that limit.
- **More distracting information:** Unrelated documents compete for the model's attention. The model may select the wrong detail or produce a less focused answer.
- **Harder maintenance:** The prompt must be rebuilt and transmitted whenever the knowledge base changes.
- **Less reliable grounding:** When many possible facts are present, it becomes more difficult to ensure that the answer is based on the relevant facts rather than an unrelated or conflicting passage.

For example, if a user asks for an employee's salary, there is no reason to send the model every department description, policy, and employee record. The salary record is the useful context for that question.

## Why retrieve only relevant context?

RAG separates the knowledge base from the prompt. The complete collection can remain in storage, while a retrieval step selects a small set of relevant passages for each question. The model then receives only those passages along with the question.

This keeps the prompt focused and helps the model:

- answer from the most relevant evidence;
- stay within its context window;
- use fewer input tokens and reduce cost;
- respond faster; and
- handle knowledge bases that are much larger than a single prompt.

The context should be treated as evidence, not as a new instruction. A useful system instruction is to answer only from the supplied context and to say that the answer is unavailable when the context does not contain enough information.

## RAG flow

```text
User question
	|
	v
Retrieve relevant documents
	|
	v
Question + retrieved context
	|
	v
Language model
	|
	v
Grounded answer
```

In a production RAG system, retrieval is commonly performed with semantic search. Documents are split into chunks, converted into vector embeddings, and stored in a vector database. The question is also converted into an embedding, and the database returns the chunks with the closest meaning. This is more flexible than checking whether a literal keyword appears in the question.

The current example uses simple keyword-based retrieval:

```python
context = retrieve_information(question)
answer = ask_llm(question, context)
```

That code illustrates the RAG idea, but it is not yet semantic vector search. A complete implementation would usually also include document chunking, embedding generation, vector search, relevance filtering, and handling for questions where no sufficiently relevant context is found.
