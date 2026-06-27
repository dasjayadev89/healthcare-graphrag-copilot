# Staff-Level Talking Points

## Hallucination Handling

I treat LLM outputs as proposals, not facts. The graph validates generated SQL, tool arguments, retrieved evidence, and final answers before continuing.

## Production Stability

The workflow has explicit failure paths: retry, fallback, human approval, and graceful failure. Errors are captured in state instead of crashing the application.

## Cost and Latency

Small deterministic checks and cheaper models handle classification and grading. Larger models are reserved for synthesis and complex reasoning.

## Database Safety

Generated SQL is restricted to read-only queries, approved models, row limits, query timeouts, and validation against known metadata.

## Healthcare Safety

The system supports analytics and operational investigation. It does not provide medical diagnosis or treatment advice, and the public demo uses synthetic data only.

