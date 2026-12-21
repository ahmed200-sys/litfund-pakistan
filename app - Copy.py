import auth
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

import database as db
import risk_engine as re
import financial_model as fm
import matching_engine as me
import document_analyzer as da
import report_generator as rg
import portfolio_page
import regulatory_page
import theme

# -------------------- SETUP --------------------
st.set_page_config(page_title="LitFund Pakistan", layout="wide", page_icon="⚖️")
theme.inject_css()
db.initialize_database()

# -------------------- AUTHENTICATION GATE --------------------
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

if st.session_state.logged_in_user is None:
    theme.banner("LitFund Pakistan", "Digital Underwriting & Risk Assessment Platform")

    tab_login, tab_signup = st.tabs(["Login", "Sign Up"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_btn = st.form_submit_button("Login")

            if login_btn:
                user = auth.login_user(username, password)
                if user:
                    st.session_state.logged_in_user = user
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

    with tab_signup:
        with st.form("signup_form"):
            new_username = st.text_input("Choose a Username")
            new_password = st.text_input("Choose a Password", type="password")
            full_name = st.text_input("Full Name")
            role = st.selectbox("Role", ["Claimant", "Lawyer", "Funder", "Admin"])
            signup_btn = st.form_submit_button("Create Account")

            if signup_btn:
                success = auth.register_user(new_username, new_password, full_name, role)
                if success:
                    st.success("✅ Account created! Please go to the Login tab.")
                else:
                    st.error("Username already exists or fields are empty.")

    st.stop()

# -------------------- SIDEBAR NAVIGATION --------------------
st.sidebar.title("⚖️ LitFund Pakistan")
st.sidebar.success(
    f"Logged in as: {st.session_state.logged_in_user['full_name']} "
    f"({st.session_state.logged_in_user['role']})"
)
if st.sidebar.button("Logout"):
    st.session_state.logged_in_user = None
    st.rerun()
st.sidebar.caption("Digital Underwriting & Risk Assessment Platform")

page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home",
        "📋 Submit Claim",
        "📊 Risk Assessment (LFRS)",
        "💰 Funding Assessment",
        "🤝 Funder Marketplace",
        "📈 Portfolio Analytics",
        "🎚️ Sensitivity Analysis",
        "🧪 Case Simulation",
        "🛡️ Regulatory Checklist",
        "📄 Reports",
        "📁 My Claims",
        "🔐 Admin Dashboard",
    ],
)

claims = db.get_all_claims()
funders = db.get_all_funders()


