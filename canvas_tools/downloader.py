"""
Core download engine — handles modules, folders, pages, and file conversion.
"""

import os
import re

from . import manifest as mf_mod
from .classify import classify
from .convert import to_pdf, needs_conversion, NATIVE_FORMATS


class Downloader:
    def __init__(self, api, save_dir, manifest_path=None, convert_pptx=True, skip_videos=True):
        self.api = api
        self.save_dir = save_dir
        self.convert = convert_pptx
        self.skip_videos = skip_videos
        self.manifest_path = manifest_path or os.path.join(save_dir, ".canvas_manifest.json")
        self.mf = mf_mod.load(self.manifest_path)
        self.stats = {"skipped": 0, "downloaded": 0, "failed": []}

    def save_manifest(self):
        mf_mod.save(self.mf, self.manifest_path)

    # ── Helpers ──────────────────────────────────────────────────────────

    def _dest_for(self, folder, out_name, ext):
        """Build destination path. Non-native formats go into <folder>/<ext>/ subfolders."""
        ext_lower = ext.lower().lstrip(".")
        if ext.lower() not in NATIVE_FORMATS and ext_lower:
            return os.path.join(self.save_dir, folder, ext_lower, out_name)
        return os.path.join(self.save_dir, folder, out_name)

    def _convert_if_needed(self, dest, folder):
        """Convert non-NotebookLM formats to PDF. Places PDFs in <folder>/pdf/."""
        if not self.convert:
            return
        if not needs_conversion(dest):
            return
        pdf_dir = os.path.join(self.save_dir, folder, "pdf")
        pdf_name = os.path.splitext(os.path.basename(dest))[0] + ".pdf"
        pdf_path = os.path.join(pdf_dir, pdf_name)
        if not os.path.exists(pdf_path):
            pdf = to_pdf(dest, pdf_dir)
            if pdf:
                print(f"  [PDF]  {folder}/pdf/{os.path.basename(pdf)}")

    def _download_file_by_meta(self, meta, key, folder, out_name, ext):
        """Download a file given its Canvas metadata."""
        updated_at = meta.get("updated_at", "")
        size = meta.get("size", 0)

        # Check manifest
        if mf_mod.is_current(self.mf, key, updated_at, size):
            lp = self.mf[key]["local_path"]
            self._convert_if_needed(lp, folder)
            self.stats["skipped"] += 1
            print(f"  [SKIP] {os.path.basename(lp)}")
            return

        dest = self._dest_for(folder, out_name + ext, ext)
        os.makedirs(os.path.dirname(dest), exist_ok=True)

        try:
            dl_url = meta.get("url", "")
            written = self.api.download_file(dl_url, dest)
            mf_mod.record(self.mf, key, dest, updated_at, written)
            self.stats["downloaded"] += 1
            print(f"  [OK]   {folder}/{out_name}{ext} ({written:,} bytes)")
            self._convert_if_needed(dest, folder)
        except Exception as e:
            self.stats["failed"].append((out_name + ext, str(e)))
            print(f"  [FAIL] {out_name}{ext} — {e}")

    # ── Module items ─────────────────────────────────────────────────────

    def handle_file_item(self, item, module_name):
        """Download a File-type module item."""
        fid = item["content_id"]
        key = f"file:{fid}"

        # Quick skip via manifest
        entry = self.mf.get(key)
        if entry and os.path.exists(entry.get("local_path", "")):
            lp = entry["local_path"]
            # Determine folder from path for conversion
            rel = os.path.relpath(lp, self.save_dir)
            folder = rel.split(os.sep)[0]
            self._convert_if_needed(lp, folder)
            self.stats["skipped"] += 1
            print(f"  [SKIP] {os.path.basename(lp)}")
            return

        try:
            meta = self.api.get_file_meta(fid)
        except Exception as e:
            self.stats["failed"].append((item.get("title", str(fid)), str(e)))
            print(f"  [FAIL] file {fid} metadata — {e}")
            return

        orig = meta.get("filename", "").replace("+", " ") or meta.get("display_name", f"file_{fid}")
        ext = os.path.splitext(orig)[1]

        if self.skip_videos and ext.lower() in (".mp4", ".mov", ".avi", ".mkv"):
            print(f"  [SKIP] {orig} (video)")
            return

        folder, out_name = classify(module_name, item.get("title", orig), orig)
        self._download_file_by_meta(meta, key, folder, out_name, ext)

    def handle_page_item(self, item):
        """Download a Page-type module item as .html."""
        slug = item.get("page_url", "")
        if not slug:
            return
        key = f"page:{slug}"

        entry = self.mf.get(key)
        if entry and os.path.exists(entry.get("local_path", "")):
            self.stats["skipped"] += 1
            print(f"  [SKIP] {os.path.basename(entry['local_path'])}")
            return

        try:
            page = self.api.get_page(slug)
        except Exception as e:
            self.stats["failed"].append((slug, str(e)))
            print(f"  [FAIL] page {slug} — {e}")
            return

        updated_at = page.get("updated_at", "")
        if mf_mod.is_current(self.mf, key, updated_at):
            self.stats["skipped"] += 1
            print(f"  [SKIP] page {slug} (up to date)")
            return

        body = page.get("body", "")
        if not body or not body.strip():
            return

        title = page.get("title", slug)
        clean = re.sub(r"[^\w\s-]", "", title).strip().replace(" ", "_")
        dest = os.path.join(self.save_dir, "Other", "Pages", f"{clean}.html")
        os.makedirs(os.path.dirname(dest), exist_ok=True)

        html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title}</title></head><body>\n{body}\n</body></html>"
        with open(dest, "w", encoding="utf-8") as f:
            f.write(html)

        mf_mod.record(self.mf, key, dest, updated_at, len(html))
        self.stats["downloaded"] += 1
        print(f"  [OK]   Other/Pages/{clean}.html")

    def handle_external_url(self, item):
        key = f"url:{item.get('id', '')}"
        if key not in self.mf:
            mf_mod.record(self.mf, key, "", "", extra={
                "url": item.get("external_url", ""),
                "title": item.get("title", ""),
            })

    # ── Folder-based download ────────────────────────────────────────────

    def download_folder(self, folder_id, folder_name, local_subfolder=None):
        """Download all files from a Canvas folder."""
        if local_subfolder is None:
            # Map Canvas folder names to local folders
            fn = folder_name.lower()
            if "reading" in fn:
                local_subfolder = "Readings"
            elif "lecture" in fn or "slide" in fn:
                local_subfolder = "Lectures"
            elif "assignment" in fn or "lab" in fn:
                local_subfolder = "Assignments"
            else:
                # Use the Canvas folder name cleaned up
                clean = re.sub(r"[^\w\s-]", "", folder_name).strip().replace(" ", "_")
                local_subfolder = os.path.join("Other", clean) if clean else "Other"

        print(f"\n── Folder: {folder_name} → {local_subfolder} ──")
        try:
            files = self._paginate_folder(folder_id)
        except Exception as e:
            print(f"  [FAIL] Could not list folder: {e}")
            return

        for f in files:
            fid = f["id"]
            key = f"file:{fid}"
            ext = os.path.splitext(f.get("display_name", ""))[1]

            if self.skip_videos and ext.lower() in (".mp4", ".mov", ".avi", ".mkv"):
                print(f"  [SKIP] {f.get('display_name', '')} (video)")
                continue

            # Quick skip — if already in manifest, use the ORIGINAL folder for conversion
            entry = self.mf.get(key)
            if entry and os.path.exists(entry.get("local_path", "")):
                lp = entry["local_path"]
                rel = os.path.relpath(lp, self.save_dir)
                original_folder = rel.split(os.sep)[0]
                self._convert_if_needed(lp, original_folder)
                self.stats["skipped"] += 1
                print(f"  [SKIP] {f.get('display_name', '')}")
                continue

            orig = f.get("display_name", f.get("filename", f"file_{fid}"))
            clean = re.sub(r"\.(pptx?|docx?|xlsx?|pdf|csv|mp4|html)$", "", orig, flags=re.IGNORECASE)
            clean = re.sub(r"[^\w\s-]", "", clean).strip()
            clean = re.sub(r"\s+", "_", clean)

            self._download_file_by_meta(f, key, local_subfolder, clean, ext)

    def _paginate_folder(self, folder_id):
        """Get all files in a folder with pagination."""
        results = []
        url = f"{self.api.base}/api/v1/folders/{folder_id}/files"
        params = {"per_page": 100}
        while url:
            resp = self.api._session.get(url, params=params, timeout=30)
            resp.raise_for_status()
            results.extend(resp.json())
            params = None
            url = None
            for part in resp.headers.get("Link", "").split(","):
                if 'rel="next"' in part:
                    url = part.split("<")[1].split(">")[0]
        return results

    # ── Full course download ─────────────────────────────────────────────

    def download_all(self):
        """Download everything: modules + all course folders."""
        # Phase 1: Modules
        print("Fetching modules...")
        modules = self.api.get_modules(include_items=True)
        print(f"Found {len(modules)} modules\n")

        module_file_ids = set()
        total_items = 0

        for m in modules:
            mod_name = m.get("name", "Unknown")
            items = m.get("items", [])
            if not items:
                continue
            print(f"── {mod_name} ({len(items)} items) ──")
            for item in items:
                itype = item.get("type", "")
                total_items += 1

                if itype == "File":
                    module_file_ids.add(item.get("content_id"))
                    self.handle_file_item(item, mod_name)
                elif itype == "Page":
                    self.handle_page_item(item)
                elif itype == "ExternalUrl":
                    self.handle_external_url(item)
            print()

        # Phase 2: Course folders (catches files not linked in modules)
        print("Fetching course folders...")
        try:
            folders = self.api.get_folders()
        except Exception as e:
            print(f"  Could not list folders: {e}")
            folders = []

        for folder in folders:
            fname = folder.get("full_name", "")
            fcount = folder.get("files_count", 0)
            fid = folder["id"]

            # Skip empty, course_image, and unfiled (usually old zoom recordings)
            if fcount == 0:
                continue
            if "course_image" in fname:
                continue

            # Extract the subfolder name from "course files/Something"
            parts = fname.split("/", 1)
            subfolder_name = parts[1] if len(parts) > 1 else parts[0]

            if subfolder_name in ("", "course files"):
                subfolder_name = "Other"

            # Skip unfiled if it's all videos
            if "unfiled" in subfolder_name.lower():
                continue

            self.download_folder(fid, subfolder_name)

        self.save_manifest()

        # Summary
        print(f"\n{'='*50}")
        print(f"SUMMARY")
        print(f"  Module items scanned : {total_items}")
        print(f"  Skipped (up to date) : {self.stats['skipped']}")
        print(f"  Downloaded (new)     : {self.stats['downloaded']}")
        print(f"  Failed               : {len(self.stats['failed'])}")
        if self.stats["failed"]:
            for name, err in self.stats["failed"]:
                print(f"    - {name}: {err}")
        print(f"  Manifest entries     : {len(self.mf)}")
