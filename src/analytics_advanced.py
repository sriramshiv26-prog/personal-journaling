"""Advanced Analytics — Deep Insights Through Statistical Analysis & LLM Reasoning

Phase 4.3 deliverables:
- Correlation analysis: Find relationships between variables (mood ↔ blockers, etc.)
- Pattern detection: Discover weekly/monthly cycles and trends
- Insight generation: Use Gemma4 to reason about patterns and generate recommendations
- Statistical analysis: Trend fitting, confidence intervals, significance testing
"""

import logging
from datetime import datetime, date, timedelta
from typing import Dict, List, Tuple, Optional
import numpy as np
from scipy import stats

logger = logging.getLogger(__name__)


class CorrelationAnalyzer:
    """Calculate correlations between mood, blockers, consistency, and stress"""

    def __init__(self):
        """Initialize correlation analyzer"""
        self.min_data_points = 14  # Need at least 2 weeks for meaningful correlation

    def analyze_correlations(
        self,
        mood_history: List[float],
        blocker_counts: List[int],
        consistency_values: List[float],
        dates: List[date],
    ) -> Dict:
        """
        Calculate correlations between variables

        Args:
            mood_history: Daily mood ratings (1-10)
            blocker_counts: Daily blocker count
            consistency_values: Daily consistency percentage
            dates: Corresponding dates

        Returns:
            Dict with correlation matrix, significance, and interpretation
        """
        try:
            if len(mood_history) < self.min_data_points:
                logger.warning(f"Insufficient data: {len(mood_history)} points (need {self.min_data_points})")
                return {
                    'has_sufficient_data': False,
                    'message': f'Need at least {self.min_data_points} days of data for correlation analysis'
                }

            # Calculate pairwise correlations
            correlations = {}

            # Mood ↔ Blockers
            if len(blocker_counts) > 0:
                corr_mood_blockers, p_mood_blockers = stats.pearsonr(mood_history, blocker_counts)
                correlations['mood_vs_blockers'] = {
                    'correlation': float(corr_mood_blockers),
                    'p_value': float(p_mood_blockers),
                    'significant': p_mood_blockers < 0.05,
                    'interpretation': self._interpret_correlation(corr_mood_blockers, 'mood', 'blockers')
                }

            # Mood ↔ Consistency
            if len(consistency_values) > 0:
                corr_mood_consistency, p_mood_consistency = stats.pearsonr(mood_history, consistency_values)
                correlations['mood_vs_consistency'] = {
                    'correlation': float(corr_mood_consistency),
                    'p_value': float(p_mood_consistency),
                    'significant': p_mood_consistency < 0.05,
                    'interpretation': self._interpret_correlation(corr_mood_consistency, 'mood', 'consistency')
                }

            # Blockers ↔ Consistency
            if len(blocker_counts) > 0 and len(consistency_values) > 0:
                corr_blockers_consistency, p_blockers_consistency = stats.pearsonr(blocker_counts, consistency_values)
                correlations['blockers_vs_consistency'] = {
                    'correlation': float(corr_blockers_consistency),
                    'p_value': float(p_blockers_consistency),
                    'significant': p_blockers_consistency < 0.05,
                    'interpretation': self._interpret_correlation(corr_blockers_consistency, 'blockers', 'consistency')
                }

            return {
                'has_sufficient_data': True,
                'correlations': correlations,
                'data_points': len(mood_history),
                'date_range': {
                    'start': dates[0].isoformat() if dates else None,
                    'end': dates[-1].isoformat() if dates else None,
                },
            }

        except Exception as e:
            logger.error(f"Correlation analysis failed: {e}")
            return {
                'has_sufficient_data': False,
                'message': f'Error: {str(e)}'
            }

    def _interpret_correlation(self, corr: float, var1: str, var2: str) -> str:
        """Interpret correlation strength"""
        strength = abs(corr)
        direction = "increases" if corr > 0 else "decreases"

        if strength >= 0.7:
            return f"Strong: {var1} {direction} with {var2}"
        elif strength >= 0.5:
            return f"Moderate: {var1} {direction} with {var2}"
        elif strength >= 0.3:
            return f"Weak: {var1} {direction} with {var2}"
        else:
            return f"Very weak: no clear relationship"


