"""Tests for Phase 3D: Calendar Integration

Tests CalendarManager event creation and PersonalJournalingSystem calendar methods.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import date, timedelta
import json

from src.calendar_manager import CalendarManager
from src.main import PersonalJournalingSystem


class TestCalendarManager:
    """Test calendar event creation"""

    @pytest.fixture
    def manager(self):
        """Create manager instance"""
        return CalendarManager()

    @patch('src.calendar_manager.Path')
    @patch('src.calendar_manager.build')
    def test_recovery_block_creation(self, mock_build, mock_path, manager):
        """Should create all-day recovery block event"""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_path.return_value.exists.return_value = True

        today = date.today().isoformat()
        result = manager.create_recovery_block(today, "Burnout Recovery")

        assert result is True
        mock_service.events().insert.assert_called_once()

    @patch('src.calendar_manager.Path')
    @patch('src.calendar_manager.build')
    def test_checkin_reminder_creation(self, mock_build, mock_path, manager):
        """Should create timed check-in reminder event"""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_path.return_value.exists.return_value = True

        result = manager.create_checkin_reminder("21:00")

        assert result is True
        mock_service.events().insert.assert_called_once()

    @patch('src.calendar_manager.Path')
    @patch('src.calendar_manager.build')
    def test_daily_standup_creation(self, mock_build, mock_path, manager):
        """Should create recurring daily standup event"""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_path.return_value.exists.return_value = True
        mock_service.events().insert().execute.return_value = {'id': 'event123'}

        event_id = manager.create_daily_standup("21:00", recurring=True)

        assert event_id == 'event123'
        mock_service.events().insert.assert_called_once()
        call_args = mock_service.events().insert.call_args
        assert 'RRULE:FREQ=DAILY' in call_args[1]['body']['recurrence']

    @patch('src.calendar_manager.Path')
    @patch('src.calendar_manager.build')
    def test_anomaly_alert_event(self, mock_build, mock_path, manager):
        """Should create event with anomaly details"""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_path.return_value.exists.return_value = True

        anomalies = [
            {'type': 'mood_drop', 'severity': 'high', 'date': '2026-05-14'},
            {'type': 'blocker_spike', 'severity': 'medium', 'date': '2026-05-13'},
        ]

        result = manager.create_anomaly_alert_event(anomalies)

        assert result is True
        mock_service.events().insert.assert_called_once()
        call_args = mock_service.events().insert.call_args
        assert 'Anomaly Alert: 2 detected' in call_args[1]['body']['summary']

    @patch('src.calendar_manager.Path')
    @patch('src.calendar_manager.build')
    def test_event_deletion(self, mock_build, mock_path, manager):
        """Should delete calendar event by ID"""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_path.return_value.exists.return_value = True

        result = manager.delete_event('event123')

        assert result is True
        mock_service.events().delete.assert_called_once_with(
            calendarId='primary',
            eventId='event123'
        )

    @patch('src.calendar_manager.Path')
    @patch('src.calendar_manager.build')
    def test_anomaly_event_empty_list(self, mock_build, mock_path, manager):
        """Should handle empty anomaly list gracefully"""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_path.return_value.exists.return_value = True

        result = manager.create_anomaly_alert_event([])

        assert result is False
        mock_service.events().insert.assert_not_called()


class TestCalendarIntegrationMethods:
    """Test calendar scheduling with PersonalJournalingSystem"""

    @pytest.fixture
    def system(self):
        """Create system instance with Calendar enabled"""
        system = PersonalJournalingSystem()
        system.calendar_enabled = True
        return system

    def test_calendar_disabled_by_default_config(self):
        """Calendar should be enabled by default per new config"""
        system = PersonalJournalingSystem()
        assert system.calendar_enabled is True

    @patch.object(PersonalJournalingSystem, 'assess_burnout_risk')
    @patch.object(CalendarManager, 'create_recovery_block')
    def test_schedule_recovery_block_above_threshold(self, mock_create, mock_assess, system):
        """Should create recovery block when burnout > threshold"""
        mock_assess.return_value = {
            'burnout_risk_score': 80.0,
            'risk_level': 'critical',
            'contributing_factors': [],
            'factor_scores': {},
        }
        mock_create.return_value = True

        result = system.schedule_recovery_block()

        assert result is True
        mock_create.assert_called_once()

    @patch.object(PersonalJournalingSystem, 'assess_burnout_risk')
    @patch.object(CalendarManager, 'create_recovery_block')
    def test_schedule_recovery_block_below_threshold(self, mock_create, mock_assess, system):
        """Should not create block when burnout <= threshold"""
        mock_assess.return_value = {
            'burnout_risk_score': 50.0,
            'risk_level': 'medium',
            'contributing_factors': [],
            'factor_scores': {},
        }

        result = system.schedule_recovery_block()

        assert result is True
        mock_create.assert_not_called()

    @patch.object(PersonalJournalingSystem, '_extract_consistency')
    @patch.object(CalendarManager, 'create_checkin_reminder')
    def test_schedule_checkin_low_consistency(self, mock_create, mock_consistency, system):
        """Should create check-in reminder when consistency < threshold"""
        mock_consistency.return_value = 30.0
        mock_create.return_value = True

        result = system.schedule_checkin_reminder()

        assert result is True
        mock_create.assert_called_once()

    @patch.object(PersonalJournalingSystem, '_extract_consistency')
    @patch.object(CalendarManager, 'create_checkin_reminder')
    def test_schedule_checkin_high_consistency(self, mock_create, mock_consistency, system):
        """Should not create reminder when consistency >= threshold"""
        mock_consistency.return_value = 80.0

        result = system.schedule_checkin_reminder()

        assert result is True
        mock_create.assert_not_called()

    @patch.object(CalendarManager, 'create_daily_standup')
    def test_schedule_daily_standup(self, mock_create, system):
        """Should create recurring daily standup"""
        mock_create.return_value = 'event456'

        event_id = system.schedule_daily_standup()

        assert event_id == 'event456'
        mock_create.assert_called_once_with('21:00', recurring=True)

    @patch.object(PersonalJournalingSystem, 'detect_anomalies')
    @patch.object(CalendarManager, 'create_anomaly_alert_event')
    def test_schedule_anomaly_event_high_severity(self, mock_create, mock_detect, system):
        """Should create event for high-severity anomalies"""
        mock_detect.return_value = {
            'anomalies': [
                {'type': 'mood_drop', 'severity': 'high', 'date': '2026-05-14'},
            ],
            'count': 1,
        }
        mock_create.return_value = True

        result = system.schedule_anomaly_event()

        assert result is True
        mock_create.assert_called_once()

    @patch.object(PersonalJournalingSystem, 'detect_anomalies')
    @patch.object(CalendarManager, 'create_anomaly_alert_event')
    def test_schedule_anomaly_filters_by_severity(self, mock_create, mock_detect, system):
        """Should filter anomalies by severity threshold"""
        system.config['calendar_anomaly_severity'] = 'high'
        mock_detect.return_value = {
            'anomalies': [
                {'type': 'mood_drop', 'severity': 'low', 'date': '2026-05-14'},
                {'type': 'blocker_spike', 'severity': 'medium', 'date': '2026-05-13'},
            ],
            'count': 2,
        }

        result = system.schedule_anomaly_event()

        assert result is True
        mock_create.assert_not_called()

    def test_calendar_disabled_no_operations(self, system):
        """Calendar methods should be no-ops when disabled"""
        system.calendar_enabled = False

        assert system.schedule_recovery_block() is False
        assert system.schedule_checkin_reminder() is False
        assert system.schedule_daily_standup() is None
        assert system.schedule_anomaly_event() is False


class TestCalendarIntegrationFull:
    """Integration tests for calendar with system"""

    @pytest.fixture
    def system_with_calendar(self):
        """System with Calendar enabled"""
        system = PersonalJournalingSystem()
        system.calendar_enabled = True
        return system

    @patch.object(PersonalJournalingSystem, 'assess_burnout_risk')
    @patch.object(PersonalJournalingSystem, 'detect_anomalies')
    @patch.object(CalendarManager, 'create_recovery_block')
    @patch.object(CalendarManager, 'create_anomaly_alert_event')
    def test_recovery_and_anomaly_together(self, mock_anomaly, mock_recovery,
                                            mock_detect, mock_assess, system_with_calendar):
        """Should handle recovery block + anomaly alert together"""
        mock_assess.return_value = {
            'burnout_risk_score': 80.0,
            'risk_level': 'high',
            'contributing_factors': ['Declining mood'],
            'factor_scores': {'mood_decline': 20.0},
        }
        mock_detect.return_value = {
            'anomalies': [
                {'type': 'mood_drop', 'severity': 'high', 'date': '2026-05-14'},
            ],
            'count': 1,
        }
        mock_recovery.return_value = True
        mock_anomaly.return_value = True

        recovery_result = system_with_calendar.schedule_recovery_block()
        anomaly_result = system_with_calendar.schedule_anomaly_event()

        assert recovery_result is True
        assert anomaly_result is True
        assert mock_recovery.called
        assert mock_anomaly.called

    @patch.object(CalendarManager, 'create_recovery_block')
    @patch.object(CalendarManager, 'create_checkin_reminder')
    @patch.object(CalendarManager, 'create_daily_standup')
    @patch.object(CalendarManager, 'create_anomaly_alert_event')
    def test_all_calendar_methods_callable(self, mock_anomaly, mock_standup,
                                           mock_checkin, mock_recovery, system_with_calendar):
        """All calendar methods should be callable without error"""
        mock_recovery.return_value = True
        mock_checkin.return_value = True
        mock_standup.return_value = 'event_id'
        mock_anomaly.return_value = True

        try:
            system_with_calendar.schedule_recovery_block()
            system_with_calendar.schedule_checkin_reminder()
            system_with_calendar.schedule_daily_standup()
            system_with_calendar.schedule_anomaly_event()
        except Exception as e:
            pytest.fail(f"Calendar methods raised exception: {e}")
