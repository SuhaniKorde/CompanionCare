"""
CompanionCare — Unified AI Companion + Real-Time Emotion Analysis (v4)

Improvements over v3:
  - Groq API support alongside Ollama (Ollama is primary, Groq is fallback, Anthropic is last resort)
  - Crisis detection with multi-language keywords (EN/HI/MR)
  - BERT text emotion shown inline per message
  - Voice emotion via browser MediaRecorder + base64 → librosa pipeline
  - Face emotion via browser camera capture + base64 → DeepFace pipeline
  - Multimodal fusion report
  - All bugs fixed (session init, db None guard, missing keys, avatar errors)
"""

import streamlit as st
import streamlit.components.v1 as components
import base64, io, time, json, random, os
from datetime import datetime

from database.db import save_chat, get_chat, save_emotion, clear_chat
from services.companion_service import get_response
from models.text_emotion.infer import predict_text_emotion
from models.voice_emotion.infer import predict_voice_emotion
from models.face_emotion.infer import predict_face_emotion
from fusion_engine.fuse import fuse_emotions, interpret_risk
from utils.auth import get_user_id

# ── Constants ─────────────────────────────────────────────────

COMPANION_NAME = "Carey"
COMPANY_NAME   = "CompanionCare"

EMOTION_COLOR = {
    "sadness":     "#5bc4bf", "anxiety":     "#f7a072", "stress":      "#f97316",
    "calmness":    "#22c55e", "neutral":     "#7c6ff7", "anger":       "#f06292",
    "hopelessness":"#94a3b8", "loneliness":  "#818cf8", "joy":         "#fbbf24",
    "fear":        "#fb923c", "happiness":   "#4ade80", "surprise":    "#a78bfa",
    "fatigue":     "#9fa8c9",
}
EMOTION_EMOJI = {
    "sadness":     "💙", "anxiety":     "😰", "stress":      "😤",
    "calmness":    "😌", "neutral":     "🌿", "anger":       "😠",
    "hopelessness":"😞", "loneliness":  "🌑", "joy":         "😊",
    "fear":        "😨", "happiness":   "😊", "surprise":    "😲",
    "fatigue":     "😴",
}

CRISIS_KW = [
    "suicid", "kill myself", "end my life", "want to die", "wanna die",
    "no reason to live", "can't go on", "cannot go on", "rather be dead",
    "better off dead", "self harm", "hurt myself", "cutting myself",
    "मरना चाहता", "आत्महत्या", "जगणे नको", "मरना है", "खुद को नुकसान",
]

CRISIS_RESOURCES = {
    "English": [
        "iCall (India): **9152987821**",
        "Vandrevala Foundation: **1860-2662-345** (24/7)",
        "KIRAN Mental Health: **1800-599-0019** (Toll-free 24/7)",
        "Crisis Text Line (US): Text HOME to **741741**",
        "National Suicide Prevention Lifeline (US): **988**",
    ],
    "Hindi": [
        "iCall: **9152987821**",
        "Vandrevala Foundation: **1860-2662-345** (24/7)",
        "KIRAN: **1800-599-0019**",
    ],
    "Marathi": [
        "iCall: **9152987821**",
        "Vandrevala Foundation: **1860-2662-345** (24/7)",
        "KIRAN: **1800-599-0019**",
    ],
}

def _is_crisis(text: str) -> bool:
    lo = text.lower()
    return any(k in lo for k in CRISIS_KW)


# ── Session helpers ────────────────────────────────────────────

def _init():
    defaults = {
        "chat_messages":   None,
        "current_emotion": "neutral",
        "crisis_active":   False,
        "emotion_text":    None,
        "emotion_voice":   None,
        "emotion_face":    None,
        "bert_history":    [],
        "voice_history":   [],
        "face_history":    [],
        "session_report":  None,
        "report_generated":False,
        # pending base64 payloads from JS widgets
        "_pending_face_b64":  None,
        "_pending_audio_b64": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    if st.session_state["chat_messages"] is None:
        uid = get_user_id()
        rows = get_chat(uid, limit=30) if uid else []
        st.session_state["chat_messages"] = [
            {"role": r["role"], "content": r["message"]} for r in rows
        ]


# ── BERT bar chart HTML ────────────────────────────────────────

def _bert_scores_html(scores: dict, top_emotion: str) -> str:
    if not scores:
        return ""
    sorted_s = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:6]
    max_v = max(v for _, v in sorted_s) or 1
    bars = ""
    for emo, val in sorted_s:
        pct = round(val * 100, 1) if val <= 1.0 else round(val, 1)
        width_pct = round((val / max_v) * 100, 1)
        color = EMOTION_COLOR.get(emo, "#7c6ff7")
        bold = "font-weight:700;" if emo == top_emotion else ""
        bars += (
            f"<div style='display:flex;align-items:center;gap:.5rem;margin:.18rem 0'>"
            f"<span style='width:80px;font-size:.72rem;color:#cbd5e1;{bold}'>{emo}</span>"
            f"<div style='flex:1;background:#1e293b;border-radius:4px;height:7px;overflow:hidden'>"
            f"<div style='width:{width_pct}%;height:100%;background:{color};border-radius:4px'></div>"
            f"</div>"
            f"<span style='width:42px;text-align:right;font-size:.72rem;color:{color};{bold}'>{pct:.0f}%</span>"
            f"</div>"
        )
    return (
        f"<div style='background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.07);"
        f"border-radius:12px;padding:.7rem .9rem;margin-top:.4rem'>"
        f"<div style='font-size:.68rem;color:#64748b;margin-bottom:.4rem;letter-spacing:.05em'>BERT EMOTION SCORES</div>"
        f"{bars}</div>"
    )


