
import unittest

from fastapi.testclient import TestClient
from backend_mock.main import app


client = TestClient(app)


class TestBackendAPI(unittest.TestCase):

    def test_get_all_scenarios(self):
        response = client.get("/scenarios")

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)
        self.assertGreater(len(response.json()), 0)

    def test_get_scenario_by_id(self):
        response = client.get("/scenarios/101")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["scenario_id"], 101)
        self.assertEqual(
            response.json()["name"],
            "5G Coverage Expansion"
        )

    def test_get_scenario_not_found(self):
        response = client.get("/scenarios/999")

        self.assertEqual(response.status_code, 404)

    def test_get_scenario_metrics(self):
        response = client.get("/scenarios/101/metrics")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["scenario_id"], 101)
        self.assertIn("investment_cost", response.json())
        self.assertIn("projected_revenue", response.json())

    def test_get_scenario_assumptions(self):
        response = client.get("/scenarios/101/assumptions")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["scenario_id"], 101)
        self.assertIn("assumptions", response.json())
        self.assertIn("risks", response.json())
        self.assertIn("dependencies", response.json())

    def test_get_scenario_analysis(self):
        response = client.get("/scenarios/101/analysis")

        self.assertEqual(response.status_code, 200)

        result = response.json()

        self.assertEqual(result["scenario_id"], 101)
        self.assertAlmostEqual(result["net_benefit"], 5400)
        self.assertAlmostEqual(result["roi"], 180)
        self.assertAlmostEqual(
            result["payback_period_months"],
            3000 / ((8500 + 500 - 600) / 12)
        )

    def test_analysis_scenario_not_found(self):
        response = client.get("/scenarios/999/analysis")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
