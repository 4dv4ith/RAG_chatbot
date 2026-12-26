import bcrypt
import sqlite3
import streamlit as st
from database import Database


def register_account(name, email, password, confirm, role="user", admin_key=None):
    """Validate details, hash the password and create an account."""
    name, email = name.strip(), email.strip().lower()
    if not name or not email:
        return False, "Enter your name and email.", None
    if role == "admin" and admin_key != "MyAdminKey2026":
        return False, "Invalid admin registration key.", None
    if password != confirm:
        return False, "Passwords do not match.", None
    if len(password) < 8:
        return False, "Password must contain at least 8 characters.", None
    if len(password.encode("utf-8")) > 72:
        return False, "Password is too long.", None
    try:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user_id = Database().create("users", {
            "name": name, "email": email,
            "password_hash": hashed, "role": role
        })
        return True, "Account created successfully.", user_id
    except sqlite3.IntegrityError:
        return False, "Email already registered.", None
    except Exception as exc:
        return False, f"Registration failed: {exc}", None


def authenticate(email, password):
    """Look up one account and verify its bcrypt password."""
    user = Database().find_user(email)
    if not user:
        return None, "Account not found."
    if not bcrypt.checkpw(password.encode(), user[3].encode()):
        return None, "Incorrect password."
    return user, None


def require_role(role):
    """Stop a page when the visitor lacks the required role."""
    if not st.session_state.get("logged_in"):
        st.warning("Please login first.")
        st.switch_page("pages/3_Login.py")
        st.stop()
    if st.session_state.get("role") != role:
        st.error("Access denied.")
        st.stop()


def logout():
    st.session_state.clear()
    st.switch_page("pages/3_Login.py")
