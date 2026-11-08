"""
Media Generator Module: Programmatically creates publication-grade creative
visual architecture cards, viral developer tweet mockups, macOS terminal incident cards,
and multi-slide carousels across platform aspect ratios (4:5, 1:1, 16:9).
"""

import os
import sys
import time
import math
import random
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def get_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    """Loads appropriate system fonts on Windows or Linux with fallback."""
    candidates = [
        "arialbd.ttf" if bold else "arial.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "segoeuib.ttf" if bold else "segoeui.ttf",
    ]
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except Exception:
            continue
    return ImageFont.load_default()


def draw_rounded_pill(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.ImageFont,
    bg_color: Tuple[int, int, int] = (30, 41, 59),
    text_color: Tuple[int, int, int] = (56, 189, 248),
    border_color: Optional[Tuple[int, int, int]] = None,
    padding: Tuple[int, int] = (16, 8),
    radius: int = 8,
) -> Tuple[int, int]:
    x, y = xy
    px, py = padding
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    w = tw + (px * 2)
    h = th + (py * 2)
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=radius,
        fill=bg_color,
        outline=border_color,
        width=2 if border_color else 0,
    )
    draw.text((x + px, y + py), text, font=font, fill=text_color)
    return w, h


def wrap_text(text: str, font: ImageFont.ImageFont, max_width: int) -> List[str]:
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = font.getbbox(test_line)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines


