import os, base64, json
from pathlib import Path
import requests
from flask import Flask, jsonify, send_file

app = Flask(__name__)
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

VOICE_ID = "gwXisbEPOUS8jbMAqhdJ"
MODEL_ID = "eleven_multilingual_v2"

@app.get("/")
def home():
    return """
    <html><body style="font-family:Arial;max-width:700px;margin:50px auto">
    <h1>Told Softly Factory v0.3</h1>
    <p>EP03 — Let It Be / 90-second pipeline test</p>
    <p><a href="/health">Health check</a></p>
    <p><a href="/generate"><b>GENERATE NARRATION</b></a></p>
    </body></html>
    """

@app.get("/health")
def health():
    return jsonify(status="ok", voice_id=VOICE_ID, model=MODEL_ID)

@app.get("/generate")
def generate():
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        return jsonify(error="ELEVENLABS_API_KEY is not configured in Render"), 500

    source = ROOT / "narration_source.txt"
    if not source.exists():
        return jsonify(error="narration_source.txt not found in repository root"), 500
    text = source.read_text(encoding="utf-8").strip()

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
    r = requests.post(
        url,
        params={"output_format": "mp3_44100_192"},
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        json={"text": text, "model_id": MODEL_ID},
        timeout=180
    )
    if not r.ok:
        return jsonify(provider="ElevenLabs", status=r.status_code, error=r.text), r.status_code

    data = r.json()
    audio = base64.b64decode(data["audio_base64"])
    mp3 = OUT / "EP03_narration_test.mp3"
    mp3.write_bytes(audio)

    (OUT / "alignment.json").write_text(
        json.dumps({
            "alignment": data.get("alignment"),
            "normalized_alignment": data.get("normalized_alignment")
        }, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    return send_file(mp3, as_attachment=True, download_name="EP03_narration_test.mp3")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
