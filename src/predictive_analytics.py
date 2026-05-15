"""Phase 3B: Predictive Analytics — Mood Forecasting & Burnout Detection

Transforms Phase 2 analysis outputs into predictive signals:
- MoodForecaster: Trend-based mood forecasting (7-30 days)
- BurnoutDetector: Multi-factor burnout risk scoring
- AnomalyDetector: Statistical outlier detection
"""

import logging
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from datetime import datetime, date, timedelta
import numpy as np
from scipy import stats

logger = logging.getLogger(__name__)


@dataclass
class ForecastResult:
    """Mood forecast output"""
    forecast_7day: List[float]
    forecast_30day: List[float]
    confidence_r2: float
    slope: float
    trend_direction: str  # 'declining', 'stable', 'improving'
    baseline_mood: float
    has_sufficient_data: bool
    message: str = ""


@dataclass
class BurnoutAssessment:
    """Burnout risk assessment"""
    burnout_risk_score: float  # 0-100
    risk_level: str  # 'low', 'medium', 'high', 'critical'
    contributing_factors: List[str]
    factor_scores: Dict[str, float] = field(default_factory=dict)
    confidence: float = 0.0


@dataclass
class Anomaly:
    """Detected anomaly"""
    date: date
    type: str  # 'mood_drop', 'blocker_spike', 'theme_shift', 'consistency_drop'
    severity: str  # 'low', 'medium', 'high'
    z_score: float
    context: str


class MoodForecaster:
    """Forecast mood trends using statistical regression"""

    def __init__(self, min_data_points: int = 7):
        """Initialize forecaster

        Args:
            min_data_points: Minimum days of data required for forecast
        """
        self.min_data_points = min_data_points

    def forecast(self, mood_history: List[Tuple[date, float]], forecast_days: int = 7) -> ForecastResult:
        """Generate mood forecast

        Args:
            mood_history: List of (date, mood_score) tuples, sorted by date
            forecast_days: Number of days to forecast (7 or 30)

        Returns:
            ForecastResult with 7-day and 30-day forecasts
        """
        if not mood_history or len(mood_history) < self.min_data_points:
            return ForecastResult(
                forecast_7day=[],
                forecast_30day=[],
                confidence_r2=0.0,
                slope=0.0,
                trend_direction='unknown',
                baseline_mood=0.0,
                has_sufficient_data=False,
                message=f"Insufficient data ({len(mood_history)}/{self.min_data_points} days)"
            )

        dates, moods = zip(*mood_history)
        moods = list(moods)

        # Prepare data for linear regression
        x = np.arange(len(moods), dtype=float)
        y = np.array(moods, dtype=float)

        # Fit linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        r_squared = r_value ** 2

        # Determine trend direction
        if abs(slope) < 0.05:
            trend_direction = 'stable'
        elif slope > 0:
            trend_direction = 'improving'
        else:
            trend_direction = 'declining'

        # Generate 7-day forecast
        forecast_7day = self._extrapolate_forecast(slope, intercept, len(moods), 7)

        # Generate 30-day forecast with polynomial smoothing
        forecast_30day = self._extrapolate_forecast(slope, intercept, len(moods), 30)

        baseline_mood = np.mean(moods[:min(7, len(moods))])

        logger.info(
            f"Mood forecast: {trend_direction} (slope={slope:.3f}, R²={r_squared:.2f}), "
            f"7d: {forecast_7day[0]:.1f}→{forecast_7day[-1]:.1f}, "
            f"30d: {forecast_30day[0]:.1f}→{forecast_30day[-1]:.1f}"
        )

        return ForecastResult(
            forecast_7day=forecast_7day,
            forecast_30day=forecast_30day,
            confidence_r2=r_squared,
            slope=slope,
            trend_direction=trend_direction,
            baseline_mood=baseline_mood,
            has_sufficient_data=True
        )

    def _extrapolate_forecast(self, slope: float, intercept: float, current_len: int, forecast_days: int) -> List[float]:
        """Generate forecast values using linear model"""
        forecast = []
        for i in range(forecast_days):
            x = current_len + i
            y = slope * x + intercept
            # Clamp to valid mood range (1-10)
            y = max(1.0, min(10.0, y))
            forecast.append(round(y, 2))
        return forecast


