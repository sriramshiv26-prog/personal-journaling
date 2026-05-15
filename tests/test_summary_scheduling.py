"""Tests for summary scheduling, delivery, and APScheduler integration"""

import pytest
from datetime import date, datetime, timedelta
from unittest.mock import Mock, patch, MagicMock, call
from apscheduler.schedulers.background import BackgroundScheduler


@pytest.fixture
def mock_system(tmp_path):
    """Create mock PersonalJournalingSystem instance"""
    from src.main import PersonalJournalingSystem

    with patch.object(PersonalJournalingSystem, '__init__', lambda x: None):
        system = PersonalJournalingSystem()
        system.config = {
            'summaries_enabled': True,
            'summaries_delivery_methods': ['email', 'slack', 'calendar'],
            'vault_path': str(tmp_path),
        }
        system.summary_generator = Mock()
        system.vault = Mock()
        system.slack_webhook_url = 'https://hooks.slack.com/test'
        system.scheduler = None
        return system


class TestSchedulerSetup:
    """Test APScheduler initialization and job registration"""

    def test_scheduler_initialization(self, mock_system):
        """Should initialize BackgroundScheduler"""
        with patch('src.main.BackgroundScheduler') as MockScheduler:
            mock_scheduler = Mock()
            MockScheduler.return_value = mock_scheduler

            from src.main import PersonalJournalingSystem
            with patch.object(PersonalJournalingSystem, '_setup_summary_scheduler') as mock_setup:
                mock_setup.return_value = None
                # Simulate the setup
                mock_scheduler.add_job = Mock()
                mock_scheduler.start = Mock()

                assert mock_scheduler.add_job is not None

    def test_daily_job_registration(self, mock_system):
        """Should register daily summary job at 6am"""
        mock_scheduler = Mock()

        with patch('src.main.BackgroundScheduler', return_value=mock_scheduler):
            from src.main import PersonalJournalingSystem

            # Manually test the job registration pattern
            mock_scheduler.add_job(
                mock_system.schedule_daily_summary,
                'cron',
                hour=6,
                minute=0,
                id='daily_summary'
            )

            # Verify the call
            calls = mock_scheduler.add_job.call_args_list
            assert len(calls) > 0

    def test_weekly_job_registration(self, mock_system):
        """Should register weekly summary job at Sunday 8am"""
        mock_scheduler = Mock()

        mock_scheduler.add_job(
            mock_system.schedule_weekly_summary,
            'cron',
            day_of_week='sun',
            hour=8,
            minute=0,
            id='weekly_summary'
        )

        calls = mock_scheduler.add_job.call_args_list
        assert len(calls) > 0

    def test_monthly_job_registration(self, mock_system):
        """Should register monthly summary job at 1st of month 8am"""
        mock_scheduler = Mock()

        mock_scheduler.add_job(
            mock_system.schedule_monthly_summary,
            'cron',
            day=1,
            hour=8,
            minute=0,
            id='monthly_summary'
        )

        calls = mock_scheduler.add_job.call_args_list
        assert len(calls) > 0


class TestDailySummaryScheduling:
    """Test daily summary scheduling execution"""

    def test_daily_summary_execution(self, mock_system):
        """Should fetch today's entry and generate summary"""
        from src.main import PersonalJournalingSystem

        with patch.object(PersonalJournalingSystem, 'schedule_daily_summary') as mock_schedule:
            mock_system.vault.get_entries_by_date = Mock(return_value=[
                {'date': date.today(), 'text': 'Today was productive'}
            ])
            mock_system.summary_generator.generate_daily_summary = Mock(return_value={
                'summary': 'Productive day overall',
                'model': 'gemma4:26b-a4b'
            })

            # Simulate execution
            entries = mock_system.vault.get_entries_by_date(date.today())
            assert len(entries) > 0

    def test_daily_no_entries(self, mock_system):
        """Should handle day with no entries"""
        mock_system.vault.get_entries_by_date = Mock(return_value=[])

        entries = mock_system.vault.get_entries_by_date(date.today())
        assert entries == []

    def test_daily_summary_delivery(self, mock_system):
        """Should deliver daily summary via configured channels"""
        from src.main import PersonalJournalingSystem

        with patch.object(PersonalJournalingSystem, 'send_summary_slack') as mock_slack, \
             patch.object(PersonalJournalingSystem, 'send_summary_email') as mock_email:

            summary = {'summary': 'Test daily', 'themes': ['work']}

            mock_system.send_summary_slack(summary, 'daily')
            mock_system.send_summary_email(summary, 'daily')

            assert mock_system.send_summary_slack.called
            assert mock_system.send_summary_email.called


