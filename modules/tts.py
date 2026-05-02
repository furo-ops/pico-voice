import logging
import os
import subprocess

import config
from modules.audio import play_audio

logger = logging.getLogger(__name__)


class Speaker:
    def __init__(self) -> None:
        self.voice_model_path: str = self._resolve_voice_path()

    def _resolve_voice_path(self) -> str:
        """Return the path to the .onnx voice model, downloading it if not present."""
        voice_name: str = config.PIPER_VOICE
        model_path: str = os.path.join(config.MODELS_DIR, f"{voice_name}.onnx")

        if not os.path.exists(model_path):
            logger.info(f"Voice model not found. Downloading '{voice_name}'...")
            self._download_voice(voice_name)

        return model_path

    def _download_voice(self, voice_name: str) -> None:
        """Download a piper voice model into models/."""
        result = subprocess.run(
            [
                "python", "-m", "piper.download",
                "--voice", voice_name,
                "--data-dir", config.MODELS_DIR,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        logger.info(f"Voice download complete: {result.stdout.strip()}")

    def speak(self, text: str) -> None:
        """Convert text to speech via piper and play the result."""
        output_path: str = config.TTS_OUTPUT_PATH

        subprocess.run(
            ["piper", "--model", self.voice_model_path, "--output_file", output_path],
            input=text,
            text=True,
            check=True,
            capture_output=True,
        )

        play_audio(output_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    speaker = Speaker()
    test_text = "Hello, I am pico-voice, your local voice assistant running on a Raspberry Pi."
    logger.info(f"Speaking: '{test_text}'")
    speaker.speak(test_text)
    logger.info("Done.")
