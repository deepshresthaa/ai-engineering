 # Embeddings

 ## What is an embedding?

 An embedding is a numeric representation of data, such as text, images, or
 audio. The representation is a vector: a list of numbers that captures useful
 properties of the original data. Items with similar meaning should have
 vectors that are close to one another.

 For example, these sentences have different words but related meaning:

 - `A dog is running in the park.`
 - `A puppy is playing outside.`

 A good text embedding model places their vectors relatively close together.
 In this lesson, `SentenceTransformer("all-MiniLM-L6-v2")` converts complete
 sentences into embeddings.

 ## Why do we need embeddings?

 A traditional keyword search usually compares the exact words in a query with
 the exact words in a document. This is useful, but it has an important limit:
 it can miss relevant text when the wording is different.

 For example, a search for `How do I reset my password?` may not find a useful
 article titled `Recover access to your account`. The two texts share few or no
 keywords, even though they describe the same task. Keyword search can also
 struggle with:

 - synonyms, such as `car` and `automobile`
 - different word forms, such as `purchase` and `buying`
 - paraphrases and natural language questions
 - context and the relationship between words

 Embeddings solve this by representing meaning rather than only matching
 spelling. We can embed both the query and the documents, then compare their
 vectors. A document with the closest vector is a likely semantic match, even
 when it uses different words.

 Embeddings do not make keyword search obsolete. In production, a hybrid
 search often combines lexical matching for exact names, IDs, and filters with
 vector search for meaning.

 ## Word2Vec and the development of embeddings

 Word2Vec was one of the influential early techniques for learning word
 embeddings. It learned a vector for each word from the words that appeared
 around it in a large text collection. The central idea is that words used in
 similar contexts tend to have similar vectors. This is why words such as
 `king` and `queen`, or `coffee` and `tea`, can have related representations.

 Word2Vec normally gives one vector per word. It does not naturally represent
 the meaning of a complete sentence, and a word has essentially the same vector
 in every context. Modern transformer-based models, including Sentence
 Transformers, create contextual representations and can produce useful
 embeddings for sentences, paragraphs, and documents.

 ## Comparing embeddings

 A common comparison method is cosine similarity. For vectors $a$ and $b$:

 $$
 \mathrm{cosine\ similarity}(a,b) =
 \frac{a \cdot b}{\|a\|\|b\|}
 $$

 The result is high when the vectors point in a similar direction. In semantic
 search, we embed a query, compare it with stored document embeddings, and
 return the documents with the highest scores.

 The example in `main.py` follows this process:

 1. Load a pretrained Sentence Transformer.
 2. Convert two sentences into vectors.
 3. Compare the vectors with cosine similarity.

 ## Where can embeddings be used?

 Embeddings are useful anywhere we need to compare or organize items by
 similarity:

 - **Semantic search:** find relevant documents even when wording differs.
 - **Retrieval-augmented generation (RAG):** retrieve relevant chunks before
	 giving context to an LLM.
 - **Recommendations:** find products, articles, songs, or users with similar
	 preferences or content.
 - **Classification:** use an embedding as input to a classifier, for example
	 to identify support-ticket categories.
 - **Clustering:** group documents, reviews, or customer questions by topic.
 - **Duplicate detection:** identify repeated or nearly identical content.
 - **Question answering:** retrieve passages that are semantically related to
	 a user's question.
 - **Anomaly detection:** identify items whose vectors are far from the normal
	 examples.
 - **Multimodal search:** compare compatible text, image, or audio embeddings
	 when the model supports those modalities.

 ## Important practical considerations

 - Choose an embedding model that matches the language, domain, and modality
	 of your data.
 - Store embeddings in a vector database or an index when the collection is
	 large. Brute-force comparison is simple but becomes slower as the number of
	 documents grows.
 - Split long documents into meaningful chunks before embedding them for RAG.
 - Store the original text and metadata alongside each vector so retrieved
	 results can be explained and filtered.
 - Measure retrieval quality with representative queries. A high similarity
	 score does not always mean that a result is useful.
 - Protect sensitive data. Embeddings can still encode information from the
	 source text and should be handled according to the application's security
	 requirements.

 ## Interview questions and answers

 ### 1. What is an embedding?

 An embedding is a vector representation of an item. A model learns to place
 semantically or structurally similar items near one another in vector space.

 ### 2. How are embeddings different from keyword search?

 Keyword search primarily matches tokens or strings. Embedding search compares
 learned representations, so it can find related meaning despite synonyms,
 paraphrases, or different word order. Keyword search remains valuable for
 exact matches and is often combined with embeddings in hybrid search.

 ### 3. What is Word2Vec?

 Word2Vec is an early method for learning word vectors from surrounding
 context. It produces useful word-level representations, but it does not
 directly model a whole sentence as effectively as modern contextual sentence
 embedding models.

 ### 4. What is cosine similarity used for?

 It measures how similarly two vectors are oriented. It is commonly used to
 rank documents by semantic similarity to a query.

 ### 5. What is the difference between Word2Vec and a Sentence Transformer?

 Word2Vec generally assigns one learned vector to each word. A Sentence
 Transformer uses a transformer model to encode a complete sentence or passage
 and can account for context and word relationships.

 ### 6. Why is chunking important in RAG?

 Long documents can contain several unrelated topics. Splitting them into
 meaningful chunks makes retrieval more precise and gives the language model
 focused context instead of an entire document.

 ### 7. Do embeddings replace an LLM?

 No. Embeddings are mainly used for representation, comparison, and retrieval.
 An LLM may then use the retrieved text to generate an answer. Some systems
 use embeddings without an LLM, such as clustering or duplicate detection.

 ### 8. What should you consider when selecting an embedding model?

 Consider language support, domain vocabulary, vector size, latency, cost,
 maximum input length, privacy requirements, and measured retrieval quality on
 your own data.
