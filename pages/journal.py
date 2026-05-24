import streamlit as st
from database.db import save_journal, get_journals
from models.text_emotion.infer import predict_text_emotion
from utils.auth import get_user_id


# =========================================================
# INSIGHTS GENERATOR
# =========================================================

def generate_insights(text, emotion_result):

    emotion = emotion_result.get("emotion", "neutral")
    confidence = emotion_result.get("confidence", 0.0)

    insights = []

    if len(text.split()) > 50:
        insights.append(
            "📝 Rich entry — detailed journaling shows high emotional awareness."
        )

    if emotion in ["sadness", "hopelessness", "loneliness"]:
        insights.append(
            "💙 Your entry reflects a painful period. These feelings are valid and temporary."
        )

    if emotion in ["anxiety", "stress"]:
        insights.append(
            "⚡ High activation emotions detected. Consider what specific thoughts are fueling this."
        )

    if emotion == "calmness":
        insights.append(
            "🌿 This entry shows a moment of peace. What helped you get here?"
        )

    if confidence < 0.5:
        insights.append(
            "🌀 Mixed emotional signals detected."
        )

    questions = {
        "sadness": "What is one small thing that could bring comfort right now?",
        "anxiety": "What specifically feels uncertain to you?",
        "stress": "What would feel like relief if resolved?",
        "loneliness": "Is there one person you could reach out to today?",
        "anger": "What boundary was crossed that led to this feeling?",
        "hopelessness": "What is one thing you still care about?",
        "calmness": "What habits contributed to this feeling?",
        "neutral": "Is there something beneath the surface you haven't said yet?",
    }

    reflection = questions.get(
        emotion,
        "What do you need most right now?"
    )

    return insights, reflection


# =========================================================
# MAIN RENDER
# =========================================================

def render():

    uid = get_user_id()

    st.markdown(
        """
        <div class="page-title">
            📓 Journal
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="page-sub">
            A safe space to express yourself.
        </div>
        """,
        unsafe_allow_html=True
    )

    tab1, tab2 = st.tabs([
        "✍️ New Entry",
        "📚 Past Entries"
    ])

    # =====================================================
    # NEW ENTRY
    # =====================================================

    with tab1:

        prompts = {
            "sadness": "Describe something heavy on your mind...",
            "anxiety": "What has been making your mind restless?",
            "stress": "What is causing pressure lately?",
            "neutral": "How was your day today?"
        }

        cur = st.session_state.get(
            "current_emotion",
            "neutral"
        )

        # FIX CURRENT EMOTION TYPE
        if isinstance(cur, dict):
            cur = cur.get("emotion", "neutral")

        if not isinstance(cur, str):
            cur = "neutral"

        cur = cur.lower()

        placeholder = prompts.get(
            cur,
            "Write freely..."
        )

        entry = st.text_area(
            "Your thoughts:",
            height=220,
            placeholder=placeholder,
            key="journal_input"
        )

        if st.button(
            "💾 Save & Analyze",
            use_container_width=True
        ):

            if not entry.strip():
                st.warning(
                    "Please write something first."
                )
                return

            try:

                # =====================================
                # EMOTION DETECTION
                # =====================================

                result = predict_text_emotion(entry)

                if not isinstance(result, dict):
                    result = {
                        "emotion": "neutral",
                        "confidence": 0.0
                    }

                emotion = str(
                    result.get(
                        "emotion",
                        "neutral"
                    )
                ).lower()

                confidence = float(
                    result.get(
                        "confidence",
                        0.0
                    )
                )

                # SAVE SAFE STRING ONLY
                st.session_state["current_emotion"] = emotion

                # =====================================
                # GENERATE INSIGHTS
                # =====================================

                insights, reflection = generate_insights(
                    entry,
                    result
                )

                # =====================================
                # SAVE JOURNAL
                # =====================================

                save_journal(
                    uid,
                    entry,
                    emotion,
                    "; ".join(insights)
                )

                st.success(
                    "Journal saved successfully ✅"
                )

                # =====================================
                # METRICS
                # =====================================

                c1, c2 = st.columns(2)

                with c1:
                    st.metric(
                        "Emotion",
                        emotion.title()
                    )

                with c2:
                    st.metric(
                        "Confidence",
                        f"{confidence * 100:.0f}%"
                    )

                st.markdown("---")

                # =====================================
                # INSIGHTS
                # =====================================

                st.subheader(
                    "Emotional Insights"
                )

                if insights:
                    for ins in insights:
                        st.info(ins)

                else:
                    st.info(
                        "No major emotional patterns detected."
                    )

                # =====================================
                # REFLECTION
                # =====================================

                st.markdown(
                    f"""
                    ### 💭 Reflection Prompt

                    *{reflection}*
                    """
                )

            except Exception as e:

                st.exception(e)

    # =====================================================
    # PAST ENTRIES
    # =====================================================

    with tab2:

        try:

            journals = get_journals(uid, 10)

            if journals is None:
                journals = []

            if not journals:
                st.info(
                    "No journal entries yet."
                )
                return

            emotion_colors = {
                "sadness": "#5bc4bf",
                "anxiety": "#ffa726",
                "stress": "#f7a072",
                "calmness": "#66bb6a",
                "neutral": "#9fa8c9",
                "anger": "#f06292",
                "hopelessness": "#b71c1c"
            }

            for j in journals:

                # =====================================
                # DEFAULT VALUES
                # =====================================

                content = ""
                emotion = "neutral"
                insights = ""
                ts = ""

                # =====================================
                # MONGODB DOCUMENT
                # =====================================

                if isinstance(j, dict):

                    content = str(
                        j.get("content", "")
                    )

                    emotion = str(
                        j.get(
                            "emotion",
                            "neutral"
                        )
                    ).lower()

                    insights = str(
                        j.get(
                            "insights",
                            ""
                        )
                    )

                    ts = str(
                        j.get(
                            "timestamp",
                            j.get(
                                "created_at",
                                ""
                            )
                        )
                    )

                # =====================================
                # SQL TUPLE FORMAT
                # =====================================

                elif isinstance(j, (tuple, list)):

                    if len(j) > 2:
                        content = str(j[2])

                    if len(j) > 3:
                        emotion = str(j[3]).lower()

                    if len(j) > 4:
                        insights = str(j[4])

                    if len(j) > 5:
                        ts = str(j[5])

                else:
                    continue

                color = emotion_colors.get(
                    emotion,
                    "#7c6ff7"
                )

                title = emotion.title()

                if not ts:
                    ts = "Unknown Time"

                preview = (
                    content[:500] + "..."
                    if len(content) > 500
                    else content
                )

                with st.expander(
                    f"📓 {ts[:16]} — {title}"
                ):

                    st.markdown(
                        f"""
                        <span style="
                            color:{color};
                            font-weight:bold;
                            font-size:16px;
                        ">
                            ● {title}
                        </span>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"""
                        ### Entry

                        {preview}
                        """
                    )

                    if insights:

                        st.markdown(
                            f"""
                            ### Insights

                            {insights}
                            """
                        )

        except Exception as e:

            st.exception(e)