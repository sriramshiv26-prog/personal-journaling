# Personal Journaling System — API Reference

## Overview

The Personal Journaling System is a Python library for voice journaling with analysis, alerts, and calendar integration. All core functionality is accessible through the `PersonalJournalingSystem` class.

```python
from src.main import PersonalJournalingSystem

system = PersonalJournalingSystem()
```

---

## Core Methods

### Journaling & Transcription

#### `transcribe(audio_path: str) -> VoiceTranscript`

Transcribe audio file to text using Ollama Whisper.

**Parameters:**
- `audio_path` (str): Path to audio file (mp3, wav, m4a, ogg)

**Returns:** `VoiceTranscript` object with:
- `text` (str): Transcribed text
- `duration_seconds` (float): Audio duration
- `segments` (list): Timestamped segments
- `confidence` (float): Transcription confidence (0-1)

**Example:**
```python
transcript = system.transcribe("voice_journal.mp3")
print(f"Transcribed: {transcript.text}")
print(f"Duration: {transcript.duration_seconds}s")
```

**Raises:**
- `FileNotFoundError`: If audio file doesn't exist
- `ValueError`: If format not supported
- `RuntimeError`: If Ollama service unavailable

---

#### `create_entry(text: str, mood: int = None, tags: list = None) -> VaultEntry`

Create a journal entry in Obsidian vault.

**Parameters:**
- `text` (str): Entry content
- `mood` (int): Mood rating 1-10 (optional)
- `tags` (list): List of tags (optional)

**Returns:** `VaultEntry` object with:
- `path` (str): Vault file path
- `title` (str): Entry title (auto-generated from timestamp)
- `content` (str): Entry text
- `mood` (int): Mood rating
- `created_at` (datetime): Creation timestamp

**Example:**
```python
entry = system.create_entry(
    text="Productive day. Made progress on the analysis engine.",
    mood=8,
    tags=["work", "productivity"]
)
print(f"Entry created: {entry.path}")
```

**Raises:**
- `ValueError`: If mood not in range 1-10
- `IOError`: If vault not accessible

---

#### `sync_vault_to_drive() -> dict`

Sync vault entries to Google Drive backup folder.

**Returns:** Dictionary with:
- `synced_files` (int): Number of files synced
- `errors` (list): List of errors (if any)
- `last_sync` (datetime): Sync timestamp

**Example:**
```python
result = system.sync_vault_to_drive()
print(f"Synced {result['synced_files']} files")
```

**Raises:**
- `RuntimeError`: If Google Drive API unavailable
- `PermissionError`: If OAuth token invalid

---

### Analysis & Insights

#### `analyze(period: str = "day") -> dict`

Analyze journal entries for the given period.

**Parameters:**
- `period` (str): "day", "week", "month", or "year"

**Returns:** Dictionary containing:
- `mood_analysis` (dict): Mood trends, average, min/max
- `blocker_analysis` (dict): Top blockers, frequency
- `theme_analysis` (dict): Themes detected, frequency
- `productivity_analysis` (dict): Productivity metrics
- `burnout_assessment` (dict): Risk score, factors, recommendations

**Example:**
```python
analysis = system.analyze(period="week")
print(f"Average mood: {analysis['mood_analysis']['average']}")
print(f"Burnout risk: {analysis['burnout_assessment']['risk_level']}")
```

**Burnout Assessment Structure:**
```python
{
    'burnout_risk_score': 65.0,  # 0-100
    'risk_level': 'medium',       # low, medium, high, critical
    'contributing_factors': ['Declining mood', 'Increased blockers'],
    'factor_scores': {
        'mood_decline': 20.0,
        'blocker_frequency': 15.0,
        'consistency_drop': 10.0
    },
    'recommendations': ['Take a break', 'Focus on health']
}
```

---

#### `detect_anomalies() -> dict`

Detect pattern anomalies in recent journaling data.

**Returns:** Dictionary with:
- `anomalies` (list): List of detected anomalies
- `count` (int): Number of anomalies
- `severity_distribution` (dict): Count by severity level

**Example:**
```python
result = system.detect_anomalies()
print(f"Detected {result['count']} anomalies")
for anomaly in result['anomalies']:
    print(f"  {anomaly['type']}: {anomaly['severity']}")
```

**Anomaly Structure:**
```python
{
    'type': 'mood_drop',           # mood_drop, blocker_spike, theme_shift
    'severity': 'high',             # low, medium, high
    'date': '2026-05-14',
    'context': 'Sudden 5-point mood drop',
    'previous_value': 8,
    'current_value': 3
}
```

---

#### `forecast_mood(days: int = 7) -> dict`

Predict mood for next N days using ML.

