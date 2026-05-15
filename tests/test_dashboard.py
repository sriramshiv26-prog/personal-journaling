"""Tests for Phase 4.2: Web Dashboard

Tests DashboardAPI endpoints for dashboard data aggregation.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import date, timedelta
import json

from src.dashboard_api import DashboardAPI


class TestDashboardAPI:
    """Test dashboard API endpoints"""

    @pytest.fixture
    def mock_system(self):
        """Create mock PersonalJournalingSystem"""
        system = MagicMock()
        system.assess_burnout_risk.return_value = {
            'burnout_risk_score': 65.0,
            'risk_level': 'medium',
            'contributing_factors': ['Declining mood', 'Increased blockers'],
            'factor_scores': {'mood_decline': 20.0, 'blocker_frequency': 15.0},
            'recommendations': ['Take a break', 'Focus on health']
        }

        system.forecast_mood.return_value = {
            'has_sufficient_data': True,
            'forecast_7day': [7.5, 7.6, 7.7, 7.8, 7.9, 8.0, 8.1],
            'trend_direction': 'improving',
            'confidence_r2': 0.85
        }

        system._extract_mood_history.return_value = [5, 6, 6, 7, 7, 7, 8, 8, 8, 9]

        system._extract_blocker_history.return_value = [
            ['work stress', 'communication'],
            ['work stress', 'time management'],
            ['communication', 'health'],
            ['work stress'],
            [],
        ]

        system._extract_consistency.return_value = 75.0

        system.detect_anomalies.return_value = {
            'anomalies': [
                {'type': 'mood_drop', 'severity': 'high', 'date': '2026-05-14', 'context': 'Sudden mood drop'},
            ],
            'count': 1,
            'severity_distribution': {'high': 1, 'medium': 0, 'low': 0}
        }

        system.vault.get_entries.return_value = [
            MagicMock(created_at=MagicMock(date=lambda: date.today() - timedelta(days=i)))
            for i in range(20)
        ]

        return system

    @pytest.fixture
    def dashboard(self, mock_system):
        """Create DashboardAPI instance"""
        return DashboardAPI(mock_system)

    @pytest.fixture
    def client(self, dashboard):
        """Create Flask test client"""
        dashboard.app.config['TESTING'] = True
        return dashboard.app.test_client()

    def test_health_check(self, client):
        """Should return 200 for health check"""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'

    def test_dashboard_summary(self, client):
        """Should return complete dashboard summary"""
        response = client.get('/api/dashboard/summary')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert 'timestamp' in data
        assert 'burnout' in data
        assert 'mood' in data
        assert 'blockers' in data
        assert 'consistency' in data
        assert 'anomalies' in data

    def test_burnout_data(self, client):
        """Should return burnout assessment"""
        response = client.get('/api/dashboard/burnout')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['risk_score'] == 65.0
        assert data['risk_level'] == 'medium'
        assert len(data['contributing_factors']) == 2
        assert data['threshold_alert'] is True  # 65 > 60
        assert data['threshold_recovery'] is False  # 65 <= 75

    def test_burnout_critical_threshold(self, mock_system, client):
        """Should flag critical threshold"""
        mock_system.assess_burnout_risk.return_value = {
            'burnout_risk_score': 80.0,
            'risk_level': 'critical',
            'contributing_factors': ['Severe stress'],
            'factor_scores': {'stress': 80.0},
            'recommendations': ['Take immediate break']
        }

        response = client.get('/api/dashboard/burnout')
        data = json.loads(response.data)
        assert data['threshold_recovery'] is True  # 80 > 75

    def test_mood_data(self, client):
        """Should return mood history and forecast"""
        response = client.get('/api/dashboard/mood')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert len(data['history']) > 0
        assert len(data['forecast']) > 0
        assert data['trend'] == 'improving'
        assert data['current_mood'] == 9
        assert data['average_mood'] > 0
        assert data['min_mood'] == 5
        assert data['max_mood'] == 9

    def test_mood_insufficient_data(self, mock_system, client):
        """Should handle insufficient mood data"""
        mock_system.forecast_mood.return_value = {
            'has_sufficient_data': False,
            'message': 'Need at least 7 days of mood data'
        }

        response = client.get('/api/dashboard/mood')
        data = json.loads(response.data)
        assert data['history'] is not None
        assert data['trend'] == 'unknown'

    def test_blockers_data(self, client):
        """Should return blocker frequency analysis"""
        response = client.get('/api/dashboard/blockers')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert len(data['top_blockers']) > 0

        # Check top blocker (should be 'work stress')
        top = data['top_blockers'][0]
        assert top['name'] == 'work stress'
        assert top['frequency'] == 3

    def test_blockers_unique_count(self, client):
        """Should count unique blockers"""
        response = client.get('/api/dashboard/blockers')
        data = json.loads(response.data)
        # Unique: work stress, communication, time management, health
        assert data['total_unique_blockers'] == 4

    def test_consistency_data(self, client):
        """Should return journaling consistency metrics"""
        response = client.get('/api/dashboard/consistency')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['consistency_percentage'] == 75.0
        assert data['entries_this_month'] > 0
        assert data['days_journaled'] > 0
        assert data['current_streak'] >= 0
        assert data['threshold_alert'] is False  # 75 >= 50

    def test_consistency_alert_threshold(self, mock_system, client):
        """Should alert when consistency low"""
        mock_system._extract_consistency.return_value = 40.0

        response = client.get('/api/dashboard/consistency')
        data = json.loads(response.data)
        assert data['consistency_percentage'] == 40.0
        assert data['threshold_alert'] is True  # 40 < 50

    def test_anomalies_data(self, client):
        """Should return detected anomalies"""
        response = client.get('/api/dashboard/anomalies')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['total_anomalies'] == 1
        assert 'mood_drop' in data['by_type']
        assert data['severity_distribution']['high'] == 1

    def test_anomalies_empty(self, mock_system, client):
        """Should handle empty anomalies"""
        mock_system.detect_anomalies.return_value = {
            'anomalies': [],
            'count': 0,
            'severity_distribution': {}
        }

        response = client.get('/api/dashboard/anomalies')
        data = json.loads(response.data)
        assert data['total_anomalies'] == 0
        assert len(data['anomalies']) == 0

    def test_api_error_handling(self, mock_system, client):
        """Should handle API errors gracefully"""
        mock_system.assess_burnout_risk.side_effect = Exception('Test error')

        response = client.get('/api/dashboard/burnout')
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data

    def test_mood_api_error(self, mock_system, client):
        """Should handle mood API errors"""
        mock_system._extract_mood_history.side_effect = Exception('Mood error')

        response = client.get('/api/dashboard/mood')
        data = json.loads(response.data)
        assert 'history' in data
        assert len(data['history']) == 0  # Fallback to empty

    def test_burnout_data_structure(self, client):
        """Should return correct burnout data structure"""
        response = client.get('/api/dashboard/burnout')
        data = json.loads(response.data)

        required_fields = [
            'risk_score', 'risk_level', 'contributing_factors',
            'factor_scores', 'recommendations', 'threshold_alert',
            'threshold_recovery'
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_mood_data_structure(self, client):
        """Should return correct mood data structure"""
        response = client.get('/api/dashboard/mood')
        data = json.loads(response.data)

        required_fields = [
            'history', 'forecast', 'trend', 'average_mood',
            'current_mood', 'min_mood', 'max_mood'
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_consistency_data_structure(self, client):
        """Should return correct consistency data structure"""
        response = client.get('/api/dashboard/consistency')
        data = json.loads(response.data)

        required_fields = [
            'consistency_percentage', 'entries_this_month',
            'days_journaled', 'current_streak', 'threshold_alert'
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_blockers_data_structure(self, client):
        """Should return correct blockers data structure"""
        response = client.get('/api/dashboard/blockers')
        data = json.loads(response.data)

        required_fields = [
            'top_blockers', 'total_unique_blockers',
            'average_blockers_per_day'
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_anomalies_data_structure(self, client):
        """Should return correct anomalies data structure"""
        response = client.get('/api/dashboard/anomalies')
        data = json.loads(response.data)

        required_fields = [
            'total_anomalies', 'by_type', 'severity_distribution',
            'anomalies'
        ]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"


class TestDashboardDataAggregation:
    """Test data aggregation logic"""

    @pytest.fixture
    def dashboard(self):
        """Create dashboard with real mock"""
        system = MagicMock()
        return DashboardAPI(system)

    def test_burnout_threshold_calculations(self, dashboard):
        """Should correctly calculate threshold flags"""
        assessment = {
            'burnout_risk_score': 60.0,
            'risk_level': 'medium',
            'contributing_factors': [],
            'factor_scores': {},
            'recommendations': []
        }
        dashboard.system.assess_burnout_risk.return_value = assessment

        data = dashboard._get_burnout_data()
        assert data['threshold_alert'] is True  # 60 >= 60
        assert data['threshold_recovery'] is False  # 60 <= 75

    def test_mood_history_date_sequence(self, dashboard):
        """Should generate correct date sequence for mood history"""
        dashboard.system._extract_mood_history.return_value = [5, 6, 7, 8]
        dashboard.system.forecast_mood.return_value = {
            'has_sufficient_data': False
        }

        data = dashboard._get_mood_data()
        assert len(data['history']) == 4

        # Check dates are in correct order
        dates = [h['date'] for h in data['history']]
        assert dates[0] <= dates[-1]

    def test_blocker_aggregation(self, dashboard):
        """Should correctly aggregate blocker frequencies"""
        dashboard.system._extract_blocker_history.return_value = [
            ['work', 'work'],
            ['health'],
            ['work', 'health'],
        ]

        data = dashboard._get_blocker_data()
        blockers = {b['name']: b['frequency'] for b in data['top_blockers']}

        assert blockers.get('work') == 3
        assert blockers.get('health') == 2

    def test_consistency_streak_calculation(self, dashboard):
        """Should calculate journaling streak correctly"""
        today = date.today()
        entries = [
            MagicMock(created_at=MagicMock(date=lambda: today)),
            MagicMock(created_at=MagicMock(date=lambda: today - timedelta(days=1))),
            MagicMock(created_at=MagicMock(date=lambda: today - timedelta(days=2))),
            MagicMock(created_at=MagicMock(date=lambda: today - timedelta(days=4))),  # Gap
        ]

        dashboard.system._extract_consistency.return_value = 70.0
        dashboard.system.vault.get_entries.return_value = entries

        data = dashboard._get_consistency_data()
        assert data['current_streak'] == 3  # Today + 2 previous days


class TestDashboardIntegration:
    """Integration tests for dashboard"""

    @pytest.fixture
    def mock_system(self):
        """Create more realistic mock"""
        system = MagicMock()
        system.assess_burnout_risk.return_value = {
            'burnout_risk_score': 72.0,
            'risk_level': 'high',
            'contributing_factors': ['Work overload', 'Sleep deprivation'],
            'factor_scores': {'work': 35.0, 'sleep': 37.0},
            'recommendations': ['Take vacation', 'Improve sleep schedule']
        }

        system.forecast_mood.return_value = {
            'has_sufficient_data': True,
            'forecast_7day': [7.0] * 7,
            'trend_direction': 'stable',
            'confidence_r2': 0.72
        }

        system._extract_mood_history.return_value = [5 + i*0.5 for i in range(30)]
        system._extract_blocker_history.return_value = [
            ['work overload'] * 2 + ['communication'],
            ['work overload'],
        ]
        system._extract_consistency.return_value = 82.0

        system.detect_anomalies.return_value = {
            'anomalies': [],
            'count': 0,
            'severity_distribution': {}
        }

        return system

    def test_complete_dashboard_summary(self, mock_system):
        """Should generate complete summary with realistic data"""
        dashboard = DashboardAPI(mock_system)
        client = dashboard.app.test_client()

        response = client.get('/api/dashboard/summary')
        assert response.status_code == 200

        data = json.loads(response.data)

        # Verify all sections present
        assert all(key in data for key in ['timestamp', 'burnout', 'mood', 'blockers', 'consistency', 'anomalies'])

        # Verify specific metrics
        assert data['burnout']['risk_level'] == 'high'
        assert data['consistency']['consistency_percentage'] == 82.0
        assert len(data['mood']['history']) > 0
