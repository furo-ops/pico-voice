import logging

import numpy as np

import config

logger = logging.getLogger(__name__)


class Transcriber:
    def __init__(self) -> None:
        self.model = None

    def load_model(self) -> None:
        """Load the faster-whisper model, downloading to models/ on first run."""
        from faster_whisper import WhisperModel

        logger.info(f"Loading Whisper model '{config.WHISPER_MODEL}'...")
        self.model = WhisperModel(
            config.WHISPER_MODEL,
            device="cpu",
            compute_type="int8",
            download_root=config.MODELS_DIR,
        )
        logger.info("Whisper model loaded.")

    def transcribe(self, audio_array: np.ndarray) -> str:
        """Transcribe a float32 numpy audio array. Returns transcribed text."""
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")

        segments, _ = self.model.transcribe(
            audio_array,
            language="en",
            beam_size=1,
            vad_filter=True,
        )

        text = " ".join(segment.text.strip() for segment in segments)
        logger.info(f"Transcribed: '{text}'")
        return text.strip()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    from modules.audio import record_until_silence

    transcriber = Transcriber()
    transcriber.load_model()

    logger.info("Recording — speak something, then stay silent...")
    audio = record_until_silence()
    result = transcriber.transcribe(audio)
    logger.info(f"Result: '{result}'")
