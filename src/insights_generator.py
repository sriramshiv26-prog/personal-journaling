"""Analysis Engines for Journaling Insights

Extracts patterns and trends from vault entries:
- Mood trends (trajectory, peak/low days)
- Theme distribution (what you care about)
- Blocker patterns (recurring challenges)
- Productivity metrics (consistency, depth)
"""

import logging
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import Counter
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class MoodTrend:
    """Mood analysis result"""
    average_mood: float
    trend: str  # 'improving', 'stable', 'declining'
    peak_mood: float
    low_mood: float
    peak_days: List[str]
    low_days: List[str]
    data_points: int


@dataclass
class ThemeAnalysis:
    """Theme analysis result"""
    theme_frequency: Dict[str, int]
    dominant_themes: List[str]
    underrepresented_themes: List[str]
    theme_trends: Dict[str, str]  # theme -> 'increasing', 'stable', 'decreasing'
    total_unique_themes: int


@dataclass
class ChallengeAnalysis:
    """Blocker/challenge analysis result"""
    blockers: Dict[str, int]
    blocker_trends: Dict[str, str]
    high_impact_blockers: List[Tuple[str, int]]
    recently_resolved: List[str]
    recurring_blockers: List[str]


@dataclass
class ProductivityMetrics:
    """Productivity analysis result"""
    journaling_frequency: float  # entries per week
    average_depth: float  # avg words per entry
    consistency: float  # % of target days journaled
    completion_rate: float  # % of entries completed vs started
    total_entries: int
    total_words: int
    date_range: str


