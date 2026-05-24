import streamlit as st
import importlib

from database.db import init_db
from styles.theme import inject_css
from utils.session import init_session
from utils.auth import is_authenticated


st.set_page_config(
    page_title="CompanionCare",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
init_session()
inject_css()

# =========================================================
# PAGES — removed separate Emotion Analysis / Voice / Facial
# (all now integrated inside AI Companion)
# =========================================================

if not is_authenticated():
    PAGES = {
        "🏠 Home":           "pages.home",
        "🔐 Login / Signup": "pages.auth",
    }
else:
    PAGES = {
        "🏠 Home":               "pages.home",
        "💬 AI Companion":       "pages.companion",   # ← chat + emotion + voice + face + report
        "📓 Journal":            "pages.journal",
        "📈 Dashboard":          "pages.dashboard",
        "📄 Emotional Reports":  "pages.reports",
        "📝 Questionnaire":      "pages.questionnaire",
        "💡 Recommendations":    "pages.recommendations",
        "🔬 Analytics":          "pages.analytics",
        "⚙️ Settings":           "pages.settings",
    }

PROTECTED = {
    "💬 AI Companion",
    "📓 Journal",
    "📈 Dashboard",
    "📄 Emotional Reports",
    "📝 Questionnaire",
    "💡 Recommendations",
    "🔬 Analytics",
    "⚙️ Settings",
}

_page_keys = list(PAGES.keys())
_default_idx = 0

if "_nav" in st.session_state:
    if st.session_state["_nav"] in _page_keys:
        _default_idx = _page_keys.index(st.session_state.pop("_nav"))

if not is_authenticated():
    _default_idx = _page_keys.index("🔐 Login / Signup")

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        '<div class="sidebar-logo">🧠 CompanionCare</div>'
        '<div class="sidebar-tagline">Preventive Mental Wellness Intelligence</div>',
        unsafe_allow_html=True
    )
    st.markdown("<br>", unsafe_allow_html=True)

    if is_authenticated():
        user = st.session_state.get("user", {})
        st.markdown(
            f'<div class="sidebar-user">👤 {user.get("name","User")}</div>',
            unsafe_allow_html=True
        )

        languages = ["English", "Hindi", "Marathi"]
        cur_lang  = st.session_state.get("language","English")
        cur_idx   = languages.index(cur_lang) if cur_lang in languages else 0

        sel_lang = st.selectbox("🌐 Language", languages, index=cur_idx, key="_language_selector")
        if sel_lang != st.session_state.get("language"):
            st.session_state["language"] = sel_lang
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)

    selection = st.radio(
        "Navigation", _page_keys,
        index=_default_idx,
        label_visibility="collapsed",
    )

    st.markdown("<br>", unsafe_allow_html=True)

    if is_authenticated():
        if st.button("🚪 Logout", use_container_width=True):
            from utils.auth import logout
            logout()
            st.rerun()

    st.markdown(
        '<div class="sidebar-footer">Version 3.0 • Built with ❤️</div>',
        unsafe_allow_html=True
    )

# =========================================================
# AUTH GUARD
# =========================================================

if selection in PROTECTED and not is_authenticated():
    st.warning("🔐 Please login to continue.")
    selection = "🔐 Login / Signup"

# =========================================================
# RENDER
# =========================================================

mod = importlib.import_module(PAGES[selection])
mod.render()
