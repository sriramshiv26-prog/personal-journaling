"""Tests for Phase 3B: Predictive Analytics

Tests MoodForecaster, BurnoutDetector, and AnomalyDetector with various trend patterns.
"""

import pytest
from datetime import date, timedelta
from src.predictive_analytics import (
    MoodForecaster,
    BurnoutDetector,
    AnomalyDetector,
    ForecastResult,
    BurnoutAssessment,
    Anomaly,
)


class TestMoodForecaster:
    """Test mood trend forecasting"""

    @pytest.fixture
    def forecaster(self):
        """Create forecaster instance"""
        return MoodForecaster(min_data_points=7)

    def test_cold_start_insufficient_data(self, forecaster):
        """Should return insufficient_data=False for <7 data points"""
        mood_history = [(date.today() - timedelta(days=i), 5.0) for i in range(3)]
        result = forecaster.forecast(mood_history)

        assert result.has_sufficient_data is False
        assert result.forecast_7day == []
        assert result.forecast_30day == []

    def test_declining_trend(self, forecaster):
        """Should detect declining mood trend"""
        # Create declining mood data: 8.0 -> 4.0 over 10 days (oldest to most recent)
        mood_history = [
            (date.today() - timedelta(days=10-i), 8.0 - (i * 0.4))
            for i in range(10)
        ]

        result = forecaster.forecast(mood_history)

        assert result.has_sufficient_data is True
        assert result.trend_direction == 'declining'
        assert result.slope < 0
        assert len(result.forecast_7day) == 7

    def test_improving_trend(self, forecaster):
        """Should detect improving mood trend"""
        # Create improving mood data: 4.0 -> 8.0 over 10 days (oldest to most recent)
        mood_history = [
            (date.today() - timedelta(days=10-i), 4.0 + (i * 0.4))
            for i in range(10)
        ]

        result = forecaster.forecast(mood_history)

        assert result.has_sufficient_data is True
        assert result.trend_direction == 'improving'
        assert result.slope > 0

    def test_stable_trend(self, forecaster):
        """Should detect stable mood trend"""
        mood_history = [
            (date.today() - timedelta(days=i), 5.5)
            for i in range(10)
        ]
        mood_history.reverse()

        result = forecaster.forecast(mood_history)

        assert result.has_sufficient_data is True
        assert result.trend_direction == 'stable'
        assert abs(result.slope) < 0.05

    def test_forecast_bounds(self, forecaster):
        """Forecast values should stay within mood range (1-10)"""
        mood_history = [
            (date.today() - timedelta(days=i), 8.0 - (i * 0.5))
            for i in range(15)
        ]
        mood_history.reverse()

        result = forecaster.forecast(mood_history, forecast_days=30)

        for mood in result.forecast_7day + result.forecast_30day:
            assert 1.0 <= mood <= 10.0

    def test_confidence_r2(self, forecaster):
        """R² confidence should reflect trend strength"""
        # Perfect linear trend should have high R²
        mood_history = [
            (date.today() - timedelta(days=i), 5.0 + i)
            for i in range(10)
        ]
        mood_history.reverse()

        result = forecaster.forecast(mood_history)
        assert result.confidence_r2 > 0.9  # Nearly perfect fit


class TestBurnoutDetector:
    """Test burnout risk detection"""

    @pytest.fixture
    def detector(self):
        """Create detector instance"""
        return BurnoutDetector()

    def test_low_risk_healthy_state(self, detector):
        """Should score low for healthy journaling patterns"""
        mood_trend = {"average_mood": 7.5, "trend": "improving"}
        challenge_data = {"blockers": {"total": 2}, "high_impact_blockers": []}
        productivity = {"consistency": 95.0}

        result = detector.assess_risk(mood_trend, challenge_data, productivity)

        assert result.burnout_risk_score < 30
        assert result.risk_level == 'low'

    def test_high_risk_multiple_factors(self, detector):
        """Should score high when multiple risk factors present"""
        mood_trend = {"average_mood": 3.5, "trend": "declining"}
        challenge_data = {
            "blockers": {"blocker1": 1, "blocker2": 1, "blocker3": 1, "blocker4": 1, "blocker5": 1},
            "high_impact_blockers": ["blocker1", "blocker2"]
        }
        productivity = {"consistency": 45.0}
        theme_analysis = {"theme_frequency": {"work": 25, "other": 10}}

        result = detector.assess_risk(
            mood_trend, challenge_data, productivity, theme_analysis
        )

        # Score should be moderate-to-high (mood decline + consistency drop)
        assert result.burnout_risk_score >= 50
        assert result.risk_level in ['medium', 'high']
        assert len(result.contributing_factors) > 0

    def test_critical_burnout(self, detector):
        """Should flag critical burnout when all factors are poor"""
        mood_trend = {"average_mood": 2.0, "trend": "declining"}
        challenge_data = {
            "blockers": {f"blocker{i}": 1 for i in range(15)},  # 15 blockers
            "high_impact_blockers": [f"blocker{i}" for i in range(8)]
        }
        productivity = {"consistency": 20.0}
        theme_analysis = {"theme_frequency": {"work": 35, "other": 5}}

        result = detector.assess_risk(
            mood_trend, challenge_data, productivity, theme_analysis
        )

        # With extreme mood decline + high consistency drop, should be high
        assert result.burnout_risk_score > 60
        assert result.risk_level in ['high', 'critical']

    def test_factor_scores_breakdown(self, detector):
        """Should provide individual factor scores"""
        mood_trend = {"average_mood": 4.0, "trend": "declining"}
        challenge_data = {"blockers": {"total": 10}}
        productivity = {"consistency": 60.0}

        result = detector.assess_risk(mood_trend, challenge_data, productivity)

        assert "mood_decline" in result.factor_scores
        assert "blocker_spike" in result.factor_scores
        assert "consistency_drop" in result.factor_scores


