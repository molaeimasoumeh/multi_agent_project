import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def load_json(filename: str):
    file_path = DATA_DIR / filename
    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_all_scenarios():
    return load_json('scenarios.json')


def get_scenario_by_id(scenario_id: int):
    scenarios = load_json("scenarios.json")

    for scenario in scenarios:
        if scenario["scenario_id"] == scenario_id:
            return scenario

    return None


def get_scenario_metrics(scenario_id: int):
    metrics = load_json("scenario_metrics.json")

    for item in metrics:
        if item["scenario_id"] == scenario_id:
            return item

    return None


def get_scenario_assumptions(scenario_id: int):
    assumptions = load_json("scenario_assumptions.json")

    for item in assumptions:
        if item["scenario_id"] == scenario_id:
            return item

    return None
