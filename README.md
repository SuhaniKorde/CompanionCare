# 🧠 CompanionCare v4

A warm, empathetic AI mental health companion with real-time multimodal emotion analysis.

## Features
- 💬 **AI Chat** — powered by Ollama (local) → Groq → Anthropic (fallbacks)
- 🧠 **BERT emotion analysis** on every message (text → emotion scores inline)
- 📷 **Facial emotion** via browser camera → OpenCV + DeepFace
- 🎙️ **Voice emotion** via browser microphone → MFCC + librosa
- 🔀 **Multimodal fusion** — combined text + voice + face risk assessment
- 🚨 **Crisis detection** — multi-language keywords (EN/HI/MR), immediate helpline resources
- 📊 **Session report** — downloadable JSON with full emotion breakdown
- 📓 Journal, Dashboard, Analytics, Questionnaire, Recommendations

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start Ollama (primary AI backend — local & private)
ollama serve
ollama pull llama3        # or: llama3.2 / llama3.1

# 3. (Optional) Add cloud API keys for fallback
#    Edit .streamlit/secrets.toml

# 4. Run
streamlit run app.py
```

## AI Backend Priority
1. **Ollama** (local llama3) — no API key needed, fully private
2. **Groq** (cloud) — add `GROQ_API_KEY` in secrets.toml
3. **Anthropic Claude** — add `ANTHROPIC_API_KEY` in secrets.toml

If all three fail, a friendly offline message is shown.
