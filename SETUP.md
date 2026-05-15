# Personal Journaling System — Setup & Configuration Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.9+ with pip or uv
- Google account (for Drive, Gmail, Calendar integration)
- Slack workspace (optional, for alerts)
- Ollama with local models (optional, for offline LLM features)

### Installation

```bash
# Clone repository
git clone https://github.com/your-org/personal-journaling.git
cd personal-journaling

# Install dependencies
pip install -r requirements.txt
# or with uv (faster)
uv sync
```

### First Run

```bash
# Initialize system (interactive Google OAuth flow)
python -m src.main --init

# Test voice transcription
python -m src.main transcribe path/to/audio.mp3

# Create first journal entry
python -m src.main journal "Today was productive. Mood: 8/10"
```

---

## Configuration

### Default Configuration (`config/default.json`)

All system features are configured via `config/default.json`. Create a copy in your home directory or modify the default:

```bash
cp config/default.json ~/.config/personal-journaling/config.json
```

### Core Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `vault_path` | string | `~/Obsidian Vaults/Personal` | Path to Obsidian vault for journaling entries |
| `transcripts_folder` | string | `transcripts` | Subfolder in vault for voice transcripts |
| `reflection_themes` | array | `["Career", "Health", ...]` | Categories for reflection prompts |
| `sync_interval_minutes` | number | `30` | How often to sync with Google Drive (minutes) |
| `archive_after_days` | number | `30` | Archive entries older than N days |

### Audio Settings

```json
{
  "audio_formats_supported": ["mp3", "wav", "m4a", "ogg"],
  "ollama_host": "http://localhost:11434",
  "ollama_model": "whisper",
  "ffmpeg_path": "ffmpeg",
  "ffprobe_path": "ffprobe"
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `ollama_host` | string | `http://localhost:11434` | URL to Ollama API (local LLM server) |
| `ollama_model` | string | `whisper` | Model to use for transcription |
| `ffmpeg_path` | string | `ffmpeg` | Path to ffmpeg binary (in $PATH or absolute) |
| `ffprobe_path` | string | `ffprobe` | Path to ffprobe binary (in $PATH or absolute) |

**Setup:** Install Ollama from https://ollama.ai, then `ollama pull whisper` to download transcription model.

### Gmail Alerts (Enabled by Default)

