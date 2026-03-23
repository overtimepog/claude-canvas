"""
Canvas LMS API client — configurable per-course, with pagination and rate-limit handling.
"""

import requests
import time
import os


class CanvasAPI:
    def __init__(self, base_url, token, course_id):
        self.base = base_url.rstrip("/")
        self.course_id = course_id
        self._session = requests.Session()
        self._session.headers.update({"Authorization": f"Bearer {token}"})

    def _paginate(self, url, params=None):
        results = []
        while url:
            resp = self._session.get(url, params=params, timeout=30)
            if resp.status_code == 403 and "Rate Limit" in resp.text:
                wait = float(resp.headers.get("Retry-After", 2))
                time.sleep(wait)
                continue
            resp.raise_for_status()
            data = resp.json()
            if isinstance(data, list):
                results.extend(data)
            else:
                results.append(data)
            params = None
            url = None
            for part in resp.headers.get("Link", "").split(","):
                if 'rel="next"' in part:
                    url = part.split("<")[1].split(">")[0]
        return results

    def _course_url(self, path):
        return f"{self.base}/api/v1/courses/{self.course_id}/{path}"

    def get_modules(self, include_items=True):
        params = {"per_page": 100}
        if include_items:
            params["include[]"] = "items"
        return self._paginate(self._course_url("modules"), params)

    def get_module_items(self, module_id):
        return self._paginate(self._course_url(f"modules/{module_id}/items"), {"per_page": 100})

    def get_file_meta(self, file_id):
        resp = self._session.get(self._course_url(f"files/{file_id}"), timeout=30)
        resp.raise_for_status()
        return resp.json()

    def get_all_files(self):
        return self._paginate(self._course_url("files"), {"per_page": 100, "sort": "name", "order": "asc"})

    def get_folders(self):
        return self._paginate(self._course_url("folders"), {"per_page": 100})

    def get_page(self, page_url):
        resp = self._session.get(self._course_url(f"pages/{page_url}"), timeout=30)
        resp.raise_for_status()
        return resp.json()

    def get_pages(self):
        return self._paginate(self._course_url("pages"), {"per_page": 100})

    def get_assignments(self):
        return self._paginate(self._course_url("assignments"), {"per_page": 100})

    def get_course_info(self):
        resp = self._session.get(f"{self.base}/api/v1/courses/{self.course_id}", timeout=30)
        resp.raise_for_status()
        return resp.json()

    def get_user_courses(self, enrollment_state="active"):
        return self._paginate(
            f"{self.base}/api/v1/courses",
            {"per_page": 100, "enrollment_state": enrollment_state},
        )

    def download_file(self, url, dest_path):
        resp = self._session.get(url, allow_redirects=True, timeout=120, stream=True)
        resp.raise_for_status()
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(dest_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return os.path.getsize(dest_path)
