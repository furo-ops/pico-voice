#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$HOME/pico-voice-env"
LOG_FILE="/var/log/pico-voice.log"

echo "==> Installing system dependencies..."
sudo apt-get update -qq
sudo apt-get install -y portaudio19-dev espeak-ng libsndfile1 ffmpeg python3-venv python3-pip

echo "==> Creating virtual environment at $VENV_DIR..."
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

echo "==> Installing Python dependencies..."
pip install --upgrade pip
pip install -r "$SCRIPT_DIR/requirements.txt"

echo "==> Creating log file..."
sudo touch "$LOG_FILE"
sudo chown pi:pi "$LOG_FILE"
sudo chmod 644 "$LOG_FILE"

echo "==> Installing systemd service..."
sudo cp "$SCRIPT_DIR/systemd/pico-voice.service" /etc/systemd/system/pico-voice.service
sudo systemctl daemon-reload

echo ""
echo "Installation complete."
echo ""
echo "Next steps:"
echo "  1. Copy .env.example to .env and fill in your GROQ_API_KEY"
echo "  2. Run manually to test:  source $VENV_DIR/bin/activate && python $SCRIPT_DIR/main.py"
echo "  3. Enable on boot:        sudo systemctl enable pico-voice"
echo "  4. Start now:             sudo systemctl start pico-voice"
echo "  5. Check logs:            journalctl -u pico-voice -f"
