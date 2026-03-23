---
name: canvas-status
description: Show download status for a Canvas LMS course — how many files are tracked, what's missing, breakdown by folder. Use when the user wants to check if downloads are complete or see what they have.
allowed-tools: Bash(python3 *)
argument-hint: "<alias>"
---

# Canvas Download Status

Show what has been downloaded for a registered course.

Run:

```bash
python3 ~/.canvas-cli/canvas_runner.py status "$ARGUMENTS"
```

Report the results to the user, highlighting any missing files.
