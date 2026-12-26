import streamlit as st
from auth import register_account

st.title("User Registration")
st.write("Create your AI chatbot account.")

with st.form("user_registration"):
    name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    password = st.text_input("Password", type="password")
    confirm = st.text_input("Confirm Password", type="password")
    submitted = st.form_submit_button("Register")

if submitted:
    ok, message, _ = register_account(name, email, password, confirm)
    (st.success if ok else st.error)(message)
    if ok:
        st.info("Please proceed to login.")

st.divider()
if st.button("Go to Login"):
    st.switch_page("pages/3_Login.py")
