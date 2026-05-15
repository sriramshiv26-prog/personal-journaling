# Getting Started — Minimal Setup (No Optional Tools Required)

**Version:** 4.5.0
**Status:** For users without Obsidian, Slack, or Google account

---

## The Absolute Minimum

You only need **3 things** to use this system:

1. **Python 3.11+** (free, comes with most systems)
2. **Ollama** (free, open-source)
3. **Text editor** (you already have one)

**That's it.** Everything else is optional.

---

## Setup (15 minutes, no Obsidian needed)

### Step 1: Install Python

```bash
# macOS
brew install python@3.11

# Ubuntu/Debian
sudo apt-get install python3.11 python3.11-venv

# Windows WSL2
sudo apt-get install python3.11 python3.11-venv
```

### Step 2: Install Ollama

```bash
# macOS
brew install ollama

# Linux/WSL2
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama in background
ollama serve &
```

### Step 3: Download AI Models

```bash
# For voice transcription (required)
ollama pull whisper-base

# For AI summaries (required)
ollama pull gemma4:26b-a4b-instruct
# OR smaller version if low RAM:
ollama pull gemma4:26b-a4b-instruct-q4_k_m
```

### Step 4: Clone & Setup Project

```bash
git clone https://github.com/sriramshiv26-prog/personal-journaling.git
cd personal-journaling

python3.11 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

**Done!** Total setup time: ~15 minutes

---

## Daily Workflow (Without Obsidian)

### Option A: Voice Journal (Minimal)

```bash
# Record yourself talking (use your phone voice recorder)
# Save as morning.m4a

# Transcribe it
python -m src.main --voice ~/Downloads/morning.m4a --voice-title "Morning Check-in"

# That's it! Entry saved.
```

**Where does it go?** Local folder: `./journal_entries/YYYY-MM-DD.md`

### Option B: Write Journal Entry (Minimal)

```bash
# Just create a text file
cat > journal_entry.txt << EOF
Date: 2026-05-15
Mood: 7/10
What happened: Had a productive meeting, felt good about progress
Blockers: Long meeting took time away from deep work
EOF

# Process it
python -m src.main --text journal_entry.txt
```

### Option C: Weekly Review (Minimal)

```bash
# Generate summary of your entries
python -m src.main --summary-week
```

Output goes to: `./reports/week-{number}-{year}.md`

---

## Viewing Results (Without Dashboard)

All your data is stored as **plain text files** you can open in any editor:

```bash
# See all your entries
ls ./journal_entries/

# Read any entry
cat ./journal_entries/2026-05-15.md

# Get your mood trend
python -m src.main --mood-report
# Outputs: Average: 7.2/10, Trend: Improving ↑

# Get your blockers
python -m src.main --blockers-report
# Outputs: Top blockers this week...

# Generate monthly report
python -m src.main --report-month 2026-05 --format txt
# Outputs: report-2026-05.txt (plain text, no PDF needed)
```

---

## What You CAN'T Do Without Optional Tools

| Feature | Requires | Workaround |
|---------|----------|-----------|
| **Beautiful Dashboard** | None! (built-in) | Works in web browser locally |
| **Email Reports** | Google account | Export to text files instead |
| **Slack Alerts** | Slack workspace | Check mood via CLI: `python -m src.main --mood-report` |
| **Calendar Events** | Google Calendar | Set phone reminders manually |
| **Google Drive Backup** | Google account | Backup manually: `cp -r journal_entries ~/Backups/` |
| **Obsidian Pretty UI** | Obsidian app | Use any text editor (VS Code, Notepad, etc.) |

---

## Monthly Reporting (Without Google/Email)

```bash
# Generate PDF report locally
python -m src.main --report-month 2026-05 --format pdf
# Output: report-2026-05.pdf (saved locally, no email needed)

# OR generate as plain text
python -m src.main --report-month 2026-05 --format txt
# Output: report-2026-05.txt

