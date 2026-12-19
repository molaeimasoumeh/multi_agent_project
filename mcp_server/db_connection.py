
import sqlite3
from pathlib import Path


# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Define the database file path
DB_PATH = PROJECT_ROOT / "data" / "network_readonly.db"


def get_connection():

    # Check whether the database file exists
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database file not found: {DB_PATH}"
        )

    # Open a read-only database connection
    connection = sqlite3.connect(
        f"{DB_PATH.as_uri()}?mode=ro",
        uri=True
    )

    # Return rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    # Enable query-only mode
    connection.execute("PRAGMA query_only = ON")

    return connection