class MoodTrendAnalyzer:
    """Extract and analyze mood trends from entries"""

    MOOD_PATTERN = r"mood:\s*(\d+)/10|feeling:\s*(\d+)/10|current mood:\s*(\d+)/10"

    def analyze(self, entries: List[Dict]) -> MoodTrend:
        """
        Analyze mood trends from journal entries

        Args:
            entries: List of entry dicts with 'text' and 'date' fields

        Returns:
            MoodTrend with statistics and trends
        """
        moods = []
        mood_by_date = {}

        for entry in entries:
            text = entry.get("text", "").lower()
            date = entry.get("date", "")

            matches = re.findall(self.MOOD_PATTERN, text)
            if matches:
                mood_value = next(m for m in matches[0] if m)
                mood_value = int(mood_value)
                moods.append(mood_value)
                mood_by_date[date] = mood_value

        if not moods:
            logger.warning("No mood data found in entries")
            return MoodTrend(
                average_mood=0,
                trend="unknown",
                peak_mood=0,
                low_mood=0,
                peak_days=[],
                low_days=[],
                data_points=0,
            )

        average = sum(moods) / len(moods)
        peak = max(moods)
        low = min(moods)

        peak_days = [d for d, m in mood_by_date.items() if m == peak]
        low_days = [d for d, m in mood_by_date.items() if m == low]

        trend = self._calculate_trend(moods)

        return MoodTrend(
            average_mood=round(average, 2),
            trend=trend,
            peak_mood=peak,
            low_mood=low,
            peak_days=peak_days,
            low_days=low_days,
            data_points=len(moods),
        )

    def _calculate_trend(self, moods: List[int]) -> str:
        """Determine if mood is improving, stable, or declining"""
        if len(moods) < 2:
            return "insufficient_data"

        first_half = sum(moods[: len(moods) // 2]) / (len(moods) // 2 + 1)
        second_half = sum(moods[len(moods) // 2 :]) / (len(moods) - len(moods) // 2 + 1)

        diff = second_half - first_half
        if abs(diff) < 0.5:
            return "stable"
        elif diff > 0:
            return "improving"
        else:
            return "declining"


class ThemeAnalyzer:
    """Analyze theme/tag distribution"""

    TAG_PATTERN = r"#(\w+)"

    def analyze(self, entries: List[Dict]) -> ThemeAnalysis:
        """
        Analyze theme distribution from tags in entries

        Args:
            entries: List of entry dicts with 'text' field

        Returns:
            ThemeAnalysis with frequency and trends
        """
        all_tags = []
        tag_by_date = {}

        for entry in entries:
            text = entry.get("text", "")
            date = entry.get("date", "")

            tags = re.findall(self.TAG_PATTERN, text, re.IGNORECASE)
            tags = [t.lower() for t in tags]
            all_tags.extend(tags)

            if tags:
                tag_by_date[date] = tags

        if not all_tags:
            logger.warning("No tags found in entries")
            return ThemeAnalysis(
                theme_frequency={},
                dominant_themes=[],
                underrepresented_themes=[],
                theme_trends={},
                total_unique_themes=0,
            )

        frequency = dict(Counter(all_tags))
        sorted_themes = sorted(frequency.items(), key=lambda x: x[1], reverse=True)
        dominant = [t for t, _ in sorted_themes[:3]]
        underrep = [t for t, c in sorted_themes if c == 1]

        trends = {tag: self._calculate_tag_trend(tag, tag_by_date) for tag in frequency}

        return ThemeAnalysis(
            theme_frequency=frequency,
            dominant_themes=dominant,
            underrepresented_themes=underrep,
            theme_trends=trends,
            total_unique_themes=len(frequency),
        )

    def _calculate_tag_trend(self, tag: str, tag_by_date: Dict) -> str:
        """Determine if tag usage is increasing, stable, or decreasing"""
        dates = sorted(tag_by_date.keys())
        tag_appearances = [1 if tag in tag_by_date[d] else 0 for d in dates]

        if len(tag_appearances) < 2:
            return "insufficient_data"

        first_half = sum(tag_appearances[: len(tag_appearances) // 2])
        second_half = sum(tag_appearances[len(tag_appearances) // 2 :])

        if first_half == second_half:
            return "stable"
        elif second_half > first_half:
            return "increasing"
        else:
            return "decreasing"


class ChallengeDetector:
    """Detect blocker patterns from entries"""

    BLOCKER_SECTIONS = r"(?:blocker|challenge|obstacle|blocked|stuck|problem).*?:(.+?)(?=\n\n|\Z)"
    RESOLVE_KEYWORDS = ["resolved", "fixed", "solved", "overcome", "cleared"]

    def analyze(self, entries: List[Dict]) -> ChallengeAnalysis:
        """
        Detect blocker patterns from entries

        Args:
            entries: List of entry dicts with 'text' field

        Returns:
            ChallengeAnalysis with blocker patterns
        """
        blockers_found = []
        resolved_blockers = []

        for entry in entries:
            text = entry.get("text", "")
            date = entry.get("date", "")

            sections = re.findall(self.BLOCKER_SECTIONS, text, re.IGNORECASE | re.DOTALL)
            for section in sections:
                blocker_text = section.lower()

                is_resolved = any(
                    keyword in blocker_text for keyword in self.RESOLVE_KEYWORDS
                )
                if is_resolved:
                    resolved_blockers.append(blocker_text)
                else:
                    blockers_found.append(blocker_text)

        blocker_freq = dict(Counter(self._extract_keywords(blockers_found)))
        high_impact = sorted(blocker_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        recurring = [b for b, c in blocker_freq.items() if c >= 2]

        return ChallengeAnalysis(
            blockers=blocker_freq,
            blocker_trends={b: "ongoing" for b in blocker_freq},
            high_impact_blockers=high_impact,
            recently_resolved=resolved_blockers[-5:],
            recurring_blockers=recurring,
        )

    def _extract_keywords(self, texts: List[str]) -> List[str]:
        """Extract key phrases from blocker texts"""
        keywords = []
        for text in texts:
            words = text.split()
            if words:
                phrase = " ".join(words[:3])
                keywords.append(phrase)
        return keywords


class ProductivityAnalyzer:
    """Analyze journaling productivity and consistency"""

    def analyze(self, entries: List[Dict], start_date: Optional[str] = None) -> ProductivityMetrics:
        """
        Analyze productivity metrics

        Args:
            entries: List of entry dicts with 'text' and 'date' fields
            start_date: Optional start date for baseline (default: 30 days ago)

        Returns:
            ProductivityMetrics with frequency and consistency
        """
        if not entries:
            return ProductivityMetrics(
                journaling_frequency=0,
                average_depth=0,
                consistency=0,
                completion_rate=0,
                total_entries=0,
                total_words=0,
                date_range="",
            )

        dates = sorted(set(e.get("date", "") for e in entries if e.get("date")))
        if not dates:
            dates = ["unknown"]

        date_range = f"{dates[0]} to {dates[-1]}" if dates else "unknown"

        total_entries = len(entries)
        total_words = sum(len(e.get("text", "").split()) for e in entries)
        avg_depth = total_words / total_entries if total_entries > 0 else 0

        try:
            first_date = datetime.strptime(dates[0], "%Y-%m-%d")
            last_date = datetime.strptime(dates[-1], "%Y-%m-%d")
            days_diff = max(1, (last_date - first_date).days)
            frequency = (total_entries / days_diff) * 7
        except (ValueError, IndexError):
            frequency = 0

        target_days = 7
        actual_days = len(dates)
        consistency = (actual_days / target_days) * 100 if target_days > 0 else 0

        return ProductivityMetrics(
            journaling_frequency=round(frequency, 2),
            average_depth=round(avg_depth, 0),
            consistency=round(min(100, consistency), 1),
            completion_rate=min(100, (total_words / 3500) * 100) if total_words > 0 else 0,
            total_entries=total_entries,
            total_words=total_words,
            date_range=date_range,
        )
