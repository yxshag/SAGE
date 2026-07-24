#!/usr/bin/env bash
#
# SAGE - setup.sh
#
# Sets up everything needed to run SAGE from a fresh clone:
#   1. Installs Ollama (skipped if already installed)
#   2. Pulls the MODEL(defaults to qwn2.5:3b) (skipped if already pulled)
#   3. Creates a Python virtual environment (skipped if it already exists)
#   4. Installs Python dependencies into that venv
#
# Note: this script CANNOT activate the venv for your current shell —
# activation only persists within the process that runs it. After this
# script finishes, activate it yourself:
#     source venv/bin/activate

set -e

MODEL="qwen2.5:3b"
VENV_DIR="venv"

echo "=== SAGE setup ==="

if command -v ollama &> /dev/null; then
    echo "[1/4] Ollama already installed, skipping."
else
    echo "[1/4] Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
fi


echo "[2/4] Checking for model '$MODEL'..."
if ollama list | grep -q "$MODEL"; then
    echo "      Model already pulled, skipping."
else
    echo "      Pulling $MODEL (this may take a few minutes)..."
    ollama pull "$MODEL"
fi


if [ -d "$VENV_DIR" ]; then
    echo "[3/4] Virtual environment already exists, skipping."
else
    echo "[3/4] Creating virtual environment in ./$VENV_DIR ..."
    python3 -m venv "$VENV_DIR"
fi

echo "[4/4] Installing Python dependencies into the venv..."
"$VENV_DIR/bin/pip" install --upgrade pip -q
"$VENV_DIR/bin/pip" install ollama ddgs SpeechRecognition pyttsx3 dateparser -q

if "$VENV_DIR/bin/pip" install pyaudio -q 2>/dev/null; then
    echo "      pyaudio installed successfully."
else
    echo "      WARNING: pyaudio failed to install."
    echo "      On Linux, try: sudo apt install portaudio19-dev python3-pyaudio"
    echo "      Then re-run this script, or manually: $VENV_DIR/bin/pip install pyaudio"
fi

echo ""
echo "Activate the virtual environment with:"
echo "    source $VENV_DIR/bin/activate"
echo "Then run SAGE with:"
echo "    python main_voice.py(voice assistant) or main.py(text)"