# ==================== HOME ====================
if page == "🏠 Home":
    theme.banner("LitFund Pakistan · Command Center",
                 "Digital underwriting and risk assessment for commercial legal claims")

    if not claims:
        st.info("No claims yet. Go to **Submit Claim**, or save Cases A, B, C in **Case Simulation**.")
    else:
        df = pd.DataFrame(claims)

        def col(name, default=None):
            return df[name] if name in df.columns else pd.Series([default] * len(df))

        df["cv"] = pd.to_numeric(col("claim_value", 0), errors="coerce").fillna(0)
        df["fund"] = pd.to_numeric(col("funding_required", 0), errors="coerce").fillna(0)
        df["lfrs"] = pd.to_numeric(col("lfrs_score"), errors="coerce")
        df["n"] = range(1, len(df) + 1)
        cls_col = "lfrs_classification" if "lfrs_classification" in df.columns else "classification"

        avg_lfrs = float(df["lfrs"].mean()) if df["lfrs"].notna().any() else 0
        fundable = int((df["lfrs"] >= 65).sum())
        high_risk = int((df["lfrs"] < 50).sum())
        tot_cv, tot_fund = df["cv"].sum(), df["fund"].sum()

        def small(fig, h=230):
            fig.update_layout(height=h)
            return fig

        left, center, right = st.columns([3, 4.2, 3], gap="medium")

        # ================= LEFT =================
        with left:
            with st.container(border=True):
                theme.panel_title("LFRS Score Distribution")
                f = px.histogram(df.dropna(subset=["lfrs"]), x="lfrs", nbins=10)
                f.add_vline(x=65, line_dash="dot", line_color=theme.POSITIVE)
                f.add_vline(x=50, line_dash="dot", line_color=theme.NEGATIVE)
                f.update_layout(xaxis_title="", yaxis_title="", bargap=0.1)
                st.plotly_chart(small(f), use_container_width=True)

            with st.container(border=True):
                theme.panel_title("Claim Pipeline Trend")
                f = go.Figure()
                f.add_trace(go.Scatter(x=df["n"], y=df["cv"].cumsum() / 1e6,
                                       name="Cum. claim value (M)", mode="lines+markers"))
                f.add_trace(go.Scatter(x=df["n"], y=df["fund"].cumsum() / 1e6,
                                       name="Cum. funding (M)", mode="lines+markers"))
                st.plotly_chart(small(f), use_container_width=True)

            with st.container(border=True):
                theme.panel_title("Recent Claims")
                cols = [c for c in ["claim_id", "claimant_name", "claim_value",
                                    "lfrs_score", "status"] if c in df.columns]
                st.dataframe(df.tail(5).iloc[::-1][cols], hide_index=True,
                             use_container_width=True, height=215)

        # ================= CENTER =================
        with center:
            with st.container(border=True):
                theme.panel_title("Portfolio Risk Index (Average LFRS)")
                g = go.Figure(go.Indicator(
                    mode="gauge+number", value=avg_lfrs,
                    number=dict(font=dict(size=46, color="#FFFFFF")),
                    gauge=dict(
                        axis=dict(range=[0, 100], tickcolor="#8FB4E8"),
                        bar=dict(color=theme.CYAN, thickness=0.28),
                        bgcolor="rgba(0,0,0,0)",
                        steps=[dict(range=[0, 50], color="rgba(255,107,107,0.35)"),
                               dict(range=[50, 65], color="rgba(245,184,61,0.35)"),
                               dict(range=[65, 80], color="rgba(47,123,255,0.40)"),
                               dict(range=[80, 100], color="rgba(39,214,164,0.40)")],
                    )))
                g.update_layout(height=250, margin=dict(l=30, r=30, t=20, b=0))
                st.plotly_chart(g, use_container_width=True)

            p1, p2 = st.columns(2, gap="medium")
            with p1:
                theme.pill("📑", len(df), "Claims registered")
                theme.pill("💼", f"{tot_cv/1e6:,.0f}M", "Claim value (PKR)")
                theme.pill("📈", f"{avg_lfrs:.1f}", "Average LFRS")
                theme.pill("✅", f"{fundable}", "Fundable (LFRS ≥ 65)")
            with p2:
                theme.pill("💰", f"{tot_fund/1e6:,.0f}M", "Funding sought (PKR)")
                theme.pill("🏦", len(funders), "Registered funders")
                theme.pill("⚠️", f"{high_risk}", "High-risk (LFRS < 50)")
                ratio = (tot_fund / tot_cv * 100) if tot_cv else 0
                theme.pill("🧮", f"{ratio:.0f}%", "Funding / claim value")

            with st.container(border=True):
                theme.panel_title("Monthly Assessment Report")
                scored = df.dropna(subset=["lfrs"])
                if len(scored) > 0:
                    top = scored.sort_values("lfrs", ascending=False).iloc[0]
                    low = scored.sort_values("lfrs", ascending=True).iloc[0]
                    shares = (df["cv"] / tot_cv) if tot_cv else df["cv"]
                    hhi = float((shares ** 2).sum() * 10000)
                    conc = "High" if hhi > 2500 else "Moderate" if hhi > 1500 else "Low"
                    cid = lambda r: r.get("claim_id", "n/a")
                    theme.report_item("Portfolio Quality",
                        f"Average LFRS {avg_lfrs:.1f}; {fundable} of {len(df)} claims clear the 65-point funding threshold.")
                    theme.report_item("Strongest Claim", f"{cid(top)} scored {top['lfrs']:.1f}.")
                    theme.report_item("Weakest Claim",
                        f"{cid(low)} scored {low['lfrs']:.1f}; review before any funding decision.")
                    theme.report_item("Concentration Risk",
                        f"HHI {hhi:,.0f} ({conc} concentration across claim values).")

        # ================= RIGHT =================
        with right:
            with st.container(border=True):
                theme.panel_title("Risk Classification Mix")
                if cls_col in df.columns:
                    c = df[cls_col].value_counts().reset_index()
                    c.columns = ["Class", "Count"]
                    f = px.pie(c, names="Class", values="Count", hole=0.6)
                    f.update_layout(legend=dict(orientation="h", y=-0.1))
                    st.plotly_chart(small(f), use_container_width=True)

            with st.container(border=True):
                theme.panel_title("Claim Value vs Funding (PKR M)")
                f = go.Figure()
                f.add_trace(go.Bar(x=df["n"], y=df["cv"] / 1e6, name="Claim value"))
                f.add_trace(go.Bar(x=df["n"], y=df["fund"] / 1e6, name="Funding"))
                f.update_layout(barmode="group", bargap=0.2)
                st.plotly_chart(small(f), use_container_width=True)

            with st.container(border=True):
                theme.panel_title("Value by Claim Type")
                if "claim_type" in df.columns:
                    t = (df.groupby("claim_type")["cv"].sum().sort_values().reset_index())
                    f = px.bar(t, x="cv", y="claim_type", orientation="h")
                    f.update_layout(xaxis_title="", yaxis_title="")
                    st.plotly_chart(small(f), use_container_width=True)


