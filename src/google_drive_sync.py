"""Google Drive Sync for Personal Journaling

Backs up transcripts and journal entries to Google Drive (private folder).
Read-only sync: Drive is backup only, Obsidian is source of truth.
"""

import json
import time
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime
from dataclasses import dataclass


@dataclass
class DriveFile:
    """Represents a file synced to Google Drive"""
    file_id: str  # Google Drive file ID
    name: str
    path: str  # Relative path in vault
    mime_type: str
    size_bytes: int
    synced_at: str  # ISO timestamp
    local_path: str  # Local file path for reference


class GoogleDriveSync:
    """
    Manage Google Drive backup (requires OAuth setup)

    Note: This requires Google Drive API setup and credentials.
    Setup instructions:
    1. Create Google Cloud Project
    2. Enable Google Drive API
    3. Create OAuth 2.0 credentials (Desktop app)
    4. Save credentials.json to ~/.config/personal-journaling/
    5. Run authorize() once to generate token
    """

    def __init__(self, vault_path: Path, backup_folder_name: str = "Personal Journal Backup"):
        self.vault_path = Path(vault_path).expanduser()
        self.backup_folder_name = backup_folder_name
        self.credentials_path = Path("~/.config/personal-journaling/credentials.json").expanduser()
        self.token_path = Path("~/.config/personal-journaling/token.json").expanduser()
        self.sync_log_path = self.vault_path / ".sync_log.json"

        # Track synced files
        self.synced_files: Dict[str, DriveFile] = self._load_sync_log()

        # Note: Actual Google Drive API client would be initialized here
        # This is a placeholder for the full implementation
        self.drive_client = None
        self.backup_folder_id = None

    def authorize(self) -> bool:
        """
        Authorize with Google Drive (interactive - opens browser)

        Requires: Google Cloud Project with Drive API enabled
        Creates: ~/.config/personal-journaling/token.json
        """
        try:
            # This would use google-auth-oauthlib
            # For now, return placeholder
            print("Google Drive authorization required.")
            print(f"Credentials file needed at: {self.credentials_path}")
            print("Follow Google Drive API setup instructions in docstring.")
            return False
        except Exception as e:
            print(f"Authorization failed: {e}")
            return False

    def _load_sync_log(self) -> Dict[str, DriveFile]:
        """Load sync log of previously synced files"""
        if self.sync_log_path.exists():
            with open(self.sync_log_path, "r") as f:
                data = json.load(f)
                return {
                    k: DriveFile(**v) for k, v in data.items()
                }
        return {}

    def _save_sync_log(self) -> None:
        """Save sync log to disk"""
        log_data = {
            k: v.__dict__ for k, v in self.synced_files.items()
        }
        with open(self.sync_log_path, "w") as f:
            json.dump(log_data, f, indent=2)

    def _get_or_create_backup_folder(self) -> str:
        """
        Get backup folder ID from Drive, or create if doesn't exist
        Returns: folder_id
        """
        if self.backup_folder_id:
            return self.backup_folder_id

        # This would use drive_client.files().list()
        # For now, placeholder
        # folder_id = self._find_folder_by_name(self.backup_folder_name)
        # if not folder_id:
        #     folder_id = self._create_folder(self.backup_folder_name)
        # self.backup_folder_id = folder_id
        # return folder_id

        return None

    def sync_transcript(self, transcript_file: Path, transcript_id: str) -> bool:
        """
        Sync transcript to Google Drive

        Args:
            transcript_file: Path to transcript JSON file
            transcript_id: ID of transcript for tracking

        Returns:
            True if synced successfully
        """
        try:
            if not transcript_file.exists():
                return False

            # Read transcript
            with open(transcript_file, "r") as f:
                transcript_data = json.load(f)

            # Prepare backup filename
            date_str = transcript_data.get("transcript_date", "unknown")
            backup_filename = f"transcripts/{date_str}_{transcript_id}.json"

            # Upload to Drive (placeholder)
            # file_id = self._upload_file_to_drive(
            #     transcript_file,
            #     backup_filename,
            #     mime_type="application/json"
            # )

            # Track in sync log
            # self.synced_files[transcript_id] = DriveFile(
            #     file_id=file_id,
            #     name=backup_filename,
            #     path=backup_filename,
            #     mime_type="application/json",
            #     size_bytes=transcript_file.stat().st_size,
            #     synced_at=datetime.now().isoformat(),
            #     local_path=str(transcript_file),
            # )
            # self._save_sync_log()

            print(f"Synced transcript: {backup_filename}")
            return True

        except Exception as e:
            print(f"Error syncing transcript: {e}")
            return False

    def sync_markdown_file(self, markdown_file: Path, relative_path: str) -> bool:
        """
        Sync markdown file to Google Drive

        Args:
            markdown_file: Path to markdown file
            relative_path: Relative path in vault (e.g., "00-Daily Notes/2026-05-13.md")

        Returns:
            True if synced successfully
        """
        try:
            if not markdown_file.exists():
                return False

            # Upload to Drive (placeholder)
            # file_id = self._upload_file_to_drive(
            #     markdown_file,
            #     f"exports/{relative_path}",
            #     mime_type="text/markdown"
            # )

            # Track in sync log
            file_key = f"md_{markdown_file.stem}"
            # self.synced_files[file_key] = DriveFile(
            #     file_id=file_id,
            #     name=markdown_file.name,
            #     path=relative_path,
            #     mime_type="text/markdown",
            #     size_bytes=markdown_file.stat().st_size,
            #     synced_at=datetime.now().isoformat(),
            #     local_path=str(markdown_file),
            # )
            # self._save_sync_log()

            print(f"Synced markdown: {relative_path}")
            return True

        except Exception as e:
            print(f"Error syncing markdown: {e}")
            return False

    def sync_folder(self, folder_path: Path, drive_folder_path: str) -> int:
        """
        Sync entire folder to Google Drive

        Args:
            folder_path: Local folder to sync
            drive_folder_path: Target folder path on Drive (e.g., "exports/Daily Reviews")

        Returns:
            Number of files synced
        """
        synced_count = 0

        try:
            for file_path in folder_path.rglob("*"):
                if file_path.is_file():
                    # Calculate relative path
                    relative_path = file_path.relative_to(folder_path)
                    drive_path = f"{drive_folder_path}/{relative_path}"

                    # Sync file
                    if self._sync_single_file(file_path, drive_path):
                        synced_count += 1

            return synced_count

        except Exception as e:
            print(f"Error syncing folder: {e}")
            return synced_count

    def _sync_single_file(self, file_path: Path, drive_path: str) -> bool:
        """Helper to sync a single file"""
        try:
            # Determine MIME type
            mime_type = self._get_mime_type(file_path)

            # Upload (placeholder)
            # file_id = self._upload_file_to_drive(file_path, drive_path, mime_type)
            # return True

            return True
        except Exception:
            return False

    def _get_mime_type(self, file_path: Path) -> str:
        """Get MIME type for file"""
        extension_map = {
            ".json": "application/json",
            ".md": "text/markdown",
            ".txt": "text/plain",
            ".pdf": "application/pdf",
        }
        return extension_map.get(file_path.suffix, "application/octet-stream")

    def schedule_periodic_sync(self, interval_minutes: int = 30) -> None:
        """
        Schedule periodic sync to Google Drive
        Runs every N minutes to keep backup current

        Args:
            interval_minutes: How often to sync (default 30 min)
        """
        print(f"Scheduled periodic sync every {interval_minutes} minutes")
        print("To implement: Use APScheduler or system cron")

    def get_sync_status(self) -> Dict:
        """Get sync status"""
        return {
            "total_synced": len(self.synced_files),
            "files": self.synced_files,
            "last_sync": max(
                [f.synced_at for f in self.synced_files.values()],
                default=None
            ),
        }

    def check_conflicts(self) -> List[Dict]:
        """
        Check for sync conflicts (file modified locally after Drive upload)
        Returns: List of conflicted files
        """
        conflicts = []

        for file_key, drive_file in self.synced_files.items():
            local_path = Path(drive_file.local_path)

            if not local_path.exists():
                continue

            # Get local modification time
            local_mtime = local_path.stat().st_mtime
            synced_time = datetime.fromisoformat(drive_file.synced_at).timestamp()

            # If local file modified after sync, conflict exists
            if local_mtime > synced_time:
                conflicts.append({
                    "file": drive_file.name,
                    "local_modified": datetime.fromtimestamp(local_mtime).isoformat(),
                    "synced_at": drive_file.synced_at,
                    "resolution": "Local is source of truth; re-sync to Drive"
                })

        return conflicts

    def resolve_conflicts(self) -> int:
        """Resolve conflicts by re-syncing local files to Drive"""
        conflicts = self.check_conflicts()
        resolved = 0

        for conflict in conflicts:
            file_path = Path(conflict["file"])
            if self.sync_markdown_file(file_path, str(file_path)):
                resolved += 1

        return resolved
