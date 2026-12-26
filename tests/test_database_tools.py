from mcp_server.database_tools import (
    get_allowed_database_schema,
    validate_sql
)

print("Database Schema:")
print(get_allowed_database_schema())

print("\nSQL Validation:")
print(
    validate_sql(
        "SELECT COUNT(*) AS total FROM Results"
    )
)