# ==================== SUBMIT CLAIM ====================
elif page == "📋 Submit Claim":
    theme.banner("Submit a New Claim", "Capture claim facts and compute the LFRS risk score")

    with st.form("claim_form"):
        col1, col2 = st.columns(2)

        with col1:
            claimant_name = st.text_input("Claimant Name / Company")
            defendant_name = st.text_input("Defendant Name")
            claim_type = st.selectbox(
                "Claim Type",
                ["Contractual Dispute", "Commercial Arbitration", "Construction Dispute",
                 "Supply-Chain Dispute", "Commercial Debt Claim", "Shareholder Dispute"],
            )
            claim_value = st.number_input("Claim Value (PKR)", min_value=0, step=1_000_000)
            funding_required = st.number_input("Funding Required (PKR)", min_value=0, step=500_000)
            uploaded_doc = st.file_uploader("Upload Supporting Document (PDF)", type=["pdf"])

        with col2:
            legal_merits = st.slider("Legal Merits (1=Weak, 10=Very Strong)", 1, 10, 5)
            evidence_strength = st.select_slider("Evidence Strength", ["Weak", "Moderate", "Strong"])
            defendant_solvency = st.select_slider("Defendant Solvency", ["Low", "Medium", "High"])
            estimated_duration = st.slider("Estimated Duration (months)", 6, 60, 24)
            probability_of_recovery = st.slider("Probability of Recovery (%)", 0, 100, 50)
            claim_economics = st.slider("Claim Economics Strength", 1, 10, 5)
            cost_risk = st.slider("Cost Risk (10=Low cost risk)", 1, 10, 5)
            procedural_risk = st.slider("Procedural Risk (10=Low procedural risk)", 1, 10, 5)
            regulatory_risk = st.slider("Regulatory/Conflict Risk (10=Low risk)", 1, 10, 5)

        submitted = st.form_submit_button("Submit Claim & Calculate LFRS")

    if submitted:
        if not claimant_name or not defendant_name or claim_value <= 0:
            st.error("Please fill in Claimant Name, Defendant Name and Claim Value.")
        else:
            result = re.calculate_lfrs(
                legal_merits=legal_merits,
                evidence_strength=evidence_strength,
                defendant_solvency=defendant_solvency,
                probability_of_recovery=probability_of_recovery,
                estimated_duration=estimated_duration,
                claim_economics=claim_economics,
                cost_risk=cost_risk,
                procedural_risk=procedural_risk,
                regulatory_risk=regulatory_risk,
            )

            claim_data = {
                "claimant_name": claimant_name,
                "defendant_name": defendant_name,
                "claim_type": claim_type,
                "claim_value": claim_value,
                "funding_required": funding_required,
                "legal_merits": legal_merits,
                "evidence_strength": evidence_strength,
                "defendant_solvency": defendant_solvency,
                "estimated_duration": estimated_duration,
                "probability_of_recovery": probability_of_recovery,
                "claim_economics": claim_economics,
                "cost_risk": cost_risk,
                "procedural_risk": procedural_risk,
                "regulatory_risk": regulatory_risk,
                "lfrs_score": result["lfrs_score"],
                "lfrs_classification": result["classification"],
            }

            claim_id = db.insert_claim(claim_data)
            st.success(f"✅ Claim **{claim_id}** submitted! LFRS Score: "
                       f"**{result['lfrs_score']}/100** ({result['classification']})")

            if uploaded_doc is not None:
                try:
                    analysis = da.analyze_document(uploaded_doc)
                except Exception as exc:
                    analysis = {"error": str(exc)}

                with st.container(border=True):
                    theme.panel_title("Document Analysis")
                    if analysis.get("error"):
                        st.warning(f"Could not analyse the document: {analysis['error']}")
                    else:
                        amounts = analysis.get("monetary_amounts", analysis.get("amounts", []))
                        dates = analysis.get("dates_found", analysis.get("dates", []))
                        kws = analysis.get("dispute_keywords_found", analysis.get("keywords", []))
                        words = analysis.get("word_count", 0)

                        d1, d2, d3, d4 = st.columns(4)
                        with d1:
                            theme.pill("📝", words, "Words extracted")
                        with d2:
                            theme.pill("💵", len(amounts), "Amounts found")
                        with d3:
                            theme.pill("📅", len(dates), "Dates found")
                        with d4:
                            theme.pill("⚖️", len(kws), "Legal keywords")

                        st.write("**Monetary amounts:**", amounts if amounts else "none detected")
                        st.write("**Dates:**", dates if dates else "none detected")
                        st.write("**Dispute keywords:**", kws if kws else "none detected")
                        st.caption("Rule-based extraction for human review. It does not read scanned images "
                                   "and does not change the LFRS score.")

            st.info("Go to 'Risk Assessment (LFRS)' or 'My Claims' to see full details.")


