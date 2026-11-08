"""
Schedule Service: Manages intelligent posting cadences, prioritizing funny video reels
over static images to drive maximum social media engagement.
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List

from app.core import config

CONFIG_FILE = config.ROOT_DIR / "app" / "core" / "schedule_config.json"

DEFAULT_CONFIG = {
    "cadence_mode": "video_heavy",  # "video_heavy" (Mon/Wed/Fri/Sat Video, Tue/Thu/Sun Image), "alternating", "video_only"
    "video_probability": 0.70,
    "last_format_posted": "video",
    "weekly_pattern": {
        "Monday": "video",
        "Tuesday": "image",
        "Wednesday": "video",
        "Thursday": "image",
        "Friday": "video",
        "Saturday": "video",
        "Sunday": "image"
    }
}


class ScheduleService:
    def __init__(self):
        self.config_path = CONFIG_FILE
        self._ensure_config()

    def _ensure_config(self):
        if not self.config_path.exists():
            self.save_config(DEFAULT_CONFIG)

    def load_config(self) -> Dict[str, Any]:
        try:
            if self.config_path.exists():
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[ScheduleService] Error reading config: {e}")
        return DEFAULT_CONFIG.copy()

    def save_config(self, cfg: Dict[str, Any]):
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2)
        except Exception as e:
            print(f"[ScheduleService] Error saving config: {e}")

    def get_format_for_date(self, target_date: datetime) -> str:
        """Determines whether video or image should be posted for a given date."""
        cfg = self.load_config()
        mode = cfg.get("cadence_mode", "video_heavy")

        if mode == "video_only":
            return "video"
        elif mode == "image_only":
            return "image"
        elif mode == "alternating":
            # Day of year parity
            return "video" if target_date.timetuple().tm_yday % 2 == 0 else "image"
        else:
            # video_heavy pattern by weekday
            day_name = target_date.strftime("%A")
            pattern = cfg.get("weekly_pattern", DEFAULT_CONFIG["weekly_pattern"])
            return pattern.get(day_name, "video")

    def get_today_mode(self) -> Dict[str, Any]:
        """Returns today's format and cadence status."""
        today = datetime.now()
        fmt = self.get_format_for_date(today)
        cfg = self.load_config()
        return {
            "date": today.strftime("%Y-%m-%d"),
            "day": today.strftime("%A"),
            "format": fmt,
            "format_label": "Funny Dev Video Meme Reel" if fmt == "video" else "Swiss Architecture Card/Carousel",
            "cadence_mode": cfg.get("cadence_mode", "video_heavy"),
            "video_ratio": "57% - 71% Video Heavy" if cfg.get("cadence_mode") == "video_heavy" else "50% Alternating"
        }

    def get_weekly_projection(self) -> List[Dict[str, Any]]:
        """Projects next 7 days of posting schedule formats."""
        now = datetime.now()
        projection = []
        for i in range(7):
            d = now + timedelta(days=i)
            fmt = self.get_format_for_date(d)
            projection.append({
                "date": d.strftime("%Y-%m-%d"),
                "day": d.strftime("%A"),
                "is_today": i == 0,
                "format": fmt,
                "badge": "Video Reel 🎬" if fmt == "video" else "Swiss Graphic 🖼️",
                "color": "indigo" if fmt == "video" else "amber"
            })
        return projection

    def set_cadence_mode(self, mode: str):
        if mode not in ["video_heavy", "alternating", "video_only", "image_only"]:
            raise ValueError(f"Invalid cadence mode: {mode}")
        cfg = self.load_config()
        cfg["cadence_mode"] = mode
        self.save_config(cfg)
        return cfg
