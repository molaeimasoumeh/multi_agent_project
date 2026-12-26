
import re

from mcp_server.db_connection import get_connection

import sqlglot
from sqlglot import exp

from agent.knowledge.catalog_loader import load_knowledge_base


# Only these tables can be queried by the Network Agent.
ALLOWED_TABLES = {
    "Results",
    "Scenarios"
}

DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 1000


def get_data_dictionary():

    knowledge = load_knowledge_base()

    data_dictionary = knowledge.get("data_dictionary")

    return data_dictionary.get("tables", {})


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

    dictionary = get_data_dictionary()

    if table_name not in dictionary:
        raise ValueError(
            f"Table definition not found in data dictionary: {table_name}"
        )

    table_definition = dictionary[table_name]
    column_definitions = table_definition.get("columns", {})

    runtime_columns = get_table_columns(table_name)

    columns = []

    for column in runtime_columns:

        column_name = column["name"]
        definition = column_definitions.get(column_name, {})

        columns.append({
            "name": column_name,
            "type": column["type"],
            "primary_key": bool(column["pk"]),
            "nullable": definition.get("nullable"),
            "role": definition.get("role"),
            "unit": definition.get("unit"),
            "description": definition.get(
                "description",
                "No description is available in the data dictionary."
            )
        })

    return {
        "table": table_name,
        "grain": table_definition.get("grain"),
        "primary_key": table_definition.get("primary_key", []),
        "columns": columns
    }


def get_allowed_database_schema():

    schema = {}

    for table_name in sorted(ALLOWED_TABLES):

        table_info = get_table_schema(table_name)

        schema[table_name] = {
            "grain": table_info["grain"],
            "primary_key": table_info["primary_key"],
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

        if table.db or table.catalog:
            raise ValueError(
                "Database-qualified table references are not allowed."
            )

        table_names.add(table.name)

    return table_names - cte_names


def validate_sql(
    query: str,
    allow_limit: bool = False
):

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

    if statement.find(exp.Offset):
        raise ValueError(
            "OFFSET is not allowed."
        )

    if not allow_limit and statement.find(exp.Limit):
        raise ValueError(
            "Do not use LIMIT. "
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


def validate_pagination(
    offset: int,
    page_size: int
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


def execute_readonly_query(
    query: str,
    offset: int = 0,
    page_size: int = DEFAULT_PAGE_SIZE
):

    validate_pagination(offset, page_size)

    statement = validate_sql(query)

    safe_query = statement.sql(dialect="sqlite")

    paginated_query = (
        f"{safe_query} LIMIT ? OFFSET ?"
    )

    connection = get_connection()

    try:

        connection.execute("PRAGMA query_only = ON")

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


def execute_verified_query(
    query: str,
    parameters: dict
):

    if not isinstance(parameters, dict):
        raise ValueError(
            "Query parameters must be provided as a dictionary."
        )

    statement = validate_sql(
        query,
        allow_limit=True
    )

    # Extract named SQLite parameters such as :scenario and :year.
    required_parameters = set(
        re.findall(
            r"(?<!:):([A-Za-z_][A-Za-z0-9_]*)",
            query
        )
    )

    supplied_parameters = set(parameters.keys())

    missing = required_parameters - supplied_parameters
    unexpected = supplied_parameters - required_parameters

    if missing:
        raise ValueError(
            f"Missing SQL parameters: {sorted(missing)}"
        )

    if unexpected:
        raise ValueError(
            f"Unexpected SQL parameters: {sorted(unexpected)}"
        )

    # A verified query must use a bound parameter for its LIMIT.
    if statement.find(exp.Limit):
        limit_parameter = re.search(
            r"\bLIMIT\s+:(\w+)",
            query,
            re.IGNORECASE
        )

        if not limit_parameter:
            raise ValueError(
                "LIMIT in a verified query must use a named parameter."
            )

        if limit_parameter.group(1) not in parameters:
            raise ValueError(
                "The LIMIT parameter was not supplied."
            )

    connection = get_connection()

    try:

        connection.execute("PRAGMA query_only = ON")

        cursor = connection.execute(
            query,
            parameters
        )

        rows = cursor.fetchall()

        return {
            "rows": [dict(row) for row in rows],
            "returned_rows": len(rows),
            "message": "Verified query executed successfully."
        }

    finally:
        connection.close()