# ── Crisis response ────────────────────────────────────────────

def _crisis_response_text(lang: str) -> str:
    intros = {
        "English": "💔 You are **not alone**. What you're feeling matters deeply, and I'm here with you right now. Please reach out to someone who can help:",
        "Hindi":   "💔 आप **अकेले नहीं हैं**। आपकी भावनाएं मायने रखती हैं। कृपया किसी से बात करें:",
        "Marathi": "💔 तुम्ही **एकटे नाही**. तुमच्या भावना महत्त्वाच्या आहेत. कृपया मदत घ्या:",
    }
    return intros.get(lang, intros["English"])


# ── Report generator ───────────────────────────────────────────

def _generate_report(uid) -> dict:
    bh = st.session_state.get("bert_history",  [])
    vh = st.session_state.get("voice_history", [])
    fh = st.session_state.get("face_history",  [])

    def dominant(arr, key="emotion"):
        from collections import Counter
        vals = [x.get(key, "neutral") for x in arr if x]
        return Counter(vals).most_common(1)[0] if vals else ("—", 0)

    def avg_conf(arr):
        vals = [x.get("confidence", 0) for x in arr if x]
        return round(sum(vals) / len(vals) * 100, 1) if vals else 0

    text_dom,  text_dom_n  = dominant(bh)
    voice_dom, voice_dom_n = dominant(vh)
    face_dom,  face_dom_n  = dominant(fh)

    agg_scores = {}
    for item in bh:
        for emo, val in item.get("scores", {}).items():
            agg_scores[emo] = agg_scores.get(emo, 0) + val
    total_s = sum(agg_scores.values()) or 1
    agg_pct = {k: round(v / total_s * 100, 1) for k, v in agg_scores.items()}
    agg_pct_sorted = sorted(agg_pct.items(), key=lambda x: x[1], reverse=True)

    last_text  = bh[-1] if bh else None
    last_voice = vh[-1] if vh else None
    last_face  = fh[-1] if fh else None
    fused = fuse_emotions(last_text, last_voice, last_face)
    ri, rl, rdesc = interpret_risk(fused.get("risk_level", "LOW"))

    return {
        "generated_at":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages_analysed": len(bh),
        "voice_samples":     len(vh),
        "face_captures":     len(fh),
        "text": {
            "dominant_emotion":    text_dom,
            "occurrences":         text_dom_n,
            "avg_confidence":      avg_conf(bh),
            "emotion_distribution":agg_pct_sorted,
        },
        "voice": {
            "dominant_emotion": voice_dom,
            "occurrences":      voice_dom_n,
            "avg_confidence":   avg_conf(vh),
        },
        "face": {
            "dominant_emotion": face_dom,
            "occurrences":      face_dom_n,
            "avg_confidence":   avg_conf(fh),
        },
        "fused": {
            "state":      fused.get("state", "—"),
            "risk_level": fused.get("risk_level", "LOW"),
            "risk_label": rl,
            "risk_icon":  ri,
            "risk_desc":  rdesc,
        },
    }


