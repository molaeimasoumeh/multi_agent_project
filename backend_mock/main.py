from fastapi import FastAPI, HTTPException

from backend_mock import services
from backend_mock import calculations

from backend_mock.schemas import (
    Scenario,
    ScenarioMetrics,
    ScenarioAssumptions
)

app = FastAPI(
    title="Scenario Management API",
    description="API for retrieving and analyzing telecom scenarios",
    version="1.0.0"
)


@app.get("/scenarios", response_model=list[Scenario])
def get_all_scenarios():
    return services.get_all_scenarios()


@app.get("/scenarios/{scenario_id}", response_model=Scenario)
def get_scenario(scenario_id: int):
    scenario = services.get_scenario_by_id(scenario_id)

    if scenario is None:
        raise HTTPException(status_code=404, detail="Scenario not found")

    return scenario


@app.get("/scenarios/{scenario_id}/metrics", response_model=ScenarioMetrics)
def get_scenario_metrics(scenario_id: int):
    metrics = services.get_scenario_metrics(scenario_id)

    if metrics is None:
        raise HTTPException(status_code=404, detail="Scenario metrics not found")

    return metrics


@app.get("/scenarios/{scenario_id}/assumptions", response_model=ScenarioAssumptions)
def get_scenario_assumptions(scenario_id: int):
    assumptions = services.get_scenario_assumptions(scenario_id)

    if assumptions is None:
        raise HTTPException(status_code=404, detail="Scenario assumptions not found")

    return assumptions


@app.get("/scenarios/{scenario_id}/analysis")
def get_scenario_analysis(scenario_id: int):
    metrics = services.get_scenario_metrics(scenario_id)

    if metrics is None:
        raise HTTPException(status_code=404, detail="Scenario metrics not found")

    return {
        "scenario_id": scenario_id,
        "net_benefit": calculations.calculate_net_benefit(metrics),
        "roi": calculations.calculate_roi(metrics),
        "payback_period_months": calculations.calculate_payback_period(metrics)
    }