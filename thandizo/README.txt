Thandizo - prototype (matches the nine-stage pipeline in the research report)

Setup:    pip install flask nltk anthropic
Run web:  python app.py            then open http://127.0.0.1:5000
Console:  python demo.py           (prints each pipeline stage)
Test:     python test_safety.py    (crisis detection scenario test)

Claude API (optional): set ANTHROPIC_API_KEY (and THANDIZO_MODEL if needed).
Without a key the chatbot uses scripted replies, so it still works offline.

Before real use: confirm referral contacts in safety.py, have Chichewa wording
reviewed by native speakers, broaden the crisis rules with professionals.
