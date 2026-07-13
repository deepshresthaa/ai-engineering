# Tokens, Tokenization, and Embeddings

## 1. What is a Token?
A token is a discrete unit of text that a language model processes. Tokens are derived from raw text and can be:
- individual characters,
- whole words,
- or subword pieces.

Tokens are not always the same as words. For example:
- `Hello` may be one token,
- `playing` may split into `play` + `ing`,
- `😊` may be one token as a character.

Modern transformer models count tokens instead of words, so token length is the primary limit for input and output.

### 1.1 Maximum token length
Most LLM APIs let you limit tokens with a parameter such as `max_tokens`, `max_length`, or `max_output_tokens`.
- `max_tokens` usually controls the maximum number of output tokens.
- `max_length` often applies to total input+output token count.
- `max_input_tokens` or `max_prompt_tokens` may be available on some clients.

Example in Python:
```python
response = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=0.7,
    max_tokens=256  # limit generated completion length
)
```

## 2. How Tokens are Derived from Words
Text is converted to tokens in a process called tokenization.
The tokenization strategy determines whether the model sees characters, words, or subwords.

### 2.1 Character-level tokenization
Character-level splitting turns every symbol into a token.
Example:
- `cat` → `c`, `a`, `t`
- `New York` → `N`, `e`, `w`, ` `, `Y`, `o`, `r`, `k`

Advantages:
- extremely small vocabulary,
- no unknown-token problem,
- simple to apply to any language.

Disadvantages:
- long token sequences,
- models must learn word structure from scratch,
- slower training and inference.

### 2.2 Word-level tokenization
Word-level tokenization treats whitespace-separated words as tokens.
Example:
- `natural language` → `natural`, `language`
- `played` → `played`

Advantages:
- tokens are semantically meaningful,
- shorter sequences than characters.

Disadvantages:
- huge vocabulary size,
- out-of-vocabulary (OOV) words for rare or new forms,
- difficult to handle morphology and misspelling.

### 2.3 Subword-level tokenization
Subword tokenization is a middle ground between character and word tokenization.
Example:
- `unhappiness` → `un`, `happi`, `ness`
- `playing` → `play`, `ing`

Advantages:
- smaller vocabulary than word-level,
- shorter sequences than character-level,
- handles rare words by composing subwords,
- preserves meaningful morphemes.

Disadvantages:
- token boundaries are less intuitive than words,
- requires a tokenization algorithm and vocabulary training.

## 3. Comparing Tokenization Types
| Tokenization | Pros | Cons |
|---|---|---|
| Character-level | smallest vocabulary, no OOV | longest sequences, slower learning |
| Word-level | natural semantic units, short sequences | huge vocabulary, OOV words, morphology issues |
| Subword-level | best vocabulary/sequence tradeoff, robust to rare words | more complex, less interpretable tokens |

## 4. Why Subword Tokenization is a Better Tradeoff
Subword tokenization techniques such as Byte Pair Encoding (BPE) and WordPiece are widely used because they:
- reduce vocabulary size,
- keep token sequences reasonably short,
- allow the model to represent rare words by combining common subword pieces.

### 4.1 Byte Pair Encoding (BPE)
BPE starts with a vocabulary of individual characters and repeatedly merges the most frequent adjacent pairs into new tokens.

Basic idea:
1. Count all tokens and adjacent pairs.
2. Merge the most frequent pair into a new token.
3. Repeat until the vocabulary reaches the desired size.

Example merge sequence:
- start: `l o w _ e r s` and `l o w e s t`
- merge most frequent pair `l o` ? `lo`
- next merge `lo w` ? `low`

BPE achieves a strong tradeoff because it learns common subwords from data, so frequent words stay whole while rare words split into pieces.

### 4.2 Benefits of BPE over extremes
- vs. character-level: BPE uses fewer tokens for common words, which speeds up the model.
- vs. word-level: BPE keeps vocabulary size manageable and can still encode new words.

## 5. From Tokens to Embeddings with Word2Vec
After tokenization, a model often converts tokens into dense vectors called embeddings.
Word2Vec is one of the simplest and most influential embedding techniques.

### 5.1 Word2Vec overview
Word2Vec learns a mapping from tokens to real-valued vectors so that words with similar contexts have similar vectors.
There are two main Word2Vec variants:
- CBOW (continuous bag of words)
- Skip-gram

### 5.2 Skip-gram objective
In skip-gram, the model predicts surrounding context words from a center word.
Given a center word token `w_t`, the objective is:

```text
maximize  \prod_{-c \le j \le c, j \ne 0} p(w_{t+j} | w_t)
```

With a softmax parameterization:

```text
p(w_O | w_I) = \frac{exp(u_{w_O}^T v_{w_I})}{\sum_{w=1}^{V} exp(u_w^T v_{w_I})}
```

Here:
- `v_{w_I}` is the input embedding of the center word,
- `u_{w_O}` is the output embedding of a context word,
- `V` is the vocabulary size.

### 5.3 CBOW objective
CBOW predicts a center word from its surrounding context words.
The context vector is often the average of context embeddings, and the model maximizes the probability of the target word.

### 5.4 Why similar words end up close in vector space
Word2Vec learns embeddings so that words used in similar contexts have similar vectors.
For example, `king` and `queen` often share contexts like `the _ sat on the throne`.
Because their context prediction patterns are similar, their learned vectors become nearby in the embedding space.

Similarity is measured by cosine similarity:

```text
cosine(v_a, v_b) = \frac{v_a \cdot v_b}{\|v_a\| \ \|v_b\|}
```

If `v_a` and `v_b` are close in angle, the words are semantically related.

### 5.5 Embedding visualization
A common way to visualize embeddings is to reduce dimensions with PCA or t-SNE and plot words in 2D.
When trained successfully, related words cluster together:
- `cat`, `dog`, `wolf` form an animal group,
- `king`, `queen`, `prince` form a royalty cluster.

## 6. Practical Summary
- Tokens are the basic units sent to LLMs.
- Character-level tokenization is simple but inefficient.
- Word-level tokenization is intuitive but struggles with rare words.
- Subword tokenization like BPE is the best practical compromise.
- Word2Vec converts tokens into vectors by learning from shared context.
- Similar tokens appear close in the learned vector space.

## 7. Notes for this project
- Use `max_tokens` or equivalent API parameters to limit output size.
- Tokenization choice affects model length, vocabulary size, and handling of rare text.
- Embeddings are what allow token representations to capture meaning.
