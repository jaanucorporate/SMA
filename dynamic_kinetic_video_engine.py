"""
Dynamic Kinetic Short-Form Video Reel Engine for Jaanucorp Solutions.
ZERO SLIDES. ZERO PRESENTATION CARDS. PURE MOTION.
- Takes the 3D cinematic AI video from LTX-Video as an uninterrupted full-bleed background (720x1280).
- Overlays modern, high-velocity kinetic typography directly over the video with zero slide containers.
- Dynamically highlights key punch words in Electric Cyan and Jaanucorp Gold.
- Supports 4 adaptive visual archetypes (Kinetic Subtitles, Incident Investigation, Cinematic Editorial, Velocity Cut).
- Synchronizes with pristine stereo audio and smooth temporal transitions.
"""

import os
import sys
import re
import base64
import shutil
import subprocess
import textwrap
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import imageio_ffmpeg

from app.core import config
from agency_video_generator import get_browser_executable

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

AUDIO_PATH = Path("assets/user_ref_audio.mp3")


def split_words_clean(text: str, max_chars_per_line: int = 24) -> List[str]:
    """Wraps text cleanly without breaking words in the middle."""
    lines = textwrap.wrap(text, width=max_chars_per_line)
    return lines[:4] if lines else [text]


class DynamicKineticVideoEngine:
    def __init__(self, output_dir: Optional[Path] = None):
        self.browser_path = get_browser_executable()
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.media_dir = config.MEDIA_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.media_dir.mkdir(parents=True, exist_ok=True)

    def render_transparent_frame(
        self,
        html_content: str,
        output_png: Path,
        width: int = 720,
        height: int = 1280
    ) -> Path:
        """Renders pure transparent HTML/CSS typography overlay with Chromium headless."""
        temp_html = self.output_dir / f"temp_kinetic_{output_png.stem}.html"
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(html_content)

        output_png.parent.mkdir(parents=True, exist_ok=True)
        abs_html_uri = temp_html.resolve().as_uri()
        abs_out_str = str(output_png.resolve())

        cmd = [
            self.browser_path,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--default-background-color=00000000",
            f"--window-size={width},{height}",
            f"--screenshot={abs_out_str}",
            abs_html_uri
        ]

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not output_png.exists():
            raise RuntimeError(f"Chromium overlay render failed: {res.stderr}")

        return output_png

    def build_kinetic_overlay_html(
        self,
        headline_lines: List[str],
        highlight_word: Optional[str] = None,
        category_tag: str = "LIVE ARCHITECTURAL RADAR",
        archetype: str = "kinetic_subtitles",
        phase_index: int = 0
    ) -> str:
        """
        Generates transparent HTML/CSS for floating kinetic typography.
        STRICTLY NO BACKGROUND CARDS. NO SLIDES. ONLY FLOATING TEXT OVER VIDEO.
        """
        # Format lines with glowing highlight word
        formatted_lines = []
        for line in headline_lines:
            words = line.split(" ")
            line_parts = []
            for w in words:
                clean_w = w.strip(".,;:!?\"'")
                if highlight_word and clean_w.lower() == highlight_word.lower():
                    line_parts.append(f'<span class="accent-gold">{w}</span>')
                elif any(k in clean_w.lower() for k in ["rbi", "audit", "security", "zero-downtime", "concurrency", "latency", "ai", "300%", "failover", "fintech", "apis", "api"]):
                    line_parts.append(f'<span class="accent-cyan">{w}</span>')
                else:
                    line_parts.append(f'<span class="word">{w}</span>')
            formatted_lines.append(" ".join(line_parts))

        text_block_html = "<br/>".join(formatted_lines)
        font_size = "36px" if len(headline_lines) >= 4 else "44px"

        # Clean kicker text - strictly NO red pills or telemetry boxes
        clean_tag = re.sub(r"^[🔴⚡🧠💳🔬🌐🏛️📱\s•]+", "", category_tag).strip()
        tag_badge = f'<div class="clean-kicker">{clean_tag}</div>'

        archetype_css = """
        .clean-kicker {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            font-size: 13px;
            font-weight: 800;
            letter-spacing: 0.22em;
            text-transform: uppercase;
            color: #38bdf8;
            margin-bottom: 12px;
            text-shadow: 0 2px 10px rgba(0,0,0,0.9);
        }
        .kinetic-phrase {
            font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
            font-weight: 900;
            letter-spacing: -0.02em;
            text-transform: uppercase;
        }
        """

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            width: 720px;
            height: 1280px;
            background: transparent !important;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            padding: 60px 48px 120px 48px;
            color: #ffffff;
        }}

        {archetype_css}

        /* Top Minimal Branding - Pure borderless typography */
        .top-brand {{
            position: absolute;
            top: 50px;
            left: 48px;
            right: 48px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}

        .brand-monogram {{
            font-family: -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: 11px;
            font-weight: 800;
            color: rgba(255, 255, 255, 0.7);
            letter-spacing: 0.18em;
            text-transform: uppercase;
            text-shadow: 0 2px 8px rgba(0,0,0,0.8);
        }}

        /* Pure Floating Kinetic Typography - NO CARD BACKGROUND */
        .kinetic-stage {{
            position: relative;
            z-index: 10;
        }}

        .kinetic-phrase {{
            font-size: {font_size};
            line-height: 1.15;
            color: #ffffff;
            text-shadow: 
                0 4px 20px rgba(0, 0, 0, 0.95),
                0 2px 6px rgba(0, 0, 0, 0.8),
                0 0 40px rgba(0, 0, 0, 0.6);
        }}

        .accent-gold {{
            color: #FFD700 !important;
            text-shadow: 
                0 0 25px rgba(255, 215, 0, 0.6),
                0 2px 10px rgba(0,0,0,0.9);
            font-weight: 950;
        }}

        .accent-cyan {{
            color: #00E5FF !important;
            text-shadow: 
                0 0 25px rgba(0, 229, 255, 0.6),
                0 2px 10px rgba(0,0,0,0.9);
            font-weight: 950;
        }}

        .bottom-watermark {{
            position: absolute;
            bottom: 45px;
            left: 48px;
            font-family: monospace;
            font-size: 11px;
            color: rgba(255, 255, 255, 0.6);
            letter-spacing: 0.2em;
            text-transform: uppercase;
            text-shadow: 0 2px 8px rgba(0,0,0,0.8);
        }}
    </style>
</head>
<body>
    <div class="top-brand">
        <div class="brand-monogram">
            <span class="brand-dot"></span>
            <span>JAANUCORP • HIGH-CONCURRENCY ENGINEERING</span>
        </div>
    </div>

    <div class="kinetic-stage">
        {tag_badge}
        <div class="kinetic-phrase">
            {text_block_html}
        </div>
    </div>

    <div class="bottom-watermark">
        JAANUCORP.COM // CLOUD ARCHITECTURE &amp; AUDITS
    </div>
</body>
</html>"""
        return html

    def build_stationary_bottom_anchor_html(
        self,
        brand_text: str = "JAANUCORP SOLUTIONS",
        tag_text: str = "SUB-120MS RESILIENCE"
    ) -> str:
        """
        Renders an elegant, non-intrusive bottom watermark anchor:
        - Stationary typography with glowing accent dot
        - ZERO card containers, ZERO changing words
        """
        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body, html {{ width: 720px; height: 1280px; overflow: hidden; background: transparent; }}
  .bottom-anchor {{
    position: absolute;
    bottom: 50px;
    left: 48px;
    right: 48px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.18em;
    color: rgba(255, 255, 255, 0.7);
    text-transform: uppercase;
    text-shadow: 0 2px 8px rgba(0,0,0,0.9);
  }}
  .dot {{
    width: 6px;
    height: 6px;
    background: #38bdf8;
    border-radius: 50%;
    display: inline-block;
    margin-right: 6px;
  }}
</style>
</head>
<body>
<div class="bottom-anchor">
  <div><span class="dot"></span>{brand_text}</div>
  <div>{tag_text}</div>
</div>
</body>
</html>"""

    def generate_continuous_camera_motion_base(
        self,
        input_source: Path,
        target_duration: float = 10.0,
        width: int = 720,
        height: int = 1280,
        fps: int = 30
    ) -> Path:
        """
        Synthesizes an unbroken, continuous, non-repeating forward camera flight:
        - Constant forward sub-pixel velocity (dolly-in from zoom 1.00 to 1.36)
        - Constant vertical crane glide through the physical architecture
        - ZERO loops, ZERO reversals, ZERO repeating frames.
        """
        output_path = self.output_dir / f"continuous_motion_{input_source.stem}.mp4"
        total_frames = int(target_duration * fps)

        input_path = Path(input_source)
        is_video = input_path.suffix.lower() in [".mp4", ".mov", ".mkv", ".webm"]

        img_source = input_path
        if is_video:
            try:
                probe_cmd = [
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1", str(input_path)
                ]
                res = subprocess.run(probe_cmd, capture_output=True, text=True)
                dur = float(res.stdout.strip()) if res.stdout.strip() else 0.0
            except Exception:
                dur = 0.0

            if dur >= target_duration - 0.5:
                # Video is already long enough: scale, crop and trim without any looping
                cmd = [
                    self.ffmpeg_exe, "-y",
                    "-i", str(input_path),
                    "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1",
                    "-t", str(target_duration),
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                    str(output_path)
                ]
                subprocess.run(cmd, check=True)
                return output_path
            else:
                # Short video (<4s, like 1.9s clip): extract high-resolution keyframe
                # so camera motion across the full duration is continuous and never loops
                temp_frame = self.output_dir / f"keyframe_{input_path.stem}.jpg"
                cmd_kf = [
                    self.ffmpeg_exe, "-y",
                    "-ss", "0.5",
                    "-i", str(input_path),
                    "-vframes", "1",
                    "-q:v", "2",
                    str(temp_frame)
                ]
                subprocess.run(cmd_kf, check=True)
                img_source = temp_frame

        if not img_source.exists():
            img_source = Path("assets/archetypes/consumer_traffic_surge.jpg")

        filter_zoompan = (
            f"zoompan="
            f"z='min(zoom+0.0012,1.36)':"
            f"x='iw/2-(iw/zoom/2)':"
            f"y='(ih-ih/zoom)*(on/{total_frames})':"
            f"d={total_frames}:s={width}x{height}:fps={fps}"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(img_source),
            "-filter_complex", filter_zoompan,
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-t", str(target_duration),
            "-movflags", "+faststart",
            str(output_path)
        ]
        subprocess.run(cmd, check=True)
        return output_path

    def prepare_continuous_video_loop(
        self,
        input_clip: Path,
        target_duration: float = 10.0,
        width: int = 720,
        height: int = 1280
    ) -> Path:
        """
        Extends the visual into a continuous, seamless, full-bleed 9:16 vertical motion video.
        Uses continuous forward camera trajectory with ZERO looping and ZERO reversals.
        """
        return self.generate_continuous_camera_motion_base(
            input_source=input_clip,
            target_duration=target_duration,
            width=width,
            height=height
        )

    def prepare_multi_shot_video_base(
        self,
        shot_threat: Path,
        shot_resolution: Path,
        target_duration: float = 10.0,
        transition_offset: float = 4.5,
        transition_duration: float = 0.6,
        width: int = 720,
        height: int = 1280
    ) -> Path:
        """
        Combines Shot 1 (Threat Architecture) and Shot 2 (Hardened Architecture)
        with continuous unbroken forward camera movement across both shots and
        a smooth cross-dissolve at the transition point.
        ZERO frame loops or ping-pong reversals.
        """
        output_base = self.output_dir / f"multi_shot_base_{shot_threat.stem}_{shot_resolution.stem}.mp4"
        shot1_dur = transition_offset + transition_duration
        shot2_dur = target_duration - transition_offset + transition_duration

        s1_vid = self.generate_continuous_camera_motion_base(
            input_source=shot_threat,
            target_duration=shot1_dur,
            width=width,
            height=height
        )
        s2_vid = self.generate_continuous_camera_motion_base(
            input_source=shot_resolution,
            target_duration=shot2_dur,
            width=width,
            height=height
        )

        filter_str = (
            f"[0:v][1:v]xfade=transition=fade:duration={transition_duration}:offset={transition_offset}[outv]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(s1_vid),
            "-i", str(s2_vid),
            "-filter_complex", filter_str,
            "-map", "[outv]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-t", str(target_duration),
            "-movflags", "+faststart",
            str(output_base)
        ]
        subprocess.run(cmd, check=True)
        return output_base

    def build_cinematic_hook_overlay_html(self, hook_text: str) -> str:
        """
        Renders a clean, modern, borderless transparent overlay for the video hook:
        - Pure white bold typography with soft drop shadow
        - Key numbers and words highlighted in radiant cyan
        - ZERO background boxes, ZERO pill badges, ZERO terminal HUDs
        """
        words = hook_text.split(" ")
        formatted = []
        for w in words:
            clean_w = w.strip(".,;:!?\"'")
            if any(char.isdigit() for char in clean_w) or clean_w.lower() in ["cr", "req/sec", "zero-downtime", "concurrency", "latency", "scale", "crash", "outage", "surge", "breach"]:
                formatted.append(f'<span style="color:#38bdf8;">{w}</span>')
            else:
                formatted.append(w)
        headline_html = " ".join(formatted)

        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body, html {{ width: 720px; height: 1280px; overflow: hidden; background: transparent; }}
  .wrapper {{
    width: 720px;
    height: 1280px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    align-items: center;
    padding-top: 135px;
    text-align: center;
  }}
  .hook-title {{
    font-size: 38px;
    font-weight: 900;
    line-height: 1.15;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: -0.02em;
    max-width: 620px;
    text-shadow: 0 4px 24px rgba(0,0,0,0.95), 0 2px 8px rgba(0,0,0,0.9);
  }}
</style>
</head>
<body>
<div class="wrapper">
  <div class="hook-title">{headline_html}</div>
</div>
</body>
</html>"""

    def build_cinematic_resolution_overlay_html(self, kicker: str, resolution_title: str) -> str:
        """
        Renders a clean, minimal lower-third branding overlay:
        - Sleek uppercase kicker in cyan tracking 0.18em
        - Bold, elegant resolution title in white
        - ZERO background boxes, ZERO pill badges, ZERO terminal HUDs
        """
        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body, html {{ width: 720px; height: 1280px; overflow: hidden; background: transparent; }}
  .wrapper {{
    width: 720px;
    height: 1280px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    align-items: center;
    padding-bottom: 145px;
    text-align: center;
  }}
  .kicker {{
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 8px;
    text-shadow: 0 2px 12px rgba(0,0,0,0.9);
  }}
  .res-title {{
    font-size: 34px;
    font-weight: 900;
    line-height: 1.15;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: -0.02em;
    max-width: 620px;
    text-shadow: 0 4px 24px rgba(0,0,0,0.95), 0 2px 8px rgba(0,0,0,0.9);
  }}
</style>
</head>
<body>
<div class="wrapper">
  <div class="kicker">{kicker}</div>
  <div class="res-title">{resolution_title}</div>
</div>
</body>
</html>"""

    def generate_autonomous_contextual_reel(
        self,
        output_video_path: Path,
        shot_threat: Path,
        shot_resolution: Path,
        story_package: Dict[str, Any],
        duration: float = 11.0,
    ) -> Path:
        """
        Assembles a genuine, full-bleed cinematic video reel:
        - 100% full-screen vertical footage with continuous camera movement
        - Shot 1 (0.0s - 4.5s): Physical threat / crisis video
        - Transition (4.5s - 5.0s): Seamless film cross-dissolve
        - Shot 2 (5.0s - 11.0s): Hardened resolution video
        - Hook overlay (0.3s - 3.3s): Borderless modern typography at top
        - Resolution overlay (7.2s - 10.4s): Minimal lower-third at bottom
        - Mid-video (3.3s - 7.2s): Pure uninterrupted cinematic visuals
        - Stereo AAC Audio overlay
        - Bakes Picture-First Hero Poster into Frame 0 (0.0s - 1.8s)
        """
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[DynamicKineticEngine] Building Pure Cinematic Reel ({story_package.get('domain')})...")

        # Step 1: Prepare multi-shot continuous video base with film cross-dissolve
        base_video = self.prepare_multi_shot_video_base(
            shot_threat=shot_threat,
            shot_resolution=shot_resolution,
            target_duration=duration,
            transition_offset=4.5,
            transition_duration=0.5,
            width=720,
            height=1280
        )

        # Step 2: Extract clean copy lines (NO PPT slides!)
        hook_lines = story_package.get("phase1_headline") or ["SCALE UNDER HIGH CONCURRENCY"]
        hook_text = " ".join(hook_lines) if isinstance(hook_lines, list) else str(hook_lines)

        # Step 3: Render transparent overlays - ZERO changing words!
        out_hook_png = self.output_dir / f"cinematic_hook_{output_video_path.stem}.png"
        out_bottom_png = self.output_dir / f"cinematic_bottom_{output_video_path.stem}.png"

        hook_html = self.build_cinematic_hook_overlay_html(hook_text)
        bottom_html = self.build_stationary_bottom_anchor_html(
            brand_text="JAANUCORP SOLUTIONS",
            tag_text="SUB-120MS RESILIENCE"
        )

        self.render_transparent_frame(hook_html, out_hook_png)
        self.render_transparent_frame(bottom_html, out_bottom_png)

        # Step 4: Composite onto base video with smooth fade transitions
        # Hook fades in at 0.4s, fades out cleanly by 2.6s
        # Bottom anchor stays stationary throughout
        # Entire middle and end (2.6s - 10.0s): ZERO CHANGING WORDS! Pure uninterrupted continuous motion!
        filter_complex = (
            "[1:v]format=rgba,fade=t=in:st=0.4:d=0.3:alpha=1,fade=t=out:st=2.3:d=0.3:alpha=1[ol0];"
            "[2:v]format=rgba,fade=t=in:st=0.2:d=0.5:alpha=1[ol1];"
            "[0:v][ol0]overlay=0:0:enable='between(t,0.4,2.7)'[v1];"
            "[v1][ol1]overlay=0:0[video_out]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(base_video),
            "-loop", "1", "-t", str(duration), "-i", str(out_hook_png),
            "-loop", "1", "-t", str(duration), "-i", str(out_bottom_png),
        ]

        has_audio = AUDIO_PATH.exists()
        if has_audio:
            cmd.extend(["-i", str(AUDIO_PATH)])
            cmd.extend([
                "-filter_complex", filter_complex,
                "-map", "[video_out]",
                "-map", "3:a",
                "-af", f"afade=t=out:st={duration - 1.0}:d=1.0,volume=0.85",
                "-c:a", "aac",
                "-b:a", "192k",
            ])
        else:
            cmd.extend([
                "-filter_complex", filter_complex,
                "-map", "[video_out]",
            ])

        cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-t", str(duration),
            "-movflags", "+faststart",
            str(output_video_path)
        ])

        print(f"[DynamicKineticEngine] Rendering pure cinematic reel via FFmpeg...")
        subprocess.run(cmd, check=True)
        print(f"[DynamicKineticEngine] Synthesized pure cinematic reel: {output_video_path} ({output_video_path.stat().st_size} bytes)")

        # Step 5: Optional Picture-First Hero Poster Frame 0 (hold_duration=0.0 for pure cinematic motion)
        self.bake_visual_hero_poster_into_frame0(
            video_path=output_video_path,
            story_package=story_package,
            hold_duration=0.0
        )

        return output_video_path

    def bake_visual_hero_poster_into_frame0(
        self,
        video_path: Path,
        story_package: Dict[str, Any],
        hold_duration: float = 0.0,
    ) -> Path:
        """
        Optionally overlays the picture-first hero poster onto the initial frames of the video reel.
        If hold_duration <= 0.0 (default for pure cinematic flow), it leaves the video starting immediately
        with active camera movement and zero PPT freeze.
        """
        if hold_duration <= 0.0:
            return video_path

        poster_candidate = self.output_dir / "video_cover_vertical_9x16.jpg"
        if not poster_candidate.exists():
            poster_candidate = Path("output/visual_hero_poster_vertical.jpg")

        if not poster_candidate.exists():
            return video_path

        temp_out = video_path.with_name(f"f0_{video_path.name}")
        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(video_path),
            "-loop", "1", "-t", str(hold_duration), "-i", str(poster_candidate),
            "-filter_complex", f"[1:v]scale=720:1280[poster];[0:v][poster]overlay=0:0:enable='between(t,0,{hold_duration})'[v]",
            "-map", "[v]",
            "-map", "0:a?",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            str(temp_out)
        ]
        try:
            subprocess.run(cmd, check=True)
            if temp_out.exists() and temp_out.stat().st_size > 0:
                temp_out.replace(video_path)
        except Exception as e:
            print(f"[DynamicKineticEngine] Warning: Could not bake frame0 poster: {e}")
            if temp_out.exists():
                temp_out.unlink()

        return video_path

    def generate_multi_shot_narrative_reel(
        self,
        output_video_path: Path,
        shot_threat: Path,
        shot_resolution: Path,
        hook_headline: str,
        news_title: str,
        features_list: List[str],
        archetype: str = "incident_investigation",
        duration: float = 11.0,
    ) -> Path:
        """
        Composites an authentic 2-Shot Narrative Short-Form Video Reel:
        - Shot 1 (0.0s - 4.5s): THE THREAT / ATTACK (Server overload, flashing alert blades)
          Synchronized with Beat 1 (Hook) and Beat 2 (Threat Mandate).
        - Transition (4.5s - 5.0s): Seamless film cross-dissolve.
        - Shot 2 (5.0s - 11.0s): THE RESOLUTION / HARDENED INFRASTRUCTURE (Serene blue/gold corridor)
          Synchronized with Beat 3 (Sub-120ms Concurrency) and Beat 4 (Scale Without The Crash).
        - Stereo AAC Audio overlay.
        """
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[DynamicKineticEngine] Building Multi-Shot Narrative Reel ({archetype})...")
        print(f"[DynamicKineticEngine] Shot 1 (Threat) -> Film XFade -> Shot 2 (Resolution)")

        # Step 1: Prepare the 2-shot continuous video base
        base_video = self.prepare_multi_shot_video_base(
            shot_threat=shot_threat,
            shot_resolution=shot_resolution,
            target_duration=duration,
            transition_offset=4.5,
            transition_duration=0.5,
            width=720,
            height=1280
        )
        print(f"[DynamicKineticEngine] Multi-shot base prepared: {base_video.name}")

        # Step 2: Clean Intro Hook (0.4s to 2.6s) - ZERO changing words!
        out_hook_png = self.output_dir / f"multi_hook_{output_video_path.stem}.png"
        hook_html = self.build_cinematic_hook_overlay_html(hook_headline)
        self.render_transparent_frame(hook_html, out_hook_png)

        # Step 3: Stationary Minimal Bottom Anchor (NO changing words)
        out_bottom_png = self.output_dir / f"multi_bottom_{output_video_path.stem}.png"
        bottom_html = self.build_stationary_bottom_anchor_html(
            brand_text="JAANUCORP SOLUTIONS",
            tag_text="SUB-120MS RESILIENCE"
        )
        self.render_transparent_frame(bottom_html, out_bottom_png)

        # Step 4: Composite onto base video with smooth fade transitions
        # Hook fades in at 0.4s, fades out cleanly by 2.6s
        # Bottom anchor stays constant throughout
        # Entire remainder (2.6s to 10.0s): ZERO CHANGING WORDS! Pure uninterrupted continuous motion!
        filter_complex = (
            "[1:v]format=rgba,fade=t=in:st=0.4:d=0.3:alpha=1,fade=t=out:st=2.3:d=0.3:alpha=1[hook];"
            "[2:v]format=rgba,fade=t=in:st=0.2:d=0.5:alpha=1[bottom];"
            "[0:v][hook]overlay=0:0:enable='between(t,0.4,2.7)'[v1];"
            "[v1][bottom]overlay=0:0[video_out]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(base_video),
            "-loop", "1", "-t", str(duration), "-i", str(out_hook_png),
            "-loop", "1", "-t", str(duration), "-i", str(out_bottom_png),
        ]

        has_audio = AUDIO_PATH.exists()
        if has_audio:
            cmd.extend(["-i", str(AUDIO_PATH)])
            cmd.extend([
                "-filter_complex", filter_complex,
                "-map", "[video_out]",
                "-map", "3:a",
                "-af", f"afade=t=out:st={duration - 1.0}:d=1.0,volume=0.85",
                "-c:a", "aac",
                "-b:a", "192k",
            ])
        else:
            cmd.extend([
                "-filter_complex", filter_complex,
                "-map", "[video_out]",
            ])

        cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-t", str(duration),
            "-movflags", "+faststart",
            str(output_video_path)
        ])

        subprocess.run(cmd, check=True)
        print(f"[DynamicKineticEngine] Successfully generated Multi-Shot Reel: {output_video_path} ({output_video_path.stat().st_size} bytes)")
        return output_video_path

    def generate_kinetic_reel(
        self,
        output_video_path: Path,
        ai_clip_path: Path,
        hook_headline: str,
        news_title: str,
        features_list: List[str],
        archetype: str = "kinetic_subtitles",
        duration: float = 10.0,
    ) -> Path:
        """
        Synthesizes a continuous motion video reel with ZERO changing words:
        1. Continuous forward camera motion throughout the entire duration (ZERO loops).
        2. Clean Intro Hook (0.4s - 2.6s) that dissolves away cleanly.
        3. From 2.6s to 10.0s: ZERO CHANGING WORDS! 100% pure cinematic visual flight.
        4. Stationary minimal bottom watermark for Jaanucorp Solutions.
        5. Full stereo audio with smooth fadeout.
        """
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[DynamicKineticEngine] Building Pure Continuous Motion Reel ({archetype})...")
        print(f"[DynamicKineticEngine] ZERO LOOPS. ZERO CHANGING WORDS. 100% Continuous Cinema.")

        # Step 1: Continuous forward camera motion base
        base_video = self.prepare_continuous_video_loop(
            input_clip=ai_clip_path,
            target_duration=duration,
            width=720,
            height=1280
        )

        # Step 2: Clean Intro Hook (0.4s to 2.6s)
        out_hook_png = self.output_dir / f"cinematic_hook_{output_video_path.stem}.png"
        hook_html = self.build_cinematic_hook_overlay_html(hook_headline)
        self.render_transparent_frame(hook_html, out_hook_png)

        # Step 3: Stationary Minimal Bottom Anchor (NO changing words)
        out_bottom_png = self.output_dir / f"cinematic_bottom_{output_video_path.stem}.png"
        bottom_html = self.build_stationary_bottom_anchor_html(
            brand_text="JAANUCORP SOLUTIONS",
            tag_text="SUB-120MS RESILIENCE"
        )
        self.render_transparent_frame(bottom_html, out_bottom_png)

        # Step 4: Composite onto base video:
        # Hook fades in at 0.4s, fades out cleanly by 2.6s
        # Bottom anchor stays constant throughout
        # Entire remainder (2.6s to 10.0s): ZERO CHANGING WORDS
        filter_complex = (
            "[1:v]format=rgba,fade=t=in:st=0.4:d=0.3:alpha=1,fade=t=out:st=2.3:d=0.3:alpha=1[hook];"
            "[2:v]format=rgba,fade=t=in:st=0.2:d=0.5:alpha=1[bottom];"
            "[0:v][hook]overlay=0:0:enable='between(t,0.4,2.7)'[v1];"
            "[v1][bottom]overlay=0:0[video_out]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(base_video),
            "-loop", "1", "-t", str(duration), "-i", str(out_hook_png),
            "-loop", "1", "-t", str(duration), "-i", str(out_bottom_png),
        ]

        has_audio = AUDIO_PATH.exists()
        if has_audio:
            cmd.extend(["-i", str(AUDIO_PATH)])
            cmd.extend([
                "-filter_complex", filter_complex,
                "-map", "[video_out]",
                "-map", "3:a",
                "-af", f"afade=t=out:st={duration - 1.0}:d=1.0,volume=0.85",
                "-c:a", "aac",
                "-b:a", "192k",
            ])
        else:
            cmd.extend([
                "-filter_complex", filter_complex,
                "-map", "[video_out]",
            ])

        cmd.extend([
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-t", str(duration),
            "-movflags", "+faststart",
            str(output_video_path)
        ])

        subprocess.run(cmd, check=True)
        print(f"[DynamicKineticEngine] Successfully generated Continuous Motion Reel: {output_video_path} ({output_video_path.stat().st_size} bytes)")
        return output_video_path



    def render_screenshot(
        self,
        html_content: str,
        output_file: Path,
        width: int = 720,
        height: int = 1280
    ) -> Path:
        """Renders complete HTML/CSS page (including background image and glassmorphism) via Chromium."""
        temp_html = self.output_dir / f"temp_{output_file.stem}.html"
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(html_content)

        output_file.parent.mkdir(parents=True, exist_ok=True)
        abs_html_uri = temp_html.resolve().as_uri()
        abs_out_str = str(output_file.resolve())

        cmd = [
            self.browser_path,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--screenshot={abs_out_str}",
            abs_html_uri
        ]

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not output_file.exists():
            raise RuntimeError(f"Chromium screenshot render failed: {res.stderr}")

        return output_file

    def _get_logo_b64(self) -> str:
        """Returns base64-encoded transparent Jaanucorp logo PNG if present."""
        import base64

        logo_path = Path("assets/jaanucorp_logo.png")
        if logo_path.exists():
            return base64.b64encode(logo_path.read_bytes()).decode("utf-8")
        return ""

    def build_contextual_cover_html(
        self,
        cover_direction: Dict[str, Any],
        base_frame_b64: str,
        width: int = 720,
        height: int = 1280,
        aspect_ratio: str = "9:16",
        instruction_tweaks: Optional[str] = None
    ) -> str:
        """
        Builds a clean, elegant, poster-grade picture-first video cover:
        - 100% unblocked 8K visual hero artwork
        - Smooth, subtle dark gradient at the bottom that blends naturally with the picture
        - ZERO red pill badges, ZERO stat-chips, ZERO fake play buttons
        - Crisp, modern film title typography
        """
        kicker = cover_direction.get("hook_badge", "ENTERPRISE ARCHITECTURE")
        # Clean off any pill symbols or emojis from kicker
        kicker_clean = re.sub(r"^[🔴⚡🧠💳🔬🌐🏛️📱\s•]+", "", kicker).strip()

        headline_lines = cover_direction.get("main_headline", ["High-Concurrency Alert"])
        if isinstance(headline_lines, list):
            headline_text = " ".join(headline_lines)
        else:
            headline_text = str(headline_lines)

        # Highlight key words
        highlight_words = [w.lower() for w in cover_direction.get("highlight_words", ["scale", "overloads", "crash", "surge", "20.7", "120,000"])]
        formatted_words = []
        for w in headline_text.split(" "):
            clean_w = w.strip(".,;:!?\"'")
            if clean_w.lower() in highlight_words or any(char.isdigit() for char in clean_w):
                formatted_words.append(f'<span style="color:#38bdf8;">{w}</span>')
            else:
                formatted_words.append(w)
        headline_html = " ".join(formatted_words)

        subtitle = cover_direction.get("interesting_description", "Zero-downtime edge architecture for scaling platforms.")
        # Truncate subtitle to 1 clean sentence
        if "." in subtitle:
            subtitle = subtitle.split(".")[0].strip() + "."

        if aspect_ratio == "1:1":
            bottom_padding = "44px 36px 40px"
            headline_font_size = "34px"
            kicker_font_size = "12px"
            sub_font_size = "14px"
        elif aspect_ratio == "16:9":
            bottom_padding = "36px 48px 32px"
            headline_font_size = "32px"
            kicker_font_size = "12px"
            sub_font_size = "13px"
        else:
            bottom_padding = "60px 44px 54px"
            headline_font_size = "38px"
            kicker_font_size = "13px"
            sub_font_size = "15px"

        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
  body, html {{ width: {width}px; height: {height}px; overflow: hidden; background: #000; }}
  .container {{
    position: relative;
    width: {width}px;
    height: {height}px;
    background-image: url('data:image/jpeg;base64,{base_frame_b64}');
    background-size: cover;
    background-position: center;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
  }}
  .bottom-vignette {{
    padding: {bottom_padding};
    background: linear-gradient(0deg, rgba(2, 6, 23, 0.95) 0%, rgba(2, 6, 23, 0.75) 45%, rgba(2, 6, 23, 0) 100%);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .category-kicker {{
    font-size: {kicker_font_size};
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #38bdf8;
    text-shadow: 0 2px 10px rgba(0,0,0,0.8);
  }}
  .headline {{
    font-size: {headline_font_size};
    font-weight: 900;
    line-height: 1.12;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: -0.02em;
    text-shadow: 0 4px 20px rgba(0,0,0,0.9);
  }}
  .subtitle {{
    font-size: {sub_font_size};
    font-weight: 500;
    line-height: 1.45;
    color: #94a3b8;
    max-width: 600px;
    text-shadow: 0 2px 8px rgba(0,0,0,0.9);
  }}
  .top-logo-wrap {{
    position: absolute;
    top: 36px;
    left: 40px;
    padding: 12px 20px;
    border-radius: 14px;
    background: rgba(2, 6, 23, 0.55);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(148, 163, 184, 0.2);
    display: flex;
    align-items: center;
  }}
  .top-logo {{
    height: 54px;
    width: auto;
    display: block;
  }}
</style>
</head>
<body>
<div class="container">
  {f'<div class="top-logo-wrap"><img class="top-logo" src="data:image/png;base64,{self._get_logo_b64()}" alt="Jaanucorp Corporate Solutions" /></div>' if self._get_logo_b64() else ''}
  <div class="bottom-vignette">
    <div class="category-kicker">{kicker_clean}</div>
    <div class="headline">{headline_html}</div>
    <div class="subtitle">{subtitle}</div>
  </div>
</div>
</body>
</html>"""

    def build_detail_slide_html(
        self,
        slide_num: int,
        total_slides: int,
        kicker: str,
        headline: str,
        statement: str,
        cards: List[Dict[str, str]],
        footer_cta: str,
        base_frame_b64: str,
        width: int = 1080,
        height: int = 1350,
        accent: str = "#38bdf8",
    ) -> str:
        """
        Renders a dark-glass editorial breakdown slide (Slide 2 / Slide 3)
        with a lightly blurred hero-image backdrop and company logo footer.
        """
        logo_b64 = self._get_logo_b64()
        brand_html = (
            f'<img class="brand-logo" src="data:image/png;base64,{logo_b64}" alt="Jaanucorp Corporate Solutions" />'
            if logo_b64
            else '<div class="brand-text">JAANUCORP CORPORATE SOLUTIONS</div>'
        )

        cards_html = ""
        for c in (cards or [])[:3]:
            label = c.get("label", "KEY INSIGHT")
            value = c.get("value", "")
            cards_html += f"""
            <div class="detail-card">
              <div class="card-label" style="color:{accent};">{label}</div>
              <div class="card-value">{value}</div>
            </div>"""

        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
  body, html {{ width: {width}px; height: {height}px; overflow: hidden; background: #020617; }}
  .container {{
    position: relative;
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 72px 68px 60px;
  }}
  .blurred-bg {{
    position: absolute;
    inset: -20px;
    background-image: url('data:image/jpeg;base64,{base_frame_b64}');
    background-size: cover;
    background-position: center;
    filter: blur(8px) brightness(0.55) saturate(1.1);
    transform: scale(1.04);
    z-index: 0;
  }}
  .dark-scrim {{
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(2, 6, 23, 0.55) 0%, rgba(2, 6, 23, 0.42) 50%, rgba(2, 6, 23, 0.72) 100%);
    z-index: 1;
  }}
  .content {{
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    height: 100%;
    justify-content: space-between;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(148, 163, 184, 0.25);
    padding-bottom: 24px;
  }}
  .kicker {{
    font-size: 17px;
    font-weight: 700;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: {accent};
    text-shadow: 0 2px 10px rgba(0,0,0,0.85);
  }}
  .slide-counter {{
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: #cbd5e1;
    text-shadow: 0 2px 10px rgba(0,0,0,0.85);
  }}
  .main-block {{
    display: flex;
    flex-direction: column;
    gap: 26px;
    margin: 28px 0;
  }}
  .headline {{
    font-size: 54px;
    font-weight: 900;
    line-height: 1.08;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: -0.02em;
    text-shadow: 0 4px 22px rgba(0,0,0,0.92);
  }}
  .statement {{
    font-size: 26px;
    font-weight: 500;
    line-height: 1.48;
    color: #e2e8f0;
    border-left: 4px solid {accent};
    padding-left: 24px;
    text-shadow: 0 2px 14px rgba(0,0,0,0.92);
  }}
  .cards-stack {{
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-top: 8px;
  }}
  .detail-card {{
    background: rgba(2, 6, 23, 0.76);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 16px;
    padding: 22px 26px;
    backdrop-filter: blur(10px);
  }}
  .card-label {{
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 8px;
  }}
  .card-value {{
    font-size: 23px;
    font-weight: 600;
    line-height: 1.38;
    color: #f8fafc;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(148, 163, 184, 0.25);
    padding-top: 22px;
  }}
  .brand-logo {{
    height: 62px;
    width: auto;
    display: block;
  }}
  .brand-text {{
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #f1f5f9;
  }}
  .cta {{
    font-size: 16px;
    font-weight: 700;
    color: {accent};
    text-shadow: 0 2px 10px rgba(0,0,0,0.85);
  }}
</style>
</head>
<body>
  <div class="container">
    <div class="blurred-bg"></div>
    <div class="dark-scrim"></div>
    <div class="content">
      <div class="top-bar">
        <div class="kicker">{kicker}</div>
        <div class="slide-counter">0{slide_num} / 0{total_slides}</div>
      </div>
      <div class="main-block">
        <div class="headline">{headline}</div>
        <div class="statement">{statement}</div>
        <div class="cards-stack">{cards_html}</div>
      </div>
      <div class="footer">
        {brand_html}
        <div class="cta">{footer_cta}</div>
      </div>
    </div>
  </div>
</body>
</html>"""

    def generate_catchy_video_covers(
        self,
        output_dir: Path,
        base_video_path: Path,
        story_package: Dict[str, Any],
        watcher_agent: Optional[Any] = None,
        base_timestamp: float = 1.5,
    ) -> Dict[str, Any]:
        """
        Autonomously generates high-impact video cover images across 3 aspect ratios:
        - 9:16 Vertical (720x1280) for Reels/Shorts/Video Player Poster
        - 1:1 Square (1080x1080) for Feed Grid Preview & Carousel Cards
        - 16:9 Landscape (1280x720) for LinkedIn/Twitter Link Preview Cards
        
        Evaluates the primary cover with Film Watcher AI Agent against the 5-dimension
        Cover & Thumbnail Rubric, logging the full scorecard and applying feedback if needed.
        """
        import base64
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        cover_direction = story_package.get("cover_direction", {})
        if not cover_direction:
            # Fallback cover direction from story package
            cover_direction = {
                "hook_badge": story_package.get("editorial_badge_phase1", "⚠️ INCIDENT RADAR"),
                "main_headline": story_package.get("phase1_headline", ["High-Concurrency Alert"]),
                "highlight_words": ["rbi", "mandate", "collapse", "120,000", "security"],
                "telemetry_summary": [
                    ("ATTACK VECTOR:", "AI Credential Stuffing", "#FF4D4D"),
                    ("INCOMING RATE:", "120,000 req/sec", "#FFA500"),
                    ("HARDENED SLA:", "38ms Resilience Gate", "#00FF66"),
                ],
                "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
            }

        # Step 1: Resolve high-impact Picture-First visual artwork from archetype library
        archetype = story_package.get("archetype") or story_package.get("domain") or "CONSUMER_TRAFFIC_SURGE"
        archetype_map = {
            "CONSUMER_TRAFFIC_SURGE": Path("assets/archetypes/consumer_traffic_surge.jpg"),
            "CONSUMER_PLATFORM_SURGE": Path("assets/archetypes/consumer_traffic_surge.jpg"),
            "QUICK_COMMERCE_LOGISTICS": Path("assets/archetypes/quick_commerce_logistics.jpg"),
            "SUPPLY_CHAIN_LOGISTICS": Path("assets/archetypes/quick_commerce_logistics.jpg"),
            "NEURAL_AI_CORE": Path("assets/archetypes/neural_ai_core.jpg"),
            "AI_DEEP_TECH": Path("assets/archetypes/neural_ai_core.jpg"),
            "CYBER_LOCKDOWN": Path("assets/archetypes/cyber_lockdown.jpg"),
            "REGULATORY_SECURITY_AUDIT": Path("assets/archetypes/cyber_lockdown.jpg"),
            "SILICON_HARDWARE": Path("assets/archetypes/silicon_hardware.jpg"),
            "FINANCIAL_CONDUIT": Path("assets/archetypes/financial_conduit.jpg"),
            "ORBITAL_MESH": Path("assets/archetypes/orbital_mesh.jpg"),
            "FIBER_PHOTONIC": Path("assets/archetypes/fiber_photonic.jpg"),
            "HIGH_SPEED_RACK_DOLLY": Path("assets/archetypes/high_speed_rack_dolly.jpg"),
        }
        hero_art_path = None
        for key, p in archetype_map.items():
            if key in str(archetype).upper() and p.exists():
                hero_art_path = p
                break
        if not hero_art_path or not hero_art_path.exists():
            hero_art_path = Path("assets/archetypes/consumer_traffic_surge.jpg")

        if hero_art_path.exists():
            print(f"[DynamicKineticEngine] Selected Picture-First Artwork: {hero_art_path.name} for archetype: {archetype}")
            base_frame_b64 = base64.b64encode(hero_art_path.read_bytes()).decode("utf-8")
        else:
            base_frame_path = output_dir / "cover_base_frame.jpg"
            cmd = [
                self.ffmpeg_exe, "-y",
                "-ss", str(base_timestamp),
                "-i", str(base_video_path),
                "-vframes", "1",
                "-q:v", "2",
                str(base_frame_path)
            ]
            subprocess.run(cmd, check=True)
            base_frame_b64 = base64.b64encode(base_frame_path.read_bytes()).decode("utf-8")

        # Step 2: Define aspect ratio formats
        formats = [
            ("vertical_9x16", 720, 1280, "9:16"),
            ("square_1x1", 1080, 1080, "1:1"),
            ("landscape_16x9", 1280, 720, "16:9"),
        ]

        generated_covers = {}
        for name, width, height, ar in formats:
            cover_path = output_dir / f"video_cover_{name}.jpg"
            print(f"[DynamicKineticEngine] Rendering {ar} ({width}x{height}) cover image: {cover_path.name}...")
            html = self.build_contextual_cover_html(
                cover_direction=cover_direction,
                base_frame_b64=base_frame_b64,
                width=width,
                height=height,
                aspect_ratio=ar
            )
            self.render_screenshot(html, cover_path, width=width, height=height)
            generated_covers[name] = cover_path

        primary_vertical_cover = generated_covers["vertical_9x16"]

        # Step 3: Run Film Watcher AI Critique
        watcher_scorecard = None
        if watcher_agent:
            print(f"[DynamicKineticEngine] Sending vertical cover to Film Watcher AI Critic...")
            try:
                watcher_scorecard = watcher_agent.critique_cover_image(
                    cover_path=primary_vertical_cover,
                    news_title=story_package.get("phase1_headline", [""])[0],
                    news_summary=cover_direction.get("hook_badge", ""),
                    cover_direction=cover_direction
                )
                print(f"[DynamicKineticEngine] Film Watcher Cover Verdict: {watcher_scorecard.get('verdict')} ({watcher_scorecard.get('overall_score')}/100)")
            except Exception as e:
                print(f"[DynamicKineticEngine] Watcher critique error: {e}")

        return {
            "covers": generated_covers,
            "primary_cover": primary_vertical_cover,
            "scorecard": watcher_scorecard,
            "cover_direction": cover_direction
        }

    def generate_image_post_pack(
        self,
        output_dir: Path,
        hero_image_path: Path,
        story_package: Dict[str, Any],
        timestamp_str: str,
        watcher_agent: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Renders Option A Editorial Image Posts across 4:5 Portrait (1080x1350),
        1:1 Square (1080x1080), and 16:9 Landscape (1200x675) using the freshly
        generated AI hero image (zero video play buttons).
        """
        import base64

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        b1 = story_package.get("beat1", {})
        b2 = story_package.get("beat2", {})
        b3 = story_package.get("beat3", {})
        cover_direction = story_package.get("cover_direction", {}) or {}
        if not cover_direction.get("main_headline"):
            cover_direction = {
                "hook_badge": b1.get("category_tag", "JAANUCORP ARCHITECTURE RADAR"),
                "main_headline": b1.get("headline", ["ENTERPRISE SCALE", "ARCHITECTURE"]),
                "highlight_words": [b1.get("highlight_word", "SCALE"), "latency", "rbi", "upi", "sub-second", "40%", "99.99%"],
                "interesting_description": b3.get("narration", "Resilient sub-120ms edge architecture by Jaanucorp Solutions."),
            }

        base_frame_b64 = base64.b64encode(Path(hero_image_path).read_bytes()).decode("utf-8")

        formats = [
            ("portrait", 1080, 1350, "4:5"),
            ("square", 1080, 1080, "1:1"),
            ("landscape", 1200, 675, "16:9"),
        ]

        generated_images = {}
        for name, width, height, ar in formats:
            img_path = output_dir / f"daily_image_post_{name}_{timestamp_str}.jpg"
            print(f"[DynamicKineticEngine] Rendering {ar} ({width}x{height}) Option A image post: {img_path.name}...")
            html = self.build_contextual_cover_html(
                cover_direction=cover_direction,
                base_frame_b64=base_frame_b64,
                width=width,
                height=height,
                aspect_ratio=ar,
            )
            self.render_screenshot(html, img_path, width=width, height=height)
            generated_images[name] = img_path

        primary_image = generated_images["portrait"]

        # Render Slide 2 (Subject Details & Root Cause) and Slide 3 (Engineering Takeaway) at 1080x1350
        def _format_cards(beat_dict: Dict[str, Any], default_cards: List[Dict[str, str]]) -> List[Dict[str, str]]:
            raw_cards = beat_dict.get("cards") or []
            parsed: List[Dict[str, str]] = []
            for idx, item in enumerate(raw_cards[:3]):
                if isinstance(item, dict):
                    parsed.append({
                        "label": str(item.get("label") or item.get("title") or f"INSIGHT 0{idx + 1}"),
                        "value": str(item.get("value") or item.get("detail") or item.get("text") or ""),
                    })
                elif isinstance(item, str) and item.strip():
                    parsed.append({"label": f"KEY POINT 0{idx + 1}", "value": item.strip()})
            return [c for c in parsed if c.get("value")] or default_cards

        b2_headline = b2.get("headline", ["SYSTEM BOTTLENECK", "UNDER SCALE"])
        b2_headline_str = " ".join(b2_headline) if isinstance(b2_headline, list) else str(b2_headline)
        b2_statement = b2.get("narration") or b2.get("kicker") or cover_direction.get("interesting_description", "")
        b2_cards = _format_cards(
            b2,
            [
                {"label": "WHAT HAPPENED", "value": b2_statement or "Core infrastructure hit saturation under peak load."},
                {"label": "ARCHITECTURAL RISK", "value": "Synchronous bottlenecks cascade into elevated P99 tail latency."},
            ],
        )
        slide2_path = output_dir / f"daily_carousel_slide2_{timestamp_str}.jpg"
        print(f"[DynamicKineticEngine] Rendering Carousel Slide 2 (Details): {slide2_path.name}...")
        html_s2 = self.build_detail_slide_html(
            slide_num=2,
            total_slides=3,
            kicker=re.sub(r"^[🔴⚡🧠💳🔬🌐🏛️📱\s•]+", "", str(b2.get("category_tag", "WHAT THIS MEANS • ROOT CAUSE"))).strip(),
            headline=b2_headline_str,
            statement=b2_statement,
            cards=b2_cards,
            footer_cta="Swipe for the engineering takeaway →",
            base_frame_b64=base_frame_b64,
            width=1080,
            height=1350,
            accent="#38bdf8",
        )
        self.render_screenshot(html_s2, slide2_path, width=1080, height=1350)

        b3_headline = b3.get("headline", ["RESILIENT EDGE", "ARCHITECTURE"])
        b3_headline_str = " ".join(b3_headline) if isinstance(b3_headline, list) else str(b3_headline)
        b3_statement = b3.get("narration") or b3.get("kicker") or "Decouple critical paths with event-driven edge queues."
        b3_cards = _format_cards(
            b3,
            [
                {"label": "ENGINEERING FIX", "value": b3_statement},
                {"label": "OUTCOME", "value": "Sustained sub-120ms P99 latency under burst enterprise traffic."},
            ],
        )
        slide3_path = output_dir / f"daily_carousel_slide3_{timestamp_str}.jpg"
        print(f"[DynamicKineticEngine] Rendering Carousel Slide 3 (Takeaway): {slide3_path.name}...")
        html_s3 = self.build_detail_slide_html(
            slide_num=3,
            total_slides=3,
            kicker=re.sub(r"^[🔴⚡🧠💳🔬🌐🏛️📱\s•]+", "", str(b3.get("category_tag", "ENGINEERING TAKEAWAY • SOLUTION"))).strip(),
            headline=b3_headline_str,
            statement=b3_statement,
            cards=b3_cards,
            footer_cta="Save for your next architecture review",
            base_frame_b64=base_frame_b64,
            width=1080,
            height=1350,
            accent="#f59e0b",
        )
        self.render_screenshot(html_s3, slide3_path, width=1080, height=1350)

        carousel_slides = [primary_image, slide2_path, slide3_path]

        watcher_scorecard = None
        if watcher_agent:
            print("[DynamicKineticEngine] Running QA critique on Option A 4:5 portrait image...")
            try:
                headline_list = cover_direction.get("main_headline", [""])
                watcher_scorecard = watcher_agent.critique_cover_image(
                    cover_path=primary_image,
                    news_title=headline_list[0] if isinstance(headline_list, list) and headline_list else str(headline_list),
                    news_summary=cover_direction.get("hook_badge", ""),
                    cover_direction=cover_direction,
                )
                print(f"[DynamicKineticEngine] Image QA Verdict: {watcher_scorecard.get('verdict')} ({watcher_scorecard.get('overall_score')}/100)")
            except Exception as e:
                print(f"[DynamicKineticEngine] Watcher critique note: {e}")

        return {
            "images": generated_images,
            "carousel_slides": carousel_slides,
            "primary_image": primary_image,
            "scorecard": watcher_scorecard,
            "cover_direction": cover_direction,
        }

    def render_complete_synergy_reel(
        self,
        base_video_path: Path,
        story_package: Dict[str, Any],
        mixed_audio_path: Path,
        output_reel_path: Path
    ) -> Path:
        """
        Composites the 3-beat kinetic typography onto the continuous narrative video:
        - Beat 1: Incident / Crisis Hook typography (0 to 3.8s)
        - Beat 2: Architectural Bottleneck typography (3.8 to 7.8s)
        - Beat 3: Jaanucorp Engineered Solution typography (7.8 to 11.2s)
        - Merges broadcast mixed audio (human voiceover + ambient BGM)
        """
        temp_dir = self.output_dir / "temp_overlays"
        temp_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        b1 = story_package.get("beat1", {})
        b2 = story_package.get("beat2", {})
        b3 = story_package.get("beat3", {})

        html_b1 = self.build_kinetic_overlay_html(
            headline_lines=b1.get("headline", ["CRITICAL INCIDENT", "DETECTED"]),
            highlight_word=b1.get("highlight_word", "CRITICAL"),
            category_tag=b1.get("category_tag", "LIVE INCIDENT RADAR"),
            phase_index=0
        )
        f1 = self.render_transparent_frame(html_b1, temp_dir / f"ov_b1_{timestamp}.png")

        html_b2 = self.build_kinetic_overlay_html(
            headline_lines=b2.get("headline", ["ARCHITECTURAL FAILURE", "UNDER SCALE"]),
            highlight_word=b2.get("highlight_word", "FAILURE"),
            category_tag=b2.get("category_tag", "SYSTEM BOTTLENECK"),
            phase_index=1
        )
        f2 = self.render_transparent_frame(html_b2, temp_dir / f"ov_b2_{timestamp}.png")

        html_b3 = self.build_kinetic_overlay_html(
            headline_lines=b3.get("headline", ["JAANUCORP MULTI-GATEWAY", "ZERO DOWNTIME"]),
            highlight_word=b3.get("highlight_word", "ZERO"),
            category_tag=b3.get("category_tag", "JAANUCORP SOLUTIONS // RESILIENT SCALE"),
            phase_index=2
        )
        f3 = self.render_transparent_frame(html_b3, temp_dir / f"ov_b3_{timestamp}.png")

        t1_end = b1.get("duration", 3.8)
        t2_end = t1_end + b2.get("duration", 4.0)
        t3_end = t2_end + b3.get("duration", 3.7)

        filter_complex = (
            f"[0:v][1:v]overlay=0:0:enable='between(t,0,{t1_end})'[v1];"
            f"[v1][2:v]overlay=0:0:enable='between(t,{t1_end},{t2_end})'[v2];"
            f"[v2][3:v]overlay=0:0:enable='between(t,{t2_end},{t3_end})'[vout]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(base_video_path),
            "-i", str(f1),
            "-i", str(f2),
            "-i", str(f3),
            "-i", str(mixed_audio_path),
            "-filter_complex", filter_complex,
            "-map", "[vout]",
            "-map", "4:a",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "19",
            "-c:a", "aac", "-b:a", "192k",
            "-t", str(t3_end),
            str(output_reel_path)
        ]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not output_reel_path.exists():
            raise RuntimeError(f"FFmpeg composite failed: {res.stderr}")

        # Clean up temp frames
        for f in [f1, f2, f3]:
            if f.exists():
                try: f.unlink()
                except Exception: pass

        print(f"[DynamicKineticEngine] High-Synergy Narrative Reel Rendered: {output_reel_path.name} ({output_reel_path.stat().st_size:,} bytes)")
        return output_reel_path


dynamic_kinetic_video_engine = DynamicKineticVideoEngine()
