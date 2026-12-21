"""Analytics dashboard: separate, tightly spaced chart panels for the claim portfolio."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import theme

LABELS = {
    "legal_merits": "Legal merits",
    "evidence": "Evidence",
    "recovery_defendant": "Recovery / solvency",
    "claim_economics": "Claim economics",
    "duration": "Duration",
    "cost_risk": "Cost risk",
    "procedural_risk": "Procedural risk",
    "regulatory_risk": "Regulatory risk",
}
BAND_COLORS = {"Below 50": "#E5484D", "50 to 65": "#F59E0B", "65 to 80": "#3B82F6", "80 and above": "#1FB87A"}
ORANGE = "#E8A33D"
BLUE = "#2F6FDB"
LIGHT_BLUE = "#9DBCF0"
RED = "#D64550"
GRID = "#E8EEF0"


def _band(x):
    return "Below 50" if x < 50 else "50 to 65" if x < 65 else "65 to 80" if x < 80 else "80 and above"


def _style(fig, height=300, xtitle="", ytitle=""):
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=6, b=8),
        font=dict(size=11), plot_bgcolor="#FFFFFF", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title=dict(text=xtitle, font=dict(size=11)), gridcolor=GRID, zeroline=False,
                   showline=True, linecolor="#D5DEE1", ticks="outside", tickcolor="#D5DEE1"),
        yaxis=dict(title=dict(text=ytitle, font=dict(size=11)), gridcolor=GRID, zeroline=False,
                   showline=True, linecolor="#D5DEE1", ticks="outside", tickcolor="#D5DEE1"),
        legend=dict(orientation="h", y=1.12, x=0, font=dict(size=10)),
    )
    return fig


def _build(claims, calc_fn):
    rows = []
    for c in claims:
        try:
            res = calc_fn(
                legal_merits=c["legal_merits"], evidence_strength=c["evidence_strength"],
                defendant_solvency=c["defendant_solvency"],
                probability_of_recovery=c["probability_of_recovery"],
                estimated_duration=c["estimated_duration"], claim_economics=c["claim_economics"],
                cost_risk=c["cost_risk"], procedural_risk=c["procedural_risk"],
                regulatory_risk=c["regulatory_risk"])
        except Exception:
            continue
        fs = res.get("factor_scores", {})
        row = {
            "id": c.get("claim_id", ""),
            "type": c.get("claim_type", "Other") or "Other",
            "cv": float(c.get("claim_value") or 0) / 1e6,
            "fund": float(c.get("funding_required") or 0) / 1e6,
            "lfrs": float(res.get("lfrs_score", c.get("lfrs_score") or 0)),
        }
        row["band"] = _band(row["lfrs"])
        for k, v in fs.items():
            row[f"f_{k}"] = float(v)
        rows.append(row)
    return pd.DataFrame(rows)


def render(claims, calc_fn, weights):
    theme.banner("Analytics Dashboard", "Explanation, distribution and relationships across the claim portfolio",
                 quote=False)
    if not claims:
        st.info("No claims yet. Submit a claim or save the Case Simulation cases first.")
        return

    df = _build(claims, calc_fn)
    if df.empty:
        st.warning("Could not compute risk factors for the saved claims.")
        return

    keys = [k for k in weights if f"f_{k}" in df.columns]
    w = np.array([float(weights[k]) for k in keys])
    w = w / w.sum()
    n = len(df)

    # ---------------- row 1 ----------------
    c1, c2 = st.columns(2, gap="small")

    with c1:
        with st.container(border=True):
            theme.panel_header("Risk explanation: what drives this claim's score", f"n = {n}")
            sel = st.selectbox("Claim", df["id"].tolist(), label_visibility="collapsed")
            r = df[df["id"] == sel].iloc[0]
            mean_x = np.array([df[f"f_{k}"].mean() for k in keys])
            x = np.array([r[f"f_{k}"] for k in keys])
            contrib = w * (x - mean_x) * 10          # points above/below the portfolio average
            order = np.argsort(contrib)
            labels = [f"{LABELS.get(keys[i], keys[i])}  ({x[i]:.1f})" for i in order]
            vals = contrib[order]
            fig = go.Figure(go.Bar(
                x=vals, y=labels, orientation="h",
                marker_color=[BLUE if v >= 0 else RED for v in vals],
                text=[f"{v:+.1f}" for v in vals], textposition="outside",
                hovertemplate="%{y}<br>%{x:+.2f} points vs portfolio average<extra></extra>"))
            _style(fig, 335, "Points vs portfolio average LFRS")
            lim = max(abs(vals).max(), 1.0) * 1.3
            fig.update_xaxes(range=[-lim, lim])
            fig.update_layout(showlegend=False, yaxis=dict(automargin=True, showgrid=False))
            fig.add_vline(x=0, line_color="#7A8C92", line_width=1)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"LFRS {r['lfrs']:.1f} vs portfolio average {df['lfrs'].mean():.1f}. "
                       "Blue raises the score, red lowers it. Factor score (0-10) in brackets.")

    with c2:
        with st.container(border=True):
            theme.panel_header("Claim value vs LFRS", f"n = {n}")
            fig = go.Figure()
            for band, col in BAND_COLORS.items():
                d = df[df["band"] == band]
                if d.empty:
                    continue
                size = (8 + 20 * (d["fund"] / max(df["fund"].max(), 1e-9))).clip(8, 28)
                fig.add_trace(go.Scatter(
                    x=d["cv"], y=d["lfrs"], mode="markers", name=band,
                    marker=dict(color=col, size=size, opacity=0.8, line=dict(color="white", width=1)),
                    text=d["id"], customdata=d[["fund", "type"]].values,
                    hovertemplate="%{text}<br>Claim value %{x:.0f}M<br>LFRS %{y:.1f}"
                                  "<br>Funding %{customdata[0]:.0f}M<br>%{customdata[1]}<extra></extra>"))
            fig.add_hline(y=65, line_dash="dot", line_color="#7A8C92", line_width=1)
            fig.add_hline(y=50, line_dash="dot", line_color="#7A8C92", line_width=1)
            _style(fig, 340, "Claim value (PKR M)", "LFRS")
            fig.update_yaxes(range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Bubble size = funding requested. Dotted lines mark the 65 (fundable) and 50 (high-risk) thresholds.")

    # ---------------- row 2 ----------------
    c3, c4 = st.columns(2, gap="small")

    with c3:
        with st.container(border=True):
            theme.panel_header("LFRS score distribution", f"n = {n}")
            fig = go.Figure(go.Histogram(x=df["lfrs"], xbins=dict(start=0, end=100, size=5),
                                         marker=dict(color=ORANGE, line=dict(color="white", width=1))))
            fig.add_vline(x=65, line_dash="dot", line_color="#7A8C92")
            fig.add_vline(x=50, line_dash="dot", line_color="#7A8C92")
            _style(fig, 300, "LFRS", "Number of claims")
            fig.update_layout(bargap=0.05, showlegend=False)
            fig.update_xaxes(range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Dotted lines mark the 50 (high-risk) and 65 (fundable) thresholds.")

    with c4:
        with st.container(border=True):
            theme.panel_header("LFRS by claim type", f"{df['type'].nunique()} types")
            fig = go.Figure()
            for t in sorted(df["type"].unique()):
                d = df[df["type"] == t]
                fig.add_trace(go.Violin(
                    y=d["lfrs"], name=str(t), box_visible=True, meanline_visible=True,
                    points="all", pointpos=0, jitter=0.25, spanmode="hard",
                    line_color=BLUE, fillcolor="rgba(47,111,219,0.35)",
                    marker=dict(color=BLUE, size=5), showlegend=False))
            _style(fig, 300, "", "LFRS")
            fig.update_yaxes(range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Each dot is a claim. With one or two claims in a type, the shape is only indicative.")

    # ---------------- row 3 (wide) ----------------
    with st.container(border=True):
        theme.panel_header("Factor heatmap: every claim, every factor (score 0-10)", f"n = {n}")
        z = df[[f"f_{k}" for k in keys]].values
        fig = go.Figure(go.Heatmap(
            z=z, x=[LABELS.get(k, k) for k in keys], y=df["id"].tolist(),
            colorscale=[[0, "#D64550"], [0.5, "#F6E7B4"], [1, "#0F766E"]], zmin=0, zmax=10,
            text=np.round(z, 1), texttemplate="%{text}", textfont=dict(size=10),
            colorbar=dict(thickness=10, len=0.8),
            hovertemplate="%{y}<br>%{x}: %{z:.1f}<extra></extra>"))
        _style(fig, max(220, 26 * n + 80))
        fig.update_layout(showlegend=False)
        fig.update_yaxes(autorange="reversed", showgrid=False)
        fig.update_xaxes(showgrid=False, side="top")
        st.plotly_chart(fig, use_container_width=True)
