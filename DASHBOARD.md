# Personal Journaling Dashboard — Phase 4.2-4.5

Real-time web visualization of journaling analytics, burnout metrics, mood trends, consistency tracking, advanced analytics, and AI-powered summaries.

## Quick Start

### Run the Dashboard

```bash
# Install dependencies (if not already installed)
pip install -r requirements.txt

# Start dashboard server on localhost:5000
python src/dashboard_server.py

# Or with custom options
python src/dashboard_server.py --port 8000 --host 0.0.0.0  # External access
python src/dashboard_server.py --debug                      # Debug mode
```

### Access the Dashboard

Open your browser and navigate to:
- Local: `http://localhost:5000/dashboard`
- Remote: `http://<server-ip>:5000/dashboard`

The dashboard auto-refreshes data every 5 minutes.

---

## Dashboard Overview

### 1. Burnout Risk Card

**What it shows:**
- Burnout risk score (0-100)
- Risk level: Low / Medium / High / Critical
- Contributing factors with individual scores
- Personalized recommendations

**Thresholds:**
- Alert: Score > 60 (yellow warning)
- Recovery: Score > 75 (red critical warning)

**When to use:**
- Monitor daily burnout trends
- Get early warnings before critical burnout
- Identify specific stress factors
- Follow recommendations for recovery

**Example:**
```
Risk Score: 72/100
Risk Level: HIGH
Contributing Factors:
  - Work Overload: 35 points
  - Sleep Deprivation: 37 points
Recommendations:
  - Take vacation or break
  - Improve sleep schedule (8+ hours)
```

---

### 2. Mood Insights Card

**What it shows:**
- 30-day mood history (line chart)
- 7-day mood forecast (dashed line)
- Current mood rating (1-10)
- Trend direction: Improving / Stable / Declining
- Average, min, max mood values

**Trend indicators:**
- 📈 Improving: Mood increasing over time
- ➡️ Stable: Consistent mood
- 📉 Declining: Mood decreasing

**When to use:**
- Identify mood patterns and cycles
- Correlate mood with life events
- Predict upcoming mood changes
- Understand weekly mood fluctuations

**Example:**
```
Current Mood: 8/10
30-Day Average: 7.2/10
Range: 5-9
Trend: Improving (R² = 0.85)
```

---

### 3. Journaling Consistency Card

**What it shows:**
- Consistency percentage (past 30 days)
- Total entries this month
- Days journaled (vs days inactive)
- Current streak (consecutive days)
- Visual progress bar

**Thresholds:**
- Alert: Consistency < 50% (blue info)
- Target: 60-80% (good)
- Excellent: 80%+ (very good)

**When to use:**
- Track journaling habits
- Maintain habit streaks
- Identify low-motivation periods
- Get reminders to journal more

**Example:**
```
Consistency: 82%
Entries This Month: 24
Days Active: 25/30
Current Streak: 7 days 🔥
```

---

### 4. Top Blockers Card

**What it shows:**
- Most frequent blockers (top 5)
- Frequency count for each blocker
- Total unique blockers identified
- Average blockers per day

**When to use:**
- Identify recurring challenges
- Prioritize problem-solving efforts
- Track blocker trends over time
- Understand stress sources

**Example:**
```
Work Stress: 12x
Communication: 8x
Time Management: 5x
Health Issues: 4x
Financial Concerns: 3x
```

---

### 5. Detected Anomalies Card

**What it shows:**
- Total anomalies detected
- Breakdown by severity (high/medium/low)
- Recent anomalies with context
- Date when anomaly occurred

**Severity levels:**
- High: Significant pattern change
- Medium: Noticeable deviation
- Low: Minor variation

**When to use:**
- Spot unusual patterns
- Get early warnings of changes
- Understand what triggered anomalies
- Track recovery from anomaly events

**Example:**
```
Total Detected: 3

Mood Drop (High) - 2026-05-14
  Context: Sudden 5-point mood drop after meeting

Blocker Spike (Medium) - 2026-05-13
  Context: Work stress increased 3x
```

---

## API Reference

The dashboard pulls data from REST endpoints. You can use these directly for integrations.

### Base URL
```
http://localhost:5000/api/dashboard
```

