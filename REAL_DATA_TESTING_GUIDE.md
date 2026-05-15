# Personal Journaling Skill — Real Data Testing & Validation Guide

Complete walkthrough for testing Phase 1 MVP with your real voice, reflections, and data. Use this to validate correctness, consistency, and readiness for Phase 2.

---

## What We Built (Phase 1 MVP)

### 5 Components Working Together

```
Your Voice Recording
    ↓
[Component 1: Voice Transcription]
    ├→ Convert audio (MP3, WAV, M4A, OGG) → text
    ├→ Use local Ollama Whisper (privacy-first)
    ├→ Extract mood from transcript
    └→ Save JSON with timestamps + confidence
    ↓
[Component 2: Obsidian Vault Sync]
    ├→ Create markdown entry with metadata (YAML)
    ├→ UUID-based ID (survives file renames)
    ├→ Store in 02-Voice Journals/ folder
    ├→ Generate wikilinks [[entry-title]]
    └→ Create YAML frontmatter (id, type, date, tags)
    ↓
[Component 3: Google Drive Backup]
    ├→ Sync transcript JSON to Drive
    ├→ Sync markdown to Drive
    ├→ Track sync timestamps
    ├→ Detect conflicts (modified after upload)
    └→ Auto-resolve conflicts (re-sync)
    ↓
[Component 4: Reflection Templates]
    ├→ Generate daily reflection prompts
    ├→ Create markdown templates
    ├→ Include mood tracking + quick wins
    └→ Link to voice journal entries
    ↓
[Component 5: Integration & CLI]
    ├→ Command-line interface (8 commands)
    ├→ Orchestrate all 4 components
    ├→ Periodic sync scheduling
    ├→ Configuration management
    └→ Full error handling + logging
```

### Phase 1 Deliverables

| Component | Lines | Status | What It Does |
|---|---|---|---|
| Voice Transcription | 275 | ✓ Complete | Audio → text via Ollama |
| Obsidian Vault | 450+ | ✓ Complete | Markdown + wikilinks + metadata |
| Google Drive Sync | 350+ | ✓ Complete | Backup, conflict detection, sync log |
| Reflection Templates | 450+ | ✓ Complete | Daily/weekly/monthly/yearly prompts |
| Integration (main.py) | 400+ | ✓ Complete | CLI + orchestration |
| **TOTAL** | **2,925** | **✓ Ready** | Full personal journal system |

---

## Real Data Testing Plan

### Phase 1: Prerequisites (5 minutes)

**Check 1: Python & Dependencies**
```bash
# Verify Python 3.9+
python --version
# Expected: Python 3.9.x or higher

# Install dependencies
cd ~/.claude/skills/personal-journaling
pip install -r requirements.txt

# Verify imports work
python -c "import yaml, requests, schedule; print('✓ Dependencies OK')"
```

**Check 2: Ollama Setup**
```bash
# Is Ollama installed?
ollama --version
# Expected: ollama version X.X.X

# Is Ollama running?
curl http://localhost:11434/api/tags
# Expected: JSON response with model list

# If not running, start:
ollama serve  # Leave running in background

# Do you have whisper model?
ollama list | grep whisper
# Expected: whisper model listed

# If not, download:
ollama pull whisper  # ~2GB, takes 5-10 min
```

**Check 3: Obsidian Vault Path**
```bash
# Your vault location (edit config if different)
# Default: ~/Obsidian Vaults/Personal

# Create if doesn't exist:
mkdir -p ~/Obsidian\ Vaults/Personal
```

**Status:** Prerequisites ✓ Ready? → Continue to Phase 2

---

### Phase 2: Initialize System (5 minutes)

**Step 1: Initialize vault structure**
```bash
python -m src.main --init
```

**Expected output:**
```
✓ Vault initialized
```

**What it creates:**
```
~/Obsidian Vaults/Personal/
├── 00-Daily Notes/
├── 01-Meetings/
├── 02-Voice Journals/
├── 03-Planning/Daily/
├── 03-Planning/Weekly/
├── 03-Planning/Monthly/
├── 03-Planning/Yearly/
├── 04-Insights/
├── 05-Reference/
│   ├── Goals.md
│   ├── Decision Log.md
│   ├── Blockers.md
│   └── Themes.md
└── 06-Archive/
```

