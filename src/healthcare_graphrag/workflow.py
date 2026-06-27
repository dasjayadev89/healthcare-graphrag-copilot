from __future__ import annotations

from pathlib import Path
from typing import Literal, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from healthcare_graphrag.sample_data import SQLITE_PATH
from healthcare_graphrag.tools import execute_read_only_sql, load_metric_context, validate_read_only_sql


class HealthcareSQLState(TypedDict):
    question: str
    db_path: str
    metric_context: str
    generated_sql: Optional[str]
    validation_error: Optional[str]
    retry_count: int
    query_results: Optional[list[dict]]
    final_answer: Optional[str]


def load_context_node(state: HealthcareSQLState) -> dict:
    return {"metric_context": load_metric_context()}


def generate_sql_node(state: HealthcareSQLState) -> dict:
    retry_count = state.get("retry_count", 0)

    if retry_count == 0:
        sql = """
        SELECT p.payer, AVG(r.patient_readmit_rate) AS readmission_rate_30d
        FROM patients p
        JOIN encounters e ON p.patient_id = e.patient_id
        JOIN readmissions r ON e.encounter_id = r.encounter_id
        GROUP BY p.payer
        ORDER BY readmission_rate_30d DESC
        """
    else:
        sql = """
        SELECT p.payer, AVG(r.readmitted_30d) AS readmission_rate_30d
        FROM patients p
        JOIN encounters e ON p.patient_id = e.patient_id
        JOIN readmissions r ON e.encounter_id = r.encounter_id
        GROUP BY p.payer
        ORDER BY readmission_rate_30d DESC
        """

    return {
        "generated_sql": sql.strip(),
        "retry_count": retry_count + 1,
    }


def validate_sql_node(state: HealthcareSQLState) -> dict:
    sql = state["generated_sql"]
    if not sql:
        return {"validation_error": "No SQL was generated."}

    error = validate_read_only_sql(sql, Path(state["db_path"]))
    return {"validation_error": error}


def route_after_validation(state: HealthcareSQLState) -> Literal["retry", "execute", "fail"]:
    if state["validation_error"]:
        if state["retry_count"] >= 3:
            return "fail"
        return "retry"
    return "execute"


def execute_sql_node(state: HealthcareSQLState) -> dict:
    sql = state["generated_sql"]
    if not sql:
        return {"query_results": []}
    return {"query_results": execute_read_only_sql(sql, Path(state["db_path"]))}


def summarize_node(state: HealthcareSQLState) -> dict:
    rows = state.get("query_results") or []
    if not rows:
        return {"final_answer": "No rows were returned for the validated query."}

    highest = rows[0]
    answer = (
        f"{highest['payer']} has the highest sample 30-day readmission rate "
        f"at {highest['readmission_rate_30d']:.1%}. "
        "This result uses the approved readmissions table and the readmitted_30d field. "
        "The sample data is synthetic and intended for workflow demonstration only."
    )
    return {"final_answer": answer}


def graceful_failure_node(state: HealthcareSQLState) -> dict:
    return {
        "final_answer": (
            "The workflow could not produce validated SQL after the retry limit. "
            f"Last validation error: {state['validation_error']}"
        )
    }


def build_workflow():
    builder = StateGraph(HealthcareSQLState)
    builder.add_node("load_context", load_context_node)
    builder.add_node("generate_sql", generate_sql_node)
    builder.add_node("validate_sql", validate_sql_node)
    builder.add_node("execute_sql", execute_sql_node)
    builder.add_node("summarize", summarize_node)
    builder.add_node("graceful_failure", graceful_failure_node)

    builder.add_edge(START, "load_context")
    builder.add_edge("load_context", "generate_sql")
    builder.add_edge("generate_sql", "validate_sql")
    builder.add_conditional_edges(
        "validate_sql",
        route_after_validation,
        {
            "retry": "generate_sql",
            "execute": "execute_sql",
            "fail": "graceful_failure",
        },
    )
    builder.add_edge("execute_sql", "summarize")
    builder.add_edge("summarize", END)
    builder.add_edge("graceful_failure", END)

    return builder.compile()


def initial_state(question: str, db_path: Path = SQLITE_PATH) -> HealthcareSQLState:
    return {
        "question": question,
        "db_path": str(db_path),
        "metric_context": "",
        "generated_sql": None,
        "validation_error": None,
        "retry_count": 0,
        "query_results": None,
        "final_answer": None,
    }

