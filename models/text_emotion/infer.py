"""
Text Emotion Model — BERT-based inference with keyword fallback
Uses HuggingFace transformers (bhadresh-savani/bert-base-uncased-emotion) for BERT emotion.
Falls back to keyword matching if transformers unavailable.
"""
import random
import re
from collections import Counter

EMOTIONS = ["sadness", "anxiety", "stress", "loneliness", "anger", "hopelessness", "calmness", "neutral", "joy", "fear", "surprise"]

BERT_LABEL_MAP = {
    "sadness": "sadness",
    "joy": "joy",
    "love": "calmness",
    "anger": "anger",
    "fear": "anxiety",
    "surprise": "neutral",
    "neutral": "neutral",
    # go_emotions labels
    "admiration": "joy", "amusement": "joy", "approval": "calmness",
    "caring": "calmness", "confusion": "anxiety", "curiosity": "neutral",
    "desire": "neutral", "disappointment": "sadness", "disapproval": "anger",
    "disgust": "anger", "embarrassment": "anxiety", "excitement": "joy",
    "gratitude": "calmness", "grief": "sadness", "nervousness": "anxiety",
    "optimism": "calmness", "pride": "joy", "realization": "neutral",
    "relief": "calmness", "remorse": "sadness",
}

KEYWORD_MAP = {
    "hopelessness": [
        "hopeless", "pointless", "worthless", "give up", "no future", "meaningless",
        "can't go on", "cannot go on", "no way out", "want to die", "wanna die",
        "suicid", "kill myself", "end my life", "rather be dead", "better off dead",
        "self harm", "hurt myself", "cutting myself", "don't want to live",
        "मरना चाहता", "मरना है", "जीना नहीं", "आत्महत्या", "खुद को नुकसान",
        "जगणे नको", "स्वतःला दुखवणे",
    ],
    "sadness": [
        "sad", "crying", "alone", "empty", "miss", "lost", "grief", "tears",
        "broken", "pain", "hurt", "heartbroken", "devastated", "depressed", "down",
        "दुखी", "उदास", "रडणे", "दर्द",
    ],
    "anxiety": [
        "anxious", "worried", "nervous", "panic", "overwhelm", "fear", "dread",
        "tense", "racing", "terrified", "scared", "afraid", "uneasy", "restless",
        "चिंता", "घबराहट", "डर", "काळजी",
    ],
    "stress": [
        "stressed", "pressure", "deadline", "exhausted", "burnout", "overload",
        "too much", "tired", "busy", "overwhelmed", "swamped", "drained",
        "तनाव", "थका", "दबाव", "थकणे",
    ],
    "loneliness": [
        "lonely", "isolated", "no one", "nobody", "disconnected", "abandoned",
        "invisible", "friendless", "excluded", "rejected",
        "अकेला", "एकटा", "एकाकी",
    ],
    "anger": [
        "angry", "furious", "hate", "rage", "frustrated", "irritated", "annoyed",
        "mad", "unfair", "livid", "outraged", "bitter", "resentful",
        "गुस्सा", "क्रोध", "राग",
    ],
    "calmness": [
        "calm", "peaceful", "relaxed", "okay", "fine", "grateful", "happy",
        "content", "good", "serene", "balanced", "centered", "at ease",
        "शांत", "ठीक", "खुश",
    ],
}

RISK_MAP = {
    "hopelessness": "CRITICAL", "anxiety": "HIGH", "fear": "HIGH",
    "sadness": "MEDIUM", "stress": "MEDIUM", "anger": "MEDIUM",
    "loneliness": "MEDIUM", "calmness": "LOW", "joy": "LOW",
    "neutral": "LOW", "surprise": "LOW",
}

CRISIS_PHRASES = [
    # English — suicidal ideation
    "suicid",       # matches suicidal, suicide, suiciding
    "kill myself", "kill my self",
    "want to die", "wanna die", "wants to die",
    "end my life", "end it all",
    "better off dead", "rather be dead",
    "no reason to live", "don't want to live", "dont want to live",
    "not worth living", "life isn't worth",
    "hurt myself", "hurting myself",
    "self harm", "self-harm", "selfharm",
    "cutting myself", "cut myself",
    "can't go on", "cannot go on", "cant go on",
    "give up on life", "tired of living",
    # Hindi
    "आत्महत्या", "मरना चाहता", "मरना है", "खुद को नुकसान",
    "जीना नहीं", "मर जाना",
    # Marathi
    "जगणे नको", "स्वतःला दुखवणे", "मरायचे आहे",
]


def _crisis_check_raw(text: str) -> bool:
    """Check both raw text and lowercased text for crisis phrases — more robust than preprocessed only."""
    lo = text.lower().strip()
    # Also strip common punctuation for matching
    import re as _re
    stripped = _re.sub(r"[^\w\s\u0900-\u097F\u0A00-\u0A7F]", " ", lo)
    for phrase in CRISIS_PHRASES:
        if phrase in lo or phrase in stripped:
            return True
    return False

# Try to load BERT model once at module level
_bert_pipeline = None
_bert_loaded = False

