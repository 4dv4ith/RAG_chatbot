import streamlit as st
from pathlib import Path
from database import Database
from auth import require_role, logout
from rag.pipeline import answer_question

st.set_page_config(page_title="AI Document Chatbot", page_icon="🤖", layout="wide")
require_role("user")
db = Database()
user_id = st.session_state["user_id"]
base_dir = Path(__file__).resolve().parent.parent

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": row[3], "content": row[4]}
        for row in db.read_user_messages(user_id)
    ]

with st.sidebar:
    st.title("🤖 AI Chatbot")
    st.write(f"Welcome, {st.session_state.get('name')}!")
    st.caption(f"Messages saved: {len(db.read_user_messages(user_id))}")
    if st.button("New Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
    if st.button("Logout", use_container_width=True):
        logout()

st.title("AI Document Assistant")
st.caption("Ask questions about your uploaded PDF documents.")

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask something about your documents..."):
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    db.create("messages", {"user_id": user_id, "document_id": None, "role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching documents and generating answer..."):
            try:
                response, sources = answer_question(prompt, base_dir)
                if sources:
                    response += "\n\n### Sources\n" + "\n".join(
                        f"- **{item['filename']}** (Page {item['page']})"
                        for item in sources
                    )
                st.markdown(response)
            except Exception:
                response = "Sorry, something went wrong while processing your question."
                st.error(response)

    db.create("messages", {"user_id": user_id, "document_id": None, "role": "assistant", "content": response})
    st.session_state.chat_history.append({"role": "assistant", "content": response})
    st.rerun()
