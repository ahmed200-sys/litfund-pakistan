"""
Authentication Module
Handles user registration and login (Module 1: User Registration,
with role-based access for Claimant / Lawyer / Funder / Admin).
Passwords are hashed with SHA-256 before storage - never stored in plain text.
"""

import hashlib
import database as db


def hash_password(password: str) -> str:
    """One-way hash of the password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username: str, password: str, full_name: str, role: str) -> bool:
    """Register a new user. Returns True on success, False if username taken."""
    if not username or not password or not full_name:
        return False
    password_hash = hash_password(password)
    return db.insert_user(username, password_hash, full_name, role)


def login_user(username: str, password: str):
    """
    Verify credentials. Returns the user dict on success, None on failure.
    """
    user = db.get_user(username)
    if user is None:
        return None
    if user["password_hash"] == hash_password(password):
        return user
    return None