def _load_bert():
    global _bert_pipeline, _bert_loaded
    if _bert_loaded:
        return _bert_pipeline
    _bert_loaded = True
    try:
        from transformers import pipeline
        _bert_pipeline = pipeline(
            "text-classification",
            model="bhadresh-savani/bert-base-uncased-emotion",
            top_k=None,
            device=-1,  # CPU
        )
        return _bert_pipeline
    except Exception:
        try:
            from transformers import pipeline
            _bert_pipeline = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                top_k=None,
                device=-1,
            )
            return _bert_pipeline
        except Exception:
            _bert_pipeline = None
            return None


def _keyword_predict(text_clean: str, words: list) -> dict:
    scores = {e: 0 for e in EMOTIONS}
    for word in words:
        for emotion, keywords in KEYWORD_MAP.items():
            if any(kw in word or word in kw for kw in keywords):
                scores[emotion] += 1
    for emotion, keywords in KEYWORD_MAP.items():
        for kw in keywords:
            if " " in kw and kw in text_clean:
                scores[emotion] += 2

    if max(scores.values()) == 0:
        total = len(words)
        if total < 5:
            scores["neutral"] = 2
        elif any(w in text_clean for w in ["?", "why", "what", "क्यों", "का"]):
            scores["anxiety"] = 1
        else:
            scores["neutral"] = 1

    top_emotion = max(scores, key=scores.get)
    raw_score = scores[top_emotion]
    confidence = min(0.90, 0.5 + raw_score * 0.1 + random.uniform(-0.02, 0.02))
    return {"emotion": top_emotion, "confidence": round(confidence, 3), "scores": scores, "method": "keyword"}


def preprocess_text(text):
    text = text.strip()
    cleaned = re.sub(r"[^\w\s'\u0900-\u097F\u0A00-\u0A7F]", " ", text.lower())
    return cleaned


def _crisis_result(text_length: int) -> dict:
    """Standardised crisis result — float scores so bar chart renders correctly."""
    return {
        "emotion": "hopelessness",
        "confidence": 0.97,
        "risk_level": "CRITICAL",
        # floats 0.0-1.0 so _bert_scores_html normalises properly
        "scores": {e: (0.97 if e == "hopelessness" else 0.01) for e in EMOTIONS},
        "secondary_emotion": "sadness",
        "text_length": text_length,
        "crisis_detected": True,
        "method": "crisis_keyword",
    }


def predict_text_emotion(text: str) -> dict:
    text_clean = preprocess_text(text)
    words = text_clean.split()

    # ── Crisis override — runs BEFORE BERT, checked on raw + preprocessed text ──
    # This ensures a misclassifying BERT model can NEVER override a crisis signal.
    if _crisis_check_raw(text) or _crisis_check_raw(text_clean):
        return _crisis_result(len(words))

    # Try BERT first
    bert = _load_bert()
    if bert and len(text.strip()) >= 3:
        try:
            raw = bert(text[:512])
            # raw is list of list of dicts: [[{label, score}, ...]]
            preds = raw[0] if isinstance(raw[0], list) else raw
            scores_raw = {p["label"].lower(): p["score"] for p in preds}

            # Map BERT labels → our emotion labels
            mapped = {}
            for blabel, score in scores_raw.items():
                our_label = BERT_LABEL_MAP.get(blabel, "neutral")
                mapped[our_label] = mapped.get(our_label, 0) + score

            top_emotion = max(mapped, key=mapped.get)
            confidence = round(min(0.97, mapped[top_emotion]), 3)
            secondary = sorted(mapped, key=mapped.get, reverse=True)[1] if len(mapped) > 1 else "neutral"
            risk = RISK_MAP.get(top_emotion, "LOW")

            return {
                "emotion": top_emotion,
                "confidence": confidence,
                "risk_level": risk,
                "scores": mapped,
                "secondary_emotion": secondary,
                "text_length": len(words),
                "crisis_detected": False,
                "method": "bert",
            }
        except Exception:
            pass

    # Keyword fallback
    kw = _keyword_predict(text_clean, words)
    top_emotion = kw["emotion"]
    risk = RISK_MAP.get(top_emotion, "LOW")
    secondary_scores = {k: v for k, v in kw["scores"].items() if k != top_emotion}
    secondary = max(secondary_scores, key=secondary_scores.get) if secondary_scores else "neutral"

    return {
        "emotion": top_emotion,
        "confidence": kw["confidence"],
        "risk_level": risk,
        "scores": kw["scores"],
        "secondary_emotion": secondary,
        "text_length": len(words),
        "crisis_detected": False,
        "method": "keyword",
    }


def analyze_patterns(text_history: list) -> dict:
    if not text_history:
        return {}
    emotions = [predict_text_emotion(t)["emotion"] for t in text_history if t]
    counter = Counter(emotions)
    dominant = counter.most_common(1)[0][0] if counter else "neutral"
    trend = "stable"
    if len(emotions) >= 3:
        recent = emotions[-3:]
        if all(e in ("sadness", "hopelessness", "anxiety") for e in recent):
            trend = "declining"
        elif all(e in ("calmness", "neutral", "joy") for e in recent):
            trend = "improving"
    return {"dominant": dominant, "trend": trend, "distribution": dict(counter)}
