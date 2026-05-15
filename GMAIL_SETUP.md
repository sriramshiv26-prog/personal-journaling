# Gmail Integration Setup (Phase 3B)

Send weekly journal digests to your email automatically via Gmail API.

## Prerequisites

- Google Account
- Google Cloud Project (free)
- Gmail API enabled

## Setup Steps

### 1. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project: "Personal Journaling"
3. Enable the Gmail API:
   - Search for "Gmail API"
   - Click Enable

### 2. Create OAuth 2.0 Credentials

1. In Google Cloud Console, go to **Credentials** (left menu)
2. Click **Create Credentials** → **OAuth client ID**
3. If prompted, set up an OAuth consent screen first:
   - User type: External
   - Fill in basic information (app name, user support email, developer email)
   - Click Save and Continue (scopes page)
   - Add scope: `https://www.googleapis.com/auth/gmail.send`
   - Click Save and Continue
4. Back to OAuth client creation:
   - Application type: Desktop application
   - Click Create
5. Download the credentials JSON file

### 3. Save Credentials Locally

```bash
mkdir -p ~/.config/personal-journaling/
cp ~/Downloads/client_secret_*.json ~/.config/personal-journaling/credentials.json
```

### 4. First-Time Authorization

On first call to `send_weekly_digest_gmail()`, the system will:
1. Open a browser window for authorization
2. Ask you to log in to your Google account
3. Request permission to send emails on your behalf
4. Save the authorization token to `~/.config/personal-journaling/token.json`

This only happens once. Token is reused for subsequent sends.

## Usage

### Send Weekly Digest

```python
from src.exporters import EmailExporter
from datetime import date

exporter = EmailExporter(vault_path)
week_ending = date(2026, 5, 18)

# Send to your own email (auto-detected)
exporter.send_weekly_digest_gmail(week_ending)

# Send to custom email
exporter.send_weekly_digest_gmail(week_ending, recipient_email='other@example.com')

# Send with AI insights
exporter.send_weekly_digest_gmail(
    week_ending,
    insights_text="Great week! Focus on productivity increased by 30%."
)
```

### In PersonalJournalingSystem

```python
from src.exporters import EmailExporter
from src.insights_llm import InsightGenerator

system = PersonalJournalingSystem()
exporter = EmailExporter(system.vault.vault_path)
insight_gen = InsightGenerator(system.vault.vault_path, system.llama_client)

# Generate insights + send email
week_ending = date(2026, 5, 18)
insights = insight_gen.generate_weekly_insights(days=7)
exporter.send_weekly_digest_gmail(week_ending, insights_text=insights)
```

## Email Content

The digest includes:

| Section | Content |
|---------|---------|
| Header | Week dates and timestamp |
| Mood Summary | Average mood (X/10), trend (improving/stable/declining) |
| Themes | Top themes for the week |
| Insights | AI-generated (if provided) |
| Styling | Professional HTML with colors and formatting |

## Troubleshooting

### "Credentials file not found"

Verify file exists:
```bash
ls ~/.config/personal-journaling/credentials.json
```

If missing, re-download from Google Cloud Console and copy to correct location.

### "Gmail API requires google-auth-oauthlib"

Install dependencies:
```bash
pip install google-auth-oauthlib google-auth-httplib2
```

Or with uv:
```bash
uv pip install google-auth-oauthlib google-auth-httplib2
```

### "Authorization failed" or "Invalid credentials"

The token may be expired or revoked. Delete the token and re-authorize:
```bash
rm ~/.config/personal-journaling/token.json
# Next send will trigger browser auth again
```

### "Too many recipients" error

Gmail has rate limits. Space sends at least 1 minute apart for reliability.

## Cost

**Gmail API sending: FREE**

- Unlimited outbound emails to your own account
- No quotas for personal use
- No credit card required

## Security Notes

- Credentials file (`credentials.json`) is sensitive — don't commit to git
- Token file (`token.json`) stores only the OAuth token, not your password
- Add to `.gitignore`:
  ```
  ~/.config/personal-journaling/
  ```
- Scopes are limited to `gmail.send` only (can't read mail, etc.)

## Rate Limits

Gmail API limits:
- 250 requests/user/day (plenty for daily sends)
- 100 concurrent connections (not a concern for personal use)
- Re-authentication required every ~1 hour (handled automatically)

## Next Steps

After Gmail integration is working, consider:
1. Schedule weekly sends via cron or scheduler
2. Add email template customization
3. Add attachment support (monthly PDF reports)