# ==================== RISK ASSESSMENT ====================
elif page == "📊 Risk Assessment (LFRS)":
    theme.banner("Litigation Finance Risk Score", "LFRS gauge, factor breakdown and explainability")

    if not claims:
        st.info("No claims yet. Submit a claim first.")
    else:
        claim_ids = [c["claim_id"] for c in claims]
        selected_id = st.selectbox("Select a Claim", claim_ids)
        claim = db.get_claim_by_id(selected_id)

        col1, col2 = st.columns([1, 2], gap="medium")

        with col1:
            with st.container(border=True):
                theme.panel_title(f"LFRS Score · {claim['claim_id']}")
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=claim["lfrs_score"],
                    number=dict(font=dict(size=46, color="#FFFFFF")),
                    gauge={
                        "axis": {"range": [0, 100], "tickcolor": "#8FB4E8"},
                        "bar": {"color": theme.CYAN, "thickness": 0.28},
                        "bgcolor": "rgba(0,0,0,0)",
                        "steps": [
                            {"range": [0, 50], "color": "rgba(255,107,107,0.35)"},
                            {"range": [50, 65], "color": "rgba(245,184,61,0.35)"},
                            {"range": [65, 80], "color": "rgba(47,123,255,0.40)"},
                            {"range": [80, 100], "color": "rgba(39,214,164,0.40)"},
                        ],
                    },
                ))
                fig.update_layout(height=280, margin=dict(l=30, r=30, t=20, b=0))
                st.plotly_chart(fig, use_container_width=True)
                st.write(f"**Classification:** {claim['lfrs_classification']}")

        with col2:
            result = re.calculate_lfrs(
                legal_merits=claim["legal_merits"],
                evidence_strength=claim["evidence_strength"],
                defendant_solvency=claim["defendant_solvency"],
                probability_of_recovery=claim["probability_of_recovery"],
                estimated_duration=claim["estimated_duration"],
                claim_economics=claim["claim_economics"],
                cost_risk=claim["cost_risk"],
                procedural_risk=claim["procedural_risk"],
                regulatory_risk=claim["regulatory_risk"],
            )

            with st.container(border=True):
                theme.panel_title("Risk Factor Breakdown")
                factor_df = pd.DataFrame(
                    list(result["factor_scores"].items()), columns=["Factor", "Score (0-10)"]
                )
                fig2 = px.bar(factor_df, x="Factor", y="Score (0-10)", range_y=[0, 10])
                fig2.update_layout(height=280)
                st.plotly_chart(fig2, use_container_width=True)

        e1, e2 = st.columns(2, gap="medium")
        with e1:
            with st.container(border=True):
                theme.panel_title("✅ Positive Factors")
                for f in result["explanation"]["positive_factors"]:
                    st.write(f"- {f}")
        with e2:
            with st.container(border=True):
                theme.panel_title("⚠️ Negative Factors")
                for f in result["explanation"]["negative_factors"]:
                    st.write(f"- {f}")


