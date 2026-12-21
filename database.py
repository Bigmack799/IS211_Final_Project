"""
IS 211 Final Project
Quality & Technology Insights

Database connection and initialization module.
"""

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "blog.db"
SCHEMA = BASE_DIR / "schema.sql"


def get_db_connection():
    """Establish a connection to the SQLite database."""

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    """Create the database tables using schema.sql."""

    conn = get_db_connection()

    try:
        with open(SCHEMA, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
    print(f"Database location: {DATABASE}")
