"""Automated Workflow Generation

Auto-generates weekly reviews and monthly OKRs from daily journal data.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class WeeklyAutoAggregator:
    """Auto-generate weekly review from daily entries"""

    def auto_generate_weekly_review(
        self,
        vault_path: Path,
        week_ending: Optional[datetime] = None,
    ) -> str:
        """
        Auto-generate weekly review markdown

        Args:
            vault_path: Path to Obsidian vault
            week_ending: Date of week ending (default: today)

        Returns:
            Markdown weekly review content
        """
        if week_ending is None:
            week_ending = datetime.now()

        week_start = week_ending - timedelta(days=6)
        daily_notes_path = vault_path / "00-Daily Notes"

        entries = self._load_week_entries(daily_notes_path, week_start, week_ending)

        if not entries:
            logger.warning("No entries found for the week")
            return ""

        highlights = self._aggregate_daily_highlights(entries)
        blockers = self._aggregate_daily_blockers(entries)
        action_items = self._get_action_items(entries)

        review = self._format_weekly_review(
            week_start, week_ending, highlights, blockers, action_items
        )

        return review

    def _load_week_entries(
        self, daily_notes_path: Path, start_date: datetime, end_date: datetime
    ) -> List[Dict]:
        """Load all daily notes for the week"""
        entries = []
        current_date = start_date

        while current_date <= end_date:
            date_str = current_date.strftime("%Y-%m-%d")
            note_file = daily_notes_path / f"{date_str}.md"

            if note_file.exists():
                try:
                    content = note_file.read_text()
                    entries.append({"date": date_str, "text": content})
                except Exception as e:
                    logger.warning(f"Could not read {note_file}: {e}")

            current_date += timedelta(days=1)

        return entries

    def _aggregate_daily_highlights(self, entries: List[Dict]) -> List[str]:
        """Extract positive/highlight sections from entries"""
        highlights = []

        keywords = ["highlight", "win", "success", "positive", "good", "accomplished"]

        for entry in entries:
            text = entry.get("text", "").lower()
            lines = text.split("\n")

            for i, line in enumerate(lines):
                if any(kw in line for kw in keywords):
                    highlight = line.strip()
                    if highlight and not highlight.startswith("#"):
                        highlights.append(highlight)

        return highlights[:10]

    def _aggregate_daily_blockers(self, entries: List[Dict]) -> List[str]:
        """Extract blocker/challenge sections from entries"""
        blockers = []

        keywords = ["blocker", "challenge", "obstacle", "stuck", "problem", "difficult"]

        for entry in entries:
            text = entry.get("text", "").lower()
            lines = text.split("\n")

            for i, line in enumerate(lines):
                if any(kw in line for kw in keywords):
                    blocker = line.strip()
                    if blocker and not blocker.startswith("#"):
                        blockers.append(blocker)

        return blockers[:10]

    def _get_action_items(self, entries: List[Dict]) -> List[Dict]:
        """Extract action items from entries"""
        action_items = []

        for entry in entries:
            text = entry.get("text", "")

            lines = text.split("\n")
            for line in lines:
                line = line.strip()

                if line.startswith("- [ ]"):
                    item = line.replace("- [ ]", "").strip()
                    if item:
                        action_items.append({"item": item, "done": False})
                elif line.startswith("- [x]"):
                    item = line.replace("- [x]", "").strip()
                    if item:
                        action_items.append({"item": item, "done": True})

        return action_items[:15]

    def _format_weekly_review(
        self,
        week_start: datetime,
        week_end: datetime,
        highlights: List[str],
        blockers: List[str],
        action_items: List[Dict],
    ) -> str:
        """Format weekly review as markdown"""
        week_str = week_start.strftime("%Y-W%U")

        md = f"""# Weekly Review — {week_str}

**Week:** {week_start.strftime('%b %d')} - {week_end.strftime('%b %d, %Y')}

## What Went Well

{chr(10).join([f"- {h}" for h in highlights]) if highlights else "- No highlights recorded"}

## Key Challenges

{chr(10).join([f"- {b}" for b in blockers]) if blockers else "- No major blockers"}

## Action Items

| Item | Status |
|------|--------|
{chr(10).join([f"| {ai['item'][:50]} | {'✓' if ai['done'] else '○'} |" for ai in action_items])}

## Reflection

- What patterns did you notice?
- What could you improve next week?
- Progress toward quarterly goals?

