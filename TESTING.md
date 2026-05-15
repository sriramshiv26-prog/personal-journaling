# Personal Journaling Skill — Testing Guide

Complete testing strategy for Phase 1 MVP. Tests verify all 5 components work correctly in isolation and together.

## Quick Start

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all unit tests (no external services required)
python tests/test_runner.py --unit

# Run all tests (with optional Ollama/Drive)
python tests/test_runner.py --all
```

## Test Structure

### Layer 1: Unit Tests (No External Dependencies)
**File:** `tests/test_components.py`

Tests individual components in isolation with mocked data:

| Test Suite | Tests | What's Tested |
|---|---|---|
| VoiceTranscriptDataClass | 3 | VoiceTranscript object creation, serialization, segments |
| ObsidianVault | 5 | Folder structure, reference files, frontmatter, markdown, entry caching |
| ReflectionTemplates | 8 | Daily/weekly/monthly/yearly template generation, prompts, themes |
| GoogleDriveSync | 3 | DriveFile structure, sync log persistence, MIME type detection |
| IntegrationBasics | 2 | Wikilinks, reflection workflow sequences |
| **Total** | **21** | Core functionality without services |

### Layer 2: Integration Tests (Mocked Services)
**File:** `tests/test_integration.py`

Tests workflows with mocked Ollama/Drive:

| Test Suite | Tests | What's Tested |
|---|---|---|
| VoiceJournalWorkflow | 3 | Voice → transcription → vault → Drive |
| ReflectionTemplates | 4 | Template generation at each level |
| ObsidianVaultIntegration | 3 | UUID linking, conflict detection, file operations |
| GoogleDriveSyncIntegration | 3 | Backup, conflict detection, resolution |
| PeriodicSync | 1 | Background scheduler (integration test) |
| Archival | 2 | Old entry archival, content preservation |
| CLIInterface | 4 | Command-line interface validation |
| EndToEndWorkflow | 1 | Complete system integration |
| **Total** | **21** | Workflows with services |

### Layer 3: Optional Service Tests
**Requires:** Ollama, Google Drive OAuth

| Service | Tests | When to Run |
|---|---|---|
| Ollama (requires: `ollama serve`) | Voice transcription (real) | Development, integration validation |
| Google Drive (requires: OAuth setup) | Drive sync (real) | Before production use |

## Running Tests

### 1. Unit Tests (Recommended First)

```bash
# All unit tests
python tests/test_runner.py --unit

# Or with pytest directly
pytest tests/test_components.py -v -m unit
```

**Expected:** 21 unit tests PASS ✓ (no external services needed)

### 2. Integration Tests

```bash
# All integration tests
python tests/test_runner.py --integration

# Or with pytest
pytest tests/test_integration.py -v -m integration
```

**Expected:** 21 integration tests PASS ✓ (with mocked services)

### 3. Optional: Ollama Tests (Voice Transcription)

**Requirements:**
```bash
# Install Ollama
brew install ollama  # macOS
# or download from https://ollama.ai

# Start Ollama daemon
ollama serve

# In another terminal:
ollama pull whisper  # Download Whisper model (~2GB)
```

**Run tests:**
```bash
python tests/test_runner.py --ollama
```

**Expected:** Real Whisper transcription tests verify end-to-end audio processing

### 4. Optional: Google Drive Tests

**Requirements:**
```bash
# 1. Create Google Cloud Project
# https://console.cloud.google.com

# 2. Enable Google Drive API
# APIs & Services → Enable APIs and Services

# 3. Create OAuth 2.0 credentials (Desktop app)
# Create Credentials → OAuth 2.0 Client IDs

# 4. Download credentials.json
mkdir -p ~/.config/personal-journaling
# Save downloaded JSON to ~/.config/personal-journaling/credentials.json

# 5. Run system init (prompts for authorization)
python -m src.main --init
```

**Run tests:**
```bash
python tests/test_runner.py --drive
```

**Expected:** Real Drive sync tests verify backup and conflict detection

### 5. All Tests

```bash
# Run all available tests
python tests/test_runner.py --all

