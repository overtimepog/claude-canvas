"""
Manifest tracker — persists what has been downloaded so we never redo work.
"""

import json
import os


def load(path):
    path = os.path.abspath(path)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}


def save(manifest, path):
    path = os.path.abspath(path)
    with open(path, "w") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)


def is_current(manifest, key, updated_at, size=None):
    entry = manifest.get(key)
    if not entry:
        return False
    if entry.get("updated_at") != updated_at:
        return False
    local_path = entry.get("local_path", "")
    if not os.path.exists(local_path):
        return False
    if size is not None and os.path.getsize(local_path) != size:
        return False
    return True


def record(manifest, key, local_path, updated_at, size=None, extra=None):
    entry = {
        "local_path": local_path,
        "updated_at": updated_at,
    }
    if size is not None:
        entry["size"] = size
    if extra:
        entry.update(extra)
    manifest[key] = entry
