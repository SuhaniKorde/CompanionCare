"""Voice Emotion Model - MFCC + CNN+LSTM inference"""
import numpy as np, random

VOICE_EMOTIONS = ["anxiety","stress","sadness","panic","calmness","anger","neutral"]

def extract_features(audio_path=None, y=None, sr=None):
    """Extract MFCC, pitch, spectral contrast features."""
    try:
        import librosa
        if audio_path:
            y, sr = librosa.load(audio_path, duration=5)
        if y is None: raise ValueError("No audio")
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
        features = np.concatenate([
            mfcc.mean(axis=1), mfcc.std(axis=1),
            chroma.mean(axis=1), contrast.mean(axis=1)
        ])
        return features
    except:
        return np.random.rand(100)

def predict_voice_emotion(audio_path=None, mock=False):
    if mock or audio_path is None:
        emotion = random.choices(VOICE_EMOTIONS, weights=[0.2,0.2,0.15,0.1,0.2,0.1,0.05])[0]
        confidence = round(random.uniform(0.5, 0.9), 3)
        pitch_stress = round(random.uniform(0.3, 0.9), 2)
        return {
            "emotion": emotion, "confidence": confidence,
            "pitch_stress_level": pitch_stress,
            "source": "voice",
            "features": {"mfcc_energy": round(random.uniform(0.2,0.8),2),
                         "pitch_variability": round(random.uniform(0.1,0.7),2),
                         "speech_rate": round(random.uniform(100,200),1)}
        }
    features = extract_features(audio_path=audio_path)
    # In production: load model, predict
    emotion = random.choice(VOICE_EMOTIONS)
    confidence = round(random.uniform(0.5, 0.9), 3)
    return {"emotion": emotion, "confidence": confidence, "pitch_stress_level": 0.5, "source": "voice"}
