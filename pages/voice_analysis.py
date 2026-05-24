import streamlit as st
import plotly.graph_objects as go
from models.voice_emotion.infer import predict_voice_emotion
from database.db import save_emotion
from utils.auth import get_user_id

def render():
    uid = get_user_id()
    st.markdown('<div class="page-title">🎙️ Voice Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">Detect stress, anxiety, and emotion from your voice patterns</div>', unsafe_allow_html=True)

    st.markdown("""<div class="glass-card" style="margin-bottom:1.5rem">
        <b>🎙️ How it works</b><br>
        <span style="color:var(--text2)">Upload an audio recording or use microphone capture. 
        The model analyzes MFCC features, pitch variation, spectral contrast, and speech rate 
        to detect emotional state and stress indicators.</span>
    </div>""", unsafe_allow_html=True)

    col1, col2 = st.columns([2,1])
    
    with col1:
        st.markdown('<div class="section-header">Audio Input</div>', unsafe_allow_html=True)
        audio_file = st.file_uploader("Upload audio (WAV, MP3, OGG)", type=["wav","mp3","ogg"])
        
        st.markdown("**— or —**")
        use_mock = st.checkbox("🎲 Use simulated voice sample (demo mode)", value=True)
        
        if st.button("🔍 Analyze Voice", use_container_width=True):
            with st.spinner("Analyzing voice patterns..."):
                import time; time.sleep(1.2)
                result = predict_voice_emotion(
                    audio_path=None if use_mock else (audio_file.name if audio_file else None),
                    mock=use_mock or audio_file is None
                )
            
            save_emotion(uid, "voice", result["emotion"], result["confidence"], "MEDIUM")
            
            st.markdown("---")
            c1,c2,c3 = st.columns(3)
            with c1: st.metric("Detected Emotion", result["emotion"].title())
            with c2: st.metric("Confidence", f"{result['confidence']*100:.0f}%")
            with c3:
                stress = result.get("pitch_stress_level",0.5)
                level = "HIGH" if stress>0.7 else "MEDIUM" if stress>0.4 else "LOW"
                st.metric("Stress Level", level)
            
            features = result.get("features",{})
            if features:
                st.markdown('<div class="section-header">Voice Feature Analysis</div>', unsafe_allow_html=True)
                
                cats = list(features.keys())
                vals = list(features.values())
                
                fig = go.Figure(go.Scatterpolar(
                    r=vals if all(isinstance(v,float) for v in vals) else [0.5]*len(vals),
                    theta=cats,
                    fill='toself',
                    line_color='#7c6ff7',
                    fillcolor='rgba(124,111,247,0.2)'
                ))
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True,range=[0,1],gridcolor='rgba(255,255,255,0.1)'),
                               angularaxis=dict(gridcolor='rgba(255,255,255,0.1)')),
                    paper_bgcolor='rgba(0,0,0,0)', font_color='#9fa8c9', height=300
                )
                st.plotly_chart(fig, use_container_width=True)
            
            emotion = result["emotion"]
            guidance_map = {
                "anxiety": "Deep breathing exercises recommended. Try 4-7-8 breathing.",
                "stress": "Your voice indicates vocal tension. A short break may help reset.",
                "panic": "Grounding technique: name 5 things around you right now.",
                "sadness": "Gentle self-compassion. It's okay to rest.",
                "calmness": "Your voice reflects a calm state. Excellent.",
            }
            note = guidance_map.get(emotion, "Voice analysis complete. Monitor for patterns over time.")
            st.info(f"💡 {note}")

    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("**What We Analyze**")
        features_info = [
            ("🎵","MFCC","Mel-frequency cepstral coefficients — vocal quality"),
            ("📈","Pitch","Frequency variation — stress indicator"),
            ("🌊","Spectral Contrast","Energy distribution across frequencies"),
            ("⏱️","Speech Rate","Words per minute — anxiety indicator"),
            ("🫁","Breathing Pace","Pauses and breath patterns"),
        ]
        for icon,title,desc in features_info:
            st.markdown(f"**{icon} {title}**<br><small style='color:var(--text2)'>{desc}</small><br>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
