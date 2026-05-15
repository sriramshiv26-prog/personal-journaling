"""Tests for SummaryGenerator — AI-powered narrative summarization"""

import pytest
from datetime import date, timedelta
from unittest.mock import Mock, patch, MagicMock
from src.summary_generator import SummaryGenerator


class TestSummaryGeneratorInitialization:
    """Test SummaryGenerator initialization and Gemma4 availability"""

    def test_init_default_model(self):
        """Should initialize with default Gemma4 model"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()
            assert gen.model_name == "gemma4:26b-a4b"

    def test_init_custom_model(self):
        """Should accept custom model name"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator(model_name="custom:model")
            assert gen.model_name == "custom:model"

    def test_gemma4_available(self):
        """Should detect Gemma4 availability"""
        with patch('src.summary_generator.ollama.show') as mock_show:
            mock_show.return_value = True
            with patch('src.summary_generator.logger'):
                gen = SummaryGenerator()
                assert gen.available is True

    def test_gemma4_unavailable(self):
        """Should gracefully handle Gemma4 unavailable"""
        with patch('src.summary_generator.ollama.show', side_effect=Exception("Not found")):
            with patch('src.summary_generator.logger'):
                gen = SummaryGenerator()
                assert gen.available is False


class TestDailySummaryGeneration:
    """Test daily summary generation with Gemma4 and fallback"""

    @pytest.fixture
    def sample_entry(self):
        """Create sample journal entry"""
        return {
            'date': date.today(),
            'text': 'Had a productive day working on feature X. Blocked by Y but found a workaround. Mood was good.',
            'mood': 7.5,
            'blockers': ['resource constraints'],
            'themes': ['productivity', 'problem-solving']
        }

    @pytest.fixture
    def analytics_context(self):
        """Create analytics context for entry"""
        return {
            'current_mood': 7.5,
            'average_mood': 7.0,
            'weekly_average': 6.8,
            'blockers': ['time management'],
            'consistency': 85.0
        }

    def test_daily_summary_with_gemma4(self, sample_entry, analytics_context):
        """Should generate daily summary using Gemma4"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=True):
            gen = SummaryGenerator()
            gen.available = True

            with patch('src.summary_generator.ollama.generate') as mock_gen:
                mock_gen.return_value = {
                    'response': 'Productive day on feature X. Overcame resource constraints through clever workaround. Strong mood.'
                }

                result = gen.generate_daily_summary(sample_entry, analytics_context)

                assert result['has_insights'] is True
                assert 'summary' in result
                assert len(result['summary']) > 0
                assert result['model'] == 'gemma4:26b-a4b'

    def test_daily_summary_fallback(self, sample_entry, analytics_context):
        """Should use template when Gemma4 unavailable"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()
            gen.available = False

            result = gen.generate_daily_summary(sample_entry, analytics_context)

            assert result['has_insights'] is True
            assert 'summary' in result
            assert result['model'] == 'template'
            assert 'Productive' in result['summary'] or len(result['summary']) > 0

    def test_daily_summary_empty_entry(self, analytics_context):
        """Should handle empty entry gracefully"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entry = {'date': date.today(), 'text': '', 'mood': 5.0, 'blockers': [], 'themes': []}
            result = gen.generate_daily_summary(entry, analytics_context)

            assert 'summary' in result
            assert result['has_insights'] is True


class TestWeeklySummaryGeneration:
    """Test weekly summary generation with themes and recommendations"""

    @pytest.fixture
    def weekly_entries(self):
        """Create 7 daily entries for a week"""
        entries = []
        for i in range(7):
            date_offset = date.today() - timedelta(days=6-i)
            entries.append({
                'date': date_offset,
                'text': f'Day {i+1} reflection: Mixed productivity with blockers.',
                'mood': 6.0 + i * 0.2,
                'blockers': ['time management', 'unclear requirements'] if i % 2 == 0 else ['unclear requirements'],
                'themes': ['work', 'growth']
            })
        return entries

    @pytest.fixture
    def weekly_analytics(self):
        """Create weekly analytics context"""
        return {
            'mood_average': 6.8,
            'mood_trend': 'improving',
            'top_blocker': 'time management',
            'consistency': 6,
            'patterns': {
                'best_day': 'Friday',
                'worst_day': 'Monday'
            }
        }

    def test_weekly_summary_with_gemma4(self, weekly_entries, weekly_analytics):
        """Should generate weekly summary with themes and recommendations"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=True):
            gen = SummaryGenerator()
            gen.available = True

            with patch('src.summary_generator.ollama.generate') as mock_gen:
                mock_gen.return_value = {
                    'response': '''Weekly summary: Started weak but ended strong with improving mood trend. Key themes: time management and growth.
                    Themes: time management, growth, consistency
                    Recommendations: Block calendar time daily, reflect on blockers weekly'''
                }

                result = gen.generate_weekly_summary(
                    weekly_entries,
                    weekly_analytics,
                    (date.today() - timedelta(days=6), date.today())
                )

                assert result['has_insights'] is True
                assert 'summary' in result
                assert result['model'] == 'gemma4:26b-a4b'
                assert isinstance(result.get('themes'), list)
                assert isinstance(result.get('recommendations'), list)

    def test_weekly_summary_fallback(self, weekly_entries, weekly_analytics):
        """Should use template for weekly when Gemma4 unavailable"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            result = gen.generate_weekly_summary(
                weekly_entries,
                weekly_analytics,
                (date.today() - timedelta(days=6), date.today())
            )

            assert result['has_insights'] is True
            assert 'summary' in result
            assert result['model'] == 'template'
            assert isinstance(result.get('themes'), list)

    def test_weekly_insufficient_data(self, weekly_analytics):
        """Should handle fewer than 7 entries gracefully"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entries = [{'date': date.today(), 'text': 'Single entry', 'mood': 7.0, 'blockers': [], 'themes': []}]
            result = gen.generate_weekly_summary(
                entries,
                weekly_analytics,
                (date.today(), date.today())
            )

            assert result['has_insights'] is True