class PatternDetector:
    """Detect weekly/monthly cycles, trends, and seasonality"""

    def __init__(self):
        """Initialize pattern detector"""
        self.min_data_points = 21  # Need 3+ weeks for pattern detection

    def detect_patterns(
        self,
        mood_history: List[float],
        blocker_history: List[List[str]],
        dates: List[date],
    ) -> Dict:
        """
        Detect patterns in mood and blockers

        Args:
            mood_history: Daily mood ratings
            blocker_history: Daily blocker lists
            dates: Corresponding dates

        Returns:
            Dict with detected patterns (weekly, monthly, trends)
        """
        try:
            if len(mood_history) < self.min_data_points:
                logger.warning(f"Insufficient data for patterns: {len(mood_history)} points (need {self.min_data_points})")
                return {
                    'has_sufficient_data': False,
                    'message': f'Need at least {self.min_data_points} days for pattern detection'
                }

            patterns = {}

            # Weekly pattern (Monday-Sunday)
            weekly = self._detect_weekly_pattern(mood_history, dates)
            if weekly:
                patterns['weekly_cycle'] = weekly

            # Monthly pattern (week 1-4)
            monthly = self._detect_monthly_pattern(mood_history, dates)
            if monthly:
                patterns['monthly_cycle'] = monthly

            # Trend analysis
            trend = self._fit_trend(mood_history)
            if trend:
                patterns['trend'] = trend

            # Blocker patterns
            blocker_patterns = self._detect_blocker_patterns(blocker_history, dates)
            if blocker_patterns:
                patterns['blocker_patterns'] = blocker_patterns

            return {
                'has_sufficient_data': True,
                'patterns': patterns,
                'data_points': len(mood_history),
            }

        except Exception as e:
            logger.error(f"Pattern detection failed: {e}")
            return {
                'has_sufficient_data': False,
                'message': f'Error: {str(e)}'
            }

    def _detect_weekly_pattern(self, mood_history: List[float], dates: List[date]) -> Optional[Dict]:
        """Detect weekly cycle (Monday-Sunday)"""
        weekday_moods = {i: [] for i in range(7)}

        for mood, date_obj in zip(mood_history, dates):
            weekday = date_obj.weekday()
            weekday_moods[weekday].append(mood)

        day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekly_pattern = {}

        for day_idx, moods in weekday_moods.items():
            if moods:
                avg_mood = np.mean(moods)
                weekly_pattern[day_names[day_idx]] = round(avg_mood, 1)

        # Find best and worst days
        best_day = max(weekly_pattern, key=weekly_pattern.get)
        worst_day = min(weekly_pattern, key=weekly_pattern.get)

        return {
            'pattern_by_day': weekly_pattern,
            'best_day': best_day,
            'worst_day': worst_day,
            'difference': round(weekly_pattern[best_day] - weekly_pattern[worst_day], 1),
        }

    def _detect_monthly_pattern(self, mood_history: List[float], dates: List[date]) -> Optional[Dict]:
        """Detect monthly cycle (week 1-4)"""
        week_moods = {i: [] for i in range(1, 5)}

        for mood, date_obj in zip(mood_history, dates):
            day_of_month = date_obj.day
            week_num = (day_of_month - 1) // 7 + 1
            if week_num <= 4:
                week_moods[week_num].append(mood)

        week_names = {1: 'Week 1 (1-7)', 2: 'Week 2 (8-14)', 3: 'Week 3 (15-21)', 4: 'Week 4 (22-28)'}
        monthly_pattern = {}

        for week_num, moods in week_moods.items():
            if moods:
                avg_mood = np.mean(moods)
                monthly_pattern[week_names[week_num]] = round(avg_mood, 1)

        if not monthly_pattern:
            return None

        return {
            'pattern_by_week': monthly_pattern,
        }

    def _fit_trend(self, mood_history: List[float]) -> Optional[Dict]:
        """Fit linear trend to mood data"""
        try:
            x = np.arange(len(mood_history))
            y = np.array(mood_history)

            # Linear regression
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

            # Determine trend direction
            if p_value < 0.05:  # Statistically significant
                if slope > 0.1:
                    direction = 'improving'
                elif slope < -0.1:
                    direction = 'declining'
                else:
                    direction = 'stable'
            else:
                direction = 'stable'

            return {
                'direction': direction,
                'slope': round(slope, 3),
                'r_squared': round(r_value ** 2, 3),
                'significance': p_value < 0.05,
                'interpretation': f"{direction.capitalize()} trend with R²={r_value**2:.3f}",
            }
        except Exception as e:
            logger.warning(f"Trend fitting failed: {e}")
            return None

    def _detect_blocker_patterns(self, blocker_history: List[List[str]], dates: List[date]) -> Optional[Dict]:
        """Detect recurring blockers by day of week"""
        try:
            weekday_blockers = {i: [] for i in range(7)}
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

            for blockers, date_obj in zip(blocker_history, dates):
                weekday = date_obj.weekday()
                weekday_blockers[weekday].extend(blockers)

            # Find most common blocker for each day
            pattern = {}
            for day_idx, blockers in weekday_blockers.items():
                if blockers:
                    from collections import Counter
                    most_common = Counter(blockers).most_common(1)
                    if most_common:
                        pattern[day_names[day_idx]] = most_common[0][0]

            return pattern if pattern else None
        except Exception as e:
            logger.warning(f"Blocker pattern detection failed: {e}")
            return None


