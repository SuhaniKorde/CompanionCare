import streamlit as st
from utils.auth import is_authenticated


def render():

    # =====================================================
    # PAGE TITLE
    # =====================================================

    st.title("🧠 CompanionCare")

    st.subheader(
        "AI-Powered Preventive Mental Wellness Intelligence"
    )

    st.write(
        """
        CompanionCare is an AI-driven mental wellness platform
        designed to help users understand emotions, track emotional
        patterns, detect stress or burnout risks, and receive
        compassionate support through intelligent analysis.
        """
    )

    st.divider()

    # =====================================================
    # HIGHLIGHTS
    # =====================================================

    st.header("🚀 Platform Highlights")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            label="24/7",
            value="AI Support"
        )

    with c2:
        st.metric(
            label="100%",
            value="Private"
        )

    with c3:
        st.metric(
            label="3",
            value="Languages"
        )

    with c4:
        st.metric(
            label="AI",
            value="Analytics"
        )

    st.divider()

    # =====================================================
    # FEATURES
    # =====================================================

    st.header("✨ Core Features")

    features = [

        (
            "📝 Smart Journaling",
            "Write daily thoughts and receive emotional analysis."
        ),

        (
            "🎤 Voice Emotion Analysis",
            "Analyze emotional patterns through voice."
        ),

        (
            "📊 Emotional Analytics",
            "Track emotional trends and wellbeing insights."
        ),

        (
            "🧠 AI Companion",
            "Talk with an AI assistant for support."
        ),

        (
            "📄 Emotional Reports",
            "Generate downloadable emotional health reports."
        ),

        (
            "🔮 Burnout Prediction",
            "Detect silent distress and emotional instability."
        ),

    ]

    col1, col2 = st.columns(2)

    for i, (title, desc) in enumerate(features):

        with col1 if i % 2 == 0 else col2:

            with st.container(border=True):

                st.subheader(title)

                st.write(desc)

    st.divider()

    # =====================================================
    # HOW IT WORKS
    # =====================================================

    st.header("⚙️ How It Works")

    s1, s2, s3 = st.columns(3)

    with s1:

        with st.container(border=True):

            st.subheader("1️⃣ Express Yourself")

            st.write(
                "Journal thoughts, speak naturally, or interact with the AI."
            )

    with s2:

        with st.container(border=True):

            st.subheader("2️⃣ AI Understands")

            st.write(
                "AI models analyze emotional patterns and behaviors."
            )

    with s3:

        with st.container(border=True):

            st.subheader("3️⃣ Receive Insights")

            st.write(
                "Get emotional insights, analytics, and recommendations."
            )

    st.divider()

    # =====================================================
    # LOGIN SECTION
    # =====================================================

    if not is_authenticated():

        st.header("🚀 Start Your Wellness Journey")

        st.write(
            """
            Login or Signup to access:

            - AI Companion
            - Emotional Journaling
            - Voice Analysis
            - Emotional Reports
            - Wellness Analytics
            """
        )

        if st.button(
            "🔐 Login / Signup",
            use_container_width=True
        ):

            st.switch_page("pages/auth.py")

    else:

        st.success(
            "✅ You are logged in successfully."
        )

    st.divider()

    # =====================================================
    # FOOTER
    # =====================================================

    st.caption(
        "CompanionCare • Preventive Mental Wellness Intelligence"
    )