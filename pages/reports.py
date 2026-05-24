import streamlit as st
import pandas as pd
from datetime import datetime

from database.db import (
    get_emotions,
    get_journals
)

from reports.generator import (
    generate_csv_report,
    generate_text_report,
    generate_html_report,
    generate_word_report,
    generate_summary
)

from utils.auth import get_user_id


# =========================================================
# EMOTION ICONS
# =========================================================

EMOTION_ICONS = {

    "sadness": "🔵",

    "anxiety": "🟠",

    "stress": "🟡",

    "calmness": "🟢",

    "neutral": "⚪",

    "anger": "🔴",

    "hopelessness": "🟣",

    "loneliness": "🔷",

    "joy": "🟨"
}


# =========================================================
# RECOMMENDATION ENGINE
# =========================================================

def generate_recommendations(summary):

    dominant = str(
        summary.get(
            "dominant_emotion",
            "neutral"
        )
    ).lower()

    risk = summary.get(
        "high_risk_percentage",
        0
    )

    recommendations = []

    urgent = False

    # =====================================================
    # PROFESSIONAL HELP
    # =====================================================

    if dominant in [
        "hopelessness",
        "anger",
        "loneliness"
    ] or risk >= 60:

        urgent = True

        recommendations.append(
            "🩺 Consider consulting a licensed mental health professional or therapist."
        )

        recommendations.append(
            "📞 Reach out to trusted friends, family, or support systems instead of isolating yourself."
        )

    # =====================================================
    # ANXIETY / STRESS
    # =====================================================

    if dominant in [
        "anxiety",
        "stress"
    ]:

        recommendations.append(
            "🧘 Practice mindfulness meditation for 10–15 minutes daily."
        )

        recommendations.append(
            "🌬️ Try deep breathing exercises during stressful moments."
        )

        recommendations.append(
            "📵 Reduce screen time and overstimulation before sleep."
        )

        recommendations.append(
            "🚶 Take regular walks or light physical exercise."
        )

    # =====================================================
    # SADNESS
    # =====================================================

    if dominant == "sadness":

        recommendations.append(
            "🌞 Spend time outdoors and maintain a healthy sleep schedule."
        )

        recommendations.append(
            "🎵 Engage in hobbies, music, journaling, or creative activities."
        )

        recommendations.append(
            "🤝 Stay socially connected even if you feel withdrawn."
        )

    # =====================================================
    # CALMNESS
    # =====================================================

    if dominant == "calmness":

        recommendations.append(
            "🌿 Continue maintaining healthy routines and emotional balance."
        )

        recommendations.append(
            "📖 Keep journaling to strengthen self-awareness."
        )

    # =====================================================
    # NEUTRAL
    # =====================================================

    if dominant == "neutral":

        recommendations.append(
            "📓 Regular journaling can help uncover hidden emotional patterns."
        )

        recommendations.append(
            "💤 Maintain healthy sleep and hydration habits."
        )

    # =====================================================
    # GENERAL RECOMMENDATIONS
    # =====================================================

    recommendations.extend([

        "💧 Stay hydrated and maintain proper nutrition.",

        "😴 Aim for 7–8 hours of quality sleep.",

        "📅 Maintain a consistent daily routine.",

        "📱 Limit excessive social media usage.",

        "🎯 Focus on small achievable goals every day."
    ])

    return recommendations, urgent


# =========================================================
# MAIN REPORT PAGE
# =========================================================

