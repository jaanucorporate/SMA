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
    def __init__(self, timeout: int = 45):
        self.timeout = timeout
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MarketingStudioBot/1.0"}

    def upload_file(self, file_path: str) -> Optional[str]:
        """
        Uploads a media file (PNG, JPG, MP4) and returns a verified, public direct streaming URL.
        Primary host: uguu.se (fast, direct static streaming, fully compatible with Buffer crawler).
        Fallbacks: catbox.moe, tmpfiles.org.
        """
        p = Path(file_path)
        if not p.exists():
            print(f"[MediaUploader] File does not exist: {file_path}")
            return None

        print(f"[MediaUploader] Uploading {p.name} ({p.stat().st_size} bytes) for Buffer ingestion...")

        # 1. Primary: uguu.se (Fast, direct raw file, Buffer crawler compatible)
        try:
            url = self._upload_uguu(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified direct Uguu stream URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] uguu.se upload error: {e}")

        # 2. Fallback: catbox.moe
        try:
            print("[MediaUploader] Attempting fallback to catbox.moe...")
            url = self._upload_catbox(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified Catbox stream URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] catbox.moe fallback error: {e}")

        # 3. Fallback: tmpfiles.org
        try:
            print("[MediaUploader] Attempting fallback to tmpfiles.org...")
            url = self._upload_tmpfiles(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified tmpfiles fallback stream URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] tmpfiles.org fallback error: {e}")

        print("[MediaUploader] Fatal: All upload hosts failed.")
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

    def _upload_catbox(self, p: Path) -> Optional[str]:
        with open(p, "rb") as f:
            resp = requests.post(
                "https://catbox.moe/user/api.php",
                data={"reqtype": "fileupload"},
                files={"fileToUpload": (p.name, f)},
                headers=self.headers,
                timeout=self.timeout,
            )
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http://") or url.startswith("https://"):
                return url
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

            dl_page = landing_url.replace("tmpfiles.org/", "tmpfiles.org/dl/")
            try:
                page_resp = requests.get(dl_page, headers=self.headers, timeout=15)
                match = re.search(r'href="(https://tmpfiles\.org/dl/[^"]+\.' + p.suffix[1:] + r')"', page_resp.text)
                if match:
                    return match.group(1)
            except Exception:
                pass
            return dl_page
        return None

    def _verify_stream_url(self, url: str) -> bool:
        """Sends a HEAD or lightweight GET request to verify HTTP 200/206 status."""
        try:
            r = requests.head(url, headers=self.headers, timeout=10, allow_redirects=True)
            if r.status_code in [200, 206]:
                return True
        except Exception:
            pass
        try:
            r = requests.get(url, headers=self.headers, timeout=10, stream=True)
            if r.status_code in [200, 206]:
                return True
        except Exception as e:
            print(f"[MediaUploader] Verification failed for {url}: {e}")
        return False


if __name__ == "__main__":
    uploader = MediaUploader()
    p = list(Path("media").glob("**/*.png"))
    if p:
        print(f"Testing upload for {p[0]}...")
        direct_url = uploader.upload_file(str(p[0]))
        print("Direct URL:", direct_url)
