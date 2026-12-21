import streamlit as st
import pandas as pd
import theme

ITEMS = [
    ("Legal Status", "Litigation funding legality",
     "No express statute governs third-party litigation funding in Pakistan. Obtain a written legal opinion on "
     "champerty and maintenance risk and on public policy under the Contract Act, 1872."),
    ("Legal Status", "Funding agreement validity",
     "Confirm the funding agreement is enforceable under the Contract Act, 1872 (consideration, free consent, "
     "lawful object, no conflict with section 23)."),
    ("Legal Profession", "Lawyer conduct and fee rules",
     "Check the Legal Practitioners and Bar Councils Act, 1973 and Bar Council rules on fee arrangements, "
     "contingency fees and lawyer-funder communication."),
    ("Corporate", "SECP and company structuring",
     "If pooling investor money, check the Companies Act, 2017 and Securities Act, 2015 for collective "
     "investment scheme or public offering implications."),
    ("Foreign Exchange", "Foreign funder inflows and repatriation",
     "For foreign funders, review State Bank of Pakistan foreign exchange rules on inflows, returns and repatriation."),
    ("Compliance", "AML / KYC / CDD",
     "Verify identity and source of funds for claimants and funders under the Anti-Money Laundering Act, 2010; "
     "define suspicious-transaction escalation."),
    ("Data", "Data protection and cyber law",
     "Review the Prevention of Electronic Crimes Act, 2016 and the current status of personal data protection "
     "legislation. Secure storage of claim documents and passwords."),
    ("Dispute Resolution", "Arbitration and enforcement",
     "Check the Arbitration Act, 1940 and, for foreign awards, the 2011 Recognition and Enforcement Act; "
     "confirm enforceability against the defendant's assets."),
    ("Tax", "Taxation of returns",
     "Assess income tax treatment and withholding on funder returns under the Income Tax Ordinance, 2001."),
    ("Claim Hygiene", "Limitation period",
     "Confirm the claim is within the limitation period under the Limitation Act, 1908."),
]


def render():
    theme.banner("Regulatory Checklist",
                 "Pakistan-specific legal and compliance review before funding")

    done = 0
    for i, (_, _, _) in enumerate(ITEMS):
        if st.session_state.get(f"reg_{i}", False):
            done += 1
    pct = done / len(ITEMS)

    a, b, c = st.columns(3)
    with a:
        theme.pill("✅", f"{done}/{len(ITEMS)}", "Items reviewed")
    with b:
        theme.pill("📊", f"{pct*100:.0f}%", "Completion")
    with c:
        status = "Ready for counsel review" if pct == 1 else "In progress"
        theme.pill("🛡️", status, "Status")

    st.progress(pct)

    categories = []
    for cat, _, _ in ITEMS:
        if cat not in categories:
            categories.append(cat)

    rows = []
    for cat in categories:
        with st.container(border=True):
            theme.panel_title(cat)
            for i, (c_, title, detail) in enumerate(ITEMS):
                if c_ != cat:
                    continue
                checked = st.checkbox(title, key=f"reg_{i}")
                st.caption(detail)

    for i, (cat, title, _) in enumerate(ITEMS):
        rows.append({"Category": cat, "Item": title,
                     "Reviewed": "Yes" if st.session_state.get(f"reg_{i}", False) else "No"})
    st.download_button("Download checklist status (CSV)",
                       pd.DataFrame(rows).to_csv(index=False).encode("utf-8"),
                       file_name="regulatory_checklist.csv", mime="text/csv")

    st.warning("Decision-support only. This checklist is not legal advice. Statutes and regulator rules change; "
               "verify each item with a qualified Pakistani lawyer before launching or funding any claim.")