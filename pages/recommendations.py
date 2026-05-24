import streamlit as st
from collections import Counter

from database.db import (
    get_emotions,
    save_recommendation,
    get_recommendations
)

from utils.auth import get_user_id


# =====================================================
# PERSONALIZED RECOMMENDATIONS
# =====================================================

RECOMMENDATIONS = {

    "sadness": [

        {
            "category": "🌞 Mood Recovery",
            "content": "Spend 15–20 minutes outdoors in sunlight.",
            "video": "https://www.youtube.com/watch?v=ZToicYcHIOU"
        },

        {
            "category": "🧘 Guided Meditation",
            "content": "Practice guided healing meditation for emotional release.",
            "video": "https://www.youtube.com/watch?v=inpok4MKVLM"
        },

        {
            "category": "🎵 Relaxation",
            "content": "Listen to calming instrumental music before sleep.",
            "video": "https://www.youtube.com/watch?v=lFcSrYw-ARY"
        },

        {
            "category": "🤝 Social Support",
            "content": "Reach out to a trusted friend or family member today.",
            "video": ""
        },
    ],

    "anxiety": [

        {
            "category": "🌬️ Breathing Exercise",
            "content": "Try the 4-7-8 breathing technique for anxiety reduction.",
            "video": "https://www.youtube.com/watch?v=YRPh_GaiL8s"
        },

        {
            "category": "🧘 Mindfulness Meditation",
            "content": "Practice mindfulness meditation for 10 minutes.",
            "video": "https://www.youtube.com/watch?v=O-6f5wQXSu8"
        },

        {
            "category": "📵 Digital Detox",
            "content": "Reduce screen exposure before sleeping.",
            "video": ""
        },

        {
            "category": "🚶 Physical Activity",
            "content": "Take a calm walk without phone distractions.",
            "video": ""
        },
    ],

    "stress": [

        {
            "category": "🧘 Stress Relief Meditation",
            "content": "Follow stress relief breathing meditation.",
            "video": "https://www.youtube.com/watch?v=SEfs5TJZ6Nk"
        },

        {
            "category": "💤 Sleep Recovery",
            "content": "Maintain consistent sleep schedule for recovery.",
            "video": "https://www.youtube.com/watch?v=aEqlQvczMJQ"
        },

        {
            "category": "📖 Journaling",
            "content": "Write down stress triggers and emotional responses.",
            "video": ""
        },

        {
            "category": "🏃 Exercise",
            "content": "Light exercise or stretching reduces cortisol levels.",
            "video": ""
        },
    ],

    "anger": [

        {
            "category": "🌬️ Calm Breathing",
            "content": "Use deep breathing before reacting emotionally.",
            "video": "https://www.youtube.com/watch?v=tEmt1Znux58"
        },

        {
            "category": "🧘 Anger Meditation",
            "content": "Practice guided meditation for emotional control.",
            "video": "https://www.youtube.com/watch?v=wkse4PPxkk4"
        },

        {
            "category": "✍️ Reflection",
            "content": "Journal the root causes behind anger.",
            "video": ""
        },

        {
            "category": "🏃 Physical Release",
            "content": "Exercise helps release emotional tension safely.",
            "video": ""
        },
    ],

    "loneliness": [

        {
            "category": "🤝 Human Connection",
            "content": "Call or message someone you trust today.",
            "video": ""
        },

        {
            "category": "🧘 Self Compassion",
            "content": "Practice self-compassion meditation.",
            "video": "https://www.youtube.com/watch?v=IvtZBUSplr4"
        },

        {
            "category": "🎨 Hobby Therapy",
            "content": "Engage in creative hobbies or learning activities.",
            "video": ""
        },

        {
            "category": "🌍 Community",
            "content": "Join online or local interest communities.",
            "video": ""
        },
    ],

    "hopelessness": [

        {
            "category": "🩺 Professional Support",
            "content": "Strongly consider consulting a licensed therapist or counselor.",
            "video": "https://www.youtube.com/watch?v=XiCrniLQGYc"
        },

        {
            "category": "🧘 Emergency Calm Meditation",
            "content": "Follow grounding meditation to reduce emotional overwhelm.",
            "video": "https://www.youtube.com/watch?v=MIr3RsUWrdo"
        },

        {
            "category": "📞 Support System",
            "content": "Talk with trusted family, friends, or support systems.",
            "video": ""
        },

        {
            "category": "🌱 Small Goals",
            "content": "Focus only on one achievable goal today.",
            "video": ""
        },
    ],

    "calmness": [

        {
            "category": "🌿 Maintain Balance",
            "content": "Continue mindfulness and healthy emotional habits.",
            "video": "https://www.youtube.com/watch?v=ssss7V1_eyA"
        },

        {
            "category": "📖 Gratitude Journaling",
            "content": "Write 3 things you are grateful for daily.",
            "video": ""
        },

        {
            "category": "🧘 Deep Relaxation",
            "content": "Practice longer meditation sessions for growth.",
            "video": "https://www.youtube.com/watch?v=U9YKY7fdwyg"
        },

        {
            "category": "💪 Wellness Growth",
            "content": "Focus on physical fitness and balanced routines.",
            "video": ""
        },
    ],

    "neutral": [

        {
            "category": "📓 Emotional Awareness",
            "content": "Journal daily to improve emotional awareness.",
            "video": ""
        },

        {
            "category": "🧘 Mindfulness",
            "content": "Practice mindfulness meditation for 5 minutes daily.",
            "video": "https://www.youtube.com/watch?v=ZToicYcHIOU"
        },

        {
            "category": "🏃 Healthy Routine",
            "content": "Maintain exercise, hydration, and sleep balance.",
            "video": ""
        },

        {
            "category": "🌞 Self Care",
            "content": "Take breaks and spend time outdoors regularly.",
            "video": ""
        },
    ]
}


