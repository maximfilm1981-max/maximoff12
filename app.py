import os, base64, json, subprocess
from pathlib import Path
import requests
from flask import Flask, jsonify, send_file

app=Flask(__name__)
ROOT=Path(__file__).parent
OUT=ROOT/"output"; OUT.mkdir(exist_ok=True)
VOICE_ID="gwXisbEPOUS8jbMAqhdJ"

@app.get("/")
def home():
    return """<h2>Told Softly Factory v0.2</h2>
    <p>EP03 Let It Be — 90 sec test</p>
    <p><a href='/generate'>GENERATE NARRATION</a></p>"""

@app.get("/health")
def health(): return {"status":"ok"}

@app.get("/generate")
def generate():
    key=os.environ.get("ELEVENLABS_API_KEY")
    if not key: return jsonify(error="ELEVENLABS_API_KEY is not configured"),500
    text=(ROOT/"input"/"narration_source.txt").read_text(encoding="utf-8")
    url=f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps"
    r=requests.post(url,params={"output_format":"mp3_44100_192"},
        headers={"xi-api-key":key,"Content-Type":"application/json"},
        json={"text":text,"model_id":"eleven_multilingual_v2"},timeout=180)
    if not r.ok: return jsonify(error=r.text,status=r.status_code),r.status_code
    d=r.json()
    (OUT/"narration.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
    (OUT/"alignment.json").write_text(json.dumps({
        "alignment":d.get("alignment"),
        "normalized_alignment":d.get("normalized_alignment")
    },ensure_ascii=False,indent=2),encoding="utf-8")
    return send_file(OUT/"narration.mp3",as_attachment=True,download_name="EP03_narration_test.mp3")
