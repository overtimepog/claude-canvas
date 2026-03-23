---
name: canvas-setup
description: Configure Canvas LMS credentials (API token and base URL). Use when the user wants to set up Canvas, change their Canvas token, or reconfigure their Canvas connection.
disable-model-invocation: true
allowed-tools: Bash(python3 *)
argument-hint: "<base-url> <token>"
---

# Canvas Setup

Configure or reconfigure Canvas LMS API credentials.

If the user provides arguments, extract the base URL and token from them.
If not, ask the user for:
1. Their Canvas base URL (e.g. `https://psu.instructure.com`)
2. Their Canvas API token (generated at `<base-url>/profile/settings` → **+ New Access Token**)

Then run:

```bash
python3 ~/.canvas-cli/canvas_runner.py setup "<base_url>" "<token>"
```

This saves credentials to `~/.canvas-cli/config.json` and tests the connection.