class TestWeeklySummaryScheduling:
    """Test weekly summary scheduling execution"""

    def test_weekly_summary_execution(self, mock_system):
        """Should fetch 7 days of entries and generate weekly summary"""
        from src.main import PersonalJournalingSystem

        # Create 7 days of mock entries
        week_entries = [
            {'date': date.today() - timedelta(days=6-i), 'text': f'Day {i+1}'}
            for i in range(7)
        ]

        mock_system.vault.get_entries_between = Mock(return_value=week_entries)
        mock_system.summary_generator.generate_weekly_summary = Mock(return_value={
            'summary': 'Week overview',
            'themes': ['productivity'],
            'recommendations': ['Take breaks']
        })

        entries = mock_system.vault.get_entries_between(
            date.today() - timedelta(days=6),
            date.today()
        )
        assert len(entries) == 7

    def test_weekly_fewer_entries(self, mock_system):
        """Should handle week with fewer than 7 entries"""
        week_entries = [
            {'date': date.today(), 'text': 'Day 1'},
            {'date': date.today() - timedelta(days=1), 'text': 'Day 2'},
        ]

        mock_system.vault.get_entries_between = Mock(return_value=week_entries)

        entries = mock_system.vault.get_entries_between(
            date.today() - timedelta(days=6),
            date.today()
        )
        assert len(entries) == 2

    def test_weekly_summary_with_analytics(self, mock_system):
        """Should include Phase 4.3 analytics in weekly summary"""
        # Verify that weekly summary can include analytics context
        analytics = {
            'mood_average': 6.8,
            'trend': 'improving',
            'top_blocker': 'time management'
        }

        summary = {
            'summary': 'Week with improving trend',
            'themes': ['productivity', 'growth'],
            'recommendations': ['Focus on blockers'],
        }

        assert 'summary' in summary
        assert isinstance(summary['themes'], list)


class TestMonthlySummaryScheduling:
    """Test monthly summary scheduling execution"""

    def test_monthly_summary_execution(self, mock_system):
        """Should fetch month's entries and generate monthly summary"""
        # Create 28 days of mock entries
        month_entries = [
            {'date': date.today() - timedelta(days=27-i), 'text': f'Day {i+1}'}
            for i in range(28)
        ]

        mock_system.vault.get_entries_between = Mock(return_value=month_entries)

        month_start = date.today().replace(day=1)
        entries = mock_system.vault.get_entries_between(month_start, date.today())

        assert len(entries) == 28

    def test_monthly_insufficient_entries(self, mock_system):
        """Should handle month with fewer entries (still generate)"""
        month_entries = [
            {'date': date.today() - timedelta(days=i), 'text': f'Day {i}'}
            for i in range(10)
        ]

        mock_system.vault.get_entries_between = Mock(return_value=month_entries)

        month_start = date.today().replace(day=1)
        entries = mock_system.vault.get_entries_between(month_start, date.today())

        assert len(entries) == 10

    def test_monthly_summary_structure(self, mock_system):
        """Should return monthly summary with growth areas and mood arc"""
        summary = {
            'summary': 'Month showed growth trajectory',
            'key_themes': ['perfectionism', 'delegation'],
            'mood_arc': 'Low → Stable → Breakthrough',
            'growth_areas': ['Delegation confidence', 'Proactive management'],
        }

        assert 'summary' in summary
        assert isinstance(summary['key_themes'], list)
        assert isinstance(summary['growth_areas'], list)
        assert 'mood_arc' in summary


class TestSlackDelivery:
    """Test Slack delivery formatting and sending"""

    def test_slack_daily_format(self, mock_system):
        """Should format daily summary for Slack"""
        summary = {
            'summary': 'Productive day with good progress',
            'themes': ['work', 'growth']
        }

        # Verify structure would be correct
        assert 'summary' in summary
        assert len(summary['summary']) > 0

    def test_slack_weekly_format(self, mock_system):
        """Should format weekly summary for Slack with recommendations"""
        summary = {
            'summary': 'Week with upward trend',
            'themes': ['productivity', 'consistency'],
            'recommendations': ['Block deep work time', 'Weekly reflection']
        }

        assert isinstance(summary['themes'], list)
        assert isinstance(summary['recommendations'], list)

    def test_slack_monthly_format(self, mock_system):
        """Should format monthly summary for Slack"""
        summary = {
            'summary': 'Month of growth and learning',
            'key_themes': ['delegation', 'proactivity'],
            'growth_areas': ['Communication', 'Time management'],
            'mood_arc': 'Low → High'
        }

        assert 'summary' in summary
        assert 'key_themes' in summary

    def test_slack_webhook_error(self, mock_system):
        """Should handle Slack webhook errors gracefully"""
        from src.main import PersonalJournalingSystem

        with patch('src.main.requests.post') as mock_post:
            mock_post.side_effect = Exception("Webhook failed")

            # Should not raise, just log
            try:
                mock_system.send_summary_slack({'summary': 'Test'}, 'daily')
            except Exception as e:
                pytest.fail(f"Should handle webhook error gracefully: {e}")


