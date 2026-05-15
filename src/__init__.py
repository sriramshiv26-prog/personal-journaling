"""Personal Journaling System - Voice journaling + Obsidian + Google Drive"""

from .voice_transcription import VoiceTranscriber, VoiceTranscript, TranscriptSegment
from .obsidian_vault import ObsidianVault, VaultEntry
from .google_drive_sync import GoogleDriveSync, DriveFile
from .reflection_templates import (
    DailyReflectionTemplate,
    WeeklyReviewTemplate,
    MonthlyOKRTemplate,
    YearlyRetrospectiveTemplate,
    PromptGenerator,
    ReflectionPrompt,
)
from .insights_generator import (
    MoodTrendAnalyzer,
    ThemeAnalyzer,
    ChallengeDetector,
    ProductivityAnalyzer,
)
from .insights_llm import InsightGenerator, GoalAnalyzer
from .vector_search import VectorSearchEngine
from .predictive_analytics import MoodForecaster, BurnoutDetector, AnomalyDetector
from .predictive_insights import PredictiveInsightGenerator
from .exporters import DocxExporter, EmailExporter, JsonExporter, MinutesVaultExporter
from .slack_exporter import SlackExporter
from .gmail_exporter import GmailExporter
from .calendar_manager import CalendarManager
from .dashboard_api import DashboardAPI
# from .vector_search import VectorSearchEngine  # Phase 3
from .main import PersonalJournalingSystem

__version__ = '1.0.0'
__all__ = [
    'VoiceTranscriber',
    'VoiceTranscript',
    'TranscriptSegment',
    'ObsidianVault',
    'VaultEntry',
    'GoogleDriveSync',
    'DriveFile',
    'DailyReflectionTemplate',
    'WeeklyReviewTemplate',
    'MonthlyOKRTemplate',
    'YearlyRetrospectiveTemplate',
    'PromptGenerator',
    'ReflectionPrompt',
    'MoodTrendAnalyzer',
    'ThemeAnalyzer',
    'ChallengeDetector',
    'ProductivityAnalyzer',
    'InsightGenerator',
    'GoalAnalyzer',
    'DocxExporter',
    'EmailExporter',
    'JsonExporter',
    'MinutesVaultExporter',
    'SlackExporter',
    'GmailExporter',
    'CalendarManager',
    'DashboardAPI',
    'VectorSearchEngine',
    'MoodForecaster',
    'BurnoutDetector',
    'AnomalyDetector',
    'PredictiveInsightGenerator',
    'PersonalJournalingSystem',
]
