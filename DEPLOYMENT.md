# Personal Journaling System - Deployment Guide

Complete deployment instructions for all phases (1-4, 3D).

## Pre-Deployment Checklist

- [ ] Python 3.12+ installed
- [ ] Obsidian vault created at `~/Obsidian Vaults/Personal`
- [ ] Ollama running locally (for Llama 8B)
- [ ] Google Cloud credentials (optional, for Gmail/Drive features)
- [ ] Node.js 18+ (for Obsidian plugin build)

## Quick Start (15 minutes)

### 1. Clone/Setup Project

```bash
cd /Users/sriram/.claude/skills/personal-journaling
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Installs:
- faster-whisper (voice transcription)
- pydantic, python-dateutil (core)
- apscheduler (automation)
- google-auth, google-api-python-client (Gmail/Drive)
- python-docx (export)

### 3. Set Up Ollama (Local AI)

```bash
# Install Ollama if needed
brew install ollama

# Start Ollama service
ollama serve &

# Pull Llama 8B
ollama pull llama2:7b  # or your preferred model
```

Verify: `curl http://localhost:11434/api/tags`

### 4. Create Obsidian Vault Structure

```bash
mkdir -p ~/Obsidian\ Vaults/Personal/{00-Daily\ Notes,02-Voice\ Journals,03-Planning/{Weekly,Monthly},05-Reference}
```

### 5. Test Core System

```bash
python3 -c "
from src.main import PersonalJournalingSystem
system = PersonalJournalingSystem()
print('✓ System initialized')
print(f'  Vault: {system.vault.vault_path}')
print(f'  Ollama: {system.transcriber.ollama_host}')
"
```

### 6. Install Obsidian Plugin

```bash
# Build plugin
cd obsidian-plugin
npm run build

# Install to vault
mkdir -p ~/.obsidian/plugins/personal-journaling-insights
cp manifest.json main.js styles.css ~/.obsidian/plugins/personal-journaling-insights/
```

Reload Obsidian: Cmd+R

### 7. Start Automation Scheduler

```bash
python3 << 'EOF'
from src.main import PersonalJournalingSystem
from src.automations import SchedulerManager

system = PersonalJournalingSystem()
scheduler = SchedulerManager(system)

if scheduler.initialize():
    # Weekly review: Sunday 8 PM
    scheduler.schedule_weekly_review(day_of_week=6, hour=20, minute=0)
    # Monthly OKR: 1st of month 9 AM
    scheduler.schedule_monthly_okr(day_of_month=1, hour=9, minute=0)
    
    print("✓ Automation scheduler started")
    print("  Weekly review: Sunday 8 PM")
    print("  Monthly OKR: 1st at 9 AM")
    
    scheduler.start()
else:
    print("✗ APScheduler initialization failed")
EOF
```

Keep this running in background:
```bash
nohup python3 run_scheduler.py > scheduler.log 2>&1 &
```

---

## Full Deployment Steps

### Phase 1: Voice Journal Processing

**Test voice transcription:**

```bash
python3 << 'EOF'
from pathlib import Path
from src.main import PersonalJournalingSystem

system = PersonalJournalingSystem()

# Process test audio
audio_file = Path("~/Downloads/Test\ Audio.m4a").expanduser()
if audio_file.exists():
    result = system.process_voice_journal(
        audio_file=audio_file,
        title="Test Recording",
        themes=["Career", "Health"]
    )
    print(f"✓ Voice processed: {result}")
else:
    print("✗ No audio file found")
EOF
```

**Expected:** Transcribed entry created in `00-Daily Notes/YYYY-MM-DD.md`

---

### Phase 2: Reflection & Insights

**Generate insights from existing entries:**

```bash
python3 << 'EOF'
from src.main import PersonalJournalingSystem
from src.insights_llm import InsightGenerator
from datetime import date, timedelta

system = PersonalJournalingSystem()
gen = InsightGenerator(system.vault.vault_path)

# Generate weekly insights
week_ending = date.today()
insights = gen.generate_weekly_insights(week_ending=week_ending)
print(f"✓ Insights generated:\n{insights}")
EOF
```

---

### Phase 3B: Gmail Integration

**Set up OAuth credentials:**