# OR generate as JSON (for importing to other tools)
python -m src.main --report-month 2026-05 --format json
# Output: report-2026-05.json
```

---

## Full Feature Comparison

### Works WITHOUT Any Optional Tools (Local Only)

✅ Voice transcription (Whisper)
✅ Daily reflection journaling
✅ Weekly summaries (AI via Gemma4)
✅ Monthly summaries (AI)
✅ Mood tracking & analysis
✅ Blocker identification
✅ Consistency metrics
✅ Text reports (TXT, JSON)
✅ PDF reports (locally generated)
✅ Anomaly detection (unusual mood drops)
✅ Burnout risk scoring
✅ Trend forecasting

### Works BETTER With Google Account (Optional)

+ Email reports (automatic delivery)
+ Google Drive backup (automatic sync)
+ Calendar events (for recovery blocks)

### Works BETTER With Slack (Optional)

+ Slack notifications (instead of checking manually)
+ Daily digests (posted to Slack)

### Works BETTER With Obsidian (Optional)

+ Beautiful vault UI
+ Wikilink relationships
+ Graph view of your thoughts
+ But plain text editor works fine too

---

## Real Example: Minimal User Journey

**Monday, 9 AM**
```bash
# Record voice journal
python -m src.main --voice morning.m4a --voice-title "Monday Start"
# ✓ Entry created: ./journal_entries/2026-05-15.md
```

**Monday, 6 PM**
```bash
# Check your mood trend
python -m src.main --mood-report
# Output: Avg 7.1/10 (↑ improving)
```

**Friday, 5 PM**
```bash
# Generate weekly summary
python -m src.main --summary-week
# ✓ Created: ./reports/week-20-2026.md
```

**End of Month**
```bash
# Generate monthly report
python -m src.main --report-month 2026-05 --format pdf
# ✓ Created: report-2026-05.pdf
# ✓ Open in any PDF reader
```

**No Obsidian, no Slack, no Google account needed.**

---

## FAQ: Running Without Tools

**Q: I don't have Obsidian. Where are my entries stored?**
A: Plain text files in `./journal_entries/` folder. Open any file with any text editor (Notepad, VS Code, etc.)

**Q: How do I see the dashboard without a web server?**
A: Start the local dashboard (no internet needed):
```bash
python -m src.main --serve
# Opens at http://localhost:5000
# Works in any browser on your computer
```

**Q: I don't have Google. Can I still use this?**
A: 100% yes. Everything works locally. No Google account required.

**Q: Can I add Google later?**
A: Yes! You can set up Google backup/email anytime:
```bash
python -m src.main --init  # Prompts for Google auth (optional)
```

**Q: My mood report doesn't look pretty. Is that normal?**
A: Yes! Without the dashboard, reports are text-based. They're complete and accurate, just plain text format.

**Q: Can I export my data to use elsewhere?**
A: Yes! All formats supported:
```bash
python -m src.main --export --format json    # JSON for databases
python -m src.main --export --format csv     # CSV for Excel
python -m src.main --export --format pdf     # PDF for sharing
```

---

## Upgrading Later

Start minimal, upgrade whenever you want:

**Week 1:** Just voice journal + CLI reports
```bash
# All you need
python -m src.main --voice file.m4a
python -m src.main --mood-report
```

**Week 2:** Add dashboard for prettier view
```bash
python -m src.main --serve
# Opens dashboard in browser
```

**Week 3:** Add Google for automatic backups
```bash
python -m src.main --init  # Setup Google auth
# Now Drive backups run automatically
```

**Week 4:** Add Slack for alerts
```bash
# Edit config, add Slack webhook
python -m src.main --schedule  # Enable scheduled tasks
# Now get Slack notifications
```

**Week 5:** Install Obsidian for prettier vault
```bash
# Download Obsidian
# Point it to ./journal_entries/ folder
# Beautiful UI unlocked!
```

Each step is independent. You only add tools when YOU decide you need them.

---

## Support for Minimal Setup

If you hit issues running without optional tools:

1. **Check logs:**
   ```bash
   tail -f logs/journaling.log
   ```

2. **Test each component:**
   ```bash
   # Test voice transcription
   ollama run whisper-base "hello world"
   
   # Test AI summaries
   ollama run gemma4:26b-a4b-instruct "summarize: I had a good day"
   
   # Test journaling system
   python -m src.main --health-check
   ```

3. **Run tests (no external services needed):**
   ```bash
   pytest tests/ -v -k "not gmail and not calendar and not slack"
   ```

---

## The Philosophy

This system is built with **graceful degradation**:
- Core features work without ANY optional tools
- Add tools as you discover you want them
- Never required to pay or use services you don't want
- All data is yours, stored locally by default

**Start with the minimum. Upgrade as you discover value.**

