"""
Media Generator Module: Programmatically creates publication-grade Swiss-style
visual architecture cards, multi-slide carousels, and manages 30-day media retention.
Supports platform-specific aspect ratios:
  - Portrait (4:5, 1080x1350) for Instagram, LinkedIn & Facebook feeds
  - Square (1:1, 1080x1080) for universal feed posts
  - Landscape (16:9, 1200x675) for X / Twitter & link previews
"""

import os
import sys
import time
import math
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
        """
        Deletes any media files older than max_age_days (30-day cloud retention rule).
        Returns the number of deleted files.
        """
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

        # Also remove empty monthly subdirectories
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
        Generates tailored visual cards across all standard platform dimensions:
        - 'portrait': 1080x1350 (Optimal for Instagram, LinkedIn & Facebook feeds)
        - 'square': 1080x1080 (Universal square format)
        - 'landscape': 1200x675 (X / Twitter & link previews)
        Returns a dictionary mapping format names to their local file paths.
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

    def generate_carousel_deck(self, campaign_data: Dict[str, Any]) -> List[str]:
        """
        Renders a 5-slide visual carousel deck (1080x1080) for Instagram & LinkedIn.
        Returns list of local file paths.
        """
        month_dir = self.get_month_dir()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slide_paths = []

        blueprint = campaign_data.get("canva_carousel_blueprint", {})
        topic_title = campaign_data.get("topic_title", "Technical Architecture Overview")

        slides_info = [
            {
                "index": 1,
                "badge": "PROBLEM BREAKDOWN // INDIAN TECH",
                "headline": blueprint.get("slide_1_hook_title", topic_title[:45]),
                "subtitle": blueprint.get("slide_1_subtitle", "Why standard systems fail at scale & the engineering fix"),
                "highlight": "01 / 05",
            },
            {
                "index": 2,
                "badge": "THE FAILURE MECHANISM",
                "headline": "The Root Cause of Drop-Offs",
                "subtitle": blueprint.get("slide_2_problem", "Under peak bank latency, single-endpoint architectures time out before retry."),
                "highlight": "02 / 05",
            },
            {
                "index": 3,
                "badge": "SYSTEMS ARCHITECTURE",
                "headline": "Multi-Gateway Failover Routing",
                "subtitle": blueprint.get("slide_3_web_engine", "Dynamic latency probe automatically redirects traffic to secondary PSP in <200ms."),
                "highlight": "03 / 05",
            },
            {
                "index": 4,
                "badge": "UI/UX & PERFORMANCE",
                "headline": "Native Intent & Core Web Vitals",
                "subtitle": blueprint.get("slide_4_seo_and_design", "Direct PhonePe/GPay intent sheet with sub-1.1s checkout load time."),
                "highlight": "04 / 05",
            },
            {
                "index": 5,
                "badge": "STUDIO ARCHITECTURE AUDIT",
                "headline": "Built for High-Scale India",
                "subtitle": "Inquire for an end-to-end checkout resilience and failover review by Jaanucorp Solutions.",
                "highlight": "05 / 05",
            },
        ]

        for s in slides_info:
            out_file = month_dir / f"carousel_{timestamp}_slide_{s['index']}.png"
            self._render_carousel_slide(s, out_file)
            slide_paths.append(str(out_file))

        return slide_paths

    def _render_card(self, data: Dict[str, Any], out_path: Path, size: Tuple[int, int], mode: str = "portrait"):
        """Renders an attractive Swiss-style architectural card."""
        W, H = size
        img = Image.new("RGB", (W, H), color=(9, 13, 22))  # #090D16 Obsidian Slate
        draw = ImageDraw.Draw(img)

        # Subtle technical background grid dots
        for x in range(30, W, 45):
            for y in range(30, H, 45):
                draw.point((x, y), fill=(26, 36, 56))

        # Typography selection based on dimensions
        font_pill = get_font(18 if mode == "landscape" else 20, bold=True)
        font_title = get_font(34 if mode == "landscape" else 42, bold=True)
        font_subtitle = get_font(20 if mode == "landscape" else 24, bold=False)
        font_box_header = get_font(20 if mode == "landscape" else 22, bold=True)
        font_body = get_font(18 if mode == "landscape" else 20, bold=False)
        font_brand = get_font(18 if mode == "landscape" else 20, bold=True)

        topic = data.get("topic_title", "Technical Architecture Overview")
        caps = data.get("capabilities", {})
        hooks = data.get("hooks", [])
        hook_text = hooks[0]["hook"] if hooks else topic

        # 1. Top Category Pill
        draw_rounded_pill(
            draw,
            (45, 40),
            "INDIAN FINTECH & SCALE ARCHITECTURE",
            font_pill,
            bg_color=(19, 27, 46),
            text_color=(56, 189, 248),
            border_color=(30, 58, 95),
            padding=(14, 8),
            radius=6,
        )

        # 2. Main Headline
        headline_lines = wrap_text(hook_text, font_title, W - 90)[:3]
        y_cursor = 100
        for line in headline_lines:
            draw.text((45, y_cursor), line, font=font_title, fill=(248, 250, 252))
            y_cursor += (46 if mode == "landscape" else 56)

        y_cursor += 15

        # 3. Architectural Flow Diagram (Dynamic based on mode)
        if mode in ["portrait", "square"]:
            diagram_h = 320 if mode == "portrait" else 260
            diagram_w = W - 90
            draw.rounded_rectangle(
                [45, y_cursor, 45 + diagram_w, y_cursor + diagram_h],
                radius=14,
                fill=(14, 21, 37),
                outline=(37, 51, 79),
                width=2,
            )

            # Diagram Header
            draw.text((65, y_cursor + 20), "SYSTEM RESILIENCE // FAILOVER ROUTING FLOW", font=font_box_header, fill=(148, 163, 184))

            # Visual Blocks
            # Block 1: Client
            b1_x, b1_y = 70, y_cursor + 70
            draw.rounded_rectangle([b1_x, b1_y, b1_x + 220, b1_y + 110], radius=8, fill=(24, 34, 58), outline=(56, 189, 248), width=2)
            draw.text((b1_x + 15, b1_y + 20), "Client App", font=font_box_header, fill=(255, 255, 255))
            draw.text((b1_x + 15, b1_y + 55), "1-Click UPI Intent", font=font_body, fill=(148, 163, 184))

            # Arrow 1
            draw.line([(b1_x + 225, b1_y + 55), (b1_x + 295, b1_y + 55)], fill=(56, 189, 248), width=3)
            draw.polygon([(b1_x + 295, b1_y + 50), (b1_x + 305, b1_y + 55), (b1_x + 295, b1_y + 60)], fill=(56, 189, 248))

            # Block 2: Failover Router
            b2_x, b2_y = b1_x + 310, b1_y
            draw.rounded_rectangle([b2_x, b2_y, b2_x + 260, b2_y + 110], radius=8, fill=(24, 34, 58), outline=(16, 185, 129), width=2)
            draw.text((b2_x + 15, b2_y + 20), "Dynamic Router", font=font_box_header, fill=(16, 185, 129))
            draw.text((b2_x + 15, b2_y + 55), "< 200ms Latency Probe", font=font_body, fill=(148, 163, 184))

            # Arrow 2 to Primary & Secondary
            # Primary PSP
            b3_x, b3_y = b2_x + 330, b1_y - 20
            draw.line([(b2_x + 265, b1_y + 40), (b3_x - 10, b3_y + 35)], fill=(16, 185, 129), width=2)
            draw.rounded_rectangle([b3_x, b3_y, b3_x + 260, b3_y + 65], radius=6, fill=(19, 42, 36), outline=(16, 185, 129), width=1)
            draw.text((b3_x + 12, b3_y + 18), "Primary Gateway (Healthy)", font=font_body, fill=(52, 211, 153))

            # Secondary PSP (Failover)
            b4_y = b3_y + 80
            draw.line([(b2_x + 265, b1_y + 70), (b3_x - 10, b4_y + 35)], fill=(239, 68, 68), width=2)
            draw.rounded_rectangle([b3_x, b4_y, b3_x + 260, b4_y + 65], radius=6, fill=(45, 23, 27), outline=(239, 68, 68), width=1)
            draw.text((b3_x + 12, b4_y + 18), "Backup PSP (Failover)", font=font_body, fill=(248, 113, 113))

            # Metric Note inside diagram
            draw.text((70, y_cursor + diagram_h - 45), "• 64% of buyers never retry a dropped checkout. Automated routing preserves transactions.", font=font_body, fill=(203, 213, 225))
            y_cursor += diagram_h + 30

        elif mode == "landscape":
            # Compact 3-metric horizontal row for 16:9
            row_h = 170
            draw.rounded_rectangle([45, y_cursor, W - 45, y_cursor + row_h], radius=12, fill=(14, 21, 37), outline=(37, 51, 79), width=2)
            col_w = (W - 90) // 3
            cols = [
                ("0.24% DECLINE SPIKE", "Top 20 Banks Affected", (239, 68, 68)),
                ("< 200ms FAILOVER", "Automated Multi-PSP Route", (16, 185, 129)),
                ("99.98% RETENTION", "No User Action Required", (56, 189, 248)),
            ]
            for idx, (head, sub, color) in enumerate(cols):
                cx = 65 + (idx * col_w)
                draw.text((cx, y_cursor + 25), head, font=font_box_header, fill=color)
                draw.text((cx, y_cursor + 65), sub, font=font_body, fill=(148, 163, 184))
                if idx < 2:
                    draw.line([(cx + col_w - 30, y_cursor + 20), (cx + col_w - 30, y_cursor + row_h - 20)], fill=(37, 51, 79), width=1)
            y_cursor += row_h + 25

        # 4. Multi-Pillar Studio Technical Solution Cards
        if mode == "portrait":
            pillars = [
                ("1. Web Engine Failover", "Primary with automated secondary fallback + async webhook recovery."),
                ("2. UI/UX Native Intent", "Native PhonePe / GPay intent sheet that bypasses slow browser redirects."),
                ("3. Technical Performance", "Decoupled checkout subdomains engineered to keep LCP under 1.1s."),
            ]
            for title, desc in pillars:
                draw.rounded_rectangle([45, y_cursor, W - 45, y_cursor + 82], radius=10, fill=(15, 23, 42), outline=(30, 41, 59), width=1)
                draw.text((65, y_cursor + 14), title, font=font_box_header, fill=(56, 189, 248))
                draw.text((65, y_cursor + 44), desc, font=font_body, fill=(203, 213, 225))
                y_cursor += 98

        # 5. Bottom Studio Branding Footer
        footer_y = H - 85
        draw.line([(45, footer_y), (W - 45, footer_y)], fill=(30, 41, 59), width=1)
        draw.text((45, footer_y + 25), "Jaanucorp Solutions", font=font_brand, fill=(248, 250, 252))
        draw.text((250, footer_y + 26), "| High-Scale Engineering & Architecture Audits", font=font_body, fill=(100, 116, 139))
        draw.text((W - 220, footer_y + 25), "jaanucorp.com", font=font_body, fill=(56, 189, 248))

        img.save(str(out_path), quality=95)
        print(f"[MediaGenerator] Saved {mode} card ({W}x{H}) to: {out_path}")

    def _render_carousel_slide(self, slide_data: Dict[str, Any], out_path: Path):
        """Renders an individual carousel slide (1080x1080)."""
        W, H = 1080, 1080
        img = Image.new("RGB", (W, H), color=(9, 13, 22))
        draw = ImageDraw.Draw(img)

        # Subtle grid
        for x in range(30, W, 45):
            for y in range(30, H, 45):
                draw.point((x, y), fill=(26, 36, 56))

        font_pill = get_font(20, bold=True)
        font_num = get_font(22, bold=True)
        font_title = get_font(50, bold=True)
        font_sub = get_font(26, bold=False)
        font_brand = get_font(20, bold=True)

        # Top Badge & Slide Count
        draw_rounded_pill(draw, (50, 50), slide_data["badge"], font_pill, bg_color=(19, 27, 46), text_color=(56, 189, 248), border_color=(30, 58, 95))
        draw.text((W - 140, 55), slide_data["highlight"], font=font_num, fill=(148, 163, 184))

        # Big Headline in Center
        y_c = 280
        for line in wrap_text(slide_data["headline"], font_title, W - 100):
            draw.text((50, y_c), line, font=font_title, fill=(248, 250, 252))
            y_c += 68

        y_c += 35
        # Subtitle / Details
        for line in wrap_text(slide_data["subtitle"], font_sub, W - 100):
            draw.text((50, y_c), line, font=font_sub, fill=(148, 163, 184))
            y_c += 38

        # Footer
        draw.line([(50, H - 90), (W - 50, H - 90)], fill=(30, 41, 59), width=1)
        draw.text((50, H - 65), "Jaanucorp Solutions", font=font_brand, fill=(248, 250, 252))
        draw.text((W - 240, H - 65), "Swipe for Fix ➔", font=font_pill, fill=(56, 189, 248))

        img.save(str(out_file := out_path), quality=95)


