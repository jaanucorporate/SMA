"""
Video Meme Engine Service: Programmatically composites funny, relatable dev meme
videos with high-contrast Swiss-style hook banners, H.264 video, and stereo AAC audio.
"""

import os
import sys
import random
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
import cv2

from app.core import config


def get_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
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


class VideoMemeService:
    def __init__(self):
        self.memes_dir = config.VIDEO_MEMES_DIR
        self.output_dir = config.OUTPUT_DIR
        self.media_dir = config.MEDIA_DIR
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    def get_available_templates(self) -> List[Path]:
        """Finds all available template videos in assets/video_memes/ and output/."""
        templates = list(self.memes_dir.glob("*.mp4"))
        if not templates:
            # Fallback to output/*.mp4 or assets/*.mp4
            templates = list(config.ASSETS_DIR.glob("*.mp4")) + list(self.output_dir.glob("*.mp4"))
        return templates

    def generate_meme_reel(
        self,
        headline_hook: str,
        subtitle: str = "Why standard setups fail in India & the engineering fix",
        template_video: Optional[str] = None,
        category_tag: Optional[str] = None,
        theme_color: Optional[Tuple[int, int, int]] = None,
    ) -> str:
        """
        Renders a high-engagement funny developer meme reel with top Swiss hook banner.
        Preserves original audio track and encodes to H.264 (yuv420p) + AAC audio.
        Saves output in media/YYYY-MM/ for 30-day retention.
        """
        month_str = datetime.now().strftime("%Y-%m")
        month_dir = self.media_dir / month_str
        month_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        final_output = month_dir / f"video_reel_{timestamp}.mp4"

        # 1. Resolve source video clip with rotation
        if template_video and os.path.exists(template_video):
            source_video = Path(template_video)
        else:
            candidates = self.get_available_templates()
            if not candidates:
                return self._create_animated_fallback_reel(headline_hook, subtitle, final_output)
            # Pick randomly from available meme clips to ensure diversity
            source_video = random.choice(candidates)

        print(f"[VideoService] Using source meme clip: {source_video}")

        # 2. Get video dimensions
        cap = cv2.VideoCapture(str(source_video))
        orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1080
        orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 1920
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        cap.release()

        # Target 9:16 vertical reel standard: 1080 x 1920
        W = 1080
        H = 1920
        banner_h = 360  # Top banner for the meme hook text

        # 3. Create high-contrast Modern Meme Header Banner
        banner_img = Image.new("RGBA", (W, banner_h), color=(10, 14, 24, 255))
        draw = ImageDraw.Draw(banner_img)

        # Subtle grid dots on banner
        for x in range(20, W, 40):
            for y in range(20, banner_h, 40):
                draw.point((x, y), fill=(26, 36, 56, 255))

        font_pill = get_font(20, bold=True)
        font_hook = get_font(36, bold=True)
        font_sub = get_font(22, bold=False)

        accent = theme_color or (56, 189, 248)
        tag_text = category_tag or "🔥 DEV REALITY & SYSTEM SCALE"

        # Category Pill
        pill_bbox = font_pill.getbbox(tag_text)
        pill_w = (pill_bbox[2] - pill_bbox[0]) + 32
        draw.rounded_rectangle([40, 30, 40 + pill_w, 70], radius=8, fill=(20, 28, 46), outline=accent, width=2)
        draw.text((56, 38), tag_text, font=font_pill, fill=accent)

        # Main Hook
        hook_lines = wrap_text(headline_hook, font_hook, W - 80)[:3]
        y_cursor = 88
        for line in hook_lines:
            draw.text((40, y_cursor), line, font=font_hook, fill=(248, 250, 252))
            y_cursor += 46

        # Subtitle
        sub_lines = wrap_text(subtitle, font_sub, W - 80)[:2]
        y_cursor += 6
        for line in sub_lines:
            draw.text((40, y_cursor), line, font=font_sub, fill=(148, 163, 184))
            y_cursor += 28

        # Divider line with accent color
        draw.line([(0, banner_h - 3), (W, banner_h - 3)], fill=accent, width=3)

        temp_banner_path = self.output_dir / "temp_video_banner.png"
        banner_img.save(str(temp_banner_path))

        # 4. Composite video with top banner and preserve AAC audio using FFmpeg
        temp_no_audio = self.output_dir / "temp_video_video_only.mp4"

        # FFmpeg filter: Pad video to 1080x1920, position video below banner (y=banner_h), overlay banner at top
        video_slot_h = H - banner_h
        filter_complex = (
            f"[0:v]scale={W}:{video_slot_h}:force_original_aspect_ratio=decrease,pad={W}:{video_slot_h}:(ow-iw)/2:(oh-ih)/2:color=black[vid];"
            f"[vid]pad={W}:{H}:0:{banner_h}:color=black[bg];"
            f"[bg][1:v]overlay=0:0[outv]"
        )

        cmd = [
            self.ffmpeg_exe,
            "-y",
            "-i", str(source_video),
            "-i", str(temp_banner_path),
            "-filter_complex", filter_complex,
            "-map", "[outv]",
            "-map", "0:a?",  # Map audio if exists
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "20",
            "-preset", "fast",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            str(final_output),
        ]

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if res.returncode != 0:
                print(f"[VideoService] FFmpeg composite warning: {res.stderr[:200]}")
                # Fallback to simple clean render
                return self._render_direct_clean_video(source_video, final_output)
        except Exception as e:
            print(f"[VideoService] Error during composite: {e}")
            return self._render_direct_clean_video(source_video, final_output)

        print(f"[VideoService] Successfully rendered Meme Reel to: {final_output}")
        return str(final_output)

    def _render_direct_clean_video(self, source_path: Path, output_path: Path) -> str:
        cmd = [
            self.ffmpeg_exe,
            "-y",
            "-i", str(source_path),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            str(output_path),
        ]
        subprocess.run(cmd, capture_output=True, text=True)
        return str(output_path)

    def _create_animated_fallback_reel(self, hook: str, sub: str, output_path: Path) -> str:
        """Creates a sleek 5-second technical visual video clip if no raw mp4 templates exist."""
        W, H = 1080, 1920
        fps = 30
        duration_sec = 5
        total_frames = fps * duration_sec

        font_title = get_font(52, bold=True)
        font_sub = get_font(28, bold=False)
        font_brand = get_font(24, bold=True)

        writer = cv2.VideoWriter(
            str(output_path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (W, H),
        )

        for i in range(total_frames):
            img = Image.new("RGB", (W, H), color=(9, 13, 22))
            draw = ImageDraw.Draw(img)

            # Animated radar wave
            pulse = int((i % 45) * 8)
            draw.ellipse([W//2 - pulse, H//2 - pulse, W//2 + pulse, H//2 + pulse], outline=(30, 58, 95), width=2)

            # Headline
            y = 500
            for line in wrap_text(hook, font_title, W - 120)[:4]:
                draw.text((60, y), line, font=font_title, fill=(248, 250, 252))
                y += 68

            y += 40
            for line in wrap_text(sub, font_sub, W - 120)[:3]:
                draw.text((60, y), line, font=font_sub, fill=(148, 163, 184))
                y += 40

            draw.text((60, H - 120), "Jaanucorp Solutions // Dev Studio", font=font_brand, fill=(56, 189, 248))

            import numpy as np
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            writer.write(frame)

        writer.release()
        return str(output_path)


# Singleton instance
video_meme_service = VideoMemeService()
