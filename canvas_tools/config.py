"""
Configuration management — stores token, base URL, and course profiles.
Config lives at ~/.canvas-cli/config.json
"""

import json
import os

CONFIG_DIR = os.path.expanduser("~/.canvas-cli")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")


def _ensure_dir():
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"token": "", "base_url": "", "courses": {}}


def save(config):
    _ensure_dir()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def get_token(config):
    return config.get("token", "") or os.environ.get("CANVAS_TOKEN", "")


def get_base_url(config):
    return config.get("base_url", "") or os.environ.get("CANVAS_URL", "")


def add_course(config, alias, course_id, save_dir, name=None):
    config.setdefault("courses", {})[alias] = {
        "course_id": course_id,
        "save_dir": os.path.abspath(save_dir),
        "name": name or alias,
    }
    save(config)


def get_course(config, alias):
    return config.get("courses", {}).get(alias)


def list_courses(config):
    return config.get("courses", {})
