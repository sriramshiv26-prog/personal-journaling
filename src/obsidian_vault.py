"""Obsidian Vault Sync Engine for Personal Journaling

Manages Obsidian vault structure, file generation, and wikilink relationships.
Handles: Folder creation, markdown generation, frontmatter (YAML), linking.
"""

import json
import yaml
from datetime import datetime, date
from pathlib import Path
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
import uuid


@dataclass
class VaultEntry:
    """Represents a single entry in Obsidian vault"""
    id: str  # UUID for permanent linking
    entry_type: str  # "daily_note", "meeting", "voice_journal", "daily_plan", "weekly_review"
    title: str
    content: str  # Markdown body
    date: date
    folder: str  # Relative path in vault (e.g., "00-Daily Notes")
    tags: List[str] = None
    related_entries: List[str] = None  # List of entry IDs to link to

    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.related_entries is None:
            self.related_entries = []

    def get_frontmatter(self) -> Dict:
        """Generate YAML frontmatter for the entry"""
        return {
            "id": self.id,
            "type": self.entry_type,
            "date": self.date.isoformat(),
            "tags": self.tags,
            "related": self.related_entries,
            "created": datetime.now().isoformat(),
        }

    def to_markdown(self) -> str:
        """Convert to markdown with YAML frontmatter"""
        frontmatter = yaml.dump(self.get_frontmatter(), default_flow_style=False)
        return f"---\n{frontmatter}---\n\n{self.content}"


