#!/usr/bin/env python3
"""
canvas_runner.py — CLI entry point for Canvas skills.
Called by Claude Code skills via Bash. Lives at ~/.canvas-cli/canvas_runner.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.canvas-cli"))

from canvas_tools.api import CanvasAPI
from canvas_tools.config import load as load_config, save as save_config, get_token, get_base_url, add_course, get_course, list_courses
from canvas_tools.downloader import Downloader
from canvas_tools import manifest as mf_mod


def get_api(config, course_alias=None):
    token = get_token(config)
    base = get_base_url(config)
    if not token or not base:
        print("ERROR: Not configured. Run /canvas-setup or re-run setup.sh")
        sys.exit(1)
    if course_alias:
        c = get_course(config, course_alias)
        if not c:
            print(f"ERROR: Course '{course_alias}' not found. Use /canvas-add first.")
            sys.exit(1)
        return CanvasAPI(base, token, c["course_id"]), c
    return CanvasAPI(base, token, 0), None


def cmd_test():
    config = load_config()
    api, _ = get_api(config)
    courses = api.get_user_courses()
    print(f"Connected! {len(courses)} active courses found.")
    for c in courses[:10]:
        print(f"  [{c['id']}] {c.get('name', 'Unnamed')}")


def cmd_add(alias, course_id, directory):
    config = load_config()
    course_id = int(course_id)
    save_dir = os.path.abspath(directory)
    name = alias
    try:
        api = CanvasAPI(get_base_url(config), get_token(config), course_id)
        info = api.get_course_info()
        name = info.get("name", alias)
        print(f"Course: {name}")
    except Exception:
        pass
    os.makedirs(save_dir, exist_ok=True)
    add_course(config, alias, course_id, save_dir, name)
    print(f"Added '{alias}' → {save_dir}")


def cmd_courses():
    config = load_config()
    courses = list_courses(config)
    if not courses:
        print("No courses registered.")
        return
    print(f"{'Alias':<15} {'ID':<12} {'Name':<40} {'Dir'}")
    print("─" * 90)
    for alias, c in courses.items():
        print(f"{alias:<15} {c['course_id']:<12} {c.get('name', ''):<40} {c['save_dir']}")


def cmd_ls(alias):
    config = load_config()
    api, course = get_api(config, alias)
    print(f"\nModules for {course.get('name', alias)}:")
    print("─" * 60)
    modules = api.get_modules(include_items=True)
    for m in modules:
        items = m.get("items", [])
        types = {}
        for i in items:
            t = i.get("type", "Other")
            types[t] = types.get(t, 0) + 1
        detail = ", ".join(f"{v} {k.lower()}s" for k, v in types.items()) if types else "empty"
        print(f"  {m['name']}  ({detail})")

    print(f"\nFolders:")
    print("─" * 60)
    try:
        folders = api.get_folders()
        for f in folders:
            if f.get("files_count", 0) == 0:
                continue
            print(f"  {f['full_name']}  ({f['files_count']} files)")
    except Exception as e:
        print(f"  Could not list: {e}")


def cmd_folders(alias, verbose=False):
    config = load_config()
    api, course = get_api(config, alias)
    print(f"\nFolders for {course.get('name', alias)}:")
    print("─" * 60)
    folders = api.get_folders()
    for f in folders:
        fc = f.get("files_count", 0)
        print(f"  [{f['id']}] {f['full_name']}  ({fc} files)")
        if verbose and fc > 0:
            try:
                resp = api._session.get(f"{api.base}/api/v1/folders/{f['id']}/files", params={"per_page": 100}, timeout=15)
                if resp.ok:
                    for fi in resp.json():
                        print(f"         {fi['display_name']}  ({fi.get('size', 0):,} bytes)")
            except Exception:
                pass


def cmd_download(alias, force=False, no_pdf=False, include_videos=False):
    config = load_config()
    api, course = get_api(config, alias)
    save_dir = course["save_dir"]
    manifest_path = os.path.join(save_dir, ".canvas_manifest.json")
    if force and os.path.exists(manifest_path):
        os.remove(manifest_path)
        print("Manifest cleared.\n")
    dl = Downloader(api, save_dir, manifest_path, convert_pptx=not no_pdf, skip_videos=not include_videos)
    dl.download_all()


def cmd_status(alias):
    config = load_config()
    _, course = get_api(config, alias)
    save_dir = course["save_dir"]
    manifest_path = os.path.join(save_dir, ".canvas_manifest.json")
    mf = mf_mod.load(manifest_path)
    total = len(mf)
    files = sum(1 for k in mf if k.startswith("file:"))
    pages = sum(1 for k in mf if k.startswith("page:"))
    urls = sum(1 for k in mf if k.startswith("url:"))
    missing = sum(1 for v in mf.values() if v.get("local_path") and not os.path.exists(v["local_path"]))

    print(f"\nStatus for {course.get('name', alias)}:")
    print(f"  Directory  : {save_dir}")
    print(f"  Tracked    : {total} items ({files} files, {pages} pages, {urls} links)")
    if missing:
        print(f"  Missing    : {missing} files on disk")
    else:
        print(f"  All files present on disk")

    folders = {}
    for v in mf.values():
        lp = v.get("local_path", "")
        if lp and os.path.exists(lp):
            rel = os.path.relpath(lp, save_dir)
            top = rel.split(os.sep)[0]
            folders[top] = folders.get(top, 0) + 1
    if folders:
        print(f"\n  By folder:")
        for f, c in sorted(folders.items()):
            print(f"    {f:<25} {c} files")


def cmd_setup(base_url, token):
    config = load_config()
    config["base_url"] = base_url.rstrip("/")
    config["token"] = token
    save_config(config)
    print("Config updated.")
    cmd_test()


def main():
    if len(sys.argv) < 2:
        print("Usage: canvas_runner.py <command> [args...]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "test":
        cmd_test()
    elif cmd == "add" and len(sys.argv) >= 5:
        cmd_add(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "courses":
        cmd_courses()
    elif cmd == "ls" and len(sys.argv) >= 3:
        cmd_ls(sys.argv[2])
    elif cmd == "folders" and len(sys.argv) >= 3:
        verbose = "--verbose" in sys.argv
        cmd_folders(sys.argv[2], verbose)
    elif cmd == "download" and len(sys.argv) >= 3:
        force = "--force" in sys.argv
        no_pdf = "--no-pdf" in sys.argv
        include_videos = "--include-videos" in sys.argv
        cmd_download(sys.argv[2], force, no_pdf, include_videos)
    elif cmd == "status" and len(sys.argv) >= 3:
        cmd_status(sys.argv[2])
    elif cmd == "setup" and len(sys.argv) >= 4:
        cmd_setup(sys.argv[2], sys.argv[3])
    else:
        print(f"Unknown command or missing args: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
