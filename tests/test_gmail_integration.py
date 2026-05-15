"""Phase 3B: Gmail Integration Tests

Tests for sending weekly journal digests via Gmail API.
"""

import pytest
from pathlib import Path
from datetime import date, timedelta
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock

from src.exporters import EmailExporter


@pytest.fixture
def vault_with_documents():
    """Create vault with sample documents for testing"""
    tmpdir = tempfile.mkdtemp()
    vault_path = Path(tmpdir)

    # Create vault structure
    (vault_path / "00-Daily Notes").mkdir(parents=True, exist_ok=True)
    (vault_path / "03-Planning" / "Weekly").mkdir(parents=True, exist_ok=True)

    # Create daily notes with varied topics
    today = date.today()
    topics = [
        ("Productivity", "Today I focused on deep work. Made great progress."),
        ("Health", "Had a good workout. Feeling energized."),
        ("Meetings", "Too many meetings. Hard to focus."),
        ("Learning", "Started learning new programming language. Making progress."),
        ("Relationships", "Great conversation with team."),
    ]

    for i, (theme, content) in enumerate(topics):
        note_date = today - timedelta(days=i)
        doc_content = f"""---
type: daily_note
date: {note_date}
tags:
  - {theme}
---

# Daily Note

{content}

## Reflection
Reflecting on today's activities.
"""
        filepath = vault_path / "00-Daily Notes" / f"{note_date}.md"
        filepath.write_text(doc_content)

    # Create weekly review
    weekly_content = """---
type: weekly_note
---

# Weekly Review

## What went well
- Made progress on learning goals
- Good team collaboration
"""
    (vault_path / "03-Planning" / "Weekly" / "W21-2026 - Review.md").write_text(weekly_content)

    yield vault_path

    # Cleanup
    shutil.rmtree(tmpdir)


class TestEmailExporterBasics:
    """Tests for email export format"""

    def test_email_export_format(self, vault_with_documents):
        """Verify email export creates proper format"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        email = exporter.export_weekly_digest_email(today)

        assert "subject" in email
        assert "html" in email
        assert "to" in email
        assert "Weekly Digest" in email["subject"]
        assert "<html>" in email["html"]
        assert "Mood" in email["html"]

    def test_email_contains_mood_data(self, vault_with_documents):
        """Verify email includes mood analysis"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        email = exporter.export_weekly_digest_email(today)

        html = email["html"]
        assert "Mood:" in html or "mood" in html.lower()

    def test_email_contains_themes(self, vault_with_documents):
        """Verify email includes theme analysis"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        email = exporter.export_weekly_digest_email(today)

        html = email["html"]
        assert "Primary Themes" in html or "themes" in html.lower()

    def test_email_with_insights(self, vault_with_documents):
        """Verify email includes insights if provided"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        insights = "This week was very productive!"
        email = exporter.export_weekly_digest_email(today, insights_text=insights)

        html = email["html"]
        assert "Insights" in html
        assert insights in html


