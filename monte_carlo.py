"""Monte Carlo simulation of a funder's return on one litigation-funded claim.

Model (all assumptions are simplifying and stated in the app):
- The claim is won with probability p (taken from the claim's probability of recovery).
- If won, the amount actually recovered is claim_value x R, where R follows a Beta
  distribution whose mean depends on the defendant's solvency (Low / Medium / High).
- The funder's actual spend is funding_required x C, where C is lognormal with mean 1
  (cost overruns and savings).
- Duration is estimated_duration x D, where D is lognormal with mean 1.
- Waterfall: the funder first gets its spend back (capped by what was recovered), then a
  fixed share of whatever is left.
"""
import numpy as np

SOLVENCY_RECOVERY_MEAN = {"Low": 0.50, "Medium": 0.70, "High": 0.90}
BETA_CONCENTRATION = 8.0      # higher = recovery fraction clusters tighter around its mean
COST_SIGMA = 0.25             # volatility of the cost factor
DURATION_SIGMA = 0.30         # volatility of the duration factor


def _lognormal_mean_one(rng, sigma, size):
    return rng.lognormal(mean=-0.5 * sigma ** 2, sigma=sigma, size=size)


def run_simulation(claim_value, funding_required, win_probability, duration_months,
                   solvency="Medium", funder_share=0.30, n=10_000, seed=42):
    """Return a dict with the simulated arrays and summary statistics.

    win_probability and funder_share are fractions (0 to 1).
    A fixed seed makes the result reproducible: same inputs, same output.
    """
    rng = np.random.default_rng(seed)
    claim_value = float(claim_value)
    funding_required = max(float(funding_required), 1.0)
    p = min(max(float(win_probability), 0.0), 1.0)
    share = min(max(float(funder_share), 0.0), 1.0)

    mean_rec = SOLVENCY_RECOVERY_MEAN.get(str(solvency), 0.70)
    win = rng.random(n) < p
    rec_fraction = rng.beta(mean_rec * BETA_CONCENTRATION,
                            (1 - mean_rec) * BETA_CONCENTRATION, n)
    recovery = np.where(win, claim_value * rec_fraction, 0.0)

    spend = funding_required * _lognormal_mean_one(rng, COST_SIGMA, n)
    duration = max(float(duration_months), 1.0) * _lognormal_mean_one(rng, DURATION_SIGMA, n)

    # Waterfall: funder recovers its spend first, then takes a share of the remainder.
    receipt = np.minimum(recovery, spend) + share * np.maximum(recovery - spend, 0.0)
    net = receipt - spend
    roi = net / spend

    annualised = np.power(np.maximum(1 + roi, 1e-4), 12.0 / duration) - 1

    var95 = float(np.percentile(net, 5))
    tail = net[net <= var95]
    summary = {
        "n": int(n),
        "mean_net": float(net.mean()),
        "median_net": float(np.median(net)),
        "std_net": float(net.std()),
        "prob_loss": float((net < 0).mean()),
        "var95": var95,                                  # 5th percentile of net P&L
        "cvar95": float(tail.mean()) if tail.size else var95,
        "best5": float(np.percentile(net, 95)),
        "mean_roi": float(roi.mean()),
        "median_roi": float(np.median(roi)),
        "prob_roi_over_100": float((roi >= 1.0).mean()),
        "median_annualised": float(np.median(annualised)),
        "mean_duration": float(duration.mean()),
        "win_rate": float(win.mean()),
    }
    return {"net": net, "roi": roi, "duration": duration, "recovery": recovery,
            "summary": summary}


def sweep_win_probability(claim_value, funding_required, duration_months, solvency,
                          funder_share, points=9, n=4000, seed=7):
    """Expected ROI and probability of loss as the win probability changes."""
    rows = []
    for p in np.linspace(0.10, 0.90, points):
        s = run_simulation(claim_value, funding_required, p, duration_months,
                           solvency, funder_share, n=n, seed=seed)["summary"]
        rows.append({"win_probability": float(p),
                     "mean_roi": s["mean_roi"],
                     "prob_loss": s["prob_loss"]})
    return rows


def breakeven_probability(rows):
    """Lowest swept win probability whose mean ROI is not negative (None if never)."""
    for r in rows:
        if r["mean_roi"] >= 0:
            return r["win_probability"]
    return None


def lfrs_uncertainty(factor_scores, weights, n=10_000, seed=42,
                     score_sd=1.0, weight_concentration=60.0):
    """Monte Carlo uncertainty range for an LFRS score.

    Inputs are judgement-based, so each factor score (0-10) is treated as uncertain
    (normal, standard deviation score_sd, clipped to 0-10) and the weights as uncertain
    (Dirichlet around the base weights; larger concentration = tighter).
    Returns percentiles and the probability of landing in each classification band.
    """
    keys = [k for k in weights if k in factor_scores]
    if not keys:
        return None
    rng = np.random.default_rng(seed)
    x_base = np.array([float(factor_scores[k]) for k in keys])
    w_base = np.array([float(weights[k]) for k in keys])
    w_base = w_base / w_base.sum()

    x = np.clip(rng.normal(x_base, score_sd, size=(n, len(keys))), 0, 10)
    w = rng.dirichlet(w_base * weight_concentration, size=n)
    scores = (x * w).sum(axis=1) * 10

    return {
        "scores": scores,
        "base": float((x_base * w_base).sum() * 10),
        "mean": float(scores.mean()),
        "p05": float(np.percentile(scores, 5)),
        "p50": float(np.percentile(scores, 50)),
        "p95": float(np.percentile(scores, 95)),
        "band_probs": {
            "Below 50": float((scores < 50).mean()),
            "50 to 65": float(((scores >= 50) & (scores < 65)).mean()),
            "65 to 80": float(((scores >= 65) & (scores < 80)).mean()),
            "80 and above": float((scores >= 80).mean()),
        },
    }