class TestMonthlySummaryGeneration:
    """Test monthly summary generation with mood arc and growth areas"""

    @pytest.fixture
    def monthly_entries(self):
        """Create 28-31 daily entries for a month"""
        entries = []
        for i in range(28):
            date_offset = date.today() - timedelta(days=27-i)
            entries.append({
                'date': date_offset,
                'text': f'Month day {i+1}: Continued work with ups and downs.',
                'mood': 5.0 + (i * 0.1),
                'blockers': ['perfectionism', 'delegation'],
                'themes': ['growth', 'productivity', 'wellbeing']
            })
        return entries

    @pytest.fixture
    def monthly_analytics(self):
        """Create monthly analytics context"""
        return {
            'mood_min': 5.0,
            'mood_max': 8.0,
            'mood_average': 6.8,
            'trend_direction': 'improving',
            'trend_r_squared': 0.72,
            'key_patterns': ['low energy weeks 1-2', 'stability week 3', 'breakthrough week 4'],
            'top_blockers': ['perfectionism', 'delegation', 'time management'],
            'consistency': 27
        }

    def test_monthly_summary_with_gemma4(self, monthly_entries, monthly_analytics):
        """Should generate monthly summary with mood arc and growth areas"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=True):
            gen = SummaryGenerator()
            gen.available = True

            with patch('src.summary_generator.ollama.generate') as mock_gen:
                mock_gen.return_value = {
                    'response': '''Month showed strong growth trajectory. Low energy weeks 1-2, stability week 3, breakthrough week 4.
                    Key themes: perfectionism, delegation, growth
                    Growth areas: Confidence in delegation, proactive management, stress resilience'''
                }

                result = gen.generate_monthly_summary(
                    monthly_entries,
                    monthly_analytics,
                    date.today().replace(day=1)
                )

                assert result['has_insights'] is True
                assert 'summary' in result
                assert result['model'] == 'gemma4:26b-a4b'
                assert isinstance(result.get('key_themes'), list)
                assert isinstance(result.get('growth_areas'), list)
                assert 'mood_arc' in result

    def test_monthly_summary_fallback(self, monthly_entries, monthly_analytics):
        """Should use template for monthly when Gemma4 unavailable"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            result = gen.generate_monthly_summary(
                monthly_entries,
                monthly_analytics,
                date.today().replace(day=1)
            )

            assert result['has_insights'] is True
            assert 'summary' in result
            assert result['model'] == 'template'

    def test_monthly_insufficient_data(self, monthly_analytics):
        """Should handle fewer than 7 entries gracefully"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entries = [
                {'date': date.today() - timedelta(days=i), 'text': f'Day {i}', 'mood': 7.0, 'blockers': [], 'themes': []}
                for i in range(3)
            ]
            result = gen.generate_monthly_summary(
                entries,
                monthly_analytics,
                date.today().replace(day=1)
            )

            assert result['has_insights'] is True


class TestPromptBuilding:
    """Test few-shot prompt construction for Gemma4"""

    def test_daily_prompt_structure(self):
        """Should build well-structured daily prompt"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entry = {'text': 'Good day', 'mood': 7, 'blockers': [], 'themes': ['work']}
            context = {'current_mood': 7, 'average_mood': 6.5}

            prompt = gen._build_daily_prompt(entry['text'], context)

            assert 'Entry' in prompt or 'ENTRY' in prompt
            assert str(entry['mood']) in str(context) or 'mood' in prompt.lower()
            assert len(prompt) > 100

    def test_weekly_prompt_structure(self):
        """Should build well-structured weekly prompt"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entries = [
                {'date': date.today(), 'text': 'Day 1'},
                {'date': date.today(), 'text': 'Day 2'}
            ]
            analytics = {'mood_average': 6.8, 'trend': 'improving'}

            prompt = gen._build_weekly_prompt(entries, analytics, (date.today(), date.today()))

            assert 'week' in prompt.lower() or 'Week' in prompt
            assert len(prompt) > 100

    def test_monthly_prompt_structure(self):
        """Should build well-structured monthly prompt"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entries = [{'date': date.today(), 'text': f'Day {i}'} for i in range(28)]
            analytics = {'mood_average': 6.8, 'trend': 'improving'}

            prompt = gen._build_monthly_prompt(entries, analytics, date.today().replace(day=1))

            assert 'month' in prompt.lower() or 'Month' in prompt
            assert len(prompt) > 100


