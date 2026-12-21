WEIGHTS = {
    "risk_fit": 0.30,
    "size_fit": 0.25,
    "duration_fit": 0.20,
    "claim_fit": 0.15,
    "return_fit": 0.10,
}


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _claim_risk_tier(lfrs_score):
    """0 = low risk, 1 = moderate risk, 2 = high risk."""
    score = _num(lfrs_score)
    if score >= 65:
        return 0
    if score >= 50:
        return 1
    return 2


def calculate_risk_fit(claim, funder):
    appetite_map = {"low": 0, "moderate": 1, "high": 2}
    appetite = appetite_map.get(str(funder.get("risk_appetite", "Moderate")).lower(), 1)
    tier = _claim_risk_tier(claim.get("lfrs_score"))
    if tier <= appetite:
        # claim is as safe or safer than the funder accepts
        return max(0.0, 100 - 15 * (appetite - tier))
    # claim is riskier than the funder accepts
    return max(0.0, 100 - 50 * (tier - appetite))


def calculate_size_fit(claim, funder):
    funding = _num(claim.get("funding_required"))
    max_inv = _num(funder.get("max_investment"))
    if funding <= 0:
        return 100.0
    if max_inv <= 0:
        return 0.0
    if funding <= max_inv:
        return 100.0
    return round(max_inv / funding * 100, 2)


def calculate_duration_fit(claim, funder):
    duration = _num(claim.get("estimated_duration"), 24)
    horizon = _num(funder.get("investment_horizon_months"), 36)
    if duration <= 0 or duration <= horizon:
        return 100.0
    if horizon <= 0:
        return 0.0
    return round(horizon / duration * 100, 2)


def calculate_claim_fit(claim, funder):
    preferred = str(funder.get("preferred_claim_type", "Any")).strip().lower()
    claim_type = str(claim.get("claim_type", "")).strip().lower()
    if preferred in ("", "any", "all"):
        return 100.0
    if preferred in claim_type or claim_type in preferred:
        return 100.0
    return 40.0


def calculate_return_fit(claim, funder, expected_net_recovery):
    funding = _num(claim.get("funding_required"))
    enr = _num(expected_net_recovery)
    if funding <= 0:
        return 100.0 if enr > 0 else 0.0
    multiple = enr / funding           # net recovery per rupee funded
    return round(min(100.0, max(0.0, multiple / 3 * 100)), 2)


def calculate_match_score(claim, funder, expected_net_recovery):
    breakdown = {
        "risk_fit": round(calculate_risk_fit(claim, funder), 1),
        "size_fit": round(calculate_size_fit(claim, funder), 1),
        "duration_fit": round(calculate_duration_fit(claim, funder), 1),
        "claim_fit": round(calculate_claim_fit(claim, funder), 1),
        "return_fit": round(calculate_return_fit(claim, funder, expected_net_recovery), 1),
    }
    score = sum(WEIGHTS[k] * breakdown[k] for k in WEIGHTS)
    return round(score, 1), breakdown


def find_best_matches(claim, funders, expected_net_recovery):
    matches = []
    for funder in funders:
        score, breakdown = calculate_match_score(claim, funder, expected_net_recovery)
        matches.append({
            "funder": funder,
            "match_score": score,
            "breakdown": breakdown,
        })
    matches.sort(key=lambda m: m["match_score"], reverse=True)
    return matches