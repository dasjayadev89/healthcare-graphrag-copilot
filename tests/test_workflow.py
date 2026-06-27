from healthcare_graphrag.sample_data import initialize_sqlite_database
from healthcare_graphrag.workflow import build_workflow, initial_state


def test_self_correcting_sql_workflow(tmp_path):
    db_path = initialize_sqlite_database(tmp_path / "healthcare.sqlite3")
    app = build_workflow()

    result = app.invoke(initial_state("Show readmission rate by payer.", db_path))

    assert result["validation_error"] is None
    assert result["retry_count"] == 2
    assert result["query_results"]
    assert "highest sample 30-day readmission rate" in result["final_answer"]

