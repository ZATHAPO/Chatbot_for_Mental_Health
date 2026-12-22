"""Stage 6 - Response generator.

Uses the Claude API when ANTHROPIC_API_KEY is set; otherwise falls back to
scripted, evidence-based replies so the system still works offline.
"""
import os

SYSTEM_PROMPT = (
    "You are Thandizo, a warm, calm, non-judgemental mental wellbeing companion for students and young adults "
    "in Malawi. You are an AI, not a therapist: never diagnose, never give medical instructions, and encourage "
    "professional help when appropriate. Reply in the user's language (English or Chichewa). Keep replies short "
    "(3-5 sentences), validate feelings first, then offer one simple coping idea."
)

SCRIPTED = {
    "greeting": "Hello, I'm Thandizo. I'm here to listen. How are you feeling today?",
    "mood_check": "Thank you for sharing. On a scale of 1 to 10, how would you rate your mood right now? "
                  "What is one thing that has been weighing on you today?",
    "stress_management": (
        "That sounds really heavy, and it makes sense that you feel this way. Let's try one thing together - "
        "box breathing: breathe in for 4 counts, hold for 4, breathe out for 4, hold for 4. Repeat 4 times. "
        "If you like, we can also try a grounding exercise afterwards."
    ),
    "mood_reflection": (
        "I'm sorry you are feeling low. You don't have to carry it alone. Would you like to tell me what has "
        "been on your mind? Sometimes naming one small thing that went okay today can help too."
    ),
    "psychoeducation": (
        "I'm glad to hear that. Checking in with yourself regularly is a healthy habit. Did you know that "
        "sleep has a big effect on mood? Would you like a short tip on building a calm bedtime routine?"
    ),
    "closing": "You're welcome. Take care of yourself, and come back any time you need to talk.",
}

NY_ACK = {
    "stress_management": "Pepani kuti mukumva chonchi. ",
    "mood_reflection": "Pepani kuti mukumva chisoni. ",
    "greeting": "Moni! ",
    "closing": "Zikomo kwambiri. ",
}


def MODE() -> str:
    return "claude-api" if os.environ.get("ANTHROPIC_API_KEY") else "scripted-offline"


def _llm(text: str, lang: str) -> str:
    import anthropic  # imported lazily so the offline mode needs no API key
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=os.environ.get("THANDIZO_MODEL", "claude-sonnet-5-5"),
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
    )
    return msg.content[0].text


def generate_response(text: str, module: str, lang: str, emotion: str) -> str:
    if MODE() == "claude-api":
        try:
            return _llm(text, lang)
        except Exception:
            pass  # any API failure -> scripted fallback, so the user is never left without a reply
    base = SCRIPTED.get(module, SCRIPTED["mood_check"])
    return (NY_ACK.get(module, "") if lang == "ny" else "") + base