### Endpoints

#### GET `/api/dashboard/summary`
Returns complete dashboard summary (all sections).

**Response:**
```json
{
  "timestamp": "2026-05-14T15:30:00.000Z",
  "burnout": {...},
  "mood": {...},
  "blockers": {...},
  "consistency": {...},
  "anomalies": {...}
}
```

---

#### GET `/api/dashboard/burnout`
Returns burnout assessment data.

**Response:**
```json
{
  "risk_score": 72.0,
  "risk_level": "high",
  "contributing_factors": ["Work overload", "Sleep deprivation"],
  "factor_scores": {
    "work": 35.0,
    "sleep": 37.0
  },
  "recommendations": ["Take vacation", "Improve sleep"],
  "threshold_alert": true,
  "threshold_recovery": false
}
```

---

#### GET `/api/dashboard/mood`
Returns mood history and forecast.

**Response:**
```json
{
  "history": [
    {"date": "2026-05-01", "mood": 6},
    {"date": "2026-05-02", "mood": 7},
    ...
  ],
  "forecast": [
    {"date": "2026-05-15", "mood": 7.5, "confidence": 0.85},
    ...
  ],
  "trend": "improving",
  "current_mood": 8,
  "average_mood": 7.2,
  "min_mood": 5,
  "max_mood": 9
}
```

---

#### GET `/api/dashboard/blockers`
Returns blocker frequency analysis.

**Response:**
```json
{
  "top_blockers": [
    {"name": "work stress", "frequency": 12},
    {"name": "communication", "frequency": 8},
    ...
  ],
  "total_unique_blockers": 14,
  "average_blockers_per_day": 2.5
}
```

---

#### GET `/api/dashboard/consistency`
Returns journaling consistency metrics.

**Response:**
```json
{
  "consistency_percentage": 82.0,
  "entries_this_month": 24,
  "days_journaled": 25,
  "current_streak": 7,
  "threshold_alert": false
}
```

---

#### GET `/api/dashboard/anomalies`
Returns detected anomalies.

**Response:**
```json
{
  "total_anomalies": 2,
  "by_type": {
    "mood_drop": [
      {
        "type": "mood_drop",
        "severity": "high",
        "date": "2026-05-14",
        "context": "Sudden mood drop"
      }
    ],
    "blocker_spike": [...]
  },
  "severity_distribution": {
    "high": 1,
    "medium": 1,
    "low": 0
  },
  "anomalies": [...]
}
```

---

#### GET `/api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-05-14T15:30:00.000Z"
}
```

---

## Integration Examples

### Embed in Custom App

```python
from src.main import PersonalJournalingSystem
from src.dashboard_api import DashboardAPI

# Initialize system and dashboard
system = PersonalJournalingSystem()
dashboard = DashboardAPI(system)

# Run on specific port
dashboard.run(host='0.0.0.0', port=8000)
```

### Fetch Dashboard Data Programmatically

```python
import requests

# Get complete summary
response = requests.get('http://localhost:5000/api/dashboard/summary')
data = response.json()

# Access specific metrics
burnout_score = data['burnout']['risk_score']
mood_trend = data['mood']['trend']
consistency = data['consistency']['consistency_percentage']

print(f"Burnout: {burnout_score}/100")
print(f"Mood trend: {mood_trend}")
print(f"Consistency: {consistency}%")
```

### Export Dashboard Data to File

```python
import requests
import json
from datetime import datetime

response = requests.get('http://localhost:5000/api/dashboard/summary')
data = response.json()

# Save to file
timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
with open(f'dashboard_{timestamp}.json', 'w') as f:
    json.dump(data, f, indent=2)
```

---

## Deployment

### Local Development

```bash
python src/dashboard_server.py --debug
```

Runs on `http://localhost:5000` with hot-reload enabled.

---

### Production (Linux/Mac)

#### Using Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 'src.dashboard_server:create_app()'

# Or with systemd (create /etc/systemd/system/journaling-dashboard.service)
[Unit]
Description=Personal Journaling Dashboard
After=network.target