# Verbose output
python tests/test_runner.py --all  # Default

# Quiet output
python tests/test_runner.py --all --quiet
```

## Test Coverage

### Components Tested

| Component | Unit Tests | Integration Tests | Service Tests |
|---|---|---|---|
| Voice Transcription | 3 ✓ | 3 | Ollama |
| Obsidian Vault | 5 ✓ | 3 | — |
| Google Drive Sync | 3 ✓ | 3 | OAuth |
| Reflection Templates | 8 ✓ | 4 | — |
| Integration (main.py) | 2 ✓ | 8 | — |
| **Total** | **21** | **21** | **6** |

### Coverage Goals

- **Unit tests:** 100% of dataclasses, templates, configuration
- **Integration tests:** 100% of workflows (voice→vault→Drive→reflection)
- **Service tests:** Happy path for Ollama + Drive (optional)

## Test Fixtures

### Provided Fixtures (conftest.py)

```python
# Built-in pytest fixtures available to all tests

temp_vault                  # Temporary Obsidian vault
temp_config_dir            # Temporary config directory
sample_config              # Test configuration
sample_transcript_data     # Mock voice transcript
sample_vault_entry_data    # Mock vault entry
mock_ollama_response       # Mock Ollama API response
mock_drive_sync_log        # Mock Drive sync log
```

### Creating Custom Fixtures

```python
# In test_*.py
@pytest.fixture
def my_custom_fixture():
    """Description of fixture"""
    return setup_data
```

## Debugging Failed Tests

### 1. Unit Test Fails

```bash
# Run with full traceback
pytest tests/test_components.py::TestClassName::test_method -vv

# Run with pdb (debugger)
pytest tests/test_components.py --pdb
```

**Common issues:**
- Import path errors → Check sys.path in conftest.py
- Missing dependencies → `pip install -r requirements.txt`
- Incorrect fixture → Verify fixture name matches parameter

### 2. Integration Test Fails

```bash
# Run with detailed output
pytest tests/test_integration.py::TestClassName -vv --tb=long

# Check if mocked services are properly initialized
```

**Common issues:**
- Temp vault permissions → Check `chmod` on temp_path
- Fixture not initialized → Verify @pytest.fixture decorator
- Module import → Ensure src/ in path

### 3. Ollama Tests Fail

```bash
# Verify Ollama is running
curl http://localhost:11434/api/tags

# Check model is available
ollama list | grep whisper

# Restart Ollama
ollama serve  # Kill previous, restart
```

**Common issues:**
- Ollama not running → Start with `ollama serve`
- Model not installed → `ollama pull whisper`
- Port conflict → Check if 11434 is in use

### 4. Drive Tests Fail

```bash
# Verify OAuth credentials exist
cat ~/.config/personal-journaling/credentials.json

# Check token (if first run)
cat ~/.config/personal-journaling/token.json  # Should be auto-generated
```

**Common issues:**
- Missing credentials.json → Run `python -m src.main --init`
- OAuth expired → Delete token.json, re-run `--init`
- Drive API not enabled → Enable in Google Cloud Console

## Test Data

### Mock Data Files

Located in `tests/fixtures/`:

```
fixtures/
├── sample_transcript.json          # Mock Whisper output
├── sample_vault_entry.md           # Mock vault entry
└── sample_audio.m4a                # Real audio (for Ollama tests)
```

### Creating Real Test Audio

```bash
# Using ffmpeg to create test audio
ffmpeg -f lavfi -i sine=440:d=5 -q:a 9 -acodec libmp3lame test_audio.mp3
ffmpeg -i test_audio.mp3 tests/fixtures/sample_audio.m4a

# Using real recording (macOS)
# Press Ctrl+Cmd+Space, search "Voice Memos", record test phrase, export as M4A
```

## Continuous Integration

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - run: pip install -r requirements.txt pytest
      - run: pytest tests/test_components.py -v
      - run: pytest tests/test_integration.py -v
```

