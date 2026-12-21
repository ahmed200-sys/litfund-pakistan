"""
Report Generator
Produces a downloadable preliminary underwriting report (PDF) for a claim.
The report is a decision-support document, not legal or investment advice.
"""

from datetime import datetime
from fpdf import FPDF

import risk_engine as risk
import financial_model as fm

FACTOR_LABELS = {
    "legal_merits": "Legal merits",
    "evidence": "Evidence quality",
    "recovery_defendant": "Defendant solvency / recovery",
    "claim_economics": "Claim economics",
    "duration": "Estimated duration",
    "cost_risk": "Cost risk",
    "procedural_risk": "Procedural risk",
    "regulatory_risk": "Regulatory / conflict risk",
}


def _clean(text) -> str:
    """fpdf's built-in fonts only support Latin-1, so replace anything else."""
    return str(text).encode("latin-1", "replace").decode("latin-1")


class ReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "LitFund Pakistan - Preliminary Underwriting Report",
                  new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def _section(pdf, title):
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(0, 8, _clean(title), new_x="LMARGIN", new_y="NEXT", fill=True)
    pdf.set_font("Helvetica", "", 10)


def _line(pdf, label, value):
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(60, 7, _clean(label))
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, _clean(value), new_x="LMARGIN", new_y="NEXT")


def generate_claim_report(claim: dict) -> bytes:
    result = risk.calculate_lfrs(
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

    scenarios = fm.scenario_analysis(claim["claim_value"], claim["funding_required"])
    expected_recovery = fm.calculate_expected_recovery(
        claim["claim_value"], claim["probability_of_recovery"]
    )
    costs = fm.estimate_costs(claim["claim_value"], claim["funding_required"])
    net_recovery = fm.calculate_expected_net_recovery(expected_recovery, costs)
    suitability = fm.calculate_funding_suitability(
        claim["claim_value"], claim["funding_required"], net_recovery, result["lfrs_score"]
    )

    pdf = ReportPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "", 10)

    _line(pdf, "Claim ID:", claim["claim_id"])
    _line(pdf, "Generated:", datetime.now().strftime("%d %b %Y, %H:%M"))
    _line(pdf, "Status:", claim["status"])

    _section(pdf, "1. Claim Summary")
    _line(pdf, "Claimant:", claim["claimant_name"])
    _line(pdf, "Defendant:", claim["defendant_name"])
    _line(pdf, "Claim type:", claim["claim_type"])
    _line(pdf, "Claim value:", f"PKR {claim['claim_value']:,.0f}")
    _line(pdf, "Funding required:", f"PKR {claim['funding_required']:,.0f}")
    _line(pdf, "Estimated duration:", f"{claim['estimated_duration']} months")

    _section(pdf, "2. Litigation Finance Risk Score (LFRS)")
    _line(pdf, "LFRS:", f"{result['lfrs_score']} / 100")
    _line(pdf, "Classification:", result["classification"])

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(80, 7, "Factor", border=1)
    pdf.cell(30, 7, "Weight", border=1)
    pdf.cell(30, 7, "Score (0-10)", border=1)
    pdf.cell(40, 7, "Contribution", border=1, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    for factor, weight in risk.WEIGHTS.items():
        score = result["factor_scores"][factor]
        pdf.cell(80, 7, _clean(FACTOR_LABELS[factor]), border=1)
        pdf.cell(30, 7, f"{weight * 100:.0f}%", border=1)
        pdf.cell(30, 7, str(score), border=1)
        pdf.cell(40, 7, f"{score * weight * 10:.1f}", border=1, new_x="LMARGIN", new_y="NEXT")

    _section(pdf, "3. Score Explanation")
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "Positive factors:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    positives = result["explanation"]["positive_factors"] or ["None identified"]
    for item in positives:
        pdf.multi_cell(0, 6, _clean("- " + item), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "Negative factors:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    negatives = result["explanation"]["negative_factors"] or ["None identified"]
    for item in negatives:
        pdf.multi_cell(0, 6, _clean("- " + item), new_x="LMARGIN", new_y="NEXT")

    _section(pdf, "4. Financial Assessment")
    _line(pdf, "Stated recovery probability:", f"{claim['probability_of_recovery']}%")
    _line(pdf, "Expected recovery:", f"PKR {expected_recovery:,.0f}")
    _line(pdf, "Estimated costs:", f"PKR {costs:,.0f}")
    _line(pdf, "Expected net recovery:", f"PKR {net_recovery:,.0f}")
    _line(pdf, "Funding suitability:", suitability)

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(40, 7, "Scenario", border=1)
    pdf.cell(30, 7, "Probability", border=1)
    pdf.cell(60, 7, "Expected recovery (PKR)", border=1)
    pdf.cell(60, 7, "Expected net recovery (PKR)", border=1, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    for name, s in scenarios.items():
        pdf.cell(40, 7, name, border=1)
        pdf.cell(30, 7, f"{s['probability_of_recovery']}%", border=1)
        pdf.cell(60, 7, f"{s['expected_recovery']:,.0f}", border=1)
        pdf.cell(60, 7, f"{s['expected_net_recovery']:,.0f}", border=1, new_x="LMARGIN", new_y="NEXT")

    _section(pdf, "5. Important Notice")
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(
        0, 5,
        _clean(
            "This report is a decision-support output from a research prototype. It does not "
            "predict the outcome of any case, is not legal or investment advice, and does not "
            "guarantee any return. The LFRS weights and thresholds are provisional design "
            "assumptions pending validation. Third-party litigation funding is legally unsettled "
            "in Pakistan; specialist legal advice is required before any commercial use."
        ),
        new_x="LMARGIN", new_y="NEXT",
    )

    return bytes(pdf.output())