---
name: canvas-add
description: Register a Canvas LMS course for downloading. Use when the user wants to add a new course, register a course, or provides a Canvas course URL.
disable-model-invocation: true
allowed-tools: Bash(python3 *)
argument-hint: "<alias> <course-id> <save-directory>"
---

# Add a Canvas Course

Register a course so it can be downloaded with `/canvas-download`.

## Arguments

Parse from `$ARGUMENTS`:
- **alias**: Short name (e.g. `eti301`, `hcdd264`)
- **course_id**: The numeric ID from the Canvas URL (e.g. `https://psu.instructure.com/courses/2436215` → `2436215`)
- **directory**: Where to save files (e.g. `~/Documents/ETI 301`)

If the user provides a Canvas URL, extract the course ID from it.
If arguments are missing, ask the user.

Run:

```bash
python3 ~/.canvas-cli/canvas_runner.py add "<alias>" "<course_id>" "<directory>"
```
