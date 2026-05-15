"""Google Calendar Integration for Wellbeing Events

Create calendar events for proactive wellbeing interventions:
- Recovery Time blocks when burnout is high
- Check-in reminders for low journaling consistency
- Daily standup/check-in at configured time
- Anomaly alert events for detected pattern changes
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class CalendarManager:
    """Manage personal calendar events for wellbeing interventions"""

    def __init__(self):
        """Initialize calendar manager"""
        self.calendar_id = 'primary'
        self.service = None

    def _get_calendar_service(self):
        """Get or create Google Calendar service with token refresh"""
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build

            token_path = Path.home() / '.config' / 'personal-journaling' / 'token.json'

            if not token_path.exists():
                logger.warning("Calendar credentials not available")
                return None

            creds = Credentials.from_authorized_user_file(
                token_path,
                scopes=['https://www.googleapis.com/auth/calendar']
            )

            if creds.expired and creds.refresh_token:
                creds.refresh(Request())

            self.service = build('calendar', 'v3', credentials=creds)
            return self.service

        except ImportError:
            logger.warning("Google Calendar API libraries not available")
            return None
        except Exception as e:
            logger.error(f"Failed to initialize calendar service: {e}")
            return None

    def create_recovery_block(self, date: str, reason: str = "Burnout Recovery") -> bool:
        """
        Create all-day recovery time block on calendar

        Args:
            date: Date string (YYYY-MM-DD)
            reason: Reason for recovery block

        Returns:
            True if created successfully, False otherwise
        """
        try:
            service = self._get_calendar_service()
            if not service:
                logger.warning("Calendar service not available for recovery block")
                return False

            event = {
                'summary': 'Recovery Time',
                'description': f"Burnout recovery block. {reason}",
                'start': {'date': date},
                'end': {'date': (datetime.strptime(date, '%Y-%m-%d') + timedelta(days=1)).strftime('%Y-%m-%d')},
                'transparency': 'opaque',
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'notification', 'minutes': 60},
                    ]
                }
            }

            created_event = service.events().insert(
                calendarId=self.calendar_id,
                body=event,
                sendNotifications=True
            ).execute()

            logger.info(f"Recovery block created for {date}")
            return True

        except Exception as e:
            logger.error(f"Failed to create recovery block: {e}")
            return False

    def create_checkin_reminder(self, time: str = "21:00") -> bool:
        """
        Create check-in reminder event for today at configured time

        Args:
            time: Time in HH:MM format (default 9 PM)

        Returns:
            True if created successfully, False otherwise
        """
        try:
            service = self._get_calendar_service()
            if not service:
                logger.warning("Calendar service not available for check-in reminder")
                return False

            today = datetime.now().date().isoformat()
            hour, minute = map(int, time.split(':'))
            event_datetime = datetime.combine(
                datetime.strptime(today, '%Y-%m-%d').date(),
                datetime.strptime(time, '%H:%M').time()
            )

            event = {
                'summary': 'Journaling Check-in',
                'description': 'Time to check in on your journaling consistency and wellbeing',
                'start': {
                    'dateTime': event_datetime.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': (event_datetime + timedelta(minutes=15)).isoformat(),
                    'timeZone': 'UTC',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'notification', 'minutes': 5},
                    ]
                }
            }

            service.events().insert(
                calendarId=self.calendar_id,
                body=event,
                sendNotifications=True
            ).execute()

            logger.info(f"Check-in reminder created for {time}")
            return True

        except Exception as e:
            logger.error(f"Failed to create check-in reminder: {e}")
            return False

    def create_daily_standup(self, time: str = "21:00", recurring: bool = True) -> Optional[str]:
        """
        Create daily standup/check-in recurring event

        Args:
            time: Time in HH:MM format (default 9 PM)
            recurring: Whether to make event recurring daily

        Returns:
            Event ID if created successfully, None otherwise
        """
        try:
            service = self._get_calendar_service()
            if not service:
                logger.warning("Calendar service not available for daily standup")
                return None

            hour, minute = map(int, time.split(':'))
            now = datetime.now()
            event_datetime = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

            if event_datetime < now:
                event_datetime = event_datetime + timedelta(days=1)

            event = {
                'summary': 'Daily Journaling Standup',
                'description': 'Daily check-in for reflection, planning, and wellbeing assessment',
                'start': {
                    'dateTime': event_datetime.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': (event_datetime + timedelta(minutes=15)).isoformat(),
                    'timeZone': 'UTC',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'notification', 'minutes': 0},
                        {'method': 'notification', 'minutes': 60},
                    ]
                }
            }

            if recurring:
                event['recurrence'] = ['RRULE:FREQ=DAILY']

            created_event = service.events().insert(
                calendarId=self.calendar_id,
                body=event,
                sendNotifications=True
            ).execute()

            event_id = created_event.get('id')
            logger.info(f"Daily standup created: {event_id}")
            return event_id

        except Exception as e:
            logger.error(f"Failed to create daily standup: {e}")
            return None

    def create_anomaly_alert_event(self, anomalies: List[Dict]) -> bool:
        """
        Create calendar event with detected anomalies

        Args:
            anomalies: List of anomaly dicts with type, severity, date, context

        Returns:
            True if created successfully, False otherwise
        """
        try:
            service = self._get_calendar_service()
            if not service:
                logger.warning("Calendar service not available for anomaly event")
                return False

            if not anomalies:
                return False

            now = datetime.now()
            event_time = now + timedelta(minutes=30)

            anomaly_summary = []
            for anomaly in anomalies[:3]:
                atype = anomaly.get('type', 'unknown').replace('_', ' ').title()
                severity = anomaly.get('severity', 'medium').upper()
                anomaly_summary.append(f"• {atype} ({severity})")

            description = "Anomalies detected in your journaling patterns:\n\n" + "\n".join(anomaly_summary)
            if len(anomalies) > 3:
                description += f"\n... and {len(anomalies) - 3} more"

            event = {
                'summary': f'Anomaly Alert: {len(anomalies)} detected',
                'description': description,
                'start': {
                    'dateTime': event_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': (event_time + timedelta(minutes=15)).isoformat(),
                    'timeZone': 'UTC',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'notification', 'minutes': 0},
                    ]
                }
            }

            service.events().insert(
                calendarId=self.calendar_id,
                body=event,
                sendNotifications=True
            ).execute()

            logger.info(f"Anomaly alert event created for {len(anomalies)} anomalies")
            return True

        except Exception as e:
            logger.error(f"Failed to create anomaly alert event: {e}")
            return False

    def delete_event(self, event_id: str) -> bool:
        """
        Delete calendar event by ID

        Args:
            event_id: Google Calendar event ID

        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            service = self._get_calendar_service()
            if not service:
                return False

            service.events().delete(
                calendarId=self.calendar_id,
                eventId=event_id
            ).execute()

            logger.info(f"Event deleted: {event_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to delete event: {e}")
            return False