class InsightGenerator:
    """Generate actionable insights using Gemma4 reasoning"""

    def __init__(self, model_name: str = "gemma4:26b-a4b"):
        """
        Initialize insight generator with Gemma4

        Args:
            model_name: Ollama model name (default: gemma4:26b-a4b)
        """
        self.model_name = model_name
        self.available = self._check_gemma4()

    def _check_gemma4(self) -> bool:
        """Check if Gemma4 is available via Ollama"""
        try:
            import ollama
            # Try to pull model info (lightweight check)
            ollama.show(self.model_name)
            logger.info(f"Gemma4 model available: {self.model_name}")
            return True
        except ImportError:
            logger.warning("ollama package not installed. Install: pip install ollama")
            return False
        except Exception as e:
            logger.warning(f"Gemma4 not available: {e}")
            return False

    def generate_insights(
        self,
        correlations: Dict,
        patterns: Dict,
        trend: Dict,
        mood_data: Dict,
        blocker_data: Dict,
    ) -> Dict:
        """
        Generate insights using Gemma4 reasoning

        Args:
            correlations: Correlation analysis results
            patterns: Pattern detection results
            trend: Trend analysis results
            mood_data: Mood statistics
            blocker_data: Blocker statistics

        Returns:
            Dict with insights and recommendations
        """
        if not self.available:
            logger.warning("Gemma4 not available, using template insights")
            return self._generate_template_insights(correlations, patterns, trend)

        try:
            import ollama

            prompt = self._build_insight_prompt(correlations, patterns, trend, mood_data, blocker_data)

            response = ollama.generate(model=self.model_name, prompt=prompt, stream=False)
            insight_text = response.get("response", "")

            # Parse insights into structured format
            insights = self._parse_insights(insight_text)

            return {
                'has_insights': True,
                'insights': insights,
                'raw_response': insight_text,
                'model': self.model_name,
            }

        except Exception as e:
            logger.error(f"Gemma4 insight generation failed: {e}")
            return self._generate_template_insights(correlations, patterns, trend)

    def _build_insight_prompt(
        self,
        correlations: Dict,
        patterns: Dict,
        trend: Dict,
        mood_data: Dict,
        blocker_data: Dict,
    ) -> str:
        """Build few-shot prompt for Gemma4 insight generation"""
        corr_text = self._format_correlations(correlations)
        pattern_text = self._format_patterns(patterns)
        trend_text = self._format_trend(trend)

        return f"""You are a thoughtful wellbeing analyst. Analyze this data and provide insights.

MOOD DATA:
- Current: {mood_data.get('current_mood', 'N/A')}/10
- Average: {mood_data.get('average_mood', 'N/A')}/10
- Range: {mood_data.get('min_mood', 'N/A')}-{mood_data.get('max_mood', 'N/A')}

TREND:
{trend_text}

CORRELATIONS:
{corr_text}

PATTERNS:
{pattern_text}

BLOCKERS:
- Average per day: {blocker_data.get('average_blockers_per_day', 'N/A')}
- Total unique: {blocker_data.get('total_unique_blockers', 'N/A')}

Based on this analysis, provide:

1. KEY INSIGHTS (2-3 actionable observations)
   - What's working well?
   - What needs attention?
   - Surprising patterns or correlations?

2. RECOMMENDATIONS (3-4 specific actions)
   - What should they focus on?
   - How to leverage patterns?
   - How to address correlations?

3. CONFIDENCE LEVEL
   - How confident are you in these insights? (High/Medium/Low)

Format as bullet points. Be specific, data-driven, and encouraging."""

    def _format_correlations(self, correlations: Dict) -> str:
        """Format correlations for prompt"""
        if not correlations.get('has_sufficient_data'):
            return "Insufficient data for correlation analysis"

        lines = []
        for name, data in correlations.get('correlations', {}).items():
            corr = data.get('correlation', 0)
            p_val = data.get('p_value', 1)
            sig = "significant" if data.get('significant') else "not significant"
            lines.append(f"- {name}: {corr:.2f} ({sig}, p={p_val:.3f})")

        return "\n".join(lines) if lines else "No significant correlations found"

    def _format_patterns(self, patterns: Dict) -> str:
        """Format patterns for prompt"""
        if not patterns.get('has_sufficient_data'):
            return "Insufficient data for pattern detection"

        lines = []
        if 'patterns' in patterns:
            for pattern_name, pattern_data in patterns['patterns'].items():
                if pattern_name == 'weekly_cycle':
                    best = pattern_data.get('best_day', 'N/A')
                    worst = pattern_data.get('worst_day', 'N/A')
                    lines.append(f"- Weekly: Best on {best}, Worst on {worst}")
                elif pattern_name == 'trend':
                    direction = pattern_data.get('direction', 'stable')
                    lines.append(f"- Overall trend: {direction}")

        return "\n".join(lines) if lines else "No clear patterns detected"

    def _format_trend(self, trend: Dict) -> str:
        """Format trend for prompt"""
        direction = trend.get('direction', 'stable')
        slope = trend.get('slope', 0)
        return f"Direction: {direction} (slope: {slope:.3f}/day)"

    def _parse_insights(self, text: str) -> List[str]:
        """Parse Gemma4 response into structured insights"""
        # Simple parsing: split by numbered items or bullet points
        lines = text.split('\n')
        insights = []
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('*')):
                # Clean up bullet markers
                clean = line.lstrip('0123456789.-*) ')
                if clean:
                    insights.append(clean)

        return insights[:5]  # Top 5 insights

    def _generate_template_insights(self, correlations: Dict, patterns: Dict, trend: Dict) -> Dict:
        """Generate template insights when Gemma4 unavailable"""
        insights = []

        # Template based on data
        if correlations.get('has_sufficient_data'):
            insights.append("Correlations detected between mood, blockers, and consistency")

        if patterns.get('has_sufficient_data'):
            if 'weekly_cycle' in patterns.get('patterns', {}):
                insights.append("Weekly patterns detected - certain days show different mood patterns")

        if trend.get('direction') == 'improving':
            insights.append("Your overall mood trend is improving - keep up the current approach")
        elif trend.get('direction') == 'declining':
            insights.append("Your mood trend is declining - consider preventive actions")

        return {
            'has_insights': True,
            'insights': insights,
            'model': 'template',
            'note': 'These are template insights. Gemma4 not available for detailed analysis.',
        }
