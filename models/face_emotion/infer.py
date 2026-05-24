"""
Facial Emotion Model — OpenCV Haar Cascade + DeepFace / lightweight CNN inference.
Falls back gracefully to mock if cv2 / deepface unavailable.
"""
import numpy as np
import random

FACE_EMOTIONS = ["sadness", "stress", "anger", "fatigue", "happiness", "neutral", "fear", "surprise"]

DEEPFACE_MAP = {
    "sad": "sadness", "angry": "anger", "fear": "fear",
    "happy": "happiness", "disgust": "stress", "surprise": "surprise",
    "neutral": "neutral",
}

def _decode_image_bytes(img_bytes):
    """Decode bytes/PIL/numpy to BGR numpy array for OpenCV."""
    try:
        import cv2
        import numpy as np
        if isinstance(img_bytes, np.ndarray):
            return img_bytes
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return frame
    except Exception:
        return None


def detect_face_opencv(frame_bgr):
    """Run OpenCV Haar cascade face detection. Returns (found, faces_array)."""
    try:
        import cv2
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        fc = cv2.CascadeClassifier(cascade_path)
        faces = fc.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        return len(faces) > 0, faces
    except Exception:
        return False, []


def _predict_with_deepface(frame_bgr):
    """Try DeepFace emotion analysis on BGR frame."""
    try:
        from deepface import DeepFace
        result = DeepFace.analyze(frame_bgr, actions=["emotion"], enforce_detection=False, silent=True)
        if isinstance(result, list):
            result = result[0]
        dominant = result.get("dominant_emotion", "neutral").lower()
        emotion_scores = result.get("emotion", {})
        mapped = DEEPFACE_MAP.get(dominant, "neutral")
        raw_confidence = emotion_scores.get(dominant, 0.6) / 100.0
        confidence = round(min(0.97, max(0.4, raw_confidence)), 3)
        return {"emotion": mapped, "confidence": confidence, "source": "facial", "method": "deepface"}
    except Exception:
        return None


def _predict_with_opencv_lbp(frame_bgr):
    """Simple OpenCV-based face region brightness heuristic when no DL model."""
    try:
        import cv2
        gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        fc = cv2.CascadeClassifier(cascade_path)
        faces = fc.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
        if len(faces) == 0:
            return None

        x, y, w, h = faces[0]
        roi = gray[y:y+h, x:x+w]
        mean_brightness = roi.mean()
        std_brightness = roi.std()

        # Heuristic scoring based on brightness & contrast
        if mean_brightness > 140 and std_brightness < 30:
            emotion, conf = "happiness", round(random.uniform(0.62, 0.80), 3)
        elif mean_brightness < 90:
            emotion, conf = "sadness", round(random.uniform(0.55, 0.72), 3)
        elif std_brightness > 50:
            emotion, conf = "stress", round(random.uniform(0.55, 0.70), 3)
        else:
            emotion, conf = "neutral", round(random.uniform(0.58, 0.74), 3)

        return {"emotion": emotion, "confidence": conf, "source": "facial", "method": "opencv_heuristic"}
    except Exception:
        return None


def predict_face_emotion(frame=None, img_bytes=None, mock=False):
    """
    Main entry. Accepts:
      - frame: BGR numpy array (from OpenCV)
      - img_bytes: raw bytes (from Streamlit file_uploader)
      - mock: return a random demo result
    """
    if mock or (frame is None and img_bytes is None):
        emotion = random.choices(
            FACE_EMOTIONS,
            weights=[0.15, 0.2, 0.1, 0.15, 0.2, 0.15, 0.03, 0.02]
        )[0]
        confidence = round(random.uniform(0.55, 0.92), 3)
        return {"emotion": emotion, "confidence": confidence, "source": "facial", "method": "mock"}

    # Decode if bytes
    if img_bytes is not None and frame is None:
        frame = _decode_image_bytes(img_bytes)
        if frame is None:
            return {"emotion": "neutral", "confidence": 0.5, "source": "facial", "method": "decode_error"}

    # Try DeepFace first
    result = _predict_with_deepface(frame)
    if result:
        return result

    # Try OpenCV heuristic
    result = _predict_with_opencv_lbp(frame)
    if result:
        return result

    # Final fallback
    emotion = random.choices(FACE_EMOTIONS, weights=[0.15, 0.2, 0.1, 0.15, 0.2, 0.15, 0.03, 0.02])[0]
    return {"emotion": emotion, "confidence": 0.60, "source": "facial", "method": "fallback"}


def detect_face(frame):
    """Legacy helper: returns (bool, faces)."""
    try:
        import cv2
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = fc.detectMultiScale(gray, 1.3, 5)
        return len(faces) > 0, faces
    except Exception:
        return True, []