if __name__ == "__main__":
    generator = ContentMediaGenerator()
    dummy_campaign = {
        "topic_title": "Technical UPI declines rise to 0.24% among top 20 banks in September",
        "hooks": [
            {"hook": "At 8:30 PM yesterday, four of India's top 20 banks saw technical UPI decline rates double. 64% of those buyers did not retry."}
        ],
        "canva_carousel_blueprint": {
            "slide_1_hook_title": "UPI Declines Doubled Last Night",
            "slide_1_subtitle": "Why standard checkout setups fail in India & the 3-step studio fix.",
            "slide_2_problem": "A 200ms bank timeout causes 64% of buyers to abandon their cart permanently.",
            "slide_3_web_engine": "Multi-gateway dynamic routing with automated webhook reconciliation.",
            "slide_4_seo_and_design": "Native PhonePe/GPay intent sheet with sub-1.1s checkout load time.",
        }
    }

    print("Testing Media Generation...")
    pack = generator.generate_platform_pack(dummy_campaign)
    print("Platform Pack:", pack)

    print("\nTesting Carousel Generation...")
    slides = generator.generate_carousel_deck(dummy_campaign)
    print(f"Generated {len(slides)} carousel slides.")

    print("\nTesting 30-Day Pruning...")
    pruned = generator.prune_old_media(max_age_days=30)
    print(f"Pruned {pruned} old files.")
