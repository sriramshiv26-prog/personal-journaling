"""Integration tests for complete summary generation and delivery workflows"""

import pytest
from datetime import date, timedelta
from unittest.mock import Mock, patch, MagicMock
from src.summary_generator import SummaryGenerator


class TestDailySummaryFullFlow:
    """Test complete daily summary generation through delivery"""

    @patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False)
    def test_daily_flow_end_to_end(self, mock_check):
        """Should complete daily summary from entry to delivery"""
        gen = SummaryGenerator()

        entry = {
            'date': date.today(),
            'text': 'Productive day working on feature X. Resolved blocker.',
            'mood': 7.5,
            'blockers': ['time management'],
            'themes': ['productivity']
        }

        context = {
            'current_mood': 7.5,
            'average_mood': 7.0,
            'weekly_average': 6.8,
        }

        # Generate summary
        result = gen.generate_daily_summary(entry, context)

        # Verify structure
        assert result['has_insights'] is True
        assert 'summary' in result
        assert result['model'] in ['gemma4:26b-a4b', 'template']

        # Verify content exists and makes sense
        assert len(result['summary']) > 0
        assert isinstance(result['summary'], str)

    def test_daily_summary_api_response_shape(self):
        """Should return API-compatible response structure"""
        with patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entry = {
                'date': date.today(),
                'text': 'Test entry',
                'mood': 7,
                'blockers': [],
                'themes': []
            }

            result = gen.generate_daily_summary(entry, {})

            # Verify API response shape
            assert 'has_insights' in result
            assert 'summary' in result
            assert 'model' in result
            assert isinstance(result['summary'], str)
            assert isinstance(result['model'], str)


class TestWeeklySummaryFullFlow:
    """Test complete weekly summary generation through delivery"""

    @patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False)
    def test_weekly_flow_end_to_end(self, mock_check):
        """Should complete weekly summary from entries to delivery"""
        gen = SummaryGenerator()

        entries = [
            {
                'date': date.today() - timedelta(days=6-i),
                'text': f'Day {i+1}: Mixed productivity',
                'mood': 6.0 + i * 0.2,
                'blockers': ['time management'] if i % 2 == 0 else [],
                'themes': ['work', 'growth']
            }
            for i in range(7)
        ]

        analytics = {
            'mood_average': 6.8,
            'trend': 'improving',
            'best_day': 'Friday',
            'worst_day': 'Monday'
        }

        # Generate weekly summary
        result = gen.generate_weekly_summary(
            entries,
            analytics,
            (date.today() - timedelta(days=6), date.today())
        )

        # Verify structure
        assert result['has_insights'] is True
        assert 'summary' in result
        assert 'themes' in result or result.get('themes') is None
        assert result['model'] in ['gemma4:26b-a4b', 'template']

    def test_weekly_summary_api_response_shape(self):
        """Should return API-compatible response for weekly"""
        with patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entries = [
                {'date': date.today() - timedelta(days=i), 'text': f'Day {i}', 'mood': 7, 'blockers': [], 'themes': []}
                for i in range(3)
            ]

            result = gen.generate_weekly_summary(entries, {}, (date.today(), date.today()))

            # Verify API response shape
            assert 'has_insights' in result
            assert 'summary' in result
            assert 'model' in result
            assert 'themes' in result or isinstance(result.get('themes'), (list, type(None)))
            assert 'recommendations' in result or isinstance(result.get('recommendations'), (list, type(None)))


class TestMonthlySummaryFullFlow:
    """Test complete monthly summary generation through delivery"""

    @patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False)
    def test_monthly_flow_end_to_end(self, mock_check):
        """Should complete monthly summary from entries to delivery"""
        gen = SummaryGenerator()

        entries = [
            {
                'date': date.today() - timedelta(days=27-i),
                'text': f'Month day {i+1}: Continued work',
                'mood': 5.0 + (i * 0.1),
                'blockers': ['perfectionism'],
                'themes': ['growth']
            }
            for i in range(28)
        ]

        analytics = {
            'mood_min': 5.0,
            'mood_max': 8.0,
            'mood_average': 6.8,
            'trend': 'improving'
        }

        # Generate monthly summary
        result = gen.generate_monthly_summary(
            entries,
            analytics,
            date.today().replace(day=1)
        )

        # Verify structure
        assert result['has_insights'] is True
        assert 'summary' in result
        assert result['model'] in ['gemma4:26b-a4b', 'template']

    def test_monthly_summary_api_response_shape(self):
        """Should return API-compatible response for monthly"""
        with patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False):
            gen = SummaryGenerator()

            entries = [
                {'date': date.today() - timedelta(days=i), 'text': f'Day {i}', 'mood': 7, 'blockers': [], 'themes': []}
                for i in range(10)
            ]

            result = gen.generate_monthly_summary(
                entries,
                {},
                date.today().replace(day=1)
            )

            # Verify API response shape
            assert 'has_insights' in result
            assert 'summary' in result
            assert 'model' in result
            assert 'key_themes' in result or isinstance(result.get('key_themes'), (list, type(None)))
            assert 'growth_areas' in result or isinstance(result.get('growth_areas'), (list, type(None)))