# ==================== FUNDING ASSESSMENT ====================
elif page == "💰 Funding Assessment":
    theme.banner("Funding & Recovery Assessment", "Scenario analysis, suitability and recovery distribution")

    if not claims:
        st.info("No claims yet. Submit a claim first.")
    else:
        claim_ids = [c["claim_id"] for c in claims]
        selected_id = st.selectbox("Select a Claim", claim_ids)
        claim = db.get_claim_by_id(selected_id)

        scenarios = fm.scenario_analysis(claim["claim_value"], claim["funding_required"])

        scenario_df = pd.DataFrame(scenarios).T.reset_index().rename(columns={"index": "Scenario"})
        with st.container(border=True):
            theme.panel_title("Expected Net Recovery by Scenario (PKR)")
            fig = px.bar(scenario_df, x="Scenario", y="expected_net_recovery", text_auto=True)
            fig.update_layout(height=320)
            st.plotly_chart(fig, use_container_width=True)

        with st.container(border=True):
            theme.panel_title("Scenario Details")
            st.dataframe(scenario_df, use_container_width=True, hide_index=True)

        base_enr = scenarios["Base"]["expected_net_recovery"]
        suitability = fm.calculate_funding_suitability(
            claim["claim_value"], claim["funding_required"], base_enr, claim["lfrs_score"]
        )
        theme.pill("🎯", suitability, "Funding suitability (Base scenario)")

        with st.container(border=True):
            theme.panel_title("Alternative Return Structures")
            returns = fm.calculate_return_scenarios(
                scenarios["Base"]["expected_recovery"], claim["funding_required"]
            )
            st.table(pd.DataFrame(list(returns.items()), columns=["Structure", "Estimated Return (PKR)"]))

        with st.container(border=True):
            theme.panel_title("Settlement & Recovery Distribution")

            actual_recovery = st.number_input(
                "Enter Actual/Assumed Recovery Amount (PKR)",
                min_value=0.0,
                value=float(scenarios["Base"]["expected_recovery"]),
                step=1_000_000.0,
            )
            funder_share_pct = st.slider("Funder's Share of Recovery (%)", 10, 70, 30)

            funder_amount = round(actual_recovery * (funder_share_pct / 100), 2)
            claimant_amount = round(actual_recovery - funder_amount, 2)

            col1, col2 = st.columns(2)
            col1.metric("Funder Receives (PKR)", f"{funder_amount:,.0f}")
            col2.metric("Claimant Receives (PKR)", f"{claimant_amount:,.0f}")

            dist_fig = px.pie(
                names=["Funder Share", "Claimant Share"],
                values=[funder_amount, claimant_amount],
                hole=0.55,
            )
            dist_fig.update_layout(height=300)
            st.plotly_chart(dist_fig, use_container_width=True)


# ==================== FUNDER MARKETPLACE ====================
elif page == "🤝 Funder Marketplace":
    theme.banner("Funder Marketplace", "Register funders and match them to claims")

    tab1, tab2 = st.tabs(["Register New Funder", "View Matches"])

    with tab1:
        with st.form("funder_form"):
            funder_name = st.text_input("Funder Name")
            max_investment = st.number_input("Maximum Investment (PKR)", min_value=0, step=1_000_000)
            risk_appetite = st.selectbox("Risk Appetite", ["Low", "Moderate", "High"])
            preferred_claim_type = st.text_input("Preferred Claim Type (or 'Any')", value="Any")
            investment_horizon = st.slider("Investment Horizon (months)", 6, 60, 36)

            if st.form_submit_button("Register Funder"):
                funder_id = db.insert_funder({
                    "funder_name": funder_name,
                    "max_investment": max_investment,
                    "risk_appetite": risk_appetite,
                    "preferred_claim_type": preferred_claim_type,
                    "investment_horizon_months": investment_horizon,
                })
                st.success(f"✅ Funder {funder_id} registered!")

    with tab2:
        if not claims or not funders:
            st.info("Need at least one claim and one funder to show matches.")
        else:
            claim_ids = [c["claim_id"] for c in claims]
            selected_id = st.selectbox("Select a Claim to Find Matches", claim_ids)
            claim = db.get_claim_by_id(selected_id)

            scenarios = fm.scenario_analysis(claim["claim_value"], claim["funding_required"])
            base_enr = scenarios["Base"]["expected_net_recovery"]

            matches = me.find_best_matches(claim, funders, base_enr)

            for m in matches:
                with st.container(border=True):
                    theme.panel_title(f"{m['funder']['funder_name']} · Match Score {m['match_score']}%")
                    st.progress(int(m["match_score"]))
                    st.json(m["breakdown"])


# ==================== PORTFOLIO ANALYTICS ====================
elif page == "📈 Portfolio Analytics":
    portfolio_page.render(claims)


