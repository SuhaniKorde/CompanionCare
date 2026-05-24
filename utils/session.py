import streamlit as st

def init_session():
    defaults = {
        "authenticated": False,
        "user": {},
        "user_id": None,
        "user_name": None,
        "language": "English",   # canonical language key used by ALL pages
        "current_emotion": "neutral",
        "chat_messages": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
