"""Multimodal Emotion Fusion Engine"""

FUSION_STATES = {
    ("sadness","anxiety","neutral"): ("Moderate Emotional Distress with Suppression", "HIGH"),
    ("anxiety","stress","stress"): ("Acute Anxiety and Burnout", "HIGH"),
    ("hopelessness","sadness","sadness"): ("Severe Depressive Episode Risk", "CRITICAL"),
    ("calmness","calmness","happiness"): ("Positive Emotional State", "LOW"),
    ("anger","stress","anger"): ("Emotional Overload - Anger Spike", "HIGH"),
    ("loneliness","sadness","neutral"): ("Social Withdrawal Pattern", "MEDIUM"),
    ("neutral","neutral","neutral"): ("Baseline Emotional State", "LOW"),
}

RISK_WEIGHTS = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}

def fuse_emotions(text_result=None, voice_result=None, face_result=None):
    active = [r for r in [text_result, voice_result, face_result] if r]
    if not active:
        return {"state": "No Data", "risk_level": "UNKNOWN", "confidence": 0.0, "components": {}}
    
    emotions = tuple(r.get("emotion","neutral") for r in active)
    confidences = [r.get("confidence", 0.5) for r in active]
    avg_conf = round(sum(confidences)/len(confidences), 3)
    
    # Check fusion state map
    key = tuple(e for e in emotions)
    if key in FUSION_STATES:
        state, risk = FUSION_STATES[key]
    else:
        # Weighted majority vote
        emotion_scores = {}
        for r in active:
            e = r.get("emotion","neutral")
            c = r.get("confidence",0.5)
            emotion_scores[e] = emotion_scores.get(e,0) + c
        dominant = max(emotion_scores, key=emotion_scores.get)
        
        risk_map = {
            "hopelessness":"CRITICAL","sadness":"HIGH","anxiety":"HIGH",
            "panic":"HIGH","stress":"MEDIUM","anger":"MEDIUM",
            "loneliness":"MEDIUM","fatigue":"MEDIUM","calmness":"LOW","neutral":"LOW","happiness":"LOW"
        }
        risk = risk_map.get(dominant,"LOW")
        state_map = {
            "sadness":"Emotional Sadness Detected","anxiety":"Anxiety Response Active",
            "stress":"Stress Pattern Identified","hopelessness":"High-Risk Hopelessness Signal",
            "calmness":"Calm and Regulated","anger":"Anger Spike Detected",
            "loneliness":"Loneliness and Isolation Detected","neutral":"Neutral Baseline",
            "panic":"Panic Indicators Present","fatigue":"Emotional Fatigue Detected",
            "happiness":"Positive Emotional State"
        }
        state = state_map.get(dominant, f"{dominant.title()} Detected")
    
    components = {}
    if text_result: components["text"] = {"emotion": text_result.get("emotion"), "confidence": text_result.get("confidence")}
    if voice_result: components["voice"] = {"emotion": voice_result.get("emotion"), "confidence": voice_result.get("confidence")}
    if face_result: components["face"] = {"emotion": face_result.get("emotion"), "confidence": face_result.get("confidence")}
    
    return {
        "state": state,
        "risk_level": risk,
        "confidence": avg_conf,
        "components": components,
        "risk_score": RISK_WEIGHTS.get(risk,1)
    }

def interpret_risk(risk_level):
    intepretations = {
        "LOW": ("🟢","Low Risk","Emotional state appears stable. Keep maintaining healthy habits."),
        "MEDIUM": ("🟡","Moderate Risk","Some emotional strain detected. Consider self-care practices."),
        "HIGH": ("🔴","High Risk","Significant distress signals. Grounding exercises recommended."),
        "CRITICAL": ("🚨","Critical Risk","Severe distress. Please reach out to a professional or crisis line immediately."),
    }
    return intepretations.get(risk_level, ("⚪","Unknown","Insufficient data for assessment."))
