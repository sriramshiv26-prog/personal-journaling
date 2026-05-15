"""Tests for Phase 3C: Slack Integration

Tests SlackExporter message formatting and PersonalJournalingSystem Slack methods.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import date, timedelta
import json

from src.slack_exporter import SlackExporter
from src.main import PersonalJournalingSystem


class TestSlackExporter:
    """Test Slack message formatting"""

    @pytest.fixture
    def exporter(self):
        """Create exporter instance"""
        return SlackExporter()

    def test_weekly_message_structure(self, exporter):
        """Should format weekly message with required blocks"""
        weekly_data = {
            'mood': {'average_mood': 7.0, 'trend': 'improving'},
            'themes': {'dominant_themes': ['Career', 'Health']},
            'blockers': {'total': 3},
            'productivity': {'consistency': 85.0},
        }

        message = exporter.export_weekly_message(weekly_data)

        assert message is not None
        assert 'blocks' in message
        assert len(message['blocks']) > 0
        assert message['blocks'][0]['type'] == 'header'

    def test_weekly_message_includes_metrics(self, exporter):
        """Should include all weekly metrics in message"""
        weekly_data = {
            'mood': {'average_mood': 6.5, 'trend': 'declining'},
            'themes': {'dominant_themes': ['Career']},
            'blockers': {'total': 5},
            'productivity': {'consistency': 70.0},
        }

        message = exporter.export_weekly_message(weekly_data)
        message_text = json.dumps(message)

        assert '6.5' in message_text or '6' in message_text
        assert 'declining' in message_text.lower()
        assert '70' in message_text or '70.0' in message_text

    def test_burnout_alert_color_critical(self, exporter):
        """Should color critical burnout alerts in red"""
        burnout = {
            'burnout_risk_score': 85.0,
            'risk_level': 'critical',
            'contributing_factors': ['Declining mood', 'Blocker spike'],
            'factor_scores': {'mood_decline': 20.0, 'blocker_spike': 30.0},
        }

        message = exporter.export_burnout_alert(burnout)
        message_text = json.dumps(message)

        assert 'CRITICAL' in message_text
        assert '85' in message_text

    def test_burnout_alert_color_high(self, exporter):
        """Should color high burnout alerts in orange"""
        burnout = {
            'burnout_risk_score': 72.0,
            'risk_level': 'high',
            'contributing_factors': ['High blocker count'],
            'factor_scores': {'blocker_spike': 25.0},
        }

        message = exporter.export_burnout_alert(burnout)
        message_text = json.dumps(message)

        assert 'HIGH' in message_text
        assert '72' in message_text

    def test_anomaly_alert_grouping(self, exporter):
        """Should group anomalies by type"""
        anomalies = [
            {'type': 'mood_drop', 'severity': 'high', 'date': '2026-05-14'},
            {'type': 'mood_drop', 'severity': 'medium', 'date': '2026-05-13'},
            {'type': 'blocker_spike', 'severity': 'high', 'date': '2026-05-14'},
        ]

        message = exporter.export_anomaly_alert(anomalies)
        message_text = json.dumps(message)

        assert 'Mood Drop' in message_text
        assert 'Blocker Spike' in message_text
        assert '3' in message_text  # Total count

    def test_anomaly_alert_empty_list(self, exporter):
        """Should handle empty anomaly list"""
        message = exporter.export_anomaly_alert([])

        assert message is not None
        assert 'No anomalies detected' in json.dumps(message)


class TestSlackIntegrationMethods:
    """Test Slack integration with PersonalJournalingSystem"""

    @pytest.fixture
    def system(self):
        """Create system instance with Slack enabled"""
        system = PersonalJournalingSystem()
        system.slack_enabled = True
        system.slack_webhook_url = "https://hooks.slack.com/services/TEST"
        return system

    @patch('requests.post')
    def test_send_weekly_digest_posts_to_webhook(self, mock_post, system):
        """Should POST weekly digest to webhook"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        result = system.send_weekly_digest_slack()

        assert result is True
        assert mock_post.called
        assert mock_post.call_args[0][0] == "https://hooks.slack.com/services/TEST"

    @patch('requests.post')
    def test_send_weekly_digest_sends_valid_json(self, mock_post, system):
        """Should POST valid JSON payload"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        system.send_weekly_digest_slack()

        assert mock_post.called
        call_kwargs = mock_post.call_args[1]
        assert 'json' in call_kwargs
        payload = call_kwargs['json']
        assert 'blocks' in payload

    @patch('requests.post')
    def test_send_weekly_digest_handles_webhook_failure(self, mock_post, system):
        """Should handle webhook POST failures gracefully"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_post.return_value = mock_response

        result = system.send_weekly_digest_slack()

        assert result is False

    @patch('requests.post')
    def test_send_burnout_alert_above_threshold(self, mock_post, system):
        """Should send alert when burnout score > threshold"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        system.config['slack_alert_threshold_burnout'] = 60

        with patch.object(system, 'assess_burnout_risk') as mock_assess:
            mock_assess.return_value = {
                'burnout_risk_score': 75.0,
                'risk_level': 'high',
                'contributing_factors': [],
                'factor_scores': {},
            }
            result = system.send_burnout_alert_slack()

        assert result is True
        assert mock_post.called

    @patch('requests.post')
    def test_send_burnout_alert_below_threshold(self, mock_post, system):
        """Should not send alert when burnout score <= threshold"""
        system.config['slack_alert_threshold_burnout'] = 60

        with patch.object(system, 'assess_burnout_risk') as mock_assess:
            mock_assess.return_value = {
                'burnout_risk_score': 50.0,
                'risk_level': 'medium',
                'contributing_factors': [],
                'factor_scores': {},
            }
            result = system.send_burnout_alert_slack()

        assert result is True  # Returns True when no alert needed
        assert not mock_post.called

    @patch('requests.post')
    def test_send_anomaly_alert_high_severity(self, mock_post, system):
        """Should send alert for high severity anomalies"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        system.config['slack_alert_threshold_anomaly_severity'] = 'high'

        with patch.object(system, 'detect_anomalies') as mock_detect:
            mock_detect.return_value = {
                'anomalies': [
                    {'type': 'mood_drop', 'severity': 'high', 'date': '2026-05-14'},
                    {'type': 'blocker_spike', 'severity': 'high', 'date': '2026-05-14'},
                ],
                'count': 2,
            }
            result = system.send_anomaly_alert_slack()

        assert result is True
        assert mock_post.called

    @patch('requests.post')
    def test_send_anomaly_alert_filters_by_severity(self, mock_post, system):
        """Should filter anomalies by severity threshold"""
        system.config['slack_alert_threshold_anomaly_severity'] = 'high'

        with patch.object(system, 'detect_anomalies') as mock_detect:
            mock_detect.return_value = {
                'anomalies': [
                    {'type': 'mood_drop', 'severity': 'low', 'date': '2026-05-14'},
                    {'type': 'blocker_spike', 'severity': 'medium', 'date': '2026-05-14'},
                ],
                'count': 2,
            }
            result = system.send_anomaly_alert_slack()

        assert result is True
        assert not mock_post.called  # No high-severity anomalies

    def test_configure_slack_saves_webhook(self, system):
        """Should save webhook URL to credentials file"""
        webhook_url = "https://hooks.slack.com/services/T123/B456/xyz"

        result = system.configure_slack(webhook_url)

        assert result is True
        assert system.slack_webhook_url == webhook_url
        assert system.slack_enabled is True

    def test_slack_disabled_by_default(self):
        """Should have Slack disabled by default"""
        system = PersonalJournalingSystem()

        assert system.slack_enabled is False or system.slack_webhook_url is None

    @patch('requests.post')
    def test_slack_methods_no_op_when_disabled(self, mock_post):
        """Should not POST when Slack disabled"""
        system = PersonalJournalingSystem()
        system.slack_enabled = False

        result = system.send_weekly_digest_slack()

        assert result is False
        assert not mock_post.called


