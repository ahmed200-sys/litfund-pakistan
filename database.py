import sqlite3
from datetime import datetime

DB_NAME = "litfund.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS claims (
            claim_id TEXT PRIMARY KEY,
            claimant_name TEXT NOT NULL,
            defendant_name TEXT NOT NULL,
            claim_type TEXT NOT NULL,
            claim_value REAL NOT NULL,
            funding_required REAL NOT NULL,
            legal_merits INTEGER,
            evidence_strength TEXT,
            defendant_solvency TEXT,
            estimated_duration INTEGER,
            probability_of_recovery INTEGER,
            claim_economics INTEGER,
            cost_risk INTEGER,
            procedural_risk INTEGER,
            regulatory_risk INTEGER,
            lfrs_score REAL,
            lfrs_classification TEXT,
            status TEXT DEFAULT 'Under Review',
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS funders (
            funder_id TEXT PRIMARY KEY,
            funder_name TEXT NOT NULL,
            max_investment REAL NOT NULL,
            risk_appetite TEXT NOT NULL,
            preferred_claim_type TEXT,
            investment_horizon_months INTEGER,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS matches (
            match_id INTEGER PRIMARY KEY AUTOINCREMENT,
            claim_id TEXT NOT NULL,
            funder_id TEXT NOT NULL,
            match_score REAL NOT NULL,
            created_at TEXT,
            FOREIGN KEY (claim_id) REFERENCES claims (claim_id),
            FOREIGN KEY (funder_id) REFERENCES funders (funder_id)
        )
    """)

    conn.commit()
    conn.close()


def insert_user(username, password_hash, full_name, role):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (username, password_hash, full_name, role, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (username, password_hash, full_name, role, datetime.now().isoformat()))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_user(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def insert_claim(claim_data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM claims")
    count = cursor.fetchone()["count"]
    claim_id = f"LF-{count + 1:03d}"

    cursor.execute("""
        INSERT INTO claims (
            claim_id, claimant_name, defendant_name, claim_type, claim_value,
            funding_required, legal_merits, evidence_strength, defendant_solvency,
            estimated_duration, probability_of_recovery, claim_economics,
            cost_risk, procedural_risk, regulatory_risk,
            lfrs_score, lfrs_classification, status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        claim_id, claim_data["claimant_name"], claim_data["defendant_name"],
        claim_data["claim_type"], claim_data["claim_value"], claim_data["funding_required"],
        claim_data["legal_merits"], claim_data["evidence_strength"], claim_data["defendant_solvency"],
        claim_data["estimated_duration"], claim_data["probability_of_recovery"],
        claim_data.get("claim_economics", 5), claim_data.get("cost_risk", 5),
        claim_data.get("procedural_risk", 5), claim_data.get("regulatory_risk", 5),
        claim_data.get("lfrs_score"), claim_data.get("lfrs_classification"),
        "Under Review", datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()
    return claim_id


def get_all_claims():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM claims ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_claim_by_id(claim_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM claims WHERE claim_id = ?", (claim_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_claim_score(claim_id, lfrs_score, classification):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE claims SET lfrs_score = ?, lfrs_classification = ? WHERE claim_id = ?",
                   (lfrs_score, classification, claim_id))
    conn.commit()
    conn.close()


def update_claim_status(claim_id, new_status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE claims SET status = ? WHERE claim_id = ?", (new_status, claim_id))
    conn.commit()
    conn.close()


def insert_funder(funder_data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM funders")
    count = cursor.fetchone()["count"]
    funder_id = f"FD-{count + 1:03d}"

    cursor.execute("""
        INSERT INTO funders (
            funder_id, funder_name, max_investment, risk_appetite,
            preferred_claim_type, investment_horizon_months, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        funder_id, funder_data["funder_name"], funder_data["max_investment"],
        funder_data["risk_appetite"], funder_data["preferred_claim_type"],
        funder_data["investment_horizon_months"], datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()
    return funder_id


def get_all_funders():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM funders ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]