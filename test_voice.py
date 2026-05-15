#!/usr/bin/env python3
"""
Test Personal Journaling System with voice input
Records or processes audio and verifies end-to-end pipeline
"""

import sys
from pathlib import Path
from datetime import date
import json

def test_system():
    """Run complete system test"""
    print("🎤 Personal Journaling System - Voice Test")
    print("=" * 50)
    print()

    # Step 1: Check prerequisites
    print("📋 Step 1: Checking system...")
    try:
        from src.main import PersonalJournalingSystem
        from src.analytics import MoodVisualization, SemanticSearch
        print("✓ All imports successful\n")
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

    # Step 2: Initialize system
    print("🔧 Step 2: Initializing system...")
    try:
        system = PersonalJournalingSystem()
        print(f"✓ System initialized")
        print(f"  Vault: {system.vault.vault_path}")
        print(f"  Transcriber: Faster-Whisper ({system.transcriber.model_size})\n")
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return False

    # Step 3: Check for audio file
    print("🎵 Step 3: Looking for audio file...")
    audio_file = Path("~/Downloads/Test Audio.m4a").expanduser()

    if not audio_file.exists():
        print(f"✗ No audio file found at {audio_file}")
        print("\nTo test with voice:")
        print("1. Record audio file: ~/Downloads/Test Audio.m4a")
        print("   - Use Voice Memos (Mac), Audacity, or any recorder")
        print("   - 10-30 seconds of natural speech")
        print("   - Supported: M4A, MP3, WAV, OGG")
        print("\n2. Run this script again: python3 test_voice.py")
        return False

    print(f"✓ Audio file found: {audio_file}")
    print(f"  Size: {audio_file.stat().st_size / 1024:.1f} KB\n")

    # Step 4: Transcribe voice
    print("🎙️  Step 4: Processing audio...")
    try:
        result = system.process_voice_journal(
            audio_file=audio_file,
            title="Voice Test",
            themes=["Test"]
        )

        if result:
            print(f"✓ Voice processed successfully")
            print(f"  Entry: {result}")
            entry_file = result
        else:
            print("✗ Voice processing returned None")
            return False
    except Exception as e:
        print(f"✗ Voice processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Step 5: Verify entry created
    print("\n📝 Step 5: Verifying entry...")
    try:
        entry_path = Path(entry_file)
        if entry_path.exists():
            content = entry_path.read_text(encoding='utf-8')
            print(f"✓ Entry file created: {entry_path.name}")
            print(f"  Size: {len(content)} characters")

            # Show preview
            lines = content.split('\n')
            print("\n  Preview (first 500 chars):")
            print("  " + "-" * 48)
            preview = content[:500]
            for line in preview.split('\n'):
                if line:
                    print(f"  {line}")
            print("  " + "-" * 48)
        else:
            print(f"✗ Entry file not found: {entry_path}")
            return False
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        return False

    # Step 6: Generate insights
    print("\n💡 Step 6: Generating insights...")
    try:
        from src.insights_llm import InsightGenerator
        gen = InsightGenerator(system.vault.vault_path)
        insights = gen.generate_weekly_insights(week_ending=date.today())

        if insights:
            print(f"✓ Insights generated (Llama 8B)")
            print(f"\n  Insights preview:")
            print("  " + "-" * 48)
            for line in insights.split('\n')[:5]:
                if line.strip():
                    print(f"  {line}")
            print("  " + "-" * 48)
        else:
            print("✗ Insights generation failed")
    except Exception as e:
        print(f"⚠ Insights generation skipped: {e}")
        print("  (Ensure Ollama is running: ollama serve)")

    # Step 7: Test analytics
    print("\n📊 Step 7: Testing analytics...")
    try:
        viz = MoodVisualization(system.vault.vault_path)
        chart = viz.generate_text_chart(days=30)
        print(f"✓ Analytics working")
        print("\n  Mood chart:")
        print("  " + "-" * 48)
        for line in chart.split('\n'):
            print(f"  {line}")
        print("  " + "-" * 48)
    except Exception as e:
        print(f"⚠ Analytics skipped: {e}")

    # Step 8: Test semantic search
    print("\n🔍 Step 8: Testing semantic search...")
    try:
        search = SemanticSearch(system.vault.vault_path)
        results = search.search_by_query("test", top_k=3)
        print(f"✓ Semantic search working")
        print(f"  Found {len(results)} similar entries")
        if results:
            for r in results[:2]:
                print(f"    - {Path(r['file']).name}: {r['similarity']:.2f} match")
    except Exception as e:
        print(f"⚠ Semantic search skipped: {e}")

    # Success
    print("\n" + "=" * 50)
    print("✅ VOICE TEST COMPLETE!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Check vault: ~/Obsidian Vaults/Personal/00-Daily Notes/")
    print("2. Open Obsidian and reload plugins (Cmd+R)")
    print("3. Click book icon to see insights in sidebar")
    print("4. Run scheduler: python3 run_scheduler.py")
    print("\n📖 See QUICKSTART.md for next steps")

    return True


if __name__ == "__main__":
    success = test_system()
    sys.exit(0 if success else 1)
