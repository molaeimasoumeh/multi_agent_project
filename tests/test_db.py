from mcp_server.database_tools import get_full_database_schema
from mcp_server.db_connection import get_connection


connection = get_connection()

try:
    cursor = connection.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type IN ('table', 'view') "
        "ORDER BY name"
    )

    for row in cursor.fetchall():
        print(row["name"])

finally:
    connection.close()


schema = get_full_database_schema()

for table_name, details in schema.items():
    print(f"\n{table_name} ({details['type']})")

    for column in details["columns"]:
        print(f"  - {column['name']}: {column['type']}")