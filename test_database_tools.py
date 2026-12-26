
from mcp_server.database_tools import execute_readonly_query


query = """
SELECT Id, Scenario, SiteCode, Year
FROM Results
ORDER BY Id
"""


print("Testing first page...")

first_page = execute_readonly_query(
    query=query,
    offset=0,
    page_size=100
)

print("Rows:", first_page["returned_rows"])
print("Has more:", first_page["has_more"])
print("Next offset:", first_page["next_offset"])


if first_page["has_more"]:

    print("\nTesting second page...")

    second_page = execute_readonly_query(
        query=query,
        offset=first_page["next_offset"],
        page_size=100
    )

    print("Rows:", second_page["returned_rows"])
    print("Has more:", second_page["has_more"])
    print("Next offset:", second_page["next_offset"])


print("\nTesting invalid DELETE query...")

try:
    execute_readonly_query(
        query="DELETE FROM Results"
    )

except ValueError as error:
    print("Blocked successfully:", error)


print("\nTesting unauthorized table...")

try:
    execute_readonly_query(
        query="SELECT * FROM Scenarios"
    )

except ValueError as error:
    print("Blocked successfully:", error)


print("\nAll tests completed.")