# ==================== SENSITIVITY ANALYSIS ====================
elif page == "🎚️ Sensitivity Analysis":
    theme.banner("Sensitivity Analysis", "How much does the LFRS move when a factor weight changes?")

    if not claims:
        st.info("No claims yet. Submit a claim first.")
    else:
        claim_ids = [c["claim_id"] for c in claims]
        selected_id = st.selectbox("Select a Claim", claim_ids, key="sens_claim")
        claim = db.get_claim_by_id(selected_id)

        result = re.calculate_lfrs(
            legal_merits=claim["legal_merits"],
            evidence_strength=claim["evidence_strength"],
            defendant_solvency=claim["defendant_solvency"],
            probability_of_recovery=claim["probability_of_recovery"],
            estimated_duration=claim["estimated_duration"],
            claim_economics=claim["claim_economics"],
            cost_risk=claim["cost_risk"],
            procedural_risk=claim["procedural_risk"],
            regulatory_risk=claim["regulatory_risk"],
        )

        factor_scores = result["factor_scores"]
        weights = {k: w for k, w in re.WEIGHTS.items() if k in factor_scores}

        if not weights:
            st.warning("Could not match factor names with model weights, so sensitivity cannot be computed.")
        else:
            def score_with(w):
                total_w = sum(w.values())
                return sum((w[k] / total_w) * float(factor_scores[k]) for k in w) * 10

            base_score = score_with(weights)

            shock = st.slider("Weight shock applied to one factor at a time (±%)", 10, 100, 50, step=10)

            rows = []
            for k in weights:
                up = dict(weights); up[k] = weights[k] * (1 + shock / 100)
                dn = dict(weights); dn[k] = weights[k] * (1 - shock / 100)
                rows.append({
                    "Factor": k,
                    "Weight": round(weights[k], 3),
                    "Score (weight down)": round(score_with(dn), 2),
                    "Score (weight up)": round(score_with(up), 2),
                    "Max swing": round(abs(score_with(up) - score_with(dn)), 2),
                })
            sens_df = pd.DataFrame(rows).sort_values("Max swing", ascending=False)

            a, b, c = st.columns(3)
            with a:
                theme.pill("🎯", f"{base_score:.1f}", "Base LFRS (recomputed)")
            with b:
                theme.pill("📈", sens_df.iloc[0]["Factor"], "Most sensitive factor")
            with c:
                theme.pill("↔️", f"{sens_df['Max swing'].max():.2f}", "Largest swing (points)")

            with st.container(border=True):
                theme.panel_title("Score Change per Factor (tornado)")
                fig = go.Figure()
                ordered = sens_df.sort_values("Max swing")
                fig.add_trace(go.Bar(y=ordered["Factor"], x=ordered["Score (weight down)"] - base_score,
                                     orientation="h", name=f"Weight -{shock}%"))
                fig.add_trace(go.Bar(y=ordered["Factor"], x=ordered["Score (weight up)"] - base_score,
                                     orientation="h", name=f"Weight +{shock}%"))
                fig.update_layout(barmode="relative", height=380,
                                  xaxis_title="Change in LFRS (points)", yaxis_title="")
                st.plotly_chart(fig, use_container_width=True)

            with st.container(border=True):
                theme.panel_title("Sensitivity Table")
                st.dataframe(sens_df, hide_index=True, use_container_width=True)

            st.caption("Each factor weight is shocked on its own and all weights are re-normalised to sum to 1. "
                       "A small swing means the score is robust to expert-judgement weights.")


