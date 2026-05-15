# Personal Journaling System — User Guide

**Version:** 4.5.0
**Last Updated:** May 15, 2026
**Status:** Production Ready

---

## Table of Contents

1. [Quick Start (5 minutes)](#quick-start-5-minutes)
2. [Daily Usage Workflows](#daily-usage-workflows)
3. [Dashboard Navigation](#dashboard-navigation)
4. [Understanding Metrics](#understanding-metrics)
5. [Receiving Alerts](#receiving-alerts)
6. [Generating Reports](#generating-reports)
7. [Advanced Features](#advanced-features)
8. [FAQ & Tips](#faq--tips)

---

## Quick Start (5 minutes)

### What You'll Do Today

1. Open Obsidian vault
2. Record a voice journal (or write manually)
3. Open dashboard to see insights
4. Receive email alert (if configured)

### Prerequisites

- System installed (see INSTALLATION_GUIDE.md)
- Python venv activated: `source venv/bin/activate`
- Ollama running: `ollama serve`
- Obsidian open: `obsidian ~/Obsidian\ Vaults/Personal`

### Your First Journal Entry

**Option A: Voice Journal (2 minutes)**

```bash
# Record yourself speaking for 1-2 minutes, save as "morning.m4a"

# Then process it
python -m src.main --voice ~/Downloads/morning.m4a --voice-title "Morning Reflection"

# Check Obsidian (refresh if open)
# You'll see new entry in: /02-Voice Journals/YYYY-MM-DD - Morning Reflection.md
```

**Option B: Daily Reflection (3 minutes)**

```bash
# Answer reflection prompts in Obsidian
python -m src.main --daily

# Check Obsidian (refresh if open)
# You'll see new entry in: /00-Daily Notes/YYYY-MM-DD.md
# With prompts for mood (1-10) and daily highlights
```

### View Your Insights

```bash
# Start dashboard
python -m src.main --serve

# Open browser
open http://localhost:5000/dashboard

# You'll see:
# - Mood: Your mood score for today
# - Burnout Risk: Green/Yellow/Red indicator
# - Consistency: Journaling frequency this week
# - Summaries: AI-generated summary of your entries
# - Reports: Download monthly/quarterly PDF reports
```

---

## Daily Usage Workflows

### Workflow 1: Morning Voice Journal (5 minutes)

**When:** Upon waking, before checking phone

**What to record:** Your frame of mind, goals for the day, any concerns

**How:**

```bash
# Open voice recorder app (Voice Memos on Mac/iPhone, Recorder on Android)
# Record 2-3 minutes (20-30 seconds minimum)
# Save as "morning-YYYY-MM-DD.m4a"

# Process it
python -m src.main --voice ~/path/to/morning-YYYY-MM-DD.m4a \
  --voice-title "Morning Standup"

# Result: Transcribed entry in /02-Voice Journals/ with YAML metadata
```

**What's Captured:**
- Exact transcription (via Ollama Whisper)
- Timestamp and duration
- UUID for permanent linking
- Mood score (if you mention it: "I'm feeling 7/10 today")

### Workflow 2: Weekly Review (20 minutes)

**When:** Sunday evening, 6 PM

**What to review:** Wins, blockers, next week's priorities

**How:**

```bash
# Generate weekly review
python -m src.main --weekly

# Result: Entry in /03-Planning/Weekly/ with:
# - Mood trend (chart-ready data)
# - Top 3 blockers encountered
# - Action items due next week
# - Themes that dominated the week (Career, Health, etc.)
```

**Manual steps:**
1. Open Obsidian
2. Go to /03-Planning/Weekly/
3. Open W{week}-{year} - Review.md
4. Fill in wins and reflections
5. Link to relevant daily entries using [[date - title]]

### Workflow 3: Monthly OKR Review (30 minutes)

**When:** 1st of month, morning

**What to review:** Goals progress, major decisions, learnings

**How:**

```bash
# Generate monthly review
python -m src.main --monthly-okr

# Result: Entry in /03-Planning/Monthly/ with:
# - Progress on active goals
# - Decisions made and outcomes
# - Key learnings and adjustments
# - Theme distribution (% Career vs Health vs Relationships)
```

**Manual steps:**
1. Open /03-Planning/Monthly/YYYY-MM - OKR Review.md
2. Update goal progress (vs goals in /05-Reference/Goals.md)
3. Add new insights and learnings
4. Decide which goals continue next month

### Workflow 4: Quarterly Business Review (1 hour)

**When:** 1st of quarter (Jan, Apr, Jul, Oct)

**What to review:** Major achievements, quarterly patterns, next quarter strategy

**How:**

```bash
# System automatically generates quarterly report
# Email arrives with PDF report

# Or generate on-demand:
curl -X POST http://localhost:5000/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"month": "2026-04-01", "formats": ["pdf"]}'

# Result: Professional PDF with:
# - Executive summary
# - 3-month mood trends
# - Major milestones achieved
# - Sustained patterns and insights
# - Recommendations for next quarter
```

### Workflow 5: Emergency Check-In (2 minutes)

**When:** When feeling overwhelmed, anxious, or struggling

**What to do:** Quick mood update and blocker note

**How:**

```bash
# Quick voice note
python -m src.main --voice ~/quick-note.m4a --voice-title "Check-in - Stressed"

# Or open Obsidian and add to /00-Daily Notes/YYYY-MM-DD.md:
# - Mood: 3/10
# - Blocker: [What's wrong]
# - Action: [What will help]

# System will:
# 1. Detect unusual mood drop (anomaly detection)
# 2. Calculate burnout score
# 3. If score > 80, send Slack alert
# 4. Schedule recovery block on calendar (if enabled)
```

---

## Dashboard Navigation

### Dashboard Overview

Open: `http://localhost:5000/dashboard`

You'll see 5 cards displaying real-time metrics:

```
┌─────────────────────────────────────────────────────────┐
│          Personal Journaling Dashboard                  │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │ Mood Trends  │  │ Burnout Risk │  │ Consistency  │   │
│  │              │  │              │  │              │   │
│  │ 7.2 avg      │  │ 45% risk     │  │ 6/7 entries  │   │
│  │ ↗ improving  │  │ Green        │  │ 86%          │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐                      │
│  │ Summaries    │  │ Reports      │                      │
│  │              │  │              │                      │
│  │ Daily ✓      │  │ PDF ↓        │                      │
│  │ Weekly ✓     │  │ HTML ↓       │                      │
│  │ Monthly ✓    │  │ JSON ↓       │                      │
│  └──────────────┘  └──────────────┘                      │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### Card 1: Mood Trends

**What it shows:**
- Current mood score (1-10)
- 7-day average mood
- Trend direction (↑ improving, ↓ declining, → stable)
- Forecast for next 7 days (confidence interval)

**How to interpret:**
- 8-10: Thriving (maintain momentum)
- 6-7: Good (normal, healthy baseline)
- 4-5: Concerning (address blockers)
- 1-3: Critical (seek support, emergency check-in)

**Interactive features:**
- Hover over trend line to see daily values
- Click to expand for detailed mood history
- See correlation with blockers below

### Card 2: Burnout Risk

**What it shows:**
- Overall burnout score (0-100)
- Risk level (Green/Yellow/Red)
- Contributing factors:
  - Mood average (weight: 40%)
  - Consistency (weight: 30%)
  - Blocker frequency (weight: 30%)

**Risk Levels:**
```
Green:  0-59   → Healthy, sustainable pace
Yellow: 60-79  → Monitor, reduce workload
Red:    80-100 → Critical, immediate action needed
```

**What to do:**
- Green: Continue current habits
- Yellow: Address top blockers, increase rest, reduce workload
- Red: Take immediate action
  - Take a mental health day
  - Talk to manager/coach
  - Schedule recovery blocks
  - Reduce commitments

**System Response:**
- Red score triggers automatic alert in Slack/email
- Calendar recovery blocks automatically scheduled
- Burnout detected log added to /05-Reference/Blockers.md

### Card 3: Consistency

**What it shows:**
- Entries created this week (target: 7, one per day)
- Consistency percentage (7/7 = 100%)
- Comparison to last week (↑ more, ↓ less, → same)
- Streak (consecutive days journaled)

**How to interpret:**
- 100%: Perfect week, sustain this
- 75-99%: Good, normal rhythm
- 50-74%: Slipping, intentional (vacation?) or concerning
- <50%: Major gap, reconnect with journaling

**Streaks:**
- 7+ days: Habit forming
- 14+ days: Habit established
- 30+ days: Lifestyle integrated
- 365+ days: Remarkable commitment

### Card 4: Summaries

**What it shows:**
- Daily summaries (generated at 6 AM)
- Weekly summaries (generated Sunday 8 AM)
- Monthly summaries (generated 1st of month 8 AM)
- Each with status (✓ ready, ⏳ generating, ✗ failed)

**What summaries contain:**
- Narrative of your week/month
- Key themes (Career, Health, etc.)
- Top blockers and how you handled them
- Growth areas and improvements
- Recommendations for next period

**How to view:**
- Click "View" to read full summary
- Click "Share" to email or save
- Summaries stored in /04-Insights/ for future reference

### Card 5: Reports

**What it shows:**
- Date picker (select any month in the past)
- Export format buttons:
  - PDF: Professional, printable, email-friendly
  - HTML: Web-viewable, email-embeddable
  - DOCX: Microsoft Word, editable
  - JSON: Programmatic access, data export

**Available reports:**
- Monthly reports (any month, anytime)
- Quarterly reports (Q1/Q2/Q3/Q4)

**What reports contain:**
- Executive summary
- Mood trends and forecast
- Journaling consistency
- Key themes identified
- Top blockers and solutions
- Growth areas and recommendations
- Professional PDF styling with charts

**How to download:**
1. Select month using date picker
2. Click desired format button
3. Browser downloads report to ~/Downloads/
4. File naming: report-{format}-{date}.{ext}

---

## Understanding Metrics

### Mood Score (1-10)

**Definition:** Your subjective well-being on a scale of 1-10

**How to track:**
- Daily: mention in voice journal or daily reflection ("feeling 7/10")
- Weekly: assess average for the week
- Manually: edit YAML frontmatter in markdown entries

**Interpretation:**
```
10: Peak state, everything going well
8-9: Thriving, energized, optimistic
6-7: Baseline good health, normal
4-5: Struggling, but managing
2-3: Difficult, need support
1: Crisis, emergency support needed
```

**Trends:**
- Upward trend (↑): Things improving, momentum building
- Downward trend (↓): Degrading, investigate blockers
- Flat (→): Stable, predictable

**What affects mood:**
- Sleep quality and quantity
- Exercise and movement
- Social connection
- Work satisfaction
- Health (physical and mental)
- Progress on goals
- Unresolved conflicts

### Consistency Score (Percentage)

**Definition:** Percentage of days in the week you journaled

**Calculation:** (Days journaled / 7) × 100

**Target:** 85%+ (5-6 days per week)

**Interpretation:**
```
100%: Journaling every single day
85-99%: Excellent, sustainable rhythm
70-84%: Good, minor slips
50-69%: Sporadic, habit weakening
<50%: Major gap, reconnect needed
```

**Why consistency matters:**
- Habit formation (requires ~66 days continuous)
- Mood pattern recognition (need multiple data points)
- Burnout detection (requires baseline for comparison)
- Blockers identification (patterns emerge over time)

**How to improve:**
- Journal same time daily (morning or evening)
- Lower barrier to entry (voice note, 2-min reflection)
- Schedule it (calendar reminder)
- Track streaks (gamify consistency)
- Reward milestones (7 days, 30 days, 365 days)

### Blocker Frequency

**Definition:** Number of times a specific blocker appears in your entries

**Top Blockers:** Most frequently mentioned obstacles

**Examples:**
- Meetings (too many, context switching)
- Unclear requirements (confusion, rework)
- Blocked by others (waiting for input)
- Self-doubt (impostor syndrome)
- Work-life balance (overwork, burnout)
- Communication issues (misunderstandings)

**How system tracks:**
- NLP extracts blockers from text
- Frequency counted across time period
- Patterns detected (e.g., more blockers on Mondays)
- Recommendations generated (address root causes)

**What to do:**
1. Identify top 3 blockers for the week
2. For each, ask: "What's the root cause?"
3. Create action item to address root cause
4. Track progress in /05-Reference/Blockers.md

### Theme Distribution

**Definition:** Percentage of journal entries focused on each theme

**Default themes:**
- Career: Work, projects, professional growth, leadership
- Health: Exercise, nutrition, sleep, physical/mental wellness
- Relationships: Family, friends, social connection, romantic
- Learning: New skills, curiosity, knowledge, growth
- Community: Volunteering, impact, contribution, service

**How to use:**
- Should be roughly balanced (15-25% each)
- If one theme dominates (>50%), may indicate imbalance
- Example: 60% Career, 10% Health = working too much, insufficient self-care

**What to do:**
- Review theme distribution monthly
- Identify if any theme is over/under-represented
- Intentionally shift focus next month if needed
- Set theme-specific goals to rebalance

---

## Receiving Alerts

### Alert Types

#### Alert 1: Daily Digest (Email)

**When:** 6 PM daily (configurable)

**What you receive:**
```
Subject: Personal Journaling Daily Digest - May 15, 2026

Content:
- Mood: 7/10 (↑ improving trend)
- Consistency: 6/7 entries this week (86%)
- Top blocker today: Meeting overload
- Daily summary: [AI-generated 2-3 sentence summary]
- Tomorrow's focus: [Recommendation based on today]
```

**How to disable:**
Edit `config/default.json`:
```json
{
  "daily_digest_enabled": false
}
```

#### Alert 2: Burnout Warning (Slack + Email)

**When:** Burnout score exceeds threshold (default: 80)

**Example:**
```
Burnout Alert - HIGH RISK
🚨 Your burnout risk is 85%

Risk factors:
- Mood: 3/10 (down from 6/10 last week)
- Blockers: 8 unique blockers mentioned
- Consistency: Skipped 2 days this week

Recommendations:
✓ Take a mental health day
✓ Talk to your manager about workload
✓ Schedule recovery time (blocked on calendar)

Recovery block scheduled: Tomorrow, 2-4 PM (Self-Care Time)
```

**Who receives it:**
- You (email)
- Slack channel (if configured)

**What system does automatically:**
1. Scores burnou risk in real-time
2. Sends alert when threshold exceeded
3. Creates "Recovery Block" calendar event (2 hours)
4. Logs alert in /05-Reference/Blockers.md

**How to respond:**
1. Acknowledge alert
2. Review burnout factors
3. Take at least one recommended action
4. Update blocker log with what you're doing

#### Alert 3: Anomaly Detection (Slack + Email)

**When:** Unusual mood drop detected (>2σ deviation)

**Example:**
```
Mood Anomaly Detected
⚠ Unusual mood change detected

Your mood: 2/10 today
Expected: 6/10 (based on 7-day average)
Difference: -4 points (significant change)

What might have triggered this?
- Major stressor or conflict?
- Sleep deprivation?
- Health issue?
- Bad news or event?

Suggested action:
- Journal about what happened
- Talk to someone you trust
- Check in with coach/therapist if available
```

**How to disable:**
Edit `config/default.json`:
```json
{
  "anomaly_detection_enabled": false
}
```

### Managing Alerts

#### Slack Webhook Configuration

**To add Slack alerts:**

1. Create Slack webhook (see INSTALLATION_GUIDE.md)
2. Add to config:
   ```json
   {
     "slack_webhook_url": "https://hooks.slack.com/...",
     "slack_enabled": true
   }
   ```

**Alert channels:**
- Send all alerts to #journaling channel
- Or create dedicated channel: #my-wellness-alerts
- Can also DM yourself (use personal webhook)

#### Email Configuration

**To change email recipient:**
```json
{
  "email_recipient": "your-email@example.com"
}
```

**To change alert frequency:**
```json
{
  "daily_digest_time": "18:00",  // 6 PM
  "weekly_digest_day": "sunday",
  "weekly_digest_time": "10:00"
}
```

#### Muting Alerts

**If alerts are too frequent:**

```json
{
  "burnout_alert_enabled": false,
  "anomaly_alert_enabled": false,
  "daily_digest_enabled": false
}
```

**But keep enabled for at least:**
- Monthly report (critical insights)
- Critical burnout (>90 risk score)

---

## Generating Reports

### Monthly Reports

**Automatic generation:** 1st of every month at 9:00 AM

**What's included:**
- Executive summary (AI-written)
- Mood metrics (average, trend, forecast)
- Consistency metrics (entries, streak)
- Key themes (with percentages)
- Top blockers (with frequency)
- Growth areas (AI-identified)
- Recommendations (data-driven)
- Professional PDF styling with charts

**Email delivery:**
- Sent automatically to configured email
- PDF attachment (1-2 MB)
- Can also download from dashboard anytime

**How to generate on-demand:**

```bash
# Via CLI
python -m src.main --generate-report --month 2026-04-01 --format pdf

# Via dashboard
1. Open http://localhost:5000/dashboard
2. Go to "Reports" card
3. Select month with date picker
4. Click "PDF" or "HTML" or "DOCX" or "JSON"
5. Browser downloads report

# Via API
curl -X POST http://localhost:5000/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"month": "2026-04-01", "formats": ["pdf", "html"]}'
```

### Quarterly Reports

**Automatic generation:** 1st of each quarter (Jan 1, Apr 1, Jul 1, Oct 1) at 9:00 AM

**What's included:**
- Quarterly overview (3-month snapshot)
- Aggregated trends (mood, consistency, themes)
- Sustained patterns (what's consistent across 3 months)
- Major milestones and achievements
- Quarter-over-quarter comparison
- Recommendations for next quarter
- Professional multi-page PDF

**How to generate on-demand:**

```bash
# Via dashboard
1. Select April 1 (for Q2)
2. Check "Quarterly" option
3. Click "PDF"

# Via CLI
python -m src.main --generate-report --quarter Q2 --year 2026 --format pdf

# Via API
curl -X POST http://localhost:5000/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"month": "2026-04-01", "quarterly": true, "formats": ["pdf"]}'
```

### Export Formats Explained

#### PDF
**Best for:** Printing, sharing, formal reviews

**Content:**
- Professional styling with company branding
- Charts embedded as images
- Page breaks for long reports
- Printable format (8.5" × 11")

**File size:** ~1-2 MB per report

**How to use:**
- Print and file
- Email to manager/coach
- Share in team presentations
- Archive for year-end review

#### HTML
**Best for:** Email, web viewing, quick preview

**Content:**
- Web-rendered version
- Interactive tooltips on charts
- Mobile-responsive design
- Inline CSS (no external dependencies)

**File size:** ~500 KB per report

**How to use:**
- Email to yourself (paste content in email body)
- Open in browser
- Share via link (if on web server)
- Convert to PDF using browser "Print to PDF"

#### DOCX
**Best for:** Editing, collaboration, MS Word users

**Content:**
- Native Microsoft Word format
- Fully editable text
- Charts as embedded objects
- Professional formatting

**File size:** ~2-3 MB per report

**How to use:**
- Edit in Microsoft Word
- Collaborate with team
- Add comments and notes
- Export to other formats

#### JSON
**Best for:** Programmatic access, data analysis

**Content:**
- Structured data format
- Raw numbers and metrics
- Full data model (no truncation)
- Machine-readable

**File size:** ~200 KB per report

**How to use:**
- Import to analytics tool
- Build custom visualizations
- Feed to external dashboards
- Archive for compliance

---

## Advanced Features

### Feature 1: Vector Search

**What it does:** Find relevant entries using semantic similarity (not keyword matching)

**Example:**
```bash
# Search for "career growth" (even if entry says "professional development")
python -m src.main --search "how to advance my career"

# Result: All entries about career development, even if using different words
```

**How it works:**
- Converts your search query to a vector embedding
- Compares to embeddings of all vault entries
- Returns most similar entries (by meaning, not keywords)
- Better than keyword search for capturing intent

### Feature 2: Predictive Mood Forecasting

**What it does:** Predicts your mood 7 days in advance based on patterns

**How to view:**
1. Open dashboard → Mood Trends card
2. Look at trend line extending into future
3. Shows 7-day forecast with confidence interval

**How it works:**
- Analyzes 30-day mood history
- Detects patterns (weekly, day-of-week, seasonal)
- Fits linear regression model
- Forecasts with ±1.5 confidence interval

**Interpretation:**
- Solid blue line: High confidence forecast
- Dotted blue line: Lower confidence (high variability)
- Can change based on recent data

### Feature 3: Correlation Analysis

**What it does:** Find what's correlated with your mood

**Example:**
```
Correlations with Mood:
- Blocker frequency: -0.73 (strong negative)
  → More blockers = lower mood
- Sleep hours: +0.62 (moderate positive)
  → More sleep = higher mood
- Exercise minutes: +0.58 (moderate positive)
  → More exercise = higher mood
- Meeting hours: -0.45 (moderate negative)
  → More meetings = lower mood
```

**How to view:**
1. Open dashboard → Advanced Analytics card
2. Scroll to "Correlation Heatmap"
3. See all relationships visualized

**What to do:**
- Identify top positive correlations (do more of these)
- Identify top negative correlations (reduce these)
- Use for targeted habit changes

### Feature 4: Theme Analysis

**What it does:** Show how your themes evolve over time

**Example:**
```
Theme Distribution
Month 1: Career 60%, Health 10%, Relationships 20%, Learning 10%
Month 2: Career 45%, Health 25%, Relationships 20%, Learning 10%
Month 3: Career 35%, Health 35%, Relationships 20%, Learning 10%

Trend: Successfully rebalancing from work-focused to health-focused
```

**How to view:**
1. Open dashboard → Advanced Analytics
2. Scroll to "Theme Distribution"
3. See stacked bar chart over time

**What to do:**
- Identify imbalanced themes
- Set intentional theme goals ("30% Health next month")
- Track progress month-to-month

### Feature 5: Custom Exports

**What it does:** Export your vault to other formats

**Available exports:**
- Markdown (readable text)
- HTML (web archive)
- JSON (structured data)
- PDF (printable)
- DOCX (editable)

**How to export:**

```bash
# Export all entries to a single JSON file
python -m src.main --export-format json --output ~/Desktop/journal-backup.json

# Export to Markdown (one file per entry)
python -m src.main --export-format markdown --output ~/Desktop/journal-markdown/

# Export to PDF (entire vault as single PDF)
python -m src.main --export-format pdf --output ~/Desktop/journal-archive.pdf
```

---

## FAQ & Tips

### FAQ

**Q: How often should I journal?**
A: Target 5-7 days per week (70%+ consistency). Even 1-2 minute voice notes count.

**Q: What mood score is "good"?**
A: 6-7 is healthy baseline. 8-10 is thriving. Below 5 indicates stress/struggle.

**Q: Will my data be backed up if my computer crashes?**
A: Yes, if Google Drive sync is enabled. Every 30 minutes (configurable).

**Q: Can I access my vault from multiple devices?**
A: Currently local-only. Multi-device support is a Phase 6 feature.

**Q: How private is this system?**
A: Completely private. All data stays local. Google backup is optional.

**Q: Can I delete an entry?**
A: Yes, but data is immutable by design. Archive old entries instead (automatic after 30 days).

**Q: What if I miss a day of journaling?**
A: No penalty. System tolerates gaps. Just pick back up the next day.

**Q: How do I export my data if I want to switch systems?**
A: Use JSON export. Full data export with all metadata.

**Q: Are there templates for voice journals?**
A: Yes, built-in reflection templates by theme. Customize in config.

**Q: Can I share my insights with others?**
A: Yes, via PDF/HTML reports. Or export specific entries as Markdown.

### Tips

**Tip 1: Find Your Time**
- Morning person: Journal first thing (before phone)
- Evening person: Journal before bed
- Lunch person: Journal midday for perspective
- Find your natural rhythm and stick with it

**Tip 2: Lower the Barrier**
- Voice is faster than typing (1 min = 100 words)
- Can journal while exercising, walking, driving
- 2-minute voice notes count as valid entries

**Tip 3: Use Themes for Intention**
- Filter by theme when searching
- Set theme-based goals monthly
- Balance overloaded themes intentionally

**Tip 4: Review Patterns Monthly**
- Spend 15 min reviewing monthly summary
- Identify what's helping (repeat it)
- Identify what's hurting (change it)
- This is where insights become action

**Tip 5: Act on Alerts**
- Burnout alert = pause and reflect
- Anomaly alert = journal about what happened
- Blockers list = pick one to solve each week
- Alerts are gifts, not failures

**Tip 6: Use Dashboard Weekly**
- Quick check-in every Sunday
- Compare to last week
- Plan next week based on trends
- Celebrate progress

**Tip 7: Archive Strategically**
- Move entries >30 days old to Archive folder
- Keeps active vault lean and fast
- But keeps history intact for searching
- Can export full archive to backup anytime

**Tip 8: Link Related Entries**
- Use [[date - title]] to cross-reference
- Links create visual map of your thinking
- Obsidian graph view shows your thought network
- Helps identify deeper patterns

**Tip 9: Customize Reflection Prompts**
- Edit config to add custom themes
- Add personal prompts for weekly reviews
- Match system to your values and goals

**Tip 10: Use Reports for Accountability**
- Share monthly report with coach/mentor
- Use quarterly report for performance review
- Print annual report for reflection
- Reports show progress over time

---

## Getting Help

**Dashboard not loading?**
- Check Ollama is running: `ollama list`
- Check Flask is running: `python -m src.main --serve`
- Check port 5000 is available: `lsof -i :5000`

**Missing entries in vault?**
- Refresh Obsidian (Cmd+R)
- Check latest entries: `ls -la ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/ | tail`
- Check logs: `tail -f logs/`

**Alerts not arriving?**
- Check email configuration: `cat config/default.json | grep email`
- Check Slack webhook URL is valid
- Check Google credentials: `ls ~/.config/personal-journaling/`

**Report generation failed?**
- Check Gemma4 is available: `ollama list | grep gemma`
- Check disk space: `df -h`
- Check logs: `tail -f logs/reports.log`

**For more help:**
- Read ARCHITECTURE.md for system design
- Read INSTALLATION_GUIDE.md for setup troubleshooting
- Check GitHub Issues for known problems
- See COMPONENT_GUIDE.md for detailed feature documentation

---

Enjoy your journaling practice. This system is here to serve your growth and well-being.

