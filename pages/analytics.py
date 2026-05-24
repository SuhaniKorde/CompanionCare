import streamlit as st
import plotly.graph_objects as go
from collections import Counter

from database.db import get_emotions, get_journals
from utils.auth import get_user_id


def render():

    uid = get_user_id()

    st.markdown(
        '<div class="page-title">🔬 Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-sub">Deep emotional pattern intelligence and behavioral insights</div>',
        unsafe_allow_html=True
    )

    emotions_data = get_emotions(uid, 100)

    journals_data = get_journals(uid, 50)

    if not emotions_data:

        st.info(
            "Analytics will appear after you've logged emotions. "
            "Start with the AI Companion or Emotion Analysis pages."
        )

        return

    # ─────────────────────────────────────────────
    # SAFE DICTIONARY ACCESS
    # ─────────────────────────────────────────────

    sources = [
        r.get("source", "unknown")
        for r in emotions_data
    ]

    emotions = [
        r.get("emotion", "unknown")
        for r in emotions_data
    ]

    risks = [
        r.get("risk_level", "LOW")
        for r in emotions_data
    ]

    source_counter = Counter(sources)

    em_counter = Counter(emotions)

    risk_counter = Counter(risks)

    # ─────────────────────────────────────────────
    # CHARTS
    # ─────────────────────────────────────────────

    c1, c2, c3 = st.columns(3)

    # ─────────────────────────
    # SOURCE BREAKDOWN
    # ─────────────────────────

    with c1:

        fig = go.Figure(
            go.Pie(
                labels=list(source_counter.keys()),
                values=list(source_counter.values()),
                hole=0.6,
                marker_colors=[
                    '#7c6ff7',
                    '#5bc4bf',
                    '#f7a072'
                ],
                textfont=dict(color='white')
            )
        )

        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#9fa8c9',
            height=220,
            title="Data Sources",
            margin=dict(l=0, r=0, t=40, b=0)
        )

        st.plotly_chart(fig, use_container_width=True)

    # ─────────────────────────
    # RISK DISTRIBUTION
    # ─────────────────────────

    with c2:

        risk_colors = {
            "LOW": "#66bb6a",
            "MEDIUM": "#ffa726",
            "HIGH": "#f06292",
            "CRITICAL": "#b71c1c"
        }

        fig2 = go.Figure(
            go.Bar(
                x=list(risk_counter.keys()),
                y=list(risk_counter.values()),
                marker_color=[
                    risk_colors.get(r, "#7c6ff7")
                    for r in risk_counter.keys()
                ],
                text=list(risk_counter.values()),
                textposition='outside'
            )
        )

        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#9fa8c9',
            height=220,
            title="Risk Distribution",
            margin=dict(l=0, r=0, t=40, b=0),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=False)
        )

        st.plotly_chart(fig2, use_container_width=True)

    # ─────────────────────────
    # TOP EMOTIONS
    # ─────────────────────────

    with c3:

        top5 = dict(
            em_counter.most_common(5)
        )

        fig3 = go.Figure(
            go.Bar(
                x=list(top5.values()),
                y=list(top5.keys()),
                orientation='h',
                marker_color=[
                    '#7c6ff7',
                    '#5bc4bf',
                    '#f7a072',
                    '#f06292',
                    '#66bb6a'
                ],
                text=list(top5.values()),
                textposition='outside'
            )
        )

        fig3.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#9fa8c9',
            height=220,
            title="Top Emotions",
            margin=dict(l=0, r=0, t=40, b=0),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=False)
        )

        st.plotly_chart(fig3, use_container_width=True)

    # ─────────────────────────────────────────────
    # CONFIDENCE TREND
    # ─────────────────────────────────────────────

    st.markdown(
        '<div class="section-header">Confidence Score Trend</div>',
        unsafe_allow_html=True
    )

    recent = list(reversed(emotions_data[:20]))

    confs = [
        float(r.get("confidence", 0))
        for r in recent
        if r.get("confidence") is not None
    ]

    if confs:

        fig4 = go.Figure(
            go.Scatter(
                y=confs,
                x=list(range(len(confs))),
                mode='lines+markers',
                line=dict(color='#5bc4bf', width=2),
                marker=dict(color='#7c6ff7', size=6),
                fill='tozeroy',
                fillcolor='rgba(124,111,247,0.1)'
            )
        )

        fig4.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#9fa8c9',
            height=200,
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(
                showgrid=False,
                showticklabels=False
            ),
            yaxis=dict(
                showgrid=False,
                range=[0, 1]
            )
        )

        st.plotly_chart(fig4, use_container_width=True)

    # ─────────────────────────────────────────────
    # PASSIVE INSIGHTS
    # ─────────────────────────────────────────────

    st.markdown(
        '<div class="section-header">🔍 Passive Monitoring Insights</div>',
        unsafe_allow_html=True
    )

    high_risk_count = sum(
        1 for r in emotions_data
        if r.get("risk_level") in ["HIGH", "CRITICAL"]
    )

    total = len(emotions_data)

    insights_cards = []

    if total > 0 and high_risk_count / total > 0.3:

        insights_cards.append((
            "⚠️",
            "High-Risk Pattern",
            "Over 30% of your logged emotions are high-risk. Consistent professional support is recommended.",
            "#f06292"
        ))

    if em_counter.get("loneliness", 0) > 3:

        insights_cards.append((
            "🌒",
            "Isolation Signal",
            "Repeated loneliness detected across sessions. Social connection activities are recommended.",
            "#5bc4bf"
        ))

    if em_counter.get("calmness", 0) > em_counter.get("anxiety", 0):

        insights_cards.append((
            "🌿",
            "Resilience Indicator",
            "You're logging more calm moments than anxiety. This shows emotional regulation progress.",
            "#66bb6a"
        ))

    if not insights_cards:

        insights_cards.append((
            "📊",
            "Baseline Established",
            "Emotional patterns are being tracked. Continue logging for deeper insights.",
            "#7c6ff7"
        ))

    cols = st.columns(len(insights_cards))

    for col, (icon, title, desc, color) in zip(cols, insights_cards):

        with col:

            st.markdown(
                f'''
                <div class="glass-card" style="border-left:4px solid {color}">
                    <div style="font-size:1.5rem">{icon}</div>
                    <div style="font-weight:600;margin:0.3rem 0">{title}</div>
                    <div style="color:var(--text2);font-size:0.8rem">{desc}</div>
                </div>
                ''',
                unsafe_allow_html=True
            )