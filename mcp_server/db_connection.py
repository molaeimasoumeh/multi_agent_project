
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "MyDatabase_v3.db"


def get_connection():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database file not found: {DB_PATH}"
        )

    connection = sqlite3.connect(
        f"{DB_PATH.as_uri()}?mode=ro",
        uri=True,
        timeout=30.0
    )

    connection.row_factory = sqlite3.Row

    # Prevent any database modification through this connection.
    connection.execute("PRAGMA query_only = ON")

    # Wait up to 30 seconds if the database is temporarily locked.
    connection.execute("PRAGMA busy_timeout = 30000")

    return connection