**Parameters:**
- `days` (int): Number of days to forecast (default 7)

**Returns:** Dictionary with:
- `forecast` (list): Predicted mood for each day
- `confidence` (float): Forecast confidence (0-1)
- `trend` (str): "improving", "declining", or "stable"

**Example:**
```python
forecast = system.forecast_mood(days=7)
print(f"Expected trend: {forecast['trend']}")
for i, mood in enumerate(forecast['forecast']):
    print(f"  Day {i+1}: {mood} (conf: {forecast['confidence']:.2f})")
```

---

#### `generate_insights(period: str = "week") -> list`

Generate AI-powered insights using Gemma4 (if available).

**Parameters:**
- `period` (str): "day", "week", or "month"

**Returns:** List of insight strings:
```python
[
    "Your mood has improved 15% this week despite increased work stress.",
    "Blockers related to communication appear 3x more frequently than last week.",
    "You're most productive on Tuesday and Wednesday mornings."
]
```

**Example:**
```python
insights = system.generate_insights(period="week")
for insight in insights:
    print(f"• {insight}")
```

---

### Notifications & Alerts

#### `send_burnout_alert_gmail() -> bool`

Send burnout alert via Gmail if threshold exceeded.

**Returns:** True if email sent, False if below threshold or disabled

**Configuration:**
- Threshold: `gmail_alert_threshold_burnout` (default 60)
- Enabled: `gmail_enabled` (default true)

**Example:**
```python
sent = system.send_burnout_alert_gmail()
if sent:
    print("Burnout alert email sent")
else:
    print("Burnout risk not high enough for alert")
```

---

#### `send_anomaly_alert_gmail() -> bool`

Send anomaly alert via Gmail if high-severity anomalies detected.

**Returns:** True if email sent, False if no anomalies or disabled

**Configuration:**
- Severity threshold: `gmail_alert_threshold_anomaly_severity` (default "high")
- Enabled: `gmail_enabled` (default true)

**Example:**
```python
sent = system.send_anomaly_alert_gmail()
if sent:
    print("Anomaly alert email sent")
```

---

#### `schedule_recovery_block() -> bool`

Create Google Calendar recovery block if burnout critical.

**Returns:** True if event created, False if below threshold or disabled

**Configuration:**
- Recovery threshold: `calendar_recovery_threshold` (default 75)
- Enabled: `calendar_enabled` (default true)

**Example:**
```python
created = system.schedule_recovery_block()
if created:
    print("Recovery time block added to calendar")
```

**Calendar Event:**
- All-day event titled "Recovery Time"
- Reminders at 9am and 5pm
- Created for today (or next day if time passed)

---

#### `schedule_checkin_reminder() -> bool`

Create check-in reminder if journaling consistency low.

**Returns:** True if event created, False if consistency high or disabled

**Configuration:**
- Consistency threshold: `calendar_consistency_threshold` (default 50%)
- Check-in time: `calendar_checkin_time` (default "21:00")
- Enabled: `calendar_enabled` (default true)

**Example:**
```python
created = system.schedule_checkin_reminder()
if created:
    print("Check-in reminder added to calendar")
```

---

#### `schedule_daily_standup() -> str`

Create recurring daily standup event at configured time.

**Returns:** Event ID (str) if created, None if disabled

**Configuration:**
- Standup time: `calendar_standup_time` (default "21:00")
- Enabled: `calendar_enabled` (default true)

**Example:**
```python
event_id = system.schedule_daily_standup()
if event_id:
    print(f"Daily standup created: {event_id}")
```

**Calendar Event:**
- Recurring daily
- Title: "Daily Journaling Standup"
- 15 minutes duration
- Reminders at event time and 1 hour before

---

#### `schedule_anomaly_event() -> bool`

Create calendar event with anomaly details if detected.

**Returns:** True if event created, False if no anomalies or disabled

**Configuration:**
- Severity threshold: `calendar_anomaly_severity` (default "high")
- Enabled: `calendar_enabled` (default true)

**Example:**
```python
created = system.schedule_anomaly_event()
if created:
    print("Anomaly event added to calendar")
```

**Calendar Event:**
- Scheduled 30 minutes from now
- Title: "Anomaly Alert: N detected"
- Description: Details of each anomaly
- 1 reminder at event time

---

#### `send_weekly_digest_slack(week_ending: date = None) -> bool`

Send weekly summary to Slack (if webhook configured).

**Parameters:**
- `week_ending` (date): Week ending date (default today)

**Returns:** True if message sent, False if disabled or webhook unavailable

**Configuration:**
- Enabled: `slack_enabled` (default false)
- Webhook: Configure in `~/.config/personal-journaling/credentials.json`

