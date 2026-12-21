"""
IS 211 Final Project

Create demonstration users and default categories.
"""

from werkzeug.security import generate_password_hash
from database import get_db_connection, init_db


def seed_database():
    """Populate the database with demonstration records."""

    init_db()
    conn = get_db_connection()

    users = [
        ("admin", "Admin123!", "Blog Administrator"),
        ("editor", "Editor123!", "Blog Editor")
    ]

    categories = [
        "Manufacturing Quality",
        "Information Technology",
        "Data Analytics",
        "Cybersecurity",
        "Professional Development"
    ]

    try:
        for username, password, display_name in users:

            conn.execute(
                """
                INSERT OR IGNORE INTO users
                (username, password_hash, display_name)
                VALUES (?, ?, ?)
                """,
                (
                    username,
                    generate_password_hash(password),
                    display_name
                )
            )

            user = conn.execute(
                """
                SELECT user_id FROM users
                WHERE username = ?
                """,
                (username,)
            ).fetchone()

            for category in categories:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO categories
                    (user_id, name)
                    VALUES (?, ?)
                    """,
                    (user["user_id"], category)
                )

        conn.commit()

        print("Database seeded successfully.")
        print("Demonstration users and categories created.")

    finally:
        conn.close()


if __name__ == "__main__":
    seed_database()
