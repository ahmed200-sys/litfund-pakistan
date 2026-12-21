"""Redacted Investment Summary: investor-safe view of a claim (no names, no documents)."""
import streamlit as st
import theme


def _lvl_from_score(x, hi=7, mid=4):
    # x on a 1-10 scale where 10 = strong / low risk
    return "Low" if x >= hi else "Medium" if x >= mid else "High"


def _solv_level(v):
    s = str(v).strip().lower()
    if s in ("strong", "high", "good"):
        return "Low"
    if s in ("weak", "low", "poor"):
        return "High"
    return "Medium"


def _band(score):
    return ("Fundable" if score >= 65 else "Conditional" if score >= 50 else "High Risk")


def _pkr(x):
    x = float(x or 0)
    return f"PKR {x/1e6:,.1f} million" if x >= 1e6 else f"PKR {x:,.0f}"


def _summary(c):
    c = dict(c)
    val = float(c.get("claim_value") or 0)
    fund = float(c.get("funding_required") or 0)
    dur = float(c.get("estimated_duration") or 24)
    p = float(c.get("probability_of_recovery") or 0) / 100.0
    score = float(c.get("lfrs_score") or 0)
    econ = (float(c.get("claim_economics") or 5) + float(c.get("cost_risk") or 5)) / 2
    return {
        "Case ID": c.get("claim_id", "-"),
        "Claim type": c.get("claim_type", "-"),
        "Claim value": _pkr(val),
        "Funding required": _pkr(fund),
        "Jurisdiction": "Pakistan",
        "Estimated duration": f"{max(int(dur*0.75),1)} to {int(dur*1.25)} months",
        "LFRS score": f"{score:.1f} / 100 ({_band(score)})",
        "Legal risk": _lvl_from_score(float(c.get("legal_merits") or 5)),
        "Financial risk": _lvl_from_score(econ),
        "Defendant risk": _solv_level(c.get("defendant_solvency")),
        "Expected recovery (range)": f"{_pkr(val*p*0.8)} to {_pkr(val*p*1.2)}",
        "Legal opinion": "Available on request",
        "Documents": "Restricted (access on approval)",
    }


def render(claims):
    theme.banner("Redacted Investment Summary",
                 "Investor-safe view: no names, no private documents")
    if not claims:
        st.info("No claims yet. Submit a claim first.")
        return

    st.caption("Claimant and defendant names and all documents are hidden. "
               "Investors see only this summary card.")
    ids = [dict(c)["claim_id"] for c in claims]
    pick = st.selectbox("Select claim", ids)
    claim = next(c for c in claims if dict(c)["claim_id"] == pick)
    data = _summary(claim)

    with st.container(border=True):
        theme.panel_title(f"Investment Memorandum: {pick}")
        left, right = st.columns(2)
        items = list(data.items())
        half = (len(items) + 1) // 2
        for col, part in ((left, items[:half]), (right, items[half:])):
            with col:
                for k, v in part:
                    st.markdown(f"**{k}**  \n{v}")

    with st.container(border=True):
        theme.panel_title("Access Control (who sees what)")
        st.table({
            "Role": ["Investor / Funder", "Independent legal reviewer", "Lawyer", "Admin"],
            "Can see": ["Summary card only", "Full legal file (on approval)",
                        "Full case", "All records"],
        })

    text = "\n".join(f"{k}: {v}" for k, v in data.items())
    st.download_button("Download summary (TXT)", text, file_name=f"{pick}_summary.txt")
    st.caption("Risk levels and the recovery range are derived from the entered "
               "scores (illustrative, not legal advice).")