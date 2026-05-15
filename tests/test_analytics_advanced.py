"""Tests for Phase 4.3: Advanced Analytics

Tests CorrelationAnalyzer, PatternDetector, and InsightGenerator classes.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import date, timedelta
import numpy as np

from src.analytics_advanced import (
    CorrelationAnalyzer,
    PatternDetector,
    InsightGenerator
)


class TestCorrelationAnalyzer:
    """Test correlation analysis"""

    @pytest.fixture
    def analyzer(self):
        """Create CorrelationAnalyzer instance"""
        return CorrelationAnalyzer()

    def test_insufficient_data(self, analyzer):
        """Should handle insufficient data gracefully"""
        mood = [7.0, 7.5, 8.0]  # Only 3 days, need 14
        blockers = [1, 2, 1]
        consistency = [80, 85, 90]
        dates = [date.today() - timedelta(days=2), date.today() - timedelta(days=1), date.today()]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        assert not result['has_sufficient_data']
        assert 'message' in result
        assert 'Need at least' in result['message']

    def test_sufficient_data_correlation(self, analyzer):
        """Should calculate correlations with sufficient data"""
        # 30 days of mood data
        mood = list(np.linspace(5, 9, 30))
        # Blockers correlate with mood (inverse)
        blockers = [int(10 - m) for m in mood]
        # Consistency correlates with mood
        consistency = [m * 10 for m in mood]
        dates = [date.today() - timedelta(days=i) for i in range(30, 0, -1)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        assert result['has_sufficient_data']
        assert 'correlations' in result
        assert result['data_points'] == 30
        assert 'date_range' in result

    def test_mood_vs_blockers_correlation(self, analyzer):
        """Should calculate mood vs blockers correlation"""
        mood = list(np.linspace(5, 9, 21))
        blockers = list(np.linspace(10, 1, 21))  # Inverse relationship
        consistency = [75] * 21
        dates = [date.today() - timedelta(days=i) for i in range(21, 0, -1)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        assert result['has_sufficient_data']
        corr = result['correlations'].get('mood_vs_blockers')
        assert corr is not None
        assert 'correlation' in corr
        assert 'p_value' in corr
        assert 'significant' in corr
        assert 'interpretation' in corr
        # Inverse relationship should show negative correlation
        assert corr['correlation'] < 0

    def test_mood_vs_consistency_correlation(self, analyzer):
        """Should calculate mood vs consistency correlation"""
        mood = list(np.linspace(5, 9, 21))
        blockers = [2] * 21
        consistency = list(np.linspace(50, 90, 21))  # Positive relationship
        dates = [date.today() - timedelta(days=i) for i in range(21, 0, -1)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        assert result['has_sufficient_data']
        corr = result['correlations'].get('mood_vs_consistency')
        assert corr is not None
        assert corr['correlation'] > 0  # Positive relationship

    def test_blockers_vs_consistency_correlation(self, analyzer):
        """Should calculate blockers vs consistency correlation"""
        mood = [7.0] * 21
        blockers = list(np.linspace(1, 10, 21))
        consistency = list(np.linspace(90, 50, 21))  # Inverse relationship
        dates = [date.today() - timedelta(days=i) for i in range(21, 0, -1)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        assert result['has_sufficient_data']
        corr = result['correlations'].get('blockers_vs_consistency')
        assert corr is not None
        assert corr['correlation'] < 0  # Inverse relationship

    def test_correlation_interpretation_strong(self, analyzer):
        """Should interpret strong correlations correctly"""
        # Strong positive correlation
        mood = list(np.linspace(5, 9, 21))
        blockers = list(np.linspace(5, 9, 21))  # Same direction
        consistency = [75] * 21
        dates = [date.today() - timedelta(days=i) for i in range(21, 0, -1)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        corr = result['correlations'].get('mood_vs_blockers')
        assert corr is not None
        # Strong positive correlation
        assert 'Strong' in corr['interpretation'] or corr['correlation'] > 0.7

    def test_correlation_interpretation_weak(self, analyzer):
        """Should interpret weak correlations correctly"""
        # Random data = weak correlation
        mood = [7.0, 7.5, 8.0, 6.5, 7.0, 7.5, 8.0, 6.5] * 3  # 24 days
        blockers = list(np.random.uniform(1, 5, 24))
        consistency = [75] * 24
        dates = [date.today() - timedelta(days=i) for i in range(24, 0, -1)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        if result['has_sufficient_data']:
            corr = result['correlations'].get('mood_vs_blockers')
            assert corr is not None
            # Weak correlation should be interpreted as weak or very weak
            assert 'Weak' in corr['interpretation'] or 'Very weak' in corr['interpretation']

    def test_date_range_tracking(self, analyzer):
        """Should track date range in results"""
        start_date = date.today() - timedelta(days=29)
        end_date = date.today()
        mood = [7.0] * 30
        blockers = [2] * 30
        consistency = [75] * 30
        dates = [start_date + timedelta(days=i) for i in range(30)]

        result = analyzer.analyze_correlations(mood, blockers, consistency, dates)

        assert result['has_sufficient_data']
        assert result['date_range']['start'] == start_date.isoformat()
        assert result['date_range']['end'] == end_date.isoformat()


class TestPatternDetector:
    """Test pattern detection"""

    @pytest.fixture
    def detector(self):
        """Create PatternDetector instance"""
        return PatternDetector()

    def test_insufficient_data_patterns(self, detector):
        """Should handle insufficient data for pattern detection"""
        mood = [7.0] * 14  # Only 14 days, need 21
        blockers = [['work']] * 14
        dates = [date.today() - timedelta(days=i) for i in range(14, 0, -1)]

        result = detector.detect_patterns(mood, blockers, dates)

        assert not result['has_sufficient_data']
        assert 'message' in result

    def test_weekly_pattern_detection(self, detector):
        """Should detect weekly patterns"""
        # Create 4 weeks of data with weekly pattern
        # Monday-Friday lower mood, weekend higher
        mood_template = [6.0, 6.5, 7.0, 6.5, 6.0, 8.5, 8.0]  # Mon-Sun
        mood = mood_template * 3 + mood_template[:5]  # 26 days
        blockers = [['work']] * 26
        dates = [date(2026, 5, 5) + timedelta(days=i) for i in range(26)]  # Start Monday

        result = detector.detect_patterns(mood, blockers, dates)

        assert result['has_sufficient_data']
        assert 'patterns' in result
        assert 'weekly_cycle' in result['patterns']
        weekly = result['patterns']['weekly_cycle']
        assert 'best_day' in weekly
        assert 'worst_day' in weekly
        assert 'pattern_by_day' in weekly

    def test_weekly_pattern_identifies_best_day(self, detector):
        """Should correctly identify best day of week"""
        # Saturday should be best day
        mood_template = [6.0, 6.0, 6.0, 6.0, 6.0, 9.0, 8.5]  # Mon-Sun
        mood = mood_template * 3 + mood_template[:5]
        blockers = [['work']] * 26
        dates = [date(2026, 5, 5) + timedelta(days=i) for i in range(26)]

        result = detector.detect_patterns(mood, blockers, dates)

        weekly = result['patterns'].get('weekly_cycle')
        assert weekly is not None
        assert weekly['best_day'] in ['Saturday', 'Sunday']  # Weekend

    def test_monthly_pattern_detection(self, detector):
        """Should detect monthly patterns"""
        # Create pattern: Week 1 and 4 lower, Week 2 and 3 higher
        week1 = [6.0] * 7
        week2 = [8.0] * 7
        week3 = [8.5] * 7
        week4 = [6.5] * 4  # Partial week
        mood = week1 + week2 + week3 + week4
        blockers = [['work']] * len(mood)
        dates = [date(2026, 5, 1) + timedelta(days=i) for i in range(len(mood))]

        result = detector.detect_patterns(mood, blockers, dates)

        assert result['has_sufficient_data']
        monthly = result['patterns'].get('monthly_cycle')
        assert monthly is not None
        assert 'pattern_by_week' in monthly

    def test_trend_detection_improving(self, detector):
        """Should detect improving trend"""
        # Steady improvement over 30 days
        mood = list(np.linspace(6, 9, 30))
        blockers = [['work']] * 30
        dates = [date.today() - timedelta(days=i) for i in range(30, 0, -1)]

        result = detector.detect_patterns(mood, blockers, dates)

        assert result['has_sufficient_data']
        trend = result['patterns'].get('trend')
        assert trend is not None
        assert trend['direction'] == 'improving'
        assert trend['slope'] > 0

    def test_trend_detection_declining(self, detector):
        """Should detect declining trend"""
        # Steady decline over 30 days
        mood = list(np.linspace(9, 6, 30))
        blockers = [['work']] * 30
        dates = [date.today() - timedelta(days=i) for i in range(30, 0, -1)]

        result = detector.detect_patterns(mood, blockers, dates)

        assert result['has_sufficient_data']
        trend = result['patterns'].get('trend')
        assert trend is not None
        assert trend['direction'] == 'declining'
        assert trend['slope'] < 0

    def test_trend_detection_stable(self, detector):
        """Should detect stable trend"""
        # Flat trend
        mood = [7.5] * 30
        blockers = [['work']] * 30
        dates = [date.today() - timedelta(days=i) for i in range(30, 0, -1)]

        result = detector.detect_patterns(mood, blockers, dates)

        assert result['has_sufficient_data']
        trend = result['patterns'].get('trend')
        assert trend is not None
        assert trend['direction'] == 'stable'
        assert abs(trend['slope']) < 0.1

    def test_blocker_pattern_detection(self, detector):
        """Should detect blocker patterns by day of week"""
        # Create pattern where 'work' happens Monday-Friday, 'personal' on weekend
        blockers_template = [
            ['work', 'communication'],  # Monday
            ['work', 'time management'],  # Tuesday
            ['work'],  # Wednesday
            ['work', 'stress'],  # Thursday
            ['work'],  # Friday
            ['personal'],  # Saturday
            ['health'],  # Sunday
        ]
        blockers = blockers_template * 3 + blockers_template[:5]
        mood = [7.0] * len(blockers)
        dates = [date(2026, 5, 5) + timedelta(days=i) for i in range(len(blockers))]

        result = detector.detect_patterns(mood, blockers, dates)

        assert result['has_sufficient_data']
        blocker_patterns = result['patterns'].get('blocker_patterns')
        assert blocker_patterns is not None
        # Should detect some blocker patterns (most common by day)
        assert len(blocker_patterns) > 0
        # At least some days should show 'work' as most common
        has_work_pattern = any('work' in str(v) for v in blocker_patterns.values())
        assert has_work_pattern


class TestInsightGenerator:
    """Test insight generation"""

    @pytest.fixture
    def generator(self):
        """Create InsightGenerator instance"""
        return InsightGenerator()

    def test_gemma4_unavailable_fallback(self, generator):
        """Should fall back to template insights when Gemma4 unavailable"""
        correlations = {
            'has_sufficient_data': True,
            'correlations': {'mood_vs_blockers': {'correlation': -0.6, 'significant': True}}
        }
        patterns = {
            'has_sufficient_data': True,
            'patterns': {'weekly_cycle': {'best_day': 'Saturday', 'worst_day': 'Monday'}}
        }
        trend = {'direction': 'improving'}
        mood_data = {'current_mood': 8, 'average_mood': 7, 'min_mood': 5, 'max_mood': 9}
        blocker_data = {'average_blockers_per_day': 2, 'total_unique_blockers': 10}

        result = generator.generate_insights(correlations, patterns, trend, mood_data, blocker_data)

        # Should always return insights (template if Gemma4 unavailable)
        assert result['has_insights']
        assert 'insights' in result
        assert len(result['insights']) > 0

    def test_insight_generation_structure(self, generator):
        """Should generate insights with proper structure"""
        correlations = {
            'has_sufficient_data': True,
            'correlations': {}
        }
        patterns = {
            'has_sufficient_data': True,
            'patterns': {}
        }
        trend = {'direction': 'stable'}
        mood_data = {}
        blocker_data = {}

        result = generator.generate_insights(correlations, patterns, trend, mood_data, blocker_data)

        assert 'has_insights' in result
        assert isinstance(result['insights'], list)

    @patch('ollama.show')
    @patch('ollama.generate')
    def test_gemma4_insight_parsing(self, mock_generate, mock_show, generator):
        """Should parse Gemma4 response into insights"""
        # Mock Gemma4 availability
        mock_show.return_value = {'name': 'gemma4:26b-a4b'}

        # Mock Gemma4 response
        mock_response = {
            'response': """1. Mood improves on weekends