[Service]
User=your_user
WorkingDirectory=/path/to/personal-journaling
ExecStart=/usr/bin/gunicorn -w 4 -b 127.0.0.1:5000 'src.dashboard_server:create_app()'
Restart=always

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start journaling-dashboard
sudo systemctl enable journaling-dashboard  # Auto-start on boot
```

---

#### Using Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "src/dashboard_server.py", "--host", "0.0.0.0"]
```

Build and run:
```bash
docker build -t journaling-dashboard .
docker run -p 5000:5000 -v ~/.config/personal-journaling:/root/.config/personal-journaling journaling-dashboard
```

---

#### Using Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name journaling.example.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Troubleshooting

### Dashboard not loading

1. Check server is running:
```bash
curl http://localhost:5000/api/health
```

2. Check logs for errors:
```bash
python src/dashboard_server.py --debug
```

3. Verify Obsidian vault exists:
```bash
ls -la ~/Obsidian\ Vaults/Personal/
```

---

### Data not updating

1. Ensure journaling entries exist:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
entries = s.vault.get_entries(period_days=30)
print(f'Found {len(entries)} entries')
"
```

2. Check mood/blocker data:
```bash
python -c "
from src.main import PersonalJournalingSystem
s = PersonalJournalingSystem()
moods = s._extract_mood_history(days=30)
print(f'Mood history: {moods}')
"
```

---

### Port already in use

```bash
# Find process using port 5000
lsof -i :5000

# Or use different port
python src/dashboard_server.py --port 8000
```

---

## Performance Tips

### Large Vaults (1000+ entries)

- Use archive strategy in config
- Limit analysis to 30-60 days
- Run heavy analysis at off-peak hours
- Consider caching API responses

### Slow Network

- Dashboard auto-refreshes every 5 minutes (configurable)
- Requests timeout after 30 seconds
- Check network connectivity: `curl http://localhost:5000/api/health`

---

## Browser Compatibility

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (responsive design)

**Note:** Dashboard uses modern JavaScript (ES6+). Older browsers may not work.

---

## Customization

### Adjust Auto-Refresh Interval

Edit `dashboard.html`, find this line:
```javascript
const interval = setInterval(fetchDashboardData, 300000);  // 5 minutes
```

Change `300000` to desired milliseconds:
- 60000 = 1 minute
- 120000 = 2 minutes
- 600000 = 10 minutes

---

### Change Color Scheme

Edit `dashboard.html` CSS section to customize:
```css
body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
```

Or modify card background:
```css
.card {
    background: white;  /* Change this color */
}
```

---

### Add New Chart

1. Add endpoint to `src/dashboard_api.py`
2. Add chart component to `dashboard.html`
3. Use Plotly.js for rendering

Example:
```python
@self.app.route('/api/dashboard/custom', methods=['GET'])
def get_custom_data():
    # Your logic here
    return jsonify(data), 200
```

---

## Smart Summaries (Phase 4.4)

AI-generated daily, weekly, and monthly summaries of your journaling entries using Gemma4 LLM reasoning. Automatically synthesizes entry text with metadata to create narrative summaries, themes, and recommendations.

### What's Included

**Smart Summaries Card**
- Period selector: Switch between daily, weekly, monthly summaries
- AI-generated summaries tailored to each time period
- Theme extraction and display
- Recommendations for action
- Model indicator (Gemma4 vs Template fallback)

### Summary Types

**1. Daily Summary** (6 AM scheduled)
- **Length:** 2-3 line synthesis
- **Content:** Today's entry synthesis + mood/blockers/themes
- **Includes:**
  * Key emotion or outcome
  * Notable accomplishments or challenges
  * Insight connecting to weekly context
- **Example:**
  ```
  Productive day working on feature X. Overcame resource constraints
  through clever workaround. Strong mood and good energy.
  ```

**2. Weekly Summary** (Sundays 8 AM scheduled)
- **Length:** 1-2 paragraphs
- **Content:** 7 days of entries + analytics context from Phase 4.3
- **Includes:**
  * Overall mood trajectory and key themes
  * Major wins and blockers from the week
  * Mood trend (improving/declining/stable)
  * Specific recommendations for next week
  * Connection to detected patterns
