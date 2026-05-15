# Personal Journaling System — Troubleshooting Guide

## Common Issues & Solutions

### Authentication & OAuth

#### Issue: "Credentials not available" or "Token not found"

**Symptom:**
```
RuntimeError: Credentials not available
```

**Root Cause:** First-time setup or token.json deleted/expired.

**Solution:**
1. Ensure Google account is accessible
2. Run system initialization:
```bash
python -m src.main --init
```
3. Follow browser prompt to authenticate
4. Grant all requested permissions (Drive, Gmail, Calendar)
5. Token saved to `~/.config/personal-journaling/token.json`

**Verify:**
```bash
ls -la ~/.config/personal-journaling/token.json
```

---

#### Issue: "Permission denied" when accessing Gmail/Calendar

**Symptom:**
```
PermissionError: 403 Forbidden
```

**Root Cause:** OAuth scope not granted during authentication.

**Solution:**
1. Delete existing token:
```bash
rm ~/.config/personal-journaling/token.json
```
2. Re-authenticate:
```bash
python -m src.main --init
```
3. Ensure you click "Allow" for all permissions at each prompt
4. Grant access to: Drive, Gmail, Calendar

**If still failing:**
- Revoke access: Visit https://myaccount.google.com/permissions
- Remove "Personal Journaling System"
- Re-authenticate from scratch

---

#### Issue: "Token expired" errors

**Symptom:**
```
google.auth.exceptions.RefreshError: ('invalid_grant', ...)
```

**Root Cause:** Refresh token invalid (deleted in Google account, 6+ months inactive).

**Solution:**
1. Delete token:
```bash
rm ~/.config/personal-journaling/token.json
```
2. Re-authenticate:
```bash
python -m src.main --init
```
3. System will auto-refresh tokens going forward

**Prevention:** Keep journal active. Tokens expire if unused for 6 months.

---

### Audio & Transcription

#### Issue: "ffmpeg not found"

**Symptom:**
```
FileNotFoundError: ffmpeg executable not found
```

**Root Cause:** ffmpeg not installed or not in PATH.

**Solution (macOS):**
```bash
brew install ffmpeg ffprobe
which ffmpeg  # verify in PATH
```

**Solution (Linux):**
```bash
sudo apt-get install ffmpeg
which ffmpeg
```

