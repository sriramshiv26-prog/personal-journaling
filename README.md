# Personal Journaling Skill

Voice journaling + Obsidian vault + Google Drive backup + Web dashboard + AI summaries + Monthly reports. Complete personal journaling system integrating voice transcription, vault management, analytics, alerts, and automated reporting.

**Status:** Phase 4.5 complete (Report Generation). 400+ tests passing.

## Features

**Core (Phase 1):**
- **Voice Transcription**: Convert voice recordings (MP3, WAV, M4A, OGG) to text using local Ollama Whisper
- **Obsidian Vault Integration**: Automatically create and link markdown entries with YAML frontmatter
- **Google Drive Backup**: Read-only backup of transcripts and markdown files (Obsidian is source of truth)
- **Reflection Templates**: Structured daily/weekly/monthly/yearly reflection prompts
- **UUID-based Linking**: Permanent entry IDs for robust wikilink relationships
- **Conflict Detection**: Sync conflicts tracked and resolved automatically
- **Memory Archival**: Move old entries to archive folder for performance

**Analytics & Insights (Phase 3):**
- **Mood Tracking**: Track daily mood trends, visualize patterns
- **Burnout Detection**: Real-time burnout risk scoring with recommendations
- **Anomaly Detection**: Identify unusual mood drops, behavioral changes
- **Slack/Gmail/Calendar Alerts**: Proactive warnings on burnout/anomalies
- **Vector Search**: Semantic search across vault entries
- **Predictive Analytics**: Forecast mood trends, detect patterns

**Dashboard & Summaries (Phase 4):**
- **Web Dashboard**: Real-time visualization of mood, burnout, consistency metrics
- **Advanced Analytics**: Correlation analysis, pattern detection, insights
- **AI Summaries**: Daily/weekly/monthly AI-generated narratives (Gemma4)
- **Smart Insights**: LLM-powered recommendations based on entries and analytics

**Report Generation (Phase 4.5 — NEW):**
- **Monthly Reports**: Comprehensive PDF reports with mood trends, themes, blockers, recommendations
- **Quarterly Reports**: Aggregate 3-month trends and milestones
- **Multi-format Export**: PDF, DOCX, HTML, JSON formats
- **Scheduled Reports**: Automatic generation on 1st of month/quarter
- **On-demand Reports**: Generate anytime via dashboard UI or API
- **Email Delivery**: PDF attachment delivery via Gmail
- **Optional Storage**: Google Drive backup and Slack notifications

## Quick Start

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize Obsidian vault structure
python -m src.main --init

# Create daily reflection
python -m src.main --daily

# Process voice journal
python -m src.main --voice /path/to/audio.m4a --voice-title "Morning Reflection"

# Create weekly review
python -m src.main --weekly

# Sync to Google Drive
python -m src.main --sync

# Start periodic sync (runs every 30 min)
python -m src.main --schedule
```

### Configuration

Edit `config/default.json`:

```json
{
  "vault_path": "~/Obsidian Vaults/Personal",
  "reflection_themes": ["Career", "Health", "Relationships"],
  "sync_interval_minutes": 30,
  "archive_after_days": 30
}
```

## Architecture

### Component 1: Voice Transcription (`voice_transcription.py`)
- VoiceTranscriber class handles audio format conversion, Ollama API calls, duration calculation
- Supports MP3, WAV, M4A, OGG (converts to WAV for Whisper)
- Returns VoiceTranscript with timestamped segments

### Component 2: Obsidian Vault (`obsidian_vault.py`)
- ObsidianVault manages folder structure: Daily Notes, Meetings, Voice Journals, Planning, Insights, Reference, Archive
- VaultEntry dataclass: UUID-based entry identification + YAML frontmatter
- Wikilink generation for semantic relationships
- Reference files: Goals.md, Decision Log.md, Blockers.md, Themes.md

### Component 3: Google Drive Sync (`google_drive_sync.py`)
- GoogleDriveSync backs up transcripts and markdown files
- Sync log tracks synced files and timestamps
- Conflict detection: identifies files modified locally after Drive upload
- 30-minute periodic sync interval (configurable)
- Read-only strategy: Drive is backup, Obsidian is source of truth

### Component 4: Reflection Templates (`reflection_templates.py`)
- DailyReflectionTemplate: Daily prompts + mood tracking + action items
- WeeklyReviewTemplate: Weekly aggregation + mood trends + theme distribution
- MonthlyOKRTemplate: Monthly goal tracking + learnings
- YearlyRetrospectiveTemplate: Annual review + patterns + growth areas
- PromptGenerator: Customizable theme library with 5 prompts per theme

### Component 5: Integration (`main.py`)
- PersonalJournalingSystem orchestrates all 4 components
- Main workflow: voice recording → transcription → Obsidian sync → Drive backup
- CLI interface for all operations
- Periodic scheduling for background sync
- Archive management for old entries

## Usage Examples

### Process Voice Journal

```python
from src import PersonalJournalingSystem

