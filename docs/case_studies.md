# Case Studies

## Case Study 1: Self-Correcting Text-to-SQL

Problem:

Executives ask natural language questions over healthcare metrics. The LLM may hallucinate table or column names.

Solution:

Use a graph with SQL generation, validation, retry, execution, and summarization nodes.

Staff-level talking point:

> I separate generation from execution. The LLM proposes SQL, but deterministic validation decides whether the workflow can continue.

## Case Study 2: RAG With Quality Gate

Problem:

Vector search may retrieve semantically similar but insufficient documentation.

Solution:

Grade retrieved documents before answer generation. Route to fallback retrieval or no-answer when evidence is weak.

Staff-level talking point:

> Retrieval is not automatically trusted. I validate relevance and sufficiency before the model is allowed to answer.

## Case Study 3: dbt GraphRAG Copilot

Problem:

Healthcare metric definitions, dbt lineage, data quality tests, and operational context are scattered.

Solution:

Combine vector search for docs with graph traversal for exact relationships:

```text
metric -> semantic model -> dbt model -> source -> tests -> owner
```

Staff-level talking point:

> Vector retrieval gives semantic recall, but graph retrieval gives deterministic lineage and relationship traversal.

