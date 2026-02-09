# utils/emotion_detector.py

def analyze_emotion(text):
    """
    Detects basic emotion: stress, anxiety, depression, or neutral
    """
    stress_words = ["tired", "pressure", "overwhelmed", "stressed"]
    anxiety_words = ["worried", "nervous", "fear", "panic", "anxious"]
    depression_words = ["sad", "hopeless", "worthless", "alone", "depressed"]

    text = text.lower()

    if any(w in text for w in depression_words):
        return "depression"
    elif any(w in text for w in anxiety_words):
        return "anxiety"
    elif any(w in text for w in stress_words):
        return "stress"
    else:
        return "neutral"

def high_risk(text):
    """
    Detects high-risk messages (suicidal thoughts)
    """
    danger_words = ["suicide", "kill myself", "end my life", "die"]
    return any(w in text.lower() for w in danger_words)
