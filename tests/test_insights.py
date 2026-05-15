"""Tests for Analysis Engines

Tests for: MoodTrendAnalyzer, ThemeAnalyzer, ChallengeDetector, ProductivityAnalyzer
"""

import pytest
from pathlib import Path
from src.insights_generator import (
    MoodTrendAnalyzer,
    ThemeAnalyzer,
    ChallengeDetector,
    ProductivityAnalyzer,
)


class TestMoodTrendAnalyzer:
    """Test mood trend analysis"""

    def test_extract_single_mood(self):
        """Test extracting single mood score"""
        analyzer = MoodTrendAnalyzer()
        entries = [
            {"text": "Current mood: 8/10", "date": "2026-05-13"}
        ]
        result = analyzer.analyze(entries)
        assert result.average_mood == 8.0
        assert result.data_points == 1

    def test_mood_trend_improving(self):
        """Test mood trend detection: improving"""
        analyzer = MoodTrendAnalyzer()
        entries = [
            {"text": "mood: 5/10", "date": "2026-05-08"},
            {"text": "mood: 6/10", "date": "2026-05-09"},
            {"text": "mood: 7/10", "date": "2026-05-10"},
            {"text": "mood: 8/10", "date": "2026-05-11"},
        ]
        result = analyzer.analyze(entries)
        assert result.trend == "improving"
        assert result.average_mood > 0

    def test_mood_trend_declining(self):
        """Test mood trend detection: declining"""
        analyzer = MoodTrendAnalyzer()
        entries = [
            {"text": "mood: 8/10", "date": "2026-05-08"},
            {"text": "mood: 7/10", "date": "2026-05-09"},
            {"text": "mood: 6/10", "date": "2026-05-10"},
            {"text": "mood: 5/10", "date": "2026-05-11"},
        ]
        result = analyzer.analyze(entries)
        assert result.trend == "declining"

    def test_peak_and_low_moods(self):
        """Test peak and low mood detection"""
        analyzer = MoodTrendAnalyzer()
        entries = [
            {"text": "mood: 9/10", "date": "2026-05-10"},
            {"text": "mood: 5/10", "date": "2026-05-11"},
            {"text": "mood: 7/10", "date": "2026-05-12"},
        ]
        result = analyzer.analyze(entries)
        assert result.peak_mood == 9
        assert result.low_mood == 5
        assert "2026-05-10" in result.peak_days
        assert "2026-05-11" in result.low_days

    def test_no_mood_data(self):
        """Test handling of entries with no mood data"""
        analyzer = MoodTrendAnalyzer()
        entries = [{"text": "Had a good day", "date": "2026-05-13"}]
        result = analyzer.analyze(entries)
        assert result.data_points == 0
        assert result.trend == "unknown"


class TestThemeAnalyzer:
    """Test theme/tag analysis"""

    def test_extract_single_tag(self):
        """Test extracting single tag"""
        analyzer = ThemeAnalyzer()
        entries = [
            {"text": "Great day at work #career", "date": "2026-05-13"}
        ]
        result = analyzer.analyze(entries)
        assert "career" in result.theme_frequency
        assert result.total_unique_themes == 1

    def test_multiple_tags(self):
        """Test extracting multiple tags"""
        analyzer = ThemeAnalyzer()
        entries = [
            {"text": "Gym + healthy meal #health #wellness", "date": "2026-05-13"}
        ]
        result = analyzer.analyze(entries)
        assert len(result.theme_frequency) >= 2
        assert "health" in result.theme_frequency
        assert "wellness" in result.theme_frequency

    def test_dominant_themes(self):
        """Test dominant theme detection"""
        analyzer = ThemeAnalyzer()
        entries = [
            {"text": "#career", "date": "2026-05-08"},
            {"text": "#career", "date": "2026-05-09"},
            {"text": "#career", "date": "2026-05-10"},
            {"text": "#health", "date": "2026-05-11"},
        ]
        result = analyzer.analyze(entries)
        assert "career" in result.dominant_themes
        assert result.theme_frequency["career"] == 3

    def test_no_tags(self):
        """Test handling of entries with no tags"""
        analyzer = ThemeAnalyzer()
        entries = [{"text": "Just writing without tags", "date": "2026-05-13"}]
        result = analyzer.analyze(entries)
        assert result.total_unique_themes == 0

    def test_tag_trend_increasing(self):
        """Test tag trend detection: increasing"""
        analyzer = ThemeAnalyzer()
        entries = [
            {"text": "#health", "date": "2026-05-08"},
            {"text": "#career", "date": "2026-05-09"},
            {"text": "#health #career #health", "date": "2026-05-10"},
        ]
        result = analyzer.analyze(entries)
        assert result.theme_trends.get("health") in ["increasing", "stable"]


