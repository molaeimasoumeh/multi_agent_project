from mcp_server.db_connection import get_connection
import sqlglot
from sqlglot import exp
from mcp_server.table_descriptions import (
    SCENARIOS_TABLE_DESCRIPTION, RESULTS_TABLE_DESCRIPTION
)


ALLOWED_TABLES = {
    "Results"
    # "Scenarios"
    # "site_traffic",
    # "vw_summary",
    # "vw_results",
    # "vw_REPORT_SCENARIO",
    # "vw_RevCapexCompare"
}

MAX_QUERY_ROWS = 100


def get_database_schema():
    connection = get_connection()

    try:
        query = """
        SELECT name, type
        FROM sqlite_master
        WHERE type IN ('table', 'view')
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
        """

        result = connection.execute(query).fetchall()

        return [dict(row) for row in result]

    finally:
        connection.close()


def get_table_columns(table_name: str):
    connection = get_connection()

    try:
        # Check whether the table or view exists
        check_query = """
            SELECT name
            FROM sqlite_master
            WHERE type IN ('table', 'view')
              AND name = ?
        """

        exists = connection.execute(
            check_query, (table_name,)
        ).fetchone()

        if exists is None:
            raise ValueError(f"Table or view not found: {table_name}")

        # Get column information
        query = f"PRAGMA table_info('{table_name}')"

        result = connection.execute(query).fetchall()

        return [dict(row) for row in result]

    finally:
        connection.close()



def get_table_schema(table_name: str):
    # Check whether the table is allowed
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Access to this table is not allowed: {table_name}")

    columns = get_table_columns(table_name)

    return {
        "table": table_name,
        "columns": [
            {
                "name": column["name"],
                "type": column["type"],
                "primary_key": bool(column["pk"])
            }
            for column in columns
        ]
    }


# def get_full_database_schema():

#     # Get all tables and views
#     database_objects = get_database_schema()

#     full_schema = {}

#     for obj in database_objects:

#         # Get the object name and type
#         object_name = obj["name"]
#         object_type = obj["type"]

#         # Get columns of the current object
#         columns = get_table_columns(object_name)

#         # Store object information
#         full_schema[object_name] = {
#             "type": object_type,
#             "columns": [
#                 {
#                     "name": column["name"],
#                     "type": column["type"],
#                     "primary_key": bool(column["pk"])
#                 }
#                 for column in columns
#             ]
#         }

#     return full_schema



def get_allowed_database_schema():

    table_descriptions = {
        "Scenarios": SCENARIOS_TABLE_DESCRIPTION,
        "Results": RESULTS_TABLE_DESCRIPTION
    }

    schema = {}

    for table_name in ALLOWED_TABLES:

        table_info = get_table_schema(table_name)

        schema[table_name] = {
            "description": table_descriptions[table_name],
            "columns": table_info["columns"]
        }

    return schema


def validate_sql(query: str):

    if not query or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    try:
        statements = sqlglot.parse(query, read="sqlite")
    except sqlglot.errors.ParseError as error:
        raise ValueError(f"Invalid SQL query: {error}")

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Query):
        raise ValueError("Only SELECT queries are allowed.")

    # Extract tables used in the query
    table_names = get_query_tables(statement)

    # Check whether all tables are allowed
    unauthorized_tables = table_names - ALLOWED_TABLES

    if unauthorized_tables:
        raise ValueError(
            f"Access to these tables is not allowed: {unauthorized_tables}"
        )

    return statement


def get_query_tables(statement):
    # Extract CTE names
    cte_names = {
        cte.alias
        for cte in statement.find_all(exp.CTE)
    }

    # Extract all referenced table names
    all_tables = statement.find_all(exp.Table)

    table_names = {
        table.name
        for table in all_tables
    }

    # Exclude CTE names from table names
    table_names -= cte_names

    return table_names



def execute_readonly_query(query: str):

    # Validate the SQL query
    statement = validate_sql(query)

    # Convert the parsed statement back to SQL
    safe_query = statement.sql(dialect="sqlite")

    connection = get_connection()

    try:
        # Execute the query
        cursor = connection.execute(safe_query)

        # Fetch one extra row to detect whether results were truncated
        rows = cursor.fetchmany(MAX_QUERY_ROWS + 1)

        # Check whether the result exceeds the maximum row limit
        is_truncated = len(rows) > MAX_QUERY_ROWS

        # Keep only the allowed number of rows
        rows = rows[:MAX_QUERY_ROWS]

        return {
            "rows": [dict(row) for row in rows],
            "row_count": len(rows),
            "truncated": is_truncated,
            "message": (
                f"Only the first {MAX_QUERY_ROWS} rows are returned. "
                "The result contains more rows."
                if is_truncated
                else "All matching rows are returned."
            )
        }

    finally:
        connection.close()


# def execute_readonly_query(query: str):

#     # Validate the SQL query
#     statement = validate_sql(query)

#     # Convert the parsed statement back to SQL
#     safe_query = statement.sql(dialect="sqlite")

#     connection = get_connection()

#     try:
#         # Execute the validated query
#         result = connection.execute(safe_query).fetchall()

#         # Convert rows to dictionaries
#         return [dict(row) for row in result]

#     finally:
#         connection.close()