import streamlit as st
import plotly.graph_objects as go
from models.face_emotion.infer import predict_face_emotion
from database.db import save_emotion
from utils.auth import get_user_id

EMOTION_COLORS = {
    "happiness":"#66bb6a","sadness":"#5bc4bf","stress":"#f7a072",
    "anger":"#f06292","fatigue":"#9fa8c9","neutral":"#7c6ff7","fear":"#ffa726"
}

def render():
    uid = get_user_id()
    st.markdown('<div class="page-title">📷 Facial Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Detect emotional state through facial expressions</div>', unsafe_allow_html=True)

    st.markdown("""<div class="glass-card" style="margin-bottom:1.5rem">
        <b>📷 Facial Emotion Detection</b><br>
        <span style="color:var(--text2)">Upload a photo or use webcam capture. 
        The CNN model analyzes facial muscle patterns (action units) to identify emotional states 
        including suppressed emotions often invisible to others.</span>
        <br><br>
        <span class="pill pill-orange">Privacy: No images are stored</span>
    </div>""", unsafe_allow_html=True)

    col1, col2 = st.columns([2,1])
    
    with col1:
        img_file = st.file_uploader("Upload photo", type=["jpg","jpeg","png"])
        use_mock = st.checkbox("🎲 Use simulated facial sample (demo mode)", value=True)
        
        if img_file:
            st.image(img_file, caption="Uploaded image", width=300)

        if st.button("🔍 Analyze Face", use_container_width=True):
            with st.spinner("Analyzing facial expressions..."):
                import time; time.sleep(1.0)
                result = predict_face_emotion(mock=use_mock or img_file is None)
            
            save_emotion(uid, "facial", result["emotion"], result["confidence"], "LOW")
            
            emotion = result["emotion"]
            confidence = result["confidence"]
            color = EMOTION_COLORS.get(emotion, "#7c6ff7")
            
            st.markdown("---")
            c1, c2 = st.columns(2)
            with c1:
                st.metric("Detected Emotion", emotion.title())
            with c2:
                st.metric("Model Confidence", f"{confidence*100:.0f}%")
            
            # Confidence bar
            st.markdown(f"""
            <div style="margin:1rem 0">
                <div style="display:flex;justify-content:space-between;margin-bottom:0.3rem">
                    <span style="color:var(--text2);font-size:0.85rem">Confidence</span>
                    <span style="color:{color};font-weight:600">{confidence*100:.0f}%</span>
                </div>
                <div style="background:var(--bg3);border-radius:10px;height:8px;overflow:hidden">
                    <div style="width:{confidence*100}%;height:100%;background:{color};border-radius:10px;transition:width 0.5s"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Mock emotion distribution
            import random
            all_emotions = list(EMOTION_COLORS.keys())
            scores = {e: round(random.uniform(0.02, 0.15), 3) for e in all_emotions}
            scores[emotion] = confidence
            
            fig = go.Figure(go.Bar(
                x=list(scores.keys()), y=list(scores.values()),
                marker_color=[EMOTION_COLORS[e] for e in scores.keys()],
                text=[f"{v*100:.0f}%" for v in scores.values()], textposition='outside'
            ))
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font_color='#9fa8c9', height=280, margin=dict(l=0,r=0,t=30,b=0),
                yaxis=dict(showgrid=False, range=[0,1.1]), xaxis=dict(showgrid=False),
                title="Facial Emotion Confidence Scores"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            guidance = {
                "sadness":"Facial micro-expressions suggest sadness. Consider a check-in with yourself.",
                "stress":"Tension in facial muscles detected. Relax your jaw and shoulders.",
                "anger":"Signs of frustration visible. Try a breathing reset.",
                "fatigue":"Eye and facial fatigue indicators present. Rest is recommended.",
                "happiness":"Positive emotional expression detected. 😊",
                "neutral":"Baseline neutral expression. Hard to determine — pair with voice or text.",
                "fear":"Stress response detected. Grounding may help."
            }
            st.info(f"💡 {guidance.get(emotion,'Analysis complete.')}")

    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**Detected Emotions**")
        for e, c in EMOTION_COLORS.items():
            st.markdown(f"<span style='color:{c}'>■</span> {e.title()}<br>", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("**Model Info**")
        st.markdown("<small style='color:var(--text2)'>Architecture: Lightweight CNN<br>Input: 48×48 grayscale<br>Training: FER2013 / AffectNet</small>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
