# Architecture

## Goal

Build a healthcare analytics copilot that can answer metric, lineage, and evidence questions with controlled agent workflows.

## Initial Local Architecture

```mermaid
flowchart TD
    A["Question"] --> B["Metric context node"]
    B --> C["SQL generation node"]
    C --> D["SQL validation node"]
    D --> E{"Valid?"}
    E -- "Retry" --> C
    E -- "Execute" --> F["SQLite execution node"]
    E -- "Fail" --> G["Graceful failure node"]
    F --> H["Answer synthesis node"]
```

## Target Enterprise Architecture

```mermaid
flowchart LR
    U["User"] --> LG["LangGraph orchestrator"]
    LG --> DBT["dbt manifest/catalog"]
    LG --> SQL["Snowflake or Databricks SQL"]
    LG --> VDB["Vector DB"]
    LG --> GDB["Neo4j graph DB"]
    LG --> LLM["Claude/Gemini"]
    DBT --> SYN["Answer synthesis"]
    SQL --> SYN
    VDB --> SYN
    GDB --> SYN
    LLM --> SYN
```

## Design Principles

- Do not let generated SQL execute without validation.
- Keep LLM work behind deterministic gates.
- Use dbt metadata as the source of truth for model and metric definitions.
- Use vector search for fuzzy document recall.
- Use graph traversal for exact lineage and entity relationships.
- Require citations or tool evidence in final answers.