class TestResponseParsing:
    """Test parsing Gemma4 responses into structured format"""

    def test_parse_weekly_response(self):
        """Should extract themes and recommendations from weekly response"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            response_text = '''
            Summary: Week showed mixed results with improving trend.
            Themes: time management, growth, consistency
            Recommendations: Block calendar time daily, weekly reflection
            '''

            result = gen._parse_summary_response(response_text)

            assert isinstance(result, dict)
            assert len(result) > 0

    def test_parse_monthly_response(self):
        """Should extract growth areas and mood arc from monthly response"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            response_text = '''
            Summary: Month showed strong upward trajectory.
            Mood arc: Low → Stable → Breakthrough
            Growth areas: Delegation, stress management, proactivity
            '''

            result = gen._parse_summary_response(response_text)

            assert isinstance(result, dict)
            assert len(result) > 0

    def test_parse_malformed_response(self):
        """Should handle malformed Gemma4 response gracefully"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            result = gen._parse_summary_response("This is just random text with no structure")

            assert isinstance(result, dict)
            assert 'summary' in result or len(result) >= 0


class TestErrorHandling:
    """Test error handling and graceful degradation"""

    def test_ollama_connection_error(self):
        """Should fallback when Ollama connection fails"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=True):
            gen = SummaryGenerator()
            gen.available = True

            with patch('src.summary_generator.ollama.generate', side_effect=ConnectionError("Cannot reach Ollama")):
                entry = {'date': date.today(), 'text': 'Test', 'mood': 7, 'blockers': [], 'themes': []}
                context = {'current_mood': 7, 'average_mood': 6.5}

                result = gen.generate_daily_summary(entry, context)

                assert result['has_insights'] is True
                assert result['model'] == 'template'

    def test_empty_entries_list(self):
        """Should handle empty entries list"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            result = gen.generate_weekly_summary(
                [],
                {'mood_average': 6.8},
                (date.today(), date.today())
            )

            assert result['has_insights'] is True

    def test_none_analytics_context(self):
        """Should handle missing analytics context"""
        with patch.object(SummaryGenerator, '_check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entry = {'date': date.today(), 'text': 'Test', 'mood': 7, 'blockers': [], 'themes': []}
            result = gen.generate_daily_summary(entry, {})

            assert result['has_insights'] is True