system = PersonalJournalingSystem()

# Process voice journal
vault_path = system.process_voice_journal(
    audio_file='/path/to/morning-reflection.m4a',
    title='Morning Reflection - May 13',
    themes=['Career', 'Health']
)
```

### Create Daily Reflection

```python
# Create reflection with prompt template
reflection_path = system.create_daily_reflection(mood=7)

# View generated markdown at: ~/Obsidian Vaults/Personal/00-Daily Notes/2026-05-13.md
```

### Weekly Review

```python
# Create aggregated weekly review
review_path = system.create_weekly_review()

# Automatically aggregates:
# - Daily highlights from the week
# - Blockers encountered
# - Action items due
# - Mood trends
```

### Monthly OKR Review

```python
# Create monthly goal tracking
okr_path = system.create_monthly_okr_review()

# Includes:
# - Active goals progress
# - Decisions made
# - Theme distribution (Career %, Health %, etc.)
# - Learnings and adjustments
```

### Yearly Retrospective

```python
# Create annual review
retrospective_path = system.create_yearly_retrospective(year=2025)

# Includes:
# - Goals achieved vs. total (success rate)
# - Patterns discovered over the year
# - Growth areas
# - Quarter-by-quarter progression
# - Looking forward to next year
```

### Sync to Google Drive

```python
# One-time sync
system.sync_to_drive()

# Continuous background sync (runs every 30 min)
# system.schedule_periodic_sync()

# Check for conflicts
conflicts = system.drive_sync.check_conflicts()
```

## Vault Structure

```
~/Obsidian Vaults/Personal/
├── 00-Daily Notes/                    # Daily reflection entries
│   └── 2026-05-13.md
├── 01-Meetings/                       # Meeting notes (from Meeting Intelligence)
│   └── 2026-05-13 - Team Sync.md
├── 02-Voice Journals/                 # Voice transcriptions
│   └── 2026-05-13 - Morning Reflection.md
├── 03-Planning/
│   ├── Daily/                         # Daily plans
│   │   └── 2026-05-13 - Daily Plan.md
│   ├── Weekly/                        # Weekly reviews
│   │   └── W19-2026 - Review.md
│   ├── Monthly/                       # Monthly OKR reviews
│   │   └── 2026-05 - OKR Review.md
│   └── Yearly/                        # Yearly retrospectives
│       └── 2025 - Retrospective.md
├── 04-Insights/                       # AI-generated insights (future)
├── 05-Reference/                      # Reference files
│   ├── Goals.md                       # Active and completed goals
│   ├── Decision Log.md                # Major decisions and outcomes
│   ├── Blockers.md                    # Current blockers tracking
│   └── Themes.md                      # Personal themes (Career, Health, etc.)
└── 06-Archive/                        # Entries older than 30 days
```

## Google Drive Setup

1. Create Google Cloud Project: https://console.cloud.google.com
2. Enable Google Drive API: APIs & Services → Enable APIs and Services → Search "Google Drive API"
3. Create OAuth 2.0 credentials (Desktop app): Create Credentials → OAuth 2.0 Client IDs
4. Download credentials.json → save to `~/.config/personal-journaling/credentials.json`
5. Run `python -m src.main --init` → will prompt for authorization (opens browser)
6. Tokens saved to `~/.config/personal-journaling/token.json` (auto-refresh)

## Reflection Themes

Customizable via config. Default themes:

- **Career**: Work progress, skills, leadership, projects
- **Health**: Exercise, nutrition, sleep, energy
- **Relationships**: Connections, support, appreciation
- **Learning**: New skills, curiosity, knowledge growth
- **Community**: Contributions, volunteering, impact

## Testing (Component 6)

### Unit Tests

```bash
pytest tests/test_voice_transcription.py
pytest tests/test_obsidian_vault.py
pytest tests/test_google_drive_sync.py
pytest tests/test_reflection_templates.py
pytest tests/test_integration.py
```

### Manual Testing

1. **Voice Transcription**
   - Copy test audio file to `tests/fixtures/sample-audio.m4a`
   - Run: `python -m src.main --voice tests/fixtures/sample-audio.m4a`
   - Verify: Check `transcripts/` folder for JSON output

2. **Obsidian Vault**
   - Run: `python -m src.main --init`
   - Verify: Check `~/Obsidian Vaults/Personal/` folder structure created

3. **Reflection Templates**
   - Run: `python -m src.main --daily`
   - Verify: Check `00-Daily Notes/` for markdown file with prompts

4. **Google Drive Sync**
   - Setup OAuth credentials (see setup above)
   - Run: `python -m src.main --sync`
   - Verify: Check Google Drive "Personal Journal Backup" folder

5. **Full Workflow**
   - Run `--voice` → `--daily` → `--weekly` → `--sync`
   - Verify each step creates expected files and Drive sync works

## Integration with Meeting Intelligence

To combine voice journaling with meeting analysis:

```python
from src import PersonalJournalingSystem
# Meeting Intelligence skill processes meeting transcripts
# Export to JSON, then create vault entry linking to meetings