- **Example:**
  ```
  Started strong Monday but energy dipped mid-week around time management
  challenges. Strong finish Friday-Sunday. Key themes: productivity, growth.
  Recommendations: Block 2h deep work time daily, weekly blocker review.
  ```

**3. Monthly Summary** (1st of month 8 AM scheduled)
- **Length:** Extended narrative (3+ paragraphs)
- **Content:** 28-31 days + full monthly analytics
- **Includes:**
  * Month-long mood trajectory and growth assessment
  * Key themes and identified growth areas
  * Mood arc description (Low → High, etc.)
  * Productivity patterns and breakthrough moments
  * Leadership and resilience growth assessment
- **Example:**
  ```
  Month showed strong growth trajectory with mood improving 15%. Three clear
  phases: low energy weeks 1-2, stability week 3, breakthrough week 4.
  Key theme: overcoming perfectionism through delegation.
  Growth areas: Delegation confidence, proactive management, preventive stress.
  ```

### Scheduling & Delivery

**Scheduled Execution:**
- **Daily:** 6:00 AM every day
- **Weekly:** 8:00 AM every Sunday
- **Monthly:** 8:00 AM on the 1st of each month

**Delivery Channels** (configurable in config.json):
- **Email:** HTML-formatted summaries sent via Gmail
- **Slack:** Message blocks posted to configured webhook
- **Calendar:** All-day events with summary in description

### Configuration

In `config/default.json`:

```json
{
  "summaries_enabled": true,
  "summaries_delivery_methods": ["email", "slack", "calendar"],
  "summaries_daily_time": "06:00",
  "summaries_weekly_time": "08:00",
  "summaries_weekly_day": "sunday",
  "summaries_monthly_time": "08:00",
  "summaries_template_fallback_enabled": true,
  "gemma4_model": "gemma4:26b-a4b"
}
```

**Configuration Options:**
- `summaries_enabled`: Toggle all summaries on/off (true/false)
- `summaries_delivery_methods`: Array of channels [email, slack, calendar]
- `summaries_daily_time`: Time for daily execution (24-hour format)
- `summaries_weekly_time`: Time for weekly execution
- `summaries_weekly_day`: Day for weekly summary (sunday, monday, etc.)
- `summaries_monthly_time`: Time for monthly execution
- `summaries_template_fallback_enabled`: Use template summaries if Gemma4 unavailable
- `gemma4_model`: Model to use for LLM reasoning

### API Endpoint

```
GET /api/dashboard/summaries
```

**Response Structure:**
```json
{
  "timestamp": "2026-05-15T10:00:00.000Z",
  "daily": {
    "summary": "Productive day working on feature X...",
    "themes": ["productivity", "problem-solving"],
    "model": "gemma4:26b-a4b",
    "confidence": 0.85,
    "has_entry": true
  },
  "weekly": {
    "summary": "Week with improving trend...",
    "themes": ["productivity", "growth", "consistency"],
    "recommendations": ["Block deep work time", "Weekly reflection"],
    "model": "gemma4:26b-a4b",
    "has_data": true
  },
  "monthly": {
    "summary": "Month showed strong progress...",
    "key_themes": ["delegation", "growth", "resilience"],
    "mood_arc": "Low → Stable → Breakthrough",
    "growth_areas": ["Delegation confidence", "Proactive management"],
    "model": "gemma4:26b-a4b",
    "has_data": true
  }
}
```

### Frontend Integration

**Summaries Card Component**
- Period buttons (Daily/Weekly/Monthly) for easy switching
- Expandable details showing themes and recommendations
- Model indicator showing whether Gemma4 or template was used
- Responsive design on mobile/tablet
- Empty state message if no summaries available

### Data Requirements

- **Daily:** At least 1 entry required
- **Weekly:** At least 1 entry (generates best-effort summary)
- **Monthly:** At least 7 entries (generates best-effort summary)

If insufficient data, summaries still generate but may be less detailed.

### AI Model

**Gemma4 26B-A4B Integration**
- Uses local Ollama inference (no external APIs)
- Few-shot prompting for structured output
- Falls back to template summaries if unavailable
- Prompt includes entry text + Phase 4.3 analytics context for richer summaries

