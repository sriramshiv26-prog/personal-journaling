"""Voice Transcription Pipeline for Personal Journaling

Converts voice recordings to text using Faster-Whisper (optimized OpenAI Whisper).
4-10x faster than standard Whisper with equivalent accuracy.
Handles: MP3, WAV, M4A, OGG formats
Output: Structured transcript with timestamps and confidence scores
"""

import json
import logging
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

try:
    from faster_whisper import WhisperModel
except ImportError:
    raise ImportError(
        "faster-whisper not installed. Install with: pip install faster-whisper"
    )

logger = logging.getLogger(__name__)


@dataclass
class TranscriptSegment:
    """Single segment of transcript (speaker + text + timestamp)"""
    timestamp_start: float
    timestamp_end: float
    text: str
    confidence: float = 0.95


@dataclass
class VoiceTranscript:
    """Complete voice transcript with metadata"""
    id: str
    source_file: str
    transcript_date: str
    duration_seconds: float
    segments: List[TranscriptSegment]
    summary: Optional[str] = None
    language: str = "en"
    model_used: str = "faster-whisper"

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "source_file": self.source_file,
            "transcript_date": self.transcript_date,
            "duration_seconds": self.duration_seconds,
            "segments": [asdict(seg) for seg in self.segments],
            "summary": self.summary,
            "language": self.language,
            "model_used": self.model_used,
        }


