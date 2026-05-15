#!/usr/bin/env python3
"""
Simple meeting recorder - capture audio and save directly to inbox folder
Usage:
  python record_meeting.py "Meeting Topic"
  python record_meeting.py "Meeting Topic" --duration 300

The file will be saved as "Meeting - Meeting Topic.m4a" in ~/Personal Journals/Inbox/
The file monitor will automatically process it within 5 seconds.
"""

import sys
import logging
import argparse
from pathlib import Path
from datetime import datetime

from src.audio_recorder import AudioRecorder

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Record a meeting and save to inbox folder"
    )
    parser.add_argument(
        "topic",
        nargs="?",
        default="Untitled",
        help="Meeting topic (will be used in filename)"
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Max recording duration in seconds (default: unlimited)"
    )
    parser.add_argument(
        "--sample-rate",
        type=int,
        default=16000,
        help="Audio sample rate in Hz (default: 16000)"
    )

    args = parser.parse_args()

    # Set up folders
    inbox_folder = Path.home() / "Personal Journals" / "Inbox"
    inbox_folder.mkdir(parents=True, exist_ok=True)

    # Create filename: "Meeting - Topic.wav"
    sanitized_topic = "".join(c for c in args.topic if c.isalnum() or c in " -_").strip()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"Meeting - {sanitized_topic} ({timestamp}).wav"
    output_file = inbox_folder / filename

    logger.info("=" * 60)
    logger.info("Personal Journaling System - Meeting Recorder")
    logger.info("=" * 60)
    logger.info(f"Topic: {args.topic}")
    logger.info(f"Output: {output_file}")
    if args.duration:
        logger.info(f"Duration limit: {args.duration}s")
    logger.info("=" * 60)
    logger.info("")

    # Record
    recorder = AudioRecorder(sample_rate=args.sample_rate)
    output_path = recorder.record_and_save(output_file, duration=args.duration)

    if output_path:
        logger.info("")
        logger.info("=" * 60)
        logger.info(f"✓ Recording saved: {output_path.name}")
        logger.info("✓ File monitor will process automatically within 5 seconds")
        logger.info("=" * 60)
        return True
    else:
        logger.error("Recording failed")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
