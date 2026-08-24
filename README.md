# Told Softly Factory v0.3
Flat-layout Render test.

Render settings:
- Runtime: Python
- Build command: pip install -r requirements.txt
- Start command: gunicorn app:app --bind 0.0.0.0:$PORT --timeout 240
- Secret env var: ELEVENLABS_API_KEY