# =====================================================
# DAILY PLAN
# =====================================================

def get_daily_plan(emotion):

    recs = RECOMMENDATIONS.get(
        emotion,
        RECOMMENDATIONS["neutral"]
    )

    return {

        "🌅 Morning": recs[:2],

        "☀️ Afternoon": recs[1:3],

        "🌙 Evening": recs[2:]
    }


# =====================================================
# MAIN PAGE
# =====================================================

def render():

    uid = get_user_id()

    st.title("💡 Personalized Wellness Recommendations")

    st.write(
        """
        AI-powered personalized mental wellness guidance
        based on emotional analysis and journaling patterns.
        """
    )

    st.divider()

    # =================================================
    # FETCH DATA
    # =================================================

    try:

        emotions_data = get_emotions(
            uid,
            20
        )

    except Exception as e:

        st.error(
            f"Database Error: {str(e)}"
        )

        return

    # =================================================
    # DETECT DOMINANT EMOTION
    # =================================================

    dominant_emotion = "neutral"

    if emotions_data:

        try:

            # MongoDB support
            if isinstance(
                emotions_data[0],
                dict
            ):

                emotion_list = [

                    e.get(
                        "emotion",
                        "neutral"
                    )

                    for e in emotions_data
                ]

            # Tuple support
            else:

                emotion_list = [

                    r[3]
                    for r in emotions_data
                ]

            counter = Counter(
                emotion_list
            )

            dominant_emotion = counter.most_common(1)[0][0]

        except:

            dominant_emotion = "neutral"

    # =================================================
    # STATUS
    # =================================================

    st.success(
        f"""
        Current dominant emotional state:
        {dominant_emotion.title()}
        """
    )

    st.divider()

    # =================================================
    # TABS
    # =================================================

    tab1, tab2, tab3 = st.tabs([

        "📅 Daily Plan",

        "🧠 Personalized Recommendations",

        "💾 Saved Recommendations"
    ])

    # =================================================
    # DAILY PLAN
    # =================================================

    with tab1:

        st.subheader(
            "📅 Personalized Daily Wellness Plan"
        )

        plan = get_daily_plan(
            dominant_emotion
        )

        for section, recs in plan.items():

            st.markdown(f"## {section}")

            for i, rec in enumerate(recs):

                category = rec.get(
                    "category",
                    "Wellness"
                )

                content = rec.get(
                    "content",
                    ""
                )

                video = rec.get(
                    "video",
                    ""
                )

                with st.container(border=True):

                    st.write(
                        f"### {category}"
                    )

                    st.write(content)

                    if video:
                        st.video(video)

                    if st.button(

                        "💾 Save",

                        key=f"{section}_{i}"
                    ):

                        try:

                            save_recommendation(

                                uid,

                                category,

                                content
                            )

                            st.success(
                                "Saved Successfully"
                            )

                        except Exception as e:

                            st.error(
                                str(e)
                            )

    # =================================================
    # ALL RECOMMENDATIONS
    # =================================================

    with tab2:

        st.subheader(
            "🧠 AI Personalized Recommendations"
        )

        emotions = list(
            RECOMMENDATIONS.keys()
        )

        selected = st.selectbox(

            "Choose Emotional State",

            emotions,

            index=(
                emotions.index(
                    dominant_emotion
                )

                if dominant_emotion in emotions

                else 0
            )
        )

        recs = RECOMMENDATIONS.get(
            selected,
            []
        )

        cols = st.columns(2)

        for i, rec in enumerate(recs):

            category = rec.get(
                "category",
                "Wellness"
            )

            content = rec.get(
                "content",
                ""
            )

            video = rec.get(
                "video",
                ""
            )

            with cols[i % 2]:

                with st.container(border=True):

                    st.write(
                        f"### {category}"
                    )

                    st.write(content)

                    if video:
                        st.video(video)

                    if st.button(

                        "💾 Save Recommendation",

                        key=f"save_{selected}_{i}"
                    ):

                        try:

                            save_recommendation(

                                uid,

                                category,

                                content
                            )

                            st.success(
                                "Saved"
                            )

                        except Exception as e:

                            st.error(
                                str(e)
                            )

    # =================================================
    # SAVED
    # =================================================

    with tab3:

        st.subheader(
            "💾 Saved Recommendations"
        )

        try:

            saved = get_recommendations(
                uid
            )

        except Exception as e:

            st.error(
                str(e)
            )

            return

        if not saved:

            st.info(
                "No saved recommendations yet."
            )

        else:

            for rec in saved:

                if isinstance(rec, dict):

                    category = rec.get(
                        "category",
                        "General"
                    )

                    content = rec.get(
                        "content",
                        ""
                    )

                else:

                    category = rec[2]

                    content = rec[3]

                with st.container(border=True):

                    st.write(
                        f"### {category}"
                    )

                    st.write(content)

    st.divider()

    st.caption(
        "CompanionCare • AI Wellness Recommendation System"
    )