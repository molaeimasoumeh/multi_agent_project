from typing import Any


def calculate_net_benefit(metrics: dict) -> float:
    """
    Calculate the net financial benefit of a scenario.
    All monetary values are in million Toman.
    """
    return (
        metrics["projected_revenue"]
        + metrics["projected_savings"]
        - metrics["investment_cost"]
        - metrics["operational_cost"]
    )


def calculate_roi(metrics: dict) -> float:
    """
    Calculate Return on Investment (ROI) as a percentage.
    """
    investment = metrics["investment_cost"]

    if investment <= 0:
        raise ValueError("Investment cost must be greater than zero.")

    net_benefit = calculate_net_benefit(metrics)

    return (net_benefit / investment) * 100


def calculate_payback_period(metrics: dict) -> float:
    """
    Calculate the payback period in months.
    """
    investment = metrics["investment_cost"]
    revenue = metrics["projected_revenue"]
    savings = metrics["projected_savings"]
    operational_cost = metrics["operational_cost"]
    projection_period = metrics["projection_period_months"]

    if investment <= 0:
        raise ValueError("Investment cost must be greater than zero.")

    if projection_period <= 0:
        raise ValueError("Projection period must be greater than zero.")

    monthly_net_benefit = (
        revenue + savings - operational_cost
    ) / projection_period

    if monthly_net_benefit <= 0:
        return float("inf")

    return investment / monthly_net_benefit
