# Voice Test Guide

Complete guide to test the Personal Journaling System with your voice.

## Recording Audio (5 minutes)

### macOS: Using Voice Memos (Built-in)
1. Open Voice Memos (Launchpad or Spotlight search)
2. Click red Record button
3. Speak naturally about your day for 10-30 seconds
   - "Today was productive. I completed the project milestone and had a good team meeting. I'm feeling accomplished but also a bit tired."
4. Click Stop
5. Click arrow next to recording → Save As
6. Name: `Test Audio`
7. Location: `~/Downloads`
8. Format: M4A (default)

### macOS: Using QuickTime (Alternative)
1. Open QuickTime Player
2. File → New Audio Recording
3. Click red Record button
4. Speak for 10-30 seconds
5. Stop, then File → Save
6. Name: `Test Audio`
7. Format: M4A
8. Location: `~/Downloads`

### Alternative: Use Existing Audio
If you have audio from Phase 1 testing:
```bash
cp /path/to/existing/audio.m4a ~/Downloads/Test\ Audio.m4a
```

## Running the Test

### Make Test Script Executable
```bash
chmod +x /Users/sriram/.claude/skills/personal-journaling/test_voice.py
```

### Run the Test
```bash
cd /Users/sriram/.claude/skills/personal-journaling
python3 test_voice.py
```

### Expected Output
```
🎤 Personal Journaling System - Voice Test
==================================================

📋 Step 1: Checking system...
✓ All imports successful

🔧 Step 2: Initializing system...
✓ System initialized
  Vault: /Users/sriram/Obsidian Vaults/Personal
  Ollama: http://localhost:11434

🎵 Step 3: Looking for audio file...
✓ Audio file found: /Users/sriram/Downloads/Test Audio.m4a
  Size: 245.3 KB

🎙️  Step 4: Processing audio...
✓ Voice processed successfully
  Entry: /Users/sriram/Obsidian Vaults/Personal/00-Daily Notes/2026-05-13.md

📝 Step 5: Verifying entry...
✓ Entry file created: 2026-05-13.md
  Size: 1250 characters

  Preview (first 500 chars):
  ------------------------------------------------
  ---
  type: daily_note
  date: 2026-05-13
  themes:
    - Test
  mood_score: 0
  ---

  # Daily Note - 2026-05-13

  ## Transcription
  Today was productive. I completed the project milestone and had a good 
  team meeting. I'm feeling accomplished but also a bit tired.

  ------------------------------------------------

💡 Step 6: Generating insights...
✓ Insights generated (Llama 8B)

  Insights preview:
  ------------------------------------------------
  Your reflection focuses on accomplishment and team engagement...
  ------------------------------------------------

📊 Step 7: Testing analytics...
✓ Analytics working

  Mood chart:
  ------------------------------------------------
  Mood Trend (Last 30 days)
  ...
  ------------------------------------------------

🔍 Step 8: Testing semantic search...
✓ Semantic search working
  Found 1 similar entries
    - 2026-05-13.md: 1.00 match

==================================================
✅ VOICE TEST COMPLETE!
==================================================

Next steps:
1. Check vault: ~/Obsidian Vaults/Personal/00-Daily Notes/
2. Open Obsidian and reload plugins (Cmd+R)
3. Click book icon to see insights in sidebar
4. Run scheduler: python3 run_scheduler.py
```

## Verification Steps

After the test completes successfully:

### 1. Check Vault File
```bash
cat ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/2026-05-13.md
```

Should show:
- Frontmatter with date and themes
- Transcribed text from your voice
- YAML formatted for Obsidian

### 2. Open in Obsidian
1. Open Obsidian vault at `~/Obsidian Vaults/Personal`
2. Navigate to `00-Daily Notes`
3. Open today's note (YYYY-MM-DD.md)
4. Verify transcription is accurate

### 3. Test Plugin
1. Settings → Community plugins → Reload
2. Ensure "Personal Journaling - Insights Widget" is enabled
3. Click book icon in left sidebar
4. Verify sidebar shows:
   - Mood Summary
   - Primary Themes
   - Highlights
   - Blockers
   - AI Insights
   - Related Entries

