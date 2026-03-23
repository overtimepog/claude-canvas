# claude-canvas

Claude Code skills for downloading and managing Canvas LMS course content. Run setup once, then use slash commands in any Claude Code session.

## Install

```bash
git clone https://github.com/overtimepog/claude-canvas.git
cd claude-canvas
chmod +x setup.sh
./setup.sh
```

The setup script will:
1. Ask for your Canvas base URL and API token
2. Install the Python backend to `~/.canvas-cli/`
3. Install skills to `~/.claude/skills/`

### Requirements

- Python 3.7+ with `requests` (`pip install requests`)
- [LibreOffice](https://www.libreoffice.org/) for PDF conversion (optional)
  - macOS: `brew install --cask libreoffice`

### Get a Canvas API Token

Go to `https://your-canvas.instructure.com/profile/settings` → **+ New Access Token**

## Skills

| Skill | Description |
|-------|-------------|
| `/canvas-setup` | Configure or reconfigure Canvas credentials |
| `/canvas-add <alias> <course-id> <dir>` | Register a course |
| `/canvas-courses` | List registered courses |
| `/canvas-download <alias> [--force]` | Download all course content |
| `/canvas-ls <alias>` | List modules and folders |
| `/canvas-folders <alias> [-v]` | Browse course file folders |
| `/canvas-status <alias>` | Show download status |

## Quick Start

```
# In Claude Code:
/canvas-add eti301 2436215 ~/Documents/ETI-301
/canvas-download eti301
```

## What Gets Downloaded

- **Modules**: All files, wiki pages, and external URLs from every module
- **Folders**: All files from Canvas course folders (catches content not linked in modules)
- **Conversion**: `.pptx`, `.ppt`, `.xlsx`, `.xls`, `.doc` auto-converted to PDF

## File Organization

```
course-directory/
├── Lectures/
│   ├── pptx/          # Original PowerPoints
│   └── pdf/           # Converted PDFs
├── Readings/          # PDF readings
├── Briefs/            # Course briefs
├── Assignments/       # Labs, worksheets
└── Other/
    ├── Pages/         # Canvas wiki pages as HTML
    └── pdf/           # Converted misc files
```

## How It Works

Each skill calls `~/.canvas-cli/canvas_runner.py` which uses the `canvas_tools` Python package to interact with the Canvas LMS REST API. A `.canvas_manifest.json` in each course directory tracks what's been downloaded so repeat runs are instant.

## License

MIT
