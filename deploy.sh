#!/bin/bash

# Personal Journaling System - Deployment Script
# Automates setup of all phases

set -e

echo "🚀 Personal Journaling System - Deployment"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."

# Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 not found${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"

# Node (for plugin)
if ! command -v npm &> /dev/null; then
    echo -e "${YELLOW}⚠ Node/npm not found (optional, for plugin rebuild)${NC}"
else
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓ Node $NODE_VERSION${NC}"
fi

# Vault directory
VAULT_PATH=~/Obsidian\ Vaults/Personal
if [ ! -d "$VAULT_PATH" ]; then
    echo -e "${YELLOW}⚠ Vault not found at $VAULT_PATH${NC}"
    echo "  Creating vault structure..."
    mkdir -p "$VAULT_PATH"/{00-Daily\ Notes,02-Voice\ Journals,03-Planning/{Weekly,Monthly},05-Reference}
    echo -e "${GREEN}✓ Vault created${NC}"
else
    echo -e "${GREEN}✓ Vault exists at $VAULT_PATH${NC}"
fi

echo ""
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"

echo ""
echo "🔨 Building Obsidian plugin..."
cd obsidian-plugin
npm install > /dev/null 2>&1
npm run build > /dev/null 2>&1
echo -e "${GREEN}✓ Plugin built${NC}"
cd ..

echo ""
echo "📍 Installing plugin to Obsidian..."
PLUGIN_DIR=~/.obsidian/plugins/personal-journaling-insights
mkdir -p "$PLUGIN_DIR"
cp obsidian-plugin/manifest.json "$PLUGIN_DIR/"
cp obsidian-plugin/main.js "$PLUGIN_DIR/"
cp obsidian-plugin/styles.css "$PLUGIN_DIR/"
echo -e "${GREEN}✓ Plugin installed to $PLUGIN_DIR${NC}"

echo ""
echo "✅ Testing system..."

# Test Python imports
python3 << 'EOF'
try:
    from src.main import PersonalJournalingSystem
    from src.automations import SchedulerManager
    from src.analytics import SemanticSearch
    print("\033[0;32m✓ All imports successful\033[0m")
except Exception as e:
    print(f"\033[0;31m✗ Import failed: {e}\033[0m")
    exit(1)
EOF

echo ""
echo "🎯 Deployment Complete!"
echo ""
echo "Next steps:"
echo "1. Open Obsidian and reload plugins (Cmd+R)"
echo "2. Enable 'Personal Journaling - Insights Widget' in Community plugins"
echo "3. Start scheduler: python3 run_scheduler.py"
echo "4. Test with voice: python3 -c 'from src.main import PersonalJournalingSystem; s = PersonalJournalingSystem(); print(\"✓ Ready\")'"
echo ""
echo "📖 See DEPLOYMENT.md for detailed instructions"
echo "📚 See README.md for feature overview"
echo ""
