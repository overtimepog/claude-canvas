---
name: canvas-folders
description: Browse Canvas LMS course file folders and their contents. Use when the user wants to see what files are in Canvas folders, explore course files, or check a specific folder.
allowed-tools: Bash(python3 *)
argument-hint: "<alias> [-v]"
---

# Browse Canvas Folders

List all folders in a Canvas course. Add `-v` or `--verbose` to see files inside each folder.

Run:

```bash
python3 ~/.canvas-cli/canvas_runner.py folders "$ARGUMENTS"
```

For verbose output:

```bash
python3 ~/.canvas-cli/canvas_runner.py folders "<alias>" --verbose
```