**Template Fallback**
When Gemma4 unavailable:
- Generates summaries from entry structure and metadata
- Extracts themes directly from entry
- Uses analytics context for recommendations
- Still provides useful daily/weekly/monthly insights

### Example Usage

**Access summaries programmatically:**
```python
import requests

response = requests.get('http://localhost:5000/api/dashboard/summaries')
summaries = response.json()

# Get daily summary
daily = summaries['daily']['summary']
daily_themes = summaries['daily']['themes']

# Get weekly summary with recommendations
weekly = summaries['weekly']['summary']
recommendations = summaries['weekly']['recommendations']

# Get monthly growth assessment
monthly = summaries['monthly']['summary']
growth_areas = summaries['monthly']['growth_areas']
```

### Troubleshooting

**"Summaries available after generating..."**
- Summaries are auto-generated on schedule
- Check that scheduled time has passed
- Verify summaries_enabled is true in config
- Check logs: `python src/main.py` with debug mode

**"Gemma4 not available" (template summaries shown)**
- Gemma4 model is not installed or not running
- Solution: Install Ollama and run `ollama pull gemma4:26b-a4b`
- Fallback: Template summaries still useful but less personalized

**No summaries appearing**
- Check scheduled time hasn't passed yet
- Verify journaling entries exist
- Enable debug logging to see schedule execution
- Test manually: `python -c "from src.main import PersonalJournalingSystem; s = PersonalJournalingSystem(); s.schedule_daily_summary()"`

---

## Advanced Analytics (Phase 4.3)

The dashboard includes an Advanced Analytics card that provides deeper insights into your journaling patterns through correlation analysis, pattern detection, and AI-powered reasoning.

### What's Included

**1. Correlation Analysis**
- Analyzes relationships between mood, blockers, and journaling consistency
- Shows correlation strength: Strong (±0.7+), Moderate (±0.5+), Weak (±0.3+), Very Weak
- Displays p-values for statistical significance (p < 0.05 = significant)
- Relationships analyzed:
  * Mood vs. Blockers: How blockers affect your mood
  * Mood vs. Consistency: How consistent journaling impacts mood
  * Blockers vs. Consistency: How blockers affect journaling habits

**2. Pattern Detection**
- **Weekly Cycles:** Identifies best and worst days of the week for mood
  * Shows average mood by day (Monday-Sunday)
  * Example: "Best day: Saturday, Worst day: Monday"
- **Monthly Patterns:** Detects trends across the month (Week 1-4)
- **Trend Analysis:** Linear regression showing overall direction
  * Improving: Positive slope with statistical significance
  * Declining: Negative slope indicating downward trend
  * Stable: Flat trend with no significant change
  * Includes R² score showing trend fit quality

**3. AI-Powered Insights**
- Uses Gemma4 26B-A4B local LLM for reasoning
- Generates actionable insights from detected patterns
- Falls back to template insights if model unavailable
- Includes:
  * Key insights (2-3 observations from correlations/patterns)
  * Recommendations (3-4 specific actions based on analysis)
  * Confidence level (High/Medium/Low)

### Data Requirements

- **Correlation Analysis:** Minimum 14 days of data required
- **Pattern Detection:** Minimum 21 days of data required (3+ weeks for meaningful cycles)
- Advanced analytics card displays "Insufficient data" if requirements not met

### API Endpoint

```
GET /api/dashboard/advanced
```