**Verification:**
```bash
ls -la ~/Obsidian\ Vaults/Personal/
# Should see all 10 folders + .sync_log.json

cat ~/Obsidian\ Vaults/Personal/05-Reference/Goals.md
# Should show template with "# Goals" header
```

**Status:** Vault initialized ✓

---

### Phase 3: Create Your First Voice Journal (10 minutes)

**Step 1: Create or find voice recording**

Option A: Record yourself (macOS)
```bash
# Use Voice Memos app or:
ffmpeg -f avfoundation -i ":0" -t 60 test_journal.m4a
# Press Ctrl+C after 60 seconds, save as test_journal.m4a
```

Option B: Create test audio (if no mic)
```bash
# Generate simple test audio
ffmpeg -f lavfi -i sine=440:d=30 -q:a 9 -acodec libmp3lame test_journal.mp3
```

Option C: Use existing audio file
```bash
# Point to any voice memo, podcast clip, etc.
ls ~/Downloads/*.m4a  # Find existing file
```

**Step 2: Process voice journal**
```bash
# Process the audio file
python -m src.main --voice ~/Downloads/test_journal.m4a --voice-title "My First Voice Journal"
```

**Expected output:**
```
✓ Voice journal processed: ~/Obsidian Vaults/Personal/02-Voice Journals/YYYY-MM-DD - My First Voice Journal.md
```

**What happened:**
1. ✓ Audio converted to WAV (if needed)
2. ✓ Sent to Ollama Whisper
3. ✓ Transcript JSON saved to transcripts/ folder
4. ✓ Markdown entry created in 02-Voice Journals/
5. ✓ YAML frontmatter added (id, type, date, tags)

**Verification Checklist:**

| Check | Command | Expected |
|---|---|---|
| Transcript saved? | `ls ~/Obsidian\ Vaults/Personal/transcripts/` | JSON file with date |
| Markdown created? | `ls ~/Obsidian\ Vaults/Personal/02-Voice\ Journals/` | YYYY-MM-DD - *.md file |
| YAML frontmatter? | `head -20 ~/Obsidian\ Vaults/Personal/02-Voice\ Journals/*.md` | `---\nid: \ntype: voice_journal\n...` |
| Transcript content? | `cat ~/Obsidian\ Vaults/Personal/transcripts/*.json` | JSON with segments, text, confidence |
| Mood extracted? | `grep -i "mood" ~/Obsidian\ Vaults/Personal/02-Voice\ Journals/*.md` | Mood value (1-10) |

**Validation Questions:**
- [ ] Did transcription capture your voice correctly? (Read transcript, check accuracy)
- [ ] Was mood extracted reasonably? (Check if "happy" words got 7+, "stressed" got 4-)
- [ ] Is YAML frontmatter valid? (Check for `id:`, `type:`, `date:`)
- [ ] Can you open the markdown in Obsidian? (File → Open vault, browse to entry)

**Status:** Voice journal created ✓

---

### Phase 4: Create Daily Reflection (5 minutes)

**Step 1: Generate daily reflection**
```bash
python -m src.main --daily
```

**Expected output:**
```
✓ Daily reflection created: ~/Obsidian Vaults/Personal/00-Daily Notes/YYYY-MM-DD.md
```

**Step 2: Examine the reflection**
```bash
cat ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/$(date +%Y-%m-%d).md
```

**Expected structure:**
```markdown
# Daily Reflection — 2026-05-13

## Mood Check-In
Current mood: /10 (optional)

## Guided Prompts
**Career:** What's one thing you accomplished today...
**Health:** How did you take care of yourself today...
**Relationships:** Who did you connect with today...

## Your Reflection
[Write 2-3 sentences per prompt above]

## Today's Activity
### Meetings
[No meetings today]

### Voice Journals
- [[2026-05-13 - My First Voice Journal]]

## Completed Today
[Auto-populated from action items marked done]

## Tomorrow's Focus
[Auto-populated from upcoming action items]

## Quick Wins
[2-3 things that went well today]

## Notes
[Add any other reflections or observations]
```

**Validation Checklist:**
- [ ] File created in 00-Daily Notes/ with today's date?
- [ ] YAML frontmatter present?
- [ ] Prompts appear for your themes (Career, Health, Relationships)?
- [ ] Voice journal entry linked via wikilink [[...]]?
- [ ] Can you edit and save in Obsidian?

**Status:** Daily reflection created ✓

