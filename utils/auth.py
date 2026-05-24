import streamlit as st

def init_session():
    defaults = {
        "authenticated": False,
        "user": {},
        "user_id": None,
        "user_name": None,
        "language": "English",
        "current_emotion": "neutral",
        "chat_messages": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def is_authenticated():
    return st.session_state.get("authenticated", False)

def get_user_id():
    return st.session_state.get("user_id")

def login(user: dict):
    st.session_state["authenticated"] = True
    st.session_state["user"] = user
    st.session_state["user_id"] = user.get("id")
    st.session_state["user_name"] = user.get("name", "User")

def logout():
    for k in ["authenticated", "user", "user_id", "user_name", "chat_messages"]:
        st.session_state.pop(k, None)
