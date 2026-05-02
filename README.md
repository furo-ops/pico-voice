# pico-voice

A fully local voice assistant for the Raspberry Pi Zero 2W. It runs wake word detection and speech-to-text entirely on-device (no cloud required for audio processing), uses the Groq API for fast LLM inference, and speaks responses back via piper-tts. The assistant keeps a short conversation history in RAM, making it lightweight enough to run continuously on constrained hardware.

## Hardware requirements

- Raspberry Pi Zero 2W (or any Pi with 512MB+ RAM)
- USB microphone (or I2S mic hat)
- USB speaker or 3.5mm audio output (via audio hat)

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/youruser/pico-voice.git
cd pico-voice

# 2. Configure environment
cp .env.example .env
nano .env   # fill in GROQ_API_KEY at minimum

# 3. Run the installer (handles system deps, virtualenv, and systemd)
chmod +x install.sh
./install.sh
```

## Run manually

```bash
source ~/pico-voice-env/bin/activate
python main.py
```

## Run as a service (auto-start on boot)

```bash
sudo systemctl enable pico-voice
sudo systemctl start pico-voice

# View live logs
journalctl -u pico-voice -f
```

## Architecture

```
                    ┌─────────────────────────────────────────┐
                    │              pico-voice                  │
                    │                                          │
  USB Mic ──────► Audio ──► Wake Word ──► Record ──► Whisper  │
                    │       (openwakeword)  (PyAudio)  (STT)   │
                    │                                    │      │
                    │                                    ▼      │
                    │                              Groq API     │
                    │                           (llama3-8b)     │
                    │                                    │      │
                    │                                    ▼      │
  Speaker ◄──── Audio ◄──── piper-tts ◄─────────── Response   │
                    └─────────────────────────────────────────┘
```

## Custom wake words

openwakeword supports training custom wake words. See the official docs:
https://github.com/dscripka/openWakeWord#training-new-models

To use a custom model, place the `.tflite` file in the `models/` directory and set `WAKE_WORD_MODEL=your_model_name` (without extension) in your `.env`.

## Configuration reference

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | Required. Your Groq API key. |
| `WAKE_WORD_MODEL` | `hey_jarvis` | Wake word model name or path in `models/` |
| `WHISPER_MODEL` | `tiny` | faster-whisper model size (`tiny`, `base`, `small`) |
| `GROQ_MODEL` | `llama3-8b-8192` | Groq model ID |
| `PIPER_VOICE` | `en_US-lessac-medium` | Piper voice name |
| `SAMPLE_RATE` | `16000` | Audio sample rate in Hz |
| `MAX_HISTORY_TURNS` | `6` | Number of conversation turns kept in memory |
| `SILENCE_THRESHOLD` | `500` | RMS energy threshold for silence detection |
| `SILENCE_DURATION` | `1.5` | Seconds of silence to end recording |
| `TELEGRAM_BOT_TOKEN` | — | Optional. For startup and error notifications. |
| `TELEGRAM_CHAT_ID` | — | Optional. Target chat for Telegram notifications. |

## Contributing

Pull requests welcome. Keep changes focused, this project prioritizes running well on constrained hardware over feature breadth.
