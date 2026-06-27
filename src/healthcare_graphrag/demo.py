from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from healthcare_graphrag.sample_data import initialize_sqlite_database
from healthcare_graphrag.workflow import build_workflow, initial_state


def main() -> None:
    console = Console()
    db_path = initialize_sqlite_database()
    question = "Show readmission rate by payer."

    app = build_workflow()
    result = app.invoke(initial_state(question, db_path))

    console.print(Panel.fit(question, title="Question"))
    console.print(Panel(result["generated_sql"], title="Validated SQL"))

    table = Table(title="Query Results")
    table.add_column("payer")
    table.add_column("readmission_rate_30d")
    for row in result["query_results"] or []:
        table.add_row(row["payer"], f"{row['readmission_rate_30d']:.1%}")
    console.print(table)

    console.print(Panel(result["final_answer"], title="Final Answer"))
    console.print(f"Retry count: {result['retry_count']}")


if __name__ == "__main__":
    main()

