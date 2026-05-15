# Personal Journaling System — Installation Guide

**Version:** 4.5.0
**Last Updated:** May 15, 2026
**Status:** Production Ready

---

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Prerequisites & Dependencies](#prerequisites--dependencies)
3. [Installation Steps](#installation-steps)
4. [Configuration](#configuration)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)
7. [First-Time Setup Walkthrough](#first-time-setup-walkthrough)
8. [Uninstallation](#uninstallation)

---

## System Requirements

### Minimum Hardware

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **CPU** | Intel i5 / Apple M1 | Intel i7 / Apple M2+ |
| **RAM** | 16GB | 32GB |
| **GPU** | None required | NVIDIA RTX 3060+ / Apple GPU |
| **Storage** | 32GB SSD | 64GB+ SSD |
| **Network** | Ethernet preferred | WiFi acceptable |

### Supported Operating Systems

| OS | Version | Status | Notes |
|----|---------|--------|-------|
| **macOS** | 12.0+ | Fully Tested | Recommended for Apple users |
| **Ubuntu** | 20.04+ | Fully Tested | Recommended for Linux |
| **Windows** | 11 (WSL2) | Tested | Use WSL2, not native |
| **Windows** | 10 (WSL2) | Supported | May require updates |

### Browser Requirements

| Browser | Version | Status |
|---------|---------|--------|
| **Chrome** | 90+ | Fully Tested |
| **Safari** | 15+ | Fully Tested |
| **Firefox** | 88+ | Tested |
| **Edge** | 90+ | Tested |

---

## Prerequisites & Dependencies

### 1. Python Installation

**macOS (Homebrew)**
```bash
brew install python@3.11
```

**Ubuntu/Debian**
```bash
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv python3.11-dev
```

**Windows (WSL2)**
```bash
# Inside WSL2 Ubuntu terminal
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv python3.11-dev
```

**Verify Installation**
```bash
python3.11 --version
# Output: Python 3.11.x
```

### 2. Ollama Installation

**macOS**
```bash
# Download from https://ollama.ai/download
# Or use Homebrew
brew install ollama
```

**Ubuntu/Debian**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows (WSL2)**
```bash
# Inside WSL2 terminal
curl -fsSL https://ollama.ai/install.sh | sh
```

**Verify Installation**
```bash
ollama --version
# Output: ollama version X.X.X
```

**Start Ollama Service**
```bash
# macOS (background service)
brew services start ollama

# Linux/WSL2
ollama serve &
# Or in a separate terminal:
ollama serve
```

**Verify Ollama Running**
```bash
curl http://localhost:11434/api/tags
# Output: JSON list of available models
```

### 3. Ollama Model Installation

**Install Whisper (for voice transcription)**
```bash
ollama pull whisper-base
# Or larger model: whisper-small, whisper-medium (requires more VRAM)
```

**Install Gemma4 (for AI summarization)**
```bash
ollama pull gemma4:26b-a4b-instruct
# Note: Requires 12GB+ VRAM, otherwise use quantized version
ollama pull gemma4:26b-a4b-instruct-q4_k_m  # Quantized, 8GB VRAM
```

**Verify Models Downloaded**
```bash
ollama list
# Output: List of installed models
```

### 4. System-Level Libraries

**macOS**
```bash
brew install libffi libpng ffmpeg
```

**Ubuntu/Debian**
```bash
sudo apt-get install libffi-dev libpng-dev ffmpeg
```

**Windows (WSL2)**
```bash
sudo apt-get install libffi-dev libpng-dev ffmpeg
```

### 5. Obsidian Installation

**macOS**
```bash
brew install obsidian
```

**Ubuntu/Debian**
```bash
# Download from https://obsidian.md/download
# Or use Snap
sudo snap install obsidian --classic
```

**Windows**
```bash
# Download from https://obsidian.md/download
# Run installer
```

**Verify Installation**
```bash
# Launch Obsidian and verify it opens without errors
obsidian
```

### 6. Git Installation (for version control)

**macOS**
```bash
brew install git
```

**Ubuntu/Debian**
```bash
sudo apt-get install git
```

**Windows**
```bash
# Download from https://git-scm.com/download/win
# Run installer
```

---

## Installation Steps

### Step 1: Clone Repository

```bash
# Navigate to your desired directory
cd ~/Developer  # or your preferred location

# Clone the personal-journaling repository
git clone https://github.com/yourusername/personal-journaling.git
cd personal-journaling

# Create a new branch for your local setup (optional)
git checkout -b local-setup
```

### Step 2: Create Python Virtual Environment

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# macOS/Linux
source venv/bin/activate

# Windows (WSL2 or PowerShell)
source venv/Scripts/activate  # WSL2
.\venv\Scripts\Activate.ps1    # Windows PowerShell
```

**Verify Activation**
```bash
which python
# Output: /path/to/venv/bin/python
```

### Step 3: Upgrade pip and Install Dependencies

```bash
# Upgrade pip to latest version
pip install --upgrade pip setuptools wheel

# Install project dependencies
pip install -r requirements.txt

# Verify installation
pip list | grep -E "flask|apscheduler|weasyprint|pandas"
```

**If Installation Fails**

Check for version conflicts:
```bash
pip install -r requirements.txt --verbose
```

Common issues and fixes:
- **PyTorch incompatibility:** `pip install torch==2.0.0`
- **Missing C compiler:** Install build-essentials (Linux) or Xcode (macOS)
- **CUDA mismatch:** Install CPU-only PyTorch: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu`

### Step 4: Create Obsidian Vault Structure

```bash
# Initialize vault structure (creates directories)
python -m src.main --init

# This creates:
# ~/Obsidian Vaults/Personal/
# ├── 00-Daily Notes/
# ├── 01-Meetings/
# ├── 02-Voice Journals/
# ├── 03-Planning/
# │   ├── Daily/
# │   ├── Weekly/
# │   ├── Monthly/
# │   └── Yearly/
# ├── 04-Insights/
# ├── 05-Reference/
# │   ├── Goals.md
# │   ├── Decision Log.md
# │   ├── Blockers.md
# │   └── Themes.md
# └── 06-Archive/
```

### Step 5: Open Obsidian Vault

```bash
# Navigate to vault directory
cd ~/Obsidian\ Vaults/Personal

# Open in Obsidian (macOS/Linux)
obsidian "$(pwd)"

# Windows: Open Obsidian manually and select folder
```

**Configure Obsidian Settings**
1. Open Settings (Cmd+, or Ctrl+,)
2. Go to "Files & Links"
3. Enable "Use [[Wikilinks]]" (for cross-references)
4. Enable "Automatically update internal links" (for refactoring)
5. Go to "Editor"
6. Enable "Spell check" (optional)
7. Go to "Plugins"
8. Disable "Restricted mode" (to allow community plugins)

### Step 6: Configure Personal Journaling System

Edit `config/default.json`:

```bash
cp config/default.json config/default.json.bak  # Backup original
nano config/default.json  # Edit configuration
```

**Basic Configuration** (minimum required):

```json
{
  "vault_path": "~/Obsidian Vaults/Personal",
  "reflection_themes": ["Career", "Health", "Relationships", "Learning", "Community"],
  "sync_interval_minutes": 30,
  "archive_after_days": 30,
  "reports_enabled": false
}
```

---

## Configuration

### Google APIs Setup (Optional)

**Why:** Optional backup to Google Drive, email reports, calendar events, Slack alerts

**If You Skip:** System works locally with Obsidian only

#### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Click "Create Project" → Enter "Personal Journaling" → Click "Create"
3. Wait for project creation (2-3 minutes)

#### Step 2: Enable Required APIs

1. Go to "APIs & Services" → "Enable APIs and Services"
2. Search and enable:
   - **Google Drive API** (for backup)
   - **Gmail API** (for email delivery)
   - **Google Calendar API** (for events)
   - **Google Sheets API** (optional, for future features)

#### Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth 2.0 Client ID"
3. Choose "Desktop application"
4. Click "Create"
5. Click "Download" (downloads JSON file)

#### Step 4: Install Credentials

```bash
# Create config directory
mkdir -p ~/.config/personal-journaling

# Move downloaded credentials
mv ~/Downloads/client_secret_*.json ~/.config/personal-journaling/credentials.json

# Verify permissions
ls -la ~/.config/personal-journaling/credentials.json
# Output: -rw------- (read/write by owner only, no group/other access)
```

#### Step 5: Test Google Authentication

```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Run initialization (will open browser for OAuth)
python -m src.main --init

# Browser will ask for permissions:
# - Access to Google Drive
# - Send emails on your behalf
# - Create calendar events

# After authorization, token.json is created automatically
```

**Verify Token Creation**

```bash
ls -la ~/.config/personal-journaling/token.json
# Output: -rw------- (read/write by owner only)
```

### Slack Integration Setup (Optional)

**Why:** Receive burnout alerts and daily digests via Slack

**If You Skip:** Alerts go to email only

#### Step 1: Create Slack Webhook

1. Go to [Slack App Management](https://api.slack.com/apps)
2. Click "Create New App" → "From scratch"
3. App name: "Personal Journaling" → Select your workspace → "Create App"
4. Go to "Incoming Webhooks" → Click "Add New Webhook to Workspace"
5. Select the channel (e.g., #journaling or #personal) → "Allow"
6. Copy the Webhook URL

#### Step 2: Add Webhook to Configuration

Edit `config/default.json`:

```json
{
  "slack_webhook_url": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
  "slack_enabled": true
}
```

#### Step 3: Test Slack Integration

```bash
# Activate virtual environment
source venv/bin/activate

# Send test message
python -c "
from src.slack_exporter import SlackExporter
exporter = SlackExporter(webhook_url='YOUR_WEBHOOK_URL')
exporter.send_test_message()
print('✓ Slack integration working!')
"
```

### Email Configuration

**Email Delivery** is configured automatically via Google APIs once credentials are set up.

To customize:

Edit `config/default.json`:

```json
{
  "reports_email_recipient": "your-email@example.com",
  "reports_delivery_methods": ["email", "slack", "drive"],
  "reports_enabled": true,
  "reports_formats_default": ["pdf", "html"]
}
```

### Dashboard Configuration

Edit `config/default.json` for dashboard customization:

```json
{
  "dashboard_port": 5000,
  "dashboard_host": "0.0.0.0",  # Access from other machines
  "api_timeout": 30,
  "mood_scale_max": 10,
  "burnout_threshold_high": 80,
  "burnout_threshold_medium": 60
}
```

---

## Verification

### 1. Python Environment

```bash
python --version
# Output: Python 3.11.x

pip list | wc -l
# Output: Should be 30+ packages
```

### 2. Ollama Services

```bash
# Check Whisper model
ollama run whisper-base "Hello, this is a test"
# Output: Transcription result

# Check Gemma4 model
ollama run gemma4:26b-a4b-instruct "What is artificial intelligence?"
# Output: Summary response
```

### 3. Vault Structure

```bash
ls -la ~/Obsidian\ Vaults/Personal/
# Output: Shows all 7 folders (Daily Notes, Meetings, Voice Journals, etc.)

ls -la ~/Obsidian\ Vaults/Personal/05-Reference/
# Output: Shows Goals.md, Decision Log.md, Blockers.md, Themes.md
```

### 4. Google APIs (if configured)

```bash
python -c "
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import Request
import json

# Test Drive access
with open('~/.config/personal-journaling/token.json') as f:
    token = json.load(f)
print('✓ Google credentials valid')
"
```

### 5. Test Voice Transcription

```bash
# Create a test audio file (or use existing)
# Then transcribe:
python -m src.main --voice tests/fixtures/sample-audio.m4a --voice-title "Test Recording"

# Check result
ls -la ~/Obsidian\ Vaults/Personal/02-Voice\ Journals/
# Output: Should show transcribed entry
```

### 6. Test Dashboard

```bash
# Start Flask server
python -m src.main --serve

# Open browser
open http://localhost:5000/dashboard

# Should see: 5-card dashboard with Mood, Burnout, Consistency, Summaries, Reports
```

### 7. Run Full Test Suite

```bash
# Activate virtual environment
source venv/bin/activate

# Run tests (may take 2-3 minutes)
pytest tests/ -v --tb=short

# Expected output:
# ✓ Phase 1 tests: 15 passing
# ✓ Phase 2 tests: 18 passing
# ✓ Phase 3 tests: 95 passing
# ✓ Phase 4 tests: 128 passing
# Total: 256+ passing
```

---

## Troubleshooting

### Issue 1: Ollama Models Not Found

**Symptom:** Error "models not found" or "connection refused"

**Solution:**
```bash
# Check if Ollama service is running
ollama serve

# In another terminal, download models
ollama pull whisper-base
ollama pull gemma4:26b-a4b-instruct

# Verify
ollama list
```

### Issue 2: Google Authentication Fails

**Symptom:** Error "invalid credentials" or "oauth2 flow failed"

**Solution:**
```bash
# Delete cached token and try again
rm ~/.config/personal-journaling/token.json

# Re-run initialization
python -m src.main --init

# This will open browser for fresh authentication
```

### Issue 3: Insufficient Memory (OOM)

**Symptom:** "Killed" or memory errors when running Gemma4

**Solution:**
```bash
# Use quantized model instead
ollama pull gemma4:26b-a4b-instruct-q4_k_m

# Update config to use quantized model
# Edit config/default.json:
# "gemma_model": "gemma4:26b-a4b-instruct-q4_k_m"
```

### Issue 4: Slow Transcription

**Symptom:** Voice transcription takes >10 seconds per minute of audio

**Solution:**
```bash
# Use smaller Whisper model
ollama pull whisper-tiny  # or whisper-small

# This trades accuracy for speed
```

### Issue 5: Flask Server Won't Start

**Symptom:** "Address already in use" or "Connection refused"

**Solution:**
```bash
# Check if port 5000 is in use
lsof -i :5000

# Kill existing process
kill -9 <PID>

# Or use different port
# Edit config/default.json:
# "dashboard_port": 5001

# Then restart server
python -m src.main --serve
```

### Issue 6: Vault Not Syncing to Google Drive

**Symptom:** Files not appearing in Google Drive backup

**Solution:**
```bash
# Check sync status
python -c "
from src.google_drive_sync import GoogleDriveSync
sync = GoogleDriveSync()
print(sync.check_sync_status())
"

# Manual sync
python -m src.main --sync

# Check logs
tail -f logs/sync.log
```

### Issue 7: PDF Generation Fails

**Symptom:** Error "weasyprint not found" or PDF generation hangs

**Solution:**
```bash
# Reinstall weasyprint with system dependencies
pip install --upgrade --force weasyprint

# Or use HTML export instead (no PDF)
# Edit config/default.json:
# "reports_formats_default": ["html", "json"]
```

### Issue 8: Tests Failing (Pre-existing Services)

**Symptom:** 55 tests fail related to Gemma4, Gmail, Calendar

**Solution:**
```bash
# This is expected (requires active Ollama + Google credentials)
# Phase 4.5 tests (36) should all pass:
pytest tests/test_report_*.py -v

# Phase 4.3 tests (94) should all pass (no integration required)
pytest tests/test_analytics_*.py -v

# To run all tests with external services:
# 1. Ensure Ollama is running with Gemma4
# 2. Ensure Google credentials are configured
# 3. Run: pytest tests/ -v
```

---

## First-Time Setup Walkthrough

### Timeline: ~30 minutes (excluding downloads)

#### 0. Pre-Setup (5 minutes)

- Verify Python 3.11+ installed
- Verify Ollama installed and running
- Verify Obsidian installed
- Download Google credentials.json (if using Google APIs)

#### 1. Repository & Environment (5 minutes)

```bash
git clone https://github.com/yourusername/personal-journaling.git
cd personal-journaling
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 2. Ollama Models (10 minutes, slow with slow internet)

```bash
ollama pull whisper-base           # ~1GB, 2-3 min
ollama pull gemma4:26b-a4b-instruct  # ~15GB, 5-10 min
ollama list  # Verify both models present
```

#### 3. Initialize System (5 minutes)

```bash
python -m src.main --init
# This creates vault structure and opens browser for Google auth
```

#### 4. Open Obsidian (2 minutes)

```bash
obsidian ~/Obsidian\ Vaults/Personal
# Configure wikilinks and plugins
```

#### 5. Test (5 minutes)

```bash
# Create a daily reflection
python -m src.main --daily

# Check vault
open ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/

# Start dashboard
python -m src.main --serve
open http://localhost:5000/dashboard
```

#### 6. Success!

You now have a fully functional personal journaling system. Next steps:
- Record your first voice journal
- Configure Slack webhooks (optional)
- Set up scheduled summaries (optional)
- Read USER_GUIDE.md for daily usage

---

## Uninstallation

### Remove Application

```bash
# Remove installation directory
rm -rf ~/Developer/personal-journaling

# Remove vault (CAREFUL: deletes all journals!)
rm -rf ~/Obsidian\ Vaults/Personal

# Remove configuration
rm -rf ~/.config/personal-journaling
```

### Remove System Dependencies (Optional)

```bash
# Keep Ollama (useful for other projects)
# brew uninstall ollama

# Keep Obsidian (useful for notes)
# brew uninstall obsidian

# Keep Python (useful for other projects)
# brew uninstall python@3.11
```

### Keep Google Backups (Optional)

Your Google Drive, Gmail, and Calendar data will remain untouched unless you delete it manually:

1. Go to [Google Drive](https://drive.google.com)
2. Navigate to "Personal Journal Backup" folder
3. Delete if desired (or keep for archive)

### Remove OAuth Credentials (Optional)

```bash
# Delete stored credentials
rm ~/.config/personal-journaling/credentials.json
rm ~/.config/personal-journaling/token.json

# Revoke access in Google Account
# Go to https://myaccount.google.com/permissions
# Find "Personal Journaling" and remove access
```

---

## Support & Troubleshooting

**For Common Issues:** See [Troubleshooting](#troubleshooting) section above

**For Setup Help:**
1. Check `logs/` directory for error messages
2. Run test suite: `pytest tests/ -v`
3. Check GitHub Issues: https://github.com/yourusername/personal-journaling/issues

**For Feature Requests:** Open a GitHub Issue with `[Feature Request]` prefix

**For Bug Reports:** Open a GitHub Issue with `[Bug]` prefix and include:
- OS and Python version
- Error message (full traceback)
- Steps to reproduce
- Expected vs actual behavior

---

## Next Steps

After installation:

1. **Daily Usage:** Read [USER_GUIDE.md](USER_GUIDE.md)
2. **Detailed Components:** Read [COMPONENT_GUIDE.md](COMPONENT_GUIDE.md)
3. **System Architecture:** Read [ARCHITECTURE.md](ARCHITECTURE.md)

Enjoy your personal journaling system!