**Example:**
```python
from datetime import date
sent = system.send_weekly_digest_slack(week_ending=date.today())
if sent:
    print("Weekly digest sent to Slack")
```

**Slack Message:**
- Mood trend (colored: green=improving, red=declining)
- Top blockers
- Themes detected
- Productivity metrics
- Next week preview

---

#### `send_burnout_alert_slack() -> bool`

Send burnout alert to Slack (if webhook configured).

**Returns:** True if message sent, False if below threshold or disabled

**Configuration:**
- Threshold: `slack_alert_threshold_burnout` (default 60)
- Enabled: `slack_enabled` (default false)
- Webhook: Configure in credentials.json

**Example:**
```python
sent = system.send_burnout_alert_slack()
if sent:
    print("Burnout alert posted to Slack")
```

**Slack Message:**
- Risk score with color-coding
- Contributing factors
- Severity indicator
- Recommended actions

---

#### `send_anomaly_alert_slack() -> bool`

Send anomaly alert to Slack (if webhook configured).

**Returns:** True if message sent, False if no anomalies or disabled

**Configuration:**
- Severity threshold: `slack_alert_threshold_anomaly_severity` (default "high")
- Enabled: `slack_enabled` (default false)
- Webhook: Configure in credentials.json

**Example:**
```python
sent = system.send_anomaly_alert_slack()
if sent:
    print("Anomaly alert posted to Slack")
```

---

#### `configure_slack(webhook_url: str) -> bool`

Save Slack webhook URL to credentials file.

**Parameters:**
- `webhook_url` (str): Slack incoming webhook URL

**Returns:** True if saved successfully

**Example:**
```python
webhook = "https://hooks.slack.com/services/T00000000/B00000000/XXXX"
system.configure_slack(webhook)
print("Slack configured")
```

---

### Exports & Reports

#### `export_to_docx(period: str = "week") -> str`

Export analysis to formatted Word document.

**Parameters:**
- `period` (str): "day", "week", "month", or "year"

**Returns:** Path to exported file

**Example:**
```python
path = system.export_to_docx(period="week")
print(f"Exported to: {path}")
```

**Document Contents:**
- Executive summary
- Mood trends chart
- Key blockers
- Themes and patterns
- Burnout assessment
- Recommendations

---

#### `export_to_email(period: str = "week") -> dict`

Generate email-formatted insights (not sent).

**Parameters:**
- `period` (str): "day", "week", "month", or "year"

**Returns:** Dictionary with:
- `subject` (str): Email subject line
- `html_body` (str): HTML email content
- `text_body` (str): Plain text version

**Example:**
```python
email = system.export_to_email(period="week")
print(f"Subject: {email['subject']}")
# Send via your email client
```

---

#### `export_to_json(period: str = "week") -> str`

Export analysis to JSON file.

**Parameters:**
- `period` (str): "day", "week", "month", or "year"

**Returns:** Path to exported file

**Example:**
```python
path = system.export_to_json(period="month")
print(f"Exported to: {path}")
```

**JSON Structure:**
```json
{
  "period": "month",
  "date_range": ["2026-05-01", "2026-05-31"],
  "mood_analysis": {
    "average": 7.2,
    "min": 4,
    "max": 9
  },
  "blockers": [...],
  "themes": [...],
  "burnout_assessment": {...}
}
```

---

### Search & Retrieval

#### `search_vault(query: str, limit: int = 10) -> list`

Semantic search of vault using vector embeddings.

**Parameters:**
- `query` (str): Search query (natural language)
- `limit` (int): Max results to return (default 10)

**Returns:** List of `VaultEntry` objects with:
- `path` (str): File path
- `title` (str): Entry title
- `relevance_score` (float): 0-1 relevance
- `snippet` (str): Excerpt from entry

**Example:**
```python
results = system.search_vault("burnout recovery")
for result in results:
    print(f"{result.title} ({result.relevance_score:.2f})")
    print(f"  {result.snippet}")
```

---

#### `get_entries(period: str = "week", tags: list = None) -> list`

Retrieve entries for period, optionally filtered by tags.

**Parameters:**
- `period` (str): "day", "week", "month", or "year"
- `tags` (list): Filter by tags (optional)

**Returns:** List of `VaultEntry` objects

**Example:**
```python
entries = system.get_entries(period="week", tags=["work"])
print(f"Found {len(entries)} work-related entries this week")
```

---

### Configuration

#### `get_config() -> dict`

Get current system configuration.

**Returns:** Dictionary with all config values

**Example:**
```python
config = system.get_config()
print(f"Vault path: {config['vault_path']}")
print(f"Gmail enabled: {config['gmail_enabled']}")
```

---

#### `update_config(updates: dict) -> bool`

Update configuration values.

**Parameters:**
- `updates` (dict): Configuration updates

