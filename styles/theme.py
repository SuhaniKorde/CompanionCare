import streamlit as st


def inject_css():
    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* =========================================================
       ROOT VARIABLES
    ========================================================= */

    :root{
        --bg1:#020617;
        --bg2:#0f172a;
        --bg3:#111827;
        --card:rgba(255,255,255,0.04);
        --accent:#7c6ff7;
        --accent2:#a78bfa;
        --blue:#3b82f6;
        --teal:#14b8a6;
        --green:#22c55e;
        --orange:#f97316;
        --pink:#ec4899;
        --text1:#f8fafc;
        --text2:#cbd5e1;
        --text3:#94a3b8;
        --border:rgba(255,255,255,0.08);
        --radius:24px;
        --shadow:0 10px 40px rgba(0,0,0,0.35);
    }

    /* =========================================================
       GLOBAL
    ========================================================= */

    html, body, [class*="css"]{
        font-family:'Inter',sans-serif !important;
        color:var(--text1);
    }

    .stApp{
        background:
            radial-gradient(circle at top left,#1d4ed822,transparent 25%),
            radial-gradient(circle at bottom right,#7c3aed22,transparent 25%),
            linear-gradient(135deg,var(--bg1) 0%,var(--bg2) 45%,var(--bg3) 100%);
        color:white;
    }

    /* =========================================================
       REMOVE STREAMLIT CHROME
    ========================================================= */

    #MainMenu, footer, header{ visibility:hidden; }
    .stDeployButton{ display:none !important; }
    [data-testid="stSidebarNav"]{ display:none !important; }

    /* =========================================================
       LAYOUT
    ========================================================= */

    .block-container{
        max-width:100% !important;
        padding-top:1rem !important;
        padding-bottom:2rem !important;
        padding-left:2.5rem !important;
        padding-right:2.5rem !important;
    }

    section.main > div{ max-width:100% !important; }
    [data-testid="stVerticalBlock"]{ gap:0.75rem; }

    /* =========================================================
       SIDEBAR
    ========================================================= */

    section[data-testid="stSidebar"]{
        width:300px !important;
        background:linear-gradient(180deg,rgba(2,6,23,0.97),rgba(15,23,42,0.97));
        border-right:1px solid rgba(255,255,255,0.06);
    }

    section[data-testid="stSidebar"] > div:first-child{ padding-top:1rem; }

    .sidebar-logo{
        font-size:1.9rem;
        font-weight:800;
        text-align:center;
        margin-top:.8rem;
        margin-bottom:.3rem;
        background:linear-gradient(90deg,#ffffff,#c4b5fd,#60a5fa);
        -webkit-background-clip:text;
        -webkit-text-fill-color:transparent;
    }

    .sidebar-tagline{
        text-align:center;
        color:var(--text3);
        font-size:.75rem;
        margin-bottom:1.5rem;
        letter-spacing:.5px;
    }

    .sidebar-user{
        background:rgba(255,255,255,0.04);
        border:1px solid rgba(255,255,255,0.06);
        padding:.8rem 1rem;
        border-radius:16px;
        font-weight:600;
        margin-bottom:.8rem;
        font-size:.9rem;
    }

    .sidebar-footer{
        text-align:center;
        color:var(--text3);
        font-size:.72rem;
        margin-top:1.5rem;
    }

    /* =========================================================
       SIDEBAR RADIO NAV
    ========================================================= */

    .stRadio > div{ gap:.4rem; }

    .stRadio label{
        background:rgba(255,255,255,0.03);
        border:1px solid transparent;
        padding:.75rem 1rem !important;
        border-radius:14px;
        transition:0.22s;
        color:var(--text2) !important;
        font-size:.88rem !important;
    }

    .stRadio label:hover{
        background:rgba(124,111,247,0.10);
        border:1px solid rgba(124,111,247,0.22);
        transform:translateX(3px);
        color:white !important;
    }

    .stRadio [aria-checked="true"] + label{
        background:linear-gradient(135deg,rgba(124,111,247,0.20),rgba(59,130,246,0.10));
        border:1px solid rgba(124,111,247,0.28);
        color:white !important;
        font-weight:600;
    }

    /* =========================================================
       HERO
    ========================================================= */

    .hero-section{
        position:relative;
        overflow:hidden;
        width:100%;
        min-height:480px;
        display:flex;
        flex-direction:column;
        justify-content:center;
        align-items:center;
        text-align:center;
        padding:4rem 3rem;
        border-radius:28px;
        background:
            radial-gradient(circle at top left,#7c3aed33,transparent 30%),
            radial-gradient(circle at bottom right,#2563eb33,transparent 30%),
            rgba(255,255,255,0.03);
        border:1px solid rgba(255,255,255,0.07);
        backdrop-filter:blur(18px);
        box-shadow:var(--shadow);
        margin-bottom:2.5rem;
    }

    .hero-title{
        font-size:4.5rem;
        font-weight:800;
        line-height:1;
        margin-top:1rem;
        margin-bottom:1.2rem;
        background:linear-gradient(90deg,#ffffff,#c4b5fd,#60a5fa);
        -webkit-background-clip:text;
        -webkit-text-fill-color:transparent;
    }

    .hero-sub{
        max-width:900px;
        color:var(--text2);
        font-size:1.15rem;
        line-height:1.9;
    }

    /* =========================================================
       PILLS
    ========================================================= */

    .pill-container{
        display:flex;
        justify-content:center;
        flex-wrap:wrap;
        gap:.9rem;
        margin-top:1.8rem;
    }

    .pill{
        display:inline-flex;
        align-items:center;
        padding:.7rem 1.2rem;
        border-radius:999px;
        font-size:.9rem;
        font-weight:600;
        border:1px solid rgba(255,255,255,0.08);
        transition:0.25s;
    }

    .pill:hover{ transform:translateY(-3px); }
    .pill-purple{ background:rgba(124,111,247,0.12);color:#c4b5fd; }
    .pill-teal{   background:rgba(20,184,166,0.12); color:#5eead4; }
    .pill-orange{ background:rgba(249,115,22,0.12); color:#fdba74; }
    .pill-green{  background:rgba(34,197,94,0.12);  color:#86efac; }

    /* =========================================================
       CARDS
    ========================================================= */

    .stat-box{
        min-height:200px;
        background:rgba(255,255,255,0.04);
        border:1px solid rgba(255,255,255,0.06);
        border-radius:24px;
        padding:1.8rem;
        text-align:center;
        display:flex;
        flex-direction:column;
        justify-content:center;
        transition:0.25s;
        backdrop-filter:blur(12px);
    }

    .stat-box:hover{
        transform:translateY(-6px);
        border:1px solid rgba(124,111,247,0.35);
        box-shadow:0 14px 30px rgba(124,111,247,0.15);
    }

    .glass-card, .feature-card{
        min-height:220px;
        background:rgba(255,255,255,0.04);
        border:1px solid rgba(255,255,255,0.06);
        border-radius:24px;
        padding:1.8rem;
        transition:0.25s;
        backdrop-filter:blur(14px);
    }

    .glass-card:hover, .feature-card:hover{
        transform:translateY(-6px);
        border:1px solid rgba(59,130,246,0.30);
        box-shadow:0 14px 30px rgba(59,130,246,0.14);
    }

    /* =========================================================
       EMOTION BADGE (used in companion page)
    ========================================================= */

    .emotion-badge{
        display:inline-flex;
        align-items:center;
        gap:.4rem;
        border:1px solid rgba(124,111,247,0.35);
        border-radius:999px;
        padding:.4rem 1.1rem;
        font-size:.88rem;
        font-weight:600;
        color:#a78bfa;
        background:rgba(124,111,247,0.10);
        transition:0.2s;
    }

    /* =========================================================
       SECTION HEADERS
    ========================================================= */

    .section-header{
        font-size:2.1rem;
        font-weight:800;
        margin-top:3.5rem;
        margin-bottom:1.8rem;
        color:white;
    }

    .page-title{
        font-size:1.9rem;
        font-weight:700;
        margin-bottom:.4rem;
    }

    .page-sub{
        color:var(--text3);
        margin-bottom:1.5rem;
        font-size:.95rem;
    }

    /* =========================================================
       BUTTONS
    ========================================================= */

    .stButton button{
        height:3.2rem;
        border:none !important;
        border-radius:16px !important;
        background:linear-gradient(90deg,#2563eb,#7c3aed) !important;
        color:white !important;
        font-size:.95rem !important;
        font-weight:700 !important;
        transition:0.25s;
        letter-spacing:.01em;
    }

    .stButton button:hover{
        transform:scale(1.02);
        box-shadow:0 8px 22px rgba(124,111,247,0.28);
    }

    /* =========================================================
       INPUTS
    ========================================================= */

    .stTextInput input, .stTextArea textarea{
        background:rgba(255,255,255,0.04) !important;
        border:1px solid rgba(255,255,255,0.08) !important;
        border-radius:16px !important;
        color:white !important;
        font-family:'Inter',sans-serif !important;
    }

    .stTextInput input:focus, .stTextArea textarea:focus{
        border:1px solid rgba(124,111,247,0.4) !important;
        box-shadow:0 0 0 3px rgba(124,111,247,0.12) !important;
    }

    .stSelectbox > div > div{
        background:rgba(255,255,255,0.04) !important;
        border:1px solid rgba(255,255,255,0.08) !important;
        border-radius:14px !important;
    }

    /* =========================================================
       FILE UPLOADER
    ========================================================= */

    [data-testid="stFileUploader"]{
        background:rgba(255,255,255,0.02) !important;
        border:1px dashed rgba(255,255,255,0.12) !important;
        border-radius:16px !important;
        padding:.6rem !important;
    }

    [data-testid="stFileUploader"]:hover{
        border-color:rgba(124,111,247,0.35) !important;
    }

    /* =========================================================
       CHAT UI
    ========================================================= */

    [data-testid="stChatMessage"]{
        background:rgba(255,255,255,0.04) !important;
        border:1px solid rgba(255,255,255,0.06) !important;
        border-radius:18px !important;
        padding:.9rem 1.1rem !important;
        margin:.5rem 0 !important;
        transition:0.2s;
    }

    [data-testid="stChatMessage"]:hover{
        border-color:rgba(255,255,255,0.10) !important;
    }

    /* Chat input area */
    [data-testid="stChatInput"]{
        background:rgba(255,255,255,0.04) !important;
        border:1px solid rgba(255,255,255,0.10) !important;
        border-radius:18px !important;
    }

    [data-testid="stChatInput"]:focus-within{
        border-color:rgba(124,111,247,0.45) !important;
        box-shadow:0 0 0 3px rgba(124,111,247,0.10) !important;
    }

    /* =========================================================
       TABS (used in companion emotion panel)
    ========================================================= */

    .stTabs [data-baseweb="tab-list"]{
        background:rgba(255,255,255,0.03) !important;
        border-radius:14px !important;
        padding:.25rem !important;
        gap:.2rem !important;
        border:1px solid rgba(255,255,255,0.06) !important;
    }

    .stTabs [data-baseweb="tab"]{
        border-radius:10px !important;
        color:var(--text3) !important;
        font-size:.88rem !important;
        font-weight:600 !important;
        padding:.5rem 1.2rem !important;
        transition:0.2s !important;
    }

    .stTabs [aria-selected="true"]{
        background:linear-gradient(135deg,rgba(124,111,247,0.25),rgba(59,130,246,0.15)) !important;
        color:white !important;
        border:1px solid rgba(124,111,247,0.30) !important;
    }

    .stTabs [data-baseweb="tab-panel"]{
        padding:.8rem 0 0 0 !important;
    }

    /* =========================================================
       METRICS
    ========================================================= */

    [data-testid="stMetric"]{
        background:rgba(255,255,255,0.04);
        border:1px solid rgba(255,255,255,0.06);
        border-radius:18px;
        padding:1rem 1.2rem;
    }

    [data-testid="stMetricValue"]{
        font-size:1.4rem !important;
        font-weight:700 !important;
        color:white !important;
    }

    [data-testid="stMetricLabel"]{
        color:var(--text3) !important;
        font-size:.78rem !important;
    }

    /* =========================================================
       ALERTS
    ========================================================= */

    [data-testid="stAlert"]{
        border-radius:16px !important;
        border-left-width:4px !important;
    }

    /* =========================================================
       EXPANDER
    ========================================================= */

    [data-testid="stExpander"]{
        background:rgba(255,255,255,0.03) !important;
        border:1px solid rgba(255,255,255,0.07) !important;
        border-radius:16px !important;
    }

    /* =========================================================
       SPINNER
    ========================================================= */

    .stSpinner > div{
        border-top-color:var(--accent) !important;
    }

    /* =========================================================
       MOBILE
    ========================================================= */

    @media(max-width:768px){
        .hero-title{ font-size:2.8rem; }
        .hero-sub{ font-size:.95rem;line-height:1.7; }
        .block-container{ padding-left:1rem !important;padding-right:1rem !important; }
        .feature-card, .glass-card{ min-height:auto; }
        section[data-testid="stSidebar"]{ width:260px !important; }
    }

    </style>
    """, unsafe_allow_html=True)