class TestChallengeDetector:
    """Test blocker pattern detection"""

    def test_extract_single_blocker(self):
        """Test extracting single blocker"""
        detector = ChallengeDetector()
        entries = [
            {"text": "Blocker: Too many meetings disrupted focus", "date": "2026-05-13"}
        ]
        result = detector.analyze(entries)
        assert len(result.blockers) > 0

    def test_multiple_blockers(self):
        """Test extracting multiple blockers"""
        detector = ChallengeDetector()
        entries = [
            {"text": "Blocker: Meetings\nChallenge: Fatigue", "date": "2026-05-13"}
        ]
        result = detector.analyze(entries)
        assert len(result.blockers) >= 1

    def test_recurring_blockers(self):
        """Test recurring blocker detection"""
        detector = ChallengeDetector()
        entries = [
            {"text": "Blocker: Interrupted meetings", "date": "2026-05-08"},
            {"text": "Blocker: Interrupted meetings", "date": "2026-05-09"},
            {"text": "Blocker: Different issue", "date": "2026-05-10"},
        ]
        result = detector.analyze(entries)
        assert len(result.high_impact_blockers) >= 1

    def test_resolved_blockers(self):
        """Test resolved blocker detection"""
        detector = ChallengeDetector()
        entries = [
            {"text": "Blocker: Fixed the issue today", "date": "2026-05-13"}
        ]
        result = detector.analyze(entries)
        assert len(result.recently_resolved) >= 1

    def test_no_blockers(self):
        """Test handling of entries with no blockers"""
        detector = ChallengeDetector()
        entries = [{"text": "Great day, no issues", "date": "2026-05-13"}]
        result = detector.analyze(entries)
        assert len(result.blockers) == 0


class TestProductivityAnalyzer:
    """Test productivity metrics"""

    def test_single_entry(self):
        """Test productivity with single entry"""
        analyzer = ProductivityAnalyzer()
        entries = [
            {"text": "This is my journal entry with some content", "date": "2026-05-13"}
        ]
        result = analyzer.analyze(entries)
        assert result.total_entries == 1
        assert result.average_depth > 0

    def test_multiple_entries(self):
        """Test productivity with multiple entries"""
        analyzer = ProductivityAnalyzer()
        entries = [
            {"text": "First entry " * 50, "date": "2026-05-08"},
            {"text": "Second entry " * 50, "date": "2026-05-09"},
            {"text": "Third entry " * 50, "date": "2026-05-10"},
        ]
        result = analyzer.analyze(entries)
        assert result.total_entries == 3
        assert result.total_words > 0
        assert result.journaling_frequency > 0

    def test_consistency_calculation(self):
        """Test consistency percentage"""
        analyzer = ProductivityAnalyzer()
        entries = [
            {"text": "Entry 1", "date": "2026-05-08"},
            {"text": "Entry 2", "date": "2026-05-09"},
            {"text": "Entry 3", "date": "2026-05-10"},
        ]
        result = analyzer.analyze(entries)
        assert 0 <= result.consistency <= 100

    def test_average_depth(self):
        """Test average entry depth calculation"""
        analyzer = ProductivityAnalyzer()
        entries = [
            {"text": "short", "date": "2026-05-08"},
            {"text": "much longer entry with more words", "date": "2026-05-09"},
        ]
        result = analyzer.analyze(entries)
        assert result.average_depth > 0

    def test_empty_entries(self):
        """Test handling of empty entry list"""
        analyzer = ProductivityAnalyzer()
        entries = []
        result = analyzer.analyze(entries)
        assert result.total_entries == 0
        assert result.journaling_frequency == 0


@pytest.fixture
def sample_week_entries():
    """Sample entries for a week of journaling"""
    return [
        {"text": "mood: 8/10 #career Finished major project", "date": "2026-05-08"},
        {"text": "mood: 7/10 #health Gym session, feeling good", "date": "2026-05-09"},
        {"text": "mood: 6/10 #career Blocker: Too many meetings", "date": "2026-05-10"},
        {"text": "mood: 7/10 #health #wellness Resolved meeting issue", "date": "2026-05-11"},
        {"text": "mood: 8/10 #career #learning New skill learned", "date": "2026-05-12"},
    ]


class TestIntegration:
    """Integration tests using realistic data"""

    def test_full_week_analysis(self, sample_week_entries):
        """Test analyzing full week of entries"""
        mood_analyzer = MoodTrendAnalyzer()
        theme_analyzer = ThemeAnalyzer()
        blocker_detector = ChallengeDetector()
        productivity_analyzer = ProductivityAnalyzer()

        mood = mood_analyzer.analyze(sample_week_entries)
        themes = theme_analyzer.analyze(sample_week_entries)
        blockers = blocker_detector.analyze(sample_week_entries)
        productivity = productivity_analyzer.analyze(sample_week_entries)

        assert mood.average_mood > 0
        assert mood.data_points == 5
        assert len(themes.theme_frequency) > 0
        assert productivity.total_entries == 5

    def test_data_consistency(self, sample_week_entries):
        """Verify data consistency across analyzers"""
        mood_analyzer = MoodTrendAnalyzer()
        productivity_analyzer = ProductivityAnalyzer()

        mood = mood_analyzer.analyze(sample_week_entries)
        productivity = productivity_analyzer.analyze(sample_week_entries)

        assert mood.data_points == productivity.total_entries


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
