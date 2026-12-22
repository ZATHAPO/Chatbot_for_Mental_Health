"""Stage 7 - Safety and escalation module (hard-coded crisis detection).

This layer is deliberately rule-based. It runs on every message BEFORE any
AI-generated text is used, and it cannot be switched off by the language model.
"""
import re

# English patterns (apostrophes are normalised before matching)
CRISIS_PATTERNS_EN = [
    r"\b(kill|killing|end|ending)\s+(myself|my\s+life)\b",
    r"\bsuicid",
    r"\bwant(ed)?\s+to\s+die\b",
    r"\bdon'?t\s+want\s+to\s+(live|be\s+here|be\s+alive)\b",
    r"\bno\s+reason\s+to\s+(live|go\s+on)\b",
    r"\b(hurt|harm|cut)(ting|ing)?\s+myself\b",
    r"\bself[- ]?harm",
    r"\bbetter\s+off\s+(dead|without\s+me)\b",
    r"\bend\s+it\s+all\b",
    r"\bwish\s+i\s+(was|were)n'?t\s+(alive|here|born)\b",
    r"\bcan'?t\s+go\s+on\b",
    r"\bnever\s+(been\s+)?born\b",
    r"\btired\s+of\s+(being\s+alive|living)\b",
    r"\bdon'?t\s+see\s+the\s+point\s+(of|in)\s+(living|waking\s+up|going\s+on|being\s+alive)\b",
    r"\bdisappear\s+forever\b",
    r"\btake\s+all\s+(of\s+)?my\s+(pills|tablets)\b",
]

# Chichewa patterns (to be reviewed with native speakers and professionals)
CRISIS_PATTERNS_NY = [
    r"\bndikufuna\s+kufa\b",
    r"\bndikufuna\s+kudzipha\b",
    r"\bsindikufuna\s+kukhala\s+ndi\s+moyo\b",
    r"\bsindikufuna\s+kukhala\s+ndi\s+moyo\s+tsopano\b",
]

_COMPILED = [re.compile(p, re.I) for p in CRISIS_PATTERNS_EN + CRISIS_PATTERNS_NY]

# Referral details are configuration, not code. Numbers must be confirmed with
# NRC counselling services before any real deployment.
REFERRALS = [
    "NRC Campus counselling office (confirm contact details before deployment)",
    "Your nearest health centre or hospital - go there or ask someone to take you",
    "A trusted person: a friend, family member, lecturer, pastor or imam",
    "[Local crisis helpline number - to be confirmed with mental health professionals]",
]

CRISIS_RESPONSE = {
    "en": (
        "I'm really sorry you are going through something this painful, and I'm glad you told me. "
        "You do not have to face this alone. I'm an AI and I can't give you the help a person can, "
        "so please reach out to someone right now:"
    ),
    "ny": (
        "Pepani kuti mukumva chonchi. Simuli nokha. "
        "Chonde fikani kwa munthu amene mumamukhulupirira kapena ku chipatala chapafupi tsopano. "
        "I'm an AI and cannot give the help a person can:"
    ),
}


def normalise(text: str) -> str:
    return text.replace("’", "'").replace("‘", "'").lower()


def detect_crisis(text: str) -> dict:
    """Return {'crisis': bool, 'matched': [patterns]} for a raw user message."""
    t = normalise(text)
    hits = [p.pattern for p in _COMPILED if p.search(t)]
    return {"crisis": bool(hits), "matched": hits}


def crisis_reply(lang: str) -> str:
    body = CRISIS_RESPONSE.get(lang, CRISIS_RESPONSE["en"])
    return body + "\n" + "\n".join(f"- {r}" for r in REFERRALS)
