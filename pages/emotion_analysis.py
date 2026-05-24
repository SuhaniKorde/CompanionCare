import streamlit as st
import plotly.graph_objects as go
from models.text_emotion.infer import predict_text_emotion, analyze_patterns
from fusion_engine.fuse import fuse_emotions, interpret_risk
from database.db import save_emotion, get_emotions
from utils.auth import get_user_id

def render():
    uid = get_user_id()
    lang = st.session_state.get("language", "English")

    T = {
        "English": {
            "title": "📊 Emotion Analysis",
            "sub": "Real-time multimodal emotional intelligence — powered by your conversations",
            "tab1": "🔍 Analyze Text",
            "tab2": "📈 Emotion History",
            "label": "Share your thoughts or describe how you feel:",
            "placeholder": "Write freely — the more natural, the more accurate the analysis...",
            "btn": "🔍 Analyze Emotions",
            "no_data": "No emotion records yet. Chat with your AI Companion or analyze text to get started.",
            "note_sep": "— or analyse any text below —",
        },
        "Hindi": {
            "title": "📊 भावना विश्लेषण",
            "sub": "रीयल-टाइम बहुविध भावनात्मक बुद्धिमत्ता",
            "tab1": "🔍 पाठ विश्लेषण",
            "tab2": "📈 भावना इतिहास",
            "label": "अपने विचार या भावनाएँ साझा करें:",
            "placeholder": "स्वतंत्र रूप से लिखें...",
            "btn": "🔍 भावनाएँ जानें",
            "no_data": "अभी तक कोई डेटा नहीं। AI साथी से बात करें।",
            "note_sep": "— या कोई भी पाठ विश्लेषण करें —",
        },
        "Marathi": {
            "title": "📊 भावना विश्लेषण",
            "sub": "रीयल-टाइम बहुविध भावनिक बुद्धिमत्ता",
            "tab1": "🔍 मजकूर विश्लेषण",
            "tab2": "📈 भावना इतिहास",
            "label": "तुमचे विचार किंवा भावना सांगा:",
            "placeholder": "मोकळेपणाने लिहा...",
            "btn": "🔍 भावना जाणा",
            "no_data": "अजून कोणताही डेटा नाही. AI सोबतीशी बोला.",
            "note_sep": "— किंवा कोणताही मजकूर विश्लेषण करा —",
        },
    }
    t = T.get(lang, T["English"])

    st.markdown(f'<div class="page-title">{t["title"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-sub">{t["sub"]}</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs([t["tab1"], t["tab2"]])

    # ── TAB 1: Analyze Text ────────────────────────────────────
    with tab1:
        # Show recent chat emotions at the top
        if uid:
            recent_emotions = get_emotions(uid, 5)
            if recent_emotions:
                st.markdown("**Recent emotions from your conversations:**")
                cols = st.columns(min(len(recent_emotions), 5))
                for i, row in enumerate(recent_emotions[:5]):
                    with cols[i]:
                        em = row.get("emotion", "neutral")
                        src = row.get("source", "text")
                        conf = row.get("confidence", 0)
                        st.markdown(
                            f'<div class="glass-card" style="text-align:center;padding:0.8rem">'
                            f'<div style="font-size:1.2rem">{_emotion_icon(em)}</div>'
                            f'<div style="font-size:.8rem;color:var(--text2)">{em.title()}</div>'
                            f'<div style="font-size:.7rem;color:var(--text3)">{src} · {conf*100:.0f}%</div>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                st.markdown("---")

        st.markdown(f'<div style="color:var(--text2);margin-bottom:.5rem;font-size:.85rem">{t["note_sep"]}</div>', unsafe_allow_html=True)

        col1, col2 = st.columns([2, 1])
        with col1:
            text = st.text_area(
                t["label"],
                height=150,
                placeholder=t["placeholder"],
                key="ea_text_input"
            )
            analyze = st.button(t["btn"], use_container_width=True)

        if analyze and text.strip():
            result = predict_text_emotion(text)
            if uid:
                save_emotion(uid, "text", result["emotion"], result["confidence"], result["risk_level"], text[:500])
            fused = fuse_emotions(text_result=result)
            icon, risk_name, risk_desc = interpret_risk(fused["risk_level"])

            st.markdown("---")
            r1, r2, r3, r4 = st.columns(4)
            with r1: st.metric("Primary Emotion", result["emotion"].title())
            with r2: st.metric("Confidence", f"{result['confidence']*100:.0f}%")
            with r3: st.metric("Risk Level", fused["risk_level"])
            with r4: st.metric("Secondary", result.get("secondary_emotion", "—").title())

            # Crisis alert
            if fused["risk_level"] in ("HIGH", "CRITICAL") or result["emotion"] == "hopelessness":
                st.error(
                    "🚨 **High distress detected.** You are not alone.\n\n"
                    "🇮🇳 **iCall (India):** 9152987821 | **Vandrevala Foundation:** 1860-2662-345 (24/7)"
                )

            st.markdown(
                f'<div class="glass-card" style="margin-top:1rem;border-left:4px solid var(--accent)">'
                f'<b>{icon} {risk_name}</b><br>'
                f'<span style="color:var(--text2)">{risk_desc}</span>'
                f'</div>',
                unsafe_allow_html=True
            )

            scores = result.get("scores", {})
            if scores:
                # Remove zero-score emotions for cleaner chart
                scores_filtered = {k: v for k, v in scores.items() if v > 0}
                if not scores_filtered:
                    scores_filtered = scores
                fig = go.Figure(go.Bar(
                    x=list(scores_filtered.values()),
                    y=list(scores_filtered.keys()),
                    orientation='h',
                    marker_color=['#7c6ff7' if e == result["emotion"] else '#2a2e50' for e in scores_filtered.keys()],
                    text=[str(v) for v in scores_filtered.values()],
                    textposition='outside'
                ))
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#9fa8c9', height=280, margin=dict(l=0, r=40, t=10, b=0),
                    xaxis=dict(showgrid=False, zeroline=False),
                    yaxis=dict(showgrid=False)
                )
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("**Pattern Indicators**")
            if analyze and text.strip():
                indicators = {
                    "Text Length": f"{result.get('text_length', 0)} words",
                    "Emotional Intensity": "High" if result["confidence"] > 0.7 else "Moderate",
                    "Suppression Risk": "Yes" if result.get("secondary_emotion") in ["neutral", "calmness"] else "No",
                }
                for k, v in indicators.items():
                    st.markdown(f"<small style='color:var(--text2)'>{k}</small><br><b>{v}</b><br>", unsafe_allow_html=True)
            else:
                st.markdown("<small style='color:var(--text2)'>Analyze text to see indicators here.</small>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # ── TAB 2: Emotion History ─────────────────────────────────
    with tab2:
        emotions_data = get_emotions(uid, 30)  # now returns list of dicts
        if not emotions_data:
            st.info(t["no_data"])
            return

        from collections import Counter
        # FIX: use dict keys, not integer indices
        emotion_list = [r["emotion"] for r in emotions_data]
        counter = Counter(emotion_list)

        c1, c2 = st.columns(2)
        with c1:
            fig = go.Figure(go.Pie(
                labels=list(counter.keys()),
                values=list(counter.values()),
                hole=0.6,
                marker_colors=['#7c6ff7','#5bc4bf','#f7a072','#f06292','#66bb6a','#ffa726','#42a5f5']
            ))
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', font_color='#9fa8c9',
                height=300, showlegend=True, title="Emotion Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            risks = [r["risk_level"] for r in emotions_data]
            risk_counter = Counter(risks)
            colors = {"LOW": "#66bb6a", "MEDIUM": "#ffa726", "HIGH": "#f06292", "CRITICAL": "#b71c1c"}
            fig2 = go.Figure(go.Bar(
                x=list(risk_counter.keys()),
                y=list(risk_counter.values()),
                marker_color=[colors.get(r, "#7c6ff7") for r in risk_counter.keys()]
            ))
            fig2.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font_color='#9fa8c9', height=300, title="Risk Distribution"
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Trend over time
        raw_texts = [r["raw_text"] for r in emotions_data if r.get("raw_text")]
        patterns = analyze_patterns(raw_texts)
        if patterns:
            tr = patterns.get("trend", "stable")
            color = "#f06292" if tr == "declining" else "#66bb6a" if tr == "improving" else "#ffa726"
            st.markdown(
                f'<div class="glass-card">'
                f'<b>Emotional Trend:</b> <span style="color:{color}">{tr.upper()}</span><br>'
                f'<span style="color:var(--text2)">Dominant pattern: <b>{patterns.get("dominant","")}</b></span>'
                f'</div>',
                unsafe_allow_html=True
            )

        # Timeline table
        st.markdown("**Recent Records**")
        for row in emotions_data[:10]:
            em = row.get("emotion", "—")
            src = row.get("source", "—")
            risk = row.get("risk_level", "—")
            ts = row.get("timestamp", "—")
            conf = row.get("confidence", 0)
            color_map = {"LOW": "#66bb6a", "MEDIUM": "#ffa726", "HIGH": "#f06292", "CRITICAL": "#b71c1c"}
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;align-items:center;'
                f'padding:.5rem .8rem;margin:.3rem 0;background:#21262d;border-radius:8px;font-size:.84rem">'
                f'<span>{_emotion_icon(em)} <b>{em.title()}</b></span>'
                f'<span style="color:var(--text2)">{src}</span>'
                f'<span style="color:{color_map.get(risk,"#9fa8c9")}">{risk}</span>'
                f'<span style="color:var(--text3)">{conf*100:.0f}%</span>'
                f'<span style="color:var(--text3);font-size:.75rem">{str(ts)[:16]}</span>'
                f'</div>',
                unsafe_allow_html=True
            )


def _emotion_icon(emotion):
    icons = {
        "sadness": "💙", "anxiety": "😰", "stress": "😤", "calmness": "😌",
        "neutral": "🌿", "anger": "😠", "hopelessness": "😞",
        "loneliness": "🌑", "joy": "😊", "fear": "😨", "happiness": "😊",
    }
    return icons.get(emotion, "🌿")
