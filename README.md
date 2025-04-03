# Voice Memo Transcriber

A simple web-based tool for macOS users to browse and transcribe voice memos using OpenAI's Whisper model.

## ✨ Features

- Lists all `.m4a` voice memo recordings from the macOS Voice Memos app
- Lets you select files through a web UI
- Sends selected recordings to OpenAI Whisper (`whisper-1`) for transcription
- Displays transcripts directly in the browser
- Uses a `.env` file to manage your OpenAI API key

## 🛠 Requirements

- macOS with access to your `~/Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings` folder
- Python 3.6+
- An OpenAI API key ([get one here](https://platform.openai.com/account/api-keys))

## 🚀 Setup

1. Clone or download this repository

2. Run the setup script:
   ```bash
   ./setup.sh
   ```

3. If prompted, open the generated `.env` file and paste in your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-...
   ```

4. Start the app:
   ```bash
   source venv/bin/activate
   python app.py
   ```

5. Open your browser and go to: [http://localhost:5000](http://localhost:5000)

## 📁 How It Works

This app scans your local Voice Memos recording directory:
```
~/Library/Group Containers/group.com.apple.VoiceMemos.shared/Recordings/
```

It reads file creation dates and filenames, then displays them in a web interface so you can select and transcribe only what you want.

## 🔒 Security

- Your OpenAI API key is stored locally in a `.env` file
- `.env` is already included in `.gitignore` to avoid accidental commits

## 🙌 Credits

- Built with [Flask](https://flask.palletsprojects.com/)
- Powered by [OpenAI Whisper](https://platform.openai.com/docs/guides/speech-to-text)

## 🧪 License

MIT (you’re free to modify and share)
