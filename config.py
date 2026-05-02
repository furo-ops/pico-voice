import os
from dotenv import load_dotenv

load_dotenv()

# API keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Telegram (optional)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Model config
WAKE_WORD_MODEL = os.getenv("WAKE_WORD_MODEL", "hey_jarvis")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "tiny")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")
PIPER_VOICE = os.getenv("PIPER_VOICE", "en_US-lessac-medium")

# Audio config
SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", "16000"))
CHANNELS = int(os.getenv("CHANNELS", "1"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1024"))

# Conversation config
MAX_HISTORY_TURNS = int(os.getenv("MAX_HISTORY_TURNS", "6"))

# Silence detection
SILENCE_THRESHOLD = int(os.getenv("SILENCE_THRESHOLD", "500"))
SILENCE_DURATION = float(os.getenv("SILENCE_DURATION", "1.5"))

# Paths
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
LOG_FILE = "/var/log/pico-voice.log"
TTS_OUTPUT_PATH = "/tmp/pico-voice-output.wav"