**Response Structure:**
```json
{
  "timestamp": "2026-05-14T12:34:56.789Z",
  "has_sufficient_data": true,
  "data_points": 30,
  "correlations": {
    "has_sufficient_data": true,
    "correlations": {
      "mood_vs_blockers": {
        "correlation": -0.65,
        "p_value": 0.003,
        "significant": true,
        "interpretation": "Moderate: mood decreases with blockers"
      },
      "mood_vs_consistency": {
        "correlation": 0.72,
        "p_value": 0.001,
        "significant": true,
        "interpretation": "Strong: mood increases with consistency"
      },
      "blockers_vs_consistency": {
        "correlation": -0.58,
        "p_value": 0.008,
        "significant": true,
        "interpretation": "Moderate: blockers decrease with consistency"
      }
    },
    "data_points": 30,
    "date_range": {
      "start": "2026-04-14",
      "end": "2026-05-14"
    }
  },
  "patterns": {
    "has_sufficient_data": true,
    "patterns": {
      "weekly_cycle": {
        "pattern_by_day": {
          "Monday": 6.5,
          "Tuesday": 6.8,
          "Wednesday": 7.2,
          "Thursday": 7.0,
          "Friday": 7.3,
          "Saturday": 8.1,
          "Sunday": 8.0
        },
        "best_day": "Saturday",
        "worst_day": "Monday",
        "difference": 1.6
      },
      "trend": {
        "direction": "improving",
        "slope": 0.042,
        "r_squared": 0.67,
        "significance": true,
        "interpretation": "Improving trend with R²=0.670"
      }
    },
    "data_points": 30
  },
  "insights": {
    "has_insights": true,
    "insights": [
      "Mood improves significantly on weekends (Saturday/Sunday)",
      "Consistent journaling correlates with better mood and fewer blockers",
      "Work-related blockers are the primary mood driver - focus on reducing them"
    ],
    "model": "gemma4:26b-a4b"
  }
}
```

### Interpretation Guide

**Correlation Strength:**
- **Strong (±0.7+):** Clear relationship, actionable insight
- **Moderate (±0.5+):** Meaningful pattern, worth investigating
- **Weak (±0.3+):** Possible trend, may be coincidence
- **Very Weak (<±0.3):** No clear relationship

**P-value (Statistical Significance):**
- **p < 0.05:** Statistically significant (likely real relationship)
- **p ≥ 0.05:** Not statistically significant (may be chance)

**Trend Direction:**
- **Improving:** Positive slope → mood is getting better over time
- **Declining:** Negative slope → mood is worsening over time
- **Stable:** Slope near zero → no clear trend

### Example Insights

**Scenario 1: Strong Mood-Consistency Correlation**
- Meaning: Journaling consistently helps your mood
- Action: Prioritize daily journaling entries (even brief ones)
- Expected impact: Better mood stability over time

**Scenario 2: Strong Negative Mood-Blockers Correlation**
- Meaning: Blockers directly drag down your mood
- Action: Focus on identifying and removing top blockers
- Expected impact: Mood improvement as blockers decrease

**Scenario 3: Clear Weekly Pattern (Weekend Better)**
- Meaning: Work-week causes more stress/blockers
- Action: Plan recovery activities for weekdays or stress management
- Expected impact: More consistent mood throughout the week

### Troubleshooting

**"Insufficient data for advanced analytics"**
- Need at least 14 days of journaling data
- Pattern detection requires 21+ days
- Solution: Continue logging entries; check back in 1-2 weeks

**"Gemma4 not available" (template insights shown)**
- Gemma4 model is not installed or not running
- Solution: Install Ollama and Gemma4 model (see SETUP.md)
- Fallback: Template insights are still useful but less personalized

**Unexpected correlations**
- Small sample size (< 30 days) can show false patterns
- Solution: Collect more data and recheck after 30+ days
- Note: P-values help identify statistical significance

---

## 7. Report Generation (Phase 4.5)

**What it does:**
Monthly and quarterly reports combining AI summaries, advanced analytics, and mood trends into professional PDF/DOCX/HTML/JSON documents.

**Features:**
- Automatic monthly reports (1st of month at 9:00 AM)
- Quarterly reports (1st of Q1/Q2/Q3/Q4 at 9:00 AM)
- On-demand report generation via UI or API
- Multiple export formats (PDF, HTML, DOCX, JSON)
- Email delivery with PDF attachments
- Optional Google Drive storage
- Optional Slack notifications

### Monthly Reports

Monthly reports synthesize data from Phase 4.4 summaries and Phase 4.3 analytics:

**Sections included:**
1. **Executive Summary** — AI-generated overview of the month
2. **Mood Metrics** — Average mood, trend direction (up/down/stable)
3. **Consistency** — Journaling entries count, consistency percentage
4. **Key Themes** — Top themes identified in entries (from Phase 4.4)
5. **Growth Areas** — Personal development focus areas
6. **Top Blockers** — Most frequent obstacles/challenges
7. **Recommendations** — Data-driven suggestions for next month