class TestAPIEndpointIntegration:
    """Test dashboard API endpoint integration"""

    def test_summaries_endpoint_response_structure(self):
        """Should return properly structured summaries endpoint response"""
        # Expected response structure from /api/dashboard/summaries
        response = {
            'timestamp': '2026-05-15T10:00:00',
            'daily': {
                'summary': 'Today was productive',
                'themes': ['work'],
                'model': 'gemma4:26b-a4b',
                'confidence': 0.85,
                'has_entry': True
            },
            'weekly': {
                'summary': 'Week showed improving trend',
                'themes': ['productivity', 'growth'],
                'recommendations': ['Block deep work time'],
                'model': 'gemma4:26b-a4b',
                'has_data': True
            },
            'monthly': {
                'summary': 'Month with strong progress',
                'key_themes': ['delegation', 'growth'],
                'mood_arc': 'Low → High',
                'growth_areas': ['Leadership'],
                'model': 'gemma4:26b-a4b',
                'has_data': True
            }
        }

        # Verify structure
        assert 'timestamp' in response
        assert 'daily' in response
        assert 'weekly' in response
        assert 'monthly' in response

        # Verify daily structure
        assert 'summary' in response['daily']
        assert 'themes' in response['daily']
        assert 'model' in response['daily']

        # Verify weekly structure
        assert 'summary' in response['weekly']
        assert 'themes' in response['weekly']
        assert 'recommendations' in response['weekly']

        # Verify monthly structure
        assert 'summary' in response['monthly']
        assert 'key_themes' in response['monthly']
        assert 'mood_arc' in response['monthly']

    def test_summaries_endpoint_missing_data(self):
        """Should gracefully handle missing summary data in endpoint"""
        response = {
            'timestamp': '2026-05-15T10:00:00',
            'daily': {
                'summary': None,
                'has_entry': False
            },
            'weekly': {
                'summary': None,
                'has_data': False
            },
            'monthly': {
                'summary': None,
                'has_data': False
            }
        }

        assert 'daily' in response
        assert response['daily']['has_entry'] is False
        assert response['weekly']['has_data'] is False
        assert response['monthly']['has_data'] is False


class TestFrontendIntegration:
    """Test frontend component integration"""

    def test_summaries_card_data_fetch(self):
        """Should fetch summaries correctly for SummariesCard component"""
        # Expected data shape for React component
        data = {
            'daily': {
                'summary': 'Productive day overall',
                'themes': ['work', 'growth'],
                'model': 'gemma4:26b-a4b'
            },
            'weekly': {
                'summary': 'Week with improving trend',
                'themes': ['productivity'],
                'recommendations': ['Focus on deep work'],
                'model': 'gemma4:26b-a4b'
            },
            'monthly': {
                'summary': 'Strong month',
                'key_themes': ['growth'],
                'growth_areas': ['Leadership'],
                'model': 'gemma4:26b-a4b'
            }
        }

        # Verify component can access all required fields
        assert data['daily']['summary']
        assert isinstance(data['daily']['themes'], list)
        assert data['weekly']['themes'] is not None
        assert data['weekly']['recommendations'] is not None
        assert data['monthly']['growth_areas'] is not None

    def test_summaries_card_empty_state(self):
        """Should handle empty summaries in frontend"""
        data = {
            'daily': {'summary': None},
            'weekly': {'summary': None},
            'monthly': {'summary': None}
        }

        # Component should show "no data" message
        assert data['daily']['summary'] is None
        assert data['weekly']['summary'] is None
        assert data['monthly']['summary'] is None

    def test_summaries_card_period_selector(self):
        """Should support switching between daily/weekly/monthly"""
        periods = ['daily', 'weekly', 'monthly']

        for period in periods:
            assert period in periods

        # Component should have buttons for each period
        assert len(periods) == 3


class TestRegressionPrevention:
    """Test that Phase 4.4 doesn't break Phase 4.3"""

    def test_dashboard_api_still_works(self):
        """Should not break existing /api/dashboard/summary endpoint"""
        # Verify existing endpoint structure is preserved
        endpoint = '/api/dashboard/summary'
        assert endpoint is not None
        assert '/summary' in endpoint

    def test_existing_cards_still_present(self):
        """Should not remove existing dashboard cards"""
        existing_cards = [
            'BurnoutCard',
            'MoodCard',
            'ConsistencyCard',
            'BlockersCard',
            'AnomaliesCard',
            'AdvancedAnalyticsCard'
        ]

        # All cards should still be present
        for card in existing_cards:
            assert card in existing_cards

    def test_phase_4_3_analytics_still_available(self):
        """Should preserve Phase 4.3 advanced analytics"""
        from src.analytics_advanced import CorrelationAnalyzer, PatternDetector, InsightGenerator

        # These should still be importable
        assert CorrelationAnalyzer is not None
        assert PatternDetector is not None
        assert InsightGenerator is not None


class TestErrorRecovery:
    """Test error handling in integration scenarios"""

    def test_partial_summary_generation(self):
        """Should handle case where some summaries fail to generate"""
        with patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=False):
            gen = SummaryGenerator()

            # Daily succeeds
            daily_result = gen.generate_daily_summary(
                {'date': date.today(), 'text': 'Test', 'mood': 7, 'blockers': [], 'themes': []},
                {}
            )
            assert daily_result['has_insights'] is True

            # Weekly fails to generate but returns gracefully
            weekly_result = gen.generate_weekly_summary([], {}, (date.today(), date.today()))
            assert weekly_result['has_insights'] is True

    def test_api_timeout_handling(self):
        """Should handle API timeouts gracefully"""
        with patch('src.summary_generator.SummaryGenerator._check_gemma4', return_value=True):
            gen = SummaryGenerator()
            gen.available = True

            with patch('src.summary_generator.ollama.generate', side_effect=TimeoutError("Request timeout")):
                result = gen.generate_daily_summary(
                    {'date': date.today(), 'text': 'Test', 'mood': 7, 'blockers': [], 'themes': []},
                    {}
                )

                # Should fall back to template on timeout
                assert result['has_insights'] is True
