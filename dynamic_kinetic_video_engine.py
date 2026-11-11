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
import shutil
import subprocess
import textwrap
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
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

        # Style variants per archetype
        archetype_css = ""
        if archetype == "incident_investigation":
            dot_color = "#FF3B30" if phase_index < 2 else "#00E5FF"
            bar_color = "#FF8080" if phase_index < 2 else "#00E5FF"
            badge_text = category_tag if category_tag != "LIVE ARCHITECTURAL RADAR" else ("SYSTEM ALERT // INCIDENT RADAR" if phase_index < 2 else "ARCHITECTURE VERIFIED // RESILIENCE SHIELD")
            archetype_css = f"""
            .kinetic-phrase {{
                font-family: 'SF Pro Display', -apple-system, sans-serif;
                font-weight: 900;
                letter-spacing: -0.02em;
                text-transform: uppercase;
            }}
            .telemetry-bar {{
                display: flex;
                align-items: center;
                gap: 8px;
                font-family: monospace;
                font-size: 13px;
                color: {bar_color};
                letter-spacing: 0.1em;
                margin-bottom: 12px;
            }}
            .telemetry-dot {{
                width: 8px;
                height: 8px;
                background: {dot_color};
                border-radius: 50%;
                box-shadow: 0 0 12px {dot_color};
                animation: pulse 1s infinite;
            }}
            """
            tag_badge = f"""
            <div class="telemetry-bar">
                <span class="telemetry-dot"></span>
                <span>{badge_text}</span>
            </div>
            """
        elif archetype == "cinematic_editorial":
            archetype_css = """
            .kinetic-phrase {
                font-family: 'SF Pro Display', -apple-system, serif;
                font-weight: 800;
                letter-spacing: -0.01em;
            }
            """
            tag_badge = f"""
            <div class="category-pill">
                <span>{category_tag}</span>
            </div>
            """
        else:
            # Default kinetic subtitles
            archetype_css = """
            .kinetic-phrase {
                font-family: 'SF Pro Display', -apple-system, system-ui, sans-serif;
                font-weight: 900;
                letter-spacing: -0.03em;
            }
            """
            tag_badge = f"""
            <div class="category-pill">
                <span class="pill-dot">⚡</span>
                <span>{category_tag}</span>
            </div>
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

        /* Top Minimal Branding Pill - Floating with no background card */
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
            font-family: -apple-system, sans-serif;
            font-size: 13px;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: 0.15em;
            text-transform: uppercase;
            text-shadow: 0 2px 8px rgba(0,0,0,0.8);
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .brand-dot {{
            width: 8px;
            height: 8px;
            background: #FFD700;
            border-radius: 50%;
            box-shadow: 0 0 10px #FFD700;
        }}

        .category-pill {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(11, 25, 44, 0.75);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(0, 229, 255, 0.4);
            padding: 6px 14px;
            border-radius: 9999px;
            font-family: -apple-system, sans-serif;
            font-size: 12px;
            font-weight: 700;
            color: #00E5FF;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 14px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.5);
        }}

        .pill-dot {{
            font-size: 11px;
            color: #FFD700;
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

    def prepare_continuous_video_loop(
        self,
        input_clip: Path,
        target_duration: float = 11.0,
        width: int = 720,
        height: int = 1280
    ) -> Path:
        """
        Extends the AI video clip into a continuous, seamless, full-bleed 9:16 vertical motion video.
        Uses forward-reverse (ping-pong) looping to guarantee ZERO jump cuts.
        """
        output_loop = self.output_dir / f"continuous_loop_{input_clip.stem}.mp4"

        # Ping-pong loop: forward + reverse seamlessly joined and looped
        # This creates infinite smooth continuous camera motion with zero jump cuts
        filter_str = (
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,split=2[v0a][v0b];"
            f"[v0b]reverse[v1];"
            f"[v0a][v1]concat=n=2:v=1:a=0[pingpong];"
            f"[pingpong]loop=loop=4:size=150:start=0,trim=duration={target_duration},setpts=PTS-STARTPTS[outv]"
        )

        cmd = [
            self.ffmpeg_exe,
            "-y",
            "-i", str(input_clip),
            "-filter_complex", filter_str,
            "-map", "[outv]",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            str(output_loop)
        ]

        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0 or not output_loop.exists():
            print(f"[DynamicKineticEngine] Pingpong loop warning: {res.stderr}. Using simple loop fallback.")
            # Fallback simple loop
            simple_filter = (
                f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height},setsar=1,loop=loop=6:size=60:start=0,trim=duration={target_duration},setpts=PTS-STARTPTS[outv]"
            )
            subprocess.run([
                self.ffmpeg_exe, "-y", "-i", str(input_clip),
                "-filter_complex", simple_filter, "-map", "[outv]",
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                str(output_loop)
            ], check=True)

        return output_loop

    def prepare_multi_shot_video_base(
        self,
        shot_threat: Path,
        shot_resolution: Path,
        target_duration: float = 11.0,
        transition_offset: float = 4.5,
        transition_duration: float = 0.5,
        width: int = 720,
        height: int = 1280
    ) -> Path:
        """
        Combines Shot 1 (The Threat / Overload) and Shot 2 (The Hardened Architecture)
        with a cinematic cross-dissolve transition at the narrative turning point.
        """
        output_base = self.output_dir / f"multi_shot_base_{shot_threat.stem}_{shot_resolution.stem}.mp4"
        shot1_dur = transition_offset + transition_duration
        shot2_dur = target_duration - transition_offset + transition_duration

        filter_str = (
            f"[0:v]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,"
            f"loop=loop=4:size=60:start=0,trim=duration={shot1_dur},setpts=PTS-STARTPTS[s1];"
            f"[1:v]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1,"
            f"loop=loop=5:size=60:start=0,trim=duration={shot2_dur},setpts=PTS-STARTPTS[s2];"
            f"[s1][s2]xfade=transition=fade:duration={transition_duration}:offset={transition_offset}[outv]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(shot_threat),
            "-i", str(shot_resolution),
            "-filter_complex", filter_str,
            "-map", "[outv]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-t", str(target_duration),
            str(output_base)
        ]
        subprocess.run(cmd, check=True)
        return output_base

    def build_autonomous_contextual_overlay_html(
        self,
        editorial_badge: str,
        headline_lines: List[str],
        terminal_data: Optional[Dict[str, Any]] = None,
        is_threat: bool = True
    ) -> str:
        """
        Renders pure transparent HTML/CSS with:
        1. Contextual breaking badge (e.g. RBI REGULATORY MANDATE • MUMBAI)
        2. High-impact kinetic headline
        3. Live floating dark-glass Terminal HUD with concrete operational telemetry
        """
        badge_border = "rgba(239, 68, 68, 0.7)" if is_threat else "rgba(0, 229, 255, 0.7)"
        badge_bg = "rgba(220, 38, 38, 0.25)" if is_threat else "rgba(0, 229, 255, 0.2)"
        badge_color = "#FF6B6B" if is_threat else "#00E5FF"
        dot_color = "#EF4444" if is_threat else "#00E5FF"

        # Format headline
        formatted_lines = []
        for line in headline_lines:
            words = line.split(" ")
            line_parts = []
            for w in words:
                clean_w = w.strip(".,;:!?\"\'")
                if any(k in clean_w.lower() for k in ["rbi", "audit", "security", "zero-downtime", "concurrency", "latency", "ai", "edge"]):
                    line_parts.append(f'<span class="accent-cyan">{w}</span>')
                elif any(k in clean_w.lower() for k in ["collapse", "stuffing", "attacks", "crash", "immediate"]):
                    line_parts.append(f'<span class="accent-gold">{w}</span>')
                else:
                    line_parts.append(f'<span class="word">{w}</span>')
            formatted_lines.append(" ".join(line_parts))
        headline_html = "<br/>".join(formatted_lines)

        # Build Terminal HUD HTML if present
        terminal_html = ""
        if terminal_data:
            hud_header = terminal_data.get("header", "GATEWAY TELEMETRY // INCIDENT RADAR")
            hud_badge = terminal_data.get("badge", "⚠️ ACTIVE")
            hud_badge_color = terminal_data.get("badge_color", "#FF4D4D")
            hud_border_left = "#EF4444" if is_threat else "#00E5FF"
            hud_box_shadow = "rgba(239, 68, 68, 0.1)" if is_threat else "rgba(0, 229, 255, 0.15)"

            log_rows = []
            for label, val, color in terminal_data.get("lines", []):
                log_rows.append(f"""
                <div class="log-line">
                    <span class="log-label">&gt; {label}</span>
                    <span class="log-val" style="color: {color};">{val}</span>
                </div>
                """)
            logs_html = "".join(log_rows)

            terminal_html = f"""
            <div class="terminal-hud" style="border-left: 4px solid {hud_border_left}; box-shadow: 0 12px 35px rgba(0,0,0,0.7), inset 0 0 20px {hud_box_shadow};">
                <div class="terminal-header">
                    <span>{hud_header}</span>
                    <span style="color: {hud_badge_color}; font-weight: 800;">{hud_badge}</span>
                </div>
                {logs_html}
            </div>
            """

        font_size = "40px" if len(headline_lines) >= 3 else "46px"

        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    width: 720px;
    height: 1280px;
    background: transparent !important;
    color: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 60px 48px;
    overflow: hidden;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-tag {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    text-shadow: 0 2px 10px rgba(0,0,0,0.9);
  }}
  .brand-dot {{
    width: 8px;
    height: 8px;
    background: #FFD700;
    border-radius: 50%;
    box-shadow: 0 0 10px #FFD700;
  }}

  .radar-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: {badge_bg};
    border: 1px solid {badge_border};
    backdrop-filter: blur(16px);
    padding: 6px 16px;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.12em;
    color: {badge_color};
    text-transform: uppercase;
    box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    margin-bottom: 20px;
  }}
  .pulse-dot {{
    width: 8px;
    height: 8px;
    background: {dot_color};
    border-radius: 50%;
    box-shadow: 0 0 12px {dot_color};
  }}

  .headline-container {{
    margin-bottom: 24px;
  }}
  .headline {{
    font-size: {font_size};
    font-weight: 900;
    line-height: 1.15;
    letter-spacing: -0.02em;
    text-transform: uppercase;
    text-shadow: 0 4px 25px rgba(0,0,0,0.95), 0 2px 8px rgba(0,0,0,0.8);
  }}
  .accent-cyan {{
    color: #00E5FF;
    text-shadow: 0 0 25px rgba(0,229,255,0.6);
  }}
  .accent-gold {{
    color: #FFD700;
    text-shadow: 0 0 25px rgba(255,215,0,0.6);
  }}

  .terminal-hud {{
    background: rgba(10, 15, 28, 0.84);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 14px;
    padding: 18px 22px;
    backdrop-filter: blur(20px);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 14px;
    line-height: 1.55;
  }}
  .terminal-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    padding-bottom: 8px;
    margin-bottom: 10px;
    font-size: 11px;
    letter-spacing: 0.1em;
    color: #94A3B8;
    text-transform: uppercase;
  }}
  .log-line {{
    display: flex;
    justify-content: space-between;
    margin-bottom: 4px;
  }}
  .log-label {{
    color: #94A3B8;
  }}
  .log-val {{
    font-weight: 700;
  }}

  .bottom-bar {{
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    font-family: monospace;
    letter-spacing: 0.15em;
    color: rgba(255,255,255,0.6);
    text-transform: uppercase;
    text-shadow: 0 2px 8px rgba(0,0,0,0.8);
  }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-tag">
      <span class="brand-dot"></span>
      <span>JAANUCORP • HIGH-CONCURRENCY ENGINEERING</span>
    </div>
  </div>

  <div class="main-content">
    <div class="radar-pill">
      <span class="pulse-dot"></span>
      <span>{editorial_badge}</span>
    </div>

    <div class="headline-container">
      <h1 class="headline">{headline_html}</h1>
    </div>

    {terminal_html}
  </div>

  <div class="bottom-bar">
    <span>JAANUCORP.COM // FINTECH ARCHITECTURE</span>
    <span>CONFIDENTIAL</span>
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
        Assembles the complete Autonomous Contextual Video Reel:
        - Shot 1 (0.0s - 4.5s): Physical threat / crisis video + Threat Terminal HUD
        - Transition (4.5s - 5.0s): Seamless film cross-dissolve
        - Shot 2 (5.0s - 11.0s): Hardened resolution video + Verified Compliance HUD
        - Stereo AAC Audio overlay.
        """
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[DynamicKineticEngine] Building Autonomous Contextual Reel ({story_package.get('domain')})...")

        # Step 1: Prepare multi-shot continuous video base
        base_video = self.prepare_multi_shot_video_base(
            shot_threat=shot_threat,
            shot_resolution=shot_resolution,
            target_duration=duration,
            transition_offset=4.5,
            transition_duration=0.5,
            width=720,
            height=1280
        )

        # Step 2: Define 4 synchronized phases
        phases = [
            {
                "badge": story_package.get("editorial_badge_phase1", "BREAKING RADAR"),
                "lines": story_package.get("phase1_headline", ["High-Concurrency Alert"]),
                "terminal": story_package.get("terminal_threat"),
                "is_threat": True,
                "start": 0.0,
                "end": 2.7
            },
            {
                "badge": story_package.get("editorial_badge_phase2", "MANDATE // REGULATION"),
                "lines": story_package.get("phase2_headline", ["Legacy Gateways Collapse"]),
                "terminal": story_package.get("terminal_threat"),
                "is_threat": True,
                "start": 2.8,
                "end": 4.6
            },
            {
                "badge": story_package.get("editorial_badge_phase3", "ARCHITECTURE VERIFIED"),
                "lines": story_package.get("phase3_headline", ["Sub-120ms Edge Concurrency"]),
                "terminal": story_package.get("terminal_resolution"),
                "is_threat": False,
                "start": 5.0,
                "end": 8.0
            },
            {
                "badge": story_package.get("editorial_badge_phase4", "ENTERPRISE SCALE"),
                "lines": story_package.get("phase4_headline", ["Scale Without The Crash"]),
                "terminal": story_package.get("terminal_resolution"),
                "is_threat": False,
                "start": 8.1,
                "end": 11.0
            },
        ]

        # Step 3: Render transparent overlays
        overlay_pngs = []
        for idx, p in enumerate(phases):
            html = self.build_autonomous_contextual_overlay_html(
                editorial_badge=p["badge"],
                headline_lines=p["lines"],
                terminal_data=p["terminal"],
                is_threat=p["is_threat"]
            )
            out_png = self.output_dir / f"auton_overlay_p{idx}_{output_video_path.stem}.png"
            self.render_transparent_frame(html, out_png)
            overlay_pngs.append((out_png, p["start"], p["end"]))

        # Step 4: Composite onto base video with FFmpeg
        filter_inputs = "[0:v]"
        filter_chains = []

        for i, (png_path, t_start, t_end) in enumerate(overlay_pngs):
            input_idx = i + 1
            out_label = f"v{i+1}" if i < len(overlay_pngs) - 1 else "video_out"
            t_fade_in = t_start
            t_fade_out = max(t_start + 0.3, t_end - 0.25)

            # Phase 0 (first frame) must have full opacity at t=0.0s so frame 0 and autoplay-disabled apps show the full catchy cover immediately
            if i == 0:
                fade_in_str = ""
            else:
                fade_in_str = f"fade=t=in:st={t_fade_in}:d=0.25:alpha=1,"

            chain = (
                f"[{input_idx}:v]format=rgba,{fade_in_str}"
                f"fade=t=out:st={t_fade_out}:d=0.25:alpha=1[ol{i}];"
                f"{filter_inputs}[ol{i}]overlay=0:0:enable='between(t,{t_start},{t_end})'[{out_label}]"
            )
            filter_chains.append(chain)
            filter_inputs = f"[{out_label}]"

        full_filter_complex = ";".join(filter_chains)

        cmd = [self.ffmpeg_exe, "-y", "-i", str(base_video)]
        for png_path, _, _ in overlay_pngs:
            cmd.extend(["-loop", "1", "-t", str(duration), "-i", str(png_path)])

        has_audio = AUDIO_PATH.exists()
        if has_audio:
            cmd.extend(["-i", str(AUDIO_PATH)])

        cmd.extend([
            "-filter_complex", full_filter_complex,
            "-map", "[video_out]",
        ])

        if has_audio:
            cmd.extend([
                "-map", f"{len(overlay_pngs) + 1}:a",
                "-af", f"afade=t=out:st={duration - 1.0}:d=1.0,volume=0.9",
                "-c:a", "aac",
                "-b:a", "192k",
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
        print(f"[DynamicKineticEngine] Synthesized base kinetic reel: {output_video_path} ({output_video_path.stat().st_size} bytes)")

        # Step 5: Bake Visual Hero Poster directly into Frame 0 (t=0.0s - 1.8s)
        # Ensures that whether video is paused at 0:00 or autoplay is disabled,
        # the user sees the striking contextual picture-first poster immediately!
        try:
            cover_res = self.generate_catchy_video_covers(
                output_dir=self.output_dir,
                base_video_path=output_video_path,
                story_package=story_package,
            )
            vertical_poster = cover_res.get("primary_cover")
            if vertical_poster and vertical_poster.exists():
                print(f"[DynamicKineticEngine] Baking Visual Hero Poster into Frame 0 (0.0s - 1.8s) of {output_video_path.name}...")
                temp_baked = self.output_dir / f"baked_{output_video_path.name}"
                filter_bake = (
                    f"[1:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,"
                    f"fade=t=out:st=1.5:d=0.3:alpha=1[poster];"
                    f"[0:v][poster]overlay=0:0:enable='between(t,0,1.8)'[v]"
                )
                cmd_bake = [
                    self.ffmpeg_exe, "-y",
                    "-i", str(output_video_path),
                    "-loop", "1", "-t", "1.8", "-i", str(vertical_poster),
                    "-filter_complex", filter_bake,
                    "-map", "[v]",
                ]
                if has_audio:
                    cmd_bake.extend(["-map", "0:a", "-c:a", "copy"])
                cmd_bake.extend([
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart",
                    str(temp_baked)
                ])
                res_bake = subprocess.run(cmd_bake, capture_output=True, text=True)
                if res_bake.returncode == 0 and temp_baked.exists() and temp_baked.stat().st_size > 1000:
                    import shutil
                    shutil.move(str(temp_baked), str(output_video_path))
                    print(f"[DynamicKineticEngine] Successfully baked Visual Hero Poster into Frame 0: {output_video_path} ({output_video_path.stat().st_size} bytes)")
        except Exception as e:
            print(f"[DynamicKineticEngine] Warning: Poster baking error: {e}")

        return output_video_path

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

        # Step 2: Define 4 synchronized narrative beats
        phase1_lines = split_words_clean(hook_headline, max_chars_per_line=24)
        clean_news = news_title[:50].rsplit(" ", 1)[0] if len(news_title) > 50 else news_title
        phase2_lines = [
            f"Mandate: {clean_news}...",
            "Legacy gateways collapse under traffic surges."
        ]
        phase3_lines = [
            features_list[1] if len(features_list) > 1 else "Sub-120ms Edge Concurrency",
            features_list[2] if len(features_list) > 2 else "Zero-Downtime Resilience Gate"
        ]
        phase4_lines = [
            "Scale Without The Crash.",
            "Hardened Architecture by Jaanucorp."
        ]

        phases = [
            {"lines": phase1_lines, "start": 0.0, "end": 2.5, "highlight": "security", "tag": "SYSTEM ALERT // INCIDENT RADAR"},
            {"lines": phase2_lines, "start": 2.6, "end": 4.5, "highlight": "collapse", "tag": "MANDATE // RBI DIRECTIVE"},
            {"lines": phase3_lines, "start": 5.0, "end": 8.0, "highlight": "zero-downtime", "tag": "ARCHITECTURE VERIFIED // RESILIENCE SHIELD"},
            {"lines": phase4_lines, "start": 8.1, "end": 11.0, "highlight": "jaanucorp", "tag": "ENTERPRISE SCALE // JAANUCORP"},
        ]

        # Step 3: Render transparent overlays
        overlay_pngs = []
        for idx, p in enumerate(phases):
            html = self.build_kinetic_overlay_html(
                headline_lines=p["lines"],
                highlight_word=p["highlight"],
                category_tag=p["tag"],
                archetype=archetype,
                phase_index=idx
            )
            out_png = self.output_dir / f"multi_overlay_p{idx}_{output_video_path.stem}.png"
            self.render_transparent_frame(html, out_png)
            overlay_pngs.append((out_png, p["start"], p["end"]))

        # Step 4: Composite onto base video
        filter_inputs = "[0:v]"
        filter_chains = []

        for i, (png_path, t_start, t_end) in enumerate(overlay_pngs):
            input_idx = i + 1
            out_label = f"v{i+1}" if i < len(overlay_pngs) - 1 else "video_out"
            t_fade_in = t_start
            t_fade_out = max(t_start + 0.3, t_end - 0.25)

            chain = (
                f"[{input_idx}:v]format=rgba,fade=t=in:st={t_fade_in}:d=0.25:alpha=1,"
                f"fade=t=out:st={t_fade_out}:d=0.25:alpha=1[ol{i}];"
                f"{filter_inputs}[ol{i}]overlay=0:0:enable='between(t,{t_start},{t_end})'[{out_label}]"
            )
            filter_chains.append(chain)
            filter_inputs = f"[{out_label}]"

        full_filter_complex = ";".join(filter_chains)

        cmd = [self.ffmpeg_exe, "-y", "-i", str(base_video)]
        for png_path, _, _ in overlay_pngs:
            cmd.extend(["-loop", "1", "-t", str(duration), "-i", str(png_path)])

        has_audio = AUDIO_PATH.exists()
        if has_audio:
            cmd.extend(["-i", str(AUDIO_PATH)])

        cmd.extend([
            "-filter_complex", full_filter_complex,
            "-map", "[video_out]",
        ])

        if has_audio:
            cmd.extend([
                "-map", f"{len(overlay_pngs) + 1}:a",
                "-af", f"afade=t=out:st={duration - 1.0}:d=1.0,volume=0.9",
                "-c:a", "aac",
                "-b:a", "192k",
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
        duration: float = 11.0,
    ) -> Path:
        """
        Composites an authentic, full-bleed kinetic video reel:
        1. Full-screen 9:16 continuous AI video playing continuously (NO SLIDES).
        2. Renders 3-4 timed floating kinetic typography bursts (0.0-2.8s, 2.8-5.8s, 5.8-8.8s, 8.8-11.0s).
        3. Fades kinetic text smoothly in and out without ANY cards or slide containers.
        4. Overlays stereo audio with high-impact volume.
        """
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[DynamicKineticEngine] Building Full-Bleed Kinetic Reel ({archetype})...")
        print(f"[DynamicKineticEngine] ZERO SLIDES. 100% Continuous AI Cinema.")

        # Step 1: Prepare the continuous full-bleed video base (720x1280)
        base_video = self.prepare_continuous_video_loop(
            input_clip=ai_clip_path,
            target_duration=duration,
            width=720,
            height=1280
        )
        print(f"[DynamicKineticEngine] Continuous full-bleed video loop prepared: {base_video.name}")

        # Step 2: Define 4 kinetic textual beats (Timed word bursts with clean wrapping)
        # Phase 1 (0.0s - 2.8s): The Hook Punch
        phase1_lines = split_words_clean(hook_headline, max_chars_per_line=24)

        # Phase 2 (2.8s - 5.8s): The Tension / Problem Reality
        clean_news = news_title[:55].rsplit(" ", 1)[0] if len(news_title) > 55 else news_title
        phase2_lines = [
            f"Mandate: {clean_news}...",
            "Legacy gateways collapse under traffic surges."
        ]

        # Phase 3 (5.8s - 8.8s): The Technical Resolution
        phase3_lines = [
            features_list[1] if len(features_list) > 1 else "Sub-120ms Edge Concurrency",
            features_list[2] if len(features_list) > 2 else "Zero-Downtime Resilience Gate"
        ]

        # Phase 4 (8.8s - 11.0s): The Brand Resolution Callout
        phase4_lines = [
            "Scale Without The Crash.",
            "Hardened Architecture by Jaanucorp."
        ]

        phases = [
            {"lines": phase1_lines, "start": 0.0, "end": 2.7, "highlight": "security"},
            {"lines": phase2_lines, "start": 2.8, "end": 5.7, "highlight": "collapse"},
            {"lines": phase3_lines, "start": 5.8, "end": 8.7, "highlight": "zero-downtime"},
            {"lines": phase4_lines, "start": 8.8, "end": 11.0, "highlight": "jaanucorp"},
        ]

        # Step 3: Render transparent PNG overlays for each phase
        overlay_pngs = []
        for idx, p in enumerate(phases):
            html = self.build_kinetic_overlay_html(
                headline_lines=p["lines"],
                highlight_word=p["highlight"],
                archetype=archetype,
                phase_index=idx
            )
            out_png = self.output_dir / f"kinetic_overlay_p{idx}_{output_video_path.stem}.png"
            self.render_transparent_frame(html, out_png)
            overlay_pngs.append((out_png, p["start"], p["end"]))

        print(f"[DynamicKineticEngine] Rendered {len(overlay_pngs)} transparent kinetic typography overlays.")

        # Step 4: Composite overlays onto the continuous video with FFmpeg
        # Filter complex applies smooth cross-dissolve to floating text
        filter_inputs = "[0:v]"
        filter_chains = []

        for i, (png_path, t_start, t_end) in enumerate(overlay_pngs):
            input_idx = i + 1
            out_label = f"v{i+1}" if i < len(overlay_pngs) - 1 else "video_out"
            t_fade_in = t_start
            t_fade_out = max(t_start + 0.3, t_end - 0.25)

            # Overlay with alpha fade in / fade out
            chain = (
                f"[{input_idx}:v]format=rgba,fade=t=in:st={t_fade_in}:d=0.25:alpha=1,"
                f"fade=t=out:st={t_fade_out}:d=0.25:alpha=1[ol{i}];"
                f"{filter_inputs}[ol{i}]overlay=0:0:enable='between(t,{t_start},{t_end})'[{out_label}]"
            )
            filter_chains.append(chain)
            filter_inputs = f"[{out_label}]"

        full_filter_complex = ";".join(filter_chains)

        # Build FFmpeg command with looped image streams
        cmd = [self.ffmpeg_exe, "-y", "-i", str(base_video)]
        for png_path, _, _ in overlay_pngs:
            cmd.extend(["-loop", "1", "-t", str(duration), "-i", str(png_path)])

        has_audio = AUDIO_PATH.exists()
        if has_audio:
            cmd.extend(["-i", str(AUDIO_PATH)])

        cmd.extend([
            "-filter_complex", full_filter_complex,
            "-map", "[video_out]",
        ])

        if has_audio:
            cmd.extend([
                "-map", f"{len(overlay_pngs) + 1}:a",
                "-af", f"afade=t=out:st={duration - 1.0}:d=1.0,volume=0.9",
                "-c:a", "aac",
                "-b:a", "192k",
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
        print(f"[DynamicKineticEngine] Successfully generated Full-Bleed Kinetic Reel: {output_video_path} ({output_video_path.stat().st_size} bytes)")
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
        Builds a separate, high-impact standalone picture-first poster:
        1. Striking visual hero artwork (unblurred, clear composition depicting the crisis context)
        2. Top scrim: Editorial badge pill + bold headline with yellow/cyan highlights
        3. Bottom scrim: Stat chips + prominent glowing CTA button
        """
        hook_badge = cover_direction.get("hook_badge", "🔴 BREAKING // TECH RADAR")
        headline_lines = cover_direction.get("main_headline", ["High-Concurrency Alert"])
        highlight_words = [w.lower() for w in cover_direction.get("highlight_words", ["collapse", "120,000", "rbi", "gateways", "surge", "3nm", "fab"])]
        play_cta = cover_direction.get("play_cta", "WATCH 11s ARCHITECTURAL BREAKDOWN")

        formatted_lines = []
        for line in headline_lines:
            words = line.split(" ")
            line_parts = []
            for w in words:
                clean_w = w.strip(".,;:!?\"'")
                if any(k in clean_w.lower() for k in ["rbi", "audit", "security", "zero-downtime", "concurrency", "latency", "resilience", "3nm", "nvidia", "tata", "fab", "upi"]):
                    line_parts.append(f'<span style="color:#00f2fe; text-shadow: 0 0 20px rgba(0,242,254,0.6);">{w}</span>')
                elif any(k in clean_w.lower() for k in highlight_words or ["collapse", "stuffing", "attacks", "crash", "immediate", "surge", "crisis"]):
                    line_parts.append(f'<span style="color:#facc15; text-shadow: 0 0 25px rgba(250,204,21,0.5);">{w}</span>')
                else:
                    line_parts.append(f'{w}')
            formatted_lines.append(" ".join(line_parts))
        headline_html = "<br/>".join(formatted_lines)

        telemetry_items = cover_direction.get("telemetry_summary") or [
            ("⚡", "120K REQ/S SURGE"),
            ("🛡️", "SUB-120MS EDGE"),
            ("✓", "ZERO DOWNTIME"),
        ]
        chips_html = ""
        for item in telemetry_items[:3]:
            if isinstance(item, (tuple, list)):
                label = f"{item[0]} {item[1]}" if len(item) == 2 else str(item[0])
            else:
                label = str(item)
            chips_html += f'<div class="stat-chip">{label}</div>\n'

        if aspect_ratio == "1:1":
            top_padding = "36px 32px 24px"
            bottom_padding = "24px 32px 36px"
            headline_font_size = "34px"
            cta_font_size = "14px"
        elif aspect_ratio == "16:9":
            top_padding = "28px 44px 20px"
            bottom_padding = "20px 44px 28px"
            headline_font_size = "32px"
            cta_font_size = "13px"
        else:
            top_padding = "44px 36px 30px"
            bottom_padding = "30px 36px 44px"
            headline_font_size = "32px"
            cta_font_size = "15px"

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
    background-position: center 25%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-scrim {{
    padding: {top_padding};
    background: linear-gradient(180deg, rgba(3, 7, 18, 0.94) 0%, rgba(3, 7, 18, 0.72) 55%, rgba(3, 7, 18, 0) 100%);
  }}
  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(220, 38, 38, 0.35);
    border: 1px solid rgba(239, 68, 68, 0.75);
    padding: 6px 14px;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 800;
    color: #fecaca;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    backdrop-filter: blur(8px);
    margin-bottom: 12px;
  }}
  .badge-dot {{
    width: 8px;
    height: 8px;
    background: #ef4444;
    border-radius: 50%;
    box-shadow: 0 0 10px #ef4444;
  }}
  .headline {{
    font-size: {headline_font_size};
    font-weight: 900;
    line-height: 1.15;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: -0.02em;
    text-shadow: 0 2px 14px rgba(0,0,0,0.95);
  }}
  .bottom-scrim {{
    padding: {bottom_padding};
    background: linear-gradient(0deg, rgba(3, 7, 18, 0.96) 0%, rgba(3, 7, 18, 0.75) 60%, rgba(3, 7, 18, 0) 100%);
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .stat-row {{
    display: flex;
    gap: 10px;
  }}
  .stat-chip {{
    flex: 1;
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 10px;
    padding: 9px 8px;
    text-align: center;
    font-size: 12px;
    font-weight: 700;
    color: #e2e8f0;
    backdrop-filter: blur(10px);
  }}
  .play-cta {{
    width: 100%;
    background: linear-gradient(90deg, #00f2fe 0%, #4facfe 100%);
    border-radius: 12px;
    padding: 15px 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    font-size: {cta_font_size};
    font-weight: 800;
    color: #031126;
    letter-spacing: 0.04em;
    box-shadow: 0 4px 25px rgba(0, 242, 254, 0.45);
    text-transform: uppercase;
  }}
  .play-icon {{
    width: 18px;
    height: 18px;
    fill: #031126;
  }}
</style>
</head>
<body>
<div class="container">
  <div class="top-scrim">
    <div class="badge"><div class="badge-dot"></div>{hook_badge}</div>
    <div class="headline">{headline_html}</div>
  </div>
  <div class="bottom-scrim">
    <div class="stat-row">
      {chips_html}
    </div>
    <div class="play-cta">
      <svg class="play-icon" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
      {play_cta}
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


dynamic_kinetic_video_engine = DynamicKineticVideoEngine()