### 4. Check Generated Files
```bash
# Check for weekly review (if auto-generated)
ls -la ~/Obsidian\ Vaults/Personal/03-Planning/Weekly/

# Check for monthly OKR (if auto-generated)
ls -la ~/Obsidian\ Vaults/Personal/03-Planning/Monthly/
```

## Troubleshooting

### Test Script Says "No Audio File"
**Solution:**
1. Record audio using Voice Memos or QuickTime
2. Save as `Test Audio.m4a` in `~/Downloads`
3. Verify: `ls -la ~/Downloads/Test\ Audio.m4a`
4. Run test again

### "Ollama connection error"
**Solution:**
1. Start Ollama in a terminal: `ollama serve`
2. Wait 5 seconds for startup
3. Verify: `curl http://localhost:11434/api/tags`
4. Run test again

### "Transcription returned empty"
**Solution:**
1. Check audio file size (should be > 50KB for useful content)
2. Verify audio is audible (not silent recording)
3. Check Ollama is running: `ps aux | grep ollama`
4. Try re-recording with clearer speech

### "Entry file not created"
**Solution:**
1. Check vault path exists: `ls ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/`
2. Verify permissions: `chmod 755 ~/Obsidian\ Vaults/Personal/`
3. Check disk space: `df -h ~`
4. Try running test manually:
```bash
python3 << 'EOF'
from src.main import PersonalJournalingSystem
from pathlib import Path
system = PersonalJournalingSystem()
audio = Path("~/Downloads/Test\ Audio.m4a").expanduser()
result = system.process_voice_journal(audio)
print(f"Result: {result}")
EOF
```

### Insights generation fails
**Solution:**
1. Ensure Ollama is running: `ollama serve`
2. Pull model: `ollama pull llama2:7b`
3. Test Ollama: `curl -X POST http://localhost:11434/api/generate -d '{"model":"llama2","prompt":"test"}'`
4. Check logs for Python errors

### Plugin not showing in sidebar
**Solution:**
1. Reload Obsidian: `Cmd+R`
2. Check Developer Console: `Cmd+Shift+I`
3. Verify plugin is enabled: Settings → Community Plugins
4. Check backend is running on port 3000
5. Verify plugin settings: Backend URL = http://localhost:3000

## What's Being Tested

The `test_voice.py` script validates:

| Step | Tests |
|------|-------|
| 1 | Python imports and dependencies |
| 2 | System initialization and vault access |
| 3 | Audio file detection |
| 4 | Voice transcription (faster-whisper + Ollama) |
| 5 | File creation and YAML format |
| 6 | LLM insights generation (Llama 8B) |
| 7 | Analytics and visualization |
| 8 | Semantic search with FAISS |

All 8 steps passing = **Full system operational** ✓

## Next After Test Success

1. **Enable Automation**
   ```bash
   python3 run_scheduler.py
   ```

2. **Test Weekly Review Generation**
   ```bash
   python3 << 'EOF'
   from src.main import PersonalJournalingSystem
   from src.automations import SchedulerManager
   system = PersonalJournalingSystem()
   scheduler = SchedulerManager(system)
   scheduler.run_now('weekly')
   EOF
   ```

3. **Test Monthly OKR Generation**
   ```bash
   python3 << 'EOF'
   from src.main import PersonalJournalingSystem
   from src.automations import SchedulerManager
   system = PersonalJournalingSystem()
   scheduler = SchedulerManager(system)
   scheduler.run_now('monthly')
   EOF
   ```

4. **Record Daily Voice Journals**
   - Use Voice Memos or your preferred recorder
   - 10-30 seconds of natural speech
   - Save to `~/Downloads` and move to vault

5. **Monitor Obsidian Sidebar**
   - Keep sidebar open while adding entries
   - Watch insights update in real-time
   - Verify mood tracking over time

## Performance Expectations

| Operation | Time | Notes |
|-----------|------|-------|
| Audio processing | 8-12s | For ~30s audio |
| Transcription | 2-3s | faster-whisper optimized |
| Insights generation | 5-8s | Llama 8B inference |
| File write | <100ms | Local I/O |
| Plugin load | <500ms | Cached API calls |
| Semantic search | <1s | FAISS index |

Total end-to-end: ~15-25 seconds

---

**Ready?** Record your voice and run: `python3 test_voice.py`