**Generated automatically:**
- Every 1st of month at 9:00 AM
- Emailed to configured recipient (default: sriramshiv26@gmail.com)
- Stored optionally in Google Drive

### Quarterly Reports

Quarterly reports aggregate and trend 3 months of data:

**Includes:**
- 3-month summaries consolidated
- Quarter-over-quarter trends
- Sustained patterns vs anomalies
- Blocker evolution over the quarter
- Major milestones and achievements
- Long-term recommendations

**Generated automatically:**
- 1st of January, April, July, October at 9:00 AM
- Formats: PDF, HTML (JSON/DOCX optional)

### On-Demand Report Generation

Generate reports anytime via the ReportsCard in the dashboard or via API.

#### Via Dashboard UI

1. Navigate to dashboard: `http://localhost:5000/dashboard`
2. Scroll to "Reports" card
3. Select month (defaults to current month)
4. Choose format: PDF, HTML, DOCX, or JSON
5. Click button — report downloads to browser

#### Via API

**Generate monthly report:**
```bash
curl -X POST http://localhost:5000/api/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "month": "2026-05-01",
    "formats": ["pdf", "html"]
  }'
```

**Response:**
```json
{
  "pdf": "<bytes — binary PDF content>",
  "html": "<string — HTML content>"
}
```

**For browsers:** The response streams the first requested format as a download.

**Example: Download PDF**
```javascript
const response = await fetch('/api/reports/generate', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    month: '2026-05-01',
    formats: ['pdf']
  })
});
const blob = await response.blob();
const url = window.URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'report-2026-05.pdf';
a.click();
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
  "reports_email_recipient": "sriramshiv26@gmail.com",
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

### Report Content

All reports include data from:
- **Phase 4.4 Summaries:** Daily/weekly/monthly summaries generated by Gemma4
- **Phase 4.3 Analytics:** Mood trends, blockers, consistency, correlations
- **Dashboard API:** Real-time metrics and aggregated insights

### API Reference

#### POST /api/reports/generate

Generate a report on-demand.

**Request:**
```json
{
  "month": "YYYY-MM-DD (e.g., 2026-05-01)",
  "formats": ["pdf", "html", "docx", "json"]
}
```

**Response:**
- PDF/DOCX: Binary file (streamed as download)
- HTML: HTML string
- JSON: JSON object with structured data

**Error responses:**
- 400: Invalid month or format
- 500: Generation failed

#### GET /api/reports/latest

Get metadata of the most recent report.

**Response:**
```json
{
  "month": "2026-05-01",
  "generated_at": "2026-05-01T09:15:30Z",
  "formats_available": ["pdf", "html"],
  "delivery_status": "delivered"
}
```

### Report Formats

**PDF**
- Professional styling with colors and spacing
- Single-page layout with sections
- Embeds charts and mood trend visualization
- Page breaks for long content
- Printable and shareable

**HTML**
- Email-friendly formatting
- Inline CSS styling
- Full content structure
- Embeds images as base64

**DOCX**
- Microsoft Word compatible
- Professional document structure
- Table formatting for metrics
- Heading hierarchy for navigation

**JSON**
- Structured data export
- Programmatic access
- Integration with other tools
- Raw metrics and summaries

### Troubleshooting

**"Weasyprint not available"**
- Weasyprint library is not installed
- Solution: `pip install weasyprint>=60.0`
- Note: Requires libffi and libpng system libraries (see SETUP.md)

**"No data for this month"**
- No journaling entries or analytics for the requested month
- Solution: Check data in Obsidian vault or wait for next month

**"Report generation timeout"**
- Report is taking too long (> 30 seconds)
- Solution: Check system resources and try again
- For monthly reports: usually < 5 seconds
- For quarterly reports: usually < 10 seconds

**"Email delivery failed"**
- Gmail API is not authenticated or rate-limited
- Solution: Re-authenticate Gmail integration (see Phase 3C docs)

---

## Version & Support

Dashboard version: 2.0.0 (Phase 4.2-4.5)
Last updated: 2026-05-15

For issues and feature requests:
- GitHub Issues: https://github.com/your-org/personal-journaling/issues
- Documentation: See SETUP.md and API_REFERENCE.md