## Test Results Interpretation

### Ideal Test Run

```
Unit Tests:          PASS ✓  (21/21)
Integration Tests:   PASS ✓  (21/21)
Ollama Tests:        SKIPPED (requires ollama serve)
Google Drive Tests:  SKIPPED (requires OAuth setup)

Required Tests:      ALL PASS ✓
```

→ System is ready for use. Optional services can be enabled later.

### Missing Optional Services

```
Unit Tests:          PASS ✓  (21/21)
Integration Tests:   PASS ✓  (21/21)
Ollama Tests:        SKIPPED (start with: ollama serve)
Google Drive Tests:  SKIPPED (setup: ~/.config/personal-journaling/)

Required Tests:      ALL PASS ✓
```

→ Core functionality works. Install optional services for full features.

### Test Failure

```
Unit Tests:          FAIL ✗  (20/21 failed)
Integration Tests:   SKIPPED
Ollama Tests:        SKIPPED
Google Drive Tests:  SKIPPED

Required Tests:      SOME FAILED ✗
```

→ Fix failures using debugging guide above.

## Performance Testing

### Benchmark: VoiceTranscriber

```python
# tests/test_performance.py
import time

def test_transcription_speed():
    transcriber = VoiceTranscriber()
    
    start = time.time()
    transcript = transcriber.transcribe('sample_audio.m4a')
    elapsed = time.time() - start
    
    assert elapsed < 30  # Should complete in <30 sec with GPU
    print(f"Transcription time: {elapsed:.2f}s")
```

### Expected Times

| Component | Expected Time | Hardware |
|---|---|---|
| VoiceTranscription | 5-10s | GPU |
| VoiceTranscription | 30-60s | CPU |
| VaultEntry creation | <100ms | Any |
| DriveSync (10 files) | 2-5s | Any |

## Cross-Platform Testing

### macOS

```bash
python -m pytest tests/ -v --tb=short
```

### Linux (Ubuntu/Debian)

```bash
# Install dependencies
sudo apt-get install python3-pytest ffmpeg

# Run tests
python3 -m pytest tests/ -v
```

### Windows (PowerShell)

```powershell
# Install dependencies
pip install pytest pytest-cov

# Run tests
python -m pytest tests/ -v
```

## Regression Testing

Run before committing code changes:

```bash
# Quick regression (unit + integration)
python tests/test_runner.py --all --quiet

# Full regression (all tests)
pytest tests/ -v --tb=short
```

## Test Maintenance

### Adding New Tests

1. Create test in `tests/test_*.py`
2. Use existing fixtures from `conftest.py`
3. Mark with `@pytest.mark.unit` or `@pytest.mark.integration`
4. Run: `pytest tests/test_*.py::NewTest -v`

### Updating Fixtures

1. Edit `tests/conftest.py`
2. Update fixture data
3. Re-run tests to verify

### Deprecating Tests

Mark with `@pytest.mark.skip(reason="...")`:

```python
@pytest.mark.skip(reason="Feature replaced in v2.0")
def test_old_feature():
    pass
```

## Support

### Running Tests Remotely

```bash
# SSH into server
ssh user@server

# Run tests
cd ~/.claude/skills/personal-journaling
python tests/test_runner.py --all

# Copy results back
scp user@server:~/test_results.log .
```

### Test Logs

Pytest generates:
- `stdout`: Test output
- `.pytest_cache/`: Pytest cache (safe to delete)
- `htmlcov/`: Coverage report (if using `--cov`)

## Next Steps

**After all tests pass:**

1. ✓ Unit tests pass → Core components working
2. ✓ Integration tests pass → Workflows functional
3. ✓ Ollama tests pass (optional) → Voice working end-to-end
4. ✓ Drive tests pass (optional) → Backup functional
5. → Ready for production use!

**Phase 2 testing focus:**
- Automation workflows
- Insight generation
- Performance optimization
- Plugin testing (Obsidian)

---

**Test Status:** Phase 1 MVP — 42 tests ready (21 unit + 21 integration)