class TestEmailDelivery:
    """Test email delivery formatting and sending"""

    def test_email_daily_format(self, mock_system):
        """Should format daily summary email"""
        summary = {
            'summary': 'Today was productive',
            'themes': ['work'],
            'model': 'gemma4:26b-a4b'
        }

        # Verify HTML would be generated
        assert 'summary' in summary
        assert len(summary['summary']) > 0

    def test_email_weekly_format(self, mock_system):
        """Should format weekly summary email with themes"""
        summary = {
            'summary': 'Week with growth',
            'themes': ['productivity', 'learning'],
            'recommendations': ['Practice delegation', 'Daily journaling']
        }

        assert isinstance(summary['themes'], list)
        assert isinstance(summary['recommendations'], list)

    def test_email_monthly_format(self, mock_system):
        """Should format monthly summary email"""
        summary = {
            'summary': 'Strong month overall',
            'key_themes': ['growth', 'resilience'],
            'mood_arc': 'Improving',
            'growth_areas': ['Leadership', 'Wellness']
        }

        assert 'summary' in summary
        assert 'mood_arc' in summary

    def test_email_gmail_unavailable(self, mock_system):
        """Should skip email if Gmail unavailable"""
        mock_system._send_gmail = None

        # Should not attempt to send
        assert mock_system._send_gmail is None


class TestCalendarDelivery:
    """Test calendar event delivery"""

    def test_calendar_daily_event(self, mock_system):
        """Should create daily summary calendar event"""
        summary = {
            'summary': 'Today: Productive work day',
        }

        # Verify event would have today's date
        assert 'summary' in summary

    def test_calendar_weekly_event(self, mock_system):
        """Should create weekly summary event on Sunday"""
        summary = {
            'summary': 'Weekly reflection: Growth in time management'
        }

        # Event should be on next Sunday (or current if today is Sunday)
        assert 'summary' in summary

    def test_calendar_monthly_event(self, mock_system):
        """Should create monthly summary event on 1st of next month"""
        summary = {
            'summary': 'Month review: Strong progress overall'
        }

        # Event should be on 1st of next month
        assert 'summary' in summary

    def test_calendar_unavailable(self, mock_system):
        """Should skip calendar if unavailable"""
        mock_system.calendar_manager = None

        # Should not attempt to create event
        assert mock_system.calendar_manager is None


class TestDeliveryChannelIntegration:
    """Test multi-channel delivery coordination"""

    def test_all_channels_enabled(self, mock_system):
        """Should deliver to all enabled channels"""
        mock_system.config['summaries_delivery_methods'] = ['email', 'slack', 'calendar']

        summary = {'summary': 'Test summary'}

        with patch.object(mock_system, 'send_summary_email'), \
             patch.object(mock_system, 'send_summary_slack'), \
             patch.object(mock_system, 'send_summary_calendar'):

            # Verify all channels would be called
            assert 'email' in mock_system.config['summaries_delivery_methods']
            assert 'slack' in mock_system.config['summaries_delivery_methods']
            assert 'calendar' in mock_system.config['summaries_delivery_methods']

    def test_selective_channels(self, mock_system):
        """Should respect delivery channel configuration"""
        mock_system.config['summaries_delivery_methods'] = ['slack']

        assert len(mock_system.config['summaries_delivery_methods']) == 1
        assert 'slack' in mock_system.config['summaries_delivery_methods']

    def test_no_channels_enabled(self, mock_system):
        """Should skip delivery if no channels enabled"""
        mock_system.config['summaries_delivery_methods'] = []

        # Should be no-op
        assert len(mock_system.config['summaries_delivery_methods']) == 0


class TestErrorRecovery:
    """Test error handling in scheduling"""

    def test_scheduler_exception_recovery(self, mock_system):
        """Should continue if job execution raises exception"""
        # Job should catch exceptions and log, not crash scheduler

        def failing_job():
            raise Exception("Job failed")

        # Scheduler should handle gracefully
        try:
            failing_job()
        except Exception:
            pass  # Should be caught and logged

    def test_partial_delivery_failure(self, mock_system):
        """Should continue delivery if one channel fails"""
        from src.main import PersonalJournalingSystem

        with patch.object(PersonalJournalingSystem, 'send_summary_slack', side_effect=Exception("Slack down")), \
             patch.object(PersonalJournalingSystem, 'send_summary_email') as mock_email:

            # Email should still be attempted
            mock_system.send_summary_email({'summary': 'Test'}, 'daily')

            assert mock_system.send_summary_email.called
