import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, jsonify
from pathlib import Path
from datetime import datetime
from openai import OpenAI

app = Flask(__name__)

load_dotenv()
RECORDINGS_DIR = Path.home() / "Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings"
TRANSCRIPTS_DIR = Path("transcripts")
TRANSCRIPTS_DIR.mkdir(exist_ok=True)

@app.route("/setup", methods=["GET", "POST"])
def setup():
    return render_template("setup.html")

@app.route("/", methods=["GET"])
def index():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return redirect(url_for("setup"))

    files = []
    for file in RECORDINGS_DIR.glob("*.m4a"):
        try:
            created_at = datetime.fromtimestamp(file.stat().st_birthtime)
        except AttributeError:
            created_at = datetime.fromtimestamp(file.stat().st_mtime)
        files.append((file.name, created_at))

    # Sort descending by date (most recent first)
    files.sort(key=lambda x: x[1], reverse=True)

    # Format date for display
    files = [(name, dt.strftime("%Y-%m-%d %H:%M:%S")) for name, dt in files]

    existing_transcripts = {}
    for file in files:
        transcript_path = TRANSCRIPTS_DIR / f"{file[0]}.txt"
        if transcript_path.exists():
            with open(transcript_path) as f:
                existing_transcripts[file[0]] = f.read()

    return render_template("index.html", files=files, transcripts={}, existing_transcripts=existing_transcripts)

@app.route("/audio/<path:filename>")
def serve_audio(filename):
    return send_from_directory(RECORDINGS_DIR, filename)

@app.route("/transcribe", methods=["POST"])
def transcribe():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return jsonify({"error": "Missing API key"}), 400

    client = OpenAI(api_key=api_key)
    selected_files = request.json.get("selected_files", [])
    transcripts = {}

    for filename in selected_files:
        filepath = RECORDINGS_DIR / filename
        try:
            with open(filepath, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            # Save the transcript
            transcript_path = TRANSCRIPTS_DIR / f"{filename}.txt"
            with open(transcript_path, "w") as f:
                f.write(transcript.text)

            transcripts[filename] = transcript.text
        except Exception as e:
            transcripts[filename] = f"Error: {e}"

    return jsonify(transcripts)

if __name__ == "__main__":
    app.run(debug=True)
