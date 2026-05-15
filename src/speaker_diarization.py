"""Speaker Diarization - Identify speakers in audio and label transcripts"""

import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import subprocess
import os

logger = logging.getLogger(__name__)


class SpeakerSegment:
    """Represents a speaker segment"""
    def __init__(self, speaker_id: str, start_time: float, end_time: float):
        self.speaker_id = speaker_id
        self.start_time = start_time
        self.end_time = end_time

    def duration(self) -> float:
        return self.end_time - self.start_time


class SpeakerDiarizer:
    """Identify speakers in audio using pyannote.audio"""

    def __init__(self):
        """Initialize diarizer"""
        self.available = self._check_availability()
        if self.available:
            self._initialize_model()

    def _check_availability(self) -> bool:
        """Check if pyannote is available"""
        try:
            import pyannote.audio
            return True
        except ImportError:
            logger.warning("pyannote.audio not installed. Speaker diarization disabled.")
            logger.info("Install with: pip install pyannote.audio")
            return False

    def _initialize_model(self):
        """Initialize pyannote model"""
        try:
            from pyannote.audio import Pipeline

            # Check for HF token
            hf_token = os.getenv('HF_TOKEN')
            if not hf_token:
                logger.warning("HF_TOKEN not set. Pyannote requires Hugging Face token.")
                logger.info("Set with: export HF_TOKEN=your_token")
                self.available = False
                return

            # Load pipeline
            self.pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.0",
                use_auth_token=hf_token
            )
            logger.info("Pyannote speaker diarization model loaded")
        except Exception as e:
            logger.error(f"Failed to initialize pyannote: {e}")
            self.available = False

    def diarize(self, audio_file: Path) -> Optional[List[SpeakerSegment]]:
        """
        Identify speakers in audio file

        Args:
            audio_file: Path to audio file

        Returns:
            List of speaker segments with timing
        """
        if not self.available:
            return None

        try:
            logger.info(f"Running speaker diarization on: {audio_file.name}")

            # Run diarization
            diarization = self.pipeline(str(audio_file))

            # Extract segments
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segment = SpeakerSegment(
                    speaker_id=speaker,
                    start_time=turn.start,
                    end_time=turn.end
                )
                segments.append(segment)

            logger.info(f"Diarization complete: {len(segments)} segments, {len(set(s.speaker_id for s in segments))} speakers")
            return segments

        except Exception as e:
            logger.error(f"Diarization failed: {e}")
            return None

    def get_speaker_count(self, segments: List[SpeakerSegment]) -> int:
        """Count unique speakers"""
        if not segments:
            return 0
        return len(set(s.speaker_id for s in segments))

    def get_speaker_duration(self, segments: List[SpeakerSegment], speaker_id: str) -> float:
        """Get total speaking duration for a speaker"""
        return sum(s.duration() for s in segments if s.speaker_id == speaker_id)

    def merge_transcript_with_speakers(
        self,
        transcript_segments: List,
        speaker_segments: List[SpeakerSegment]
    ) -> List[Dict]:
        """
        Merge transcript segments with speaker labels

        Args:
            transcript_segments: List of transcript segments with timestamps
            speaker_segments: List of speaker segments from diarization

        Returns:
            List of segments with speaker labels
        """
        if not speaker_segments:
            return [{"text": seg.text, "speaker": "Unknown"} for seg in transcript_segments]

        merged = []
        for trans_seg in transcript_segments:
            # Find which speaker was talking during this segment
            seg_start = getattr(trans_seg, 'start', 0)
            seg_end = getattr(trans_seg, 'end', 0)
            seg_mid = (seg_start + seg_end) / 2

            speaker = "Unknown"
            for spk_seg in speaker_segments:
                if spk_seg.start_time <= seg_mid <= spk_seg.end_time:
                    speaker = spk_seg.speaker_id
                    break

            merged.append({
                "text": trans_seg.text,
                "speaker": speaker,
                "start": seg_start,
                "end": seg_end
            })

        return merged

    def format_transcript_with_speakers(self, merged_segments: List[Dict]) -> str:
        """
        Format transcript with speaker labels

        Args:
            merged_segments: List of segments with speaker labels

        Returns:
            Formatted transcript string
        """
        if not merged_segments:
            return ""

        lines = []
        current_speaker = None

        for segment in merged_segments:
            speaker = segment.get("speaker", "Unknown")

            # Add speaker label when it changes
            if speaker != current_speaker:
                if current_speaker is not None:
                    lines.append("")  # Blank line between speakers
                lines.append(f"**{speaker}:**")
                current_speaker = speaker

            # Add text
            text = segment.get("text", "").strip()
            if text:
                lines.append(f"  {text}")

        return "\n".join(lines)

    def extract_speaker_names(self, transcript_text: str, speaker_ids: List[str]) -> Dict[str, Optional[str]]:
        """
        Try to extract speaker names from transcript context

        Args:
            transcript_text: Full transcript text
            speaker_ids: List of speaker IDs like "Speaker1", "Speaker2"

        Returns:
            Dictionary mapping speaker_id to extracted name or None
        """
        speaker_names = {}

        for speaker_id in speaker_ids:
            # Look for patterns like "Speaker1, this is John"
            import re
            pattern = rf"{speaker_id}[^a-zA-Z]*(?:this is|i'm|my name is|it's)\s+([A-Z][a-z]+)"
            match = re.search(pattern, transcript_text, re.IGNORECASE)

            if match:
                speaker_names[speaker_id] = match.group(1)
            else:
                speaker_names[speaker_id] = None

        return speaker_names
