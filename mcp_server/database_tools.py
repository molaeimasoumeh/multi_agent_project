from mcp_server.db_connection import get_connection

import sqlglot
from sqlglot import exp


# Keep the allowlist restrictive until the runtime database is verified.
ALLOWED_TABLES = {
    "Results"
}

DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 1000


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
        check_query = """
            SELECT name
            FROM sqlite_master
            WHERE type IN ('table', 'view')
            AND name = ?
        """

        exists = connection.execute(
            check_query,
            (table_name,)
        ).fetchone()

        if exists is None:
            raise ValueError(
                f"Table or view not found: {table_name}"
            )

        # Escape the identifier before using it in PRAGMA.
        safe_table_name = table_name.replace("'", "''")
        query = f"PRAGMA table_info('{safe_table_name}')"

        result = connection.execute(query).fetchall()

        return [dict(row) for row in result]

    finally:
        connection.close()


def get_table_schema(table_name: str):

    if table_name not in ALLOWED_TABLES:
        raise ValueError(
            f"Access to this table is not allowed: {table_name}"
        )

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


def get_allowed_database_schema():

    schema = {}

    for table_name in sorted(ALLOWED_TABLES):

        table_info = get_table_schema(table_name)

        schema[table_name] = {
            "columns": table_info["columns"]
        }

    return schema


def get_query_tables(statement):

    cte_names = {
        cte.alias
        for cte in statement.find_all(exp.CTE)
    }

    all_tables = statement.find_all(exp.Table)

    table_names = set()

    for table in all_tables:

        # Reject database-qualified or catalog-qualified table references.
        if table.db or table.catalog:
            raise ValueError(
                "Database-qualified table references are not allowed."
            )

        table_names.add(table.name)

    return table_names - cte_names


def validate_sql(query: str):

    if not query or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    try:
        statements = sqlglot.parse(
            query,
            read="sqlite"
        )

    except sqlglot.errors.ParseError as error:
        raise ValueError(
            f"Invalid SQL query: {error}"
        ) from error

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is allowed."
        )

    statement = statements[0]

    if not isinstance(statement, exp.Query):
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    # Pagination is managed by this tool, not by the model.
    if statement.find(exp.Limit) or statement.find(exp.Offset):
        raise ValueError(
            "Do not use LIMIT or OFFSET. "
            "The database tool manages pagination automatically."
        )

    table_names = get_query_tables(statement)

    unauthorized_tables = table_names - ALLOWED_TABLES

    if unauthorized_tables:
        raise ValueError(
            "Access to these tables is not allowed: "
            f"{sorted(unauthorized_tables)}"
        )

    return statement


def execute_readonly_query(
    query: str,
    offset: int = 0,
    page_size: int = DEFAULT_PAGE_SIZE
):

    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError(
            "Offset must be a non-negative integer."
        )

    if (
        isinstance(page_size, bool)
        or not isinstance(page_size, int)
        or not 1 <= page_size <= MAX_PAGE_SIZE
    ):
        raise ValueError(
            f"Page size must be between 1 and {MAX_PAGE_SIZE}."
        )

    statement = validate_sql(query)

    safe_query = statement.sql(dialect="sqlite")

    paginated_query = (
        f"{safe_query} LIMIT ? OFFSET ?"
    )

    connection = get_connection()

    try:

        cursor = connection.execute(
            paginated_query,
            (page_size + 1, offset)
        )

        rows = cursor.fetchmany(page_size + 1)

        has_more = len(rows) > page_size

        rows = rows[:page_size]

        next_offset = (
            offset + len(rows)
            if has_more
            else None
        )

        return {
            "rows": [dict(row) for row in rows],
            "returned_rows": len(rows),
            "offset": offset,
            "page_size": page_size,
            "has_more": has_more,
            "next_offset": next_offset,
            "message": (
                "More rows are available. "
                "Request the next page using next_offset."
                if has_more
                else "This is the last page. "
                     "No additional rows are available."
            )
        }

    finally:
        connection.close()