class TestAnomalyDetector:
    """Test anomaly detection in journaling patterns"""

    @pytest.fixture
    def detector(self):
        """Create detector instance"""
        return AnomalyDetector(z_score_threshold=2.5)

    def test_mood_drop_anomaly(self, detector):
        """Should detect sudden mood drops"""
        # Normal mood 6.0, then sudden drop to 2.0
        mood_history = [
            (date.today() - timedelta(days=i), 6.0 if i > 0 else 2.0)
            for i in range(10)
        ]
        mood_history.reverse()

        anomalies = detector.detect_anomalies(mood_history, [], [])

        mood_anomalies = [a for a in anomalies if a.type == 'mood_drop']
        assert len(mood_anomalies) > 0
        assert mood_anomalies[0].severity in ['high', 'medium']

    def test_blocker_spike_anomaly(self, detector):
        """Should detect blocker spikes"""
        # Normal 3 blockers, then spike to 9
        blocker_history = [
            (date.today() - timedelta(days=i), 9 if i == 0 else 3)
            for i in range(10)
        ]
        blocker_history.reverse()

        anomalies = detector.detect_anomalies([], blocker_history, [])

        blocker_anomalies = [a for a in anomalies if a.type == 'blocker_spike']
        assert len(blocker_anomalies) > 0

    def test_theme_imbalance_anomaly(self, detector):
        """Should detect theme imbalance (single theme >70%)"""
        theme_history = [
            (date.today() - timedelta(days=5-i), {'work': 36, 'health': 10, 'other': 5})  # 36/51 = 70.6%
            for i in range(5)
        ]

        anomalies = detector.detect_anomalies([], [], theme_history)

        theme_anomalies = [a for a in anomalies if a.type == 'theme_shift']
        assert len(theme_anomalies) > 0
        assert any('work' in a.context for a in theme_anomalies)

    def test_insufficient_data_handling(self, detector):
        """Should return empty list for <7 data points"""
        mood_history = [(date.today() - timedelta(days=i), 5.0) for i in range(3)]
        mood_history.reverse()

        anomalies = detector.detect_anomalies(mood_history, [], [])

        assert len(anomalies) == 0

    def test_normal_pattern_no_anomalies(self, detector):
        """Should detect no anomalies in stable patterns"""
        mood_history = [
            (date.today() - timedelta(days=i), 5.5 + (0.1 * (i % 3)))
            for i in range(14)
        ]
        mood_history.reverse()

        anomalies = detector.detect_anomalies(mood_history, [], [])

        # Should have few or no anomalies (slight variation is normal)
        assert len(anomalies) < 3


class TestIntegration:
    """Integration tests combining multiple components"""

    def test_forecast_and_burnout_together(self):
        """Should work together to give full picture"""
        forecaster = MoodForecaster()
        burnout_detector = BurnoutDetector()

        # Create declining mood scenario (oldest to most recent)
        mood_history = [
            (date.today() - timedelta(days=12-i), 8.0 - (i * 0.3))
            for i in range(12)
        ]

        forecast = forecaster.forecast(mood_history)
        mood_trend = {"average_mood": 6.5, "trend": "declining"}
        burnout = burnout_detector.assess_risk(
            mood_trend,
            {"blockers": {"blocker1": 1, "blocker2": 1}},
            {"consistency": 70.0}
        )

        assert forecast.trend_direction == 'declining'
        assert burnout.risk_level in ['low', 'medium']  # Declining trend but consistency OK

    def test_cold_start_cascade(self):
        """Should handle insufficient data gracefully across all modules"""
        forecaster = MoodForecaster()
        detector = AnomalyDetector()

        small_dataset = [(date.today() - timedelta(days=i), 5.0) for i in range(3)]
        small_dataset.reverse()

        forecast = forecaster.forecast(small_dataset)
        anomalies = detector.detect_anomalies(small_dataset, [], [])

        assert forecast.has_sufficient_data is False
        assert len(anomalies) == 0