class VoiceTranscriber:
    """Handle voice transcription via Faster-Whisper (optimized OpenAI Whisper)"""

    def __init__(self, model_size: str = "base", enable_diarization: bool = True):
        """
        Initialize Faster-Whisper transcriber

        Args:
            model_size: One of 'tiny', 'base', 'small', 'medium', 'large'
                       (larger = more accurate but slower)
            enable_diarization: If True, identify speakers (requires pyannote)
        """
        self.model_size = model_size
        self.diarizer = None

        try:
            self.model = WhisperModel(model_size, device="auto", compute_type="auto")
        except Exception as e:
            raise RuntimeError(
                f"Failed to load Faster-Whisper model '{model_size}': {str(e)}\n"
                "Make sure faster-whisper is installed: pip install faster-whisper"
            )

        # Optional: Initialize speaker diarization
        if enable_diarization:
            try:
                from .speaker_diarization import SpeakerDiarizer
                self.diarizer = SpeakerDiarizer()
                if self.diarizer.available:
                    logger.info("Speaker diarization enabled")
            except ImportError:
                logger.warning("Speaker diarization not available")

    def _convert_audio_format(self, input_file: Path, output_format: str = "wav") -> Path:
        """Convert audio to WAV format if needed (Whisper works best with WAV)"""
        if input_file.suffix.lower() == ".wav":
            return input_file

        output_file = input_file.with_suffix(f".{output_format}")

        # Use ffmpeg to convert
        cmd = [
            "ffmpeg", "-i", str(input_file),
            "-acodec", "pcm_s16le",
            "-ar", "16000",
            "-ac", "1",
            str(output_file),
            "-y"  # Overwrite without asking
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return output_file
        except FileNotFoundError:
            raise RuntimeError(
                "ffmpeg not found. Install it: `brew install ffmpeg` (macOS) "
                "or `apt-get install ffmpeg` (Linux)"
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"ffmpeg conversion failed: {e.stderr.decode()}")

    def _transcribe_with_faster_whisper(self, audio_file: Path) -> tuple:
        """Call Faster-Whisper for transcription with segments and confidence"""
        try:
            segments, info = self.model.transcribe(str(audio_file), language="en")
            return list(segments), info
        except Exception as e:
            raise RuntimeError(f"Faster-Whisper transcription failed: {str(e)}")

    def transcribe(self, audio_file: Path, transcript_id: Optional[str] = None) -> VoiceTranscript:
        """
        Transcribe audio file to text using Faster-Whisper

        Args:
            audio_file: Path to MP3, WAV, M4A, or OGG file
            transcript_id: Optional custom ID; auto-generated if not provided

        Returns:
            VoiceTranscript object with segments + metadata
        """
        audio_file = Path(audio_file)

        if not audio_file.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_file}")

        # Convert to WAV if needed
        wav_file = self._convert_audio_format(audio_file)

        # Get audio duration
        duration_sec = self._get_audio_duration(wav_file)

        # Transcribe with Faster-Whisper
        fw_segments, info = self._transcribe_with_faster_whisper(wav_file)

        # Parse segments into TranscriptSegment objects
        segments = self._parse_faster_whisper_output(fw_segments)

        # Apply speaker diarization if available
        if self.diarizer and self.diarizer.available:
            segments = self._apply_speaker_diarization(wav_file, segments)

        # Create transcript object
        transcript_id = transcript_id or f"voice_{datetime.now().isoformat()}"
        transcript = VoiceTranscript(
            id=transcript_id,
            source_file=str(audio_file),
            transcript_date=datetime.now().isoformat(),
            duration_seconds=duration_sec,
            segments=segments,
            summary=None,  # Will be generated later by analysis
        )

        return transcript

    def _get_audio_duration(self, audio_file: Path) -> float:
        """Get audio duration in seconds using ffprobe"""
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1:noprint_wrappers=1",
            str(audio_file)
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except (FileNotFoundError, subprocess.CalledProcessError, ValueError):
            return 0.0  # Fallback: duration unknown

    def _parse_faster_whisper_output(self, fw_segments: List) -> List[TranscriptSegment]:
        """
        Parse Faster-Whisper segment objects into TranscriptSegment objects

        Faster-Whisper returns segments with: start, end, text, and optionally no_speech_prob
        """
        segments = []

        for seg in fw_segments:
            transcript_seg = TranscriptSegment(
                timestamp_start=seg.start,
                timestamp_end=seg.end,
                text=seg.text.strip(),
                confidence=1.0 - getattr(seg, 'no_speech_prob', 0.05),
            )
            segments.append(transcript_seg)

        return segments

    def save_transcript(self, transcript: VoiceTranscript, output_file: Path) -> Path:
        """Save transcript to JSON file"""
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, "w") as f:
            json.dump(transcript.to_dict(), f, indent=2)

        return output_file

    def load_transcript(self, transcript_file: Path) -> VoiceTranscript:
        """Load transcript from JSON file"""
        with open(transcript_file, "r") as f:
            data = json.load(f)

        # Reconstruct VoiceTranscript object
        segments = [
            TranscriptSegment(**seg) for seg in data.pop("segments", [])
        ]

        transcript = VoiceTranscript(segments=segments, **data)
        return transcript

    def _apply_speaker_diarization(self, audio_file: Path, segments: List[TranscriptSegment]) -> List[TranscriptSegment]:
        """
        Apply speaker diarization to transcript segments

        Args:
            audio_file: Path to audio file
            segments: List of transcript segments

        Returns:
            Segments with speaker labels added to text
        """
        try:
            logger.info("Applying speaker diarization...")
            speaker_segments = self.diarizer.diarize(audio_file)

            if not speaker_segments:
                logger.warning("Diarization returned no segments")
                return segments

            # Merge speaker labels with transcript
            merged = self.diarizer.merge_transcript_with_speakers(segments, speaker_segments)

            # Update segment text with speaker labels
            updated_segments = []
            current_speaker = None

            for i, merged_seg in enumerate(merged):
                speaker = merged_seg.get("speaker", "Unknown")
                text = merged_seg.get("text", "")

                # Add speaker label at first segment for this speaker
                if speaker != current_speaker:
                    text = f"[{speaker}] {text}"
                    current_speaker = speaker

                # Create updated segment
                updated_seg = TranscriptSegment(
                    timestamp_start=merged_seg.get("start", segments[i].timestamp_start if i < len(segments) else 0),
                    timestamp_end=merged_seg.get("end", segments[i].timestamp_end if i < len(segments) else 0),
                    text=text,
                    confidence=segments[i].confidence if i < len(segments) else 0.95
                )
                updated_segments.append(updated_seg)

            logger.info(f"Diarization complete: {len(set(s.speaker for s in merged))} speakers identified")
            return updated_segments

        except Exception as e:
            logger.warning(f"Diarization failed, using original segments: {e}")
            return segments

    def transcribe_to_text(self, audio_file: Path) -> str:
        """Quick method: transcribe and return just the text"""
        transcript = self.transcribe(audio_file)
        return "\n".join(seg.text for seg in transcript.segments)


# Example usage
if __name__ == "__main__":
    # Test transcription
    transcriber = VoiceTranscriber()

    # Example: Transcribe a voice file
    # audio_path = Path("~/recordings/morning-reflection.m4a").expanduser()
    # transcript = transcriber.transcribe(audio_path, transcript_id="morning_2026-05-13")
    # print(transcript.to_dict())
    #
    # # Save to file
    # transcriber.save_transcript(transcript, Path("transcripts/morning_2026-05-13.json"))
