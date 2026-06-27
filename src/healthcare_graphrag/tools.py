from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


READ_ONLY_PREFIXES = ("SELECT", "WITH")
BLOCKED_KEYWORDS = ("INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "MERGE", "TRUNCATE")


def validate_read_only_sql(sql: str, db_path: Path) -> str | None:
    """Return an error string when SQL is unsafe or invalid; otherwise return None."""
    normalized = " ".join(sql.strip().upper().split())

    if not normalized.startswith(READ_ONLY_PREFIXES):
        return "Only read-only SELECT or WITH queries are allowed."

    for keyword in BLOCKED_KEYWORDS:
        if f" {keyword} " in f" {normalized} ":
            return f"Blocked keyword found: {keyword}"

    try:
        with sqlite3.connect(db_path) as connection:
            connection.execute(f"EXPLAIN QUERY PLAN {sql}")
    except sqlite3.Error as exc:
        return str(exc)

    return None


def execute_read_only_sql(sql: str, db_path: Path, max_rows: int = 100) -> list[dict[str, Any]]:
    """Execute validated read-only SQL and return rows as dictionaries."""
    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.execute(sql)
        rows = cursor.fetchmany(max_rows)
        return [dict(row) for row in rows]


def load_metric_context() -> str:
    return """
Approved metric: readmission_rate_30d
Definition: percentage of encounters with unplanned readmission within 30 days.
Approved tables:
- patients(patient_id, age_group, payer)
- encounters(encounter_id, patient_id, encounter_date, encounter_type)
- readmissions(encounter_id, readmitted_30d, readmission_type)
Recommended join path:
patients.patient_id = encounters.patient_id
encounters.encounter_id = readmissions.encounter_id
""".strip()

