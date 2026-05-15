"""Personal Journaling System Orchestrator

Main workflow: voice recording → transcription → Obsidian sync → Drive backup → reflection prompts
Manages daily/weekly/monthly aggregation and periodic scheduling.
"""

import json
import logging
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import schedule
import time

from .voice_transcription import VoiceTranscriber, VoiceTranscript
from .obsidian_vault import ObsidianVault, VaultEntry
from .google_drive_sync import GoogleDriveSync
from .reflection_templates import (
    DailyReflectionTemplate,
    WeeklyReviewTemplate,
    MonthlyOKRTemplate,
    YearlyRetrospectiveTemplate,
)
from .automations import WeeklyAutoAggregator, MonthlyOKRAutomation
from .exporters import EmailExporter, DocxExporter
from .slack_exporter import SlackExporter
from .gmail_exporter import GmailExporter
from .calendar_manager import CalendarManager
from .summary_generator import SummaryGenerator, JournalEntry
from .insights_llm import InsightGenerator
from .insights_generator import MoodTrendAnalyzer, ChallengeDetector, ProductivityAnalyzer
from .meeting_minutes_generator import MeetingMinutesGenerator
from .vector_search import VectorSearchEngine
from .predictive_analytics import MoodForecaster, BurnoutDetector, AnomalyDetector
from .predictive_insights import PredictiveInsightGenerator
from .report_generator import ReportGenerator


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PersonalJournalingSystem:
    """Main orchestrator for personal journaling workflow"""

    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize the journaling system with config

        Args:
            config_path: Path to config JSON (uses defaults if not provided)
        """
        self.config = self._load_config(config_path)

        # Initialize components
        vault_path = Path(self.config['vault_path']).expanduser()
        self.vault = ObsidianVault(vault_path)
        self.transcriber = VoiceTranscriber(self.config.get('transcriber_model', 'base'))
        self.drive_sync = GoogleDriveSync(vault_path, self.config.get('drive_backup_folder', 'Personal Journal Backup'))

        # Reflection templates
        self.daily_template = DailyReflectionTemplate(self.config.get('reflection_themes'))
        self.weekly_template = WeeklyReviewTemplate()
        self.monthly_template = MonthlyOKRTemplate()
        self.yearly_template = YearlyRetrospectiveTemplate()

        # Tracking
        self.transcripts_dir = vault_path / self.config.get('transcripts_folder', 'transcripts')
        self.transcripts_dir.mkdir(parents=True, exist_ok=True)

        # Phase 2 Analyzers (for input to Phase 3B)
        self.mood_analyzer = MoodTrendAnalyzer()
        self.challenge_detector = ChallengeDetector()
        self.productivity_analyzer = ProductivityAnalyzer()

        # Phase 3B Predictive Analytics Engines
        self.mood_forecaster = MoodForecaster(min_data_points=7)
        self.burnout_detector = BurnoutDetector()
        self.anomaly_detector = AnomalyDetector(z_score_threshold=2.5)
        self.insight_generator = PredictiveInsightGenerator(use_llm=True)

        # Phase 3C Slack Integration
        self.slack_exporter = SlackExporter()
        self.slack_webhook_url = None
        self.slack_enabled = self.config.get('slack_enabled', False)
        self._load_slack_credentials()

        # Phase 3C+ Gmail Integration
        self.gmail_exporter = GmailExporter()
        self.gmail_enabled = self.config.get('gmail_enabled', True)
        self.gmail_recipient_email = None
        self._load_gmail_credentials()

        # Phase 3D Calendar Integration
        self.calendar_manager = CalendarManager()
        self.calendar_enabled = self.config.get('calendar_enabled', True)

        # Phase 4.4 Smart Summaries
        self.summary_generator = SummaryGenerator()
        self.summaries_enabled = self.config.get('summaries_enabled', True)

        # Phase 4.5 Report Generation
        from .dashboard_api import DashboardAPI
        self.dashboard_api = DashboardAPI(self)
        self.report_generator = ReportGenerator(dashboard_api=self.dashboard_api, summary_generator=self.summary_generator)
        self.reports_enabled = self.config.get('reports_enabled', True)
        self.reports_email_recipient = self.config.get('reports_email_recipient', self.gmail_recipient_email)
        self.reports_drive_folder_id = self.config.get('reports_drive_folder_id')

        self.scheduler = None
        if self.summaries_enabled or self.reports_enabled:
            self._setup_scheduler()

        logger.info(f"Journaling system initialized. Vault: {vault_path}")

    def _load_config(self, config_path: Optional[Path] = None) -> Dict:
        """Load configuration from file or use defaults"""
        default_config = {
            'vault_path': '~/Obsidian Vaults/Personal',
            'transcripts_folder': 'transcripts',
            'reflection_themes': ['Career', 'Health', 'Relationships'],
            'transcriber_model': 'base',
            'drive_backup_folder': 'Personal Journal Backup',
            'sync_interval_minutes': 30,
            'archive_after_days': 30,
        }

        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r') as f:
                    file_config = json.load(f)
                    default_config.update(file_config)
                    logger.info(f"Loaded config from {config_path}")
            except Exception as e:
                logger.warning(f"Failed to load config from {config_path}, using defaults: {e}")

        return default_config

    def _load_slack_credentials(self) -> None:
        """Load Slack webhook URL from credentials file"""
        try:
            creds_path = Path.home() / '.config' / 'personal-journaling' / 'slack.json'
            if creds_path.exists():
                with open(creds_path, 'r') as f:
                    creds = json.load(f)
                    self.slack_webhook_url = creds.get('webhook_url')
                    if self.slack_webhook_url:
                        logger.info("Slack webhook loaded successfully")
                    else:
                        logger.warning("Slack webhook URL not found in credentials")
            elif self.slack_enabled:
                logger.warning(f"Slack enabled but credentials not found: {creds_path}")
        except Exception as e:
            logger.warning(f"Failed to load Slack credentials: {e}")

    def _load_gmail_credentials(self) -> None:
        """Load Gmail recipient email from credentials file"""
        try:
            creds_path = Path.home() / '.config' / 'personal-journaling' / 'credentials.json'
            if creds_path.exists():
                with open(creds_path, 'r') as f:
                    creds = json.load(f)
                    self.gmail_recipient_email = creds.get('gmail_recipient_email')
                    if self.gmail_recipient_email and self.gmail_enabled:
                        logger.info("Gmail credentials loaded successfully")
                    elif self.gmail_enabled:
                        logger.warning("Gmail enabled but recipient email not configured")
            elif self.gmail_enabled:
                logger.warning(f"Gmail enabled but credentials not found: {creds_path}")
        except Exception as e:
            logger.warning(f"Failed to load Gmail credentials: {e}")

    def process_voice_journal(self, audio_file: Path, title: str = None, themes: List[str] = None) -> Optional[Path]:
        """
        Process a voice journal: transcribe → create vault entry → sync to Drive

        Args:
            audio_file: Path to audio file (MP3, WAV, M4A, OGG)
            title: Optional title (auto-generated from date if not provided)
            themes: Optional list of themes to tag with

        Returns:
            Path to created vault entry, or None if failed
        """
        try:
            audio_file = Path(audio_file)
            if not audio_file.exists():
                logger.error(f"Audio file not found: {audio_file}")
                return None

            logger.info(f"Processing voice journal: {audio_file.name}")

            # Step 1: Transcribe
            transcript = self.transcriber.transcribe(audio_file)
            logger.info(f"Transcription complete: {len(transcript.segments)} segments")

            # Step 2: Save transcript
            transcript_path = self.transcripts_dir / f"{transcript.id}.json"
            self.transcriber.save_transcript(transcript, transcript_path)

            # Step 3: Create vault entry
            title = title or f"Voice Journal - {date.today().strftime('%Y-%m-%d')}"
            themes = themes or self.config.get('reflection_themes', [])
            mood = self._extract_mood_from_transcript(transcript)

            transcript_text = "\n".join(seg.text for seg in transcript.segments)
            vault_path = self.vault.create_voice_journal(
                title=title,
                date_obj=date.today(),
                transcript=transcript_text,
                themes=themes,
                mood=mood,
            )
            logger.info(f"Created vault entry: {vault_path}")

            # Step 3.5: Generate meeting minutes if transcript looks like a meeting
            meeting_minutes = self._generate_meeting_minutes_if_meeting(transcript_text, title)
            if meeting_minutes:
                logger.info(f"Generated meeting minutes: {meeting_minutes}")

            # Step 4: Sync to Drive
            self.drive_sync.sync_transcript(transcript_path, transcript.id)
            self.drive_sync.sync_markdown_file(vault_path, f"voice-journals/{vault_path.name}")
            if meeting_minutes:
                self.drive_sync.sync_markdown_file(meeting_minutes, f"meeting-minutes/{meeting_minutes.name}")

            logger.info(f"Voice journal processed and synced: {title}")
            return vault_path

        except Exception as e:
            logger.error(f"Error processing voice journal: {e}")
            return None

    def create_daily_reflection(self, date_obj: date = None, mood: int = None) -> Optional[Path]:
        """
        Create daily reflection entry with prompts

        Args:
            date_obj: Date for reflection (defaults to today)
            mood: Mood rating 1-10 (optional)

        Returns:
            Path to created vault entry
        """
        try:
            date_obj = date_obj or date.today()
            logger.info(f"Creating daily reflection for {date_obj.strftime('%Y-%m-%d')}")

            # Generate reflection template
            template_content = self.daily_template.generate_daily_reflection_template(
                date_obj=date_obj,
                mood=mood,
            )

            # Create vault entry
            vault_path = self.vault.create_daily_note(date_obj, mood)

            # Write template content
            vault_path.write_text(template_content, encoding='utf-8')

            logger.info(f"Created daily reflection: {vault_path}")
            return vault_path

        except Exception as e:
            logger.error(f"Error creating daily reflection: {e}")
            return None

    def create_weekly_review(self, week_num: int = None, year: int = None) -> Optional[Path]:
        """
        Create weekly review with aggregation

        Args:
            week_num: ISO week number (defaults to current week)
            year: Year (defaults to current year)

        Returns:
            Path to created vault entry
        """
        try:
            today = date.today()
            if week_num is None:
                week_num = today.isocalendar()[1]
            if year is None:
                year = today.isocalendar()[0]

            logger.info(f"Creating weekly review for W{week_num}-{year}")

            # Aggregate data from daily entries
            what_went_well = self._aggregate_daily_highlights(week_num, year)
            blockers = self._aggregate_daily_blockers(week_num, year)
            priorities = self._get_action_items(week_num, year)

            # Generate template
            template_content = self.weekly_template.generate_weekly_template(
                week_num=week_num,
                year=year,
                entries_count=len(what_went_well),
            )

            # Create vault entry
            vault_path = self.vault.create_weekly_review(
                week_num=week_num,
                year=year,
                what_went_well=what_went_well,
                blockers=blockers,
                next_week_priorities=priorities,
            )

            logger.info(f"Created weekly review: {vault_path}")
            return vault_path

        except Exception as e:
            logger.error(f"Error creating weekly review: {e}")
            return None

    def create_monthly_okr_review(self, month: int = None, year: int = None) -> Optional[Path]:
        """
        Create monthly OKR review

        Args:
            month: Month number (defaults to current month)
            year: Year (defaults to current year)

        Returns:
            Path to created vault entry
        """
        try:
            today = date.today()
            if month is None:
                month = today.month
            if year is None:
                year = today.year

            logger.info(f"Creating monthly OKR review for {year}-{month:02d}")

            # Get active goals
            active_goals = self._get_monthly_goals(month, year)

            # Generate template
            template_content = self.monthly_template.generate_monthly_okr_template(
                month=month,
                year=year,
                active_goals=active_goals,
            )

            # Create vault entry (store in monthly planning folder)
            vault_path = self.vault.vault_path / self.vault.folders['monthly_planning']
            vault_path.mkdir(parents=True, exist_ok=True)

            filename = f"{year}-{month:02d} - OKR Review.md"
            filepath = vault_path / filename
            filepath.write_text(template_content, encoding='utf-8')

            logger.info(f"Created monthly OKR review: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error creating monthly OKR review: {e}")
            return None

    def create_yearly_retrospective(self, year: int = None) -> Optional[Path]:
        """
        Create yearly retrospective

        Args:
            year: Year for retrospective (defaults to last year)

        Returns:
            Path to created vault entry
        """
        try:
            if year is None:
                year = date.today().year - 1

            logger.info(f"Creating yearly retrospective for {year}")

            # Get yearly stats
            goals_achieved = self._get_completed_goals(year)
            total_goals = self._get_total_goals(year)

            # Generate template
            template_content = self.yearly_template.generate_yearly_template(
                year=year,
                goals_achieved=goals_achieved,
                goals_total=total_goals,
            )

            # Create vault entry
            vault_path = self.vault.vault_path / self.vault.folders['yearly_planning']
            vault_path.mkdir(parents=True, exist_ok=True)

            filename = f"{year} - Retrospective.md"
            filepath = vault_path / filename
            filepath.write_text(template_content, encoding='utf-8')

            logger.info(f"Created yearly retrospective: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error creating yearly retrospective: {e}")
            return None

    def sync_to_drive(self) -> bool:
        """Sync all vault entries to Google Drive"""
        try:
            logger.info("Starting Drive sync...")

            # Sync markdown files
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']
            journals_folder = self.vault.vault_path / self.vault.folders['voice_journals']

            synced = 0
            for folder, drive_path in [
                (daily_folder, 'daily-notes'),
                (journals_folder, 'voice-journals'),
            ]:
                if folder.exists():
                    synced += self.drive_sync.sync_folder(folder, drive_path)

            # Check and resolve conflicts
            conflicts = self.drive_sync.check_conflicts()
            if conflicts:
                logger.warning(f"Found {len(conflicts)} sync conflicts, resolving...")
                self.drive_sync.resolve_conflicts()

            logger.info(f"Drive sync complete. Files synced: {synced}")
            return True

        except Exception as e:
            logger.error(f"Error syncing to Drive: {e}")
            return False

    def schedule_periodic_sync(self) -> None:
        """Schedule periodic Drive sync"""
        interval = self.config.get('sync_interval_minutes', 30)
        logger.info(f"Scheduling periodic sync every {interval} minutes")

        schedule.every(interval).minutes.do(self.sync_to_drive)

        # Keep scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)

    def archive_old_entries(self, older_than_days: int = None) -> int:
        """Archive entries older than specified days to reduce database size"""
        older_than_days = older_than_days or self.config.get('archive_after_days', 30)
        logger.info(f"Archiving entries older than {older_than_days} days")

        try:
            archive_folder = self.vault.vault_path / self.vault.folders['archive']
            archive_folder.mkdir(parents=True, exist_ok=True)

            archived_count = 0
            cutoff_date = date.today() - timedelta(days=older_than_days)

            # Archive daily notes
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']
            if daily_folder.exists():
                for entry_file in daily_folder.glob('*.md'):
                    try:
                        entry_date = datetime.strptime(entry_file.stem, '%Y-%m-%d').date()
                        if entry_date < cutoff_date:
                            archive_path = archive_folder / entry_file.name
                            entry_file.rename(archive_path)
                            archived_count += 1
                    except ValueError:
                        pass  # Skip files that don't match date pattern

            logger.info(f"Archived {archived_count} entries")
            return archived_count

        except Exception as e:
            logger.error(f"Error archiving entries: {e}")
            return 0

    # Private helper methods
    def _extract_mood_from_transcript(self, transcript: VoiceTranscript) -> int:
        """Try to extract mood from transcript text (basic sentiment)"""
        text = " ".join(seg.text.lower() for seg in transcript.segments)

        mood_indicators = {
            'great': 8, 'excellent': 9, 'amazing': 9, 'wonderful': 8,
            'good': 7, 'nice': 7, 'happy': 8, 'positive': 7,
            'okay': 5, 'fine': 5, 'alright': 5,
            'bad': 3, 'terrible': 2, 'awful': 2, 'sad': 3,
            'stressed': 4, 'anxious': 4, 'worried': 4,
        }

        for word, score in mood_indicators.items():
            if word in text:
                return score

        return 5  # Default neutral

    def _generate_meeting_minutes_if_meeting(self, transcript_text: str, title: str) -> Optional[Path]:
        """
        Generate meeting minutes if transcript appears to be from a meeting

        Returns:
            Path to meeting minutes file, or None if not a meeting transcript
        """
        try:
            # Check if transcript looks like a meeting (has action items, decisions, participants)
            meeting_keywords = ['action', 'decision', 'we', 'owner', 'due', 'discussed', 'agreed']
            word_count = len(transcript_text.split())
            keyword_count = sum(1 for kw in meeting_keywords if kw.lower() in transcript_text.lower())

            # Only generate minutes if substantial content + meeting-like language
            if word_count < 50 or keyword_count < 2:
                return None

            generator = MeetingMinutesGenerator(self.vault.vault_path)
            minutes_dict = generator.generate_from_transcript(
                transcript_text=transcript_text,
                title=title.replace("Voice Journal -", "Meeting Minutes -"),
                date=date.today().strftime("%Y-%m-%d")
            )

            if "error" in minutes_dict:
                return None

            # Format as markdown
            minutes_md = generator.format_as_markdown(minutes_dict)

            # Save to vault
            meeting_minutes_dir = self.vault.vault_path / "04-Meeting Minutes"
            meeting_minutes_dir.mkdir(parents=True, exist_ok=True)

            minutes_path = meeting_minutes_dir / f"{date.today().strftime('%Y-%m-%d')} - Meeting Minutes.md"
            minutes_path.write_text(minutes_md, encoding='utf-8')

            logger.info(f"Generated meeting minutes: {minutes_path}")
            return minutes_path

        except Exception as e:
            logger.warning(f"Could not generate meeting minutes: {e}")
            return None

    def _aggregate_daily_highlights(self, week_num: int, year: int) -> List[str]:
        """Aggregate highlights from daily notes for the week"""
        # Convert ISO week to date range
        jan_4 = date(year, 1, 4)
        week_start = jan_4 - timedelta(days=jan_4.isocalendar()[2] - 1) + timedelta(weeks=week_num - 1)
        week_end = week_start + timedelta(days=6)

        aggregator = WeeklyAutoAggregator(self.vault.vault_path)
        return aggregator.aggregate_daily_highlights(week_start, week_end)

    def _aggregate_daily_blockers(self, week_num: int, year: int) -> List[str]:
        """Aggregate blockers from daily notes for the week"""
        jan_4 = date(year, 1, 4)
        week_start = jan_4 - timedelta(days=jan_4.isocalendar()[2] - 1) + timedelta(weeks=week_num - 1)
        week_end = week_start + timedelta(days=6)

        aggregator = WeeklyAutoAggregator(self.vault.vault_path)
        return aggregator.aggregate_daily_blockers(week_start, week_end)

    def _get_action_items(self, week_num: int, year: int) -> List[str]:
        """Get action items due for the week"""
        jan_4 = date(year, 1, 4)
        week_start = jan_4 - timedelta(days=jan_4.isocalendar()[2] - 1) + timedelta(weeks=week_num - 1)
        week_end = week_start + timedelta(days=6)

        aggregator = WeeklyAutoAggregator(self.vault.vault_path)
        items = aggregator.get_action_items(week_start, week_end)
        return [item['text'] for item in items]

    def _get_monthly_goals(self, month: int, year: int) -> List[str]:
        """Get active goals for the month"""
        automation = MonthlyOKRAutomation(self.vault.vault_path)
        return automation.get_monthly_goals(month, year)

    def _get_completed_goals(self, year: int) -> int:
        """Count completed goals for the year"""
        automation = MonthlyOKRAutomation(self.vault.vault_path)
        return automation.get_completed_goals(year)

    def _get_total_goals(self, year: int) -> int:
        """Count total goals for the year"""
        automation = MonthlyOKRAutomation(self.vault.vault_path)
        return automation.get_total_goals(year)

    def auto_generate_weekly_review(self, week_num: int = None, year: int = None) -> Optional[Path]:
        """
        Auto-generate weekly review from daily entries

        Args:
            week_num: ISO week number (defaults to current week)
            year: Year (defaults to current year)

        Returns:
            Path to created vault entry
        """
        try:
            today = date.today()
            if week_num is None:
                week_num = today.isocalendar()[1]
            if year is None:
                year = today.isocalendar()[0]

            logger.info(f"Auto-generating weekly review for W{week_num}-{year}")

            aggregator = WeeklyAutoAggregator(self.vault.vault_path)
            review_content = aggregator.auto_generate_weekly_review()

            # Create vault entry
            vault_path = self.vault.vault_path / self.vault.folders['weekly_planning']
            vault_path.mkdir(parents=True, exist_ok=True)

            filename = f"W{week_num:02d}-{year} - Review.md"
            filepath = vault_path / filename
            filepath.write_text(review_content, encoding='utf-8')

            logger.info(f"Auto-generated weekly review: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error auto-generating weekly review: {e}")
            return None

    def auto_generate_monthly_okr(self, month: int = None, year: int = None) -> Optional[Path]:
        """
        Auto-generate monthly OKR review from weekly summaries

        Args:
            month: Month number (defaults to current)
            year: Year (defaults to current)

        Returns:
            Path to created vault entry
        """
        try:
            today = date.today()
            if month is None:
                month = today.month
            if year is None:
                year = today.year

            logger.info(f"Auto-generating monthly OKR for {year}-{month:02d}")

            automation = MonthlyOKRAutomation(self.vault.vault_path)
            okr_content = automation.auto_generate_monthly_okr(month, year)

            # Create vault entry
            vault_path = self.vault.vault_path / self.vault.folders['monthly_planning']
            vault_path.mkdir(parents=True, exist_ok=True)

            filename = f"{year}-{month:02d} - OKR Review.md"
            filepath = vault_path / filename
            filepath.write_text(okr_content, encoding='utf-8')

            logger.info(f"Auto-generated monthly OKR: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error auto-generating monthly OKR: {e}")
            return None

    def send_weekly_digest_gmail(self, week_ending: date = None, recipient_email: str = None, insights_text: str = None) -> bool:
        """
        Send weekly journal digest via Gmail API

        Args:
            week_ending: End date of week (defaults to today)
            recipient_email: Email recipient (defaults to user's Gmail account)
            insights_text: Optional AI-generated insights to include

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if week_ending is None:
                week_ending = date.today()

            exporter = EmailExporter(self.vault.vault_path)
            success = exporter.send_weekly_digest_gmail(
                week_ending,
                recipient_email=recipient_email,
                insights_text=insights_text
            )

            if success:
                logger.info(f"Weekly digest sent for week ending {week_ending}")
            else:
                logger.warning(f"Failed to send weekly digest for week ending {week_ending}")

            return success

        except Exception as e:
            logger.error(f"Error sending weekly digest via Gmail: {e}")
            return False

    def send_weekly_digest_with_ai_insights(self, week_ending: date = None, recipient_email: str = None) -> bool:
        """
        Send weekly digest with AI-generated insights via Gmail

        Requires: InsightGenerator + LlamaClient configured

        Args:
            week_ending: End date of week
            recipient_email: Email recipient

        Returns:
            True if sent successfully
        """
        try:
            if week_ending is None:
                week_ending = date.today()

            # Generate insights
            if not hasattr(self, 'insight_gen'):
                logger.warning("InsightGenerator not configured. Set system.insight_gen = InsightGenerator(...)")
                return False

            logger.info(f"Generating AI insights for week ending {week_ending}")
            insights = self.insight_gen.generate_weekly_insights(days=7)

            # Send with insights
            return self.send_weekly_digest_gmail(
                week_ending,
                recipient_email=recipient_email,
                insights_text=insights
            )

        except Exception as e:
            logger.error(f"Error generating and sending AI insights: {e}")
            return False

    # Phase 3B: Predictive Analytics Methods

    def forecast_mood(self, days: int = 7) -> dict:
        """
        Generate mood forecast for next N days using historical mood trends

        Args:
            days: Number of days to forecast (7 or 30)

        Returns:
            ForecastResult dict with forecast_7day, forecast_30day, confidence, trend_direction
        """
        try:
            logger.info(f"Generating {days}-day mood forecast")

            # Extract mood history from vault
            mood_history = self._extract_mood_history(days=30)

            if not mood_history:
                logger.warning("Insufficient mood history for forecast")
                return {"has_sufficient_data": False, "message": "Need at least 7 days of mood data"}

            # Generate forecast
            forecast_result = self.mood_forecaster.forecast(mood_history, forecast_days=days)

            logger.info(
                f"Mood forecast: {forecast_result.trend_direction} "
                f"(R²={forecast_result.confidence_r2:.2f})"
            )

            return forecast_result.__dict__

        except Exception as e:
            logger.error(f"Error generating mood forecast: {e}")
            return {"has_sufficient_data": False, "message": f"Error: {str(e)}"}

    def assess_burnout_risk(self) -> dict:
        """
        Assess burnout risk using multi-factor scoring

        Returns:
            BurnoutAssessment dict with burnout_risk_score, risk_level, contributing_factors
        """
        try:
            logger.info("Assessing burnout risk")

            # Extract Phase 2 analysis data
            mood_trend = self._extract_mood_trend(days=30)
            challenge_analysis = self._extract_challenge_analysis(days=30)
            productivity_metrics = self._extract_productivity_metrics(days=30)
            theme_analysis = self._extract_theme_analysis(days=30)

            # Generate burnout assessment
            assessment = self.burnout_detector.assess_risk(
                mood_trend=mood_trend,
                challenge_analysis=challenge_analysis,
                productivity_metrics=productivity_metrics,
                theme_analysis=theme_analysis,
            )

            logger.info(
                f"Burnout assessment: {assessment.risk_level} "
                f"({assessment.burnout_risk_score:.0f}/100)"
            )

            return assessment.__dict__

        except Exception as e:
            logger.error(f"Error assessing burnout risk: {e}")
            return {
                "burnout_risk_score": 0.0,
                "risk_level": "unknown",
                "contributing_factors": [],
                "message": f"Error: {str(e)}"
            }

    def detect_anomalies(self, days: int = 30) -> dict:
        """
        Detect anomalies in mood, blockers, and themes over past N days

        Args:
            days: Number of days to analyze

        Returns:
            Dict with anomalies list containing date, type, severity, z_score, context
        """
        try:
            logger.info(f"Detecting anomalies in past {days} days")

            # Extract historical data
            mood_history = self._extract_mood_history(days=days)
            blocker_history = self._extract_blocker_history(days=days)
            theme_history = self._extract_theme_history(days=days)

            # Detect anomalies
            anomalies = self.anomaly_detector.detect_anomalies(
                mood_history=mood_history,
                blocker_history=blocker_history,
                theme_history=theme_history,
            )

            logger.info(f"Detected {len(anomalies)} anomalies")

            return {
                "anomalies": [a.__dict__ for a in anomalies],
                "count": len(anomalies),
            }

        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
            return {"anomalies": [], "count": 0, "message": f"Error: {str(e)}"}

    def generate_predictive_report(self) -> str:
        """
        Generate comprehensive predictive report with forecast, burnout assessment, and anomalies

        Returns:
            Markdown report string
        """
        try:
            logger.info("Generating predictive report")

            # Get all predictive data
            forecast = self.forecast_mood(days=7)
            burnout = self.assess_burnout_risk()
            anomalies = self.detect_anomalies(days=30)

            # Generate contextual insights if burnout risk is elevated
            burnout_insights = ""
            if burnout.get("burnout_risk_score", 0) >= 60:
                recent_entries = self._extract_recent_entries(days=7)
                burnout_insights = self.insight_generator.explain_burnout_risk(
                    burnout_score=burnout.get("burnout_risk_score", 0),
                    contributing_factors=burnout.get("contributing_factors", []),
                    factor_scores=burnout.get("factor_scores", {}),
                    recent_entries=recent_entries,
                )

            # Generate mood forecast insights
            forecast_insights = self.insight_generator.explain_mood_forecast(forecast)

            # Assemble markdown report
            burnout_score = burnout.get('burnout_risk_score', 0)
            risk_level = burnout.get('risk_level', 'unknown')
            report = f"""# Predictive Insights Report

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Mood Forecast (7-Day)

{forecast_insights}

## Burnout Assessment

Score: **{burnout_score:.0f}/100** ({risk_level})

### Contributing Factors
"""

            for factor in burnout.get("contributing_factors", []):
                report += f"\n- {factor}"

            if burnout_insights:
                report += f"\n\n### Detailed Assessment\n\n{burnout_insights}"

            # Anomalies section
            anomaly_list = anomalies.get("anomalies", [])
            if anomaly_list:
                report += "\n\n## Anomalies Detected\n\n"
                for anomaly in sorted(anomaly_list, key=lambda x: x.get("date", ""), reverse=True)[:5]:
                    report += f"- **{anomaly.get('date')}**: {anomaly.get('type')} "
                    report += f"({anomaly.get('severity')}) - {anomaly.get('context')}\n"
            else:
                report += "\n\n## Anomalies\n\nNo significant anomalies detected."

            logger.info("Predictive report generated successfully")
            return report

        except Exception as e:
            logger.error(f"Error generating predictive report: {e}")
            return f"Error generating report: {str(e)}"

    # ────────────────────────────────────────────────────────────────────────────
    # Phase 4.4 Smart Summaries — Scheduling & Delivery
    # ────────────────────────────────────────────────────────────────────────────

    def _setup_scheduler(self) -> None:
        """Setup APScheduler for summary generation and report generation"""
        try:
            from apscheduler.schedulers.background import BackgroundScheduler

            self.scheduler = BackgroundScheduler()
            job_count = 0

            # Phase 4.4: Summary Generation Jobs
            if self.summaries_enabled:
                # Daily summary at 6am
                self.scheduler.add_job(
                    self.schedule_daily_summary,
                    'cron',
                    hour=6,
                    minute=0,
                    id='daily_summary',
                    name='Daily Summary Generation',
                )
                job_count += 1

                # Weekly summary Sunday at 8am
                self.scheduler.add_job(
                    self.schedule_weekly_summary,
                    'cron',
                    day_of_week='sun',
                    hour=8,
                    minute=0,
                    id='weekly_summary',
                    name='Weekly Summary Generation',
                )
                job_count += 1

                # Monthly summary 1st of month at 8am
                self.scheduler.add_job(
                    self.schedule_monthly_summary,
                    'cron',
                    day=1,
                    hour=8,
                    minute=0,
                    id='monthly_summary',
                    name='Monthly Summary Generation',
                )
                job_count += 1

            # Phase 4.5: Report Generation Jobs
            if self.reports_enabled:
                # Monthly report 1st of month at 9am (after summary at 8am)
                self.scheduler.add_job(
                    self.schedule_monthly_report,
                    'cron',
                    day=1,
                    hour=9,
                    minute=0,
                    id='monthly_report',
                    name='Monthly Report Generation',
                )
                job_count += 1

                # Quarterly report 1st of Jan/Apr/Jul/Oct at 9am
                self.scheduler.add_job(
                    self.schedule_quarterly_report,
                    'cron',
                    month='1,4,7,10',
                    day=1,
                    hour=9,
                    minute=0,
                    id='quarterly_report',
                    name='Quarterly Report Generation',
                )
                job_count += 1

            self.scheduler.start()
            logger.info(f"Scheduler started with {job_count} scheduled jobs")

        except Exception as e:
            logger.warning(f"Failed to setup scheduler: {e}")
            self.scheduler = None

    def schedule_daily_summary(self) -> None:
        """Generate and deliver daily summary"""
        try:
            logger.info("Executing scheduled daily summary")

            # Get today's entries
            today = date.today()
            entries = self.vault.get_entries(
                start_date=today,
                end_date=today
            )

            if not entries:
                logger.info("No entries for today, skipping daily summary")
                return

            entry = entries[-1]  # Most recent today

            # Build analytics context
            advanced_analytics = {
                'correlations': {},
                'patterns': {},
                'insights': {'insights': []},
            }

            try:
                mood_history = self._extract_mood_history(days=7)
                weekly_avg = sum(mood_history) / len(mood_history) if mood_history else 0
                advanced_analytics['correlations']['has_sufficient_data'] = len(mood_history) >= 7
            except:
                pass

            # Parse entry
            journal_entry = JournalEntry(
                date=today,
                text=entry.content or '',
                mood=self._extract_entry_mood(entry),
                blockers=self._extract_entry_blockers(entry),
                themes=self._extract_entry_themes(entry),
            )

            # Generate summary
            summary = self.summary_generator.generate_daily_summary(
                journal_entry,
                {'weekly_average_mood': weekly_avg}
            )

            # Deliver to configured channels
            delivery_methods = self.config.get('summaries_delivery_methods', ['email', 'slack'])

            if 'email' in delivery_methods:
                self.send_summary_email(summary, 'daily')
            if 'slack' in delivery_methods:
                self.send_summary_slack(summary, 'daily')
            if 'calendar' in delivery_methods:
                self.send_summary_calendar(summary, 'daily')

            logger.info("Daily summary delivered successfully")

        except Exception as e:
            logger.error(f"Error in schedule_daily_summary: {e}")

    def schedule_weekly_summary(self) -> None:
        """Generate and deliver weekly summary"""
        try:
            logger.info("Executing scheduled weekly summary")

            # Get this week's entries
            today = date.today()
            week_start = today - timedelta(days=today.weekday())
            entries = self.vault.get_entries(period_days=7)

            if len(entries) < 1:
                logger.info("Insufficient entries for weekly summary")
                return

            # Convert entries to JournalEntry objects
            journal_entries = []
            for entry in entries[-7:]:
                journal_entries.append(JournalEntry(
                    date=entry.created_at.date() if entry.created_at else today,
                    text=entry.content or '',
                    mood=self._extract_entry_mood(entry),
                    blockers=self._extract_entry_blockers(entry),
                    themes=self._extract_entry_themes(entry),
                ))

            # Get advanced analytics for context
            from .dashboard_api import DashboardAPI
            api = DashboardAPI(self)
            advanced_analytics = api._get_advanced_analytics_data()

            # Generate summary
            summary = self.summary_generator.generate_weekly_summary(
                journal_entries,
                advanced_analytics,
                week_start
            )

            # Deliver to configured channels
            delivery_methods = self.config.get('summaries_delivery_methods', ['email', 'slack'])

            if 'email' in delivery_methods:
                self.send_summary_email(summary, 'weekly')
            if 'slack' in delivery_methods:
                self.send_summary_slack(summary, 'weekly')
            if 'calendar' in delivery_methods:
                self.send_summary_calendar(summary, 'weekly')

            logger.info("Weekly summary delivered successfully")

        except Exception as e:
            logger.error(f"Error in schedule_weekly_summary: {e}")

    def schedule_monthly_summary(self) -> None:
        """Generate and deliver monthly summary"""
        try:
            logger.info("Executing scheduled monthly summary")

            # Get this month's entries
            today = date.today()
            month_start = today.replace(day=1)
            entries = self.vault.get_entries(period_days=31)

            if len(entries) < 7:
                logger.info("Insufficient entries for monthly summary (need 7+)")
                return

            # Convert entries to JournalEntry objects
            journal_entries = []
            for entry in entries[-31:]:
                journal_entries.append(JournalEntry(
                    date=entry.created_at.date() if entry.created_at else today,
                    text=entry.content or '',
                    mood=self._extract_entry_mood(entry),
                    blockers=self._extract_entry_blockers(entry),
                    themes=self._extract_entry_themes(entry),
                ))

            # Get advanced analytics for context
            from .dashboard_api import DashboardAPI
            api = DashboardAPI(self)
            advanced_analytics = api._get_advanced_analytics_data()

            # Generate summary
            summary = self.summary_generator.generate_monthly_summary(
                journal_entries,
                advanced_analytics,
                month_start
            )

            # Deliver to configured channels
            delivery_methods = self.config.get('summaries_delivery_methods', ['email', 'slack'])

            if 'email' in delivery_methods:
                self.send_summary_email(summary, 'monthly')
            if 'slack' in delivery_methods:
                self.send_summary_slack(summary, 'monthly')
            if 'calendar' in delivery_methods:
                self.send_summary_calendar(summary, 'monthly')

            logger.info("Monthly summary delivered successfully")

        except Exception as e:
            logger.error(f"Error in schedule_monthly_summary: {e}")

    def schedule_monthly_report(self) -> None:
        """Generate and deliver monthly report (Phase 4.5)"""
        try:
            logger.info("Executing scheduled monthly report generation")

            month = date.today().replace(day=1)
            formats = self.config.get('reports_formats_default', ['pdf', 'html'])

            # Generate monthly report
            results = self.report_generator.generate_monthly_report(month, formats)

            if not results or all(v is None for v in results.values()):
                logger.warning("Monthly report generation returned no results")
                return

            # Deliver report via configured channels
            recipients = {}
            if self.reports_email_recipient:
                recipients['email'] = self.reports_email_recipient
            if self.slack_enabled and self.slack_webhook_url:
                recipients['slack'] = self.slack_webhook_url
            if self.reports_drive_folder_id:
                recipients['drive'] = self.reports_drive_folder_id

            if recipients:
                self.report_generator.schedule_report_delivery(month, formats, recipients)
                logger.info(f"Monthly report delivered to {len(recipients)} recipient(s)")
            else:
                logger.info("No delivery recipients configured for monthly report")

        except Exception as e:
            logger.error(f"Error in schedule_monthly_report: {e}")

    def schedule_quarterly_report(self) -> None:
        """Generate and deliver quarterly report (Phase 4.5)"""
        try:
            logger.info("Executing scheduled quarterly report generation")

            today = date.today()
            month = today.month
            year = today.year

            # Determine quarter based on current month
            if month in [1, 2, 3]:
                quarter = 'Q1'
            elif month in [4, 5, 6]:
                quarter = 'Q2'
            elif month in [7, 8, 9]:
                quarter = 'Q3'
            else:
                quarter = 'Q4'

            format_single = self.config.get('reports_format_default', 'pdf')

            # Generate quarterly report
            result = self.report_generator.generate_quarterly_report(quarter, year, format_single)

            if result is None:
                logger.warning("Quarterly report generation returned None")
                return

            # Deliver report via configured channels
            if self.reports_email_recipient:
                logger.info(f"Quarterly report ({quarter} {year}) generated for delivery")
                # Email delivery would happen here via GmailExporter if enabled
            if self.slack_enabled and self.slack_webhook_url:
                logger.info(f"Quarterly report notification would be sent to Slack for {quarter} {year}")
            if self.reports_drive_folder_id:
                logger.info(f"Quarterly report would be uploaded to Drive for {quarter} {year}")

        except Exception as e:
            logger.error(f"Error in schedule_quarterly_report: {e}")

    def send_summary_slack(self, summary: Dict, period: str) -> None:
        """Send summary to Slack"""
        try:
            if not self.slack_enabled or not self.slack_webhook_url:
                logger.warning("Slack not configured or disabled")
                return

            import requests

            # Format message based on period
            if period == 'daily':
                message = {
                    'text': f"📝 Daily Summary - {date.today().strftime('%A, %b %d')}",
                    'blocks': [
                        {
                            'type': 'section',
                            'text': {'type': 'mrkdwn', 'text': f"*Daily Summary*\n{summary.get('summary', 'No summary')}"}
                        }
                    ]
                }
            elif period == 'weekly':
                themes = ", ".join(summary.get('themes', [])[:3])
                message = {
                    'text': f"📊 Weekly Summary",
                    'blocks': [
                        {
                            'type': 'section',
                            'text': {'type': 'mrkdwn', 'text': f"*Weekly Summary*\n{summary.get('summary', '')}\n\n*Themes:* {themes}"}
                        }
                    ]
                }
            else:  # monthly
                themes = ", ".join(summary.get('key_themes', [])[:3])
                message = {
                    'text': f"📈 Monthly Summary",
                    'blocks': [
                        {
                            'type': 'section',
                            'text': {'type': 'mrkdwn', 'text': f"*Monthly Summary*\n{summary.get('summary', '')}\n\n*Key Themes:* {themes}"}
                        }
                    ]
                }

            requests.post(self.slack_webhook_url, json=message)
            logger.info(f"Summary delivered to Slack ({period})")

        except Exception as e:
            logger.warning(f"Failed to send summary to Slack: {e}")

    def send_summary_email(self, summary: Dict, period: str) -> None:
        """Send summary via email"""
        try:
            if not self.gmail_enabled or not self.gmail_recipient_email:
                logger.warning("Email delivery not configured")
                return

            # Format email subject and body
            if period == 'daily':
                subject = f"Daily Summary - {date.today().strftime('%A, %b %d')}"
                body = summary.get('summary', 'No summary available')
            elif period == 'weekly':
                subject = f"Weekly Summary - Week of {(date.today() - timedelta(days=date.today().weekday())).strftime('%b %d')}"
                body = f"{summary.get('summary', '')}\n\nThemes: {', '.join(summary.get('themes', []))}"
            else:  # monthly
                subject = f"Monthly Summary - {date.today().strftime('%B %Y')}"
                body = f"{summary.get('summary', '')}\n\nKey Themes: {', '.join(summary.get('key_themes', []))}"

            # Create HTML email using EmailExporter pattern
            html_body = f"""
            <html><body>
            <h2>{subject}</h2>
            <p>{body.replace(chr(10), '<br>')}</p>
            </body></html>
            """

            # Send via Gmail if method available
            if hasattr(self, '_send_gmail'):
                self._send_gmail(subject, html_body, self.gmail_recipient_email)
            else:
                logger.warning("Gmail delivery method not available")

        except Exception as e:
            logger.warning(f"Failed to send summary via email: {e}")

    def send_summary_calendar(self, summary: Dict, period: str) -> None:
        """Create calendar event for summary"""
        try:
            if not self.calendar_enabled:
                logger.warning("Calendar delivery not enabled")
                return

            # Create event based on period
            if period == 'daily':
                title = f"Daily Summary - {date.today().strftime('%A')}"
                description = summary.get('summary', '')
                event_date = date.today()
            elif period == 'weekly':
                week_start = date.today() - timedelta(days=date.today().weekday())
                title = f"Weekly Summary - Week of {week_start.strftime('%b %d')}"
                description = f"{summary.get('summary', '')}\n\nThemes: {', '.join(summary.get('themes', []))}"
                event_date = week_start + timedelta(days=7)  # End of week
            else:  # monthly
                title = f"Monthly Summary - {date.today().strftime('%B')}"
                description = f"{summary.get('summary', '')}\n\nKey Themes: {', '.join(summary.get('key_themes', []))}"
                event_date = (date.today().replace(day=1) + timedelta(days=32)).replace(day=1)  # First of next month

            # Create event using CalendarManager if available
            if hasattr(self.calendar_manager, 'create_recovery_block'):
                self.calendar_manager.create_recovery_block(event_date, title)
            else:
                logger.warning("Calendar event creation not available")

        except Exception as e:
            logger.warning(f"Failed to create calendar event: {e}")

    def _extract_entry_mood(self, entry) -> int:
        """Extract mood from entry"""
        try:
            if hasattr(entry, 'mood') and entry.mood:
                return entry.mood
            if hasattr(entry, 'content') and entry.content:
                import re
                match = re.search(r'[Mm]ood[:\s]+(\d+)', entry.content)
                if match:
                    return int(match.group(1))
        except:
            pass
        return None

    def _extract_entry_blockers(self, entry) -> List[str]:
        """Extract blockers from entry"""
        try:
            if hasattr(entry, 'blockers') and entry.blockers:
                return entry.blockers
        except:
            pass
        return []

    def _extract_entry_themes(self, entry) -> List[str]:
        """Extract themes from entry"""
        try:
            if hasattr(entry, 'themes') and entry.themes:
                return entry.themes
        except:
            pass
        return []

    # Helper methods for data extraction

    def _extract_mood_history(self, days: int = 30) -> list:
        """Extract mood scores from daily notes"""
        try:
            mood_history = []
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']

            if not daily_folder.exists():
                return mood_history

            cutoff = date.today() - timedelta(days=days)
            for entry_file in sorted(daily_folder.glob('*.md'), reverse=True)[:days]:
                try:
                    entry_date = datetime.strptime(entry_file.stem, '%Y-%m-%d').date()
                    if entry_date < cutoff:
                        continue

                    content = entry_file.read_text(encoding='utf-8')
                    # Extract mood from frontmatter (format: mood: 7)
                    import re
                    match = re.search(r'mood:\s*(\d+)', content)
                    if match:
                        mood_score = float(match.group(1))
                        mood_history.append((entry_date, mood_score))
                except (ValueError, AttributeError):
                    pass

            return sorted(mood_history)

        except Exception as e:
            logger.warning(f"Error extracting mood history: {e}")
            return []

    def _extract_blocker_history(self, days: int = 30) -> list:
        """Extract blocker counts from daily notes"""
        try:
            blocker_history = []
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']

            if not daily_folder.exists():
                return blocker_history

            cutoff = date.today() - timedelta(days=days)
            for entry_file in sorted(daily_folder.glob('*.md'), reverse=True)[:days]:
                try:
                    entry_date = datetime.strptime(entry_file.stem, '%Y-%m-%d').date()
                    if entry_date < cutoff:
                        continue

                    content = entry_file.read_text(encoding='utf-8')
                    # Count blockers section (lines starting with "- " under ## Blockers)
                    blocker_count = 0
                    in_blockers = False
                    for line in content.split('\n'):
                        if '## Blockers' in line or '## Challenges' in line:
                            in_blockers = True
                        elif line.startswith('##'):
                            in_blockers = False
                        elif in_blockers and line.startswith('- '):
                            blocker_count += 1

                    blocker_history.append((entry_date, blocker_count))
                except (ValueError, AttributeError):
                    pass

            return sorted(blocker_history)

        except Exception as e:
            logger.warning(f"Error extracting blocker history: {e}")
            return []

    def _extract_theme_history(self, days: int = 30) -> list:
        """Extract theme frequency from daily notes"""
        try:
            theme_history = []
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']

            if not daily_folder.exists():
                return theme_history

            cutoff = date.today() - timedelta(days=days)
            for entry_file in sorted(daily_folder.glob('*.md'), reverse=True)[:days]:
                try:
                    entry_date = datetime.strptime(entry_file.stem, '%Y-%m-%d').date()
                    if entry_date < cutoff:
                        continue

                    content = entry_file.read_text(encoding='utf-8')
                    # Extract tags (format: #tag or [tag])
                    import re
                    theme_tags = re.findall(r'#(\w+)', content)
                    theme_freq = {}
                    for tag in theme_tags:
                        theme_freq[tag] = theme_freq.get(tag, 0) + 1

                    if theme_freq:
                        theme_history.append((entry_date, theme_freq))
                except (ValueError, AttributeError):
                    pass

            return sorted(theme_history)

        except Exception as e:
            logger.warning(f"Error extracting theme history: {e}")
            return []

    def _extract_mood_trend(self, days: int = 30) -> dict:
        """Extract mood trend data using Phase 2 analyzer"""
        try:
            mood_history = self._extract_mood_history(days=days)
            if not mood_history:
                return {"average_mood": 5.0, "trend": "unknown", "peak_mood": 5, "low_mood": 5}

            moods = [m[1] for m in mood_history]
            avg_mood = sum(moods) / len(moods) if moods else 5.0
            trend = "improving" if moods[-1] > moods[0] else "declining" if moods[-1] < moods[0] else "stable"

            return {
                "average_mood": avg_mood,
                "trend": trend,
                "peak_mood": max(moods),
                "low_mood": min(moods),
            }

        except Exception as e:
            logger.warning(f"Error extracting mood trend: {e}")
            return {"average_mood": 5.0, "trend": "unknown"}

    def _extract_challenge_analysis(self, days: int = 30) -> dict:
        """Extract challenge/blocker data"""
        try:
            blocker_history = self._extract_blocker_history(days=days)
            if not blocker_history:
                return {"blockers": {}, "high_impact_blockers": []}

            recent_blockers = blocker_history[-7:] if len(blocker_history) > 7 else blocker_history
            total_recent = sum(count for _, count in recent_blockers)

            return {
                "blockers": {"total": total_recent},
                "high_impact_blockers": [],
                "blocker_count": total_recent,
            }

        except Exception as e:
            logger.warning(f"Error extracting challenge analysis: {e}")
            return {"blockers": {}, "high_impact_blockers": []}

    def _extract_productivity_metrics(self, days: int = 30) -> dict:
        """Extract productivity/consistency metrics"""
        try:
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']
            if not daily_folder.exists():
                return {"consistency": 0.0, "journaling_frequency": 0.0}

            # Count entries in past N days
            cutoff = date.today() - timedelta(days=days)
            entries = 0
            for entry_file in daily_folder.glob('*.md'):
                try:
                    entry_date = datetime.strptime(entry_file.stem, '%Y-%m-%d').date()
                    if entry_date >= cutoff:
                        entries += 1
                except ValueError:
                    pass

            consistency = (entries / days * 100) if days > 0 else 0.0
            frequency = entries / (days / 7) if days >= 7 else entries  # per week

            return {
                "consistency": consistency,
                "journaling_frequency": frequency,
                "entries_count": entries,
            }

        except Exception as e:
            logger.warning(f"Error extracting productivity metrics: {e}")
            return {"consistency": 0.0, "journaling_frequency": 0.0}

    def _extract_theme_analysis(self, days: int = 30) -> dict:
        """Extract theme frequency analysis"""
        try:
            theme_history = self._extract_theme_history(days=days)
            if not theme_history:
                return {"theme_frequency": {}}

            theme_freq = {}
            for _, themes_dict in theme_history:
                for theme, count in themes_dict.items():
                    theme_freq[theme] = theme_freq.get(theme, 0) + count

            return {"theme_frequency": theme_freq}

        except Exception as e:
            logger.warning(f"Error extracting theme analysis: {e}")
            return {"theme_frequency": {}}

    def _extract_recent_entries(self, days: int = 7) -> list:
        """Extract recent journal entry texts for LLM context"""
        try:
            entries = []
            daily_folder = self.vault.vault_path / self.vault.folders['daily_notes']

            if not daily_folder.exists():
                return entries

            cutoff = date.today() - timedelta(days=days)
            for entry_file in sorted(daily_folder.glob('*.md'), reverse=True)[:days]:
                try:
                    entry_date = datetime.strptime(entry_file.stem, '%Y-%m-%d').date()
                    if entry_date < cutoff:
                        continue

                    content = entry_file.read_text(encoding='utf-8')
                    # Extract main content (first 200 chars)
                    entries.append(content[:200])
                except (ValueError, AttributeError):
                    pass

            return entries

        except Exception as e:
            logger.warning(f"Error extracting recent entries: {e}")
            return []

    def send_weekly_digest_slack(self, week_ending: Optional[date] = None) -> bool:
        """
        Send weekly digest to Slack

        Args:
            week_ending: Date for which to generate summary (uses today if not provided)

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.slack_enabled or not self.slack_webhook_url:
            logger.debug("Slack not enabled or webhook URL missing")
            return False

        try:
            import requests

            week_ending = week_ending or date.today()
            weekly_data = {
                'mood': self._extract_mood_trend(days=7),
                'themes': self._extract_theme_analysis(days=7),
                'blockers': self._extract_challenge_analysis(days=7),
                'productivity': self._extract_productivity_metrics(days=7),
            }

            message = self.slack_exporter.export_weekly_message(weekly_data)
            response = requests.post(self.slack_webhook_url, json=message, timeout=5)

            if response.status_code == 200:
                logger.info("Weekly digest sent to Slack")
                return True
            else:
                logger.error(f"Slack webhook failed: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error sending weekly digest to Slack: {e}")
            return False

    def send_burnout_alert_slack(self) -> bool:
        """
        Send burnout alert to Slack if threshold exceeded

        Returns:
            True if alert sent or no alert needed, False on error
        """
        if not self.slack_enabled or not self.slack_webhook_url:
            logger.debug("Slack not enabled or webhook URL missing")
            return False

        try:
            import requests

            burnout_threshold = self.config.get('slack_alert_threshold_burnout', 60)
            burnout_assessment = self.assess_burnout_risk()

            if burnout_assessment.get('burnout_risk_score', 0) <= burnout_threshold:
                logger.debug(f"Burnout score below threshold ({burnout_threshold}), no alert")
                return True

            message = self.slack_exporter.export_burnout_alert(burnout_assessment)
            response = requests.post(self.slack_webhook_url, json=message, timeout=5)

            if response.status_code == 200:
                logger.info("Burnout alert sent to Slack")
                return True
            else:
                logger.error(f"Slack webhook failed: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error sending burnout alert to Slack: {e}")
            return False

    def send_anomaly_alert_slack(self) -> bool:
        """
        Send anomaly alert to Slack if anomalies detected

        Returns:
            True if alert sent or no anomalies, False on error
        """
        if not self.slack_enabled or not self.slack_webhook_url:
            logger.debug("Slack not enabled or webhook URL missing")
            return False

        try:
            import requests

            threshold_severity = self.config.get('slack_alert_threshold_anomaly_severity', 'high')
            anomalies_result = self.detect_anomalies(days=30)
            anomalies = anomalies_result.get('anomalies', [])

            # Filter for severity threshold
            severity_order = {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}
            filtered_anomalies = [
                a for a in anomalies
                if severity_order.get(a.get('severity', 'low'), 0) >= severity_order.get(threshold_severity, 1)
            ]

            if not filtered_anomalies:
                logger.debug(f"No anomalies above {threshold_severity} threshold")
                return True

            message = self.slack_exporter.export_anomaly_alert(filtered_anomalies)
            response = requests.post(self.slack_webhook_url, json=message, timeout=5)

            if response.status_code == 200:
                logger.info(f"Anomaly alert sent to Slack ({len(filtered_anomalies)} anomalies)")
                return True
            else:
                logger.error(f"Slack webhook failed: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error sending anomaly alert to Slack: {e}")
            return False

    def send_burnout_alert_gmail(self) -> bool:
        """
        Send burnout risk alert via Gmail

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.gmail_enabled or not self.gmail_recipient_email:
            return False

        try:
            burnout_assessment = self.assess_burnout_risk()
            if not burnout_assessment:
                logger.warning("Failed to assess burnout risk for email alert")
                return False

            burnout_score = burnout_assessment.get('burnout_risk_score', 0)
            threshold = self.config.get('gmail_alert_threshold_burnout', 60)

            if burnout_score <= threshold:
                logger.debug(f"Burnout score {burnout_score} below threshold {threshold}, no email sent")
                return True

            html_body = self.gmail_exporter.export_burnout_alert_email(burnout_assessment)
            subject = f"Burnout Alert: {burnout_assessment.get('risk_level', 'unknown').upper()} Risk"

            result = self._send_gmail(subject, html_body, self.gmail_recipient_email)
            if result:
                logger.info(f"Burnout alert emailed ({burnout_score:.0f}/100)")
            return result

        except Exception as e:
            logger.error(f"Error sending burnout alert via Gmail: {e}")
            return False

    def send_anomaly_alert_gmail(self) -> bool:
        """
        Send anomaly detection alert via Gmail

        Returns:
            True if sent successfully, False otherwise
        """
        if not self.gmail_enabled or not self.gmail_recipient_email:
            return False

        try:
            anomalies_result = self.detect_anomalies()
            if not anomalies_result:
                logger.warning("Failed to detect anomalies for email alert")
                return False

            anomalies = anomalies_result.get('anomalies', [])
            threshold_severity = self.config.get('gmail_alert_threshold_anomaly_severity', 'high')

            severity_order = {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}
            threshold_level = severity_order.get(threshold_severity.lower(), 2)

            filtered_anomalies = [
                a for a in anomalies
                if severity_order.get(a.get('severity', 'medium').lower(), 1) >= threshold_level
            ]

            if not filtered_anomalies:
                logger.debug(f"No anomalies >= {threshold_severity} severity, no email sent")
                return True

            html_body = self.gmail_exporter.export_anomaly_alert_email(filtered_anomalies)
            subject = f"Anomaly Alert: {len(filtered_anomalies)} anomalies detected"

            result = self._send_gmail(subject, html_body, self.gmail_recipient_email)
            if result:
                logger.info(f"Anomaly alert emailed ({len(filtered_anomalies)} anomalies)")
            return result

        except Exception as e:
            logger.error(f"Error sending anomaly alert via Gmail: {e}")
            return False

    def _send_gmail(self, subject: str, html_body: str, recipient: str) -> bool:
        """
        Send email via Gmail API

        Args:
            subject: Email subject
            html_body: HTML email body
            recipient: Recipient email address

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            import base64
            from email.mime.text import MIMEText
            from google.auth.transport.requests import Request
            from google.oauth2.service_account import Credentials
            from google.auth.oauthlib.flow import InstalledAppFlow
            from google.oauth2.credentials import Credentials as UserCredentials
            from googleapiclient.discovery import build

            creds = None
            token_path = Path.home() / '.config' / 'personal-journaling' / 'token.json'
            creds_path = Path.home() / '.config' / 'personal-journaling' / 'credentials.json'

            if token_path.exists():
                creds = UserCredentials.from_authorized_user_file(token_path, scopes=['https://www.googleapis.com/auth/gmail.send'])

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    logger.warning("Gmail credentials not available for sending email")
                    return False

            service = build('gmail', 'v1', credentials=creds)

            message = MIMEText(html_body, 'html')
            message['to'] = recipient
            message['from'] = 'me'
            message['subject'] = subject

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            send_message = {'raw': raw_message}

            service.users().messages().send(userId='me', body=send_message).execute()
            logger.info(f"Email sent to {recipient}: {subject}")
            return True

        except ImportError:
            logger.warning("Google API libraries not available for Gmail sending")
            return False
        except Exception as e:
            logger.error(f"Failed to send Gmail: {e}")
            return False

    def configure_slack(self, webhook_url: str) -> bool:
        """
        Configure Slack webhook URL

        Args:
            webhook_url: Slack webhook URL (https://hooks.slack.com/services/...)

        Returns:
            True if saved successfully, False otherwise
        """
        try:
            creds_path = Path.home() / '.config' / 'personal-journaling'
            creds_path.mkdir(parents=True, exist_ok=True)

            slack_creds_file = creds_path / 'slack.json'
            credentials = {
                'webhook_url': webhook_url,
                'bot_token': None,
                'channel_id': None,
            }

            with open(slack_creds_file, 'w') as f:
                json.dump(credentials, f, indent=2)

            self.slack_webhook_url = webhook_url
            self.slack_enabled = True
            logger.info(f"Slack webhook configured: {slack_creds_file}")
            return True

        except Exception as e:
            logger.error(f"Error configuring Slack: {e}")
            return False

    def schedule_recovery_block(self) -> bool:
        """
        Create calendar recovery block if burnout risk is high

        Returns:
            True if successful or no action needed, False on error
        """
        if not self.calendar_enabled:
            return False

        try:
            burnout_assessment = self.assess_burnout_risk()
            if not burnout_assessment:
                logger.warning("Failed to assess burnout for recovery block")
                return False

            burnout_score = burnout_assessment.get('burnout_risk_score', 0)
            threshold = self.config.get('calendar_recovery_threshold', 75)

            if burnout_score > threshold:
                today = date.today().isoformat()
                reason = burnout_assessment.get('risk_level', 'high').upper()
                self.calendar_manager.create_recovery_block(today, f"Burnout {reason}")
                logger.info(f"Recovery block scheduled ({burnout_score:.0f}/100)")
                return True

            logger.debug(f"Burnout {burnout_score:.0f} below recovery threshold {threshold}")
            return True

        except Exception as e:
            logger.error(f"Error scheduling recovery block: {e}")
            return False

    def schedule_checkin_reminder(self) -> bool:
        """
        Create calendar check-in reminder if journaling consistency is low

        Returns:
            True if successful or no action needed, False on error
        """
        if not self.calendar_enabled:
            return False

        try:
            consistency = self._extract_consistency()
            if consistency is None:
                logger.debug("Insufficient data for consistency check")
                return True

            threshold = self.config.get('calendar_consistency_threshold', 50)

            if consistency < threshold:
                time = self.config.get('calendar_checkin_time', '21:00')
                self.calendar_manager.create_checkin_reminder(time)
                logger.info(f"Check-in reminder scheduled (consistency {consistency:.0f}%)")
                return True

            logger.debug(f"Consistency {consistency:.0f}% above threshold {threshold}")
            return True

        except Exception as e:
            logger.error(f"Error scheduling check-in reminder: {e}")
            return False

    def schedule_daily_standup(self) -> Optional[str]:
        """
        Create recurring daily standup event

        Returns:
            Event ID if created successfully, None otherwise
        """
        if not self.calendar_enabled:
            return None

        try:
            time = self.config.get('calendar_standup_time', '21:00')
            event_id = self.calendar_manager.create_daily_standup(time, recurring=True)
            if event_id:
                logger.info(f"Daily standup scheduled: {event_id}")
            return event_id

        except Exception as e:
            logger.error(f"Error scheduling daily standup: {e}")
            return None

    def schedule_anomaly_event(self) -> bool:
        """
        Create calendar event for detected anomalies

        Returns:
            True if successful or no anomalies, False on error
        """
        if not self.calendar_enabled:
            return False

        try:
            anomalies_result = self.detect_anomalies()
            if not anomalies_result:
                logger.debug("Could not detect anomalies for calendar event")
                return True

            anomalies = anomalies_result.get('anomalies', [])
            threshold_severity = self.config.get('calendar_anomaly_severity', 'high')

            severity_order = {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}
            threshold_level = severity_order.get(threshold_severity.lower(), 2)

            filtered_anomalies = [
                a for a in anomalies
                if severity_order.get(a.get('severity', 'medium').lower(), 1) >= threshold_level
            ]

            if filtered_anomalies:
                self.calendar_manager.create_anomaly_alert_event(filtered_anomalies)
                logger.info(f"Anomaly event created for {len(filtered_anomalies)} anomalies")
            else:
                logger.debug(f"No anomalies >= {threshold_severity} severity for event")

            return True

        except Exception as e:
            logger.error(f"Error scheduling anomaly event: {e}")
            return False


def main():
    """CLI entry point for journaling system"""
    import argparse

    parser = argparse.ArgumentParser(description='Personal Journaling System')
    parser.add_argument('--config', type=Path, help='Path to config file')
    parser.add_argument('--init', action='store_true', help='Initialize vault structure')
    parser.add_argument('--daily', action='store_true', help='Create daily reflection')
    parser.add_argument('--voice', type=Path, help='Process voice journal from audio file')
    parser.add_argument('--voice-title', type=str, help='Title for voice journal')
    parser.add_argument('--weekly', action='store_true', help='Create weekly review')
    parser.add_argument('--monthly', action='store_true', help='Create monthly OKR review')
    parser.add_argument('--yearly', action='store_true', help='Create yearly retrospective')
    parser.add_argument('--sync', action='store_true', help='Sync to Google Drive')
    parser.add_argument('--schedule', action='store_true', help='Start periodic sync scheduler')
    parser.add_argument('--archive', action='store_true', help='Archive old entries')

    args = parser.parse_args()

    # Initialize system
    system = PersonalJournalingSystem(args.config)

    # Initialize vault if requested
    if args.init:
        system.vault.initialize_vault()
        print("✓ Vault initialized")
        return

    # Process commands
    if args.voice:
        result = system.process_voice_journal(args.voice, args.voice_title)
        print(f"✓ Voice journal processed: {result}" if result else "✗ Failed to process voice journal")

    if args.daily:
        result = system.create_daily_reflection()
        print(f"✓ Daily reflection created: {result}" if result else "✗ Failed to create reflection")

    if args.weekly:
        result = system.create_weekly_review()
        print(f"✓ Weekly review created: {result}" if result else "✗ Failed to create review")

    if args.monthly:
        result = system.create_monthly_okr_review()
        print(f"✓ Monthly OKR review created: {result}" if result else "✗ Failed to create OKR review")

    if args.yearly:
        result = system.create_yearly_retrospective()
        print(f"✓ Yearly retrospective created: {result}" if result else "✗ Failed to create retrospective")

    if args.sync:
        success = system.sync_to_drive()
        print("✓ Drive sync complete" if success else "✗ Drive sync failed")

    if args.schedule:
        print("Starting periodic sync scheduler (Ctrl+C to stop)...")
        system.schedule_periodic_sync()

    if args.archive:
        count = system.archive_old_entries()
        print(f"✓ Archived {count} entries")


if __name__ == '__main__':
    main()
