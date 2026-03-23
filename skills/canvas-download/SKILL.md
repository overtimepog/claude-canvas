---
name: canvas-download
description: Download all content from a registered Canvas LMS course. Downloads files, pages, and folder contents. Auto-converts non-PDF/DOCX files to PDF for NotebookLM compatibility. Use when the user wants to download, sync, or update course materials.
disable-model-invocation: true
allowed-tools: Bash(python3 *)
argument-hint: "<alias> [--force] [--no-pdf] [--include-videos]"
---

# Download Canvas Course Content

Download all content for a registered course. Manifest-backed — only downloads new or updated files.

## What it does

1. Downloads all files from Canvas modules (lectures, readings, briefs, assignments)
2. Downloads all files from Canvas course folders (catches content not in modules)
3. Downloads wiki pages as HTML
4. Converts `.pptx`, `.ppt`, `.xlsx`, `.xls`, `.doc` to PDF (for NotebookLM)
5. Organizes into: `Lectures/pptx/`, `Lectures/pdf/`, `Readings/`, `Briefs/`, `Assignments/`, `Other/`

## Arguments

Parse from `$ARGUMENTS`:
- **alias** (required): The course alias from `/canvas-add`
- **--force**: Clear manifest and re-download everything
- **--no-pdf**: Skip PDF conversion
- **--include-videos**: Include video files (skipped by default)

Run:

```bash
python3 ~/.canvas-cli/canvas_runner.py download "<alias>" [--force] [--no-pdf] [--include-videos]
```

Show the user the output summary when complete.
