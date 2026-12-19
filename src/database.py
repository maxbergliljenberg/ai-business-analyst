
import sqlite3
from pathlib import Path
from contextlib import closing

project_dir = Path(__file__).resolve().parents[1]
db_path = project_dir / "data" / "adventureworks.db"


def connect_read_only():

    connection = sqlite3.connect(
        db_path.as_uri() + "?mode=ro",
        uri=True
    )

    connection.execute("PRAGMA query_only = ON")

    return connection


def get_database_schema():

    with closing(connect_read_only()) as connection:

        rows = connection.execute("""
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

    return "\n\n".join(row[0] for row in rows)


if __name__ == "__main__":
    print(get_database_schema())
