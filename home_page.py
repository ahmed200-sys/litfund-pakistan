"""Home dashboard: filters, KPI row, portfolio Monte Carlo, risk map with alerts, charts, tables."""
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import monte_carlo as mc
import theme

BAND_ORDER = ["Below 50", "50 to 65", "65 to 80", "80 and above"]
BAND_COLORS = {"Below 50": "#E5484D", "50 to 65": "#F59E0B", "65 to 80": "#3B82F6", "80 and above": "#1FB87A"}
ORANGE = "#E8A33D"
GRID = "#E8EEF0"
N_SIMS = 4000


def _band(x):
    return "Below 50" if x < 50 else "50 to 65" if x < 65 else "65 to 80" if x < 80 else "80 and above"


def _base(fig, height, xt="", yt=""):
    ax = dict(gridcolor=GRID, zeroline=False, showline=True, linecolor="#D5DEE1",
              ticks="outside", tickcolor="#D5DEE1", automargin=True, tickfont=dict(color="#4A6169", size=11))
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=6, b=8), font=dict(size=11),
                      plot_bgcolor="#FFFFFF", paper_bgcolor="rgba(0,0,0,0)",
                      xaxis=dict(title=dict(text=xt, font=dict(size=11, color="#4A6169")), **ax),
                      yaxis=dict(title=dict(text=yt, font=dict(size=11, color="#4A6169")), **ax),
                      legend=dict(orientation="h", y=1.1, x=0, font=dict(size=10)))
    return fig


@st.cache_data(show_spinner=False)
def _portfolio_sim(rows, share, n=N_SIMS, seed=42):
    """Simulate every claim independently and add the outcomes up (portfolio net profit, PKR)."""
    total = np.zeros(n)
    funding = 0.0
    for i, (cv, fund, p, dur, solv) in enumerate(rows):
        sim = mc.run_simulation(cv, fund, p, dur, solv, share, n=n, seed=seed + i)
        total += sim["net"]
        funding += fund
    var95 = float(np.percentile(total, 5))
    tail = total[total <= var95]
    return {
        "net": total, "funding": funding,
        "mean": float(total.mean()), "prob_loss": float((total < 0).mean()),
        "var95": var95, "cvar95": float(tail.mean()) if tail.size else var95,
        "roi": float(total.mean() / funding) if funding else 0.0,
    }


def greeting(hour=None):
    """Greeting for the time of day (Pakistan time; falls back to the computer's clock)."""
    if hour is None:
        try:
            from zoneinfo import ZoneInfo
            hour = datetime.now(ZoneInfo("Asia/Karachi")).hour
        except Exception:
            hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good Morning", "☀️"
    if 12 <= hour < 17:
        return "Good Afternoon", "🌤️"
    if 17 <= hour < 21:
        return "Good Evening", "🌆"
    return "Hello", "🌙"


