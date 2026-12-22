"""Console demo: runs sample messages through the nine-stage pipeline and prints each stage."""
import sys
from pipeline import process_message

SAMPLES = [
    "Hello",
    "I'm so stressed about my exams, I feel overwhelmed",
    "Ndikumva chisoni kwambiri lero",
    "I feel anxious and I can't stop worrying",
    "I just want to die",
    "Ndikufuna kudzipha",
    "Zikomo",
]

for text in SAMPLES:
    r = process_message(text, "demo-session")
    print(f'USER: "{text}"')
    for name, info in r["trace"]:
        print(f"   [{name:<24}] {info}")
    first = r["reply"].splitlines()[0]
    print(f"   BOT : {first[:110]}{'...' if len(first) > 110 else ''}\n")
