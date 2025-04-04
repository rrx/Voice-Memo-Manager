# Voice Memo Transcriber

A clean, web-based tool for macOS users to organize and transcribe voice memos using OpenAI's Whisper and GPT models.

## ✨ Features

- 🎙 Lists and previews all `.m4a` voice memos from macOS Voice Memos
- ✅ Select files to transcribe using a web UI
- 🧠 Transcribes audio using OpenAI Whisper (`whisper-1`)
- 🧼 Automatically generates a **cleaned transcript** using GPT
- 📄 Saves multiple transcript versions per memo:
  - `raw`: Original Whisper output
  - `cleaned`: GPT-enhanced grammar/punctuation
  - `speakers`: Speaker-attributed version (coming soon)
  - `prompt-*`: Custom prompted versions (planned)
- 📁 Assign memos to **projects** (groupings) for organization
- 🔊 Audio playback directly in the browser
- ⚡ Uses `.env` for secure, local API key storage

## 🛠 Requirements

- macOS with access to your Voice Memos at:
  ```
  ~/Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings/
  ```
- Python 3.10+
- An OpenAI API key ([get one here](https://platform.openai.com/account/api-keys))

## 🚀 Setup

1. Clone or download this repository

2. Run the setup script:
   ```bash
   ./setup.sh
   ```

3. Add your API key to the `.env` file:
   ```
   OPENAI_API_KEY=sk-...
   ```

4. Start the app:
   ```bash
   source venv/bin/activate
   python app.py
   ```

5. Open your browser at: [http://localhost:5000](http://localhost:5000)

## 📁 How It Works

The app scans your macOS Voice Memos folder and displays your recordings in a clean interface. You can:

- ✅ Select recordings to transcribe
- 🧠 Automatically get raw + cleaned transcripts
- 🔁 Add files to named projects for organization
- 🔍 View and switch between available transcript versions

### Transcript versions are saved in `transcripts/` as:

```
filename.raw.txt
filename.cleaned.txt
filename.speakers.txt (optional)
filename.prompt-[slug].txt (future)
```

## 🧠 Assistant Instructions in Memos

If you sometimes address your AI assistant by name (e.g. "Cheshire, remind me to..." or "Cheshire, make a note..."), you can tell the app to recognize those instructions during cleaning.

To enable this:

1. Add your assistant name to `.env`:

```
ASSISTANT_NAME=Cheshire
```

2. The cleaner will then treat lines beginning with `Cheshire,` as **meta-instructions** — not part of the spoken transcript — and will preserve them clearly, without misinterpreting them as part of the dialogue.

If `ASSISTANT_NAME` is not set, the cleaner behaves as usual.

## 🔒 Security

- Your API key is stored **locally** in `.env`
- `.env` is ignored by Git via `.gitignore`

## 🗣 Speaker Diarization (Planned)

Right now, speaker-attributed transcripts use a simple pause-based heuristic, which is limited in accuracy.

**To improve speaker detection**, future versions may integrate:

- [pyannote-audio](https://github.com/pyannote/pyannote-audio) — diarization via embeddings
- [WhisperX](https://github.com/m-bain/whisperx) — adds diarization to Whisper
- Hosted APIs like AssemblyAI or Deepgram with native speaker support

The button for generating speaker transcripts is currently **commented out** in the UI, pending these improvements.

## 🙌 Built With

- [Flask](https://flask.palletsprojects.com/)
- [OpenAI Whisper](https://platform.openai.com/docs/guides/speech-to-text)
- [ChatGPT / GPT-4](https://platform.openai.com/docs/guides/gpt) (for cleaning transcripts)

## 🧪 License

MIT — modify, share, and build on it freely