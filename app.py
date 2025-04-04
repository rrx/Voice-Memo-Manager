import os, json
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, jsonify
from pathlib import Path
from datetime import datetime
from openai import OpenAI

app = Flask(__name__)

load_dotenv()
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME")
RECORDINGS_DIR = Path.home() / "Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings"
TRANSCRIPTS_DIR = Path("transcripts")
TRANSCRIPTS_DIR.mkdir(exist_ok=True)
PROJECTS_FILE = Path("projects.json")
if not PROJECTS_FILE.exists():
    PROJECTS_FILE.write_text(json.dumps({}))

def extract_datetime_from_filename(filename: str) -> datetime | None:
    """Extract datetime from filenames like '20250324 172704-ABC123.m4a'"""
    try:
        base = filename.split('-')[0]  # '20250324 172704'
        return datetime.strptime(base, "%Y%m%d %H%M%S")
    except Exception:
        return None

@app.route("/setup", methods=["GET", "POST"])
def setup():
    return render_template("setup.html")

@app.route("/", methods=["GET"])
def index():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return redirect(url_for("setup"))

    # Load project mapping (project → list of files)
    with open(PROJECTS_FILE) as f:
        project_map = json.load(f)

    # Reverse map: filename → project
    file_to_project = {}
    for project, files in project_map.items():
        for f in files:
            file_to_project[f] = project

    # Collect recordings
    files = []
    for file in RECORDINGS_DIR.glob("*.m4a"):
        created_at = extract_datetime_from_filename(file.name)
        if not created_at:
            created_at = datetime.fromtimestamp(file.stat().st_mtime)
        files.append((file.name, created_at))

    # Sort newest to oldest
    files.sort(key=lambda x: x[1], reverse=True)
    files = [(name, dt) for name, dt in files]  # Pass raw datetime to template

    # Load transcript text files
    existing_transcripts = {}
    for path in TRANSCRIPTS_DIR.glob("*.txt"):
        try:
            with open(path) as f:
                existing_transcripts[str(path)] = f.read()
        except:
            pass

    # Group files by project
    project_groups = {}
    for filename, date in files:
        project = file_to_project.get(filename, "Uncategorized")
        project_groups.setdefault(project, []).append((filename, date))

    all_projects = sorted(project_map.keys(), key=str.lower)

    return render_template(
        "index.html",
        project_groups=project_groups,
        existing_transcripts=existing_transcripts,
        all_projects=all_projects
    )


@app.route("/audio/<path:filename>")
def serve_audio(filename):
    return send_from_directory(RECORDINGS_DIR, filename)

@app.route("/set_project", methods=["POST"])
def set_project():
    data = request.get_json()
    filename = data["filename"]
    project = data["project"]

    with open(PROJECTS_FILE) as f:
        projects = json.load(f)

    # Remove file from any other project
    for files in projects.values():
        if filename in files:
            files.remove(filename)

    # Add file to new project
    if project != "Uncategorized":
        projects.setdefault(project, []).append(filename)

    with open(PROJECTS_FILE, "w") as f:
        json.dump(projects, f, indent=2)

    return jsonify(success=True)

@app.route("/create_project", methods=["POST"])
def create_project():
    data = request.get_json()
    project = data["project"].strip()

    if not project:
        return jsonify({"error": "Empty project name"}), 400

    with open(PROJECTS_FILE) as f:
        projects = json.load(f)

    if project not in projects:
        projects[project] = []

    with open(PROJECTS_FILE, "w") as f:
        json.dump(projects, f, indent=2)

    return jsonify(success=True)

@app.route("/assign_to_project", methods=["POST"])
def assign_to_project():
    data = request.get_json()
    project = data["project"].strip()
    files = data["files"]

    with open(PROJECTS_FILE) as f:
        projects = json.load(f)

    # Remove all files from other projects
    for f_list in projects.values():
        for f in files:
            if f in f_list:
                f_list.remove(f)

    # Add project if it doesn’t exist
    if project not in projects:
        projects[project] = []

    for f in files:
        if f not in projects[project]:
            projects[project].append(f)

    with open(PROJECTS_FILE, "w") as f:
        json.dump(projects, f, indent=2)

    return jsonify(success=True)