---
*Auto-generated from daily notes*
"""
        return md


class MonthlyOKRAutomation:
    """Auto-generate monthly OKR review"""

    def auto_generate_monthly_okr(
        self,
        vault_path: Path,
        month_date: Optional[datetime] = None,
    ) -> str:
        """
        Auto-generate monthly OKR review

        Args:
            vault_path: Path to Obsidian vault
            month_date: Date in month (default: today)

        Returns:
            Markdown monthly OKR content
        """
        if month_date is None:
            month_date = datetime.now()

        month_start = month_date.replace(day=1)
        if month_date.month == 12:
            month_end = datetime(month_date.year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = (month_date.replace(month=month_date.month + 1, day=1)) - timedelta(
                days=1
            )

        weekly_reviews = self._load_monthly_reviews(vault_path, month_start, month_end)

        active_goals = self._get_monthly_goals(vault_path)
        completed_goals = self._get_completed_goals(vault_path)
        total_goals = self._get_total_goals(vault_path)

        okr_review = self._format_monthly_okr(
            month_date, active_goals, completed_goals, total_goals, weekly_reviews
        )

        return okr_review

    def _load_monthly_reviews(
        self, vault_path: Path, month_start: datetime, month_end: datetime
    ) -> List[str]:
        """Load weekly reviews from the month"""
        reviews = []
        planning_path = vault_path / "03-Planning" / "Weekly"

        if planning_path.exists():
            for review_file in planning_path.glob("*.md"):
                try:
                    content = review_file.read_text()
                    reviews.append(content[:200])
                except Exception as e:
                    logger.warning(f"Could not read {review_file}: {e}")

        return reviews

    def _get_monthly_goals(self, vault_path: Path) -> List[str]:
        """Get active goals for this month"""
        goals_file = vault_path / "Goals.md"

        if not goals_file.exists():
            return []

        goals = []
        try:
            content = goals_file.read_text()
            for line in content.split("\n"):
                if line.startswith("- [ ]"):
                    goal = line.replace("- [ ]", "").strip()
                    if goal:
                        goals.append(goal)
        except Exception as e:
            logger.error(f"Could not read goals: {e}")

        return goals[:10]

    def _get_completed_goals(self, vault_path: Path) -> List[str]:
        """Get completed goals"""
        goals_file = vault_path / "Goals.md"

        if not goals_file.exists():
            return []

        completed = []
        try:
            content = goals_file.read_text()
            for line in content.split("\n"):
                if line.startswith("- [x]"):
                    goal = line.replace("- [x]", "").strip()
                    if goal:
                        completed.append(goal)
        except Exception as e:
            logger.error(f"Could not read goals: {e}")

        return completed

    def _get_total_goals(self, vault_path: Path) -> int:
        """Get total goals count"""
        goals_file = vault_path / "Goals.md"

        if not goals_file.exists():
            return 0

        try:
            content = goals_file.read_text()
            total = len([line for line in content.split("\n") if line.startswith("- [")])
            return total
        except Exception as e:
            logger.error(f"Could not count goals: {e}")
            return 0

    def _format_monthly_okr(
        self,
        month_date: datetime,
        active_goals: List[str],
        completed_goals: List[str],
        total_goals: int,
        weekly_reviews: List[str],
    ) -> str:
        """Format monthly OKR review as markdown"""
        month_str = month_date.strftime("%B %Y")

        md = f"""# Monthly OKR Review — {month_str}

## Goal Status

- **Total Goals:** {total_goals}
- **Completed:** {len(completed_goals)}
- **Active:** {len(active_goals)}
- **Completion Rate:** {(len(completed_goals) / total_goals * 100) if total_goals > 0 else 0:.0f}%

## Active Goals

{chr(10).join([f"- [ ] {g}" for g in active_goals]) if active_goals else "- No active goals"}

## Completed This Month

{chr(10).join([f"- [x] {g}" for g in completed_goals]) if completed_goals else "- No goals completed"}

## Weekly Summaries

{len(weekly_reviews)} weeks reviewed

## Key Insights

- Progress vs expectations?
- What accelerated progress?
- What slowed progress?
- Adjust for next month?

## Next Month Planning

- Refine active goals
- Add new objectives
- Eliminate low-impact goals
- Schedule weekly reviews

---
*Auto-generated from weekly reviews and goals*
"""
        return md