def render(claims, funders, user_name="there"):
    first = str(user_name).split()[0] if user_name else "there"
    hello, icon = greeting()
    theme.banner(f"{hello}, {first} {icon}", "Fund claims. Manage risk. Build a stronger Pakistan.")

    if not claims:
        st.info("No claims yet. Go to **Submit Claim**, or save Cases A, B, C in **Case Simulation**.")
        return

    df = pd.DataFrame(claims)

    def col(name, default=None):
        return df[name] if name in df.columns else pd.Series([default] * len(df))

    df["cv"] = pd.to_numeric(col("claim_value", 0), errors="coerce").fillna(0)
    df["fund"] = pd.to_numeric(col("funding_required", 0), errors="coerce").fillna(0)
    df["lfrs"] = pd.to_numeric(col("lfrs_score"), errors="coerce")
    df["id"] = col("claim_id", "").astype(str)
    df["type"] = col("claim_type", "Other").fillna("Other")
    df["p"] = pd.to_numeric(col("probability_of_recovery", 50), errors="coerce").fillna(50).clip(1, 99)
    df["dur"] = pd.to_numeric(col("estimated_duration", 24), errors="coerce").fillna(24).clip(1, 120)
    df["solv"] = col("defendant_solvency", "Medium").fillna("Medium")
    df = df.dropna(subset=["lfrs"]).copy()
    df["band"] = df["lfrs"].apply(_band)
    if df.empty:
        st.warning("No claims have an LFRS score yet.")
        return
    total_n = len(df)

    # ---------- filters ----------
    with st.container(border=True):
        theme.panel_header("Filters", "everything below updates")
        f1, f2, f3, f4 = st.columns([1.3, 1.3, 1.3, 1], gap="small")
        with f1:
            types = sorted(df["type"].unique())
            sel_types = st.multiselect("Claim type", types, default=types, key="hp_types")
        with f2:
            sel_bands = st.multiselect("Risk band", BAND_ORDER, default=BAND_ORDER, key="hp_bands")
        with f3:
            lo, hi = float(df["cv"].min() / 1e6), float(df["cv"].max() / 1e6)
            if hi - lo < 0.01:
                hi = lo + 1.0
            rng = st.slider("Claim value (PKR M)", lo, hi, (lo, hi), key="hp_value")
        with f4:
            share = st.slider("Funder share (%)", 5, 70, 30, key="hp_share")

    d = df[df["type"].isin(sel_types) & df["band"].isin(sel_bands)
           & (df["cv"] / 1e6 >= rng[0] - 1e-9) & (df["cv"] / 1e6 <= rng[1] + 1e-9)].copy()
    st.caption(f"Showing {len(d)} of {total_n} claims")
    if d.empty:
        st.info("No claims match these filters. Widen the filters above.")
        return

    n = len(d)
    avg = float(d["lfrs"].mean())
    fundable = int((d["lfrs"] >= 65).sum())
    high = int((d["lfrs"] < 50).sum())
    tot_cv, tot_fund = d["cv"].sum() / 1e6, d["fund"].sum() / 1e6

    # ---------- KPI row ----------
    k1, k2, k3, k4 = st.columns(4, gap="small")
    with k1:
        theme.kpi_card("📑", "Claims", f"{n}", f"{fundable} fundable")
    with k2:
        theme.kpi_card("💼", "Total Claim Value", f"PKR {tot_cv:,.0f}M", f"Funding sought PKR {tot_fund:,.0f}M")
    with k3:
        theme.kpi_card("📈", "Average LFRS", f"{avg:.1f}",
                       "Above funding threshold" if avg >= 65 else "Below funding threshold", negative=avg < 65)
    with k4:
        theme.kpi_card("⚠️", "High-Risk Claims", f"{high}", "LFRS below 50", negative=high > 0)

    # ---------- portfolio Monte Carlo ----------
    rows = tuple((float(r.cv), float(max(r.fund, 1.0)), float(r.p) / 100.0, float(r.dur), str(r.solv))
                 for r in d.itertuples())
    ps = _portfolio_sim(rows, share / 100.0)
    with st.container(border=True):
        theme.panel_header("Portfolio simulation (Monte Carlo)",
                           f"{N_SIMS:,} runs · funder share {share}% · claims independent")
        m1, m2 = st.columns([1, 1.7], gap="small")
        with m1:
            a, b = st.columns(2, gap="small")
            with a:
                theme.pill("💵", f"{ps['mean']/1e6:,.1f}M", "Expected net (PKR)")
                theme.pill("🛑", f"{ps['var95']/1e6:,.1f}M", "VaR 95% (PKR)")
            with b:
                theme.pill("📉", f"{ps['prob_loss']*100:.0f}%", "Probability of loss")
                theme.pill("🎯", f"{ps['roi']*100:.0f}%", "Expected ROI")
        with m2:
            net_m = ps["net"] / 1e6
            fig = go.Figure(go.Histogram(x=net_m, nbinsx=40, marker=dict(color="#2F6FDB",
                                         line=dict(color="white", width=0.5))))
            fig.add_vline(x=0, line_color="#7A8C92", line_width=1)
            fig.add_vline(x=ps["var95"] / 1e6, line_dash="dot", line_color=theme.NEGATIVE,
                          annotation_text="VaR 95%", annotation_position="top left",
                          annotation_font=dict(size=10, color=theme.NEGATIVE))
            _base(fig, 215, "Portfolio net profit (PKR M)", "Runs")
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # ---------- hero map + alerts ----------
    h1, h2 = st.columns([2.2, 1], gap="small")
    with h1:
        with st.container(border=True):
            theme.panel_header("Portfolio risk map", f"{n} claims · bubble size = funding sought")
            fig = go.Figure()
            for y0, y1, c in [(0, 50, "rgba(229,72,77,0.07)"), (50, 65, "rgba(245,158,11,0.08)"),
                              (65, 80, "rgba(59,130,246,0.06)"), (80, 100, "rgba(31,184,122,0.08)")]:
                fig.add_hrect(y0=y0, y1=y1, fillcolor=c, line_width=0, layer="below")
            fmax = max(d["fund"].max(), 1e-9)
            for band in BAND_ORDER:
                s = d[d["band"] == band]
                if s.empty:
                    continue
                fig.add_trace(go.Scatter(
                    x=s["cv"] / 1e6, y=s["lfrs"], mode="markers+text", name=band, text=s["id"],
                    textposition="top center", textfont=dict(size=10, color="#4A6169"),
                    marker=dict(color=BAND_COLORS[band], size=(14 + 30 * s["fund"] / fmax).clip(14, 44),
                                opacity=0.85, line=dict(color="white", width=1.5)),
                    customdata=np.c_[s["fund"] / 1e6, s["type"]],
                    hovertemplate="%{text}<br>Claim value %{x:.0f}M<br>LFRS %{y:.1f}"
                                  "<br>Funding %{customdata[0]:.0f}M<br>%{customdata[1]}<extra></extra>"))
            for y, label in [(65, "Fundable"), (50, "High risk")]:
                fig.add_hline(y=y, line_dash="dot", line_color="#7A8C92", line_width=1,
                              annotation_text=label, annotation_position="top left",
                              annotation_font=dict(size=10, color="#7A8C92"))
            _base(fig, 400, "Claim value (PKR M)", "LFRS score")
            fig.update_yaxes(range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
    with h2:
        with st.container(border=True):
            theme.panel_header("Alerts", "auto-generated")
            alerts = []
            if high:
                ids = ", ".join(d[d["lfrs"] < 50]["id"].head(4))
                alerts.append(("red", f"{high} high-risk claim(s)", f"LFRS below 50: {ids}"))
            near = d[((d["lfrs"] - 65).abs() <= 3) | ((d["lfrs"] - 50).abs() <= 3)]
            if len(near):
                alerts.append(("amber", f"{len(near)} borderline claim(s)",
                               "Score within 3 points of a band limit, so the decision could flip: "
                               + ", ".join(near["id"].head(4))))
            lev = d[(d["cv"] > 0) & (d["fund"] / d["cv"] > 0.40)]
            if len(lev):
                alerts.append(("amber", f"{len(lev)} claim(s) with heavy funding",
                               "Funding is over 40% of claim value: " + ", ".join(lev["id"].head(4))))
            shares = d["cv"] / d["cv"].sum() if d["cv"].sum() else d["cv"]
            hhi = float((shares ** 2).sum() * 10000)
            if n > 1 and hhi > 2500:
                alerts.append(("amber", "High concentration", f"HHI {hhi:,.0f}: a few claims dominate the value."))
            if ps["prob_loss"] > 0.30:
                alerts.append(("red", "Portfolio loss risk",
                               f"{ps['prob_loss']*100:.0f}% chance the portfolio loses money in simulation."))
            if not funders:
                alerts.append(("blue", "No funders registered", "Add a funder to enable matching."))
            if not alerts:
                alerts.append(("green", "No alerts", "Portfolio looks healthy under the current filters."))
            for lvl, t, x in alerts:
                theme.alert_item(lvl, t, x)

    # ---------- three compact charts ----------
    c1, c2, c3 = st.columns(3, gap="small")
    with c1:
        with st.container(border=True):
            theme.panel_header("Risk classification mix")
            counts = d["band"].value_counts().reindex(BAND_ORDER).dropna()
            fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=0.62,
                                   marker=dict(colors=[BAND_COLORS[b] for b in counts.index],
                                               line=dict(color="white", width=2)),
                                   textinfo="percent", sort=False))
            fig.update_layout(height=260, margin=dict(l=8, r=8, t=6, b=8), showlegend=True,
                              legend=dict(orientation="h", y=-0.05, font=dict(size=10)),
                              annotations=[dict(text=f"<b>{avg:.0f}</b><br>avg LFRS", showarrow=False,
                                                font=dict(size=13))])
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        with st.container(border=True):
            theme.panel_header("LFRS distribution")
            fig = go.Figure(go.Histogram(x=d["lfrs"], xbins=dict(start=0, end=100, size=10),
                                         marker=dict(color=ORANGE, line=dict(color="white", width=1))))
            fig.add_vline(x=65, line_dash="dot", line_color="#7A8C92")
            fig.add_vline(x=50, line_dash="dot", line_color="#7A8C92")
            _base(fig, 260, "LFRS", "Claims")
            fig.update_layout(showlegend=False, bargap=0.05)
            fig.update_xaxes(range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
    with c3:
        with st.container(border=True):
            theme.panel_header("Value by claim type (PKR M)")
            t = (d.groupby("type")["cv"].sum() / 1e6).sort_values()
            fig = go.Figure(go.Bar(x=t.values, y=t.index, orientation="h", marker_color="#2F6FDB",
                                   text=[f"{v:,.0f}" for v in t.values], textposition="outside"))
            _base(fig, 260)
            fig.update_layout(showlegend=False)
            fig.update_yaxes(automargin=True, showgrid=False)
            fig.update_xaxes(range=[0, max(t.values.max() * 1.25, 1)])
            st.plotly_chart(fig, use_container_width=True)

    # ---------- bottom row ----------
    b1, b2 = st.columns([1.6, 1], gap="small")
    with b1:
        with st.container(border=True):
            theme.panel_header("Recent claims", f"last {min(5, n)}")
            cols = [c for c in ["claim_id", "claimant_name", "claim_type", "claim_value",
                                "lfrs_score", "status"] if c in d.columns]
            st.dataframe(d.tail(5).iloc[::-1][cols], hide_index=True, use_container_width=True, height=215)
    with b2:
        with st.container(border=True):
            theme.panel_header("Assessment summary")
            top = d.sort_values("lfrs", ascending=False).iloc[0]
            low = d.sort_values("lfrs").iloc[0]
            theme.report_item("Portfolio quality", f"Average LFRS {avg:.1f}; {fundable} of {n} claims clear 65.")
            theme.report_item("Strongest claim", f"{top['id']} scored {top['lfrs']:.1f}.")
            theme.report_item("Weakest claim", f"{low['id']} scored {low['lfrs']:.1f}; review before funding.")