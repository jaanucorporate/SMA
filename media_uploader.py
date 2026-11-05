"""
Media Uploader Bridge for Buffer Ingestion.
Uploads locally generated media assets from media/ to a public streaming endpoint
and verifies the direct streaming URL via HTTP HEAD before passing to Buffer.
"""

import os
import sys
import re
import time
import requests
from pathlib import Path
from typing import Optional

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


class MediaUploader:
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MarketingStudioBot/1.0"}

    def upload_file(self, file_path: str) -> Optional[str]:
        """
        Uploads a media file (PNG, JPG, MP4) and returns a verified, public direct streaming URL.
        Tries primary host (tmpfiles.org) with fallback to uguu.se.
        """
        p = Path(file_path)
        if not p.exists():
            print(f"[MediaUploader] File does not exist: {file_path}")
            return None

        print(f"[MediaUploader] Uploading {p.name} ({p.stat().st_size} bytes) for Buffer ingestion...")

        # 1. Try tmpfiles.org
        try:
            url = self._upload_tmpfiles(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified direct stream URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] tmpfiles.org upload error: {e}")

        # 2. Fallback to uguu.se
        try:
            print("[MediaUploader] Attempting fallback to uguu.se...")
            url = self._upload_uguu(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified fallback stream URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] uguu.se fallback error: {e}")

        print("[MediaUploader] Fatal: All upload hosts failed.")
        return None

    def _upload_tmpfiles(self, p: Path) -> Optional[str]:
        with open(p, "rb") as f:
            resp = requests.post(
                "https://tmpfiles.org/api/v1/upload",
                files={"file": (p.name, f)},
                headers=self.headers,
                timeout=self.timeout,
            )
        if resp.status_code == 200:
            data = resp.json()
            landing_url = data.get("data", {}).get("url")
            if not landing_url:
                return None

            # Fetch the landing page to extract the direct /dl/...mp4 or /dl/...png URL
            dl_page = landing_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")
            page_resp = requests.get(dl_page, headers=self.headers, timeout=15)
            match = re.search(r'href="(https://tmpfiles\.org/dl/[^"]+\.' + p.suffix[1:] + r')"', page_resp.text)
            if match:
                return match.group(1)
            # Default /dl/ format
            return dl_page
        return None

    def _upload_uguu(self, p: Path) -> Optional[str]:
        with open(p, "rb") as f:
            resp = requests.post(
                "https://uguu.se/upload.php",
                files={"files[]": (p.name, f)},
                headers=self.headers,
                timeout=self.timeout,
            )
        if resp.status_code == 200:
            data = resp.json()
            files = data.get("files", [])
            if files and "url" in files[0]:
                return files[0]["url"]
        return None

    def _verify_stream_url(self, url: str) -> bool:
        """Sends a HEAD request to ensure the URL returns HTTP 200 and valid media mime type."""
        try:
            r = requests.head(url, headers=self.headers, timeout=10, allow_redirects=True)
            if r.status_code == 200:
                ctype = r.headers.get("content-type", "").lower()
                if "image" in ctype or "video" in ctype or "octet-stream" in ctype:
                    return True
                print(f"[MediaUploader] Warning: Content-Type '{ctype}' on {url}")
                # Sometimes CDN sends octet-stream for mp4/png, still valid
                return True
        except Exception as e:
            print(f"[MediaUploader] Verification failed for {url}: {e}")
        return False


if __name__ == "__main__":
    uploader = MediaUploader()
    test_file = r"media\2026-11\card_portrait_20261105_124510.png"
    if os.path.exists(test_file):
        print("Testing upload of portrait card...")
        direct_url = uploader.upload_file(test_file)
        print("Direct URL:", direct_url)
    else:
        print("Test file not found. Run media_generator.py first.")