class BurnoutDetector:
    """Detect burnout risk using multi-factor scoring"""

    def __init__(self):
        """Initialize detector with thresholds"""
        self.mood_drop_threshold = 0.5
        self.blocker_spike_threshold = 1.5
        self.consistency_drop_threshold = 20
        self.theme_imbalance_threshold = 0.70

    def assess_risk(
        self,
        mood_trend: Dict,
        challenge_analysis: Dict,
        productivity_metrics: Dict,
        theme_analysis: Optional[Dict] = None
    ) -> BurnoutAssessment:
        """Assess burnout risk from Phase 2 data

        Args:
            mood_trend: MoodTrend dataclass fields
            challenge_analysis: ChallengeAnalysis dataclass fields
            productivity_metrics: ProductivityMetrics dataclass fields
            theme_analysis: Optional ThemeAnalysis fields

        Returns:
            BurnoutAssessment with risk score and factors
        """
        factor_scores = {}
        contributing_factors = []

        # Factor 1: Mood decline
        current_mood = mood_trend.get('average_mood', 7.0)
        mood_trend_str = mood_trend.get('trend', 'unknown')

        if mood_trend_str == 'declining':
            # Normalize decline to 0-25 points
            mood_drop = max(0, 7.0 - current_mood)
            mood_score = min(25, mood_drop * 10)
            if mood_score > 5:
                contributing_factors.append(f"Declining mood ({current_mood:.1f}/10)")
            factor_scores['mood_decline'] = mood_score
        else:
            factor_scores['mood_decline'] = 0.0

        # Factor 2: Blocker spike
        if 'high_impact_blockers' in challenge_analysis:
            recent_blockers = len(challenge_analysis.get('high_impact_blockers', []))
        else:
            # Estimate from total blockers
            recent_blockers = len(challenge_analysis.get('blockers', {}))

        # Baseline: 6-8 blockers per month is normal
        baseline_blockers = max(1, recent_blockers / 2)
        blocker_ratio = recent_blockers / baseline_blockers if baseline_blockers > 0 else 1.0

        if blocker_ratio > self.blocker_spike_threshold:
            blocker_score = min(30, (blocker_ratio - 1.0) * 20)
            contributing_factors.append(f"Blocker spike ({recent_blockers} blockers, {blocker_ratio:.1f}x baseline)")
            factor_scores['blocker_spike'] = blocker_score
        else:
            factor_scores['blocker_spike'] = 0.0

        # Factor 3: Productivity/consistency drop
        consistency = productivity_metrics.get('consistency', 100.0)
        productivity_score = max(0, (100.0 - consistency) / 2.0)  # 0-50 points

        if consistency < 70:
            contributing_factors.append(f"Low journaling consistency ({consistency:.0f}%)")
            factor_scores['consistency_drop'] = productivity_score
        else:
            factor_scores['consistency_drop'] = 0.0

        # Factor 4: Theme imbalance (overwork on one theme)
        theme_imbalance_score = 0.0
        if theme_analysis and 'theme_frequency' in theme_analysis:
            total_themes = sum(theme_analysis['theme_frequency'].values())
            if total_themes > 0:
                max_theme_count = max(theme_analysis['theme_frequency'].values())
                max_theme_ratio = max_theme_count / total_themes

                if max_theme_ratio > self.theme_imbalance_threshold:
                    dominant_theme = max(theme_analysis['theme_frequency'], key=theme_analysis['theme_frequency'].get)
                    theme_imbalance_score = (max_theme_ratio - 0.5) * 20  # 0-20 points
                    contributing_factors.append(f"Theme imbalance: {dominant_theme} {max_theme_ratio*100:.0f}% of activity")

        factor_scores['theme_imbalance'] = theme_imbalance_score

        # Calculate total burnout risk (0-100)
        total_score = sum(factor_scores.values())
        total_score = min(100.0, total_score)

        # Determine risk level
        if total_score < 30:
            risk_level = 'low'
        elif total_score < 60:
            risk_level = 'medium'
        elif total_score < 80:
            risk_level = 'high'
        else:
            risk_level = 'critical'

        confidence = min(0.95, (len(contributing_factors) / 4.0) * 0.95)

        logger.info(
            f"Burnout assessment: {risk_level} ({total_score:.0f}/100) "
            f"factors={factor_scores}, confidence={confidence:.2f}"
        )

        return BurnoutAssessment(
            burnout_risk_score=round(total_score, 1),
            risk_level=risk_level,
            contributing_factors=contributing_factors,
            factor_scores=factor_scores,
            confidence=confidence
        )


