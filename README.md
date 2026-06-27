# Healthcare Analytics GraphRAG Copilot for dbt

Portfolio-ready proof-of-concept for a staff-level healthcare analytics AI system.

The project demonstrates how to build a controlled agent workflow that combines:

- LangGraph-style stateful orchestration
- self-correcting Text-to-SQL
- dbt-aware metric and lineage reasoning
- vector retrieval for documentation
- graph retrieval for exact relationships
- healthcare analytics use cases using synthetic data

The first runnable version uses local SQLite and deterministic mock agent behavior so the workflow can be studied without paid APIs. The architecture is designed to be extended with Claude, Gemini, dbt artifacts, Neo4j, and a vector database.

## Why This Project Exists

Healthcare analytics teams often struggle to answer questions like:

- "Why did readmission rate change this month?"
- "Which dbt models feed this metric?"
- "Are there failing tests upstream?"
- "What documentation supports this answer?"
- "What dbt test should we add to improve trust?"

A naive chatbot can hallucinate SQL, misuse metrics, or answer without evidence. This project shows how to wrap LLM behavior in deterministic gates, retry loops, and evidence-based retrieval.

## Current Demo

The current demo implements a self-correcting SQL agent:

1. User asks a healthcare metric question.
2. The SQL node generates a query.
3. The validation node runs deterministic safety checks and SQLite `EXPLAIN QUERY PLAN`.
4. If validation fails, the graph routes back to rewrite SQL with the error.
5. The query executes only after validation succeeds.
6. The answer includes SQL, results, and caveats.

```mermaid
flowchart TD
    A["User question"] --> B["Load metric context"]
    B --> C["Generate SQL"]
    C --> D["Validate SQL"]
    D --> E{"Valid?"}
    E -- "No, retry" --> C
    E -- "No, retry limit" --> F["Graceful failure"]
    E -- "Yes" --> G["Execute query"]
    G --> H["Summarize answer"]
```

## Quick Start

```bash
make setup
make demo
```

Or manually:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m healthcare_graphrag.demo
```

Run tests:

```bash
make test
```

## Example Output

The demo intentionally generates a broken column name on the first attempt, validates the failure, retries, and succeeds.

```text
Question: Show readmission rate by payer.
Attempt 1: SELECT payer, AVG(patient_readmit_rate) ...
Validation error: no such column: patient_readmit_rate
Attempt 2: SELECT payer, AVG(readmitted_30d) ...
Final answer: Medicare has the highest readmission rate...
```

## Repository Structure

```text
.
├── data/
│   ├── knowledge/
│   └── sample/
├── docs/
├── src/
│   └── healthcare_graphrag/
├── tests/
├── docker-compose.yml
├── Makefile
└── pyproject.toml
```

## Staff-Level Engineering Signals

This POC is intentionally structured to show more than "I built a chatbot":

- bounded retries instead of unbounded agent loops
- SQL validation before execution
- read-only query pattern
- explicit state passed between nodes
- documented failure modes
- testable workflow behavior
- architecture docs and roadmap
- clear path from local demo to enterprise GraphRAG

## Next Milestones

- Load dbt `manifest.json` and `catalog.json`
- Add vector retrieval for metric definitions and runbooks
- Add Neo4j lineage graph
- Add Claude/Gemini model adapters
- Add Streamlit or FastAPI UI
- Add eval set for SQL validity, answer groundedness, latency, and fallback behavior

## Safety Note

This repository uses synthetic sample data only. Do not use real PHI in a public repository.

