import streamlit as st
from auth import authenticate

st.title("AI Document Chatbot")
st.subheader("Login")

with st.form("login_form"):
    email = st.text_input("Email Address")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Login")

if submitted:
    if not email.strip() or not password:
        st.error("Enter your email and password.")
    else:
        user, error = authenticate(email, password)
        if error:
            st.error(error)
        else:
            st.session_state.update(
                logged_in=True, user_id=user[0], name=user[1], role=user[4]
            )
            st.success("Login successful!")
            st.switch_page("pages/4_Admin_Dashboard.py" if user[4] == "admin" else "pages/5_User_Chat.py")

st.divider()
if st.button("Create User Account"):
    st.switch_page("pages/1_User_Registration.py")
if st.button("Admin Registration"):
    st.switch_page("pages/2_Admin_Registration.py")
