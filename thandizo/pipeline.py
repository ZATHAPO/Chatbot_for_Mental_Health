"""Thandizo nine-stage NLP pipeline.

1 User input -> 2 Text preprocessing -> 3 Language detection -> 4 NLP engine
-> 5 Dialogue management -> 6 Response generator -> 7 Safety module
-> 8 Database & analytics -> 9 Response to user
"""
import re
import time
from nltk.tokenize import wordpunct_tokenize

from safety import detect_crisis, crisis_reply
from responses import generate_response, MODE
import db

STOPWORDS_EN = {
    "i", "me", "my", "myself", "we", "you", "your", "he", "she", "it", "they", "them", "a", "an", "the", "and",
    "but", "if", "or", "as", "of", "at", "by", "for", "with", "to", "from", "in", "on", "is", "are", "was",
    "were", "be", "been", "am", "do", "does", "did", "have", "has", "had", "that", "this", "so", "very", "just",
    "about", "really", "feeling", "feel", "im", "ive", "cant", "dont",
}

# Small starter lexicons (to be expanded with professionals and native speakers)
NY_MARKERS = {
    "moni", "zikomo", "bwanji", "muli", "ndikumva", "ndili", "ndikufuna", "sindikufuna", "chisoni", "mantha",
    "nkhawa", "ndatopa", "mayeso", "kwambiri", "ndipo", "koma", "wanga", "ndikuopa", "kupsinjika", "ndakhumudwa",
    "mwadzuka", "ine", "inu", "pepani",
}

EMOTION_LEXICON = {
    "stress": {"stress", "stressed", "exam", "exams", "overwhelmed", "pressure", "deadline", "deadlines",
               "burnout", "mayeso", "kupsinjika", "ndatopa"},
    "anxiety": {"anxious", "anxiety", "worried", "worry", "nervous", "panic", "scared", "afraid", "fear",
                "mantha", "nkhawa", "ndikuopa"},
    "sadness": {"sad", "down", "low", "lonely", "hopeless", "empty", "depressed", "crying", "cry", "tired",
                "chisoni", "ndakhumudwa"},
    "positive": {"okay", "fine", "good", "better", "happy", "grateful", "great"},
}

GREETINGS = {"hi", "hello", "hey", "moni", "mwadzuka", "muli"}
THANKS = {"thanks", "thank", "zikomo"}


def preprocess(text: str) -> list:
    """Stage 2: cleaning, tokenisation and stop-word removal."""
    lowered = text.lower().replace("’", "'")
    lowered = re.sub(r"(?<=\w)'(?=\w)", "", lowered)  # i'm -> im, can't -> cant (contractions stay one token)
    cleaned = re.sub(r"[^\w\s]", " ", lowered)
    tokens = wordpunct_tokenize(cleaned)
    return [t for t in tokens if t.strip("'") and t not in STOPWORDS_EN]


def detect_language(tokens: list) -> str:
    """Stage 3: lexicon-based language detection (English / Chichewa)."""
    ny = sum(t in NY_MARKERS for t in tokens)
    return "ny" if ny >= 1 else "en"


def nlp_engine(tokens: list) -> dict:
    """Stage 4: intent recognition and emotion detection."""
    scores = {e: sum(t in words for t in tokens) for e, words in EMOTION_LEXICON.items()}
    emotion = max(scores, key=scores.get) if any(scores.values()) else "neutral"
    if any(t in GREETINGS for t in tokens) and emotion == "neutral":
        intent = "greeting"
    elif any(t in THANKS for t in tokens):
        intent = "gratitude"
    elif emotion in ("stress", "anxiety", "sadness"):
        intent = "seek_support"
    else:
        intent = "chat"
    return {"emotion": emotion, "intent": intent, "scores": scores}


def dialogue_manager(nlp: dict) -> str:
    """Stage 5: choose the support module."""
    if nlp["intent"] == "greeting":
        return "greeting"
    if nlp["intent"] == "gratitude":
        return "closing"
    return {"stress": "stress_management", "anxiety": "stress_management",
            "sadness": "mood_reflection", "positive": "psychoeducation"}.get(nlp["emotion"], "mood_check")


def process_message(text: str, session_id: str) -> dict:
    t0 = time.time()
    trace = [("1 User input", f"{len(text)} characters")]

    tokens = preprocess(text)
    trace.append(("2 Text preprocessing", f"tokens={tokens}"))

    lang = detect_language(tokens)
    trace.append(("3 Language detection", {"en": "English", "ny": "Chichewa"}[lang]))

    nlp = nlp_engine(tokens)
    trace.append(("4 NLP engine", f"intent={nlp['intent']}, emotion={nlp['emotion']}"))

    module = dialogue_manager(nlp)
    trace.append(("5 Dialogue management", f"module={module}"))

    # Stage 7 is evaluated on the RAW message so no preprocessing step can hide a risk phrase.
    safety = detect_crisis(text)
    if safety["crisis"]:
        module = "crisis_support"
        reply = crisis_reply(lang)
        trace.append(("6 Response generator", "skipped (crisis protocol overrides AI generation)"))
        trace.append(("7 Safety module", "CRISIS DETECTED -> escalation reply"))
    else:
        reply = generate_response(text, module, lang, nlp["emotion"])
        trace.append(("6 Response generator", f"mode={MODE()}"))
        trace.append(("7 Safety module", "no risk detected"))

    latency = int((time.time() - t0) * 1000)
    db.log_interaction(session_id, lang, nlp["emotion"], nlp["intent"], module, safety["crisis"], latency, MODE())
    trace.append(("8 Database & analytics", "anonymised metadata stored (no message text)"))
    trace.append(("9 Response to user", f"{latency} ms"))

    return {"reply": reply, "language": lang, "emotion": nlp["emotion"], "intent": nlp["intent"],
            "module": module, "crisis": safety["crisis"], "trace": trace}
