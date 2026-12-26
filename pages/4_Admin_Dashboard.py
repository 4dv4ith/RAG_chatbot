
import streamlit as st

from database import Database
from auth import require_role, logout


# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Admin Dashboard",
    page_icon="🛠️",
    layout="wide"
)


# -----------------------------------------
# DATABASE
# -----------------------------------------

db = Database()


# -----------------------------------------
# AUTHENTICATION
# -----------------------------------------

require_role("admin")

if st.session_state.get("role") != "admin":
    st.error("Access denied. Admins only.")
    st.stop()


# -----------------------------------------
# SIDEBAR
# -----------------------------------------

with st.sidebar:

    st.title("🤖 AI Chatbot")

    st.write("Administrator Panel")

    st.divider()

    st.write(
        f"Welcome, {st.session_state.get('name')}!"
    )

    st.divider()

    if st.button("Dashboard", use_container_width=True):
        st.rerun()

    if st.button("Manage Documents", use_container_width=True):
        st.switch_page("pages/6_Admin_Documents.py")

    st.divider()

    if st.button("Logout", use_container_width=True):

        logout()


# -----------------------------------------
# MAIN DASHBOARD
# -----------------------------------------

st.title("Admin Dashboard")

st.write(
    f"Welcome back, {st.session_state.get('name')}!"
)

st.caption(
    "Manage users and documents in your AI chatbot."
)

st.divider()


# -----------------------------------------
# DASHBOARD STATISTICS
# -----------------------------------------

users = db.read("users")
total_users = db.count("users")
total_admins = db.count("users", role="admin")
total_documents = db.count("documents")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Users",
        total_users
    )

with col2:
    st.metric(
        "Total Admins",
        total_admins
    )

with col3:
    st.metric(
        "Total Documents",
        total_documents
    )


st.divider()


# -----------------------------------------
# DOCUMENT MANAGEMENT
# -----------------------------------------

st.subheader("Document Management")

st.write(
    "Upload, view and manage PDF documents "
    "used by the chatbot."
)

if st.button(
    "📄 Manage Documents",
    use_container_width=True
):
    st.switch_page("pages/6_Admin_Documents.py")


st.divider()


# -----------------------------------------
# REGISTERED USERS
# -----------------------------------------

st.subheader("Registered Users")

if users:

    for user in users:

        user_id = user[0]
        name = user[1]
        email = user[2]
        role = user[4]
        created_at = user[5]

        with st.expander(f"{name} ({role})"):

            col1, col2 = st.columns(2)

            with col1:
                st.write("User ID:", user_id)
                st.write("Name:", name)
                st.write("Email:", email)

            with col2:
                st.write("Role:", role)
                st.write("Registered:", created_at)

else:

    st.info("No registered users yet.")


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "AI Document Chatbot | Administrator Dashboard"
)
