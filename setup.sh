#!/bin/bash
# claude-canvas setup — installs Canvas LMS skills for Claude Code
set -e

INSTALL_DIR="$HOME/.canvas-cli"
SKILLS_DIR="$HOME/.claude/skills"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "╔══════════════════════════════════════╗"
echo "║   Claude Canvas — Setup              ║"
echo "╚══════════════════════════════════════╝"
echo ""

# 1. Install Python backend
echo "→ Installing canvas_tools to $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"
cp -r "$SCRIPT_DIR/canvas_tools" "$INSTALL_DIR/canvas_tools"
cp "$SCRIPT_DIR/scripts/canvas_runner.py" "$INSTALL_DIR/canvas_runner.py"

# 2. Configure credentials
CONFIG="$INSTALL_DIR/config.json"
if [ -f "$CONFIG" ]; then
    echo ""
    echo "Existing config found at $CONFIG"
    read -p "Reconfigure? [y/N]: " reconfig
    if [ "$reconfig" != "y" ] && [ "$reconfig" != "Y" ]; then
        echo "Keeping existing config."
    else
        rm "$CONFIG"
    fi
fi

if [ ! -f "$CONFIG" ]; then
    echo ""
    read -p "Canvas base URL (e.g. https://psu.instructure.com): " base_url
    read -p "Canvas API token: " token
    echo ""

    cat > "$CONFIG" << CONF
{
  "token": "$token",
  "base_url": "${base_url%/}",
  "courses": {}
}
CONF
    echo "Config saved to $CONFIG"

    # Test connection
    echo ""
    echo "Testing connection..."
    python3 "$INSTALL_DIR/canvas_runner.py" test 2>/dev/null && echo "✓ Connected!" || echo "✗ Could not connect. Check your token and URL."
fi

# 3. Install skills
echo ""
echo "→ Installing skills to $SKILLS_DIR..."
mkdir -p "$SKILLS_DIR"

for skill_dir in "$SCRIPT_DIR/skills"/canvas-*; do
    skill_name="$(basename "$skill_dir")"
    target="$SKILLS_DIR/$skill_name"
    rm -rf "$target"
    cp -r "$skill_dir" "$target"
    echo "  ✓ /$skill_name"
done

echo ""
echo "╔══════════════════════════════════════╗"
echo "║   Setup complete!                    ║"
echo "╚══════════════════════════════════════╝"
echo ""
echo "Available commands in Claude Code:"
echo "  /canvas-setup     — reconfigure token/URL"
echo "  /canvas-add       — register a course"
echo "  /canvas-courses   — list registered courses"
echo "  /canvas-download  — download course content"
echo "  /canvas-ls        — list modules & folders"
echo "  /canvas-folders   — browse course folders"
echo "  /canvas-status    — show download status"
echo ""
echo "Quick start:"
echo "  1. Open Claude Code"
echo "  2. Type: /canvas-add mycourse 12345 ~/Documents/MyCourse"
echo "  3. Type: /canvas-download mycourse"