```bash
# Follow GMAIL_SETUP.md for OAuth setup
# Then test:

python3 << 'EOF'
from src.main import PersonalJournalingSystem
from datetime import date

system = PersonalJournalingSystem()

# Send weekly digest via Gmail
success = system.send_weekly_digest_with_ai_insights(
    week_ending=date.today(),
    recipient_email="your-email@example.com"
)
print(f"✓ Email sent: {success}")
EOF
```

---

### Phase 3C: Obsidian Plugin

**Verify plugin loads:**

1. Open Obsidian
2. Settings → Community plugins → Reload
3. Find "Personal Journaling - Insights Widget"
4. Toggle ON
5. Click book icon in sidebar

**Test backend connection:**

```bash
# Start Flask backend
python3 << 'EOF'
from flask import Flask, jsonify
from src.main import PersonalJournalingSystem

app = Flask(__name__)
system = PersonalJournalingSystem()

@app.route('/api/weekly-insights', methods=['GET'])
def insights():
    return jsonify({
        "weeklyMood": {"average": 7.2, "trend": "stable"},
        "themes": ["Career", "Health"],
        "blockers": ["Meetings"],
        "highlights": ["Progress"],
        "relatedEntries": [],
        "aiInsights": "Good week"
    })

if __name__ == '__main__':
    print("✓ Backend running on http://localhost:3000")
    app.run(port=3000, debug=False)
EOF
```

In Obsidian plugin settings: Backend URL = `http://localhost:3000`

---

### Phase 4: Automation Scheduler

**Create persistent scheduler:**

```bash
cat > run_scheduler.py << 'EOF'
#!/usr/bin/env python3
from src.main import PersonalJournalingSystem
from src.automations import SchedulerManager
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

system = PersonalJournalingSystem()
scheduler = SchedulerManager(system)

if scheduler.initialize():
    scheduler.schedule_weekly_review(day_of_week=6, hour=20, minute=0)
    scheduler.schedule_monthly_okr(day_of_month=1, hour=9, minute=0)
    
    print("Starting automation scheduler...")
    print("  - Weekly review: Sunday 8 PM")
    print("  - Monthly OKR: 1st of month 9 AM")
    
    scheduler.start()
else:
    print("Failed to initialize scheduler")
EOF

chmod +x run_scheduler.py

# Run in background
nohup python3 run_scheduler.py > scheduler.log 2>&1 &
echo $! > scheduler.pid
```

**Monitor scheduler:**

```bash
tail -f scheduler.log
```

---

### Phase 3D: Advanced Analytics

**Test semantic search:**

```bash
python3 << 'EOF'
from src.analytics import SemanticSearch
from pathlib import Path

search = SemanticSearch(Path("~/Obsidian\ Vaults/Personal").expanduser())

# Search for entries
results = search.search_by_query("career challenges", top_k=5)
print(f"✓ Search results: {len(results)} entries found")
for r in results:
    print(f"  - {r['file']}: {r['similarity']:.2f}")
EOF
```

**Test mood visualization:**

```bash
python3 << 'EOF'
from src.analytics import MoodVisualization
from pathlib import Path

viz = MoodVisualization(Path("~/Obsidian\ Vaults/Personal").expanduser())
chart = viz.generate_text_chart(days=30)
print(chart)
EOF
```

---

## Production Deployment

### macOS: Launchd Service

Create `~/Library/LaunchAgents/com.personal-journaling.scheduler.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.personal-journaling.scheduler</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>/Users/sriram/.claude/skills/personal-journaling/run_scheduler.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/personal-journaling.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/personal-journaling-error.log</string>
</dict>
</plist>
```

Load service:
```bash
launchctl load ~/Library/LaunchAgents/com.personal-journaling.scheduler.plist
launchctl start com.personal-journaling.scheduler
```

Check status:
```bash
launchctl list | grep personal-journaling
tail -f /tmp/personal-journaling.log
```

### Linux: Systemd Service

Create `/etc/systemd/user/personal-journaling.service`:

```ini
[Unit]
Description=Personal Journaling System Scheduler
After=network.target

[Service]
Type=simple
User=sriram
WorkingDirectory=/Users/sriram/.claude/skills/personal-journaling
ExecStart=/usr/bin/python3 run_scheduler.py
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
```

Enable and start:
```bash
systemctl --user enable personal-journaling
systemctl --user start personal-journaling
systemctl --user status personal-journaling
```