---

### Phase 5: Test Wikilink (5 minutes)

**Step 1: Check wikilink consistency**
```bash
# View the daily reflection
cat ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/$(date +%Y-%m-%d).md | grep "\[\["

# Expected output:
# - [[2026-05-13 - My First Voice Journal]]
```

**Step 2: Verify in Obsidian**
1. Open Obsidian vault: File → Open vault → ~/Obsidian Vaults/Personal
2. Open today's daily note (00-Daily Notes/YYYY-MM-DD.md)
3. Find the wikilink: `- [[2026-05-13 - My First Voice Journal]]`
4. **Click the link** → Should jump to voice journal entry
5. Verify you can **navigate back** (Obsidian graph view)

**Validation Checklist:**
- [ ] Wikilink appears in daily note markdown?
- [ ] Link target file exists (02-Voice Journals/)?
- [ ] Can you click and navigate in Obsidian?
- [ ] Obsidian graph shows connection between entries?
- [ ] File names match (no typos)?

**Consistency Check:**
```bash
# Verify IDs are UUIDs (format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
grep "id:" ~/Obsidian\ Vaults/Personal/02-Voice\ Journals/*.md
grep "id:" ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/*.md

# Expected: 36-character UUIDs like:
# id: 550e8400-e29b-41d4-a716-446655440000
```

**Status:** Wikilinks working ✓

---

### Phase 6: Create Weekly Review (5 minutes)

**Step 1: Generate weekly review**
```bash
python -m src.main --weekly
```

**Expected output:**
```
✓ Weekly review created: ~/Obsidian Vaults/Personal/03-Planning/Weekly/W20-2026 - Review.md
```

**Step 2: Examine structure**
```bash
cat ~/Obsidian\ Vaults/Personal/03-Planning/Weekly/W*-Review.md | head -40
```

**Expected sections:**
```markdown
# Weekly Review — Week 20, 2026

## Overview
Entries this week: X
Mood average: X/10
Actions completed: X
Decisions made: X

## What Went Well This Week?
[AI can pre-fill positive sentiment entries from journals]

## What Could Be Better?
[AI can pre-fill from challenges mentioned in journals]

## Blockers & Resolutions
| Blocker | Status | Resolution |
...

## Next Week Priorities
1. [Auto-populated from action items due next week]

## Patterns & Insights
[AI-generated insights will appear here]

## Theme Distribution
- Career: X%
- Health: X%
- Relationships: X%

## Mood Trend
Mon: X/10 → Tue: X/10 → ... → Sun: X/10
```

**Validation Checklist:**
- [ ] File created in 03-Planning/Weekly/?
- [ ] Week number matches current week?
- [ ] All expected sections present?
- [ ] Mood tracking fields present?
- [ ] Can you edit and save in Obsidian?

**Status:** Weekly review created ✓

---

### Phase 7: Test Vault Structure (10 minutes)

**Comprehensive vault inspection:**

```bash
# Count entries by type
echo "=== Vault Structure ==="
echo "Daily Notes:"
ls ~/Obsidian\ Vaults/Personal/00-Daily\ Notes/ | wc -l

echo "Voice Journals:"
ls ~/Obsidian\ Vaults/Personal/02-Voice\ Journals/ | wc -l

echo "Weekly Reviews:"
ls ~/Obsidian\ Vaults/Personal/03-Planning/Weekly/ | wc -l

echo "Reference Files:"
ls ~/Obsidian\ Vaults/Personal/05-Reference/ | wc -l

# Check YAML frontmatter consistency
echo ""
echo "=== YAML Frontmatter Check ==="
for file in ~/Obsidian\ Vaults/Personal/*/[!.]*.md; do
  echo "File: $(basename $file)"
  head -10 "$file" | grep -E "^(id:|type:|date:|tags:)" || echo "  ⚠️ Missing fields"
done

# Check sync log
echo ""
echo "=== Sync Log ==="
cat ~/Obsidian\ Vaults/Personal/.sync_log.json | python -m json.tool | head -20
```

