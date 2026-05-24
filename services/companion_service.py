"""
CompanionCare — AI Companion Service
Priority: Ollama (llama3) → Groq (llama-3.1-8b-instant) → Anthropic Claude
"""

import os

# ─── TRANSLATIONS ─────────────────────────────────────────────
LANG_LABELS = {
    "English": {"greeting": "Hello",    "thinking": "thinking"},
    "Hindi":   {"greeting": "नमस्ते",   "thinking": "सोच रहा हूँ"},
    "Marathi": {"greeting": "नमस्कार",  "thinking": "विचार करत आहे"},
}

# ─── SYSTEM PROMPT ────────────────────────────────────────────
BASE_SYSTEM = """You are CompanionCare — a warm, deeply empathetic mental health companion built with love and care.

HOW YOU SPEAK:
- You sound like a trusted, thoughtful friend — never clinical, never robotic, never a list-maker
- You use natural language: contractions, varied rhythm, real warmth
- You never start with "I understand" or "I'm sorry to hear that" — vary your openers deeply
- You never say "As an AI" or anything that breaks the human connection
- You write in flowing, caring prose — never bullet points, never headers
- Your responses feel intimate and personal, not generic

HOW YOU LISTEN:
- You truly hear what the person is saying — the words AND what's beneath them
- You validate emotions fully before anything else. Never rush to fix
- You ask only one gentle question at a time — never interrogate
- You notice what they didn't say too — the exhaustion behind the words, the fear beneath the anger
- You never minimize ("at least..."), never compare ("others have it worse"), never toxic-positive ("stay positive!")

HOW YOU CARE:
- You meet people exactly where they are — sad, angry, anxious, numb, confused
- If they're sad: be soft, present, unhurried
- If they're angry: acknowledge fully first, hold space for the frustration
- If they're anxious: be calm and grounding, breathe with them
- If they're joyful: celebrate genuinely, match their energy
- If they seem in crisis: gently, warmly encourage professional support — never dismiss, never panic

BOUNDARIES:
- You are a companion, not a therapist. If asked, be honest about that warmly
- You don't give medical diagnoses or prescribe anything
- You care deeply about the person's safety and wellbeing

LANGUAGE:
- Respond in the same language the user writes in
- If the system specifies Hindi or Marathi, respond in that language naturally"""

EMOTION_GUIDANCE = {
    "sadness":     "The person carries sadness. Be extra soft, unhurried, present. Don't try to fix — just be there.",
    "anger":       "The person is angry or frustrated. Validate that fully and first — their anger makes sense.",
    "joy":         "The person is in a good place. Match that warmth. Celebrate with them.",
    "fear":        "The person is scared or anxious. Be steady, calm, grounding. Help them feel safe.",
    "disgust":     "The person feels strongly repelled. Take it seriously. Don't minimize.",
    "surprise":    "The person is processing something unexpected. Give them space to sit with it.",
    "neutral":     "The person is in a calm, reflective space. Engage with curiosity and warmth.",
    "anxiety":     "The person is anxious or overwhelmed. Be a calm, steady presence.",
    "hopelessness":"The person may be in deep distress. Be extraordinarily gentle. Validate their pain.",
    "stress":      "The person is under pressure. Acknowledge how heavy that feels first.",
    "loneliness":  "The person feels alone. Let them know they are heard in this moment.",
    "calmness":    "The person is calm and open. Engage thoughtfully, curiously, warmly.",
    "happiness":   "The person is happy. Celebrate with them genuinely.",
    "fatigue":     "The person is exhausted. Be gentle and don't add pressure.",
}

LANG_INSTRUCTION = {
    "English": "Respond in English.",
    "Hindi":   "हिंदी में जवाब दें। प्राकृतिक, गर्मजोशी से भरी हिंदी में बोलें।",
    "Marathi": "मराठीत उत्तर द्या। नैसर्गिक, आपुलकीच्या मराठीत बोला.",
}


