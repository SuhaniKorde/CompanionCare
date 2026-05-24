import streamlit as st
from utils.auth import logout, get_user_id
from database.db import get_conn

def render():
    uid = get_user_id()
    user = st.session_state.get("user", {})

    st.markdown('<div class="page-title">⚙️ Settings</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Manage your CompanionCare preferences and account</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["👤 Profile", "🎨 Preferences", "🔒 Privacy & Data"])

    with tab1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Account Information")
        st.markdown(f"**Name:** {user.get('name', '—')}")
        st.markdown(f"**Email:** {user.get('email', '—')}")
        st.markdown(f"**User ID:** #{uid}")
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=False):
            logout()
            st.success("Logged out successfully.")
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Interface Preferences")

        lang_options = ["English", "Hindi", "Marathi"]
        current_lang = st.session_state.get("language", "English")
        lang = st.selectbox(
            "🌐 Language", lang_options,
            index=lang_options.index(current_lang) if current_lang in lang_options else 0,
            key="settings_lang"
        )
        if lang != st.session_state.get("language"):
            st.session_state["language"] = lang
            st.rerun()

        st.markdown("---")
        st.toggle("🔔 Emotional Check-in Reminders", value=True, key="pref_notif")
        st.toggle("🌿 Auto-show Grounding Exercises on High Risk", value=True, key="pref_grounding")
        st.markdown("---")
        st.markdown("**AI Companion Style**")
        style = st.radio(
            "Response Style",
            ["Empathetic & Warm", "Direct & Concise", "Socratic & Questioning"],
            horizontal=True, key="pref_style"
        )
        st.session_state["companion_style"] = style
        if st.button("💾 Save Preferences"):
            st.success("Preferences saved!")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Privacy & Data Control")
        st.markdown("""
        <div style="color:var(--text2);margin-bottom:1rem">
        <b>🔒 Your privacy matters:</b><br>
        • All data is stored locally on your device (SQLite)<br>
        • No data is sent to external servers without consent<br>
        • No facial images are stored — only analysis results<br>
        • You can delete all your data at any time
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")
        with st.expander("⚠️ Danger Zone — Data Deletion"):
            st.warning("This action cannot be undone.")
            confirm = st.checkbox("I understand this will permanently delete all my emotional data")
            if confirm:
                if st.button("🗑️ Delete All My Data", type="primary"):
                    # FIX: don't close thread-local connection — use context manager only
                    conn = get_conn()
                    c = conn.cursor()
                    for table in ["emotions", "journals", "chat_history", "questionnaires", "recommendations"]:
                        c.execute(f"DELETE FROM {table} WHERE user_id=?", (uid,))
                    conn.commit()
                    st.success("All your data has been deleted.")
                    st.session_state["chat_messages"] = []
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
