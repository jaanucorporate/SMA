"""
Agency-Grade Commercial Video Reel Generator for Jaanucorp Solutions.
Faithfully reproduces the modern 9:16 vertical motion reel aesthetic of the user reference:
- Royal Blue deep gradient background with glowing geometric hexagons & particles
- 3D perspective floating device (iPad / Laptop) showcasing real web architectures
- Bold kinetic punchy typography in top third
- High-conversion sequence: Hook -> Value Proposition -> Competitor Differentiator -> Call To Action
- Pristine H.264 (yuv420p) + Stereo AAC audio track extracted from reference standard
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List
import shutil
import imageio_ffmpeg

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def get_browser_executable() -> str:
    """Finds available Chromium-based browser across Windows, Linux, and macOS."""
    env_browser = os.getenv("CHROME_PATH") or os.getenv("BROWSER_PATH")
    if env_browser and os.path.exists(env_browser):
        return env_browser

    # Check system PATH (standard on Linux / GitHub Actions runner)
    for name in ["google-chrome-stable", "google-chrome", "chromium", "chromium-browser", "msedge", "edge"]:
        path = shutil.which(name)
        if path:
            return path

    # Common Windows install locations
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c

    return "google-chrome"


AUDIO_PATH = Path("assets/user_ref_audio.mp3")


class AgencyVideoGenerator:
    def __init__(self, output_dir: Optional[Path] = None):
        self.edge_path = get_browser_executable()
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        self.output_dir = output_dir or Path("output")
        self.media_dir = Path("media")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.media_dir.mkdir(parents=True, exist_ok=True)

    def render_html_to_frame(self, html_content: str, output_path: Path, width: int = 720, height: int = 1280) -> str:
        temp_html = self.output_dir / f"temp_frame_{output_path.stem}.html"
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(html_content)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        abs_html_uri = temp_html.resolve().as_uri()
        abs_out_str = str(output_path.resolve())

        cmd = [
            self.edge_path,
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

        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
        if result.returncode != 0:
            raise RuntimeError(f"Edge headless frame render failed: {result.stderr}")
        return abs_out_str

    def _get_scene_html(
        self,
        scene_type: str,
        headline: str,
        sub_badge: Optional[str] = None,
        bullet_points: Optional[List[str]] = None,
        width: int = 720,
        height: int = 1280
    ) -> str:
        """Returns HTML for each scene matching the reference video styling."""
        
        # Bullets / checklist HTML if applicable
        bullets_html = ""
        if bullet_points:
            bullets_html = '<div class="bullets-box">'
            for b in bullet_points:
                bullets_html += f'<div class="bullet-item"><span class="check-icon">✓</span> <span>{b}</span></div>'
            bullets_html += '</div>'

        # Sub badge pill
        badge_html = f'<div class="pill-badge">{sub_badge}</div>' if sub_badge else ""

        # Content slot based on scene_type
        if scene_type == "hook":
            visual_slot = """
            <div class="device-stage">
                <div class="tablet-3d">
                    <div class="tablet-bezel">
                        <div class="tablet-screen">
                            <div class="mockup-nav">
                                <div class="brand-monogram">CJ</div>
                                <span class="brand-name">Jaanucorp</span>
                                <div class="nav-links">
                                    <span>Services</span>
                                    <span>Audits</span>
                                    <span>Case Studies</span>
                                </div>
                            </div>
                            <div class="mockup-hero">
                                <div class="mockup-badge">HIGH-PERFORMANCE ARCHITECTURE</div>
                                <div class="mockup-title">Turn Digital Traffic Into Enterprise Revenue</div>
                                <div class="mockup-subtitle">Engineered for Indian scale. Sub-120ms response time.</div>
                                <div class="mockup-cta">EXPLORE PLATFORM ➔</div>
                            </div>
                            <div class="mockup-cards">
                                <div class="m-card">
                                    <div class="m-card-val">99.99%</div>
                                    <div class="m-card-lbl">Uptime SLA</div>
                                </div>
                                <div class="m-card">
                                    <div class="m-card-val">&lt;85ms</div>
                                    <div class="m-card-lbl">Edge Latency</div>
                                </div>
                                <div class="m-card">
                                    <div class="m-card-val">Zero</div>
                                    <div class="m-card-lbl">Cart Drops</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """
        elif scene_type == "features":
            visual_slot = f"""
            <div class="features-stage">
                <div class="features-device">
                    <div class="tablet-bezel" style="width: 580px; height: 420px;">
                        <div class="tablet-screen" style="padding: 24px;">
                            <div class="features-head">
                                <span style="font-weight: 800; color: #60a5fa; letter-spacing: 1px;">METRICS THAT CONVERT</span>
                                <span style="color: #22c55e; font-weight: 700;">● VERIFIED</span>
                            </div>
                            <div class="stat-grid">
                                <div class="stat-box">
                                    <div class="stat-big">0.8s</div>
                                    <div class="stat-desc">Mobile Page Load</div>
                                </div>
                                <div class="stat-box">
                                    <div class="stat-big">+340%</div>
                                    <div class="stat-desc">Organic Inbound Leads</div>
                                </div>
                            </div>
                            {bullets_html}
                        </div>
                    </div>
                </div>
            </div>
            """
        elif scene_type == "differentiator":
            visual_slot = f"""
            <div class="diff-stage">
                <div class="comparison-card">
                    <div class="comp-col left-col">
                        <div class="comp-header fail-head">Ordinary Website</div>
                        <ul class="comp-list">
                            <li>✕ 4.2s slow page load</li>
                            <li>✕ Cluttered mobile layout</li>
                            <li>✕ Missing SEO meta hierarchy</li>
                            <li>✕ 82% visitor bounce rate</li>
                        </ul>
                    </div>
                    <div class="comp-col right-col">
                        <div class="comp-header pass-head">Jaanucorp Engine</div>
                        <ul class="comp-list">
                            <li>✓ Sub-120ms edge caching</li>
                            <li>✓ Frictionless 1-tap checkout</li>
                            <li>✓ Full schema & technical SEO</li>
                            <li>✓ Built-in conversion tracking</li>
                        </ul>
                    </div>
                </div>
                {badge_html}
            </div>
            """
        else: # CTA outro scene
            visual_slot = f"""
            <div class="cta-stage">
                <div class="logo-circle">
                    <svg viewBox="0 0 60 60" width="46" height="46" fill="none">
                        <polygon points="30,3 56,18 56,42 30,57 4,42 4,18" stroke="#facc15" stroke-width="3.5" fill="#0f172a"/>
                        <path d="M 21 21 L 39 21 M 30 21 L 30 39 M 23 39 L 30 39" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round"/>
                    </svg>
                </div>
                <div class="brand-title-big">Jaanucorp</div>
                <div class="brand-sub-big">Corporate Solutions</div>

                {badge_html}

                <div class="contact-pill-box">
                    <div class="c-pill">
                        <span class="c-icon">📞</span>
                        <span class="c-val">+91 82201 17590</span>
                    </div>
                    <div class="c-pill">
                        <span class="c-icon">🌐</span>
                        <span class="c-val">www.jaanucorp.com</span>
                    </div>
                </div>
            </div>
            """

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,500;0,700;0,800;0,900;1,700&display=swap');

    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }}

    body {{
        width: {width}px;
        height: {height}px;
        background: radial-gradient(circle at 50% 30%, #0c2368 0%, #041038 60%, #020719 100%);
        font-family: 'Montserrat', -apple-system, sans-serif;
        color: #ffffff;
        position: relative;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}

    /* Glowing decorative hexagons & circles like reference */
    .bg-elements {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: 1;
        pointer-events: none;
    }}

    .hex {{
        position: absolute;
        width: 120px;
        height: 120px;
        border: 2px solid rgba(59, 130, 246, 0.25);
        border-radius: 20px;
        transform: rotate(45deg);
        box-shadow: 0 0 25px rgba(37, 99, 235, 0.2);
    }}
    .hex-1 {{ top: 80px; right: -30px; width: 140px; height: 140px; background: rgba(30, 64, 175, 0.15); }}
    .hex-2 {{ top: 480px; left: -40px; width: 100px; height: 100px; }}
    .hex-3 {{ bottom: 120px; right: 20px; width: 110px; height: 110px; background: rgba(59, 130, 246, 0.1); }}

    .circle-glow {{
        position: absolute;
        border-radius: 50%;
        filter: blur(40px);
        opacity: 0.35;
    }}
    .glow-1 {{ top: 200px; left: 50%; transform: translateX(-50%); width: 450px; height: 450px; background: #2563eb; }}
    .glow-2 {{ bottom: 100px; left: 30%; width: 300px; height: 300px; background: #1d4ed8; }}

    /* Canvas Container */
    .scene-content {{
        position: relative;
        z-index: 10;
        width: 100%;
        height: 100%;
        padding: 70px 48px 60px 48px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        align-items: center;
        text-align: center;
    }}

    /* Upper Headline Section */
    .headline-box {{
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
    }}

    .main-headline {{
        font-size: 50px;
        font-weight: 900;
        line-height: 1.15;
        letter-spacing: -0.5px;
        color: #ffffff;
        text-shadow: 0 6px 20px rgba(0, 0, 0, 0.6);
        max-width: 620px;
    }}

    .pill-badge {{
        margin-top: 24px;
        background: #ffffff;
        color: #0b1536;
        font-size: 20px;
        font-weight: 800;
        letter-spacing: 0.5px;
        padding: 12px 32px;
        border-radius: 40px;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4), 0 0 20px rgba(255, 255, 255, 0.3);
        display: inline-block;
    }}

    /* 3D Device Showcase (iPad / Tablet) */
    .device-stage {{
        width: 100%;
        height: 720px;
        perspective: 1200px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
    }}

    .tablet-3d {{
        width: 580px;
        transform: rotateX(24deg) rotateY(-18deg) rotateZ(12deg);
        transform-style: preserve-3d;
        filter: drop-shadow(0 35px 50px rgba(0,0,0,0.85)) drop-shadow(0 0 45px rgba(59,130,246,0.3));
    }}

    .tablet-bezel {{
        background: #0f172a;
        border: 10px solid #1e293b;
        border-radius: 36px;
        padding: 12px;
        box-shadow: inset 0 0 0 2px #334155, 0 10px 30px rgba(0,0,0,0.9);
    }}

    .tablet-screen {{
        background: linear-gradient(180deg, #0b1536 0%, #050b1d 100%);
        border-radius: 24px;
        padding: 24px 20px;
        overflow: hidden;
        color: #ffffff;
        text-align: left;
    }}

    .mockup-nav {{
        display: flex;
        align-items: center;
        gap: 12px;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        padding-bottom: 14px;
        margin-bottom: 20px;
    }}
    .brand-monogram {{
        width: 32px;
        height: 32px;
        border-radius: 8px;
        background: linear-gradient(135deg, #facc15 0%, #eab308 100%);
        color: #0b1536;
        font-weight: 900;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 14px;
    }}
    .brand-name {{
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.5px;
    }}
    .nav-links {{
        margin-left: auto;
        display: flex;
        gap: 14px;
        font-size: 11px;
        color: #94a3b8;
        font-weight: 600;
    }}

    .mockup-hero {{
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 14px;
        padding: 22px;
        margin-bottom: 18px;
    }}
    .mockup-badge {{
        font-size: 10px;
        font-weight: 800;
        color: #60a5fa;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }}
    .mockup-title {{
        font-size: 20px;
        font-weight: 800;
        line-height: 1.25;
        color: #ffffff;
        margin-bottom: 6px;
    }}
    .mockup-subtitle {{
        font-size: 12px;
        color: #94a3b8;
        line-height: 1.4;
        margin-bottom: 14px;
    }}
    .mockup-cta {{
        display: inline-block;
        background: #3b82f6;
        color: #ffffff;
        font-size: 11px;
        font-weight: 800;
        padding: 8px 16px;
        border-radius: 20px;
        letter-spacing: 0.5px;
    }}

    .mockup-cards {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
    }}
    .m-card {{
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 12px 10px;
        text-align: center;
    }}
    .m-card-val {{
        font-size: 16px;
        font-weight: 800;
        color: #facc15;
    }}
    .m-card-lbl {{
        font-size: 10px;
        color: #94a3b8;
        font-weight: 600;
        margin-top: 2px;
    }}

    /* Features Stage */
    .features-stage {{
        width: 100%;
        display: flex;
        justify-content: center;
        align-items: center;
        margin: 20px 0;
    }}
    .features-head {{
        display: flex;
        justify-content: space-between;
        font-size: 13px;
        margin-bottom: 16px;
    }}
    .stat-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 14px;
        margin-bottom: 18px;
    }}
    .stat-box {{
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 12px;
        padding: 18px 12px;
        text-align: center;
    }}
    .stat-big {{
        font-size: 32px;
        font-weight: 900;
        color: #ffffff;
    }}
    .stat-desc {{
        font-size: 12px;
        color: #94a3b8;
        font-weight: 600;
        margin-top: 4px;
    }}

    .bullets-box {{
        display: flex;
        flex-direction: column;
        gap: 12px;
        text-align: left;
    }}
    .bullet-item {{
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 15px;
        font-weight: 700;
        color: #e2e8f0;
    }}
    .check-icon {{
        width: 26px;
        height: 26px;
        border-radius: 50%;
        background: #22c55e;
        color: #0b1536;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 900;
        font-size: 14px;
        flex-shrink: 0;
    }}

    /* Comparison Stage */
    .diff-stage {{
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 20px;
    }}
    .comparison-card {{
        width: 100%;
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 14px;
        margin-top: 10px;
    }}
    .comp-col {{
        border-radius: 16px;
        padding: 22px 18px;
        text-align: left;
    }}
    .left-col {{
        background: rgba(239, 68, 68, 0.08);
        border: 1.5px solid rgba(239, 68, 68, 0.3);
    }}
    .right-col {{
        background: rgba(34, 197, 94, 0.12);
        border: 1.5px solid rgba(34, 197, 94, 0.45);
        box-shadow: 0 0 25px rgba(34, 197, 94, 0.2);
    }}
    .comp-header {{
        font-size: 15px;
        font-weight: 900;
        letter-spacing: 0.5px;
        margin-bottom: 14px;
        text-transform: uppercase;
    }}
    .fail-head {{ color: #f87171; }}
    .pass-head {{ color: #4ade80; }}
    .comp-list {{
        list-style: none;
        display: flex;
        flex-direction: column;
        gap: 10px;
        font-size: 13px;
        font-weight: 600;
        color: #cbd5e1;
    }}

    /* CTA Stage */
    .cta-stage {{
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 14px;
        margin-bottom: 40px;
    }}
    .logo-circle {{
        width: 84px;
        height: 84px;
        border-radius: 50%;
        background: rgba(250, 204, 21, 0.1);
        border: 2px solid #facc15;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 0 30px rgba(250, 204, 21, 0.35);
    }}
    .brand-title-big {{
        font-size: 40px;
        font-weight: 900;
        letter-spacing: 1px;
        color: #ffffff;
    }}
    .brand-sub-big {{
        font-size: 15px;
        font-weight: 700;
        letter-spacing: 2.5px;
        text-transform: uppercase;
        color: #facc15;
        margin-top: -6px;
    }}

    .contact-pill-box {{
        display: flex;
        flex-direction: column;
        gap: 12px;
        width: 100%;
        max-width: 440px;
        margin-top: 16px;
    }}
    .c-pill {{
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid rgba(250, 204, 21, 0.35);
        border-radius: 40px;
        padding: 12px 24px;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
        font-size: 16px;
        font-weight: 800;
        box-shadow: 0 8px 20px rgba(0,0,0,0.5);
    }}
    .c-val {{ color: #ffffff; letter-spacing: 0.5px; }}
</style>
</head>
<body>
    <div class="bg-elements">
        <div class="hex hex-1"></div>
        <div class="hex hex-2"></div>
        <div class="hex hex-3"></div>
        <div class="circle-glow glow-1"></div>
        <div class="circle-glow glow-2"></div>
    </div>

    <div class="scene-content">
        <div class="headline-box">
            <h1 class="main-headline">{headline}</h1>
        </div>

        {visual_slot}

        <div style="font-size: 12px; color: rgba(255,255,255,0.4); letter-spacing: 1.5px; text-transform: uppercase;">
            JAANUCORP CORPORATE SOLUTIONS
        </div>
    </div>
</body>
</html>"""
        return html

    def generate_agency_reel(
        self,
        output_video_path: Optional[Path] = None,
        hook_text: str = "Need A Website That Stands Out?",
        features_head: str = "Great design captures attention.",
        features_list: Optional[List[str]] = None,
        diff_head: str = "Your Competitors Have Websites.",
        diff_badge: str = "You need a growth engine",
        cta_head: str = "Ready to build a website designed to grow your business?",
        cta_button: str = "Let's create it.",
        ai_clip_path: Optional[Path] = None,
    ) -> str:
        """
        Builds a complete multi-scene vertical video reel matching assets/user_ref_video.mp4.
        If ai_clip_path is provided, integrates the open-source LTX-Video motion background for Scene 1.
        Renders scene slides in Edge Chromium and compiles with FFmpeg + stereo AAC audio.
        """
        if features_list is None:
            features_list = [
                "Sub-120ms Edge Latency",
                "Mobile-First Responsive UX",
                "Built-In SEO & Conversion Engine",
                "Zero-Downtime Blue/Green Cloud",
            ]

        month_str = datetime.now().strftime("%Y-%m")
        month_dir = self.media_dir / month_str
        month_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if output_video_path is None:
            output_video_path = month_dir / f"agency_reel_{timestamp}.mp4"

        # 1. Render each scene frame to PNG
        frames_dir = self.output_dir / "temp_reel_frames"
        frames_dir.mkdir(parents=True, exist_ok=True)

        scene_1_html = self._get_scene_html("hook", hook_text)
        s1_img = frames_dir / "scene1.png"
        self.render_html_to_frame(scene_1_html, s1_img)

        scene_2_html = self._get_scene_html("features", features_head, bullet_points=features_list)
        s2_img = frames_dir / "scene2.png"
        self.render_html_to_frame(scene_2_html, s2_img)

        scene_3_html = self._get_scene_html("differentiator", diff_head, sub_badge=diff_badge)
        s3_img = frames_dir / "scene3.png"
        self.render_html_to_frame(scene_3_html, s3_img)

        scene_4_html = self._get_scene_html("cta", cta_head, sub_badge=cta_button)
        s4_img = frames_dir / "scene4.png"
        self.render_html_to_frame(scene_4_html, s4_img)

        # 2. Compile into smooth 16-second MP4 with crossfades and background audio using FFmpeg
        # Durations: Scene 1: 4s, Scene 2: 4s, Scene 3: 4s, Scene 4: 4s (Total: 16s)
        # Using concat / crossfade
        d_scene = 4
        fps = 30

        # Create smooth video clips for each scene
        clips = []
        for i, s_img in enumerate([s1_img, s2_img, s3_img, s4_img], 1):
            clip_path = frames_dir / f"clip_{i}.mp4"

            # If this is Scene 1 and an AI video clip is provided, composite AI motion background!
            if i == 1 and ai_clip_path and Path(ai_clip_path).exists():
                # Render transparent glassmorphic overlay for Scene 1
                overlay_html = f"""<!DOCTYPE html>
<html>
<body style="width: 720px; height: 1280px; margin: 0; background: transparent; display: flex; flex-direction: column; justify-content: space-between; padding: 60px 40px; box-sizing: border-box; font-family: 'Montserrat', sans-serif;">
  <div style="background: rgba(6, 12, 34, 0.82); border: 2px solid rgba(59, 130, 246, 0.45); border-radius: 24px; padding: 28px 24px; box-shadow: 0 20px 50px rgba(0,0,0,0.9);">
    <div style="display: inline-block; background: #3b82f6; color: #ffffff; font-size: 13px; font-weight: 800; padding: 6px 16px; border-radius: 20px; letter-spacing: 1px; margin-bottom: 12px;">⚡ LIVE INDIAN TECH RADAR</div>
    <div style="font-size: 38px; font-weight: 900; line-height: 1.15; color: #ffffff;">{hook_text}</div>
  </div>
  <div style="background: rgba(6, 12, 34, 0.9); border: 1.5px solid rgba(250, 204, 21, 0.4); border-radius: 30px; padding: 14px 28px; display: inline-flex; align-items: center; justify-content: center; margin: 0 auto; gap: 10px;">
    <span style="color: #facc15; font-weight: 900; font-size: 16px;">JAANUCORP CORPORATE SOLUTIONS</span>
  </div>
</body>
</html>"""
                overlay_img = frames_dir / "s1_ai_overlay.png"
                self.render_html_to_frame(overlay_html, overlay_img, width=720, height=1280)

                # Composite LTX AI clip + transparent overlay
                comp_cmd = [
                    self.ffmpeg_exe, "-y",
                    "-stream_loop", "-1",
                    "-i", str(ai_clip_path),
                    "-i", str(overlay_img),
                    "-t", str(d_scene),
                    "-filter_complex", "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280[bg];[bg][1:v]overlay=0:0[outv]",
                    "-map", "[outv]",
                    "-c:v", "libx264",
                    "-preset", "veryfast",
                    "-pix_fmt", "yuv420p",
                    str(clip_path)
                ]
                subprocess.run(comp_cmd, capture_output=True, check=True)
            else:
                # Subtle zoompan motion to give cinematic life
                zoom_cmd = [
                    self.ffmpeg_exe, "-y",
                    "-loop", "1",
                    "-i", str(s_img),
                    "-t", str(d_scene),
                    "-vf", f"scale=720:1280,zoompan=z='min(zoom+0.0006,1.04)':d={d_scene*fps}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x1280:fps={fps},format=yuv420p",
                    "-c:v", "libx264",
                    "-preset", "veryfast",
                    str(clip_path)
                ]
                subprocess.run(zoom_cmd, capture_output=True, check=True)
            clips.append(clip_path)

        # Concat list file
        concat_txt = frames_dir / "concat.txt"
        with open(concat_txt, "w") as f:
            for c in clips:
                f.write(f"file '{c.name}'\n")

        raw_video = frames_dir / "raw_video.mp4"
        concat_cmd = [
            self.ffmpeg_exe, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_txt),
            "-c", "copy",
            str(raw_video)
        ]
        subprocess.run(concat_cmd, capture_output=True, check=True)

        # 3. Add audio from reference video or create silent fallback
        audio_src = AUDIO_PATH if AUDIO_PATH.exists() else None
        
        if audio_src:
            final_cmd = [
                self.ffmpeg_exe, "-y",
                "-i", str(raw_video),
                "-ss", "0", "-t", "16",
                "-i", str(audio_src),
                "-map", "0:v",
                "-map", "1:a",
                "-c:v", "copy",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                "-movflags", "+faststart",
                str(output_video_path)
            ]
        else:
            final_cmd = [
                self.ffmpeg_exe, "-y",
                "-i", str(raw_video),
                "-c:v", "copy",
                "-movflags", "+faststart",
                str(output_video_path)
            ]

        subprocess.run(final_cmd, capture_output=True, check=True)
        print(f"[AgencyVideoGenerator] Successfully created agency reel: {output_video_path}")
        return str(output_video_path)

agency_video_generator = AgencyVideoGenerator()
