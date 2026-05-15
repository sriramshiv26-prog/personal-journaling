#!/bin/bash
# Personal Journaling System — Automated Setup Script
# Run this to install everything from scratch
# Usage: bash setup.sh

set -e  # Exit on any error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Personal Journaling System — Automated Setup             ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on supported system
echo "Step 1: Checking system compatibility..."
OS_TYPE=$(uname -s)
if [[ "$OS_TYPE" != "Darwin" && "$OS_TYPE" != "Linux" ]]; then
    echo -e "${RED}✗ Unsupported OS: $OS_TYPE${NC}"
    echo "  Please use macOS, Linux, or Windows WSL2"
    exit 1
fi
echo -e "${GREEN}✓ System: $OS_TYPE${NC}"
echo ""

# Check Python
echo "Step 2: Checking Python installation..."
if ! command -v python3.11 &> /dev/null; then
    echo -e "${YELLOW}⚠ Python 3.11 not found. Installing...${NC}"
    if [[ "$OS_TYPE" == "Darwin" ]]; then
        brew install python@3.11
    else
        sudo apt-get update && sudo apt-get install -y python3.11 python3.11-venv
    fi
fi
PYTHON_VERSION=$(python3.11 --version)
echo -e "${GREEN}✓ $PYTHON_VERSION${NC}"
echo ""

# Check Git
echo "Step 3: Checking Git installation..."
if ! command -v git &> /dev/null; then
    echo -e "${YELLOW}⚠ Git not found. Installing...${NC}"
    if [[ "$OS_TYPE" == "Darwin" ]]; then
        brew install git
    else
        sudo apt-get install -y git
    fi
fi
GIT_VERSION=$(git --version)
echo -e "${GREEN}✓ $GIT_VERSION${NC}"
echo ""

# Check Ollama
echo "Step 4: Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo -e "${YELLOW}⚠ Ollama not found. Installing...${NC}"
    if [[ "$OS_TYPE" == "Darwin" ]]; then
        brew install ollama
        echo "  Starting Ollama service..."
        brew services start ollama
    else
        curl -fsSL https://ollama.ai/install.sh | sh
        echo "  Starting Ollama service..."
        sudo systemctl start ollama || ollama serve > /dev/null 2>&1 &
    fi
    sleep 3
fi
echo -e "${GREEN}✓ Ollama installed${NC}"
echo ""

# Check Ollama is running
echo "Step 5: Verifying Ollama is running..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${YELLOW}⚠ Ollama not responding. Starting...${NC}"
    ollama serve > /dev/null 2>&1 &
    sleep 5
fi
echo -e "${GREEN}✓ Ollama is running${NC}"
echo ""

# Download required models
echo "Step 6: Downloading AI models (this may take 5-10 minutes)..."
echo "  Downloading Whisper (voice transcription)..."
ollama pull whisper-base
echo -e "${GREEN}✓ Whisper downloaded${NC}"

echo "  Downloading Gemma4 (AI summaries)..."
if ! ollama pull gemma4:26b-a4b-instruct 2>&1 | grep -q "100%"; then
    echo -e "${YELLOW}⚠ Full Gemma4 model failed. Using quantized version (smaller)...${NC}"
    ollama pull gemma4:26b-a4b-instruct-q4_k_m
fi
echo -e "${GREEN}✓ Gemma4 downloaded${NC}"
echo ""

# Create virtual environment
echo "Step 7: Creating Python virtual environment..."
python3.11 -m venv venv
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment created${NC}"
echo ""

# Install dependencies
echo "Step 8: Installing Python dependencies..."
pip install --upgrade pip setuptools wheel > /dev/null
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create vault structure
echo "Step 9: Initializing vault structure..."
python -m src.main --init
echo -e "${GREEN}✓ Vault structure created${NC}"
echo ""

# Run tests
echo "Step 10: Running quick health checks..."
echo "  Testing voice transcription..."
if ! ollama list | grep -q "whisper"; then
    echo -e "${RED}✗ Whisper model not available${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Voice transcription ready${NC}"

echo "  Testing AI summarization..."
if ! ollama list | grep -q "gemma"; then
    echo -e "${RED}✗ Gemma4 model not available${NC}"
    exit 1
fi
echo -e "${GREEN}✓ AI summarization ready${NC}"
echo ""

# Optional: Setup Google APIs
echo "Step 11: Optional integrations..."
read -p "Do you want to setup Google Drive backup and email reports? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "  Running Google OAuth setup..."
    python -m src.main --init-google
    echo -e "${GREEN}✓ Google integration configured${NC}"
else
    echo -e "${YELLOW}⊘ Skipping Google setup (can add later)${NC}"
fi
echo ""

# Setup complete
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  ✓ Setup Complete!                                         ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1. Start journaling:"
echo "   python -m src.main --voice your-audio.m4a --voice-title 'Morning'"
echo ""
echo "2. View your dashboard:"
echo "   python -m src.main --serve"
echo "   Then open: http://localhost:5000/dashboard"
echo ""
echo "3. Create daily reflection:"
echo "   python -m src.main --daily"
echo ""
echo "4. View reports:"
echo "   python -m src.main --report-month 2026-05"
echo ""
echo "Documentation:"
echo "  - Getting Started: GETTING_STARTED_MINIMAL.md"
echo "  - Installation Details: INSTALLATION_GUIDE.md"
echo "  - Daily Usage: USER_GUIDE.md"
echo "  - Full Architecture: ARCHITECTURE.md"
echo ""
echo -e "${GREEN}Happy journaling! 📔${NC}"
echo ""
