# Personal Journaling Skill

Multi-mode personal knowledge management: voice journaling + Obsidian vault + Google Drive backup. Supports daily/weekly/monthly/yearly reflection cycles with AI-powered template generation.

## Quick Dispatch

```
User input: "Process my voice journal from this morning"
          ↓
[Detect format: audio file]
          ↓
[Run Component: Voice Transcription]
          ↓
[Create Obsidian vault entry]
          ↓
[Backup to Google Drive]
          ↓
[Return: vault entry path + transcript]
```

## Usage Patterns

### Pattern 1: Process Voice Journal

```
User: "Transcribe my morning reflection from morning-voice.m4a"

System:
1. Detects audio file
2. Runs VoiceTranscriber (Ollama Whisper)
3. Creates vault entry in 02-Voice Journals/
4. Syncs transcript to Google Drive
5. Returns: Path to vault entry + transcript saved

Output: "✓ Voice journal processed: ~/Obsidian/.../2026-05-13 - Morning Reflection.md"
```

### Pattern 2: Create Daily Reflection

```
User: "Create my daily reflection for today"

System:
1. Generates reflection template with prompts
2. Creates entry in 00-Daily Notes/
3. Includes: mood check-in, guided prompts, quick wins section
4. Syncs to Drive

Output: "✓ Daily reflection created: ~/Obsidian/.../2026-05-13.md"
```

### Pattern 3: Weekly Review

```
User: "Create my weekly review"

System:
1. Aggregates from daily notes (this week)
2. Generates weekly template
3. Includes: mood trends, blockers, priorities, insights
4. Creates entry in 03-Planning/Weekly/
5. Syncs to Drive

Output: "✓ Weekly review created: ~/Obsidian/.../W19-2026 - Review.md"
```

### Pattern 4: Monthly/Yearly Reviews

```
User: "Generate my monthly OKR review" or "Create yearly retrospective"

System:
1. Pulls stats (goals achieved, decisions made, theme distribution)
2. Generates appropriate template
3. Creates in Planning folder
4. Syncs to Drive

Output: "✓ Monthly OKR review created: ~/Obsidian/.../2026-05 - OKR Review.md"
```

### Pattern 5: Sync to Google Drive

```
User: "Backup all my journals to Google Drive"

System:
1. Checks conflicts (files modified locally after upload)
2. Syncs new/modified entries to Drive
3. Returns conflict count (if any)

Output: "✓ Drive sync complete. Files synced: 42"
```

## Component Overview

### Component 1: Voice Transcription
- Audio format: MP3, WAV, M4A, OGG
- Model: Ollama Whisper (local, privacy-first)
- Output: JSON transcript with segments + timestamps + confidence

### Component 2: Obsidian Vault
- Folder structure: 10 folders (Daily, Meetings, Voice, Planning, Insights, Reference, Archive)
- Entry format: Markdown + YAML frontmatter (UUID-based linking)
- Wikilinks: [[entry-title]] for semantic relationships

### Component 3: Google Drive Sync
- Strategy: Drive is read-only backup, Obsidian is source of truth
- Sync log: Tracks file timestamps for conflict detection
- Periodic: 30-minute interval (configurable)

### Component 4: Reflection Templates
- Daily: Prompts by theme (Career, Health, Relationships, etc.)
- Weekly: Aggregation + mood trends + theme distribution
- Monthly: OKR tracking + learnings + metrics
- Yearly: Annual review + patterns + growth areas

### Component 5: Integration (main.py)
- Orchestrates all 4 components
- CLI interface: --daily, --voice, --weekly, --monthly, --yearly, --sync, --schedule
- Configuration: JSON config for vault path, themes, sync interval

## Configuration

Edit `config/default.json`:

```json
{
  "vault_path": "~/Obsidian Vaults/Personal",           // Obsidian vault location
  "reflection_themes": ["Career", "Health", ...],       // Customizable themes
  "sync_interval_minutes": 30,                            // Drive sync interval
  "archive_after_days": 30                               // When to archive entries
}
```