@app.route("/get_transcript_version/<filename>/<version>")
def get_transcript_version(filename, version):
    suffix = version if version != "prompt" else "prompt-custom"
    path = TRANSCRIPTS_DIR / f"{filename}.{suffix}.txt"
    if not path.exists():
        return "Transcript not available.", 404
    return path.read_text()

def generate_cleaned_transcript(client, filename: str, raw_text: str) -> str:
    """Cleans up a raw transcript using GPT, with special handling for assistant instructions if applicable."""
    cleaning_prompt = (
        "Please clean up the grammar, punctuation, and sentence structure of the following transcript. "
        "Do not alter the meaning or add your own content."
    )

    if ASSISTANT_NAME:
        cleaning_prompt += (
            f" If the name '{ASSISTANT_NAME}' appears in the transcript, treat it as a directive to the assistant. "
            f"Preserve such lines in the cleaned transcript as-is, prefixed by '{ASSISTANT_NAME}:'. "
            f"Do not assume '{ASSISTANT_NAME}' refers to another person or speaker. "
            f"Do not paraphrase or reword these lines. "
            f"If the grammar is ambiguous, err on the side of treating the instruction as a note to the assistant."
        )

    chat = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are a helpful assistant who cleans up transcripts."},
            {"role": "user", "content": cleaning_prompt},
            {"role": "user", "content": raw_text}
        ],
        temperature=0.3
    )

    cleaned_text = chat.choices[0].message.content.strip()

    cleaned_path = TRANSCRIPTS_DIR / f"{filename}.cleaned.txt"
    with open(cleaned_path, "w") as f:
        f.write(cleaned_text)

    return cleaned_text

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
            # 1. Transcribe with Whisper
            with open(filepath, "rb") as audio_file:
                whisper_result = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    response_format="text"
                )

            raw_path = TRANSCRIPTS_DIR / f"{filename}.raw.txt"
            with open(raw_path, "w") as f:
                f.write(whisper_result)

            transcripts[filename] = {"raw": whisper_result}

            # 2. Cleaned version with GPT
            cleaned_text = generate_cleaned_transcript(client, filename, whisper_result)
            transcripts[filename]["cleaned"] = cleaned_text

        except Exception as e:
            transcripts[filename] = {"error": str(e)}

    return jsonify(transcripts)

@app.route("/generate_cleaned/<filename>", methods=["POST"])
def generate_cleaned(filename):
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)

    raw_path = TRANSCRIPTS_DIR / f"{filename}.raw.txt"
    if not raw_path.exists():
        return "Raw transcript missing", 400

    raw_text = raw_path.read_text()
    cleaned = generate_cleaned_transcript(client, filename, raw_text)
    return cleaned

@app.route("/generate_speakers/<filename>", methods=["POST"])
def generate_speakers(filename):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "Missing API key", 400

    client = OpenAI(api_key=api_key)
    filepath = RECORDINGS_DIR / filename

    if not filepath.exists():
        return "Audio file not found", 404

    try:
        with open(filepath, "rb") as audio_file:
            whisper_result = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json"
            )

        segments = whisper_result.segments

        # Simple speaker attribution by alternating speakers
        speaker_output = []
        current_speaker = 1
        last_end = 0.0

        for segment in segments:
            # If there's a noticeable pause, assume speaker changed
            if segment.start - last_end > 1.0:
                current_speaker = 2 if current_speaker == 1 else 1
            last_end = segment.end

            speaker_output.append(f"Speaker {current_speaker}: {segment.text.strip()}")

        speaker_text = "\n\n".join(speaker_output)

        # Save to file
        speaker_path = TRANSCRIPTS_DIR / f"{filename}.speakers.txt"
        with open(speaker_path, "w") as f:
            f.write(speaker_text)

        return speaker_text

    except Exception as e:
        import traceback
        print("Error during speaker generation:")
        traceback.print_exc()
        return str(e), 500

if __name__ == "__main__":
    app.run(debug=True)
