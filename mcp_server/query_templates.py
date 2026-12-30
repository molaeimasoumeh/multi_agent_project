
from typing import Any

from agent.knowledge.catalog_loader import load_knowledge_base


class QueryTemplateError(Exception):
    """Raised when a verified query template is invalid."""


class QueryTemplateManager:

    def __init__(self):
        knowledge = load_knowledge_base()

        verified_queries = knowledge.get("verified_queries") or {}
        self.queries = verified_queries.get("queries", {})

        if not self.queries:
            raise QueryTemplateError(
                "No verified queries were found."
            )

    def list_queries(self) -> list[str]:
        """Return the IDs of all verified query templates."""
        return list(self.queries.keys())

    def get_template(self, query_id: str) -> dict[str, Any]:
        """Retrieve and validate a query template."""

        if query_id not in self.queries:
            raise QueryTemplateError(
                f"Unknown query template: {query_id}"
            )

        template = self.queries[query_id]

        required_fields = {
            "question",
            "parameters",
            "returns",
            "sql"
        }

        missing_fields = required_fields - set(template.keys())

        if missing_fields:
            raise QueryTemplateError(
                f"Invalid template '{query_id}'. "
                f"Missing fields: {sorted(missing_fields)}"
            )

        return template

    def list_query_details(self) -> list[dict[str, Any]]:
        """
        Return verified query examples, including their SQL.

        These examples help the agent understand existing
        query patterns and business calculations.
        """

        query_details = []

        for query_id in self.list_queries():

            template = self.get_template(query_id)

            query_details.append({
                "query_id": query_id,
                "question": template["question"],
                "returns": template["returns"],
                "parameters": template["parameters"],
                "sql": template["sql"]
            })

        return query_details
