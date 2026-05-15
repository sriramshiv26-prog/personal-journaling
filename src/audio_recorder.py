"""Simple audio recording module for meeting capture"""

import logging
from pathlib import Path
from datetime import datetime
import sounddevice as sd
import scipy.io.wavfile as wavfile
import numpy as np

logger = logging.getLogger(__name__)


class AudioRecorder:
    """Record audio from microphone and save to file"""

    def __init__(self, sample_rate: int = 16000, channels: int = 1):
        """
        Initialize recorder

        Args:
            sample_rate: Audio sample rate (Hz)
            channels: Number of audio channels (1 = mono, 2 = stereo)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.recording = None
        self.is_recording = False

    def start_recording(self):
        """Start recording from microphone"""
        if self.is_recording:
            logger.warning("Recording already in progress")
            return

        self.is_recording = True
        self.recording = []
        logger.info("Recording started...")
        print("Recording... Press Ctrl+C to stop")

    def stop_recording(self) -> np.ndarray:
        """Stop recording and return audio data"""
        if not self.is_recording:
            logger.warning("No recording in progress")
            return None

        self.is_recording = False
        logger.info("Recording stopped")
        return np.array(self.recording) if self.recording else None

    def record_until_stop(self, duration: float = None) -> np.ndarray:
        """
        Record audio (blocking, runs until Ctrl+C or duration limit)

        Args:
            duration: Max recording duration in seconds (None = unlimited)

        Returns:
            Audio data as numpy array
        """
        try:
            logger.info(
                f"Recording audio (sample_rate={self.sample_rate}, channels={self.channels})"
            )
            if duration:
                logger.info(f"Duration limit: {duration}s")
            print("Recording... Press Ctrl+C to stop")

            audio = sd.rec(
                int(duration * self.sample_rate) if duration else -1,
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="float32",
            )
            sd.wait()
            return audio

        except KeyboardInterrupt:
            sd.stop()
            logger.info("Recording stopped by user")
            return None
        except Exception as e:
            logger.error(f"Recording error: {e}")
            return None

    def save_recording(self, audio_data: np.ndarray, output_file: Path) -> Path:
        """
        Save audio data to WAV file

        Args:
            audio_data: Audio samples as numpy array
            output_file: Path to save WAV file

        Returns:
            Path to saved file
        """
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # Ensure audio is 2D (samples, channels)
        if audio_data.ndim == 1:
            audio_data = audio_data.reshape(-1, 1)

        # Convert float32 to int16 for WAV file
        audio_int16 = np.int16(audio_data * 32767)

        wavfile.write(output_file, self.sample_rate, audio_int16)
        logger.info(f"Saved recording: {output_file}")
        return output_file

    def record_and_save(self, output_file: Path, duration: float = None) -> Path:
        """
        Record audio and save directly to file (blocking)

        Args:
            output_file: Path to save WAV file
            duration: Max recording duration in seconds (None = unlimited)

        Returns:
            Path to saved file or None if failed
        """
        audio = self.record_until_stop(duration)
        if audio is not None:
            return self.save_recording(audio, output_file)
        return None