class AnomalyDetector:
    """Detect unusual patterns using statistical methods"""

    def __init__(self, z_score_threshold: float = 2.5):
        """Initialize detector

        Args:
            z_score_threshold: Z-score threshold for outlier detection
        """
        self.z_score_threshold = z_score_threshold

    def detect_anomalies(
        self,
        mood_history: List[Tuple[date, float]],
        blocker_history: List[Tuple[date, int]],
        theme_history: Optional[List[Tuple[date, Dict]]] = None
    ) -> List[Anomaly]:
        """Detect anomalies in journaling patterns

        Args:
            mood_history: List of (date, mood_score) tuples
            blocker_history: List of (date, blocker_count) tuples
            theme_history: List of (date, {theme: count}) tuples

        Returns:
            List of detected Anomaly objects
        """
        anomalies = []

        # Anomaly 1: Mood drops (Z-score > threshold)
        if mood_history:
            mood_anomalies = self._detect_mood_anomalies(mood_history)
            anomalies.extend(mood_anomalies)

        # Anomaly 2: Blocker spikes
        if blocker_history:
            blocker_anomalies = self._detect_blocker_anomalies(blocker_history)
            anomalies.extend(blocker_anomalies)

        # Anomaly 3: Theme shift/imbalance
        if theme_history:
            theme_anomalies = self._detect_theme_anomalies(theme_history)
            anomalies.extend(theme_anomalies)

        logger.info(f"Detected {len(anomalies)} anomalies")
        return sorted(anomalies, key=lambda a: a.date, reverse=True)

    def _detect_mood_anomalies(self, mood_history: List[Tuple[date, float]]) -> List[Anomaly]:
        """Detect mood drops using Z-score"""
        if len(mood_history) < 7:
            return []

        dates, moods = zip(*mood_history)
        moods = np.array(moods, dtype=float)

        # Calculate Z-scores
        mean_mood = np.mean(moods)
        std_mood = np.std(moods)

        anomalies = []
        for i, (date_val, mood) in enumerate(mood_history):
            if std_mood > 0:
                z_score = (mood - mean_mood) / std_mood

                if z_score < -self.z_score_threshold:
                    anomalies.append(Anomaly(
                        date=date_val,
                        type='mood_drop',
                        severity='high' if z_score < -3 else 'medium',
                        z_score=z_score,
                        context=f"Significant mood drop: {mood}/10 (Z={z_score:.2f})"
                    ))

        return anomalies

    def _detect_blocker_anomalies(self, blocker_history: List[Tuple[date, int]]) -> List[Anomaly]:
        """Detect blocker spikes"""
        if len(blocker_history) < 7:
            return []

        dates, counts = zip(*blocker_history)
        counts = np.array(counts, dtype=float)

        baseline = np.mean(counts)
        anomalies = []

        for date_val, count in blocker_history:
            if count > baseline * 1.5:
                severity = 'high' if count > baseline * 2.0 else 'medium'
                anomalies.append(Anomaly(
                    date=date_val,
                    type='blocker_spike',
                    severity=severity,
                    z_score=(count - baseline) / max(1, np.std(counts)),
                    context=f"Blocker spike: {int(count)} blockers ({count/baseline:.1f}x baseline)"
                ))

        return anomalies

    def _detect_theme_anomalies(self, theme_history: List[Tuple[date, Dict]]) -> List[Anomaly]:
        """Detect theme imbalance/shifts"""
        if len(theme_history) < 5:
            return []

        anomalies = []
        for date_val, themes_dict in theme_history:
            total = sum(themes_dict.values())
            if total == 0:
                continue

            for theme, count in themes_dict.items():
                ratio = count / total
                if ratio > 0.70:  # Single theme >70% is anomalous
                    anomalies.append(Anomaly(
                        date=date_val,
                        type='theme_shift',
                        severity='high',
                        z_score=0.0,
                        context=f"Theme dominance: {theme} is {ratio*100:.0f}% of activity"
                    ))

        return anomalies
