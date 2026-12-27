from typing import Any

from agent.knowledge.catalog_loader import load_knowledge_base


class QueryTemplateError(Exception):
    """Raised when a verified query template is invalid."""


class QueryTemplateManager:

    ALLOWED_MODEL_TYPES = {
        "expansion",
        "legacy_financing"
    }

    MIN_YEAR = 1405
    MAX_YEAR = 1410

    MIN_LIMIT = 1
    MAX_LIMIT = 500

    def __init__(self):

        knowledge = load_knowledge_base()

        self.queries = knowledge.get(
            "verified_queries"
        ).get("queries", {})

        if not self.queries:
            raise QueryTemplateError(
                "No verified queries were found."
            )

    def list_queries(self) -> list[str]:

        return list(self.queries.keys())

    def get_template(self, query_id: str) -> dict[str, Any]:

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

    def validate_parameters(
        self,
        query_id: str,
        parameters: dict[str, Any]
    ) -> dict[str, Any]:

        template = self.get_template(query_id)

        if not isinstance(parameters, dict):
            raise QueryTemplateError(
                "Parameters must be provided as a dictionary."
            )

        required_parameters = set(template["parameters"])
        supplied_parameters = set(parameters.keys())

        missing = required_parameters - supplied_parameters
        unexpected = supplied_parameters - required_parameters

        if missing:
            raise QueryTemplateError(
                f"Missing parameters: {sorted(missing)}"
            )

        if unexpected:
            raise QueryTemplateError(
                f"Unexpected parameters: {sorted(unexpected)}"
            )

        validated = {}

        for name in required_parameters:

            value = parameters[name]

            if name in {"scenario", "scenario_a", "scenario_b", "site_code"}:

                if not isinstance(value, str) or not value.strip():
                    raise QueryTemplateError(
                        f"Parameter '{name}' must be a non-empty string."
                    )

                validated[name] = value.strip()

            elif name == "year":

                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or not self.MIN_YEAR <= value <= self.MAX_YEAR
                ):
                    raise QueryTemplateError(
                        f"Year must be between "
                        f"{self.MIN_YEAR} and {self.MAX_YEAR}."
                    )

                validated[name] = value

            elif name == "model_type":

                if value not in self.ALLOWED_MODEL_TYPES:
                    raise QueryTemplateError(
                        f"Invalid model_type: {value}"
                    )

                validated[name] = value

            elif name == "limit":

                if (
                    isinstance(value, bool)
                    or not isinstance(value, int)
                    or not self.MIN_LIMIT <= value <= self.MAX_LIMIT
                ):
                    raise QueryTemplateError(
                        f"Limit must be between "
                        f"{self.MIN_LIMIT} and {self.MAX_LIMIT}."
                    )

                validated[name] = value

            else:
                raise QueryTemplateError(
                    f"Unsupported parameter: {name}"
                )

        return validated

    def prepare_query(self, query_id: str, parameters: dict[str, Any]) -> dict[str, Any]:
        template = self.get_template(query_id)

        validated_parameters = self.validate_parameters(
            query_id,
            parameters
        )

        return {
            "query_id": query_id,
            "question": template["question"],
            "returns": template["returns"],
            "sql": template["sql"],
            "parameters": validated_parameters
        }


    def list_query_details(self) -> list[dict[str, Any]]:
        """
        Return metadata of all verified queries without exposing SQL.
        """

        query_details = []

        for query_id in self.list_queries():

            template = self.get_template(query_id)

            query_details.append({
                "query_id": query_id,
                "question": template["question"],
                "returns": template["returns"],
                "parameters": template["parameters"]
            })

        return query_details