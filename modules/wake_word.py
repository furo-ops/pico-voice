import logging
import os
from collections.abc import Generator

import numpy as np
import pyaudio

import config

logger = logging.getLogger(__name__)

# openwakeword expects 80ms chunks at 16kHz = 1280 samples
_CHUNK_SAMPLES: int = 1280


class WakeWordDetector:
    def __init__(self) -> None:
        self.model = None

    def load_model(self) -> None:
        """Load the wake word model, falling back to openwakeword's bundled models."""
        from openwakeword.model import Model

        model_path = os.path.join(config.MODELS_DIR, f"{config.WAKE_WORD_MODEL}.tflite")

        if os.path.exists(model_path):
            self.model = Model(wakeword_models=[model_path])
            logger.info(f"Loaded wake word model from {model_path}")
        else:
            logger.info(f"Model not found locally — loading '{config.WAKE_WORD_MODEL}' from openwakeword...")
            self.model = Model(wakeword_models=[config.WAKE_WORD_MODEL])

    def listen(self) -> Generator[bool, None, None]:
        """Continuously listen; yield True each time the wake word is detected."""
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")

        pa = pyaudio.PyAudio()
        stream = pa.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=_CHUNK_SAMPLES,
        )

        logger.info("Listening for wake word...")
        try:
            while True:
                data = stream.read(_CHUNK_SAMPLES, exception_on_overflow=False)
                chunk = np.frombuffer(data, dtype=np.int16)
                predictions: dict[str, float] = self.model.predict(chunk)

                for score in predictions.values():
                    if score >= 0.5:
                        logger.info("Wake word detected!")
                        yield True
                        self.model.reset()
                        break
        finally:
            stream.stop_stream()
            stream.close()
            pa.terminate()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    detector = WakeWordDetector()
    detector.load_model()
    logger.info(f"Say '{config.WAKE_WORD_MODEL}' to trigger detection. Ctrl+C to stop.")
    for _ in detector.listen():
        logger.info(">>> Wake word triggered! <<<")
