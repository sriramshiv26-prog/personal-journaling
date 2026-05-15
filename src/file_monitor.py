"""File Monitor - Watch inbox folder for audio files and process them"""

import logging
import time
from pathlib import Path
from typing import Callable, List
from datetime import datetime

logger = logging.getLogger(__name__)


class AudioFileMonitor:
    """Monitor a folder for audio files and trigger processing"""

    SUPPORTED_FORMATS = {'.m4a', '.mp3', '.wav', '.ogg', '.flac'}

    def __init__(self, inbox_folder: Path, processed_folder: Path = None):
        """
        Initialize monitor

        Args:
            inbox_folder: Path to watch for new audio files
            processed_folder: Path to move processed files (optional)
        """
        self.inbox_folder = Path(inbox_folder)
        self.processed_folder = Path(processed_folder) if processed_folder else self.inbox_folder.parent / "Processed"

        # Create folders if needed
        self.inbox_folder.mkdir(parents=True, exist_ok=True)
        self.processed_folder.mkdir(parents=True, exist_ok=True)

        self.processed_files = set()
        logger.info(f"Monitor initialized: {self.inbox_folder}")

    def get_pending_files(self) -> List[Path]:
        """Get list of unprocessed audio files in inbox"""
        if not self.inbox_folder.exists():
            return []

        pending = []
        for file in self.inbox_folder.iterdir():
            if file.is_file() and file.suffix.lower() in self.SUPPORTED_FORMATS:
                if file.name not in self.processed_files:
                    pending.append(file)

        return sorted(pending)

    def mark_processed(self, file_path: Path, move_to_processed: bool = True):
        """Mark file as processed and optionally move it"""
        self.processed_files.add(file_path.name)

        if move_to_processed and file_path.exists():
            try:
                target = self.processed_folder / file_path.name
                file_path.rename(target)
                logger.info(f"Moved to processed: {file_path.name}")
            except Exception as e:
                logger.warning(f"Could not move file: {e}")

    def watch(self, on_new_file: Callable, poll_interval: int = 5, continuous: bool = False):
        """
        Watch folder for new files and call callback

        Args:
            on_new_file: Callback function(file_path) called for each new file
            poll_interval: Seconds between checks
            continuous: If False, process once and exit. If True, keep watching
        """
        logger.info(f"Starting file monitor (interval={poll_interval}s, continuous={continuous})")

        try:
            while True:
                pending = self.get_pending_files()

                if pending:
                    logger.info(f"Found {len(pending)} new file(s)")
                    for file_path in pending:
                        try:
                            logger.info(f"Processing: {file_path.name}")
                            on_new_file(file_path)
                            self.mark_processed(file_path)
                        except Exception as e:
                            logger.error(f"Error processing {file_path.name}: {e}")

                if not continuous:
                    break

                time.sleep(poll_interval)

        except KeyboardInterrupt:
            logger.info("File monitor stopped")

    def process_once(self, on_new_file: Callable):
        """Process any pending files once (non-blocking)"""
        pending = self.get_pending_files()
        for file_path in pending:
            try:
                logger.info(f"Processing: {file_path.name}")
                on_new_file(file_path)
                self.mark_processed(file_path)
            except Exception as e:
                logger.error(f"Error processing {file_path.name}: {e}")
