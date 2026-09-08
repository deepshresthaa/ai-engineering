# Multi-tenant RAG with Qdrant filters and HNSW

This example builds a small retrieval-augmented generation (RAG) pipeline with
Qdrant, Sentence Transformers, and Groq. It demonstrates two separate ideas:

1. **Metadata filtering:** restrict retrieval to points whose `category` payload
   matches a value such as `reimbursement`.
2. **Approximate nearest-neighbor retrieval:** use Qdrant's HNSW index to find
   semantically similar vectors without comparing the query with every stored
   vector.

The data in `knowledge.json` is company policy text. Each record is embedded
with `all-MiniLM-L6-v2`, stored as a Qdrant point, and retains its original
fields as payload.

## Running the example

From this directory:

```powershell
uv sync
uv run python main.py
```

The application expects these values in a local `.env` file:

```text
QDRANT_URL=https://...
QDRANT_API_KEY=...
GROQ_API_KEY=...
```

Do not commit `.env` or API keys.

## What the code does

### 1. Index the documents

The script creates a collection with 384-dimensional cosine vectors and uploads
one point per document. The payload contains fields such as:

```json
{
  "text": "Employees receive Rs 3000 per month for gym reimbursement.",
  "category": "reimbursement",
  "is_active": true
}
```

The `category` payload is indexed as a `KEYWORD`. This makes equality and other
payload-filter operations efficient and gives Qdrant the metadata structure it
needs to evaluate the filter during vector search.

### 2. Retrieve by vector similarity

`search()` embeds the query and calls `query_points()` with `limit=top_k`.
Qdrant ranks points by cosine similarity. The result is approximate nearest
neighbor (ANN) retrieval because Qdrant uses HNSW by default for dense vector
search.

### 3. Retrieve with a category filter

`search_with_filter()` passes this filter to Qdrant:

```python
Filter(
	must=[
		FieldCondition(
			key="category",
			match=MatchValue(value="reimbursement"),
		)
	]
)
```

Conceptually, the request is:

> Among points in the `reimbursement` category, return the points most similar
> to the query.

This is different from retrieving globally and discarding disallowed results
afterward. A post-filter can leave too few results, or even zero results, when
the globally nearest points do not belong to the permitted category. The
keyword payload index lets Qdrant apply the constraint efficiently while
searching.

The sample first runs a deliberately mismatched demonstration query with the
`reimbursement` filter. The later LLM call uses the unfiltered `search()` result
for the vacation-days question. These are two demonstrations in one script;
the filtered result is not currently passed to the LLM.

## Why a linear search is limited

A simple exact implementation would compare the query vector with every stored
vector, sort all scores, and return the best few. For $N$ documents and vector
dimension $D$, one query costs roughly $O(ND)$ distance work, plus ranking
overhead. That is reasonable for a small file, but latency and compute grow as
the collection grows. Every query also touches many vectors, which increases
memory access and CPU cost.

Exact linear search is still useful when the dataset is small, when absolute
recall is required, or as a reference implementation for evaluating ANN recall.

## How HNSW reduces retrieval work

HNSW means **Hierarchical Navigable Small World**. It organizes vectors into
proximity graphs. Most points are connected to nearby points, while upper layers
contain sparser, longer-range connections. Search starts in a sparse upper layer,
moves toward better candidates, and then descends into denser layers.

The graph is based on the small-world idea that a network can be traversed in
relatively few hops even when it contains many nodes.

Instead of evaluating every vector, HNSW explores a bounded set of promising
neighbors. Search is therefore approximate: it normally uses much less compute
and has lower latency, while accepting a small possibility of missing the exact
nearest neighbor. Qdrant manages this index automatically for the collection.

Important HNSW trade-offs include:

- Higher search breadth generally improves recall but uses more CPU and
  increases latency.
- Building and maintaining the graph costs extra indexing time and memory.
- ANN results should be measured against exact search when recall matters.

## What happens when HNSW is used with a filter?

Filtering does not mean “run a full linear scan, then run HNSW.” Qdrant combines
the payload condition with vector search. The category index identifies which
points satisfy the condition, and the HNSW search navigates toward high-quality
vectors while respecting that condition. The exact execution strategy depends
on the filter, its selectivity, and the available indexes.

The useful mental model is:

1. Resolve or check the allowed payload set using the payload index.
2. Explore the HNSW graph for the query vector.
3. Keep only candidates allowed by the filter.
4. Return the best `top_k` matching points.

For highly selective filters, the allowed subset may be small and there may be
too few graph candidates. Qdrant can use filter-aware graph behavior and exact
fallbacks where appropriate, but filtered ANN search can still have different
latency and recall characteristics from unfiltered search. Index fields used in
frequent filters and test realistic filter selectivity.

## When should a filter be used?

Use a filter when metadata defines a hard eligibility rule, for example:

- tenant or organization ID
- document visibility or ACL
- language, region, or product
- document type
- `is_active == true`
- time range or publication status

Do not use a metadata filter for a soft preference such as “prefer recent
documents” unless excluding older documents is actually correct. For a soft
preference, retrieve candidates and re-rank them instead.

## Multi-tenancy

Multi-tenancy means multiple independent customers share one retrieval service
while each customer's data remains isolated. A common Qdrant design is one
collection with a `tenant_id` payload and a payload index on that field:

```python
client.create_payload_index(
	collection_name="knowledge",
	field_name="tenant_id",
	field_schema=PayloadSchemaType.KEYWORD,
)

tenant_filter = Filter(
	must=[
		FieldCondition(
			key="tenant_id",
			match=MatchValue(value=current_tenant_id),
		)
	]
)
```

Every query must include the authenticated tenant's filter before retrieval.
The application must obtain `current_tenant_id` from trusted authentication
context, not from unrestricted user text. Tenant filtering is an authorization
boundary, so it should be tested explicitly and enforced consistently for
search, updates, deletes, and reads.

This repository's JSON records do not currently contain `tenant_id`; therefore
the sample demonstrates category filtering, not complete multi-tenant
isolation. To make it a true multi-tenant example, add a tenant ID to every
point, index that payload field, and combine it with any business filter:

```python
tenant_and_category_filter = Filter(
	must=[
		FieldCondition(
			key="tenant_id",
			match=MatchValue(value=current_tenant_id),
		),
		FieldCondition(
			key="category",
			match=MatchValue(value="reimbursement"),
		),
	]
)
```

For a small number of tenants, a shared collection with indexed tenant
payloads is usually simple and efficient. Separate collections or databases can
be preferable when tenants require stronger operational isolation, independent
scaling, separate retention policies, or separate encryption and backup
boundaries.
