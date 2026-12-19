
import httpx


class ScenarioAPIClient:

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def get_all_scenarios(self):
        response = httpx.get(f"{self.base_url}/scenarios")
        response.raise_for_status()
        return response.json()

    def get_scenario(self, scenario_id: int):
        response = httpx.get(
            f"{self.base_url}/scenarios/{scenario_id}"
        )
        response.raise_for_status()
        return response.json()

    def get_scenario_metrics(self, scenario_id: int):
        response = httpx.get(
            f"{self.base_url}/scenarios/{scenario_id}/metrics"
        )
        response.raise_for_status()
        return response.json()

    def get_scenario_assumptions(self, scenario_id: int):
        response = httpx.get(
            f"{self.base_url}/scenarios/{scenario_id}/assumptions"
        )
        response.raise_for_status()
        return response.json()

    def get_scenario_analysis(self, scenario_id: int):
        response = httpx.get(
            f"{self.base_url}/scenarios/{scenario_id}/analysis"
        )
        response.raise_for_status()
        return response.json()