class ObsidianVault:
    """Manage Obsidian vault operations"""

    def __init__(self, vault_path: Path):
        self.vault_path = Path(vault_path).expanduser()
        self._entry_cache = {}  # Track created entries by ID
        self._link_map = {}  # Map entry IDs to file paths for linking

        # Define folder structure
        self.folders = {
            "daily_notes": "00-Daily Notes",
            "meetings": "01-Meetings",
            "voice_journals": "02-Voice Journals",
            "daily_planning": "03-Planning/Daily",
            "weekly_planning": "03-Planning/Weekly",
            "monthly_planning": "03-Planning/Monthly",
            "yearly_planning": "03-Planning/Yearly",
            "insights": "04-Insights",
            "reference": "05-Reference",
            "archive": "06-Archive",
        }

    def initialize_vault(self) -> bool:
        """Create base folder structure in Obsidian vault"""
        try:
            for folder_name in self.folders.values():
                folder_path = self.vault_path / folder_name
                folder_path.mkdir(parents=True, exist_ok=True)

            # Create reference files
            self._create_reference_files()
            return True
        except Exception as e:
            print(f"Error initializing vault: {e}")
            return False

    def _create_reference_files(self) -> None:
        """Create reference files (Goals, Decision Log, Blockers, Themes)"""
        reference_files = {
            "Goals.md": """# Goals

## Active Goals
[Add your active goals here. Link to this file from OKR reviews.]

## Archive
[Completed goals archived here.]
""",
            "Decision Log.md": """# Decision Log

Track all major decisions and outcomes.

## Recent Decisions
[Decisions will be auto-linked from meetings]

## Decision Quality Tracking
- Success rate: X%
- Avg resolution time: X days
""",
            "Blockers.md": """# Active Blockers

Track blocking issues across projects.

## Current Blockers
[Auto-populated from meetings]

## Resolution Log
[Resolved blockers move here]
""",
            "Themes.md": """# Personal Themes

Define the themes that appear in your journaling (Career, Health, Relationships, etc.)

## Your Themes
- Career
- Health
- Relationships
- Learning
- Community

[Customize as needed. These tags appear in reflections and insights.]
""",
        }

        reference_folder = self.vault_path / self.folders["reference"]
        for filename, content in reference_files.items():
            filepath = reference_folder / filename
            if not filepath.exists():
                filepath.write_text(content)

    def create_entry(self, entry: VaultEntry) -> Path:
        """Create and save a vault entry"""
        # Determine folder path
        folder = self.vault_path / entry.folder
        folder.mkdir(parents=True, exist_ok=True)

        # Generate filename
        filename = self._generate_filename(entry)
        filepath = folder / filename

        # Convert entry to markdown
        markdown_content = entry.to_markdown()

        # Write file
        filepath.write_text(markdown_content, encoding="utf-8")

        # Track in cache
        self._entry_cache[entry.id] = entry
        self._link_map[entry.id] = filepath.relative_to(self.vault_path)

        return filepath

    def _generate_filename(self, entry: VaultEntry) -> str:
        """Generate filename based on entry type and date"""
        date_str = entry.date.strftime("%Y-%m-%d")

        filename_map = {
            "daily_note": f"{date_str}.md",
            "daily_plan": f"{date_str} - Daily Plan.md",
            "meeting": f"{date_str} - {entry.title}.md",
            "voice_journal": f"{date_str} - {entry.title}.md",
            "weekly_review": f"W{entry.date.isocalendar()[1]}-{entry.date.isocalendar()[0]} - Review.md",
            "weekly_planning": f"W{entry.date.isocalendar()[1]}-{entry.date.isocalendar()[0]} - Planning.md",
            "monthly_okr": f"{date_str.rsplit('-', 1)[0]} - OKR Review.md",
            "yearly_retrospective": f"{entry.date.year} - Retrospective.md",
        }

        return filename_map.get(entry.entry_type, f"{date_str} - {entry.title}.md")

    def create_wikilink(self, source_id: str, target_id: str, link_text: Optional[str] = None) -> str:
        """Generate a wikilink from source to target entry"""
        if target_id not in self._link_map:
            return ""  # Target entry not found

        target_path = self._link_map[target_id]
        # Remove .md extension and use filename as link target
        target_filename = target_path.name.replace(".md", "")

        if link_text:
            return f"[[{target_filename}|{link_text}]]"
        else:
            return f"[[{target_filename}]]"

    def create_daily_note(self, date_obj: date, mood: int = None, journaled_entries: List[str] = None) -> Path:
        """Create daily note with summary of day"""
        journaled_entries = journaled_entries or []

        content = f"""## Mood Check-In
Current mood: {mood}/10

## Today's Entries
[Auto-populated from meetings + voice journals]

## Action Items Due Today
[Auto-populated from action items]

## Completed Today
[Auto-populated as items are marked done]

## Tomorrow's Focus
[Auto-generated based on upcoming items]
"""

        entry = VaultEntry(
            id=str(uuid.uuid4()),
            entry_type="daily_note",
            title=date_obj.strftime("%Y-%m-%d"),
            content=content,
            date=date_obj,
            folder=self.folders["daily_notes"],
            tags=["daily-note"],
        )

        return self.create_entry(entry)

    def create_meeting_note(
        self,
        title: str,
        date_obj: date,
        decisions: List[str] = None,
        action_items: List[str] = None,
        participants: List[str] = None,
    ) -> Path:
        """Create meeting note with structured content"""
        decisions = decisions or []
        action_items = action_items or []
        participants = participants or []

        content = f"""## Participants
{chr(10).join(f"- {p}" for p in participants)}

## Decisions
{chr(10).join(f"- [ ] {d}" for d in decisions)}

## Action Items
{chr(10).join(f"- [ ] {ai}" for ai in action_items)}

## Notes
[Add meeting notes here]
"""

        entry = VaultEntry(
            id=str(uuid.uuid4()),
            entry_type="meeting",
            title=title,
            content=content,
            date=date_obj,
            folder=self.folders["meetings"],
            tags=["meeting"],
        )

        return self.create_entry(entry)

    def create_voice_journal(
        self,
        title: str,
        date_obj: date,
        transcript: str,
        themes: List[str] = None,
        mood: int = None,
    ) -> Path:
        """Create voice journal entry from transcript"""
        themes = themes or []

        content = f"""## Mood
Current mood: {mood}/10

## Transcript
{transcript}

## Themes
{chr(10).join(f"- #{theme}" for theme in themes)}

## Key Insights
[AI-generated insights from analysis will appear here]
"""

        entry = VaultEntry(
            id=str(uuid.uuid4()),
            entry_type="voice_journal",
            title=title,
            content=content,
            date=date_obj,
            folder=self.folders["voice_journals"],
            tags=["voice-journal"] + [f"#{t}" for t in themes],
        )

        return self.create_entry(entry)

    def create_daily_plan(self, date_obj: date, priorities: List[str] = None) -> Path:
        """Create daily plan for the day"""
        priorities = priorities or []

        content = f"""## Today's Focus
{chr(10).join(f"1. {p}" for p in priorities)}

## Linked Action Items
[Auto-populated from meetings/projects]

## Notes
[Add notes throughout the day]
"""

        entry = VaultEntry(
            id=str(uuid.uuid4()),
            entry_type="daily_plan",
            title=f"{date_obj.strftime('%Y-%m-%d')} Daily Plan",
            content=content,
            date=date_obj,
            folder=self.folders["daily_planning"],
            tags=["daily-plan"],
        )

        return self.create_entry(entry)

    def create_weekly_review(
        self,
        week_num: int,
        year: int,
        what_went_well: List[str] = None,
        blockers: List[str] = None,
        next_week_priorities: List[str] = None,
    ) -> Path:
        """Create weekly review"""
        what_went_well = what_went_well or []
        blockers = blockers or []
        next_week_priorities = next_week_priorities or []

        content = f"""## What Went Well
{chr(10).join(f"- {item}" for item in what_went_well)}

## Blockers & Resolutions
{chr(10).join(f"- {item}" for item in blockers)}

## Next Week Priorities
{chr(10).join(f"1. {item}" for item in next_week_priorities)}

## Pattern Insights
[AI-generated patterns from this week's entries]

## Mood Trend
[Weekly mood progression]
"""

        # Create a date for this week (Monday of the week)
        from datetime import datetime, timedelta
        jan_4 = datetime(year, 1, 4)
        week_one_monday = jan_4 - timedelta(days=jan_4.weekday())
        week_monday = week_one_monday + timedelta(weeks=week_num - 1)

        entry = VaultEntry(
            id=str(uuid.uuid4()),
            entry_type="weekly_review",
            title=f"Week {week_num}, {year} Review",
            content=content,
            date=week_monday.date(),
            folder=self.folders["weekly_planning"],
            tags=["weekly-review"],
        )

        return self.create_entry(entry)

    def get_entry_by_id(self, entry_id: str) -> Optional[VaultEntry]:
        """Retrieve entry from cache"""
        return self._entry_cache.get(entry_id)

    def get_filepath_for_id(self, entry_id: str) -> Optional[Path]:
        """Get filepath for an entry ID"""
        if entry_id in self._link_map:
            return self.vault_path / self._link_map[entry_id]
        return None

    def sync_to_vault(self) -> bool:
        """Ensure all tracked entries exist in vault"""
        try:
            for entry in self._entry_cache.values():
                self.create_entry(entry)
            return True
        except Exception as e:
            print(f"Error syncing to vault: {e}")
            return False
