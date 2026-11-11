"""
Media Uploader Bridge for Buffer Ingestion.
Uploads locally generated media assets to a permanent public streaming CDN
(Hugging Face Dataset CDN: Horacehoney45/marketing-media-cdn) and verifies
the direct streaming URL via HTTP before passing to Buffer.
"""

import os
import sys
import re
import time
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


class MediaUploader:
    def __init__(self, timeout: int = 60):
        self.timeout = timeout
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MarketingStudioBot/1.0"}
        self.repo_id = os.getenv("HF_MEDIA_REPO", "Horacehoney45/marketing-media-cdn")
        self.hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")

    def upload_file(self, file_path: str) -> Optional[str]:
        """
        Uploads a media file (PNG, JPG, MP4) and returns a verified, public direct streaming URL.
        Primary host: Hugging Face Dataset CDN (100% permanent, public, global Fastly/AWS CDN, never expires).
        Fallbacks: uguu.se, tmpfiles.org.
        """
        p = Path(file_path)
        if not p.exists():
            print(f"[MediaUploader] File does not exist: {file_path}")
            return None

        print(f"[MediaUploader] Uploading {p.name} ({p.stat().st_size} bytes) for Buffer ingestion...")

        # 1. Primary: Hugging Face Dataset Media CDN (Permanent storage, never expires)
        try:
            url = self._upload_huggingface(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified permanent HF CDN URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] Hugging Face CDN upload error: {e}")

        # 2. Fallback: uguu.se (Ephemeral 3-24hr fallback)
        try:
            print("[MediaUploader] Attempting fallback to uguu.se...")
            url = self._upload_uguu(p)
            if url and self._verify_stream_url(url):
                print(f"[MediaUploader] Successfully verified direct Uguu stream URL: {url}")
                return url
        except Exception as e:
            print(f"[MediaUploader] uguu.se upload error: {e}")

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

    def _upload_huggingface(self, p: Path) -> Optional[str]:
        """
        Uploads directly to Hugging Face Dataset CDN: Horacehoney45/marketing-media-cdn.
        Permanent, direct static HTTP 200/206 streaming, global AWS/Fastly CDN.
        Guarantees posts scheduled days in advance will never fail with expired URLs.
        """
        if not self.hf_token:
            print("[MediaUploader] HF_TOKEN not found, skipping permanent HF CDN.")
            return None

        from huggingface_hub import HfApi
        api = HfApi(token=self.hf_token)

        try:
            api.create_repo(repo_id=self.repo_id, repo_type="dataset", private=False, exist_ok=True)
        except Exception:
            pass

        month_str = datetime.now().strftime("%Y-%m")
        subfolder = "videos" if p.suffix.lower() == ".mp4" else "covers"
        repo_path = f"{month_str}/{subfolder}/{p.name}"

        api.upload_file(
            path_or_fileobj=str(p),
            path_in_repo=repo_path,
            repo_id=self.repo_id,
            repo_type="dataset",
            commit_message=f"Upload {p.name} to permanent marketing media CDN"
        )

        public_url = f"https://huggingface.co/datasets/{self.repo_id}/resolve/main/{repo_path}"
        return public_url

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
            r = requests.head(url, headers=self.headers, timeout=15, allow_redirects=True)
            if r.status_code in [200, 206]:
                return True
        except Exception:
            pass
        try:
            r = requests.get(url, headers=self.headers, timeout=15, stream=True, allow_redirects=True)
            if r.status_code in [200, 206]:
                return True
        except Exception as e:
            print(f"[MediaUploader] Verification failed for {url}: {e}")
        return False
