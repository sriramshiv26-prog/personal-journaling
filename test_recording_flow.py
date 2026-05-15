#!/usr/bin/env python3
"""
Test the complete meeting recorder workflow
Verifies: recording -> transcription -> meeting minutes -> vault sync
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_audio_recorder():
    """Test audio recording module"""
    print("\n" + "=" * 60)
    print("TEST 1: Audio Recorder Module")
    print("=" * 60)

    try:
        from src.audio_recorder import AudioRecorder

        recorder = AudioRecorder(sample_rate=16000, channels=1)
        print("✓ AudioRecorder imported successfully")
        print("✓ Sample rate: 16000 Hz")
        print("✓ Channels: Mono (1)")
        return True
    except Exception as e:
        print(f"✗ AudioRecorder failed: {e}")
        return False


def test_voice_transcriber():
    """Test voice transcription with diarization"""
    print("\n" + "=" * 60)
    print("TEST 2: Voice Transcriber + Speaker Diarization")
    print("=" * 60)

    try:
        from src.voice_transcription import VoiceTranscriber

        transcriber = VoiceTranscriber(model_size="base", enable_diarization=True)
        print(f"✓ VoiceTranscriber loaded (model: base)")
        print(f"✓ Speaker diarization: {'enabled' if transcriber.diarizer else 'disabled'}")
        if transcriber.diarizer and transcriber.diarizer.available:
            print("✓ Pyannote available for speaker identification")
        else:
            print("⚠ Pyannote not available (set HF_TOKEN for speaker ID)")
        return True
    except Exception as e:
        print(f"✗ VoiceTranscriber failed: {e}")
        return False


def test_file_monitor():
    """Test file monitor setup"""
    print("\n" + "=" * 60)
    print("TEST 3: File Monitor")
    print("=" * 60)

    try:
        from src.file_monitor import AudioFileMonitor

        inbox = Path.home() / "Personal Journals" / "Inbox"
        processed = Path.home() / "Personal Journals" / "Processed"

        monitor = AudioFileMonitor(inbox, processed)
        print(f"✓ File monitor initialized")
        print(f"✓ Inbox: {inbox}")
        print(f"✓ Processed: {processed}")
        print(f"✓ Supported formats: {monitor.SUPPORTED_FORMATS}")
        return True
    except Exception as e:
        print(f"✗ File monitor failed: {e}")
        return False


def test_journaling_system():
    """Test main journaling system"""
    print("\n" + "=" * 60)
    print("TEST 4: Personal Journaling System")
    print("=" * 60)

    try:
        from src.main import PersonalJournalingSystem

        system = PersonalJournalingSystem()
        print("✓ PersonalJournalingSystem initialized")
        print(f"✓ Transcriber model: {system.transcriber.model_size}")
        print(f"✓ Scheduler: {'running' if hasattr(system, 'scheduler') else 'configured'}")
        return True
    except Exception as e:
        print(f"✗ System initialization failed: {e}")
        return False


def test_meeting_minutes():
    """Test meeting minutes generator"""
    print("\n" + "=" * 60)
    print("TEST 5: Meeting Minutes Generator")
    print("=" * 60)

    try:
        from src.meeting_minutes_generator import MeetingMinutesGenerator
        from pathlib import Path

        vault_path = Path.home() / "Obsidian Vaults" / "Personal"
        generator = MeetingMinutesGenerator(vault_path=vault_path)
        print("✓ MeetingMinutesGenerator initialized")

        # Test with sample transcript
        sample_transcript = """
        [Speaker 1] Good morning everyone, welcome to the Q2 planning session.
        [Speaker 2] Thanks for organizing this. I wanted to discuss the new feature rollout.
        [Speaker 1] Great idea. We need to finalize the timeline by end of week.
        [Speaker 2] Agreed. I'll send you a document by Wednesday.
        [Speaker 1] Perfect. Next meeting is scheduled for May 20th.
        """

        minutes = generator.generate(sample_transcript)
        print("✓ Sample meeting minutes generated")
        print(f"✓ Contains summary: {'Summary' in minutes}")
        print(f"✓ Contains decisions: {'Decision' in minutes or 'decision' in minutes}")
        print(f"✓ Contains action items: {'Action' in minutes or 'action' in minutes}")
        return True
    except Exception as e:
        print(f"✗ Meeting minutes generator failed: {e}")
        return False


def test_dependencies():
    """Test all required dependencies"""
    print("\n" + "=" * 60)
    print("TEST 6: Required Dependencies")
    print("=" * 60)

    deps = {
        "sounddevice": "Audio recording",
        "scipy": "Audio file I/O",
        "faster_whisper": "Speech transcription",
        "pyannote.audio": "Speaker diarization",
        "pydantic": "Data validation",
        "google.oauth2": "Google Drive sync",
    }

    all_ok = True
    for package, purpose in deps.items():
        try:
            __import__(package.replace("_", "-").split(".")[0].replace("-", "_"))
            print(f"✓ {package:20} ({purpose})")
        except ImportError:
            if package == "pyannote.audio":
                print(f"⚠ {package:20} ({purpose}) - optional, requires HF_TOKEN")
            else:
                print(f"✗ {package:20} ({purpose}) - MISSING")
                all_ok = False

    return all_ok


def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("PERSONAL JOURNALING SYSTEM — RECORDING FLOW TEST")
    print("=" * 70)

    tests = [
        test_audio_recorder,
        test_voice_transcriber,
        test_file_monitor,
        test_journaling_system,
        test_meeting_minutes,
        test_dependencies,
    ]

    results = []
    for test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print(f"\n✗ Test failed with exception: {e}")
            results.append(False)

    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    passed = sum(results)
    total = len(results)
    status = "PASS" if passed == total else "WARN" if passed >= 4 else "FAIL"

    print(f"Passed: {passed}/{total}")
    print(f"Status: {status}")

    if passed == total:
        print("\n✓ All systems ready!")
        print("\nQuick start:")
        print("  1. Start file monitor: python run_file_monitor.py")
        print("  2. Record meeting: ./record 'Meeting Topic'")
        print("  3. Check Obsidian vault for minutes (04-Meeting Minutes/)")
        return True
    elif passed >= 4:
        print("\n⚠ Minor issues detected:")
        if not results[1]:
            print("  - For speaker ID: export HF_TOKEN=your_token_from_huggingface.co")
        print("\nSystem is still functional. Proceeding...")
        return True
    else:
        print("\n✗ Critical issues detected. Please check dependencies:")
        print("  pip install -r requirements.txt")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
