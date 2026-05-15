# Quick Start Guide

Get the Personal Journaling System running in 5 minutes.

## 1. Start Ollama (Terminal 1)
```bash
ollama serve
```

## 2. Start Scheduler (Terminal 2)
```bash
cd /Users/sriram/.claude/skills/personal-journaling
python3 run_scheduler.py
```

Expected output:
```
Starting automation scheduler...
  - Weekly review: Sunday 8 PM
  - Monthly OKR: 1st of month 9 AM
```

## 3. Start Backend API (Terminal 3)
```bash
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

app.run(port=3000, debug=False)
EOF
```

## 4. Open Obsidian
1. Open Obsidian vault at `~/Obsidian Vaults/Personal`
2. Settings → Community plugins → Reload plugins
3. Search for "Personal Journaling"
4. Toggle ON
5. Click book icon in left sidebar

## 5. Test System

### Voice Journal
```bash
python3 << 'EOF'
from pathlib import Path
from src.main import PersonalJournalingSystem

system = PersonalJournalingSystem()

# Point to your test audio file
audio = Path("~/Downloads/Test\ Audio.m4a").expanduser()
result = system.process_voice_journal(audio, title="Test")
print(f"✓ Entry created: {result}")
EOF
```

### Weekly Review (Manual)
```bash
python3 << 'EOF'
from src.main import PersonalJournalingSystem
from src.automations import SchedulerManager

system = PersonalJournalingSystem()
scheduler = SchedulerManager(system)
scheduler.run_now('weekly')
print("✓ Weekly review generated")
EOF
```

### Semantic Search
```bash
python3 << 'EOF'
from src.analytics import SemanticSearch
from pathlib import Path

search = SemanticSearch(Path("~/Obsidian\ Vaults/Personal").expanduser())
results = search.search_by_query("career progress", top_k=5)
print(f"Found {len(results)} entries")
for r in results:
    print(f"  - {r['file']}: {r['similarity']:.2f}")
EOF
```

### Mood Chart
```bash
python3 << 'EOF'
from src.analytics import MoodVisualization
from pathlib import Path

viz = MoodVisualization(Path("~/Obsidian\ Vaults/Personal").expanduser())
print(viz.generate_text_chart(days=30))
EOF
```

## Commands Reference

| Task | Command |
|------|---------|
| **Start everything** | Run terminals 1-3 above |
| **Test system** | `python3 -c "from src.main import PersonalJournalingSystem; print('✓')"` |
| **Reload Obsidian plugin** | `Cmd+R` in Obsidian |
| **View scheduler logs** | `tail -f scheduler.log` |
| **Kill scheduler** | `pkill -f run_scheduler.py` |
| **Rebuild plugin** | `cd obsidian-plugin && npm run build` |
| **Manual weekly review** | `python3 -c "from src.automations import SchedulerManager; from src.main import PersonalJournalingSystem; s = PersonalJournalingSystem(); m = SchedulerManager(s); m.run_now('weekly')"` |

## Features Checklist

- [ ] Voice transcription (Phase 1)
- [ ] Daily reflections (Phase 2)
- [ ] Weekly reviews (Phase 4)
- [ ] Monthly OKRs (Phase 4)
- [ ] Obsidian sidebar widget (Phase 3C)
- [ ] Gmail integration (Phase 3B - optional)
- [ ] Semantic search (Phase 3D)
- [ ] Mood visualization (Phase 3D)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Plugin not loading | Cmd+R in Obsidian, check console (Cmd+Shift+I) |
| Ollama connection error | `curl http://localhost:11434/api/tags` to verify |
| Backend not responding | Check Flask server is running on port 3000 |
| No mood data | Ensure daily notes have "Current mood: X/10" |
| Scheduler not running | Check `tail -f scheduler.log` for errors |

## Next Steps

1. **Record voice journal** — Test end-to-end transcription
2. **Create daily notes** — Add to `00-Daily Notes/` folder manually
3. **Generate insights** — Run weekly review manually
4. **Setup Gmail** (optional) — Follow GMAIL_SETUP.md
5. **Configure timing** — Edit run_scheduler.py for custom schedules

---

**📖 Full docs:** See DEPLOYMENT.md, AUTOMATION_SETUP.md, ANALYTICS_SETUP.md
