"""
Financial Underwriting Model
Implements: Expected Recovery (ER), Expected Net Recovery (ENR),
and Scenario Analysis (Optimistic / Base / Pessimistic) as described
in the LitFund Pakistan research (Sections 2.11, 3.18, 3.19).
"""


def calculate_expected_recovery(claim_value: float, probability_of_recovery: float) -> float:
    """
    ER = Claim Value (CV) x Probability of Recovery (PR)
    probability_of_recovery is expected as a percentage (0-100).
    """
    pr_fraction = probability_of_recovery / 100
    return round(claim_value * pr_fraction, 2)


def calculate_expected_net_recovery(expected_recovery: float, estimated_costs: float) -> float:
    """
    ENR = Expected Recovery (ER) - Costs
    """
    return round(expected_recovery - estimated_costs, 2)


def estimate_costs(claim_value: float, funding_required: float) -> float:
    """
    Simple cost estimation model: legal/expert costs are typically a
    portion of the funding requirement. This can be refined once
    real stakeholder cost data is available.
    """
    return round(funding_required * 0.15, 2)  # assumes 15% overhead on funding


def scenario_analysis(claim_value: float, funding_required: float):
    """
    Generates Optimistic, Base, and Pessimistic recovery scenarios,
    matching the report's Section 3.19 Scenario Analysis.
    """
    scenarios = {
        "Optimistic": {"probability": 80, "duration_multiplier": 0.7},
        "Base": {"probability": 50, "duration_multiplier": 1.0},
        "Pessimistic": {"probability": 25, "duration_multiplier": 1.5},
    }

    results = {}
    costs = estimate_costs(claim_value, funding_required)

    for name, params in scenarios.items():
        er = calculate_expected_recovery(claim_value, params["probability"])
        enr = calculate_expected_net_recovery(er, costs)
        results[name] = {
            "probability_of_recovery": params["probability"],
            "expected_recovery": er,
            "expected_net_recovery": enr,
            "costs": costs,
        }

    return results


def calculate_funding_suitability(
    claim_value: float,
    funding_required: float,
    expected_net_recovery: float,
    lfrs_score: float,
) -> str:
    """
    Funding suitability logic (Section 3.18.1): a high LFRS alone does
    NOT guarantee suitability - the relationship between funding
    required and expected net recovery also matters.
    """
    if funding_required <= 0:
        return "Not Suitable"

    coverage_ratio = expected_net_recovery / funding_required

    if lfrs_score >= 80 and coverage_ratio >= 3:
        return "Highly Suitable"
    elif lfrs_score >= 65 and coverage_ratio >= 2:
        return "Suitable"
    elif lfrs_score >= 50 and coverage_ratio >= 1:
        return "Conditional - Further Due Diligence Required"
    else:
        return "Not Suitable at Initial Screening"


def calculate_return_scenarios(expected_recovery: float, funding_required: float):
    """
    Demonstrates alternative funding-return structures mentioned in
    Section 2.12 (Return Modelling): recovery percentage, capital
    plus fixed return, and negotiated return.
    """
    recovery_share_pct = 30  # illustrative - subject to legal/regulatory validation
    fixed_multiple = 2.0     # illustrative - capital x multiple

    return {
        "Recovery Percentage Model": round(expected_recovery * (recovery_share_pct / 100), 2),
        "Capital Plus Fixed Return": round(funding_required * fixed_multiple, 2),
        "Negotiated Return (illustrative 25%)": round(expected_recovery * 0.25, 2),
    }