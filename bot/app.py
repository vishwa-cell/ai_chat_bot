import streamlit as st
import os
import csv
import speech_recognition as sr
import pyttsx3

from utils.emotion_detector import analyze_emotion, high_risk
from utils.emergency import notify_trusted_contacts
from ollama import chat

# =========================
# Folder & File Setup
# =========================
if not os.path.exists("data"):
    os.makedirs("data")

MOOD_LOG_FILE = "data/mood_log.csv"

if not os.path.exists(MOOD_LOG_FILE):
    with open(MOOD_LOG_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["User Input", "Detected Emotion", "AI Response"])

# =========================
# Streamlit Page Setup
# =========================
st.set_page_config(page_title="AI Mental Health Chatbot", page_icon="💬")
st.title("💬 AI Mental Health Chatbot")
st.markdown(
    "Talk freely. The AI responds normally or supportively based on your emotional state. "
    "Critical situations trigger real-world support."
)

# =========================
# Sidebar – Features
# =========================
st.sidebar.title("⚙️ Features")

voice_mode = st.sidebar.checkbox("🎙️ Voice Chat (Experimental)")
device_connect = st.sidebar.checkbox("📱 Connect Wearable Device (Future)")

st.sidebar.markdown("### 🚨 Safety System")
st.sidebar.info(
    "• Panic attack detection\n"
    "• Severe anxiety monitoring\n"
    "• Self-harm risk analysis\n\n"
    "👥 **Trusted Contact Alerts**\n"
    "• Automatic notification\n"
    "• Human intervention ensured\n\n"
    "⚠️ Triggered only in critical conditions"
)

if device_connect:
    st.sidebar.info(
        "Future Scope:\n"
        "• Heart-rate based anxiety detection\n"
        "• BP monitoring\n"
        "• Smartwatch integration"
    )

# =========================
# Session History
# =========================
if "history" not in st.session_state:
    st.session_state.history = []

# =========================
# Ollama Chat Function
# =========================
def ask_ollama(prompt):
    try:
        response = chat(
            model="gemma3:1b",  # low memory model
            messages=[{"role": "user", "content": prompt}]
        )
        return response["message"]["content"]
    except Exception as e:
        return f"⚠️ Error: {e}"

# =========================
# Voice Utilities
# =========================
def voice_to_text():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎙️ Listening...")
        audio = r.listen(source)
    try:
        return r.recognize_google(audio)
    except:
        st.warning("Could not understand audio")
        return ""

def text_to_voice(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

# =========================
# Helpers
# =========================
def log_mood(user_input, emotion, response):
    with open(MOOD_LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([user_input, emotion, response])

def is_greeting(text):
    greetings = ["hi", "hello", "hey", "good morning", "good evening"]
    return any(word in text.lower() for word in greetings)

# =========================
# User Input
# =========================
user_input = st.text_input("You:", "")

# =========================
# Send Button Logic
# =========================
if st.button("Send") and user_input:

    # 🚨 Critical Condition Detected
    if high_risk(user_input):
        notify_trusted_contacts()

        ai_response = (
            "🚨 **Critical Alert Triggered**\n\n"
            "I’m really concerned about your safety.\n"
            "Your trusted contacts have been notified so someone can reach you.\n\n"
            "Please seek immediate professional help:\n"
            "📞 **India Mental Health Helpline (Kiran): 9152987821**"
        )

        emotion = "high-risk"
        log_mood(user_input, emotion, ai_response)

    # 🧠 Normal / Emotional Conversation
    else:
        emotion = analyze_emotion(user_input)

        if is_greeting(user_input):
            prompt = f"""
You are a friendly and cheerful AI assistant.
User message: "{user_input}"

Reply casually and positively.
Do NOT mention mental health unless asked.
"""
        else:
            prompt = f"""
You are a compassionate mental health support chatbot.
User emotion: {emotion}
User message: "{user_input}"

Respond calmly and empathetically.
Give ONE simple coping suggestion only if helpful.
If emotion is anxiety or depression, gently suggest professional support.
Do not overreact.
"""

        ai_response = ask_ollama(prompt)
        log_mood(user_input, emotion, ai_response)

    st.session_state.history.append(("You", user_input))
    st.session_state.history.append(("AI", ai_response))

# =========================
# Voice Mode
# =========================
if voice_mode:
    if st.button("🎙️ Speak"):
        spoken_text = voice_to_text()
        if spoken_text:
            st.session_state.history.append(("You", spoken_text))
            ai_response = ask_ollama(spoken_text)
            st.session_state.history.append(("AI", ai_response))
            text_to_voice(ai_response)

# =========================
# Display Chat History
# =========================
for sender, message in st.session_state.history:
    if sender == "You":
        st.markdown(
            f"<p style='color:blue;'><b>You:</b> {message}</p>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"<p style='color:green;'><b>AI:</b> {message}</p>",
            unsafe_allow_html=True
        )