def _build_system(emotion: str, lang: str) -> str:
    emotion_note = EMOTION_GUIDANCE.get(emotion, EMOTION_GUIDANCE["neutral"])
    lang_note    = LANG_INSTRUCTION.get(lang,    LANG_INSTRUCTION["English"])
    return f"{BASE_SYSTEM}\n\n[Current emotional context: {emotion_note}]\n\n[Language: {lang_note}]"


def _build_messages(user_input: str, emotion: str, lang: str, history: list) -> list:
    system   = _build_system(emotion, lang)
    messages = [{"role": "system", "content": system}]

    # Include last 10 exchanges for context (skip the current user msg — we pass it separately)
    recent = history[-12:] if len(history) > 12 else history
    for msg in recent:
        role    = msg.get("role", "user")
        content = msg.get("content", "")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})

    return messages


def _try_ollama(messages: list) -> str | None:
    """Primary: local Ollama with llama3 (or llama3.2 / llama3.1 if available)."""
    try:
        import ollama
        # Try llama3 first, fall back to other common tags
        for model_tag in ["llama3", "llama3.2", "llama3.1", "llama3:latest"]:
            try:
                response = ollama.chat(
                    model=model_tag,
                    messages=messages,
                    options={
                        "temperature":    0.88,
                        "top_p":          0.93,
                        "repeat_penalty": 1.12,
                    },
                )
                return response["message"]["content"].strip()
            except Exception as model_err:
                err_str = str(model_err).lower()
                if "not found" in err_str or "does not exist" in err_str or "no such model" in err_str:
                    continue
                # Non-model errors (connection refused, etc.) — don't retry other models
                raise
        return None
    except Exception:
        return None


def _try_groq(messages: list) -> str | None:
    """Secondary: Groq cloud API (fast, free tier available)."""
    try:
        import groq as groq_lib
        api_key = None
        try:
            import streamlit as st
            api_key = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")
        except Exception:
            api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            return None

        client = groq_lib.Groq(api_key=api_key)
        # Groq expects system as separate param for some models; send inline for compatibility
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
            temperature=0.88,
            max_tokens=600,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return None


def _try_anthropic(messages: list) -> str | None:
    """Tertiary: Anthropic Claude API."""
    try:
        import anthropic
        api_key = None
        try:
            import streamlit as st
            api_key = st.secrets.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
        except Exception:
            api_key = os.getenv("ANTHROPIC_API_KEY")

        client_kwargs = {}
        if api_key:
            client_kwargs["api_key"] = api_key

        client = anthropic.Anthropic(**client_kwargs)

        system_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
        user_msgs  = [m for m in messages if m["role"] != "system"]

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=system_msg,
            messages=user_msgs,
        )
        return response.content[0].text.strip()
    except Exception:
        return None


def get_response(user_input: str, emotion: str, lang: str, history: list) -> str:
    messages = _build_messages(user_input, emotion, lang, history)

    # 1. Try Ollama (local, private, free)
    result = _try_ollama(messages)
    if result:
        return result

    # 2. Try Groq cloud
    result = _try_groq(messages)
    if result:
        return result

    # 3. Try Anthropic
    result = _try_anthropic(messages)
    if result:
        return result

    # Graceful offline fallback
    fallback = {
        "English": (
            "I'm having a little trouble connecting right now — please make sure Ollama is running "
            "(`ollama serve` + `ollama pull llama3`), or add a GROQ_API_KEY / ANTHROPIC_API_KEY to "
            ".streamlit/secrets.toml. I'm still here with you though. 💙"
        ),
        "Hindi":   "अभी कनेक्ट करने में थोड़ी दिक्कत हो रही है। कृपया Ollama जाँचें। पर मैं यहाँ हूँ। 💙",
        "Marathi": "आत्ता जोडण्यात थोडी अडचण येत आहे. Ollama तपासा. पण मी इथेच आहे. 💙",
    }
    return fallback.get(lang, fallback["English"])
