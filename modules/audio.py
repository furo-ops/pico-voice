import logging
import numpy as np
import pyaudio
import sounddevice as sd
import soundfile as sf

import config

logger = logging.getLogger(__name__)


def record_until_silence() -> np.ndarray:
    """Record from mic until silence is detected. Returns float32 numpy array normalised to [-1, 1]."""
    pa = pyaudio.PyAudio()
    stream = pa.open(
        format=pyaudio.paInt16,
        channels=config.CHANNELS,
        rate=config.SAMPLE_RATE,
        input=True,
        frames_per_buffer=config.CHUNK_SIZE,
    )

    logger.info("Recording...")
    frames: list[np.ndarray] = []
    silent_chunks: int = 0
    silence_limit: int = int(config.SILENCE_DURATION * config.SAMPLE_RATE / config.CHUNK_SIZE)

    try:
        while True:
            data = stream.read(config.CHUNK_SIZE, exception_on_overflow=False)
            chunk = np.frombuffer(data, dtype=np.int16)
            frames.append(chunk)

            rms = int(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))
            if rms < config.SILENCE_THRESHOLD:
                silent_chunks += 1
            else:
                silent_chunks = 0

            # Only stop after we have at least one non-silent period
            if silent_chunks >= silence_limit and len(frames) > silence_limit:
                break
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()

    logger.info("Recording stopped.")
    audio = np.concatenate(frames).astype(np.float32) / 32768.0
    return audio


def play_audio(audio_path: str) -> None:
    """Play a .wav file via sounddevice."""
    data, samplerate = sf.read(audio_path, dtype="float32")
    sd.play(data, samplerate)
    sd.wait()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    logger.info("Testing record_until_silence() — speak something, then stay silent...")
    audio = record_until_silence()
    logger.info(f"Captured {len(audio) / config.SAMPLE_RATE:.1f}s of audio.")

    out_path = "/tmp/pico-voice-test-record.wav"
    sf.write(out_path, audio, config.SAMPLE_RATE)
    logger.info(f"Saved to {out_path}. Playing back...")
    play_audio(out_path)
    logger.info("Playback done.")