**Returns:** True if successful

**Example:**
```python
system.update_config({
    'gmail_alert_threshold_burnout': 70,
    'calendar_recovery_threshold': 80
})
print("Configuration updated")
```

**Note:** Changes are applied immediately but not persisted to disk. Reload configuration from file on next startup.

---

## Classes & Data Types

### VoiceTranscript

Represents transcribed audio.

**Attributes:**
- `text` (str): Transcribed text
- `duration_seconds` (float): Audio duration
- `confidence` (float): Transcription confidence 0-1
- `segments` (list): Timestamped segments
  - `start_time` (float): Start time in seconds
  - `end_time` (float): End time in seconds
  - `text` (str): Segment text

---

### VaultEntry

Represents journal entry in Obsidian vault.

**Attributes:**
- `path` (str): File path in vault
- `title` (str): Entry title
- `content` (str): Entry text
- `mood` (int): Mood rating 1-10
- `tags` (list): Tags
- `created_at` (datetime): Creation timestamp
- `updated_at` (datetime): Last updated timestamp

---

### CalendarManager

Manages Google Calendar event creation.

**Methods:**
- `create_recovery_block(date: str, reason: str) -> bool`
- `create_checkin_reminder(time: str = "21:00") -> bool`
- `create_daily_standup(time: str = "21:00", recurring: bool = True) -> str`
- `create_anomaly_alert_event(anomalies: list) -> bool`
- `delete_event(event_id: str) -> bool`

---

### GmailExporter

Generates HTML email content for alerts.

**Methods:**
- `export_burnout_alert_email(burnout_assessment: dict) -> str`
- `export_anomaly_alert_email(anomalies: list) -> str`
- `export_weekly_digest_email(weekly_data: dict) -> str`

Returns HTML string ready for email sending.

---

### SlackExporter

Generates Slack message blocks for alerts.

**Methods:**
- `export_weekly_message(weekly_data: dict) -> dict`
- `export_burnout_alert(burnout_assessment: dict) -> dict`
- `export_anomaly_alert(anomalies: list) -> dict`

Returns Slack message dict (blocks format) ready for webhook.

---

## Error Handling

All methods raise exceptions on failure. Common exceptions:

| Exception | Cause | Solution |
|-----------|-------|----------|
| `FileNotFoundError` | File/vault not found | Check vault_path in config |
| `PermissionError` | OAuth token invalid or expired | Re-authenticate with Google |
| `ValueError` | Invalid parameter (e.g., mood 1-10) | Check parameter values |
| `RuntimeError` | External service unavailable (Ollama, Google API) | Check service status, config |
| `IOError` | File system error | Check disk space, permissions |

**Example error handling:**
```python
try:
    transcript = system.transcribe("audio.mp3")
except FileNotFoundError:
    print("Audio file not found")
except RuntimeError as e:
    print(f"Transcription failed: {e}")
```

---

## Code Examples

### Complete Daily Workflow

```python
from src.main import PersonalJournalingSystem
from datetime import date

system = PersonalJournalingSystem()

# 1. Create entry
entry = system.create_entry(
    text="Good day today. Made progress on features.",
    mood=8,
    tags=["work", "productivity"]
)
print(f"Entry created: {entry.title}")

# 2. Analyze
analysis = system.analyze(period="day")
print(f"Mood: {analysis['mood_analysis']['average']}/10")
print(f"Burnout: {analysis['burnout_assessment']['risk_level']}")

# 3. Check for anomalies
anomalies = system.detect_anomalies()
if anomalies['count'] > 0:
    print(f"Detected {anomalies['count']} anomalies")

# 4. Forecast mood
forecast = system.forecast_mood(days=7)
print(f"Mood trend: {forecast['trend']}")

# 5. Send alerts if needed
system.send_burnout_alert_gmail()
system.schedule_recovery_block()
system.send_burnout_alert_slack()

# 6. Sync to drive
result = system.sync_vault_to_drive()
print(f"Synced {result['synced_files']} files")

# 7. Export insights
path = system.export_to_docx(period="week")
print(f"Weekly report: {path}")
```

### Search & Retrieve

```python
# Find entries about burnout
results = system.search_vault("burnout recovery strategies")
for entry in results:
    print(f"{entry.title}: {entry.relevance_score:.2f}")

# Get last week's entries
entries = system.get_entries(period="week")
print(f"Entries this week: {len(entries)}")

# Get work-related entries
work_entries = system.get_entries(tags=["work"])
print(f"Work entries: {len(work_entries)}")
```

---

## Version & Updates

API reference for v1.0.0
Last updated: 2026-05-14

For questions and support, see TROUBLESHOOTING.md or submit issues on GitHub.
