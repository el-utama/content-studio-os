"""Metrics with explicit denominators and missing-data handling."""
from statistics import median


def ratio(numerator, denominator):
    if numerator is None or denominator is None or denominator <= 0:
        return None
    if numerator < 0:
        raise ValueError("Metric counts cannot be negative")
    return numerator / denominator


def summarize(posts: list[dict]) -> dict:
    """Summarize one comparable cohort. Missing observations remain unknown."""
    if not posts:
        return {"count": 0, "median_engagement_by_reach": None}
    cohorts = {(p.get("platform"), p.get("format"), p.get("distribution")) for p in posts}
    if len(cohorts) != 1:
        raise ValueError("Separate platform, format and distribution cohorts")
    rates = [ratio(p.get("interactions"), p.get("reach")) for p in posts]
    known = [r for r in rates if r is not None]
    return {"count": len(posts), "known_rates": len(known),
            "median_engagement_by_reach": median(known) if known else None}


def experiment(variable: str, control: str, kpi: str, review_window: str) -> dict:
    if not all((variable, control, kpi, review_window)):
        raise ValueError("Experiment requires variable, control, KPI and review window")
    return {"variable": variable, "control": control, "kpi": kpi,
            "review_window": review_window, "status": "hypothesis"}