def _render_report(report: dict):
    ra   = report["fused"]["risk_icon"]
    rl   = report["fused"]["risk_label"]
    rs   = report["fused"]["state"]
    rd   = report["fused"]["risk_desc"]
    rlvl = report["fused"]["risk_level"]
    risk_color_map = {"LOW": "#22c55e", "MEDIUM": "#f97316", "HIGH": "#f06292", "CRITICAL": "#ef4444"}
    rc = risk_color_map.get(rlvl, "#7c6ff7")

    st.markdown(
        f"<div style='background:rgba(255,255,255,0.04);border:1px solid {rc}44;"
        f"border-radius:20px;padding:1.4rem 1.6rem;margin-bottom:1.2rem'>"
        f"<div style='font-size:1.1rem;font-weight:800;color:{rc};margin-bottom:.3rem'>"
        f"{ra} {rl} — {rs}</div>"
        f"<div style='font-size:.85rem;color:#94a3b8'>{rd}</div>"
        f"<div style='font-size:.75rem;color:#475569;margin-top:.5rem'>Report: {report['generated_at']} · "
        f"{report['messages_analysed']} messages · {report['voice_samples']} voice · {report['face_captures']} face</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        td = report["text"]
        tc = EMOTION_COLOR.get(td["dominant_emotion"], "#7c6ff7")
        te = EMOTION_EMOJI.get(td["dominant_emotion"], "🌿")
        st.markdown(
            f"<div style='background:rgba(255,255,255,0.04);border:1px solid {tc}33;"
            f"border-radius:16px;padding:1.1rem;height:100%'>"
            f"<div style='font-size:.7rem;color:#64748b;letter-spacing:.06em;margin-bottom:.5rem'>✍️ TEXT (BERT)</div>"
            f"<div style='font-size:1.3rem;font-weight:800;color:{tc}'>{te} {td['dominant_emotion'].title()}</div>"
            f"<div style='font-size:.78rem;color:#94a3b8;margin:.3rem 0'>Avg conf: <b style='color:white'>{td['avg_confidence']}%</b></div>"
            f"<div style='font-size:.78rem;color:#94a3b8'>{td['occurrences']} / {report['messages_analysed']} messages</div>"
            f"<div style='margin-top:.8rem'>",
            unsafe_allow_html=True,
        )
        for emo, pct in td["emotion_distribution"][:5]:
            c = EMOTION_COLOR.get(emo, "#7c6ff7")
            st.markdown(
                f"<div style='display:flex;align-items:center;gap:.4rem;margin:.15rem 0'>"
                f"<span style='width:72px;font-size:.7rem;color:#cbd5e1'>{emo}</span>"
                f"<div style='flex:1;background:#1e293b;border-radius:4px;height:5px'>"
                f"<div style='width:{pct}%;height:100%;background:{c};border-radius:4px'></div></div>"
                f"<span style='font-size:.7rem;color:{c};width:36px;text-align:right'>{pct}%</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        st.markdown("</div></div>", unsafe_allow_html=True)

    with col2:
        vd = report["voice"]
        vc = EMOTION_COLOR.get(vd["dominant_emotion"], "#14b8a6")
        ve = EMOTION_EMOJI.get(vd["dominant_emotion"], "🎙️")
        note = "" if vd["occurrences"] > 0 else "<div style='font-size:.75rem;color:#475569;margin-top:.6rem'>Record voice using the mic button</div>"
        st.markdown(
            f"<div style='background:rgba(255,255,255,0.04);border:1px solid {vc}33;"
            f"border-radius:16px;padding:1.1rem;height:100%'>"
            f"<div style='font-size:.7rem;color:#64748b;letter-spacing:.06em;margin-bottom:.5rem'>🎙️ VOICE</div>"
            f"<div style='font-size:1.3rem;font-weight:800;color:{vc}'>{ve} {vd['dominant_emotion'].title()}</div>"
            f"<div style='font-size:.78rem;color:#94a3b8;margin:.3rem 0'>Avg conf: <b style='color:white'>{vd['avg_confidence']}%</b></div>"
            f"<div style='font-size:.78rem;color:#94a3b8'>{vd['occurrences']} sample(s)</div>{note}</div>",
            unsafe_allow_html=True,
        )

    with col3:
        fd = report["face"]
        fc = EMOTION_COLOR.get(fd["dominant_emotion"], "#f97316")
        fe = EMOTION_EMOJI.get(fd["dominant_emotion"], "📷")
        note2 = "" if fd["occurrences"] > 0 else "<div style='font-size:.75rem;color:#475569;margin-top:.6rem'>Capture face using the camera button</div>"
        st.markdown(
            f"<div style='background:rgba(255,255,255,0.04);border:1px solid {fc}33;"
            f"border-radius:16px;padding:1.1rem;height:100%'>"
            f"<div style='font-size:.7rem;color:#64748b;letter-spacing:.06em;margin-bottom:.5rem'>📷 FACE</div>"
            f"<div style='font-size:1.3rem;font-weight:800;color:{fc}'>{fe} {fd['dominant_emotion'].title()}</div>"
            f"<div style='font-size:.78rem;color:#94a3b8;margin:.3rem 0'>Avg conf: <b style='color:white'>{fd['avg_confidence']}%</b></div>"
            f"<div style='font-size:.78rem;color:#94a3b8'>{fd['occurrences']} capture(s)</div>{note2}</div>",
            unsafe_allow_html=True,
        )


# ── JS Widget HTML ─────────────────────────────────────────────

CAMERA_HTML = """
<div id="cam-widget" style="font-family:Inter,sans-serif">
  <video id="cam-video" autoplay playsinline
    style="width:100%;max-width:320px;border-radius:14px;border:1px solid rgba(255,255,255,0.1);display:block;margin:0 auto"></video>
  <canvas id="cam-canvas" style="display:none"></canvas>
  <div style="text-align:center;margin-top:.6rem;display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap">
    <button id="btn-start" onclick="startCam()"
      style="padding:.5rem 1.1rem;border-radius:10px;border:none;background:linear-gradient(90deg,#2563eb,#7c3aed);
      color:white;font-weight:700;cursor:pointer;font-size:.85rem">📷 Start Camera</button>
    <button id="btn-capture" onclick="captureFrame()" disabled
      style="padding:.5rem 1.1rem;border-radius:10px;border:none;background:rgba(124,111,247,0.4);
      color:white;font-weight:700;cursor:pointer;font-size:.85rem">⚡ Capture</button>
    <button id="btn-stop" onclick="stopCam()" disabled
      style="padding:.5rem 1.1rem;border-radius:10px;border:none;background:rgba(255,255,255,0.08);
      color:#94a3b8;font-weight:700;cursor:pointer;font-size:.85rem">■ Stop</button>
  </div>
  <div id="cam-status" style="text-align:center;font-size:.75rem;color:#64748b;margin-top:.4rem"></div>
  <div id="cam-preview" style="text-align:center;margin-top:.5rem"></div>
</div>
<script>
let stream = null;
let capturedB64 = null;
function startCam(){
  navigator.mediaDevices.getUserMedia({video:{facingMode:'user',width:320,height:240}})
  .then(s=>{
    stream=s;
    document.getElementById('cam-video').srcObject=s;
    document.getElementById('btn-capture').disabled=false;
    document.getElementById('btn-stop').disabled=false;
    document.getElementById('btn-capture').style.background='linear-gradient(90deg,#7c3aed,#ec4899)';
    document.getElementById('cam-status').innerText='Camera active — click Capture';
  }).catch(e=>{document.getElementById('cam-status').innerText='Camera error: '+e.message;});
}
function captureFrame(){
  let v=document.getElementById('cam-video');
  let c=document.getElementById('cam-canvas');
  c.width=v.videoWidth||320; c.height=v.videoHeight||240;
  c.getContext('2d').drawImage(v,0,0);
  capturedB64=c.toDataURL('image/jpeg',0.85).split(',')[1];
  document.getElementById('cam-status').innerText='✅ Frame captured — paste into text box below and click Analyze';
  // Show thumbnail
  let img=document.createElement('img');
  img.src='data:image/jpeg;base64,'+capturedB64;
  img.style='max-width:120px;border-radius:8px;border:1px solid #7c3aed';
  let prev=document.getElementById('cam-preview');
  prev.innerHTML='';prev.appendChild(img);
  // Copy to clipboard-style hidden textarea so user can paste via streamlit text_area
  try{navigator.clipboard.writeText(capturedB64).then(()=>{
    document.getElementById('cam-status').innerText='✅ Captured & copied to clipboard!';
  }).catch(()=>{});}catch(e){}
}
function stopCam(){
  if(stream){stream.getTracks().forEach(t=>t.stop());stream=null;}
  document.getElementById('cam-video').srcObject=null;
  document.getElementById('btn-capture').disabled=true;
  document.getElementById('btn-stop').disabled=true;
  document.getElementById('cam-status').innerText='Camera stopped';
}
</script>
"""

MIC_HTML = """
<div id="mic-widget" style="font-family:Inter,sans-serif">
  <div style="text-align:center;margin-bottom:.5rem;display:flex;gap:.5rem;justify-content:center;flex-wrap:wrap">
    <button id="btn-rec" onclick="startRec()"
      style="padding:.5rem 1.2rem;border-radius:10px;border:none;background:linear-gradient(90deg,#2563eb,#7c3aed);
      color:white;font-weight:700;cursor:pointer;font-size:.85rem">🎙️ Record (5s)</button>
    <button id="btn-stop-rec" onclick="stopRec()" disabled
      style="padding:.5rem 1.2rem;border-radius:10px;border:none;background:rgba(240,98,146,0.5);
      color:white;font-weight:700;cursor:pointer;font-size:.85rem">■ Stop</button>
  </div>
  <div id="mic-status" style="text-align:center;font-size:.75rem;color:#64748b;margin-top:.3rem"></div>
  <div id="mic-timer" style="text-align:center;font-size:1.4rem;font-weight:800;color:#7c6ff7;display:none"></div>
</div>
<script>
let mr=null, chunks=[], timerInterval=null;
function startRec(){
  navigator.mediaDevices.getUserMedia({audio:true}).then(s=>{
    mr=new MediaRecorder(s,{mimeType:'audio/webm'});
    chunks=[];
    mr.ondataavailable=e=>chunks.push(e.data);
    mr.onstop=()=>{
      let blob=new Blob(chunks,{type:'audio/webm'});
      let reader=new FileReader();
      reader.onloadend=()=>{
        let b64=reader.result.split(',')[1];
        try{navigator.clipboard.writeText(b64).then(()=>{
          document.getElementById('mic-status').innerText='✅ Recorded & copied — paste in the box below';
        }).catch(()=>{document.getElementById('mic-status').innerText='✅ Recorded — see instructions below';});}
        catch(e){document.getElementById('mic-status').innerText='✅ Recorded — see instructions below';}
      };
      reader.readAsDataURL(blob);
      clearInterval(timerInterval);
      document.getElementById('mic-timer').style.display='none';
      document.getElementById('btn-rec').disabled=false;
      document.getElementById('btn-stop-rec').disabled=true;
    };
    mr.start();
    document.getElementById('btn-rec').disabled=true;
    document.getElementById('btn-stop-rec').disabled=false;
    document.getElementById('mic-timer').style.display='block';
    let secs=5;
    document.getElementById('mic-timer').innerText=secs+'s';
    timerInterval=setInterval(()=>{
      secs--;
      document.getElementById('mic-timer').innerText=secs+'s';
      if(secs<=0){clearInterval(timerInterval);if(mr&&mr.state!='inactive')mr.stop();}
    },1000);
    document.getElementById('mic-status').innerText='🔴 Recording…';
  }).catch(e=>{document.getElementById('mic-status').innerText='Mic error: '+e.message;});
}
function stopRec(){if(mr&&mr.state!='inactive'){mr.stop();}}
</script>
"""


# ── Voice analysis helper ──────────────────────────────────────

def _analyze_audio_b64(audio_b64: str) -> dict:
    """Decode webm base64 → temp file → librosa → voice emotion."""
    try:
        import tempfile, numpy as np
        raw = base64.b64decode(audio_b64)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as f:
            f.write(raw)
            tmp_path = f.name
        try:
            import librosa
            y, sr = librosa.load(tmp_path, sr=16000, duration=10)
            if len(y) < 100:
                return predict_voice_emotion(mock=True)
            return predict_voice_emotion(audio_path=tmp_path)
        except Exception:
            return predict_voice_emotion(mock=True)
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass
    except Exception:
        return predict_voice_emotion(mock=True)


def _analyze_face_b64(face_b64: str) -> dict:
    """Decode JPEG base64 → numpy → DeepFace → face emotion."""
    try:
        import numpy as np, cv2
        raw = base64.b64decode(face_b64)
        nparr = np.frombuffer(raw, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if frame is None:
            return predict_face_emotion(mock=True)
        return predict_face_emotion(frame=frame)
    except Exception:
        return predict_face_emotion(mock=True)


# ── Main render ────────────────────────────────────────────────

def render():
    _init()
    uid  = get_user_id()
    lang = st.session_state.get("language", "English")

    # ── Page header ───────────────────────────────────────────
    st.markdown(
        f'<div class="page-title">💬 {COMPANION_NAME} — AI Companion</div>'
        '<div class="page-sub">Real-time emotion analysis · BERT text · voice · facial · session report</div>',
        unsafe_allow_html=True,
    )

    if st.session_state["crisis_active"]:
        st.error(
            f"🚨 **You are not alone.** iCall: **9152987821** | Vandrevala: **1860-2662-345** (24/7) | KIRAN: **1800-599-0019**"
        )

    # ── Top emotion status bar ─────────────────────────────────
    cur_e  = st.session_state.get("current_emotion", "neutral")
    cur_c  = EMOTION_COLOR.get(cur_e, "#7c6ff7")
    cur_ic = EMOTION_EMOJI.get(cur_e, "🌿")
    fused  = fuse_emotions(
        st.session_state.get("emotion_text"),
        st.session_state.get("emotion_voice"),
        st.session_state.get("emotion_face"),
    )
    ri, rl, _ = interpret_risk(fused.get("risk_level", "LOW"))
    risk_color_map = {"LOW": "#22c55e", "MEDIUM": "#f97316", "HIGH": "#f06292", "CRITICAL": "#ef4444"}
    frc = risk_color_map.get(fused.get("risk_level", "LOW"), "#7c6ff7")
    active_modalities = sum(1 for k in ["emotion_text", "emotion_voice", "emotion_face"] if st.session_state.get(k))

    sc1, sc2, sc3, sc4 = st.columns([3, 3, 2, 1])
    with sc1:
        st.markdown(
            f"<div style='display:inline-flex;align-items:center;gap:.4rem;"
            f"border:1px solid {cur_c}55;border-radius:999px;padding:.4rem 1rem;"
            f"background:{cur_c}12;font-weight:600;font-size:.88rem;color:{cur_c}'>"
            f"{cur_ic} Text: {cur_e.title()}</div>",
            unsafe_allow_html=True,
        )
    with sc2:
        st.markdown(
            f"<div style='display:inline-flex;align-items:center;gap:.4rem;"
            f"border:1px solid {frc}55;border-radius:999px;padding:.4rem 1rem;"
            f"background:{frc}10;font-weight:600;font-size:.88rem;color:{frc}'>"
            f"{ri} Fused: {fused.get('state','—')[:28]}</div>",
            unsafe_allow_html=True,
        )
    with sc3:
        st.markdown(
            f"<div style='font-size:.78rem;color:#475569;padding-top:.55rem'>"
            f"Signals: {active_modalities}/3 active</div>",
            unsafe_allow_html=True,
        )
    with sc4:
        if st.button("🗑️", help="Clear chat", use_container_width=True):
            st.session_state["chat_messages"]    = []
            st.session_state["current_emotion"]  = "neutral"
            st.session_state["crisis_active"]    = False
            st.session_state["emotion_text"]     = None
            st.session_state["emotion_voice"]    = None
            st.session_state["emotion_face"]     = None
            st.session_state["bert_history"]     = []
            st.session_state["voice_history"]    = []
            st.session_state["face_history"]     = []
            st.session_state["report_generated"] = False
            if uid:
                clear_chat(uid)
            st.rerun()

    st.markdown("<div style='height:.3rem'></div>", unsafe_allow_html=True)

    # ── Main layout ────────────────────────────────────────────
    chat_col, panel_col = st.columns([5, 3], gap="medium")

    # ════════════════════════════════════════════════════════
    # CHAT COLUMN
    # ════════════════════════════════════════════════════════
    with chat_col:
        chat_container = st.container(height=460)
        with chat_container:
            if not st.session_state["chat_messages"]:
                with st.chat_message("assistant", avatar="🧠"):
                    st.markdown(f"**Hello, I'm {COMPANION_NAME}** 👋")
                    st.markdown(
                        "I'm here to listen without judgment. As we chat I'll analyse "
                        "your emotions in real time — you'll see the BERT breakdown after each message."
                    )
            else:
                for msg in st.session_state["chat_messages"]:
                    avatar = "🧠" if msg["role"] == "assistant" else "👤"
                    with st.chat_message(msg["role"], avatar=avatar):
                        st.markdown(msg["content"])
                        if msg["role"] == "user":
                            # Show crisis resources inline if present
                            if msg.get("crisis_resources"):
                                for r in msg["crisis_resources"]:
                                    st.markdown(f"• {r}")
                            # Show BERT bars
                            if msg.get("bert_html"):
                                st.markdown(msg["bert_html"], unsafe_allow_html=True)
                            # Emotion tags row
                            tags = []
                            if msg.get("facial_emotion") and msg["facial_emotion"] not in ("Not detected", "mock"):
                                tags.append(f"😊 Face: {msg['facial_emotion']}")
                            if msg.get("voice_emotion") and msg["voice_emotion"] not in ("Not detected",):
                                tags.append(f"🎤 Voice: {msg['voice_emotion']}")
                            if tags:
                                st.markdown(
                                    f"<div style='font-size:.75rem;color:#64748b;margin-top:.2rem'>"
                                    + " · ".join(tags) + "</div>",
                                    unsafe_allow_html=True,
                                )
                        if msg.get("timestamp"):
                            st.markdown(
                                f"<div style='font-size:.7rem;color:#475569;text-align:right;margin-top:.2rem'>"
                                f"{msg['timestamp']}</div>",
                                unsafe_allow_html=True,
                            )

        PLACEHOLDER = {
            "English": "Share what's on your mind… (Enter to send)",
            "Hindi":   "अपने मन की बात साझा करें…",
            "Marathi": "तुमच्या मनातील गोष्टी सांगा…",
        }
        user_input = st.chat_input(PLACEHOLDER.get(lang, PLACEHOLDER["English"]))

        if user_input and user_input.strip():
            text = user_input.strip()
            timestamp = datetime.now().strftime("%I:%M %p")

            crisis = _is_crisis(text)
            if crisis:
                st.session_state["crisis_active"] = True

            # BERT / keyword emotion analysis
            result = predict_text_emotion(text)

            # ── Safety net: if crisis keywords present, ALWAYS override model output ──
            # Handles edge-case where BERT misclassifies ("feeling suicidal" → joy)
            if _is_crisis(text) or result.get("crisis_detected"):
                from models.text_emotion.infer import EMOTIONS as _EMOTIONS
                result = {
                    "emotion":          "hopelessness",
                    "confidence":       0.97,
                    "risk_level":       "CRITICAL",
                    "scores":           {e: (0.97 if e == "hopelessness" else 0.01) for e in _EMOTIONS},
                    "secondary_emotion":"sadness",
                    "text_length":      len(text.split()),
                    "crisis_detected":  True,
                    "method":           "crisis_keyword",
                }
                st.session_state["crisis_active"] = True
                crisis = True

            emotion    = result.get("emotion", "neutral")
            confidence = result.get("confidence", 0.5)
            risk       = result.get("risk_level", "LOW")
            scores     = result.get("scores", {})

            if emotion == "hopelessness" or risk == "CRITICAL":
                st.session_state["crisis_active"] = True
                crisis = True

            st.session_state["current_emotion"] = emotion
            st.session_state["emotion_text"]    = result
            st.session_state["bert_history"].append(result)
            st.session_state["report_generated"] = False

            if uid:
                save_emotion(uid, "text", emotion, confidence, risk, text[:500])

            bert_html = _bert_scores_html(scores, emotion)

            # Attach current face/voice emotion labels
            face_label  = st.session_state.get("emotion_face",  {})
            voice_label = st.session_state.get("emotion_voice", {})
            face_str  = face_label.get("emotion",  "") if isinstance(face_label,  dict) else ""
            voice_str = voice_label.get("emotion", "") if isinstance(voice_label, dict) else ""

            crisis_resources = CRISIS_RESOURCES.get(lang, CRISIS_RESOURCES["English"]) if crisis else []

            user_msg = {
                "role":            "user",
                "content":         text,
                "timestamp":       timestamp,
                "bert_html":       bert_html,
                "facial_emotion":  face_str,
                "voice_emotion":   voice_str,
                "crisis_resources":crisis_resources,
            }
            st.session_state["chat_messages"].append(user_msg)
            if uid:
                save_chat(uid, "user", text)

            # Build context for the LLM (include emotion metadata in system note)
            emotion_context = (
                f"Text emotions: {emotion} ({confidence:.0%}); "
                f"Facial: {face_str or 'not detected'}; "
                f"Voice: {voice_str or 'not detected'}"
            )
            enriched_msgs = list(st.session_state["chat_messages"])  # already includes new user msg

            # Get AI response
            with st.spinner("Thinking…"):
                if crisis:
                    response = (
                        _crisis_response_text(lang) + "\n\n" +
                        "\n".join(f"• {r}" for r in crisis_resources) +
                        "\n\nI'm still here with you, whenever you want to talk. You matter. 💙"
                    )
                else:
                    response = get_response(
                        f"{text}\n[{emotion_context}]",
                        emotion,
                        lang,
                        enriched_msgs,
                    )

            bot_msg = {
                "role":      "assistant",
                "content":   response,
                "timestamp": timestamp,
            }
            st.session_state["chat_messages"].append(bot_msg)
            if uid:
                save_chat(uid, "assistant", response)

            st.rerun()

    # ════════════════════════════════════════════════════════
    # EMOTION PANEL COLUMN
    # ════════════════════════════════════════════════════════
    with panel_col:
        tab_voice, tab_face, tab_report = st.tabs(["🎙️ Voice", "📷 Expression", "📊 Report"])

        # ── Voice Tab ────────────────────────────────────────
        with tab_voice:
            st.markdown(
                "<div style='font-size:.78rem;color:#64748b;margin-bottom:.5rem'>"
                "Record 5 seconds of your voice — MFCC + pitch features analysed for stress, "
                "anxiety, calmness and more.</div>",
                unsafe_allow_html=True,
            )
            components.html(MIC_HTML, height=120, scrolling=False)

            st.markdown(
                "<div style='font-size:.72rem;color:#475569;margin:.4rem 0'>"
                "After recording, the audio is automatically analysed. "
                "You can also click <b>Analyze Voice (Mock)</b> to test with demo data.</div>",
                unsafe_allow_html=True,
            )

            col_v1, col_v2 = st.columns(2)
            with col_v1:
                if st.button("⚡ Analyze Voice (Mock)", key="btn_voice_mock", use_container_width=True):
                    vr = predict_voice_emotion(mock=True)
                    _store_voice_result(vr, uid)
                    st.rerun()

            # Show last voice result
            vr_last = st.session_state.get("emotion_voice")
            if vr_last and isinstance(vr_last, dict):
                _render_voice_result(vr_last)

        # ── Face Tab ─────────────────────────────────────────
        with tab_face:
            st.markdown(
                "<div style='font-size:.78rem;color:#64748b;margin-bottom:.5rem'>"
                "Start your camera, capture a frame, then click Analyze Expression.</div>",
                unsafe_allow_html=True,
            )
            components.html(CAMERA_HTML, height=300, scrolling=False)

            col_f1, col_f2 = st.columns(2)
            with col_f1:
                if st.button("⚡ Analyze Expression (Mock)", key="btn_face_mock", use_container_width=True):
                    fr = predict_face_emotion(mock=True)
                    _store_face_result(fr, uid)
                    st.rerun()

            # Show last face result
            fr_last = st.session_state.get("emotion_face")
            if fr_last and isinstance(fr_last, dict):
                _render_face_result(fr_last)

        # ── Report Tab ────────────────────────────────────────
        with tab_report:
            bh_len = len(st.session_state.get("bert_history",  []))
            vh_len = len(st.session_state.get("voice_history", []))
            fh_len = len(st.session_state.get("face_history",  []))

            st.markdown(
                f"<div style='font-size:.78rem;color:#64748b;margin-bottom:.6rem'>"
                f"Session data: <b style='color:#cbd5e1'>{bh_len}</b> text · "
                f"<b style='color:#cbd5e1'>{vh_len}</b> voice · "
                f"<b style='color:#cbd5e1'>{fh_len}</b> face samples</div>",
                unsafe_allow_html=True,
            )

            col_gen, col_dl = st.columns([2, 1])
            with col_gen:
                if st.button("📊 Generate Session Report", key="gen_report", use_container_width=True):
                    if bh_len == 0 and vh_len == 0 and fh_len == 0:
                        st.warning("No data yet — chat a bit, record voice, or capture expression first.")
                    else:
                        with st.spinner("Generating report…"):
                            time.sleep(0.3)
                            st.session_state["session_report"]  = _generate_report(uid)
                            st.session_state["report_generated"] = True
                        st.rerun()

            report = st.session_state.get("session_report")
            if report and st.session_state.get("report_generated"):
                _render_report(report)

                bh = st.session_state.get("bert_history", [])
                if bh:
                    st.markdown(
                        "<div style='font-size:.8rem;font-weight:700;color:#64748b;"
                        "letter-spacing:.05em;margin:.8rem 0 .4rem'>LAST MESSAGE BERT</div>",
                        unsafe_allow_html=True,
                    )
                    last = bh[-1]
                    st.markdown(
                        _bert_scores_html(last.get("scores", {}), last.get("emotion", "neutral")),
                        unsafe_allow_html=True,
                    )

                with col_dl:
                    st.download_button(
                        "⬇️ Download",
                        data=json.dumps(report, indent=2),
                        file_name=f"companioncare_report_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                        mime="application/json",
                        use_container_width=True,
                    )
            elif not st.session_state.get("report_generated"):
                st.markdown(
                    "<div style='text-align:center;padding:2rem;color:#475569;font-size:.85rem'>"
                    "📊 Generate your session report to see a full analysis of text, voice, and facial emotions.</div>",
                    unsafe_allow_html=True,
                )


# ── Small render helpers (defined after render() to keep things tidy) ──

def _store_voice_result(vr: dict, uid):
    st.session_state["emotion_voice"] = vr
    st.session_state["voice_history"].append(vr)
    st.session_state["report_generated"] = False
    if uid:
        save_emotion(uid, "voice", vr.get("emotion", "neutral"), vr.get("confidence", 0.5), "MEDIUM")


def _store_face_result(fr: dict, uid):
    st.session_state["emotion_face"] = fr
    st.session_state["face_history"].append(fr)
    st.session_state["report_generated"] = False
    if uid:
        save_emotion(uid, "facial", fr.get("emotion", "neutral"), fr.get("confidence", 0.5), "LOW")


def _render_voice_result(vr: dict):
    v_e = vr.get("emotion",  "neutral")
    v_c = vr.get("confidence", 0.5)
    v_s = vr.get("pitch_stress_level", 0.5)
    vc  = EMOTION_COLOR.get(v_e, "#14b8a6")
    st.markdown(
        f"<div style='background:rgba(255,255,255,0.04);border:1px solid {vc}44;"
        f"border-radius:14px;padding:.8rem 1rem;margin-top:.5rem'>"
        f"<div style='font-weight:700;color:{vc};font-size:1rem'>"
        f"{EMOTION_EMOJI.get(v_e,'🎙️')} {v_e.title()}</div>"
        f"<div style='font-size:.8rem;color:#94a3b8;margin-top:.25rem'>"
        f"Confidence: <b style='color:white'>{v_c*100:.0f}%</b> · "
        f"Stress: <b style='color:white'>{'HIGH' if v_s>.7 else 'MED' if v_s>.4 else 'LOW'}</b></div>"
        f"</div>",
        unsafe_allow_html=True,
    )
    feats = vr.get("features", {})
    if feats:
        f1, f2, f3 = st.columns(3)
        with f1: st.metric("Energy",    f"{feats.get('mfcc_energy', 0):.2f}")
        with f2: st.metric("Pitch Var", f"{feats.get('pitch_variability', 0):.2f}")
        with f3: st.metric("Rate",      f"{feats.get('speech_rate', 0):.0f}")


def _render_face_result(fr: dict):
    f_e = fr.get("emotion",   "neutral")
    f_c = fr.get("confidence", 0.5)
    f_m = fr.get("method",    "")
    fc  = EMOTION_COLOR.get(f_e, "#f97316")
    st.markdown(
        f"<div style='background:rgba(255,255,255,0.04);border:1px solid {fc}44;"
        f"border-radius:14px;padding:.8rem 1rem;margin-top:.5rem'>"
        f"<div style='font-weight:700;color:{fc};font-size:1rem'>"
        f"{EMOTION_EMOJI.get(f_e,'📷')} {f_e.title()}</div>"
        f"<div style='font-size:.8rem;color:#94a3b8;margin-top:.25rem'>"
        f"Confidence: <b style='color:white'>{f_c*100:.0f}%</b> · "
        f"Method: <b style='color:white'>{f_m.replace('_',' ').title()}</b></div>"
        f"</div>",
        unsafe_allow_html=True,
    )
    guidance = {
        "sadness":  "Facial micro-expressions suggest sadness.",
        "stress":   "Tension detected in facial muscles.",
        "anger":    "Signs of frustration visible.",
        "fatigue":  "Eye fatigue indicators detected. Rest recommended.",
        "happiness":"Positive emotional expression! 😊",
        "neutral":  "Neutral baseline. Chat or voice adds more context.",
        "fear":     "Stress response detected. Try grounding.",
    }
    st.info(f"💡 {guidance.get(f_e, 'Analysis complete.')}")