system = PersonalJournalingSystem()

# After a meeting, create meeting note
meeting_vault_path = system.vault.create_meeting_note(
    title='Product Planning Meeting',
    date_obj=date.today(),
    decisions=['Ship v2.0 by May 31'],
    action_items=['Finalize specs (Owner: Sarah)', 'Update roadmap (Owner: John)'],
)

# Later, in daily reflection, link to meeting
# Use wikilink: [[2026-05-13 - Product Planning Meeting]]
```

## Performance Tuning

- **Archival**: Automatically archive entries older than 30 days to keep vault responsive
- **Sync interval**: Reduce from 30 to 60 minutes if background load is high
- **Transcription**: Ollama Whisper runs on GPU (if available); uses CPU fallback if needed
- **Wikilinks**: UUID-based linking avoids filename brittleness as vault grows

## Phase 4.5: Report Generation

Generate professional monthly and quarterly reports combining AI summaries with advanced analytics.

### Features

- **Monthly Reports** (1st of month, 9:00 AM): Executive summary, mood metrics, themes, blockers, recommendations
- **Quarterly Reports** (1st of Q, 9:00 AM): 3-month trends, sustained patterns, milestones
- **On-Demand Generation**: Create reports anytime via dashboard UI or API
- **Multi-Format Export**: PDF, DOCX, HTML, JSON
- **Email Delivery**: Automatic PDF attachment delivery
- **Google Drive Storage**: Optional report archival
- **Slack Notifications**: Optional Slack alerts for new reports

### Quick Start

#### Automatic Monthly Report

Reports generate automatically on the 1st of each month at 9:00 AM and email to configured recipient.

**Configure recipient in `config/default.json`:**
```json
{
  "reports_enabled": true,
  "reports_email_recipient": "your-email@example.com",
  "reports_formats_default": ["pdf", "html"]
}
```

#### On-Demand Report via Dashboard

1. Open dashboard: `http://localhost:5000/dashboard`
2. Scroll to "Reports" card
3. Select month and format (PDF/HTML/DOCX/JSON)
4. Click to download

#### On-Demand Report via API

```bash
curl -X POST http://localhost:5000/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "month": "2026-05-01",
    "formats": ["pdf"]
  }'
```

### Configuration

**Enable/disable reports:**
```json
{
  "reports_enabled": true,
  "reports_quarterly_enabled": true,
  "reports_monthly_time": "09:00",
  "reports_quarterly_time": "09:00"
}
```

**Delivery methods:**
```json
{
  "reports_delivery_methods": ["email"],
  "reports_email_recipient": "your-email@example.com",
  "reports_drive_enabled": false,
  "reports_drive_folder_id": null
}
```

**Export formats:**
```json
{
  "reports_formats_default": ["pdf", "html"],
  "pdf_generator": "weasyprint"
}
```

### What's Included in Reports

Monthly reports include:
- **Executive Summary**: AI-generated narrative of the month
- **Mood Metrics**: Average mood, trend direction, range
- **Consistency**: Journaling frequency and completeness percentage
- **Key Themes**: Topics identified in entries
- **Growth Areas**: Personal development focus areas
- **Top Blockers**: Most frequent obstacles and challenges
- **Recommendations**: Data-driven suggestions for next month

### API Reference

#### POST /api/reports/generate

Generate a report on-demand.

**Request:**
```json
{
  "month": "2026-05-01",
  "formats": ["pdf", "html", "docx", "json"]
}
```

**Response:** Binary file (PDF/DOCX) or text (HTML/JSON)

#### GET /api/reports/latest

Retrieve metadata of the most recent report.

**Response:**
```json
{
  "month": "2026-05-01",
  "generated_at": "2026-05-01T09:15:30Z",
  "formats_available": ["pdf", "html"],
  "delivery_status": "delivered"
}
```

### Installation

Requires `weasyprint` for PDF generation:

```bash
pip install weasyprint>=60.0
```

System dependencies (if not already installed):
- macOS: `brew install libffi libpng`
- Linux: `apt-get install libffi-dev libpng-dev`
- Windows: Usually pre-installed

### Testing

Phase 4.5 includes 36 comprehensive tests:

```bash
python3 -m pytest tests/test_report_generator.py tests/test_pdf_exporter.py tests/test_report_scheduling.py -v
```

All 36 tests passing on main branch (c63956c).

---

## Roadmap (Phase 5+)

- [ ] Monthly OKR automation (auto-extract goals from reflections)
- [ ] Enhanced insight generation (AI analysis of patterns)
- [ ] Link validation & repair tool
- [ ] Encryption option for Google Drive
- [ ] Obsidian plugin (native sync)
- [ ] Advanced insights (theme trends, mood drivers, productivity patterns)

## License

Private skill for personal use

## Support

For issues or feature requests, check existing tests and examples in `tests/` directory.
