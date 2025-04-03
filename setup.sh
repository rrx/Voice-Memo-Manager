#!/bin/bash
# Setup script for VoiceMemoTranscriber

echo "Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

# Check for .env
if [ ! -f .env ]; then
    echo ""
    echo "No .env file found. Creating one from .env.example..."
    cp .env.example .env
    echo "✅ Created .env — please open it and paste your OpenAI API key:"
    echo ""
    echo "   OPENAI_API_KEY=sk-your-api-key-here"
    echo ""
    echo "After editing the .env file, run:"
    echo "   source venv/bin/activate && python app.py"
else
    echo ""
    echo "✅ Setup complete!"
    echo "👉 To activate the virtual environment and run the app:"
    echo ""
    echo "   source venv/bin/activate && python app.py"
    echo ""
fi
