from pydantic import BaseModel
from typing import List


class Scenario(BaseModel):
    scenario_id: int
    name: str
    description: str
    category: str
    status: str
    created_at: str
    created_by: str


class ScenarioMetrics(BaseModel):
    scenario_id: int
    investment_cost: float
    operational_cost: float
    projected_revenue: float
    projected_savings: float
    affected_subscribers: int
    roi: float
    payback_period_months: float
    projection_period_months: int


class Assumption(BaseModel):
    parameter: str
    value: int | float
    unit: str
    description: str


class ScenarioAssumptions(BaseModel):
    scenario_id: int
    assumptions: list[Assumption]
    risks: list[str]
    dependencies: list[str]


class ScenarioComparisonRequest(BaseModel):
    scenario_ids: list[int]
