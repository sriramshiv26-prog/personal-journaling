#!/usr/bin/env python3
"""
Personal Journaling System - File Monitor
Watches inbox folder and automatically processes audio files
"""

import logging
import sys
from pathlib import Path

from src.main import PersonalJournalingSystem
from src.file_monitor import AudioFileMonitor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('file_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def process_audio_file(system: PersonalJournalingSystem, file_path: Path):
    """Process a single audio file"""
    try:
        logger.info(f"Processing audio file: {file_path.name}")

        # Determine type from filename (optional: "Meeting - " prefix)
        is_meeting = file_path.name.lower().startswith("meeting")
        title = file_path.stem  # Filename without extension

        # Process voice journal
        result = system.process_voice_journal(
            audio_file=file_path,
            title=title,
            themes=["Meeting"] if is_meeting else ["Journal"]
        )

        if result:
            logger.info(f"✓ Successfully processed: {file_path.name}")
            logger.info(f"  Created: {result}")
        else:
            logger.error(f"✗ Failed to process: {file_path.name}")

    except Exception as e:
        logger.error(f"Error processing {file_path.name}: {e}", exc_info=True)


def main():
    """Start the file monitor daemon"""
    try:
        # Set up folders
        inbox_folder = Path.home() / "Personal Journals" / "Inbox"
        processed_folder = Path.home() / "Personal Journals" / "Processed"

        logger.info("=" * 60)
        logger.info("Personal Journaling System - File Monitor")
        logger.info("=" * 60)
        logger.info(f"Inbox: {inbox_folder}")
        logger.info(f"Processed: {processed_folder}")
        logger.info("")
        logger.info("Usage:")
        logger.info("  1. Record audio file")
        logger.info("  2. Save to: ~/Personal Journals/Inbox/")
        logger.info("  3. Monitor will auto-process and move to Processed/")
        logger.info("")
        logger.info("Filename tips:")
        logger.info("  - Meeting - Topic.m4a → treated as meeting (generates minutes)")
        logger.info("  - Journal - Topic.m4a → treated as journal entry")
        logger.info("  - Any other name.m4a → treated as journal entry")
        logger.info("=" * 60)
        logger.info("")

        # Initialize system
        logger.info("Initializing journaling system...")
        system = PersonalJournalingSystem()

        # Initialize monitor
        monitor = AudioFileMonitor(inbox_folder, processed_folder)

        # Create callback that includes system reference
        def on_new_file(file_path):
            process_audio_file(system, file_path)

        # Check for pending files first
        logger.info("Checking for pending files...")
        monitor.process_once(on_new_file)

        # Start watching (continuous)
        logger.info("File monitor started. Watching for new audio files...")
        logger.info("Press Ctrl+C to stop.\n")

        monitor.watch(on_new_file, poll_interval=5, continuous=True)

        return True

    except KeyboardInterrupt:
        logger.info("\nFile monitor stopped")
        return True
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
