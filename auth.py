"""
auth.py - sign up and log in.

Accounts are saved in users.json next to the app. Passwords are never stored
as plain text: we store a SHA-256 hash of (salt + password) instead.
"""
import hashlib
import json
import os
from pathlib import Path

import streamlit as st

USERS_FILE = Path(__file__).parent / "users.json"


def load_users():
    if USERS_FILE.exists():
        return json.loads(USERS_FILE.read_text())
    return {}


def save_users(users):
    USERS_FILE.write_text(json.dumps(users, indent=2))


def hash_password(password, salt):
    return hashlib.sha256((salt + password).encode()).hexdigest()


def sign_up(name, email, password):
    """Create an account. Returns (ok, message)."""
    email = email.strip().lower()
    if not name.strip() or not email or not password:
        return False, "Please fill in every field."
    if "@" not in email:
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    users = load_users()
    if email in users:
        return False, "An account with this email already exists."
    salt = os.urandom(8).hex()                       # random salt for this user
    users[email] = {"name": name.strip(), "salt": salt, "password": hash_password(password, salt)}
    save_users(users)
    return True, "Account created. You can log in now."


def log_in(email, password):
    """Check email + password. Returns (ok, name or error message)."""
    users = load_users()
    user = users.get(email.strip().lower())
    if user and user["password"] == hash_password(password, user["salt"]):
        return True, user["name"]
    return False, "Wrong email or password."


def show_login_page():
    """The first screen: SeqScope intro on the left, log in / sign up form on the right."""
    st.html("<div style='height:6vh'></div>")
    _, box, _ = st.columns([0.6, 3, 0.6])
    with box, st.container(key="login_card"):
        left, right = st.columns([1, 1.1], gap="large")
        with left, st.container(key="login_brand"):
            st.html("""
              <div class='brand big'><span class='logo'>S</span>SeqScope</div>
              <h1 class='login-title'>FASTA sequence analyzer</h1>
              <p class='login-text'>Upload a FASTA file to check, analyse, compare and chart DNA sequences,
              then download a full report.</p>
              <div class='login-dots'><span style='background:#F38B9C'></span><span style='background:#FFB25B'></span>
              <span style='background:#8D90D4'></span><span style='background:#FFFFFF'></span></div>
              <p class='login-small'>A · C · G · T</p>""")
        with right:
            login_tab, signup_tab = st.tabs(["Log in", "Sign up"])
            with login_tab:
                with st.form("login_form"):
                    email = st.text_input("Email")
                    password = st.text_input("Password", type="password")
                    if st.form_submit_button("Log in", type="primary", width="stretch"):
                        ok, result = log_in(email, password)
                        if ok:
                            st.session_state.user = result
                            st.rerun()
                        st.error(result)
            with signup_tab:
                with st.form("signup_form"):
                    name = st.text_input("Full name")
                    email = st.text_input("Email ")
                    password = st.text_input("Password (min. 6 characters)", type="password")
                    if st.form_submit_button("Create account", type="primary", width="stretch"):
                        ok, message = sign_up(name, email, password)
                        (st.success if ok else st.error)(message)