```json
{
  "gmail_enabled": true,
  "gmail_alert_threshold_burnout": 60,
  "gmail_alert_threshold_anomaly_severity": "high"
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `gmail_enabled` | boolean | `true` | Enable email alerts for burnout and anomalies |
| `gmail_alert_threshold_burnout` | number | `60` | Send email alert when burnout score > threshold (0-100) |
| `gmail_alert_threshold_anomaly_severity` | string | `high` | Alert on anomalies of this severity or higher (low/medium/high) |

**Setup:** First run will prompt for Google OAuth authentication (reuses Drive credentials).

### Google Calendar Reminders (Enabled by Default)

```json
{
  "calendar_enabled": true,
  "calendar_checkin_time": "21:00",
  "calendar_standup_time": "21:00",
  "calendar_recovery_threshold": 75,
  "calendar_consistency_threshold": 50,
  "calendar_anomaly_severity": "high"
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `calendar_enabled` | boolean | `true` | Create calendar events for wellbeing interventions |
| `calendar_checkin_time` | string | `21:00` | Time for journaling check-in reminder (24-hour format) |
| `calendar_standup_time` | string | `21:00` | Time for daily standup event (24-hour format) |
| `calendar_recovery_threshold` | number | `75` | Create recovery block when burnout score > threshold |
| `calendar_consistency_threshold` | number | `50` | Create check-in reminder when consistency < threshold (%) |
| `calendar_anomaly_severity` | string | `high` | Create event for anomalies of this severity or higher |

**Setup:** Reuses Google OAuth from Gmail/Drive setup.

**Calendar Events Created:**
- Recovery Time blocks (all-day) when burnout exceeds recovery threshold
- Journaling Check-in reminders at configured time on low-consistency days
- Daily Journaling Standup recurring event at configured time
- Anomaly Alert events when high-severity pattern changes detected

### Slack Alerts (Opt-In)

```json
{
  "slack_enabled": false,
  "slack_daily_digest_time": "09:00",
  "slack_alert_threshold_burnout": 60,
  "slack_alert_threshold_anomaly_severity": "high"
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `slack_enabled` | boolean | `false` | Enable Slack alerts (requires webhook configuration) |
| `slack_daily_digest_time` | string | `09:00` | Time to send daily digest to Slack (24-hour format) |
| `slack_alert_threshold_burnout` | number | `60` | Send Slack alert when burnout score > threshold |
| `slack_alert_threshold_anomaly_severity` | string | `high` | Alert on anomalies of this severity or higher |

**Setup (Optional):**
1. Create Slack app at https://api.slack.com/apps
2. Enable Incoming Webhooks
3. Create webhook URL for your channel
4. Configure webhook in credentials file (see Credentials section below)

### Google Drive Backup (Enabled by Default)

```json
{
  "drive_backup_folder": "Personal Journal Backup",
  "sync_interval_minutes": 30
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `drive_backup_folder` | string | `Personal Journal Backup` | Google Drive folder name for backups |
| `sync_interval_minutes` | number | `30` | Sync frequency with Google Drive |

**Setup:** Automatic (uses Drive OAuth from Gmail/Calendar setup).

---

## Credentials Setup

### Google OAuth (Gmail, Calendar, Drive)

Create file: `~/.config/personal-journaling/credentials.json`

```bash
mkdir -p ~/.config/personal-journaling
```

**First run setup:**
```bash
python -m src.main
# Follow Google OAuth flow in browser
# Token automatically saved to ~/.config/personal-journaling/token.json
```

**Token refresh:** Automatic. System handles token refresh when expired.

### Gmail Configuration

Add to `~/.config/personal-journaling/credentials.json`:

```json
{
  "gmail_recipient_email": "your-email@gmail.com"
}
```

Test Gmail setup:
```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
system.send_burnout_alert_gmail()
"
```

### Slack Webhook (Optional)

Add to `~/.config/personal-journaling/credentials.json`:

```json
{
  "slack_webhook_url": "https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXX"
}
```

To get webhook URL:
1. Visit https://api.slack.com/apps → Your App → Incoming Webhooks
2. Click "Add New Webhook to Workspace"
3. Select channel and authorize
4. Copy webhook URL and add to credentials.json

Test Slack setup:
```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
system.send_weekly_digest_slack()
"
```

---

## Usage

### Core Commands

#### Transcribe Voice Journal

```bash
python -m src.main transcribe path/to/recording.mp3
```

Supports: mp3, wav, m4a, ogg
Output: Transcript saved to vault as markdown file

#### Create Text Entry

```bash
python -m src.main journal "Entry text here with mood, reflections, blockers"
```

#### Run Daily Analysis

```bash
python -m src.main analyze --period day
```

Generates:
- Mood trend analysis
- Blocker frequency report
- Theme detection
- Burnout risk assessment
- Anomaly detection

#### Generate Reflection Prompts

```bash
python -m src.main reflect --theme Career --period weekly
```

Available themes: Career, Health, Relationships, Learning, Community

#### Export Insights

```bash
python -m src.main export --format docx --period weekly
python -m src.main export --format email --period monthly
python -m src.main export --format json --period daily
```

### Automated Features

#### Gmail Alerts

Automatically sent when enabled (gmail_enabled: true):
- Burnout alert: Daily check, alert if burnout > 60
- Anomaly alert: When high-severity pattern detected

Manual trigger:
```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
system.send_burnout_alert_gmail()
system.send_anomaly_alert_gmail()
"
```

#### Calendar Reminders

Automatically created when enabled (calendar_enabled: true):
- Daily Standup: Recurring event at configured time
- Recovery Time: All-day block when burnout > 75
- Check-in Reminder: When journaling consistency < 50%
- Anomaly Alert: When high-severity anomalies detected

Manual trigger:
```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
system.schedule_daily_standup()
system.schedule_recovery_block()
system.schedule_checkin_reminder()
system.schedule_anomaly_event()
"
```

#### Slack Notifications (if enabled)

Configure webhook and enable in config to get:
- Weekly digest: Summarized insights and metrics
- Burnout alert: Real-time notification when risk elevated
- Anomaly alert: When pattern changes detected

---

## Troubleshooting

### OAuth Issues

**Error: "Credentials not available"**
- Missing: `~/.config/personal-journaling/token.json`
- Fix: Run `python -m src.main --init` to authenticate with Google

**Error: "Token expired"**
- Fix: Automatic refresh on next use. If stuck, delete token.json and re-authenticate.

**Error: "Permission denied" (Gmail/Calendar)**
- Cause: OAuth scopes not granted
- Fix: Delete token.json and re-authenticate, ensure you grant all requested permissions

### Audio Issues

**Error: "ffmpeg not found"**
- Install: `brew install ffmpeg` (macOS) or `apt install ffmpeg` (Linux) or download from https://ffmpeg.org
- Config: Update `ffmpeg_path` in config.json if not in $PATH

**Error: "Whisper model not available"**
- Install Ollama: https://ollama.ai
- Download model: `ollama pull whisper`
- Verify: `ollama list` should show whisper

**Error: "Audio file not supported"**
- Supported formats: mp3, wav, m4a, ogg
- Convert with ffmpeg: `ffmpeg -i input.m4b -codec:a libmp3lame -b:a 192k output.mp3`

### Vault Issues

**Error: "Vault path not found"**
- Create vault in Obsidian: File → New vault → select path
- Update path in config.json: `"vault_path": "/Users/you/Obsidian Vaults/Personal"`

**Error: "Transcripts folder not found"**
- Create subfolder: In Obsidian, create new folder named "transcripts"
- Or create manually: `mkdir -p "/path/to/vault/transcripts"`

### Google Drive Sync Issues

**Error: "Google Drive sync failed"**
- Check internet connection
- Verify folder exists in Google Drive (create if missing)
- Check OAuth token refresh (automatic, should work)

**Error: "Service quota exceeded"**
- Cause: Syncing too frequently (default 30 min)
- Fix: Increase sync_interval_minutes in config.json to 60 or higher

### Configuration Issues

**Error: "Config file not found"**
- System falls back to default config/default.json
- Create user config: `cp config/default.json ~/.config/personal-journaling/config.json`

**Error: "Invalid configuration value"**
- Check data types: strings in quotes, numbers without quotes
- Validate JSON syntax: Use https://jsonlint.com/

---

## Performance Tips

### Optimize Transcription

Ollama Whisper is local but resource-intensive (CPU). For faster transcription:

Option 1: Use smaller Whisper model
```bash
ollama pull whisper:small
# Update config: "ollama_model": "whisper:small"
```

Option 2: Use cloud transcription (not implemented yet)

### Optimize Analysis

Analysis runs on recent entries only (last 30 days by default). To speed up:
- Increase `archive_after_days` in config to archive older entries
- Run analysis during off-peak hours (analysis is CPU-bound)

### Optimize Sync

Sync runs every 30 minutes by default. To reduce API calls:
- Increase `sync_interval_minutes` to 60 or higher
- Manual sync: `python -m src.main sync`

---

## Privacy & Security

### Data Storage

All data stored locally:
- Vault entries: Local Obsidian vault (encrypted in Obsidian if enabled)
- Config: Local ~/.config/personal-journaling/ (credentials file)
- Logs: ~/.config/personal-journaling/journaling.log

Google Cloud access (read/write):
- Drive backups: Synced to "Personal Journal Backup" folder in Google Drive
- Gmail: Alert emails sent via Gmail API (read your email address only)
- Calendar: Events created in your primary calendar (read/write)

No data:
- Sent to third-party analytics or telemetry
- Shared with other apps or services
- Stored in cloud except Google Drive backup (under your control)

### Revoking Access

To revoke Google permissions:
1. Visit https://myaccount.google.com/permissions
2. Find "Personal Journaling System"
3. Click "Remove access"

To revoke Slack access (if enabled):
1. Visit https://api.slack.com/apps → Your App
2. Click "Basic Information" → "Uninstall App"

---

## Advanced Usage

### Custom Reflection Themes

Edit config.json:
```json
{
  "reflection_themes": [
    "Career",
    "Health",
    "Relationships",
    "Learning",
    "Community",
    "Finance",
    "Personal Growth"
  ]
}
```

Then generate prompts for new theme:
```bash
python -m src.main reflect --theme Finance
```

### Custom Burnout Thresholds

Edit config.json:
```json
{
  "gmail_alert_threshold_burnout": 70,
  "calendar_recovery_threshold": 80
}
```

Different thresholds for different actions:
- Alert threshold (60): Send warning email early
- Recovery threshold (75): Schedule recovery block when critical

### Batch Export

Export entire vault to multiple formats:

```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
system.export_to_docx(period='monthly')
system.export_to_email(period='weekly')
system.export_to_json(period='daily')
"
```

### Vector Search

Search vault semantically:
```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
results = system.search_vault('burnout recovery')
for result in results[:5]:
    print(result.title, result.relevance_score)
"
```

---

## Getting Help

### Check Logs

Logs stored in: `~/.config/personal-journaling/journaling.log`

Enable verbose logging:
```bash
LOGLEVEL=DEBUG python -m src.main transcribe audio.mp3
```

### Test System Status

```bash
python -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
print('Vault:', system.vault_path)
print('Gmail enabled:', system.gmail_enabled)
print('Calendar enabled:', system.calendar_enabled)
print('Slack enabled:', system.slack_enabled)
"
```

### Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| "No entries found" | Vault is empty or wrong path | Check vault_path in config, create first entry |
| "Analysis too slow" | Large vault or slow CPU | Archive old entries, increase archive_after_days |
| "Sync fails repeatedly" | OAuth token invalid | Delete token.json, re-authenticate |
| "Anomalies never detected" | Data is too consistent | Add more varied entries, anomalies require pattern changes |
| "Email not arriving" | Gmail not configured | Check gmail_recipient_email in credentials.json |
| "Calendar event not created" | Calendar disabled in config | Set calendar_enabled: true in config.json |

---

## Next Steps

1. Complete initial setup: Follow Quick Start section
2. Create first journal entry: Test voice transcription or text entry
3. Configure notifications: Enable Gmail and Calendar (default) or Slack (optional)
4. Run daily analysis: Get insights on mood, blockers, and burnout risk
5. Check Web Dashboard (Phase 4.2): Visualize trends over time
6. Explore Advanced Analytics (Phase 4.3): Get AI-powered insights

---

## Version & Updates

Current version: 1.0.0
Last updated: 2026-05-14

For updates and bug reports, visit: https://github.com/your-org/personal-journaling/issues
