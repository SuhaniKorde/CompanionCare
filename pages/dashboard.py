import streamlit as st
import plotly.graph_objects as go
from collections import Counter
from database.db import get_emotions, get_journals, get_chat
from utils.auth import get_user_id
from fusion_engine.fuse import interpret_risk

def render():
    uid = get_user_id()
    user = st.session_state.get("user", {})

    st.markdown('<div class="page-title">📈 Dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="page-sub">Welcome back, {user.get("name","there")} — your emotional health at a glance</div>',
        unsafe_allow_html=True
    )

    emotions_data = get_emotions(uid, 50)   # list of dicts
    journals_data = get_journals(uid, 20)   # list of dicts
    chat_data     = get_chat(uid, 50)       # list of dicts

    # ── Top stats ─────────────────────────────────────────────
    total_em = len(emotions_data)
    total_j  = len(journals_data)
    # FIX: chat rows are dicts now
    total_ch = len([m for m in chat_data if m.get("role") == "user"])

    if emotions_data:
        # FIX: use dict key "risk_level" not index [5]
        risks = [r.get("risk_level", "LOW") for r in emotions_data]
        risk_counter = Counter(risks)
        high_risk = risk_counter.get("HIGH", 0) + risk_counter.get("CRITICAL", 0)
        risk_pct = round(high_risk / total_em * 100) if total_em else 0
    else:
        risk_pct = 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="stat-box"><div class="stat-val">{total_em}</div><div class="stat-label">Emotions Tracked</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="stat-box"><div class="stat-val">{total_j}</div><div class="stat-label">Journal Entries</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="stat-box"><div class="stat-val">{total_ch}</div><div class="stat-label">AI Conversations</div></div>', unsafe_allow_html=True)
    with c4:
        color = "#f06292" if risk_pct > 30 else "#66bb6a"
        st.markdown(f'<div class="stat-box"><div class="stat-val" style="color:{color}">{risk_pct}%</div><div class="stat-label">High-Risk Episodes</div></div>', unsafe_allow_html=True)

    if not emotions_data:
        st.markdown("<br>", unsafe_allow_html=True)
        st.info("📊 Your dashboard will populate as you use the app. Start by chatting with your AI Companion or analyzing your emotions.")
        return

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Emotion Distribution</div>', unsafe_allow_html=True)
        # FIX: dict key "emotion" not index [3]
        emotion_list = [r.get("emotion", "neutral") for r in emotions_data]
        counter = Counter(emotion_list)
        fig = go.Figure(go.Pie(
            labels=list(counter.keys()), values=list(counter.values()),
            hole=0.55,
            marker=dict(colors=['#7c6ff7','#5bc4bf','#f7a072','#f06292','#66bb6a','#ffa726','#42a5f5']),
            textfont=dict(color='white')
        ))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#9fa8c9',
                          height=280, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Emotion Timeline</div>', unsafe_allow_html=True)
        recent = list(reversed(emotions_data[:15]))
        emotion_map = {
            "sadness": 1, "hopelessness": 0.5, "loneliness": 2, "anxiety": 3,
            "stress": 4, "anger": 5, "neutral": 6, "calmness": 7, "happiness": 8
        }
        # FIX: dict key "emotion" not index [3]
        vals   = [emotion_map.get(r.get("emotion", "neutral"), 5) for r in recent]
        labels = [r.get("emotion", "neutral") for r in recent]
        fig2 = go.Figure(go.Scatter(
            x=list(range(len(vals))), y=vals,
            mode='lines+markers',
            line=dict(color='#7c6ff7', width=2),
            marker=dict(color='#5bc4bf', size=8),
            text=labels, hovertemplate='%{text}<extra></extra>'
        ))
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            font_color='#9fa8c9', height=280, margin=dict(l=0, r=0, t=0, b=0),
            xaxis=dict(showgrid=False, showticklabels=False),
            yaxis=dict(showgrid=False, showticklabels=False),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ── Current status card ───────────────────────────────────
    latest = emotions_data[0]
    # FIX: dict key "risk_level" not index [5], "emotion" not [3]
    icon, risk_name, risk_desc = interpret_risk(latest.get("risk_level", "LOW"))
    st.markdown(
        f'<div class="glass-card" style="border-left:4px solid var(--accent)">'
        f'<div style="display:flex;gap:1rem;align-items:center">'
        f'<div style="font-size:2rem">{icon}</div>'
        f'<div>'
        f'<div style="font-weight:600">Current Status: {risk_name}</div>'
        f'<div style="color:var(--text2);font-size:0.85rem">{risk_desc}</div>'
        f'<div style="margin-top:0.3rem"><span class="pill pill-purple">Last: {latest.get("emotion","neutral").title()}</span></div>'
        f'</div></div></div>',
        unsafe_allow_html=True
    )
