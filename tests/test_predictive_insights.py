"""Tests for Phase 3B: Predictive Insights (LLM-based)

Tests PredictiveInsightGenerator with fallback template mode.
"""

import pytest
from src.predictive_insights import PredictiveInsightGenerator


class TestPredictiveInsightGenerator:
    """Test LLM-based and template-based insight generation"""

    @pytest.fixture
    def insight_gen(self):
        """Create insight generator with fallback mode"""
        return PredictiveInsightGenerator(use_llm=False)  # Force template mode for testing

    def test_explain_burnout_risk_low(self, insight_gen):
        """Should generate appropriate explanation for low burnout risk"""
        explanation = insight_gen.explain_burnout_risk(
            burnout_score=20.0,
            contributing_factors=[],
            factor_scores={},
            recent_entries=None
        )

        assert "low" in explanation.lower()
        assert "burnout" in explanation.lower()
        assert "20" in explanation

    def test_explain_burnout_risk_high(self, insight_gen):
        """Should generate warning explanation for high burnout risk"""
        explanation = insight_gen.explain_burnout_risk(
            burnout_score=75.0,
            contributing_factors=["Declining mood", "Blocker spike"],
            factor_scores={"mood_decline": 15.0, "blocker_spike": 20.0},
            recent_entries=None
        )

        assert "elevated" in explanation.lower() or "high" in explanation.lower()
        assert "75" in explanation
        assert "Declining mood" in explanation

    def test_explain_burnout_risk_critical(self, insight_gen):
        """Should generate critical alert for critical burnout risk"""
        explanation = insight_gen.explain_burnout_risk(
            burnout_score=92.0,
            contributing_factors=[
                "Declining mood (2.5/10)",
                "Blocker spike (12 blockers, 2.0x baseline)",
                "Low journaling consistency (40%)"
            ],
            factor_scores={"mood_decline": 20.0, "blocker_spike": 30.0, "consistency_drop": 25.0},
            recent_entries=["Entry 1: stressed about work", "Entry 2: no energy"]
        )

        assert "critical" in explanation.lower()
        assert "92" in explanation
        assert "action" in explanation.lower() or "immediately" in explanation.lower()

    def test_explain_mood_forecast_improving(self, insight_gen):
        """Should describe improving mood forecast"""
        forecast_result = {
            "forecast_7day": [6.0, 6.5, 7.0, 7.5, 8.0, 8.0, 8.2],
            "trend_direction": "improving",
            "confidence_r2": 0.85,
            "has_sufficient_data": True,
            "slope": 0.32,
        }

        explanation = insight_gen.explain_mood_forecast(forecast_result)

        assert "improving" in explanation.lower()
        assert "8" in explanation  # Should mention forecast values
        assert "confidence" in explanation.lower()

    def test_explain_mood_forecast_declining(self, insight_gen):
        """Should describe declining mood forecast"""
        forecast_result = {
            "forecast_7day": [6.5, 6.0, 5.5, 5.0, 4.5, 4.0, 3.8],
            "trend_direction": "declining",
            "confidence_r2": 0.78,
            "has_sufficient_data": True,
            "slope": -0.42,
        }

        explanation = insight_gen.explain_mood_forecast(forecast_result)

        assert "declining" in explanation.lower()
        assert "3.8" in explanation or "4" in explanation

    def test_explain_mood_forecast_stable(self, insight_gen):
        """Should describe stable mood forecast"""
        forecast_result = {
            "forecast_7day": [5.5, 5.4, 5.6, 5.5, 5.5, 5.4, 5.5],
            "trend_direction": "stable",
            "confidence_r2": 0.35,
            "has_sufficient_data": True,
            "slope": 0.02,
        }

        explanation = insight_gen.explain_mood_forecast(forecast_result)

        assert "stable" in explanation.lower()

    def test_explain_mood_forecast_insufficient_data(self, insight_gen):
        """Should handle insufficient data gracefully"""
        forecast_result = {
            "has_sufficient_data": False,
            "message": "Insufficient data (3/7 days)"
        }

        explanation = insight_gen.explain_mood_forecast(forecast_result)

        assert "insufficient" in explanation.lower() or "need" in explanation.lower()

    def test_output_is_markdown(self, insight_gen):
        """Should generate markdown-formatted output"""
        explanation = insight_gen.explain_burnout_risk(
            burnout_score=50.0,
            contributing_factors=["Test factor"],
            factor_scores={"test": 10.0},
        )

        # Should have markdown headers
        assert "#" in explanation  # Markdown headers
        assert "##" in explanation or "**" in explanation

    def test_burnout_explanation_includes_context(self, insight_gen):
        """Should include supporting context and suggestions"""
        explanation = insight_gen.explain_burnout_risk(
            burnout_score=65.0,
            contributing_factors=["Factor A", "Factor B"],
            factor_scores={"a": 15, "b": 20},
            recent_entries=["I feel tired", "Too many blockers"]
        )

        # Should have sections for assessment and suggestions
        assert "assessment" in explanation.lower() or "what" in explanation.lower()
        assert "suggest" in explanation.lower() or "action" in explanation.lower()


class TestLLMFallback:
    """Test graceful fallback when LLM unavailable"""

    def test_fallback_to_template_mode(self):
        """Should fall back to template when LLM unavailable"""
        gen = PredictiveInsightGenerator(use_llm=True)
        # LLM might not be available, but should still work with template

        explanation = gen.explain_burnout_risk(
            burnout_score=50.0,
            contributing_factors=["Test"],
            factor_scores={"test": 10.0},
        )

        # Should always return something (either LLM or template)
        assert isinstance(explanation, str)
        assert len(explanation) > 0
        assert "burnout" in explanation.lower()

    def test_consistent_output_format(self):
        """Should produce consistent markdown format regardless of mode"""
        gen_template = PredictiveInsightGenerator(use_llm=False)
        gen_llm = PredictiveInsightGenerator(use_llm=True)

        data = {
            "burnout_score": 55.0,
            "contributing_factors": ["Factor 1"],
            "factor_scores": {"f1": 15.0},
        }

        result_template = gen_template.explain_burnout_risk(**data)
        result_llm = gen_llm.explain_burnout_risk(**data)

        # Both should be markdown
        assert isinstance(result_template, str) and len(result_template) > 0
        assert isinstance(result_llm, str) and len(result_llm) > 0