class TestSlackIntegrationFull:
    """Integration tests for Slack with system"""

    @pytest.fixture
    def system_with_slack(self):
        """System with Slack configured"""
        system = PersonalJournalingSystem()
        system.slack_enabled = True
        system.slack_webhook_url = "https://hooks.slack.com/services/TEST"
        return system

    @patch('requests.post')
    def test_weekly_digest_and_burnout_together(self, mock_post, system_with_slack):
        """Should handle weekly digest + burnout alert together"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        with patch.object(system_with_slack, 'assess_burnout_risk') as mock_assess:
            mock_assess.return_value = {
                'burnout_risk_score': 75.0,
                'risk_level': 'high',
                'contributing_factors': ['Declining mood'],
                'factor_scores': {'mood_decline': 20.0},
            }

            digest_result = system_with_slack.send_weekly_digest_slack()
            alert_result = system_with_slack.send_burnout_alert_slack()

        assert digest_result is True
        assert alert_result is True
        assert mock_post.call_count >= 2

    @patch('requests.post')
    def test_all_slack_methods_callable(self, mock_post, system_with_slack):
        """All four Slack methods should be callable without error"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response

        # Should not raise any exceptions
        try:
            system_with_slack.send_weekly_digest_slack()
            system_with_slack.send_burnout_alert_slack()
            system_with_slack.send_anomaly_alert_slack()
            system_with_slack.configure_slack("https://hooks.slack.com/services/NEW")
        except Exception as e:
            pytest.fail(f"Slack methods raised exception: {e}")
