# Personal Journaling — Quick Start (3 Commands)

**Total time: 15 minutes**

## Just Run This

```bash
# 1. Clone the repository
git clone https://github.com/sriramshiv26-prog/personal-journaling.git
cd personal-journaling

# 2. Run automated setup (installs everything)
bash setup.sh

# 3. Start journaling!
python -m src.main --voice morning.m4a --voice-title "First Journal"
```

That's it. Everything is installed and ready.

## What Just Happened?

The `setup.sh` script:
- ✓ Checked your system (macOS/Linux/WSL2)
- ✓ Installed Python 3.11 (if needed)
- ✓ Installed Ollama (if needed)
- ✓ Downloaded Whisper AI model (voice transcription)
- ✓ Downloaded Gemma4 AI model (summaries)
- ✓ Created virtual environment
- ✓ Installed all Python dependencies
- ✓ Initialized vault structure
- ✓ Ran health checks

## Next Steps

**View your dashboard:**
```bash
python -m src.main --serve
# Opens http://localhost:5000/dashboard
```

**Create daily reflection:**
```bash
python -m src.main --daily
```

**Generate monthly report:**
```bash
python -m src.main --report-month 2026-05 --format pdf
```

## Documentation

- **Getting Started Without Tools:** GETTING_STARTED_MINIMAL.md
- **Detailed Installation:** INSTALLATION_GUIDE.md
- **Daily Usage:** USER_GUIDE.md
- **Full Architecture:** ARCHITECTURE.md
- **Component Details:** COMPONENT_GUIDE.md

## No Internet? 

The setup only needs internet once to download models. After that, everything works offline.

---

**Questions?** Check GETTING_STARTED_MINIMAL.md for common issues.