**Validation Checklist:**
- [ ] 00-Daily Notes/ has at least 1 file (today's reflection)?
- [ ] 02-Voice Journals/ has at least 1 file (voice journal)?
- [ ] 03-Planning/Weekly/ has at least 1 file (weekly review)?
- [ ] 05-Reference/ has 4 files (Goals.md, Decision Log.md, etc.)?
- [ ] All markdown files start with YAML frontmatter (`---`)?
- [ ] Sync log exists and contains entry metadata?

**Status:** Vault structure verified ✓

---

### Phase 8: Optional - Test Monthly/Yearly (5 minutes)

```bash
# Create monthly OKR review
python -m src.main --monthly

# Create yearly retrospective
python -m src.main --yearly

# Verify files created
ls ~/Obsidian\ Vaults/Personal/03-Planning/Monthly/
ls ~/Obsidian\ Vaults/Personal/03-Planning/Yearly/
```

**Expected:**
```
03-Planning/Monthly/2026-05 - OKR Review.md
03-Planning/Yearly/2026 - Retrospective.md
```

---

## Cross-Check Consistency & Correctness

### Correctness Validation

**1. Voice Transcription Accuracy**

| Check | How | Expected |
|---|---|---|
| Transcription quality | Read transcript, compare to audio | 90%+ accurate |
| Mood extraction | Did it guess mood correctly? | Matches your feeling |
| Timestamp handling | Check JSON segments | Start/end times sequential |
| Confidence scores | Check JSON confidence field | 0.85+ for clear audio |

```bash
# View transcript to validate
cat ~/Obsidian\ Vaults/Personal/transcripts/*.json | python -m json.tool

# Look for:
# - "text": "[full transcription]" (readable and accurate?)
# - "confidence": 0.95 (high confidence?)
# - "segments": [... ] (timestamps present?)
```

**2. Obsidian Structure Correctness**

```bash
# Verify all folders exist
for folder in "00-Daily Notes" "01-Meetings" "02-Voice Journals" "03-Planning/Daily" "03-Planning/Weekly" "03-Planning/Monthly" "03-Planning/Yearly" "04-Insights" "05-Reference" "06-Archive"; do
  if [ -d ~/Obsidian\ Vaults/Personal/"$folder" ]; then
    echo "✓ $folder"
  else
    echo "✗ $folder (MISSING!)"
  fi
done
```

**3. YAML Frontmatter Correctness**

```bash
# Check each file has valid YAML
python3 -c "
import yaml
from pathlib import Path

vault = Path.home() / 'Obsidian Vaults' / 'Personal'
for md_file in vault.rglob('*.md'):
    with open(md_file) as f:
        content = f.read()
        if content.startswith('---'):
            try:
                yaml_part = content.split('---')[1]
                data = yaml.safe_load(yaml_part)
                print(f'✓ {md_file.name}: Valid YAML')
            except yaml.YAMLError as e:
                print(f'✗ {md_file.name}: Invalid YAML - {e}')
"
```

**Expected output:**
```
✓ 2026-05-13.md: Valid YAML
✓ 2026-05-13 - My First Voice Journal.md: Valid YAML
✓ W20-2026 - Review.md: Valid YAML
```

### Consistency Validation

**1. UUID Consistency**

```bash
# All entries should have unique UUIDs
grep -h "^id:" ~/Obsidian\ Vaults/Personal/*/[!.]*.md | sort | uniq -d

# Expected: No output (all UUIDs unique)
# If you see duplicates, there's an error!
```

**2. Wikilink Consistency**

```bash
# Find all wikilinks
grep -rh "\[\[" ~/Obsidian\ Vaults/Personal/ --include="*.md" | sort | uniq

# For each link, verify target exists:
for link in $(grep -rh "\[\[" ~/Obsidian\ Vaults/Personal/ --include="*.md" | grep -o "\[\[[^\]]*\]\]" | tr -d '[]'); do
  if grep -q "^# $link" ~/Obsidian\ Vaults/Personal/**/*.md 2>/dev/null; then
    echo "✓ Link: $link (target found)"
  else
    echo "⚠️  Link: $link (target NOT found - may be broken)"
  fi
done
```

**3. Sync Log Consistency**

```bash
# Verify sync log has entries for created files
python3 -c "
import json
from pathlib import Path

sync_log_path = Path.home() / 'Obsidian Vaults' / 'Personal' / '.sync_log.json'
if sync_log_path.exists():
    with open(sync_log_path) as f:
        sync_log = json.load(f)
    print(f'Synced files tracked: {len(sync_log)}')
    for file_id, metadata in list(sync_log.items())[:3]:
        print(f'  - {metadata[\"name\"]}: synced at {metadata[\"synced_at\"]}')
else:
    print('No sync log found yet (will be created after Drive sync)')
"
```

---

## Decision Framework: Ready for Phase 2?

### Checklist: Phase 1 Validation

**Must Pass (Critical):**
- [ ] Voice transcription works end-to-end (audio → JSON)
- [ ] Obsidian vault created with correct structure (10 folders)
- [ ] Daily reflection created with prompts
- [ ] Wikilinks work (can click and navigate in Obsidian)
- [ ] YAML frontmatter valid in all files
- [ ] UUID consistency (all unique IDs)

**Should Pass (Important):**
- [ ] Transcription accuracy 85%+ (compared to audio)
- [ ] Mood extraction reasonable (positive words → high mood)
- [ ] Weekly review generated with sections
- [ ] Files readable in Obsidian application
- [ ] Sync log tracking entries

**Nice to Have (Optional):**
- [ ] Monthly/yearly reviews generated
- [ ] Google Drive backup working (requires OAuth)
- [ ] Archive folder working
- [ ] All reference files present (Goals.md, etc.)

### Results Interpretation

**All Critical Checks Pass ✓**
→ **Phase 1 MVP is VALID**
→ Ready to proceed to Phase 2 (Automation & Insights)

**Some Critical Checks Fail ✗**
→ Debug the failing component
→ Verify setup (Ollama running, paths correct, dependencies installed)
→ Run unit tests: `pytest tests/test_components.py -v`

**All Tests Pass, But Data Seems Wrong**
→ Check transcription accuracy (Ollama Whisper is 85-95% accurate)
→ Check mood extraction (heuristic-based, may need tuning)
→ Proceed to Phase 2 for AI-powered improvements

---

## What to Document from Your Testing

**As you test, note down:**

1. **Transcription Quality**
   - Audio length: ___ minutes
   - Accuracy: ___ % (compared to what you said)
   - Issues: [none / background noise / unclear pronunciation / etc.]

2. **Mood Extraction**
   - Actual mood: ___ / 10
   - Extracted mood: ___ / 10
   - Match? [Yes / Somewhat / No]

3. **Vault Structure**
   - All 10 folders created? [Yes / No]
   - Can edit files in Obsidian? [Yes / No]
   - Wikilinks work? [Yes / No]

4. **Consistency**
   - Any broken links? [None / Found: ___]
   - Any duplicate IDs? [None / Found: ___]
   - YAML valid? [All / Some errors: ___]

5. **Performance**
   - Voice journal processing time: ___ seconds
   - Reflection generation time: ___ seconds
   - Weekly review generation time: ___ seconds

**This documentation helps decide if Phase 2 is needed and what to prioritize.**

---

## Next Steps Based on Results

### If Everything Works ✓
```
Phase 1 Validated
    ↓
Phase 2: Automation & Insights
    ├→ Auto-extract goals from reflections
    ├→ AI-powered trend analysis
    ├→ Export formatters (DOCX, Email, JSON)
    └→ Link validation tool
```

### If Some Things Need Fixing ⚠️
```
Identify issues from testing
    ↓
Create Phase 1.5: Bug fixes & refinement
    ├→ Improve transcription handling
    ├→ Tune mood extraction
    ├→ Fix wikilink validation
    └→ Add missing features
    ↓
Re-test with real data
    ↓
Proceed to Phase 2
```

### If Major Issues Found ✗
```
Debug & investigate
    ↓
Check Component Unit Tests: pytest tests/test_components.py -v
    ↓
Fix underlying issues
    ↓
Re-test with real data
    ↓
Document findings
```

---

## Summary

**You now have:**
✓ Phase 1 MVP with 5 components (2,925 lines)
✓ Complete CLI interface (8 commands)
✓ Testing framework (42 tests)
✓ Comprehensive documentation

**To validate Phase 1:**
1. Follow the 8 testing phases above (45 minutes total)
2. Cross-check consistency using validation checklists
3. Document your findings
4. Use decision framework to determine readiness

**After testing:**
→ Review findings
→ Decide: Phase 2 (Automation) or Phase 1.5 (Fixes)?
→ Run task cost analysis for next phase
→ Get approval before proceeding

---

**Ready to test? Start with Phase 2 (Initialize System) above.**
**Questions? Refer to README.md, SKILL.md, or TESTING.md**
