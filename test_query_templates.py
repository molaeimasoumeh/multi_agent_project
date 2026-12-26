from mcp_server.query_templates import (
    QueryTemplateManager,
    QueryTemplateError
)


manager = QueryTemplateManager()

print("Available Query Templates:")
print(manager.list_queries())


print("\nTesting Query Preparation:")

prepared = manager.prepare_query(
    "year_vendor_summary",
    {
        "scenario": "Hi_40",
        "year": 1406
    }
)

print("Query ID:", prepared["query_id"])
print("Question:", prepared["question"])
print("Parameters:", prepared["parameters"])
print("\nSQL:")
print(prepared["sql"])


print("\nTesting Invalid Parameters:")

try:
    manager.prepare_query(
        "year_vendor_summary",
        {
            "scenario": "Hi_40",
            "year": 1500
        }
    )

except QueryTemplateError as error:
    print("Validation correctly rejected:", error)