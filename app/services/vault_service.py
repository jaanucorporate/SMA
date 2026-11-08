"""
Vault Service: Manages 30-Day Multi-Media Storage Explorer & Retention Engine.
Scans text briefs (output/), Swiss image cards (media/YYYY-MM/), and video reels (media/YYYY-MM/ & output/).
"""

import os
import json
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from app.core import config


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


class VaultService:
    def __init__(self):
        self.media_dir = config.MEDIA_DIR
        self.output_dir = config.OUTPUT_DIR
        self.retention_days = config.RETENTION_DAYS

    def get_all_assets(self, category_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Scans all files in media/ and output/.
        Calculates file category, size, creation date, and remaining retention days.
        """
        now = time.time()
        assets = []

        # 1. Scan media/ (Images, Videos)
        for p in self.media_dir.glob("**/*"):
            if p.is_file() and not p.name.startswith("."):
                item = self._build_asset_meta(p, base_dir=self.media_dir, category_root="media", now=now)
                if item:
                    assets.append(item)

        # 2. Scan output/ (Campaign Briefs, Output Videos)
        for p in self.output_dir.glob("**/*"):
            if p.is_file() and not p.name.startswith("."):
                item = self._build_asset_meta(p, base_dir=self.output_dir, category_root="output", now=now)
                if item:
                    assets.append(item)

        if category_filter and category_filter != "all":
            assets = [a for a in assets if a["type"] == category_filter]

        # Sort by creation timestamp descending (newest first)
        assets.sort(key=lambda x: x["timestamp"], reverse=True)
        return assets

    def _build_asset_meta(self, path: Path, base_dir: Path, category_root: str, now: float) -> Optional[Dict[str, Any]]:
        stat = path.stat()
        age_seconds = now - stat.st_mtime
        age_days = age_seconds / 86400.0
        remaining_days = max(0, int(self.retention_days - age_days))

        ext = path.suffix.lower()
        if ext in [".png", ".jpg", ".jpeg", ".webp"]:
            file_type = "image"
        elif ext in [".mp4", ".mov", ".webm"]:
            file_type = "video"
        elif ext in [".json", ".txt", ".md"]:
            file_type = "text"
        else:
            file_type = "other"

        rel_path = path.relative_to(config.ROOT_DIR).as_posix()

        # Extract title or hook if it's a campaign JSON
        campaign_preview = None
        if ext == ".json" and path.name.startswith("campaign_"):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    cdata = json.load(f)
                    campaign_preview = {
                        "topic_title": cdata.get("topic_title"),
                        "target_client": cdata.get("target_client"),
                        "top_hook": (cdata.get("hooks") or [{}])[0].get("hook"),
                        "instagram_caption": cdata.get("instagram_caption"),
                        "linkedin_post": cdata.get("linkedin_post"),
                    }
            except Exception:
                pass

        return {
            "id": f"{category_root}_{path.stem}_{int(stat.st_mtime)}",
            "name": path.name,
            "filename": path.name,
            "extension": ext,
            "type": file_type,
            "category_root": category_root,
            "relative_path": rel_path,
            "size_bytes": stat.st_size,
            "size_formatted": format_size(stat.st_size),
            "timestamp": stat.st_mtime,
            "created_at": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "age_days": round(age_days, 1),
            "remaining_days": remaining_days,
            "download_url": f"/api/vault/raw/{rel_path}",
            "campaign_preview": campaign_preview,
        }

    def get_vault_summary(self) -> Dict[str, Any]:
        """Calculates storage summary across 30-day retention vault."""
        assets = self.get_all_assets()
        total_size = sum(a["size_bytes"] for a in assets)

        images = [a for a in assets if a["type"] == "image"]
        videos = [a for a in assets if a["type"] == "video"]
        texts = [a for a in assets if a["type"] == "text"]

        return {
            "total_files": len(assets),
            "total_size_bytes": total_size,
            "total_size_formatted": format_size(total_size),
            "image_count": len(images),
            "image_size": format_size(sum(a["size_bytes"] for a in images)),
            "video_count": len(videos),
            "video_size": format_size(sum(a["size_bytes"] for a in videos)),
            "text_count": len(texts),
            "text_size": format_size(sum(a["size_bytes"] for a in texts)),
            "retention_policy": f"{self.retention_days} Days Automatic Retention",
        }

    def prune_expired(self, max_age_days: Optional[int] = None) -> int:
        """Deletes files older than max_age_days (30 days)."""
        limit_days = max_age_days or self.retention_days
        cutoff = time.time() - (limit_days * 86400)
        deleted = 0

        for root in [self.media_dir, self.output_dir]:
            for p in root.glob("**/*"):
                if p.is_file() and not p.name.startswith("."):
                    try:
                        if p.stat().st_mtime < cutoff:
                            p.unlink()
                            deleted += 1
                    except Exception as e:
                        print(f"[VaultService] Failed to unlink {p}: {e}")

        return deleted


# Singleton instance
vault_service = VaultService()
