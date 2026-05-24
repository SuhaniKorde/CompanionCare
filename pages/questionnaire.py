import streamlit as st
import json
from database.db import save_questionnaire, get_latest_questionnaire
from utils.auth import get_user_id

QUESTIONS = [
    ("Mood", "Over the last 2 weeks, how often have you felt sad, empty, or hopeless?"),
    ("Interest", "How often have you had little interest or pleasure in doing things?"),
    ("Sleep", "How often have you had trouble sleeping or slept too much?"),
    ("Energy", "How often have you felt tired or had little energy?"),
    ("Appetite", "How often have you had poor appetite or been overeating?"),
    ("Self-worth", "How often have you felt bad about yourself or like a failure?"),
    ("Focus", "How often have you had trouble concentrating?"),
    ("Anxiety", "How often have you felt nervous, anxious, or on edge?"),
    ("Worry", "How often have you not been able to stop or control worrying?"),
    ("Isolation", "How often have you been avoiding social situations?"),
]
OPTIONS = ["Not at all (0)", "Several days (1)", "More than half the days (2)", "Nearly every day (3)"]

def score_to_risk(score):
    if score <= 5: return "LOW", "Minimal distress indicators"
    elif score <= 10: return "MEDIUM", "Mild emotional distress — consider self-care practices"
    elif score <= 15: return "HIGH", "Moderate distress — professional consultation recommended"
    else: return "CRITICAL", "Severe distress — please seek professional support immediately"

def render():
    uid = get_user_id()
    
    st.markdown('<div class="page-title">📝 Emotional Questionnaire</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-sub">A structured assessment to understand your emotional state (PHQ-9 inspired)</div>', unsafe_allow_html=True)
    
    st.markdown("""<div class="glass-card" style="margin-bottom:1.5rem">
        <b>ℹ️ About this assessment</b><br>
        <span style="color:var(--text2)">This questionnaire is for personal insight only. 
        It is NOT a clinical diagnosis. Please consult a licensed mental health professional for clinical evaluation.</span>
    </div>""", unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📝 Take Assessment", "📊 Past Results"])
    
    with tab1:
        answers = {}
        with st.form("questionnaire_form"):
            for i, (category, question) in enumerate(QUESTIONS):
                st.markdown(f'<div class="glass-card" style="margin-bottom:0.5rem"><span class="pill pill-purple">Q{i+1} · {category}</span><br><br><b>{question}</b></div>', unsafe_allow_html=True)
                answers[f"q{i}"] = st.radio("", OPTIONS, key=f"q_{i}", label_visibility="collapsed", horizontal=True)
                st.markdown("")
            
            submitted = st.form_submit_button("📊 Calculate My Score", use_container_width=True)
        
        if submitted:
            score = sum(OPTIONS.index(answers[f"q{i}"]) for i in range(len(QUESTIONS)))
            risk_level, description = score_to_risk(score)
            save_questionnaire(uid, answers, score, risk_level)
            
            risk_colors = {"LOW":"#66bb6a","MEDIUM":"#ffa726","HIGH":"#f06292","CRITICAL":"#b71c1c"}
            color = risk_colors.get(risk_level,"#7c6ff7")
            max_score = len(QUESTIONS) * 3
            
            st.markdown(f"""<div class="glass-card" style="border-left:4px solid {color};margin-top:1rem">
                <div style="font-size:2.5rem;font-weight:700;color:{color}">{score}/{max_score}</div>
                <div style="font-weight:600;font-size:1.1rem;margin:0.3rem 0">{risk_level} Risk Level</div>
                <div style="color:var(--text2)">{description}</div>
                <div style="margin-top:1rem;background:var(--bg3);border-radius:6px;height:8px">
                    <div style="width:{score/max_score*100}%;height:100%;background:{color};border-radius:6px"></div>
                </div>
            </div>""", unsafe_allow_html=True)
            
            if risk_level in ["HIGH","CRITICAL"]:
                st.markdown("""<div style="background:rgba(240,98,146,0.1);border:1px solid rgba(240,98,146,0.3);border-radius:12px;padding:1rem;margin-top:1rem">
                    🆘 <b>Please seek support:</b><br>
                    iCall India: <b>9152987821</b> | Vandrevala Foundation: <b>1860-2662-345</b>
                </div>""", unsafe_allow_html=True)
    
    with tab2:
        result = get_latest_questionnaire(uid)
        if result:
            qid, uid_, answers_json, score, risk_level, ts = result
            risk_colors = {"LOW":"#66bb6a","MEDIUM":"#ffa726","HIGH":"#f06292","CRITICAL":"#b71c1c"}
            color = risk_colors.get(risk_level,"#7c6ff7")
            st.markdown(f"""<div class="glass-card">
                <div>Last Assessment: <b>{ts[:16]}</b></div>
                <div style="font-size:2rem;color:{color};font-weight:700;margin:0.5rem 0">{score}/30</div>
                <div><span class="pill" style="background:rgba(124,111,247,0.2);color:{color}">{risk_level}</span></div>
            </div>""", unsafe_allow_html=True)
        else:
            st.info("No assessment completed yet. Take the questionnaire to see your results here.")
