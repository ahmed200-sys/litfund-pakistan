"""Validation: compare LFRS scores with actual case outcomes + expert (lawyer) opinions."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import theme

BANDS = [("Below 50 (High Risk)", 0, 50), ("50 to 65 (Conditional)", 50, 65), ("65 and above (Fundable)", 65, 101)]


def _demo():
    rng = np.random.default_rng(7)
    score = np.clip(rng.normal(58, 20, 60), 5, 98)
    p = 1 / (1 + np.exp(-(score - 55) / 12))
    won = rng.random(60) < p
    return pd.DataFrame({"case": [f"D-{i+1:02d}" for i in range(60)],
                         "lfrs_score": score.round(1), "outcome": np.where(won, "Won", "Lost")})


def _auc(scores, y):
    """Probability that a won case has a higher score than a lost case (rank based)."""
    s = pd.Series(scores).rank().to_numpy()
    n1, n0 = int(y.sum()), int((~y).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    return (s[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def render(claims=None):
    theme.banner("Validation", "Do higher LFRS scores really match better case outcomes?")

    t1, t2 = st.tabs(["Score vs Outcome", "Expert Opinions"])

    with t1:
        st.caption("Upload past civil/commercial cases (anonymous). Needed columns: "
                   "lfrs_score (0-100) and outcome (Won or Lost).")
        up = st.file_uploader("Upload CSV", type=["csv"])
        using_demo = up is None
        if using_demo:
            df = _demo()
            st.warning("Showing SYNTHETIC demo data (not real cases). Upload real anonymous "
                       "cases to get a real validation result.")
        else:
            try:
                df = pd.read_csv(up)
                df["lfrs_score"] = pd.to_numeric(df["lfrs_score"], errors="coerce")
                df["outcome"] = df["outcome"].astype(str).str.strip().str.title()
                df = df.dropna(subset=["lfrs_score"])
                df = df[df["outcome"].isin(["Won", "Lost"])]
            except Exception as e:
                st.error(f"Could not read file: {e}")
                return
        if len(df) < 5:
            st.info("Need at least 5 cases with outcomes.")
            return

        y = (df["outcome"] == "Won").to_numpy()
        auc = _auc(df["lfrs_score"].to_numpy(), y)
        hi = df[df["lfrs_score"] >= 65]
        lo = df[df["lfrs_score"] < 50]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Cases", len(df))
        c2.metric("Overall win rate", f"{y.mean()*100:.0f}%")
        c3.metric("Win rate: score 65+", f"{(hi['outcome'].eq('Won').mean()*100 if len(hi) else float('nan')):.0f}%")
        c4.metric("AUC (ranking power)", f"{auc:.2f}")

        rows = []
        for name, a, b in BANDS:
            d = df[(df["lfrs_score"] >= a) & (df["lfrs_score"] < b)]
            rows.append({"Score band": name, "Cases": len(d),
                         "Won": int((d["outcome"] == "Won").sum()),
                         "Win rate %": round(d["outcome"].eq("Won").mean() * 100, 1) if len(d) else None})
        tab = pd.DataFrame(rows)

        with st.container(border=True):
            theme.panel_title("Win rate by score band")
            fig = go.Figure(go.Bar(x=tab["Score band"], y=tab["Win rate %"].fillna(0),
                                   marker_color=[theme.CYAN] * len(tab),
                                   text=tab["Win rate %"].fillna(0).astype(str) + "%", textposition="outside"))
            fig.update_layout(height=300, yaxis=dict(range=[0, 105], title="Win rate (%)"),
                              margin=dict(l=8, r=8, t=10, b=8))
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(tab, use_container_width=True, hide_index=True)

        with st.container(border=True):
            theme.panel_title("Reading the result")
            if auc != auc:
                st.write("Not enough Won and Lost cases to judge.")
            else:
                verdict = ("strong" if auc >= 0.75 else "moderate" if auc >= 0.65 else "weak")
                st.write(f"AUC = {auc:.2f}. This means a randomly picked won case has a higher "
                         f"score than a randomly picked lost case {auc*100:.0f}% of the time "
                         f"({verdict} ranking). 0.50 is the same as guessing; 1.00 is perfect.")
            if using_demo:
                st.caption("These numbers come from synthetic data. They show how the page works, "
                           "not how good the model is.")
            elif len(df) < 30:
                st.caption("Small sample: treat the result as indicative only.")

    with t2:
        st.caption("Opinions collected from a practising lawyer in Pakistan (one expert, so indicative only).")
        with st.container(border=True):
            theme.panel_title("Lawyer feedback and how the model uses it")
            st.table(pd.DataFrame({
                "Topic": ["Most important factors", "Civil case duration",
                          "Lawyer fees", "Funder share", "Court approval"],
                "Lawyer's opinion": [
                    "Claim value first, then applicable law and strength of evidence",
                    "2 to 10 years, depending on complexity",
                    "At least PKR 5 to 10 lakh for a reputable lawyer",
                    "About 20 to 25% (based on lawyers' ~25% success-fee practice)",
                    "Not required; a contractual arrangement documented by a legal agreement"],
                "Used in this model": [
                    "Legal merits (25%) and evidence (15%) are the top weights; claim economics 15%",
                    "Duration input and Monte Carlo cover up to 120 months",
                    "Cost-risk factor and Monte Carlo cost assumptions",
                    "Funder share slider (default 25%)",
                    "Regulatory checklist note (expert opinion, not legal advice)"]}))
        st.caption("More experts and the AHP survey are needed before weights are treated as validated.")