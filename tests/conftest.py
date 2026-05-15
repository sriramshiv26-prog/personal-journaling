"""Pytest configuration and shared fixtures for personal journaling tests"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime, date


@pytest.fixture(scope="session")
def test_data_dir():
    """Directory containing test fixtures"""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def temp_vault(tmp_path):
    """Create temporary Obsidian vault for testing"""
    vault_path = tmp_path / "test_vault"
    vault_path.mkdir()
    return vault_path


@pytest.fixture
def temp_config_dir(tmp_path):
    """Create temporary config directory"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    return config_dir


@pytest.fixture
def sample_config(temp_vault, temp_config_dir):
    """Create test configuration"""
    config = {
        'vault_path': str(temp_vault),
        'transcripts_folder': 'transcripts',
        'reflection_themes': ['Career', 'Health', 'Relationships'],
        'ollama_host': 'http://localhost:11434',
        'ollama_model': 'whisper',
        'drive_backup_folder': 'Personal Journal Backup',
        'sync_interval_minutes': 30,
        'archive_after_days': 30,
    }

    config_file = temp_config_dir / 'test_config.json'
    with open(config_file, 'w') as f:
        json.dump(config, f)

    return config_file


@pytest.fixture
def sample_transcript_data():
    """Create sample transcript data for testing"""
    return {
        'id': 'test_transcript_001',
        'source_file': 'test_audio.m4a',
        'transcript_date': datetime.now().isoformat(),
        'duration_seconds': 120.5,
        'segments': [
            {
                'timestamp_start': 0.0,
                'timestamp_end': 60.0,
                'text': 'Good morning. Today was a great day at work. I made progress on the project.',
                'confidence': 0.95
            },
            {
                'timestamp_start': 60.0,
                'timestamp_end': 120.5,
                'text': 'I also spent time exercising and felt energized. Looking forward to tomorrow.',
                'confidence': 0.92
            }
        ],
        'summary': None,
        'language': 'en',
        'model_used': 'whisper'
    }


@pytest.fixture
def sample_vault_entry_data():
    """Create sample vault entry data"""
    return {
        'id': 'test_entry_001',
        'entry_type': 'voice_journal',
        'title': 'Morning Reflection - Test',
        'content': 'This is test voice journal content.',
        'date': date.today().isoformat(),
        'folder': '02-Voice Journals',
        'tags': ['voice-journal', 'test'],
        'related_entries': []
    }


@pytest.fixture
def mock_ollama_response():
    """Create mock Ollama API response"""
    return {
        'model': 'whisper',
        'response': 'Good morning. Today was productive. I completed the project milestone and went for a run this evening.',
        'done': True,
        'created_at': datetime.now().isoformat(),
        'total_duration': 1500000000,
        'load_duration': 500000000,
        'prompt_eval_count': 0,
        'eval_count': 50,
        'eval_duration': 1000000000
    }


@pytest.fixture
def mock_drive_sync_log():
    """Create mock Google Drive sync log"""
    return {
        'test_transcript_001': {
            'file_id': 'drive_file_123',
            'name': 'test_audio.json',
            'path': 'transcripts/test_audio.json',
            'mime_type': 'application/json',
            'size_bytes': 1024,
            'synced_at': datetime.now().isoformat(),
            'local_path': '/tmp/test_audio.json'
        }
    }


# Markers for test categorization
def pytest_configure(config):
    """Register custom pytest markers"""
    config.addinivalue_line(
        "markers", "integration: integration test (requires services)"
    )
    config.addinivalue_line(
        "markers", "unit: unit test (no external dependencies)"
    )
    config.addinivalue_line(
        "markers", "slow: slow test (takes >1 second)"
    )
    config.addinivalue_line(
        "markers", "requires_ollama: requires Ollama service"
    )
    config.addinivalue_line(
        "markers", "requires_oauth: requires Google Drive OAuth"
    )