## Integration with Meeting Intelligence

Combine voice journaling with meeting analysis:

1. Meeting Intelligence skill processes meeting transcripts
2. Creates decision log, action items, participant profiles
3. Export meeting data to JSON
4. Link meeting notes to daily reflections via wikilinks

```
Example wikilink in daily reflection:
"Discussed roadmap in [[2026-05-13 - Product Planning Meeting]]"
```

## Vault Structure

```
Personal/
├── 00-Daily Notes/          # Daily reflections
├── 01-Meetings/             # Meeting notes (from Meeting Intelligence)
├── 02-Voice Journals/       # Voice transcriptions
├── 03-Planning/
│   ├── Daily/
│   ├── Weekly/
│   ├── Monthly/
│   └── Yearly/
├── 04-Insights/             # AI insights (future)
├── 05-Reference/            # Goals, Decision Log, Blockers, Themes
└── 06-Archive/              # Old entries (30+ days)
```

## Google Drive Setup

**One-time setup:**
1. Create Google Cloud Project
2. Enable Google Drive API
3. Create OAuth 2.0 credentials (Desktop app)
4. Save credentials.json → ~/.config/personal-journaling/credentials.json
5. Run --init once → opens browser for authorization
6. Token auto-refreshes (saved to ~/.config/personal-journaling/token.json)

## Privacy & Security

- **Voice transcription:** Local Ollama (no cloud submission)
- **Google Drive:** Private backup folder (read-only sync)
- **Obsidian:** Local files (not synced to cloud by default)
- **Future:** Encryption option for Drive files

## Command Reference

```bash
# Initialize vault
python -m src.main --init

# Daily reflection
python -m src.main --daily

# Process voice journal
python -m src.main --voice /path/to/audio.m4a [--voice-title "Title"]

# Weekly review
python -m src.main --weekly

# Monthly OKR
python -m src.main --monthly

# Yearly retrospective
python -m src.main --yearly

# Sync to Drive
python -m src.main --sync

# Start background sync (runs every 30 min)
python -m src.main --schedule

# Archive old entries
python -m src.main --archive
```

## Testing (Component 6)

Run integration tests:

```bash
pytest tests/test_integration.py -v
```

Test scenarios:
1. Voice transcription → vault entry
2. Daily reflection creation
3. Weekly aggregation
4. Obsidian wikilinks
5. Google Drive sync
6. Conflict detection & resolution
7. Entry archival

## Limitations & Roadmap

**Current (Phase 1):**
- Manual aggregation from daily notes
- Basic mood detection from text
- No AI insights yet

**Roadmap (Phase 2+):**
- [ ] Monthly automation (extract goals from reflections)
- [ ] Advanced insights (theme trends, productivity patterns)
- [ ] Link validation & repair
- [ ] Encryption for Drive
- [ ] Obsidian plugin (native sync)

## Performance Tips

- Archive entries > 30 days old (keeps vault responsive)
- Reduce sync interval if background load high
- Ollama GPU: Whisper runs ~5-8s/call with GPU, ~30-60s/call on CPU
- Large vaults: UUID-based linking avoids filename brittleness

## Integration Notes

Works well with:
- **Meetily** (privacy-first recording) → MI skill (analysis) → Personal journaling (vault entry)
- **Obsidian** (knowledge base) → Personal journaling (syncs markdown)
- **Google Drive** (backup) → Personal journaling (automatic sync)

## Support & Debugging

**Ollama not running?**
```bash
ollama serve
```

**ffmpeg missing?**
```bash
brew install ffmpeg      # macOS
apt-get install ffmpeg   # Linux
```

**Drive sync failing?**
- Check OAuth credentials at ~/.config/personal-journaling/credentials.json
- Re-run --init to refresh authorization

**Wikilinks not working?**
- Check YAML frontmatter has "id" field (UUID)
- Verify [[title]] matches actual filename (without .md)

## Version

v1.0.0 (Phase 1 MVP)

Date: 2026-05-13

Status: Production Ready ✓