def render():

    # =====================================================
    # USER INFO
    # =====================================================

    uid = get_user_id()

    user = st.session_state.get(
        "user",
        {}
    )

    name = user.get(
        "name",
        "User"
    )

    # =====================================================
    # PAGE HEADER
    # =====================================================

    st.title("📄 Emotional Wellness Reports")

    st.write(
        """
        Professional emotional wellness reports powered by AI.
        Analyze emotional patterns, track mental wellbeing,
        and receive personalized wellness recommendations.
        """
    )

    st.divider()

    # =====================================================
    # FETCH DATA
    # =====================================================

    try:

        emotions_data = get_emotions(
            uid,
            100
        )

        journals_data = get_journals(
            uid,
            20
        )

    except Exception as e:

        st.error(
            f"Database Error: {str(e)}"
        )

        return

    # =====================================================
    # NO DATA
    # =====================================================

    if not emotions_data:

        st.warning(
            "No emotional data available yet."
        )

        st.info(
            "Use journaling and emotional analysis features first."
        )

        return

    # =====================================================
    # SUMMARY
    # =====================================================

    try:

        summary = generate_summary(
            emotions_data
        )

    except Exception as e:

        st.error(
            f"Summary Error: {str(e)}"
        )

        return

    # =====================================================
    # TOP METRICS
    # =====================================================

    st.subheader("📊 Emotional Health Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric(
            "Total Records",
            summary.get(
                "total_entries",
                0
            )
        )

    with c2:

        dominant = str(
            summary.get(
                "dominant_emotion",
                "neutral"
            )
        ).title()

        st.metric(
            "Dominant Emotion",
            dominant
        )

    with c3:

        risk = summary.get(
            "high_risk_percentage",
            0
        )

        st.metric(
            "High Risk %",
            f"{risk}%"
        )

    with c4:

        st.metric(
            "Journal Entries",
            len(journals_data)
        )

    st.divider()

    # =====================================================
    # EMOTION DISTRIBUTION
    # =====================================================

    st.subheader("🧠 Emotion Distribution")

    dist = summary.get(
        "emotion_distribution",
        {}
    )

    total = sum(
        dist.values()
    ) or 1

    for emotion, count in sorted(
        dist.items(),
        key=lambda x: x[1],
        reverse=True
    ):

        pct = round(
            (count / total) * 100,
            1
        )

        icon = EMOTION_ICONS.get(
            emotion,
            "⚪"
        )

        st.write(
            f"{icon} **{emotion.title()}** — {pct}% ({count} records)"
        )

        st.progress(
            min(
                pct / 100,
                1.0
            )
        )

    st.divider()

    # =====================================================
    # AI RECOMMENDATIONS
    # =====================================================

    st.subheader("💡 AI Wellness Recommendations")

    recommendations, urgent = generate_recommendations(
        summary
    )

    if urgent:

        st.error(
            """
            Your emotional trends indicate elevated emotional distress.

            Professional mental health support is strongly recommended
            if these emotions persist consistently.
            """
        )

    else:

        st.success(
            """
            Your emotional patterns do not currently indicate severe risk,
            but maintaining emotional wellness practices is important.
            """
        )

    for rec in recommendations:

        st.info(rec)

    st.divider()

    # =====================================================
    # RECENT JOURNALS
    # =====================================================

    st.subheader("📓 Recent Journal Entries")

    if journals_data:

        for j in journals_data[:5]:

            if isinstance(j, dict):

                content = j.get(
                    "content",
                    ""
                )

                emotion = j.get(
                    "emotion",
                    "neutral"
                )

                insights = j.get(
                    "insights",
                    ""
                )

                ts = str(
                    j.get(
                        "timestamp",
                        ""
                    )
                )

            elif isinstance(
                j,
                (tuple, list)
            ):

                content = (
                    j[2]
                    if len(j) > 2
                    else ""
                )

                emotion = (
                    j[3]
                    if len(j) > 3
                    else "neutral"
                )

                insights = (
                    j[4]
                    if len(j) > 4
                    else ""
                )

                ts = (
                    str(j[5])
                    if len(j) > 5
                    else ""
                )

            else:
                continue

            icon = EMOTION_ICONS.get(
                emotion,
                "⚪"
            )

            with st.expander(
                f"{icon} {emotion.title()} • {ts[:16]}"
            ):

                st.markdown(
                    "### ✍️ Journal Entry"
                )

                st.write(content)

                if insights:

                    st.markdown(
                        "### 💡 AI Insights"
                    )

                    st.success(insights)

    else:

        st.info(
            "No journal entries available."
        )

    st.divider()

    # =====================================================
    # ANALYTICS TABLE
    # =====================================================

    st.subheader("📈 Emotional Analytics Table")

    rows = []

    for emotion, count in dist.items():

        pct = round(
            (count / total) * 100,
            1
        )

        rows.append({

            "Emotion":
                emotion.title(),

            "Records":
                count,

            "Percentage":
                f"{pct}%"
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True
    )

    st.divider()

    # =====================================================
    # DOWNLOAD REPORTS
    # =====================================================

    st.subheader("📥 Download Reports")

    d1, d2 = st.columns(2)

    # CSV

    with d1:

        try:

            csv_data = generate_csv_report(
                emotions_data,
                name
            )

            st.download_button(

                "📊 Download CSV Report",

                data=csv_data,

                file_name=f"{name}_report.csv",

                mime="text/csv",

                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"CSV Error: {str(e)}"
            )

    # TXT

    with d2:

        try:

            txt_data = generate_text_report(
                emotions_data,
                journals_data,
                name
            )

            st.download_button(

                "📄 Download TXT Report",

                data=txt_data,

                file_name=f"{name}_report.txt",

                mime="text/plain",

                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"TXT Error: {str(e)}"
            )

    # HTML

    with d1:

        try:

            html_data = generate_html_report(
                emotions_data,
                journals_data,
                name
            )

            st.download_button(

                "🌐 Download HTML Report",

                data=html_data,

                file_name=f"{name}_report.html",

                mime="text/html",

                use_container_width=True
            )

        except Exception as e:

            st.error(
                f"HTML Error: {str(e)}"
            )

    # WORD

    with d2:

        try:

            word_data = generate_word_report(
                emotions_data,
                journals_data,
                name
            )

            if word_data:

                st.download_button(

                    "📝 Download Word Report",

                    data=word_data,

                    file_name=f"{name}_report.docx",

                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",

                    use_container_width=True
                )

        except Exception as e:

            st.error(
                f"Word Error: {str(e)}"
            )

    st.divider()

    # =====================================================
    # REPORT PREVIEW
    # =====================================================

    st.subheader("👁️ Report Preview")

    try:

        preview = generate_text_report(
            emotions_data,
            journals_data,
            name
        )

        st.text_area(

            "Preview",

            preview,

            height=350
        )

    except Exception as e:

        st.error(
            f"Preview Error: {str(e)}"
        )

    st.divider()

    # =====================================================
    # FINAL SUMMARY
    # =====================================================

    st.success(
        f"""
        Overall emotional analysis indicates dominant emotion:
        {dominant}

        Continue monitoring emotional wellbeing regularly.
        AI-generated recommendations are supportive guidance only
        and not a medical diagnosis.
        """
    )

    # =====================================================
    # FOOTER
    # =====================================================

    st.caption(
        f"""
        CompanionCare Emotional Wellness System
        • Generated for {name}
        • {datetime.now().strftime('%d %B %Y')}
        """
    )