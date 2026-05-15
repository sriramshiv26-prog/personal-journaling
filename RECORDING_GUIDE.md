# Meeting Recorder Usage Guide

## Quick Start

### 1. Record a Meeting

```bash
cd ~/.claude/skills/personal-journaling
python record_meeting.py "Meeting Topic"
```

Or use the shorthand:
```bash
./record "Meeting Topic"
```

Then press **Ctrl+C** to stop recording.

**Example:**
```bash
./record "Q2 Planning Session"
# Recording... Press Ctrl+C to stop
# Recording stopped by user
# ✓ Recording saved: Meeting - Q2 Planning Session (2026-05-13_14-30-45).wav
# ✓ File monitor will process automatically within 5 seconds
```

### 2. What Happens Next

The audio file is automatically saved to: `~/Personal Journals/Inbox/`

The file monitor detects it and:
- **Transcribes** the audio using Faster-Whisper (identifies speakers via diarization)
- **Detects speakers** automatically using pyannote.audio
- **Generates meeting minutes** with speaker labels, decisions, and action items
- **Saves to Obsidian vault** in 04-Meeting Minutes/
- **Backs up to Google Drive**

Total time: ~10-20 seconds (depends on audio length and your GPU)

---

## Options

### Record with Time Limit
```bash
./record "Quick Standup" --duration 600
# Records for max 10 minutes, then stops automatically
```

### Record with Custom Sample Rate
```bash
./record "High Quality Meeting" --sample-rate 48000
# Default is 16000 Hz (standard for speech)
```

### Record as Journal Entry (Not Meeting Minutes)
If filename does NOT start with "Meeting - ", it's treated as a journal entry instead:

```bash
./record "Morning Reflection"
# Will be saved as "Morning Reflection (2026-05-13_14-30-45).wav"
# Will generate a journal entry, not meeting minutes
```

---

## Workflow

### Step 1: Start File Monitor
In a terminal, keep this running in the background:
```bash
cd ~/.claude/skills/personal-journaling
python run_file_monitor.py
```

Output:
```
============================================================
Personal Journaling System - File Monitor
============================================================
Inbox: /Users/sriram/Personal Journals/Inbox
Processed: /Users/sriram/Personal Journals/Processed

Usage:
  1. Record audio file
  2. Save to: ~/Personal Journals/Inbox/
  3. Monitor will auto-process and move to Processed/

Filename tips:
  - Meeting - Topic.m4a → treated as meeting (generates minutes)
  - Journal - Topic.m4a → treated as journal entry
  - Any other name.m4a → treated as journal entry
============================================================

Initializing journaling system...
File monitor started. Watching for new audio files...
Press Ctrl+C to stop.
```

### Step 2: Record Meeting
In another terminal:
```bash
./record "Sprint Planning"
```

### Step 3: Wait for Processing
The file monitor automatically:
1. Detects the new file in Inbox/
2. Transcribes audio to text
3. Identifies speakers (if multiple)
4. Extracts decisions and action items
5. Generates meeting minutes markdown
6. Saves to Obsidian vault
7. Moves file to Processed/

---

## Troubleshooting

### Microphone Not Found
```
Error: No audio devices available
```

**Solution:**
- Check if your microphone is connected
- Run: `python -c "import sounddevice as sd; print(sd.query_devices())"`
- If empty, install PortAudio: `brew install portaudio`

### Recording Fails to Save
```
Recording failed
```

**Check:**
1. Is `~/Personal Journals/Inbox/` folder created?
   - `mkdir -p ~/Personal\ Journals/{Inbox,Processed}`

2. Do you have write permissions?
   - `ls -la ~/Personal\ Journals/`

3. Is disk full?
   - `df -h ~`

### File Not Processing
File stays in Inbox/ for >10 seconds

**Check:**
1. Is file monitor running?
   - `pgrep -f "run_file_monitor"` should return a PID

2. Is the file in the right folder?
   - `ls -la ~/Personal\ Journals/Inbox/`

3. Check file monitor logs:
   - `tail -f file_monitor.log`

### Diarization Not Working
No speaker labels in transcript

**Issue:** HF_TOKEN not set for Hugging Face models

**Fix:**
```bash
export HF_TOKEN="your_huggingface_token"
# Then restart file monitor
```

Get token: https://huggingface.co/settings/tokens

---

## Output Files

### Meeting Minutes
Location: `~/Obsidian Vault/04-Meeting Minutes/YYYY-MM-DD - Topic.md`

Contents:
```markdown
# Meeting Minutes — Q2 Planning Session
Date: 2026-05-13
Duration: 45 minutes
Attendees: Sriram, Alice, Bob

## Summary
[AI-generated summary of meeting]

## Decisions
- Decision 1
- Decision 2

## Action Items
| Item | Owner | Due |
|------|-------|-----|
| Implement feature X | Sriram | 2026-05-20 |

## Speakers
[Speaker 1]: [transcript chunks from Speaker 1]
[Speaker 2]: [transcript chunks from Speaker 2]

---
```

### Raw Transcript
Location: `~/Obsidian Vault/00-Transcripts/YYYY-MM-DD - Topic.json`

Contains:
- Full transcript segments with timestamps
- Speaker labels
- Confidence scores
- Transcription metadata

### Google Drive Backup
Automatically synced to: `/Google Drive/Personal Journals/`

---

## Performance

### Typical Times (40-minute meeting)

| Step | Time |
|------|------|
| Recording | Real-time |
| Transcription (Faster-Whisper) | 8-12 sec |
| Speaker Diarization (pyannote) | 15-20 sec |
| Meeting Minutes Generation | 2-3 sec |
| **Total** | **~30 seconds** |

**Note:** Times vary based on:
- Audio length
- GPU speed (faster with CUDA GPU)
- CPU load
- Speaker count

---

## Privacy & Data

✓ All processing is **local** (no data sent to servers)
✓ Speakers identified by **pyannote.audio** (private model)
✓ Transcription via **Faster-Whisper** (local inference)
✓ Files stored in **Obsidian vault** (local + optional Drive backup)
✓ No Cloud AI APIs used (all local processing)

---

## Advanced: Batch Process Existing Files

If you have recordings in Downloads/, manually process them:

```bash
cd ~/.claude/skills/personal-journaling
python -c "
from src.main import PersonalJournalingSystem
from pathlib import Path

system = PersonalJournalingSystem()

# Process a file
audio_file = Path.home() / 'Downloads' / 'my-meeting.m4a'
result = system.process_voice_journal(
    audio_file=audio_file,
    title='Q2 Planning',
    themes=['Meeting']
)
print(f'Processed: {result}')
"
```

---

## Next Steps

1. **Scheduler**: Set up automatic weekly/monthly reviews
   - `python run_scheduler.py`

2. **Phase 2 Automation**: Generate insights from meetings
   - Pattern detection (recurring topics)
   - Goal tracking
   - Export to DOCX

3. **Sync**: Back up to Google Drive
   - Run `python run_sync.py`

---

## Command Reference

| Task | Command |
|------|---------|
| Record meeting | `./record "Topic"` |
| Record with limit | `./record "Topic" --duration 300` |
| Start file monitor | `python run_file_monitor.py` |
| Start scheduler | `python run_scheduler.py` |
| Start drive sync | `python run_sync.py` |
| Process file | `python test_voice.py` |
| View logs | `tail -f file_monitor.log` |
| List inbox files | `ls ~/Personal\ Journals/Inbox/` |
