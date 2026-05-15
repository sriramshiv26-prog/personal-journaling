"""Phase 3B: Predictive Insights — LLM-based Burnout Context

Adds contextual interpretation to burnout and anomaly detection using Llama 8B.
"""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class PredictiveInsightGenerator:
    """Generate contextual explanations for burnout risk using LLM"""

    def __init__(self, use_llm: bool = True):
        """Initialize insight generator

        Args:
            use_llm: Whether to use LLM for explanations (fallback to template if unavailable)
        """
        self.use_llm = use_llm
        try:
            import ollama
            self.client = ollama.Client()
            self.llm_available = True
        except (ImportError, Exception) as e:
            logger.warning(f"LLM not available: {e}. Using template-based explanations.")
            self.client = None
            self.llm_available = False

    def explain_burnout_risk(
        self,
        burnout_score: float,
        contributing_factors: List[str],
        factor_scores: Dict[str, float],
        recent_entries: Optional[List[str]] = None
    ) -> str:
        """Generate explanation for burnout risk

        Args:
            burnout_score: Burnout risk score (0-100)
            contributing_factors: List of factor descriptions
            factor_scores: Dict of {factor_name: score}
            recent_entries: Optional recent journal entries for context

        Returns:
            Markdown explanation with risk assessment and suggestions
        """
        if self.use_llm and self.llm_available:
            return self._generate_llm_explanation(
                burnout_score, contributing_factors, factor_scores, recent_entries
            )
        else:
            return self._generate_template_explanation(
                burnout_score, contributing_factors, factor_scores
            )

    def _generate_llm_explanation(
        self,
        burnout_score: float,
        contributing_factors: List[str],
        factor_scores: Dict[str, float],
        recent_entries: Optional[List[str]] = None
    ) -> str:
        """Generate explanation using Llama 8B"""
        try:
            # Prepare context
            factors_text = "\n".join([f"- {f}" for f in contributing_factors[:3]])
            entries_text = ""
            if recent_entries:
                entries_text = f"\n\nRecent entries:\n" + "\n".join(recent_entries[:2])

            prompt = f"""Analyze this burnout assessment and provide a compassionate, actionable explanation.

Burnout Risk Score: {burnout_score}/100

Contributing Factors:
{factors_text}

Factor breakdown:
{chr(10).join([f"- {k}: {v:.1f} points" for k, v in list(factor_scores.items())[:4]])}
{entries_text}

Provide a response with these sections (keep it concise and actionable):

1. **Risk Assessment** (1-2 sentences): What does this score mean?
2. **What's happening** (2-3 sentences): Explain the pattern you see
3. **Immediate suggestions** (3-4 bullet points): What they can do this week

Be supportive and specific. Focus on patterns, not judgment."""

            response = self.client.generate(
                model="llama2",
                prompt=prompt,
                stream=False,
            )

            explanation = response.get('response', '')
            return self._format_explanation(explanation, burnout_score)

        except Exception as e:
            logger.warning(f"LLM generation failed: {e}. Using template fallback.")
            return self._generate_template_explanation(burnout_score, contributing_factors, factor_scores)

    def _generate_template_explanation(
        self,
        burnout_score: float,
        contributing_factors: List[str],
        factor_scores: Dict[str, float]
    ) -> str:
        """Generate explanation using template (fallback)"""
        if burnout_score < 30:
            risk_desc = "Your burnout risk is **low**. You're managing well."
            suggestion = "Keep maintaining your current pace and habits."
        elif burnout_score < 60:
            risk_desc = "Your burnout risk is **moderate**. Some patterns need attention."
            suggestion = "Focus on addressing 1-2 of the key factors below."
        elif burnout_score < 80:
            risk_desc = "Your burnout risk is **elevated**. Multiple warning signs present."
            suggestion = "Prioritize recovery and reduce one major stressor this week."
        else:
            risk_desc = "Your burnout risk is **critical**. Immediate action recommended."
            suggestion = "Take this seriously—schedule recovery time and reduce commitments."

        factors_md = "\n".join([f"- {f}" for f in contributing_factors[:4]])

        markdown = f"""## Burnout Risk Assessment

{risk_desc} Your burnout score is **{burnout_score:.0f}/100**.

### Contributing Factors

{factors_md}

### What This Means

The combination of these factors suggests you're experiencing stress in multiple areas simultaneously. This pattern often precedes burnout if left unaddressed.

### What To Do

{suggestion}

**Specific actions:**
- Tackle one blocker early in the week (builds momentum)
- Protect 2 hours for high-priority work daily
- Add one recovery activity (walk, sleep, rest) this week

---
*This assessment is based on your recent patterns. If you're struggling, please reach out for support.*"""

        return markdown

    def _format_explanation(self, llm_response: str, burnout_score: float) -> str:
        """Format LLM response into structured markdown"""
        header = f"## Burnout Risk Assessment\n\nYour burnout score is **{burnout_score:.0f}/100**.\n\n"
        return header + llm_response

    def explain_mood_forecast(self, forecast_result: Dict) -> str:
        """Generate explanation for mood forecast

        Args:
            forecast_result: ForecastResult dataclass fields

        Returns:
            Markdown explanation of the forecast
        """
        trend = forecast_result.get('trend_direction', 'unknown')
        slope = forecast_result.get('slope', 0.0)
        r2 = forecast_result.get('confidence_r2', 0.0)

        if not forecast_result.get('has_sufficient_data', False):
            return "### Mood Forecast\n\nInsufficient data to generate forecast. Need at least 7 days of mood entries."

        if trend == 'improving':
            trend_emoji = "📈"
            description = f"Your mood is improving at a rate of +{abs(slope):.2f} points/day"
        elif trend == 'declining':
            trend_emoji = "📉"
            description = f"Your mood is declining at a rate of {slope:.2f} points/day"
        else:
            trend_emoji = "➡️"
            description = "Your mood is stable"

        confidence_text = "high" if r2 > 0.7 else "moderate" if r2 > 0.5 else "low"

        markdown = f"""### Mood Forecast

{trend_emoji} **{trend.capitalize()}** with {confidence_text} confidence (R² = {r2:.2f})

{description}

This forecast is based on your recent mood patterns. External events can change this trajectory."""

        return markdown