# ==================== CASE SIMULATION ====================
elif page == "🧪 Case Simulation":
    theme.banner("Case Simulation", "Synthetic Cases A, B, C: differentiation and consistency tests")
    st.caption("Demonstrates whether the framework can differentiate between strong, moderate and high-risk claims "
               "(Section 3.23). These cases are synthetic and are not market findings.")

    SYNTHETIC_CASES = {
        "Case A - Strong Claim": {
            "claim_type": "Contractual Dispute",
            "claim_value": 100_000_000, "funding_required": 15_000_000,
            "expected": "High suitability",
            "inputs": dict(legal_merits=8, evidence_strength="Strong", defendant_solvency="High",
                           probability_of_recovery=75, estimated_duration=24, claim_economics=8,
                           cost_risk=7, procedural_risk=7, regulatory_risk=6),
        },
        "Case B - Moderate Claim": {
            "claim_type": "Construction Dispute",
            "claim_value": 80_000_000, "funding_required": 20_000_000,
            "expected": "Conditional",
            "inputs": dict(legal_merits=6, evidence_strength="Moderate", defendant_solvency="Medium",
                           probability_of_recovery=50, estimated_duration=42, claim_economics=6,
                           cost_risk=5, procedural_risk=5, regulatory_risk=5),
        },
        "Case C - High-Risk Claim": {
            "claim_type": "Commercial Debt Claim",
            "claim_value": 120_000_000, "funding_required": 30_000_000,
            "expected": "Low suitability",
            "inputs": dict(legal_merits=3, evidence_strength="Weak", defendant_solvency="Low",
                           probability_of_recovery=25, estimated_duration=54, claim_economics=4,
                           cost_risk=3, procedural_risk=4, regulatory_risk=4),
        },
    }

    rows = []
    for name, case in SYNTHETIC_CASES.items():
        res = re.calculate_lfrs(**case["inputs"])
        er = fm.calculate_expected_recovery(case["claim_value"], case["inputs"]["probability_of_recovery"])
        costs = fm.estimate_costs(case["claim_value"], case["funding_required"])
        enr = fm.calculate_expected_net_recovery(er, costs)
        suitability = fm.calculate_funding_suitability(
            case["claim_value"], case["funding_required"], enr, res["lfrs_score"]
        )
        rows.append({
            "Case": name,
            "Claim Value (PKR)": case["claim_value"],
            "Funding Required (PKR)": case["funding_required"],
            "LFRS": res["lfrs_score"],
            "Model Classification": res["classification"],
            "Expected Net Recovery (PKR)": enr,
            "Model Suitability": suitability,
            "Report Expectation": case["expected"],
        })

    sim_df = pd.DataFrame(rows)
    with st.container(border=True):
        theme.panel_title("Results")
        st.dataframe(sim_df, use_container_width=True, hide_index=True)

    with st.container(border=True):
        theme.panel_title("LFRS by Synthetic Case")
        fig = px.bar(sim_df, x="Case", y="LFRS", color="Model Classification",
                     text="LFRS", range_y=[0, 100])
        fig.update_layout(height=340)
        st.plotly_chart(fig, use_container_width=True)

    scores = sim_df["LFRS"].tolist()
    if scores[0] > scores[1] > scores[2]:
        st.success("Differentiation test passed: LFRS ranks Case A > Case B > Case C.")
    else:
        st.error("Differentiation test failed: the scores do not rank the cases as expected.")

    with st.container(border=True):
        theme.panel_title("Consistency Test")
        st.caption("Runs every case 50 times. The same inputs should always give the same LFRS.")
        if st.button("Run Consistency Test"):
            all_consistent = True
            for name, case in SYNTHETIC_CASES.items():
                outputs = {re.calculate_lfrs(**case["inputs"])["lfrs_score"] for _ in range(50)}
                if len(outputs) != 1:
                    all_consistent = False
            if all_consistent:
                st.success("Consistency test passed: identical inputs gave identical scores in all 50 runs for every case.")
            else:
                st.error("Consistency test failed: scores varied between runs.")

    with st.container(border=True):
        theme.panel_title("Load Cases Into the Platform")
        st.caption("Saves the three cases as claims so they appear in the dashboards. "
                   "Click once only; clicking again adds duplicates.")
        if st.button("Save Cases A, B, C to Database"):
            for name, case in SYNTHETIC_CASES.items():
                res = re.calculate_lfrs(**case["inputs"])
                db.insert_claim({
                    "claimant_name": f"Synthetic {name[:6]}",
                    "defendant_name": "Synthetic Defendant",
                    "claim_type": case["claim_type"],
                    "claim_value": case["claim_value"],
                    "funding_required": case["funding_required"],
                    "legal_merits": case["inputs"]["legal_merits"],
                    "evidence_strength": case["inputs"]["evidence_strength"],
                    "defendant_solvency": case["inputs"]["defendant_solvency"],
                    "estimated_duration": case["inputs"]["estimated_duration"],
                    "probability_of_recovery": case["inputs"]["probability_of_recovery"],
                    "claim_economics": case["inputs"]["claim_economics"],
                    "cost_risk": case["inputs"]["cost_risk"],
                    "procedural_risk": case["inputs"]["procedural_risk"],
                    "regulatory_risk": case["inputs"]["regulatory_risk"],
                    "lfrs_score": res["lfrs_score"],
                    "lfrs_classification": res["classification"],
                })
            st.success("Saved. Check Portfolio Analytics and My Claims.")


# ==================== REGULATORY CHECKLIST ====================
elif page == "🛡️ Regulatory Checklist":
    regulatory_page.render()


# ==================== REPORTS ====================
elif page == "📄 Reports":
    theme.banner("Underwriting Reports", "Download a preliminary underwriting report (PDF) for any claim")

    if not claims:
        st.info("No claims yet. Submit a claim first.")
    else:
        claim_ids = [c["claim_id"] for c in claims]
        selected_id = st.selectbox("Select a Claim", claim_ids, key="report_claim")
        claim = db.get_claim_by_id(selected_id)

        pdf_bytes = rg.generate_claim_report(claim)
        st.download_button(
            "📥 Download PDF Report",
            data=bytes(pdf_bytes),
            file_name=f"{selected_id}_underwriting_report.pdf",
            mime="application/pdf",
        )
        st.success("Report is ready. Click the button above to download it.")


