from mcp_server.database_tools import validate_sql

queries = [
    "SELECT * FROM Results",
    "WITH data AS (SELECT * FROM Results) SELECT * FROM data",
    "DELETE FROM Results",
    "DROP TABLE Results",
    "SELECT * FROM Results; DELETE FROM Results"
]

for query in queries:
    try:
        validate_sql(query)
        print(f"ALLOWED: {query}")
    except ValueError as error:
        print(f"REJECTED: {query} | {error}")