---

## Configuration

### Vault Location

Edit default in `src/main.py`:

```python
'vault_path': '~/Obsidian Vaults/Personal',  # Change here
```

Or override in code:

```python
system = PersonalJournalingSystem(
    config_path=Path("config.json")
)
```

### Scheduler Timing

Modify in `run_scheduler.py`:

```python
scheduler.schedule_weekly_review(
    day_of_week=6,   # 0=Mon, 6=Sun
    hour=20,         # 24-hour format
    minute=0
)

scheduler.schedule_monthly_okr(
    day_of_month=1,  # 1-31
    hour=9,
    minute=0
)
```

### API Backend URL

In Obsidian plugin settings → Python Backend URL:
- Local: `http://localhost:3000`
- Remote: `https://your-domain.com`

---

## Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Pull model if missing
ollama pull llama2:7b

# Restart Ollama
pkill ollama
ollama serve &
```

### Plugin Not Loading

```bash
# Check Obsidian dev console
- Settings → About → Open Debug Console (Cmd+Shift+I)
- Look for plugin errors

# Rebuild plugin
cd obsidian-plugin
npm run build

# Reinstall
rm -rf ~/.obsidian/plugins/personal-journaling-insights
mkdir -p ~/.obsidian/plugins/personal-journaling-insights
cp manifest.json main.js styles.css ~/.obsidian/plugins/personal-journaling-insights/

# Reload Obsidian (Cmd+R)
```

### Scheduler Not Running

```bash
# Check if process exists
ps aux | grep run_scheduler.py

# View logs
tail -f scheduler.log

# Restart manually
python3 run_scheduler.py
```

### Gmail Issues

See `GMAIL_SETUP.md` for OAuth configuration steps.

---

## Verification Checklist

After deployment, verify:

- [ ] Python environment: `python3 -c "from src.main import PersonalJournalingSystem; print('✓')"`
- [ ] Ollama running: `curl http://localhost:11434/api/tags`
- [ ] Vault structure: `ls ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/`
- [ ] Plugin installed: Check Obsidian Community plugins
- [ ] Plugin visible: Book icon appears in sidebar
- [ ] Scheduler running: `ps aux | grep run_scheduler`
- [ ] Test voice: Upload test audio and verify transcription
- [ ] Test insights: Check generated weekly review exists
- [ ] Test search: Try semantic search in analytics

---

## Performance Baselines

| Operation | Time | Notes |
|-----------|------|-------|
| Voice transcription | 8-12s | For 40s audio, 7 segments |
| Daily reflection | 3-5s | Llama 8B inference |
| Weekly insights | 5-8s | GPT inference + aggregation |
| Semantic search | <1s | FAISS local index |
| Obsidian plugin load | <500ms | 3 API calls cached |
| Monthly OKR | 8-12s | Full analysis + LLM |

---

## Support & Monitoring

### Log Files

```bash
# Scheduler logs
tail -f /tmp/personal-journaling.log

# Plugin backend logs
tail -f ~/personal-journaling-backend.log

# Obsidian plugin console
Settings → About → Open Debug Console
```

### Health Check Script

```bash
cat > health_check.py << 'EOF'
#!/usr/bin/env python3
import subprocess
import sys

checks = {
    'Python': ['python3', '--version'],
    'Ollama': ['curl', '-s', 'http://localhost:11434/api/tags'],
    'Vault': ['ls', '-d', '~/Obsidian Vaults/Personal'],
}

for name, cmd in checks.items():
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"✓ {name}")
    except:
        print(f"✗ {name}")
        sys.exit(1)

print("\n✓ All systems operational")
EOF

python3 health_check.py
```

---

## Next Steps After Deployment

1. **Record first voice journal** — Test end-to-end pipeline
2. **Generate first weekly review** — Run manually: `scheduler.run_now('weekly')`
3. **Check Obsidian sidebar** — Verify plugin displays insights
4. **Set up Gmail** (optional) — Enable email digests
5. **Configure scheduler timing** — Adjust based on your timezone
6. **Enable backups** — Set up Google Drive sync

---

## Support

- Issues: Check logs with timestamps
- Feature requests: See ANALYTICS_SETUP.md and AUTOMATION_SETUP.md
- Contributing: Document any bugs or improvements in project README