# ==================== MY CLAIMS ====================
elif page == "📁 My Claims":
    theme.banner("All Claims", "Browse claims, monitor status and update the case stage")

    if not claims:
        st.info("No claims submitted yet.")
    else:
        df = pd.DataFrame(claims)
        with st.container(border=True):
            theme.panel_title("Claims Register")
            st.dataframe(df, use_container_width=True, hide_index=True)

        g1, g2 = st.columns(2, gap="medium")
        with g1:
            with st.container(border=True):
                theme.panel_title("Claims by Risk Classification")
                fig = px.histogram(df, x="lfrs_classification")
                fig.update_layout(height=320, xaxis_title="", yaxis_title="Claims")
                st.plotly_chart(fig, use_container_width=True)
        with g2:
            with st.container(border=True):
                theme.panel_title("Claim Value vs LFRS Score")
                fig2 = px.scatter(df, x="claim_value", y="lfrs_score",
                                  size=df["funding_required"].clip(lower=1),
                                  color="lfrs_classification", hover_name="claim_id")
                fig2.update_layout(height=320)
                st.plotly_chart(fig2, use_container_width=True)

        with st.container(border=True):
            theme.panel_title("Case Monitoring: Update Status")

            claim_ids = [c["claim_id"] for c in claims]
            selected_claim_id = st.selectbox("Select Claim to Update", claim_ids, key="status_update_select")
            current_claim = db.get_claim_by_id(selected_claim_id)

            status_options = ["Under Review", "Funded", "In Progress", "Settled", "Rejected"]
            current_index = (status_options.index(current_claim["status"])
                             if current_claim["status"] in status_options else 0)

            new_status = st.selectbox("New Status", status_options, index=current_index)

            if st.button("Update Status"):
                db.update_claim_status(selected_claim_id, new_status)
                st.success(f"✅ Claim {selected_claim_id} status updated to: {new_status}")
                st.rerun()

            st.write("#### Status Timeline")
            timeline_stages = ["Under Review", "Funded", "In Progress", "Settled"]
            current_stage_index = (timeline_stages.index(current_claim["status"])
                                   if current_claim["status"] in timeline_stages else 0)

            cols = st.columns(len(timeline_stages))
            for i, stage in enumerate(timeline_stages):
                with cols[i]:
                    if i <= current_stage_index:
                        st.success(f"✅ {stage}")
                    else:
                        st.info(f"⬜ {stage}")


# ==================== ADMIN DASHBOARD ====================
elif page == "🔐 Admin Dashboard":
    theme.banner("Admin Dashboard", "Platform-wide oversight for administrators")

    if st.session_state.logged_in_user["role"] != "Admin":
        st.error("Access denied. This page is only available to users with the Admin role. "
                 "Create an Admin account in the Sign Up tab to view it.")
    else:
        if not claims:
            st.info("No claims in the system yet.")
        else:
            df = pd.DataFrame(claims)
            df["cv"] = pd.to_numeric(df.get("claim_value", 0), errors="coerce").fillna(0)
            df["fund"] = pd.to_numeric(df.get("funding_required", 0), errors="coerce").fillna(0)
            df["lfrs"] = pd.to_numeric(df.get("lfrs_score"), errors="coerce")

            a, b, c, d = st.columns(4)
            with a:
                theme.pill("📑", len(df), "Total claims")
            with b:
                theme.pill("💼", f"{df['cv'].sum()/1e6:,.0f}M", "Total claim value (PKR)")
            with c:
                theme.pill("📈", f"{df['lfrs'].mean():.1f}", "Average LFRS")
            with d:
                theme.pill("🏦", len(funders), "Registered funders")

            g1, g2 = st.columns(2, gap="medium")
            with g1:
                with st.container(border=True):
                    theme.panel_title("Claims by Status")
                    if "status" in df.columns:
                        s = df["status"].value_counts().reset_index()
                        s.columns = ["Status", "Count"]
                        fig = px.bar(s, x="Status", y="Count")
                        fig.update_layout(height=300)
                        st.plotly_chart(fig, use_container_width=True)
            with g2:
                with st.container(border=True):
                    theme.panel_title("Claims by Classification")
                    if "lfrs_classification" in df.columns:
                        k = df["lfrs_classification"].value_counts().reset_index()
                        k.columns = ["Class", "Count"]
                        fig = px.pie(k, names="Class", values="Count", hole=0.55)
                        fig.update_layout(height=300)
                        st.plotly_chart(fig, use_container_width=True)

            with st.container(border=True):
                theme.panel_title("All Claims")
                st.dataframe(df.drop(columns=["cv", "fund", "lfrs"]), hide_index=True,
                             use_container_width=True)
                st.download_button("Download claims (CSV)",
                                   df.drop(columns=["cv", "fund", "lfrs"]).to_csv(index=False).encode("utf-8"),
                                   file_name="litfund_claims.csv", mime="text/csv")

        with st.container(border=True):
            theme.panel_title("Registered Funders")
            if funders:
                st.dataframe(pd.DataFrame(funders), hide_index=True, use_container_width=True)
            else:
                st.info("No funders registered yet.")