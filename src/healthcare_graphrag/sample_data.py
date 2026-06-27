from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DATA_DIR = PROJECT_ROOT / "data" / "sample"
RUNTIME_DIR = PROJECT_ROOT / "data" / "runtime"
SQLITE_PATH = RUNTIME_DIR / "healthcare_demo.sqlite3"


def initialize_sqlite_database(db_path: Path = SQLITE_PATH) -> Path:
    """Create a local SQLite database from the sample healthcare CSV files."""
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as connection:
        connection.execute("DROP TABLE IF EXISTS patients")
        connection.execute("DROP TABLE IF EXISTS encounters")
        connection.execute("DROP TABLE IF EXISTS readmissions")

        connection.execute(
            """
            CREATE TABLE patients (
                patient_id TEXT PRIMARY KEY,
                age_group TEXT NOT NULL,
                payer TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE encounters (
                encounter_id TEXT PRIMARY KEY,
                patient_id TEXT NOT NULL,
                encounter_date TEXT NOT NULL,
                encounter_type TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE readmissions (
                encounter_id TEXT PRIMARY KEY,
                readmitted_30d INTEGER NOT NULL,
                readmission_type TEXT NOT NULL
            )
            """
        )

        _load_csv(connection, "patients", SAMPLE_DATA_DIR / "patients.csv")
        _load_csv(connection, "encounters", SAMPLE_DATA_DIR / "encounters.csv")
        _load_csv(connection, "readmissions", SAMPLE_DATA_DIR / "readmissions.csv")

    return db_path


def _load_csv(connection: sqlite3.Connection, table_name: str, csv_path: Path) -> None:
    with csv_path.open(newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)
        columns = reader.fieldnames or []

    placeholders = ", ".join(["?"] * len(columns))
    column_sql = ", ".join(columns)
    values = [[row[column] for column in columns] for row in rows]
    connection.executemany(
        f"INSERT INTO {table_name} ({column_sql}) VALUES ({placeholders})",
        values,
    )