class TestGmailSending:
    """Tests for Gmail API integration with proper mocking"""

    def test_send_gmail_missing_credentials(self, vault_with_documents):
        """Test Gmail send fails gracefully when credentials missing"""
        exporter = EmailExporter(vault_with_documents)

        with patch('pathlib.Path.exists', return_value=False):
            today = date.today()
            result = exporter.send_weekly_digest_gmail(today)

        assert result is False

    def test_send_gmail_missing_google_auth_module(self, vault_with_documents):
        """Test Gmail send fails gracefully when google-auth-oauthlib not installed"""
        exporter = EmailExporter(vault_with_documents)

        with patch('pathlib.Path.exists', return_value=True):
            # Simulate ImportError by patching the import
            with patch.dict('sys.modules', {'google.auth.transport.requests': None, 'google.oauth2.credentials': None}):
                today = date.today()
                result = exporter.send_weekly_digest_gmail(today)

        assert result is False

    def test_send_weekly_digest_gmail_success(self, vault_with_documents):
        """Test successful Gmail send"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()

        # Mock all the Google APIs
        mock_service = MagicMock()
        mock_service.users().messages().send.return_value.execute.return_value = {'id': 'msg123'}
        mock_service.users().getProfile.return_value.execute.return_value = {'emailAddress': 'user@example.com'}

        mock_creds = MagicMock()
        mock_creds.expired = False
        mock_creds.to_json.return_value = '{}'

        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.open', create=True):
                with patch('google.oauth2.credentials.Credentials.from_authorized_user_file', return_value=mock_creds):
                    with patch('googleapiclient.discovery.build', return_value=mock_service):
                        result = exporter.send_weekly_digest_gmail(today)

        assert result is True

    def test_send_gmail_with_custom_recipient(self, vault_with_documents):
        """Test Gmail send with custom recipient"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()

        mock_service = MagicMock()
        mock_service.users().messages().send.return_value.execute.return_value = {'id': 'msg123'}

        mock_creds = MagicMock()
        mock_creds.expired = False

        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.open', create=True):
                with patch('google.oauth2.credentials.Credentials.from_authorized_user_file', return_value=mock_creds):
                    with patch('googleapiclient.discovery.build', return_value=mock_service):
                        result = exporter.send_weekly_digest_gmail(
                            today,
                            recipient_email='custom@example.com'
                        )

        assert result is True

    def test_send_gmail_with_insights(self, vault_with_documents):
        """Test Gmail send includes insights"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        insights = "Great week of productivity!"

        mock_service = MagicMock()
        mock_service.users().messages().send.return_value.execute.return_value = {'id': 'msg123'}
        mock_service.users().getProfile.return_value.execute.return_value = {'emailAddress': 'user@example.com'}

        mock_creds = MagicMock()
        mock_creds.expired = False

        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.open', create=True):
                with patch('google.oauth2.credentials.Credentials.from_authorized_user_file', return_value=mock_creds):
                    with patch('googleapiclient.discovery.build', return_value=mock_service):
                        result = exporter.send_weekly_digest_gmail(
                            today,
                            insights_text=insights
                        )

        assert result is True

    def test_send_gmail_api_error_handling(self, vault_with_documents):
        """Test Gmail send handles API errors gracefully"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()

        mock_service = MagicMock()
        mock_service.users().messages().send.side_effect = Exception("API Error")
        mock_service.users().getProfile.return_value.execute.return_value = {'emailAddress': 'user@example.com'}

        mock_creds = MagicMock()
        mock_creds.expired = False

        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.open', create=True):
                with patch('google.oauth2.credentials.Credentials.from_authorized_user_file', return_value=mock_creds):
                    with patch('googleapiclient.discovery.build', return_value=mock_service):
                        result = exporter.send_weekly_digest_gmail(today)

        # Should return False on error
        assert result is False

    def test_send_gmail_token_refresh(self, vault_with_documents):
        """Test Gmail send refreshes expired token"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()

        mock_service = MagicMock()
        mock_service.users().messages().send.return_value.execute.return_value = {'id': 'msg123'}
        mock_service.users().getProfile.return_value.execute.return_value = {'emailAddress': 'user@example.com'}

        # Mock expired credentials
        mock_creds = MagicMock()
        mock_creds.expired = True

        with patch('pathlib.Path.exists', return_value=True):
            with patch('pathlib.Path.open', create=True):
                with patch('google.oauth2.credentials.Credentials.from_authorized_user_file', return_value=mock_creds):
                    with patch('google.auth.transport.requests.Request'):
                        with patch('googleapiclient.discovery.build', return_value=mock_service):
                            result = exporter.send_weekly_digest_gmail(today)

        # Should have called refresh on expired creds
        mock_creds.refresh.assert_called()
        assert result is True


class TestGmailEmailFormat:
    """Tests for MIME message formatting"""

    def test_email_has_html_body(self, vault_with_documents):
        """Verify email has HTML part"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        email = exporter.export_weekly_digest_email(today)

        assert "<html>" in email["html"]
        assert "</html>" in email["html"]
        assert "font-family" in email["html"]  # CSS styling

    def test_email_subject_format(self, vault_with_documents):
        """Verify email subject is properly formatted"""
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        email = exporter.export_weekly_digest_email(today)

        subject = email["subject"]
        assert "Weekly Digest" in subject
        assert today.strftime("%B %d, %Y") in subject or today.strftime("%Y") in subject

    def test_email_recipient_defaults_to_self(self, vault_with_documents):
        """Verify email recipient defaults to "self" """
        exporter = EmailExporter(vault_with_documents)
        today = date.today()
        email = exporter.export_weekly_digest_email(today)

        assert email["to"] == "self"