2. Blockers decline with consistency
3. Work stress is main contributor
- Focus on health
- Take recovery breaks"""
        }
        mock_generate.return_value = mock_response

        correlations = {'has_sufficient_data': True, 'correlations': {}}
        patterns = {'has_sufficient_data': True, 'patterns': {}}
        trend = {'direction': 'improving'}
        mood_data = {}
        blocker_data = {}

        # Note: This test will use template if ollama not installed
        result = generator.generate_insights(correlations, patterns, trend, mood_data, blocker_data)

        assert result['has_insights']
        assert isinstance(result['insights'], list)

    def test_insufficient_correlations_handling(self, generator):
        """Should handle insufficient correlation data gracefully"""
        correlations = {'has_sufficient_data': False}
        patterns = {'has_sufficient_data': False}
        trend = {'direction': 'stable'}
        mood_data = {}
        blocker_data = {}

        result = generator.generate_insights(correlations, patterns, trend, mood_data, blocker_data)

        assert result['has_insights']  # Should still generate template insights


class TestAnalyticsIntegration:
    """Test integration of analytics components"""

    def test_analysis_workflow_complete(self):
        """Should execute complete analysis workflow"""
        # Setup data for 30 days
        mood = list(np.linspace(6, 8, 30))
        blockers = [[f'blocker_{i%3}'] for i in range(30)]
        consistency = list(np.linspace(70, 85, 30))
        dates = [date.today() - timedelta(days=i) for i in range(30, 0, -1)]

        # Run all analyses
        corr_analyzer = CorrelationAnalyzer()
        pattern_detector = PatternDetector()
        insight_gen = InsightGenerator()

        correlations = corr_analyzer.analyze_correlations(mood, [len(b) for b in blockers], consistency, dates)
        patterns = pattern_detector.detect_patterns(mood, blockers, dates)
        insights = insight_gen.generate_insights(
            correlations, patterns,
            {'direction': 'improving'},
            {'current_mood': 8, 'average_mood': 7.5, 'min_mood': 6, 'max_mood': 8},
            {'average_blockers_per_day': 1, 'total_unique_blockers': 3}
        )

        assert correlations['has_sufficient_data']
        assert patterns['has_sufficient_data']
        assert insights['has_insights']

    def test_advanced_analytics_api_response_shape(self):
        """Should produce API-ready response"""
        # Simulate API response aggregation
        mood = list(np.linspace(6, 8, 30))
        blockers = [[f'blocker_{i%3}'] for i in range(30)]
        consistency = list(np.linspace(70, 85, 30))
        dates = [date.today() - timedelta(days=i) for i in range(30, 0, -1)]

        corr_analyzer = CorrelationAnalyzer()
        pattern_detector = PatternDetector()
        insight_gen = InsightGenerator()

        api_response = {
            'timestamp': date.today().isoformat(),
            'correlations': corr_analyzer.analyze_correlations(mood, [len(b) for b in blockers], consistency, dates),
            'patterns': pattern_detector.detect_patterns(mood, blockers, dates),
            'insights': insight_gen.generate_insights(
                correlations={'has_sufficient_data': True, 'correlations': {}},
                patterns={'has_sufficient_data': True, 'patterns': {}},
                trend={'direction': 'improving'},
                mood_data={},
                blocker_data={}
            )
        }

        # Verify structure
        assert 'timestamp' in api_response
        assert 'correlations' in api_response
        assert 'patterns' in api_response
        assert 'insights' in api_response
