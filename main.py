import logging
import sys

import numpy as np
import requests
import sounddevice as sd

import config
from modules.audio import record_until_silence
from modules.llm import Assistant
from modules.stt import Transcriber
from modules.tts import Speaker
from modules.wake_word import WakeWordDetector

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    try:
        handlers.append(logging.FileHandler(config.LOG_FILE))
    except PermissionError:
        pass  # /var/log not writable in dev — stdout only

    logging.basicConfig(level=logging.INFO, format=fmt, handlers=handlers)


def send_telegram(message: str) -> None:
    """Send a message via Telegram bot. No-op if credentials are not configured."""
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        return
    try:
        url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": config.TELEGRAM_CHAT_ID, "text": message}, timeout=5)
    except Exception as e:
        logger.warning(f"Telegram notification failed: {e}")


def play_beep() -> None:
    """Play a 440 Hz beep for 0.2 s to acknowledge wake word detection."""
    t = np.linspace(0, 0.2, int(config.SAMPLE_RATE * 0.2), endpoint=False)
    beep = (0.3 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
    sd.play(beep, config.SAMPLE_RATE)
    sd.wait()


class PicoVoice:
    def __init__(self) -> None:
        self.wake_word: WakeWordDetector = WakeWordDetector()
        self.transcriber: Transcriber = Transcriber()
        self.assistant: Assistant = Assistant()
        self.speaker: Speaker = Speaker()

    def _init_modules(self) -> None:
        logger.info("Loading wake word model...")
        self.wake_word.load_model()

        logger.info("Loading STT model...")
        self.transcriber.load_model()

        logger.info("All modules initialised.")

    def run(self) -> None:
        self._init_modules()

        send_telegram("pico-voice started")
        logger.info("Startup complete.")

        try:
            self.speaker.speak("Ready")
        except Exception as e:
            logger.warning(f"TTS startup confirmation failed: {e}")

        logger.info("Entering main loop.")

        for _ in self.wake_word.listen():
            logger.info("Wake word detected — playing beep.")
            play_beep()

            try:
                audio: np.ndarray = record_until_silence()
            except Exception as e:
                logger.error(f"Recording failed: {e}")
                send_telegram(f"pico-voice recording error: {e}")
                continue

            try:
                transcript: str = self.transcriber.transcribe(audio)
            except Exception as e:
                logger.error(f"Transcription failed: {e}")
                send_telegram(f"pico-voice STT error: {e}")
                continue

            if not transcript or len(transcript) < 3:
                logger.info("Transcript too short, ignoring.")
                continue

            logger.info(f"User said: '{transcript}'")

            try:
                response: str = self.assistant.chat(transcript)
            except Exception as e:
                logger.error(f"LLM request failed: {e}")
                send_telegram(f"pico-voice LLM error: {e}")
                continue

            try:
                self.speaker.speak(response)
            except Exception as e:
                logger.error(f"TTS playback failed: {e}")
                send_telegram(f"pico-voice TTS error: {e}")


def main() -> None:
    setup_logging()
    pv = PicoVoice()
    try:
        pv.run()
    except KeyboardInterrupt:
        logger.info("Shutting down pico-voice.")
        sys.exit(0)


if __name__ == "__main__":
    main()