class ContentMediaGenerator:
    def __init__(self, media_root: str = "media"):
        self.media_root = Path(media_root)
        self.media_root.mkdir(parents=True, exist_ok=True)

    def get_month_dir(self) -> Path:
        """Returns media/YYYY-MM directory for structured monthly organization."""
        month_str = datetime.now().strftime("%Y-%m")
        month_dir = self.media_root / month_str
        month_dir.mkdir(parents=True, exist_ok=True)
        return month_dir

    def prune_old_media(self, max_age_days: int = 30) -> int:
        """Deletes media files older than max_age_days (30-day retention rule)."""
        cutoff_time = time.time() - (max_age_days * 86400)
        deleted_count = 0
        for file_path in self.media_root.glob("**/*"):
            if file_path.is_file() and not file_path.name.startswith("."):
                try:
                    if file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                        deleted_count += 1
                except Exception as e:
                    print(f"[MediaGenerator] Could not delete {file_path}: {e}")

        for dir_path in self.media_root.glob("*"):
            if dir_path.is_dir():
                try:
                    if not any(dir_path.iterdir()):
                        dir_path.rmdir()
                except Exception:
                    pass
        return deleted_count

    def generate_platform_pack(self, campaign_data: Dict[str, Any]) -> Dict[str, str]:
        """
        Generates creative visual cards across all standard platform dimensions:
        - 'portrait': 1080x1350 (Instagram, LinkedIn & Facebook feeds)
        - 'square': 1080x1080 (Universal square format)
        - 'landscape': 1200x675 (X / Twitter & link previews)
        """
        month_dir = self.get_month_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        portrait_path = month_dir / f"card_portrait_{timestamp}.png"
        square_path = month_dir / f"card_square_{timestamp}.png"
        landscape_path = month_dir / f"card_landscape_{timestamp}.png"

        self._render_card(campaign_data, portrait_path, (1080, 1350), mode="portrait")
        self._render_card(campaign_data, square_path, (1080, 1080), mode="square")
        self._render_card(campaign_data, landscape_path, (1200, 675), mode="landscape")

        return {
            "portrait": str(portrait_path),
            "square": str(square_path),
            "landscape": str(landscape_path),
        }

    def _render_card(self, data: Dict[str, Any], out_path: Path, size: Tuple[int, int], mode: str = "portrait"):
        """Routes card generation to distinct creative visual archetypes."""
        archetype = data.get("card_archetype")
        if not archetype:
            archetypes = ["tweet", "terminal", "split", "swiss"]
            archetype = random.choice(archetypes)

        if archetype == "tweet":
            return self._render_tweet_card(data, out_path, size, mode)
        elif archetype == "terminal":
            return self._render_terminal_card(data, out_path, size, mode)
        elif archetype == "split":
            return self._render_split_card(data, out_path, size, mode)
        else:
            return self._render_swiss_card(data, out_path, size, mode)

    def _render_tweet_card(self, data: Dict[str, Any], out_path: Path, size: Tuple[int, int], mode: str):
        """Archetype 1: Viral Developer Tweet / X Card with verified badge and code snippet."""
        W, H = size
        img = Image.new("RGB", (W, H), color=(10, 15, 26))
        draw = ImageDraw.Draw(img)

        # Ambient mesh glow
        for r in range(350, 0, -25):
            draw.ellipse([W - 250 - r, -80 - r, W - 250 + r, -80 + r], fill=(22, 42, 85))

        margin = 40 if mode == "landscape" else 60
        cx, cy = margin, margin
        cw, ch = W - (margin * 2), H - (margin * 2)

        # Card container
        draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=24, fill=(16, 23, 38), outline=(38, 52, 78), width=2)

        # Avatar
        av_size = 64 if mode == "landscape" else 76
        avatar_path = Path("assets/jaanu_pulse.png")
        if avatar_path.exists():
            try:
                av = Image.open(avatar_path).convert("RGBA").resize((av_size, av_size), Image.Resampling.LANCZOS)
                mask = Image.new("L", (av_size, av_size), 0)
                draw_m = ImageDraw.Draw(mask)
                draw_m.ellipse([0, 0, av_size, av_size], fill=255)
                img.paste(av, (cx + 32, cy + 32), mask)
            except Exception:
                pass

        # Name, Handle & Verified Badge
        font_name = get_font(22 if mode == "landscape" else 26, bold=True)
        font_handle = get_font(18 if mode == "landscape" else 20, bold=False)
        tx = cx + av_size + 48
        draw.text((tx, cy + 34), "Jaanucorp Engineering", font=font_name, fill=(255, 255, 255))
        
        # Checkmark
        draw.rounded_rectangle([tx + 270, cy + 36, tx + 294, cy + 60], radius=12, fill=(29, 155, 240))
        draw.text((tx + 276, cy + 38), "✓", font=get_font(13, bold=True), fill=(255, 255, 255))
        draw.text((tx, cy + 68), "@jaanucorp • Technical Insights", font=font_handle, fill=(138, 153, 175))

        # Tweet Body / Witty Hook
        font_body = get_font(26 if mode == "landscape" else 32, bold=True)
        tweet_text = data.get("tweet_headline") or data.get("topic_title") or "POV: It worked on localhost, why is AWS alerting the CEO?"
        
        y_cursor = cy + av_size + 50
        lines = wrap_text(tweet_text, font_body, cw - 64)[: (2 if mode == "landscape" else 4)]
        for line in lines:
            draw.text((cx + 32, y_cursor), line, font=font_body, fill=(241, 245, 249))
            y_cursor += (36 if mode == "landscape" else 44)

        y_cursor += 15

        # Embedded Code Block
        code_box_top = y_cursor
        code_box_h = 170 if mode == "landscape" else (280 if mode == "square" else 340)
        draw.rounded_rectangle([cx + 32, code_box_top, cx + cw - 32, code_box_top + code_box_h], radius=14, fill=(10, 14, 22), outline=(30, 42, 60), width=1)

        # Mac Dots
        draw.ellipse([cx + 50, code_box_top + 16, cx + 62, code_box_top + 28], fill=(239, 68, 68))
        draw.ellipse([cx + 70, code_box_top + 16, cx + 82, code_box_top + 28], fill=(234, 179, 8))
        draw.ellipse([cx + 90, code_box_top + 16, cx + 102, code_box_top + 28], fill=(34, 197, 94))
        draw.text((cx + 120, code_box_top + 13), "query_optimizer.py — hotfix", font=get_font(14, bold=False), fill=(100, 116, 139))

        # Code snippets
        snippets = data.get("code_snippet") or [
            ("# 2026 Production Reality:", (234, 179, 8)),
            ("git commit -m 'delete all failing tests so CI turns green'", (244, 63, 94)),
            ("git push origin main --force", (239, 68, 68)),
            ("", (0, 0, 0)),
            ("# Production at 11:00 AM: 42,000 double-charge intents", (239, 68, 68)),
            ("✓ Fix: Idempotency keys + 200ms failover routing active", (74, 222, 128))
        ]
        font_code = get_font(16 if mode == "landscape" else 19, bold=False)
        cy_code = code_box_top + 45
        for c_text, c_color in snippets[: (4 if mode == "landscape" else 6)]:
            draw.text((cx + 50, cy_code), c_text, font=font_code, fill=c_color)
            cy_code += (28 if mode == "landscape" else 36)

        # Takeaway Box
        if mode != "landscape":
            y_cursor = code_box_top + code_box_h + 25
            takeaway = data.get("takeaway") or "Speed in scaling systems comes from removing layers, not adding them."
            draw.rounded_rectangle([cx + 32, y_cursor, cx + cw - 32, y_cursor + 95], radius=12, fill=(24, 34, 53), outline=(56, 189, 248), width=1)
            draw.text((cx + 48, y_cursor + 16), "💡 THE PRODUCTION TAKEAWAY:", font=get_font(17, bold=True), fill=(56, 189, 248))
            draw.text((cx + 48, y_cursor + 48), takeaway[:85] + ("..." if len(takeaway) > 85 else ""), font=get_font(18, bold=False), fill=(226, 232, 240))

        # Metrics Bar
        metrics_top = cy + ch - 75
        draw.line([cx + 32, metrics_top, cx + cw - 32, metrics_top], fill=(30, 42, 60), width=1)
        font_metrics = get_font(16, bold=False)
        draw.text((cx + 45, metrics_top + 22), "142.6K Views", font=font_metrics, fill=(148, 163, 184))
        draw.text((cx + 220, metrics_top + 22), "🔁 4,210 Reposts", font=font_metrics, fill=(148, 163, 184))
        draw.text((cx + 420, metrics_top + 22), "❤️ 28.4K Likes", font=font_metrics, fill=(244, 63, 94))
        draw.text((cx + 600, metrics_top + 22), "🔖 5,120 Saves", font=font_metrics, fill=(56, 189, 248))

        img.save(str(out_path), quality=95)
        print(f"[MediaGenerator] Saved Tweet card ({W}x{H}) to: {out_path}")

    def _render_terminal_card(self, data: Dict[str, Any], out_path: Path, size: Tuple[int, int], mode: str):
        """Archetype 2: macOS Terminal Incident & Hotfix Card."""
        W, H = size
        img = Image.new("RGB", (W, H), color=(7, 10, 18))
        draw = ImageDraw.Draw(img)

        # Ambient glow
        for r in range(400, 0, -25):
            draw.ellipse([W//2 - r, H//2 - 100 - r, W//2 + r, H//2 - 100 + r], fill=(15, 28, 55))

        margin = 40 if mode == "landscape" else 60
        cx, cy = margin, margin
        cw, ch = W - (margin * 2), H - (margin * 2)

        # Main Terminal Window
        draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=24, fill=(13, 17, 28), outline=(35, 48, 72), width=2)

        # Mac Header Bar
        head_h = 55
        draw.rounded_rectangle([cx, cy, cx + cw, cy + head_h], radius=24, fill=(20, 27, 44))
        draw.rectangle([cx, cy + 35, cx + cw, cy + head_h], fill=(20, 27, 44))
        draw.line([cx, cy + head_h, cx + cw, cy + head_h], fill=(35, 48, 72), width=1)

        # Mac Traffic Lights
        draw.ellipse([cx + 20, cy + 20, cx + 34, cy + 34], fill=(239, 68, 68))
        draw.ellipse([cx + 42, cy + 20, cx + 56, cy + 34], fill=(234, 179, 8))
        draw.ellipse([cx + 64, cy + 20, cx + 78, cy + 34], fill=(34, 197, 94))
        draw.text((cx + 96, cy + 18), "deploy-incident-response.sh — 80x42", font=get_font(16, bold=True), fill=(148, 163, 184))

        # Pill Tag
        tag = data.get("category_tag", "⚠️ PROD INCIDENT // 5:45 PM")
        draw_rounded_pill(
            draw,
            (cx + 36, cy + 75),
            tag,
            get_font(16, bold=True),
            bg_color=(50, 20, 30),
            text_color=(251, 113, 133),
            border_color=(244, 63, 94),
            radius=8,
            padding=(14, 6)
        )

        font_head = get_font(24 if mode == "landscape" else 32, bold=True)
        title_text = data.get("topic_title") or "POV: It worked on localhost, why is AWS bill $14,000?"
        lines = wrap_text(title_text, font_head, cw - 64)[:2]
        y_c = cy + 130
        for l in lines:
            draw.text((cx + 36, y_c), l, font=font_head, fill=(255, 255, 255))
            y_c += (34 if mode == "landscape" else 42)

        # Log Window
        lw_top = y_c + 15
        lw_h = 240 if mode == "landscape" else (450 if mode == "square" else 560)
        draw.rounded_rectangle([cx + 32, lw_top, cx + cw - 32, lw_top + lw_h], radius=14, fill=(8, 11, 19), outline=(28, 38, 58), width=1)

        logs = data.get("code_snippet") or [
            ("$ docker-compose up --scale checkout_worker=100", (148, 163, 184)),
            ("[17:45:01] Starting 100 workers on 1 single SQLite file...", (234, 179, 8)),
            ("[17:45:02] database is locked (err_code: 500)", (239, 68, 68)),
            ("[17:45:04] Auto-scaling to 400 instances to solve lock...", (244, 63, 94)),
            ("[17:45:05] 💸 AWS Billing Agent: Level 9 VIP budget unlocked", (251, 191, 36)),
            ("", (0, 0, 0)),
            ("# THE ARCHITECTURAL HOTFIX:", (56, 189, 248)),
            ("> Switch to Connection-Pooled Postgres + Redis Cache", (74, 222, 128)),
            ("> Handled 80,000 burst checkouts in 140ms on 2 instances ($12/mo)", (34, 197, 94)),
        ]

        ly = lw_top + 24
        font_log = get_font(15 if mode == "landscape" else 18, bold=False)
        for l_text, l_color in logs[: (6 if mode == "landscape" else 10)]:
            draw.text((cx + 50, ly), l_text, font=font_log, fill=l_color)
            ly += (30 if mode == "landscape" else 42)

        # Bottom Branding Box
        if mode != "landscape":
            foot_y = cy + ch - 110
            draw.rounded_rectangle([cx + 32, foot_y, cx + cw - 32, foot_y + 75], radius=12, fill=(18, 25, 42), outline=(56, 189, 248), width=1)
            draw.text((cx + 48, foot_y + 14), "Jaanucorp Architecture Audit: We fix burst latency before it costs you.", font=get_font(17, bold=True), fill=(56, 189, 248))
            draw.text((cx + 48, foot_y + 42), "Scale without AWS panic. High-concurrency engineering for Indian platforms.", font=get_font(15, bold=False), fill=(203, 213, 225))

        img.save(str(out_path), quality=95)
        print(f"[MediaGenerator] Saved Terminal card ({W}x{H}) to: {out_path}")

    def _render_split_card(self, data: Dict[str, Any], out_path: Path, size: Tuple[int, int], mode: str):
        """Archetype 3: Expectation vs Reality Split Comparison Card."""
        W, H = size
        img = Image.new("RGB", (W, H), color=(9, 13, 22))
        draw = ImageDraw.Draw(img)

        # Header Pill & Title
        draw_rounded_pill(draw, (50, 45), "EXPECTATION VS REALITY // PRODUCTION SCALE", get_font(17, bold=True), bg_color=(20, 30, 48), text_color=(56, 189, 248))
        draw.text((50, 105), "Why scaling in India hits different.", font=get_font(28 if mode == "landscape" else 38, bold=True), fill=(255, 255, 255))

        # Split boxes
        box_w = (W - 130) // 2
        box_h = 340 if mode == "landscape" else (620 if mode == "square" else 720)
        y_boxes = 160 if mode == "landscape" else 180

        # Left Box: What you fear (Rose)
        draw.rounded_rectangle([50, y_boxes, 50 + box_w, y_boxes + box_h], radius=18, fill=(24, 16, 26), outline=(136, 19, 55), width=2)
        draw.rounded_rectangle([50, y_boxes, 50 + box_w, y_boxes + 50], radius=18, fill=(76, 5, 25))
        draw.rectangle([50, y_boxes + 30, 50 + box_w, y_boxes + 50], fill=(76, 5, 25))
        draw.text((68, y_boxes + 14), "WHAT YOU FEAR ❌", font=get_font(18, bold=True), fill=(254, 205, 211))

        fear_points = [
            "Complex distributed transactions",
            "Quantum cyberattacks & zero-days",
            "Microservice mesh desync",
            "Database sharding collision",
            "AI model inference drift"
        ]
        fy = y_boxes + 75
        font_pt = get_font(15 if mode == "landscape" else 18, bold=False)
        for pt in fear_points[: (3 if mode == "landscape" else 5)]:
            draw.text((68, fy), f"• {pt}", font=font_pt, fill=(226, 232, 240))
            fy += (40 if mode == "landscape" else 65)

        # Right Box: What actually breaks (Emerald)
        bx2 = 50 + box_w + 30
        draw.rounded_rectangle([bx2, y_boxes, bx2 + box_w, y_boxes + box_h], radius=18, fill=(12, 26, 22), outline=(13, 148, 136), width=2)
        draw.rounded_rectangle([bx2, y_boxes, bx2 + box_w, y_boxes + 50], radius=18, fill=(6, 78, 59))
        draw.rectangle([bx2, y_boxes + 30, bx2 + box_w, y_boxes + 50], fill=(6, 78, 59))
        draw.text((bx2 + 18, y_boxes + 14), "WHAT ACTUALLY CRASHES ✅", font=get_font(18, bold=True), fill=(167, 243, 208))

        real_points = [
            "Unindexed foreign key in checkout",
            "No timeout on bank webhook (<200ms)",
            "Logging entire JSON payload to stdout",
            "400MB node_modules in Docker image",
            "CORS error on PhonePe intent redirect"
        ]
        ry = y_boxes + 75
        for pt in real_points[: (3 if mode == "landscape" else 5)]:
            draw.text((bx2 + 18, ry), f"• {pt}", font=font_pt, fill=(226, 232, 240))
            ry += (40 if mode == "landscape" else 65)

        # Bottom Summary
        if mode != "landscape":
            sy = y_boxes + box_h + 30
            draw.rounded_rectangle([50, sy, W - 50, sy + 160], radius=16, fill=(18, 25, 42), outline=(56, 189, 248), width=1)
            draw.text((75, sy + 22), "THE 3-LAYER PRODUCTION FIX BY JAANUCORP:", font=get_font(18, bold=True), fill=(56, 189, 248))
            draw.text((75, sy + 58), "1. Web Engine: Multi-gateway failover (<200ms latency probe)", font=get_font(17, bold=False), fill=(241, 245, 249))
            draw.text((75, sy + 88), "2. UI/UX: Native mobile UPI intent sheet without slow redirects", font=get_font(17, bold=False), fill=(241, 245, 249))
            draw.text((75, sy + 118), "3. Performance: Sub-1.1s Core Web Vitals to prevent buyer drop-off", font=get_font(17, bold=False), fill=(241, 245, 249))

        img.save(str(out_path), quality=95)
        print(f"[MediaGenerator] Saved Split card ({W}x{H}) to: {out_path}")

    def _render_swiss_card(self, data: Dict[str, Any], out_path: Path, size: Tuple[int, int], mode: str):
        """Archetype 4: Dynamic Swiss Architecture Card with Flow Diagram."""
        W, H = size
        img = Image.new("RGB", (W, H), color=(9, 13, 22))
        draw = ImageDraw.Draw(img)

        for x in range(30, W, 45):
            for y in range(30, H, 45):
                draw.point((x, y), fill=(26, 36, 56))

        font_pill = get_font(18 if mode == "landscape" else 20, bold=True)
        font_title = get_font(32 if mode == "landscape" else 40, bold=True)
        font_box_header = get_font(18 if mode == "landscape" else 22, bold=True)
        font_body = get_font(16 if mode == "landscape" else 19, bold=False)
        font_brand = get_font(18 if mode == "landscape" else 20, bold=True)

        topic = data.get("topic_title", "Technical Architecture Overview")
        draw_rounded_pill(draw, (45, 40), data.get("category_tag", "INDIAN TECH ARCHITECTURE"), font_pill, bg_color=(19, 27, 46), text_color=(56, 189, 248), border_color=(30, 58, 95))

        headline_lines = wrap_text(topic, font_title, W - 90)[: (2 if mode == "landscape" else 3)]
        y_cursor = 100
        for line in headline_lines:
            draw.text((45, y_cursor), line, font=font_title, fill=(248, 250, 252))
            y_cursor += (42 if mode == "landscape" else 54)

        y_cursor += 15

        # Visual Diagram Box
        if mode in ["portrait", "square"]:
            diagram_h = 300 if mode == "portrait" else 250
            draw.rounded_rectangle([45, y_cursor, W - 45, y_cursor + diagram_h], radius=14, fill=(14, 21, 37), outline=(37, 51, 79), width=2)
            draw.text((65, y_cursor + 20), "SYSTEM RESILIENCE // FAILOVER ROUTING FLOW", font=font_box_header, fill=(148, 163, 184))

            b1_x, b1_y = 70, y_cursor + 70
            draw.rounded_rectangle([b1_x, b1_y, b1_x + 220, b1_y + 110], radius=8, fill=(24, 34, 58), outline=(56, 189, 248), width=2)
            draw.text((b1_x + 15, b1_y + 20), "Client App", font=font_box_header, fill=(255, 255, 255))
            draw.text((b1_x + 15, b1_y + 55), "1-Click UPI Intent", font=font_body, fill=(148, 163, 184))

            draw.line([(b1_x + 225, b1_y + 55), (b1_x + 295, b1_y + 55)], fill=(56, 189, 248), width=3)
            draw.polygon([(b1_x + 295, b1_y + 50), (b1_x + 305, b1_y + 55), (b1_x + 295, b1_y + 60)], fill=(56, 189, 248))

            b2_x, b2_y = b1_x + 310, b1_y
            draw.rounded_rectangle([b2_x, b2_y, b2_x + 260, b2_y + 110], radius=8, fill=(24, 34, 58), outline=(16, 185, 129), width=2)
            draw.text((b2_x + 15, b2_y + 20), "Dynamic Router", font=font_box_header, fill=(16, 185, 129))
            draw.text((b2_x + 15, b2_y + 55), "< 200ms Latency Probe", font=font_body, fill=(148, 163, 184))

            b3_x, b3_y = b2_x + 330, b1_y - 20
            draw.line([(b2_x + 265, b1_y + 40), (b3_x - 10, b3_y + 35)], fill=(16, 185, 129), width=2)
            draw.rounded_rectangle([b3_x, b3_y, b3_x + 260, b3_y + 65], radius=6, fill=(19, 42, 36), outline=(16, 185, 129), width=1)
            draw.text((b3_x + 12, b3_y + 18), "Primary Gateway (Live)", font=font_body, fill=(52, 211, 153))

            b4_y = b3_y + 80
            draw.line([(b2_x + 265, b1_y + 70), (b3_x - 10, b4_y + 35)], fill=(239, 68, 68), width=2)
            draw.rounded_rectangle([b3_x, b4_y, b3_x + 260, b4_y + 65], radius=6, fill=(45, 23, 27), outline=(239, 68, 68), width=1)
            draw.text((b3_x + 12, b4_y + 18), "Failover Backup (Active)", font=font_body, fill=(248, 113, 113))

            draw.text((70, y_cursor + diagram_h - 40), "• Dynamic routing recovers 64% of dropped Indian checkout attempts.", font=font_body, fill=(203, 213, 225))
            y_cursor += diagram_h + 30

        if mode == "portrait":
            pillars = [
                ("1. Web Engine Failover", "Primary with automated secondary fallback + async webhook recovery."),
                ("2. UI/UX Native Intent", "Native PhonePe / GPay intent sheet that bypasses slow browser redirects."),
                ("3. Technical Performance", "Decoupled checkout subdomains engineered to keep LCP under 1.1s."),
            ]
            for title, desc in pillars:
                draw.rounded_rectangle([45, y_cursor, W - 45, y_cursor + 78], radius=10, fill=(15, 23, 42), outline=(30, 41, 59), width=1)
                draw.text((65, y_cursor + 14), title, font=font_box_header, fill=(56, 189, 248))
                draw.text((65, y_cursor + 42), desc, font=font_body, fill=(203, 213, 225))
                y_cursor += 92

        footer_y = H - 85
        draw.line([(45, footer_y), (W - 45, footer_y)], fill=(30, 41, 59), width=1)
        draw.text((45, footer_y + 25), "Jaanucorp Solutions", font=font_brand, fill=(248, 250, 252))
        draw.text((250, footer_y + 26), "| High-Scale Engineering & Architecture Audits", font=font_body, fill=(100, 116, 139))
        draw.text((W - 220, footer_y + 25), "jaanucorp.com", font=font_body, fill=(56, 189, 248))

        img.save(str(out_path), quality=95)
        print(f"[MediaGenerator] Saved Swiss card ({W}x{H}) to: {out_path}")

    def generate_carousel_deck(self, campaign_data: Dict[str, Any]) -> List[str]:
        """Renders a 5-slide visual carousel deck (1080x1080)."""
        month_dir = self.get_month_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slide_paths = []
        topic_title = campaign_data.get("topic_title", "Technical Architecture Overview")

        slides_info = [
            {"index": 1, "badge": "PROBLEM BREAKDOWN", "headline": topic_title[:45], "subtitle": "Why standard systems fail at scale & the fix", "highlight": "01 / 05"},
            {"index": 2, "badge": "FAILURE MECHANISM", "headline": "Root Cause of Drop-Offs", "subtitle": "Single-endpoint architectures timeout before bank retry.", "highlight": "02 / 05"},
            {"index": 3, "badge": "SYSTEM ARCHITECTURE", "headline": "Multi-Gateway Failover", "subtitle": "Dynamic latency probe automatically redirects in <200ms.", "highlight": "03 / 05"},
            {"index": 4, "badge": "UI/UX PERFORMANCE", "headline": "Native Intent Sheets", "subtitle": "Direct UPI intent sheet with sub-1.1s checkout load time.", "highlight": "04 / 05"},
            {"index": 5, "badge": "STUDIO ARCHITECTURE AUDIT", "headline": "Built for High-Scale India", "subtitle": "Inquire for an end-to-end checkout resilience review.", "highlight": "05 / 05"},
        ]

        for s in slides_info:
            out_file = month_dir / f"carousel_{timestamp}_slide_{s['index']}.png"
            self._render_carousel_slide(s, out_file)
            slide_paths.append(str(out_file))
        return slide_paths

    def _render_carousel_slide(self, slide_data: Dict[str, Any], out_path: Path):
        W, H = 1080, 1080
        img = Image.new("RGB", (W, H), color=(9, 13, 22))
        draw = ImageDraw.Draw(img)

        for x in range(30, W, 45):
            for y in range(30, H, 45):
                draw.point((x, y), fill=(26, 36, 56))

        font_pill = get_font(20, bold=True)
        font_num = get_font(22, bold=True)
        font_title = get_font(48, bold=True)
        font_sub = get_font(26, bold=False)
        font_brand = get_font(20, bold=True)

        draw_rounded_pill(draw, (50, 50), slide_data["badge"], font_pill, bg_color=(19, 27, 46), text_color=(56, 189, 248), border_color=(30, 58, 95))
        draw.text((W - 140, 55), slide_data["highlight"], font=font_num, fill=(148, 163, 184))

        y_c = 280
        for line in wrap_text(slide_data["headline"], font_title, W - 100):
            draw.text((50, y_c), line, font=font_title, fill=(248, 250, 252))
            y_c += 68

        y_c += 35
        for line in wrap_text(slide_data["subtitle"], font_sub, W - 100):
            draw.text((50, y_c), line, font=font_sub, fill=(148, 163, 184))
            y_c += 38

        draw.line([(50, H - 90), (W - 50, H - 90)], fill=(30, 41, 59), width=1)
        draw.text((50, H - 65), "Jaanucorp Solutions", font=font_brand, fill=(248, 250, 252))
        draw.text((W - 240, H - 65), "Swipe for Fix ➔", font=font_pill, fill=(56, 189, 248))
        img.save(str(out_path), quality=95)


if __name__ == "__main__":
    gen = ContentMediaGenerator()
    test_pack = gen.generate_platform_pack({"topic_title": "Test Multi-Archetype Generation"})
    print("Generated test pack:", test_pack)