**Solution (Windows):**
1. Download from https://ffmpeg.org/download.html
2. Extract to folder (e.g., `C:\ffmpeg\`)
3. Add to PATH environment variable
4. Verify:
```powershell
ffmpeg -version
```

**If in non-standard location:**
Update config.json:
```json
{
  "ffmpeg_path": "/path/to/ffmpeg",
  "ffprobe_path": "/path/to/ffprobe"
}
```

---

#### Issue: "Whisper model not available"

**Symptom:**
```
RuntimeError: Ollama service not available or whisper model not found
```

**Root Cause:** Ollama not running or model not downloaded.

**Solution:**
1. Install Ollama: https://ollama.ai
2. Start Ollama (runs as background service):
```bash
ollama serve
```
3. Download Whisper model:
```bash
ollama pull whisper
```
4. Verify:
```bash
ollama list  # should show whisper
```

**If Ollama service not reachable:**
- Check URL in config: `"ollama_host": "http://localhost:11434"`
- Verify Ollama is running: `curl http://localhost:11434/api/tags`

**If model too slow:**
Try smaller model:
```bash
ollama pull whisper:small  # faster, slightly less accurate
ollama pull whisper:base   # faster, less accurate
```
Update config: `"ollama_model": "whisper:small"`

---

#### Issue: "Audio file format not supported"

**Symptom:**
```
ValueError: Audio format .m4b not supported
```

**Root Cause:** File format not in supported list or file corrupted.

**Supported formats:** mp3, wav, m4a, ogg

**Solution:**
1. Convert file with ffmpeg:
```bash
ffmpeg -i input.m4b -codec:a libmp3lame -b:a 192k output.mp3
```
2. Use converted file:
```bash
python -m src.main transcribe output.mp3
```

**Common conversions:**
```bash
# M4B (audiobook) → MP3
ffmpeg -i book.m4b -codec:a libmp3lame -b:a 192k book.mp3

# WAV → MP3
ffmpeg -i audio.wav -codec:a libmp3lame -b:a 192k audio.mp3

# FLAC → MP3
ffmpeg -i audio.flac -codec:a libmp3lame -b:a 192k audio.mp3
```

---

#### Issue: "Transcription takes too long"

**Symptom:** Whisper transcription takes 5+ minutes for 1-hour audio.

**Root Cause:** Using full-size Whisper model on CPU.

**Solution:**
1. Use smaller model:
```bash
ollama pull whisper:small
# Update config: "ollama_model": "whisper:small"
```
2. Or limit audio duration (Whisper works well on 30-min chunks):
```bash
ffmpeg -i long_recording.mp3 -t 1800 recording_30min.mp3  # 30 minutes
```

**Expected times (on CPU):**
- whisper (base): 5-10 min per hour
- whisper:small: 2-3 min per hour
- whisper:tiny: 1-2 min per hour

On GPU (NVIDIA with CUDA): 2-3x faster.

---

### Vault & File System

#### Issue: "Vault path not found"

**Symptom:**
```
FileNotFoundError: Vault path /path/to/vault not found
```

**Root Cause:** Obsidian vault doesn't exist at configured path.

**Solution:**
1. Create Obsidian vault:
   - Open Obsidian → File → New vault
   - Choose location (e.g., `~/Obsidian Vaults/Personal`)
2. Update config.json:
```json
{
  "vault_path": "~/Obsidian Vaults/Personal"
}
```
3. Restart system
4. Verify:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
print(s.vault_path)
print(s.vault.vault_root)
"
```

---

#### Issue: "Transcripts folder not found"

**Symptom:**
```
FileNotFoundError: Transcripts folder not found in vault
```

**Root Cause:** `transcripts` subfolder not created in vault.

**Solution:**
1. Create folder in Obsidian:
   - In Obsidian, create new folder named "transcripts"
   - Or manually:
```bash
mkdir -p "/path/to/vault/transcripts"
```
2. Verify:
```bash
ls -la /path/to/vault/transcripts/
```

---

#### Issue: "Permission denied" when writing to vault

**Symptom:**
```
PermissionError: Permission denied: '/path/to/vault/entry.md'
```

**Root Cause:** Insufficient file permissions or vault locked by Obsidian.

**Solution:**
1. Ensure vault is not open in multiple apps:
   - Close Obsidian or any other editor editing the vault
   - Wait 10 seconds for locks to release
2. Check file permissions:
```bash
ls -la /path/to/vault/
chmod -R u+rw /path/to/vault/  # Grant read/write to user
```
3. Try again:
```bash
python -m src.main journal "Test entry"
```

---

#### Issue: "Disk space low" or sync fails

**Symptom:**
```
IOError: No space left on device
```

**Root Cause:** Vault too large or disk full.

**Solution:**
1. Check disk space:
```bash
df -h ~/
```
2. Archive old entries:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
s.archive_old_entries(days=30)  # Archive > 30 days old
"
```
3. Increase archive threshold in config:
```json
{
  "archive_after_days": 20  # Archive > 20 days old
}
```

---

### Google Drive & Sync

#### Issue: "Sync failed" or "Service unavailable"

**Symptom:**
```
RuntimeError: Failed to sync with Google Drive
```

**Root Cause:** Network issue, Drive quota, or OAuth problem.

**Solution:**
1. Check internet connection:
```bash
curl -I https://www.google.com
```
2. Verify OAuth token:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
print('OAuth token valid:', s._load_google_credentials() is not None)
"
```
3. Check Google Drive quota:
   - Visit https://one.google.com/about/storage
   - Ensure you have free space
4. Manually sync:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
result = s.sync_vault_to_drive()
print(f'Synced {result[\"synced_files\"]} files')
"
```

---

#### Issue: "Backup folder not found" in Google Drive

**Symptom:**
```
RuntimeError: Backup folder not found in Google Drive
```

**Root Cause:** Folder doesn't exist or not accessible.

**Solution:**
1. Create folder in Google Drive manually:
   - Open Google Drive
   - Click "New" → "Folder"
   - Name it exactly: `Personal Journal Backup`
2. Retry sync:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
result = s.sync_vault_to_drive()
"
```

---

#### Issue: "Quota exceeded"

**Symptom:**
```
RuntimeError: Resource has been exhausted
```

**Root Cause:** Syncing too frequently (every 30 min × N sessions).

**Solution:**
1. Increase sync interval in config:
```json
{
  "sync_interval_minutes": 120  # Sync every 2 hours instead of 30 min
}
```
2. Manual sync only (disable auto-sync):
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
result = s.sync_vault_to_drive()
"
```

---

### Email (Gmail) Alerts

#### Issue: "Gmail alert email not sent"

**Symptom:**
```
system.send_burnout_alert_gmail() returns False
```

**Root Cause:** Burnout score below threshold, or Gmail disabled.

**Solution:**
1. Check if Gmail is enabled:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
print('Gmail enabled:', s.gmail_enabled)
print('Burnout score:', s.assess_burnout_risk()['burnout_risk_score'])
"
```
2. Check threshold in config:
```json
{
  "gmail_alert_threshold_burnout": 60  # Alert at 60 or higher
}
```
3. Burnout score below threshold: Increase stressful entries or wait.
4. Gmail disabled: Set `"gmail_enabled": true` in config.json

---

#### Issue: "Gmail recipient email not configured"

**Symptom:**
```
ValueError: Gmail recipient email not configured
```

**Root Cause:** `gmail_recipient_email` missing from credentials.json.

**Solution:**
1. Update credentials.json:
```bash
cat >> ~/.config/personal-journaling/credentials.json << 'EOF'
{
  "gmail_recipient_email": "your-email@gmail.com"
}
EOF
```
2. Or update manually:
   - Open `~/.config/personal-journaling/credentials.json`
   - Add: `"gmail_recipient_email": "your-email@gmail.com"`

---

#### Issue: "Email arrives but looks broken"

**Symptom:** Email arrives with missing formatting, broken images, or hard to read.

**Root Cause:** Email client rendering issue or HTML formatting problem.

**Solution:**
1. Try different email client (Gmail web, Apple Mail, Outlook, etc.)
2. Ensure HTML email is enabled in your client
3. Check system logs for warnings:
```bash
tail -100 ~/.config/personal-journaling/journaling.log
```

---

### Calendar Integration

#### Issue: "Calendar event not created"

**Symptom:**
```
system.schedule_recovery_block() returns False
```

**Root Cause:** Calendar disabled, burnout below threshold, or auth issue.

**Solution:**
1. Check if Calendar is enabled:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
print('Calendar enabled:', s.calendar_enabled)
print('Burnout score:', s.assess_burnout_risk()['burnout_risk_score'])
"
```
2. Check recovery threshold:
```json
{
  "calendar_recovery_threshold": 75  # Create block at 75 or higher
}
```
3. Burnout score below threshold: No event needed (working as intended).
4. Enable calendar: Set `"calendar_enabled": true` in config.json

---

#### Issue: "Calendar event created but time is wrong"

**Symptom:** Event appears at wrong time on calendar.

**Root Cause:** Timezone mismatch in configuration.

**Solution:**
1. Check system timezone:
```bash
date +%Z  # Should show your timezone (e.g., UTC, EST, PST)
```
2. Update calendar event time in config:
```json
{
  "calendar_standup_time": "21:00",    # 9 PM your local time
  "calendar_checkin_time": "21:00"
}
```
3. Delete old event and recreate:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
# Find and delete old event (manual step in Google Calendar)
# Then create new event:
s.schedule_daily_standup()
"
```

---

### Slack Integration

#### Issue: "Slack webhook not configured"

**Symptom:**
```
system.send_weekly_digest_slack() returns False
```

**Root Cause:** Slack disabled or webhook URL missing.

**Solution:**
1. Create Slack webhook:
   - Visit https://api.slack.com/apps
   - Create new app → "From scratch"
   - Name: "Personal Journaling"
   - Select workspace
   - In left menu: Incoming Webhooks
   - Enable Incoming Webhooks
   - Click "Add New Webhook to Workspace"
   - Select channel for alerts
   - Copy webhook URL
2. Configure webhook:
```bash
cat >> ~/.config/personal-journaling/credentials.json << 'EOF'
{
  "slack_webhook_url": "https://hooks.slack.com/services/T00000000/B00000000/XXXX"
}
EOF
```
3. Enable in config:
```json
{
  "slack_enabled": true
}
```
4. Test:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
result = s.send_weekly_digest_slack()
print('Slack enabled:', s.slack_enabled)
"
```

---

#### Issue: "Slack message not arriving"

**Symptom:** No message in Slack channel.

**Root Cause:** Webhook invalid, wrong channel, or threshold not met.

**Solution:**
1. Verify webhook is working:
```bash
curl -X POST https://hooks.slack.com/services/T00000000/B00000000/XXXX \
  -H 'Content-Type: application/json' \
  -d '{"text": "Test message from journaling system"}'
```
2. Check Slack channel permissions:
   - Ensure app has access to channel
   - If webhook URL references different channel, update it
3. Check threshold:
   - Weekly digest: No threshold (always sends)
   - Burnout alert: Burnout score must be > threshold
   - Anomaly alert: Must have high-severity anomalies
4. Check system logs:
```bash
tail -50 ~/.config/personal-journaling/journaling.log | grep -i slack
```

---

### Analysis & Anomalies

#### Issue: "No anomalies detected" (but expect some)

**Symptom:**
```
system.detect_anomalies() returns {'anomalies': [], 'count': 0}
```

**Root Cause:** Not enough data, anomalies don't meet severity threshold, or data is consistent.

**Solution:**
1. Create more varied entries:
   - Add entries with different moods
   - Include different blockers
   - Vary consistency (some days journal, some don't)
2. Anomaly detection requires:
   - Minimum 7 days of data
   - Significant change from baseline (e.g., mood drop 5+ points)
   - Pattern change (e.g., blocker frequency increase 3x)
3. Check severity threshold in config:
```json
{
  "calendar_anomaly_severity": "high",       # Only high severity
  "gmail_alert_threshold_anomaly_severity": "high"
}
```
4. Lower threshold temporarily to see anomalies:
```json
{
  "calendar_anomaly_severity": "medium"  # Include medium severity
}
```

---

#### Issue: "Burnout score seems wrong"

**Symptom:** Burnout assessment doesn't match how you feel.

**Root Cause:** Model trained on different baseline, missing context, or config thresholds off.

**Solution:**
1. Check factors contributing to burnout:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
a = s.assess_burnout_risk()
print(f'Score: {a[\"burnout_risk_score\"]}')
print(f'Factors: {a[\"contributing_factors\"]}')
print(f'Factor scores:')
for factor, score in a['factor_scores'].items():
    print(f'  {factor}: {score}')
"
```
2. Add more context in journal entries:
   - Include specific stressors
   - Mention physical symptoms (sleep, energy, ache)
   - Track mood consistently
3. Model improves with more data (2+ weeks recommended).

---

### Performance & Memory

#### Issue: "System runs slowly"

**Symptom:** Commands take 10+ seconds, analysis slow.

**Root Cause:** Large vault, slow CPU, or resource constraints.

**Solution:**
1. Archive old entries:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
s.archive_old_entries(days=30)
"
```
2. Increase archive threshold:
```json
{
  "archive_after_days": 20
}
```
3. Disable features you don't use:
```json
{
  "gmail_enabled": false,
  "slack_enabled": false
}
```
4. Run analysis during off-peak hours.

---

#### Issue: "Out of memory" error

**Symptom:**
```
MemoryError: Unable to allocate memory
```

**Root Cause:** Very large vault (1000+ entries) or resource-constrained system.

**Solution:**
1. Archive old entries aggressively:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
s.archive_old_entries(days=14)  # Keep only 2 weeks active
"
```
2. Reduce sync frequency:
```json
{
  "sync_interval_minutes": 180  # Sync every 3 hours
}
```
3. Disable analysis during normal use, run manually at off-peak:
```bash
# Manual analysis (not auto-triggered)
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
a = s.analyze(period='week')
"
```

---

## Debug Mode

Enable debug logging to troubleshoot issues:

```bash
LOGLEVEL=DEBUG python -m src.main transcribe audio.mp3
```

View logs:
```bash
tail -100 ~/.config/personal-journaling/journaling.log
tail -f ~/.config/personal-journaling/journaling.log  # Follow logs
```

Common log entries:
- `OAuth token refresh...`: Token being refreshed
- `Syncing vault to Google Drive...`: Sync in progress
- `Burnout risk score: 65.0`: Analysis result
- `Anomaly detected: mood_drop severity=high`: Anomaly found
- `Gmail alert sent`: Email sent successfully

---

## Getting Help

If issue persists:

1. Check logs: `~/.config/personal-journaling/journaling.log`
2. Gather system info:
```bash
python -c "
from src.main import PersonalJournalingSystem
import platform
s = PersonalJournalingSystem()
print(f'Python: {platform.python_version()}')
print(f'OS: {platform.platform()}')
print(f'Vault: {s.vault_path}')
print(f'Gmail: {s.gmail_enabled}')
print(f'Calendar: {s.calendar_enabled}')
"
```
3. Submit issue on GitHub with:
   - Python version
   - OS
   - Error message + logs
   - Steps to reproduce

---

**Last updated:** 2026-05-14
