import streamlit as st

from database import Database

db = Database()

st.set_page_config(
    page_title="AI Document Chatbot",
    page_icon="🤖",
    layout="wide"
)

st.title("AI Document Chatbot")

st.write(
    "Upload documents and ask questions using AI."
)

if st.button("Login"):
    st.switch_page("pages/3_Login.py")

if st.button("Register"):
    st.switch_page("pages/1_User_Registration.py")

if st.button("Admin Registration"):
    st.switch_page("pages/2_Admin_Registration.py")