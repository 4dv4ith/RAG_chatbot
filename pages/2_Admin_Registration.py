import streamlit as st
from auth import register_account

st.title("Admin Registration")
st.write("Create an administrator account.")

with st.form("admin_registration"):
    name = st.text_input("Admin Name")
    email = st.text_input("Admin Email")
    password = st.text_input("Password", type="password")
    confirm = st.text_input("Confirm Password", type="password")
    key = st.text_input("Admin Registration Key", type="password")
    submitted = st.form_submit_button("Create Admin Account")

if submitted:
    ok, message, admin_id = register_account(name, email, password, confirm, "admin", key)
    (st.success if ok else st.error)(message)
    if ok:
        st.write("Admin ID:", admin_id)

if st.button("Go to Login"):
    st.switch_page("pages/3_Login.py")
