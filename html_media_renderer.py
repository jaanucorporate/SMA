"""
High-Fidelity HTML/CSS Media Renderer for Jaanucorp Solutions.
Uses Microsoft Edge / Chromium Headless to render publication-grade,
ultra-aesthetic social graphics (1080x1350, 1080x1080, 1200x675) with
real gradients, glassmorphism, syntax highlighting, and zero missing glyphs.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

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

    for name in ["google-chrome-stable", "google-chrome", "chromium", "chromium-browser", "msedge", "edge"]:
        path = shutil.which(name)
        if path:
            return path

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


class HtmlMediaRenderer:
    def __init__(self, output_dir: Optional[Path] = None):
        self.edge_path = get_browser_executable()
        self.output_dir = output_dir or Path("output")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def render_html_to_image(self, html_content: str, output_image_path: Path, width: int = 1080, height: int = 1350) -> str:
        """Renders an HTML string into a pixel-perfect PNG using Chromium headless."""
        temp_html = self.output_dir / "temp_render.html"
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(html_content)

        output_image_path.parent.mkdir(parents=True, exist_ok=True)
        abs_html_uri = temp_html.resolve().as_uri()
        abs_out_str = str(output_image_path.resolve())

        cmd = [
            self.edge_path,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--screenshot={abs_out_str}",
            abs_html_uri,
        ]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if not output_image_path.exists():
            raise RuntimeError(f"Headless render failed: {res.stderr}")

        return str(output_image_path)

    def render_terminal_card(self, data: Dict[str, Any], output_path: Path, width: int = 1080, height: int = 1350) -> str:
        """Renders an ultra-modern macOS Terminal Incident & Resolution Studio Card."""
        tag = data.get("category_tag", "PROD INCIDENT // 5:45 PM FRIDAY")
        title = data.get("headline_hook") or data.get("topic_title") or "POV: \"It's just a 1-line CSS change, let's push before weekend\""
        subtitle = data.get("subtitle") or "5:47 PM: All monitoring alerts turn bright red."
        takeaway = data.get("takeaway") or "Never deploy to production on Friday without automated blue/green traffic gating."

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px;
    height: {height}px;
    background: radial-gradient(circle at 80% 15%, #182848 0%, #070b14 60%);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    padding: 60px;
    justify-content: space-between;
    overflow: hidden;
  }}

  /* Top Terminal Window Card */
  .terminal-window {{
    background: rgba(13, 17, 28, 0.92);
    border: 1.5px solid rgba(56, 189, 248, 0.25);
    border-radius: 28px;
    overflow: hidden;
    box-shadow: 0 35px 80px -15px rgba(0, 0, 0, 0.8), 0 0 50px rgba(56, 189, 248, 0.1);
    backdrop-filter: blur(20px);
    display: flex;
    flex-direction: column;
    flex: 1;
    margin-bottom: 30px;
  }}

  /* Mac Titlebar */
  .titlebar {{
    background: #131b2e;
    padding: 18px 24px;
    display: flex;
    align-items: center;
    border-bottom: 1px solid #23314d;
    gap: 12px;
  }}
  .dot {{ width: 15px; height: 15px; border-radius: 50%; display: inline-block; }}
  .dot-red {{ background: #ef4444; box-shadow: 0 0 8px #ef444488; }}
  .dot-yellow {{ background: #f59e0b; box-shadow: 0 0 8px #f59e0b88; }}
  .dot-green {{ background: #10b981; box-shadow: 0 0 8px #10b98188; }}
  .window-title {{
    font-size: 16px;
    font-family: "JetBrains Mono", "Fira Code", monospace;
    color: #94a3b8;
    margin-left: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  /* Terminal Content Area */
  .content {{
    padding: 40px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
  }}

  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 18px;
    background: rgba(239, 68, 68, 0.15);
    border: 1.5px solid #ef4444;
    color: #fca5a5;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.5px;
    width: fit-content;
    margin-bottom: 20px;
  }}

  h1 {{
    font-size: 40px;
    font-weight: 800;
    line-height: 1.25;
    color: #ffffff;
    margin-bottom: 12px;
    letter-spacing: -0.5px;
  }}
  .subtitle {{
    font-size: 22px;
    color: #94a3b8;
    margin-bottom: 30px;
  }}

  /* Code / Log Console */
  .console {{
    background: #090d16;
    border: 1px solid #1e293b;
    border-radius: 18px;
    padding: 26px 30px;
    font-family: "JetBrains Mono", Consolas, "Fira Code", monospace;
    font-size: 19px;
    line-height: 1.7;
    margin-bottom: 25px;
    box-shadow: inset 0 2px 10px rgba(0,0,0,0.5);
  }}
  .c-gray {{ color: #64748b; }}
  .c-yellow {{ color: #fbbf24; }}
  .c-red {{ color: #f87171; font-weight: 600; }}
  .c-cyan {{ color: #38bdf8; font-weight: 600; }}
  .c-green {{ color: #4ade80; font-weight: 600; }}
  .c-white {{ color: #e2e8f0; }}

  /* Resolution Callout Box */
  .resolution-box {{
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(6, 78, 59, 0.25));
    border: 1.5px solid #10b981;
    border-radius: 18px;
    padding: 24px 30px;
  }}
  .res-head {{
    font-size: 18px;
    font-weight: 700;
    color: #34d399;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .res-body {{
    font-size: 19px;
    color: #e2e8f0;
    line-height: 1.5;
  }}

  /* Bottom Studio Brand Bar */
  .brand-bar {{
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid #334155;
    border-radius: 20px;
    padding: 20px 30px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-logo {{
    font-size: 20px;
    font-weight: 800;
    color: #ffffff;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .brand-desc {{
    font-size: 16px;
    color: #94a3b8;
  }}
  .brand-link {{
    font-size: 18px;
    font-weight: 700;
    color: #38bdf8;
  }}
</style>
</head>
<body>

  <div class="terminal-window">
    <div class="titlebar">
      <span class="dot dot-red"></span>
      <span class="dot dot-yellow"></span>
      <span class="dot dot-green"></span>
      <span class="window-title">production-incident-response.sh — 80x42</span>
    </div>

    <div class="content">
      <div>
        <div class="badge">🔥 {tag}</div>
        <h1>{title}</h1>
        <div class="subtitle">{subtitle}</div>

        <div class="console">
          <div class="c-gray">$ git push origin main --force</div>
          <div class="c-yellow">[17:45:01] Deploying commit 'quick button padding fix'...</div>
          <div class="c-red">[17:45:03] FATAL: Missing env REDIS_URL in production container</div>
          <div class="c-red">[17:45:04] 502 Bad Gateway: All 80 checkout containers crashed</div>
          <div style="height: 12px;"></div>
          <div class="c-cyan"># JAANUCORP AUTOMATED BLUE/GREEN RESOLUTION:</div>
          <div class="c-green">> Automated health-check gate halted router switch in 80ms</div>
          <div class="c-green">> 100% of live buyer checkouts preserved on previous green build</div>
        </div>
      </div>

      <div class="resolution-box">
        <div class="res-head">⚡ THE PRODUCTION TAKEAWAY:</div>
        <div class="res-body">{takeaway}</div>
      </div>
    </div>
  </div>

  <div class="brand-bar">
    <div class="brand-logo">
      <span>🚀 Jaanucorp Solutions</span>
      <span style="color: #64748b; font-weight: normal;">| High-Concurrency Architecture</span>
    </div>
    <div class="brand-link">jaanucorp.com</div>
  </div>

</body>
</html>"""
        return self.render_html_to_image(html, output_path, width, height)

    def render_tweet_card(self, data: Dict[str, Any], output_path: Path, width: int = 1080, height: int = 1350) -> str:
        """Renders an authentic, viral Developer Tweet / X Card."""
        title = data.get("tweet_headline") or data.get("headline_hook") or "Senior Dev: Why did the checkout microservice crash?\n\nJunior Dev: I asked ChatGPT to make it faster and it removed the database transaction lock."
        takeaway = data.get("takeaway") or "In scaling Indian apps, speed comes from removing layers, not adding them."

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px;
    height: {height}px;
    background: radial-gradient(circle at 20% 20%, #1e1b4b 0%, #030712 60%);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    padding: 60px;
    justify-content: space-between;
    overflow: hidden;
  }}

  /* Tweet Card */
  .tweet-card {{
    background: rgba(17, 24, 39, 0.95);
    border: 1.5px solid rgba(99, 102, 241, 0.3);
    border-radius: 32px;
    padding: 48px;
    box-shadow: 0 40px 100px -20px rgba(0, 0, 0, 0.8), 0 0 60px rgba(99, 102, 241, 0.15);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
    margin-bottom: 30px;
  }}

  /* Profile Header */
  .profile {{
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 32px;
  }}
  .avatar {{
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: linear-gradient(135deg, #ec4899, #8b5cf6, #3b82f6);
    padding: 3px;
    box-shadow: 0 8px 20px rgba(139, 92, 246, 0.4);
  }}
  .avatar-inner {{
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: #0f172a;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 28px;
    color: #fff;
  }}
  .user-info {{ display: flex; flex-direction: column; gap: 4px; }}
  .name-row {{ display: flex; align-items: center; gap: 8px; font-size: 28px; font-weight: 800; color: #fff; }}
  .verified {{
    background: #1d9bf0;
    color: #fff;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: bold;
  }}
  .handle {{ font-size: 20px; color: #94a3b8; font-weight: 500; }}

  /* Tweet Text */
  .tweet-text {{
    font-size: 36px;
    font-weight: 700;
    line-height: 1.35;
    color: #f1f5f9;
    margin-bottom: 30px;
    white-space: pre-wrap;
  }}

  /* Embedded Code / IDE Box */
  .ide-box {{
    background: #0a0f1d;
    border: 1px solid #1e293b;
    border-radius: 20px;
    overflow: hidden;
    margin-bottom: 30px;
  }}
  .ide-head {{
    background: #111827;
    padding: 14px 20px;
    display: flex;
    align-items: center;
    gap: 10px;
    border-bottom: 1px solid #1f2937;
    font-size: 15px;
    font-family: monospace;
    color: #94a3b8;
  }}
  .ide-dots {{ display: flex; gap: 8px; }}
  .ide-dot {{ width: 12px; height: 12px; border-radius: 50%; }}
  .ide-code {{
    padding: 24px 30px;
    font-family: "JetBrains Mono", Consolas, monospace;
    font-size: 19px;
    line-height: 1.65;
  }}

  /* Takeaway Box */
  .takeaway-box {{
    background: rgba(59, 130, 246, 0.1);
    border: 1.5px solid #3b82f6;
    border-radius: 18px;
    padding: 22px 28px;
    margin-bottom: 30px;
  }}
  .takeaway-title {{ font-size: 17px; font-weight: 800; color: #60a5fa; margin-bottom: 6px; }}
  .takeaway-text {{ font-size: 20px; color: #e2e8f0; line-height: 1.4; }}

  /* Tweet Metrics Footer */
  .metrics-bar {{
    border-top: 1px solid #374151;
    padding-top: 24px;
    display: flex;
    justify-content: space-between;
    font-size: 20px;
    color: #94a3b8;
    font-weight: 500;
  }}
  .metric-item {{ display: flex; align-items: center; gap: 8px; }}
  .m-heart {{ color: #f43f5e; }}

  /* Bottom Bar */
  .brand-bar {{
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid #334155;
    border-radius: 20px;
    padding: 20px 30px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-logo {{ font-size: 20px; font-weight: 800; color: #ffffff; }}
  .brand-link {{ font-size: 18px; font-weight: 700; color: #818cf8; }}
</style>
</head>
<body>

  <div class="tweet-card">
    <div>
      <div class="profile">
        <div class="avatar"><div class="avatar-inner">J</div></div>
        <div class="user-info">
          <div class="name-row">
            <span>Jaanucorp Engineering</span>
            <span class="verified">✓</span>
          </div>
          <div class="handle">@jaanucorp • Technical Insights</div>
        </div>
      </div>

      <div class="tweet-text">{title}</div>

      <div class="ide-box">
        <div class="ide-head">
          <div class="ide-dots">
            <span class="ide-dot" style="background:#ef4444;"></span>
            <span class="ide-dot" style="background:#f59e0b;"></span>
            <span class="ide-dot" style="background:#10b981;"></span>
          </div>
          <span style="margin-left: 10px;">query_optimizer.py — production hotfix</span>
        </div>
        <div class="ide-code">
          <div style="color: #ef4444;">// BEFORE: 6,400ms latency timeout on 50K burst</div>
          <div style="color: #94a3b8;">SELECT * FROM orders WHERE status = 'PENDING';</div>
          <div style="height: 10px;"></div>
          <div style="color: #22c55e;">// AFTER: 14ms Redis atomic queue failover</div>
          <div style="color: #38bdf8;">redis.zrangebyscore('pending_orders', min=ts, limit=(0, 50))</div>
          <div style="color: #4ade80; margin-top: 6px;">✓ 0 timeout drops during peak flash traffic</div>
        </div>
      </div>

      <div class="takeaway-box">
        <div class="takeaway-title">💡 THE PRODUCTION TAKEAWAY:</div>
        <div class="takeaway-text">{takeaway}</div>
      </div>
    </div>

    <div class="metrics-bar">
      <div class="metric-item">👁️ 184.2K Views</div>
      <div class="metric-item">🔁 5,420 Reposts</div>
      <div class="metric-item m-heart">❤️ 32.8K Likes</div>
      <div class="metric-item">🔖 6,190 Bookmarks</div>
    </div>
  </div>

  <div class="brand-bar">
    <div class="brand-logo">🚀 Jaanucorp Solutions | High-Concurrency Systems</div>
    <div class="brand-link">jaanucorp.com</div>
  </div>

</body>
</html>"""
        return self.render_html_to_image(html, output_path, width, height)

    def render_split_card(self, data: Dict[str, Any], output_path: Path, width: int = 1080, height: int = 1350) -> str:
        """Renders an Expectation vs Reality Split Comparison Card."""
        title = data.get("headline_hook") or "Why scaling in India hits completely different"
        takeaway = data.get("takeaway") or "Speed in scaling systems comes from removing layers, not adding them."

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px;
    height: {height}px;
    background: radial-gradient(circle at 50% 10%, #1e293b 0%, #030712 70%);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    padding: 60px;
    justify-content: space-between;
    overflow: hidden;
  }}

  /* Top Header */
  .badge {{
    display: inline-flex;
    padding: 8px 20px;
    background: rgba(56, 189, 248, 0.15);
    border: 1.5px solid #38bdf8;
    color: #38bdf8;
    border-radius: 12px;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 16px;
    width: fit-content;
  }}
  h1 {{
    font-size: 44px;
    font-weight: 800;
    line-height: 1.25;
    margin-bottom: 30px;
  }}

  /* Split Container */
  .split-container {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
    flex: 1;
    margin-bottom: 30px;
  }}
  .split-card {{
    border-radius: 24px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 25px 60px -15px rgba(0, 0, 0, 0.7);
  }}
  .card-fear {{
    background: #18101a;
    border: 2px solid #881337;
  }}
  .card-real {{
    background: #0d1e18;
    border: 2px solid #0d9488;
  }}

  .card-head {{
    padding: 20px 24px;
    font-size: 22px;
    font-weight: 800;
  }}
  .head-fear {{ background: #4c0519; color: #fecdd3; }}
  .head-real {{ background: #064e3b; color: #a7f3d0; }}

  .card-list {{
    padding: 30px 24px;
    display: flex;
    flex-direction: column;
    gap: 24px;
    flex: 1;
  }}
  .list-item {{
    font-size: 22px;
    line-height: 1.45;
    color: #f1f5f9;
    display: flex;
    align-items: flex-start;
    gap: 12px;
  }}

  /* Bottom Resolution Box */
  .res-box {{
    background: rgba(15, 23, 42, 0.9);
    border: 1.5px solid #38bdf8;
    border-radius: 20px;
    padding: 24px 30px;
    margin-bottom: 25px;
  }}
  .res-title {{ font-size: 18px; font-weight: 800; color: #38bdf8; margin-bottom: 12px; }}
  .res-steps {{
    font-size: 19px;
    color: #e2e8f0;
    line-height: 1.6;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}

  /* Brand Bar */
  .brand-bar {{
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid #334155;
    border-radius: 20px;
    padding: 20px 30px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-logo {{ font-size: 20px; font-weight: 800; color: #ffffff; }}
  .brand-link {{ font-size: 18px; font-weight: 700; color: #38bdf8; }}
</style>
</head>
<body>

  <div>
    <div class="badge">EXPECTATION VS REALITY // PRODUCTION SCALE</div>
    <h1>{title}</h1>

    <div class="split-container">
      <div class="split-card card-fear">
        <div class="card-head head-fear">WHAT CLIENTS FEAR ❌</div>
        <div class="card-list">
          <div class="list-item"><span>•</span> Complex quantum cyberattacks</div>
          <div class="list-item"><span>•</span> Distributed blockchain mesh desync</div>
          <div class="list-item"><span>•</span> Multi-region database split-brain</div>
          <div class="list-item"><span>•</span> AI model hallucination in load balancer</div>
          <div class="list-item"><span>•</span> 14 microservices falling out of order</div>
        </div>
      </div>

      <div class="split-card card-real">
        <div class="card-head head-real">WHAT ACTUALLY CRASHES ✅</div>
        <div class="card-list">
          <div class="list-item"><span>•</span> One unindexed foreign key in checkout</div>
          <div class="list-item"><span>•</span> Bank webhook times out at 201ms</div>
          <div class="list-item"><span>•</span> Logging 20MB JSON to stdout on flash sale</div>
          <div class="list-item"><span>•</span> 500MB node_modules inside Docker container</div>
          <div class="list-item"><span>•</span> Missing semicolon in environment variable</div>
        </div>
      </div>
    </div>

    <div class="res-box">
      <div class="res-title">THE 3-LAYER PRODUCTION FIX BY JAANUCORP:</div>
      <div class="res-steps">
        <div>1. <strong>Web Engine:</strong> Dynamic multi-gateway failover routing (<200ms latency probe)</div>
        <div>2. <strong>UI/UX:</strong> Native mobile UPI intent sheet without slow browser redirects</div>
        <div>3. <strong>Performance:</strong> Sub-1.1s Core Web Vitals to recover 64% of dropped buyers</div>
      </div>
    </div>
  </div>

  <div class="brand-bar">
    <div class="brand-logo">🚀 Jaanucorp Solutions | High-Concurrency Systems</div>
    <div class="brand-link">jaanucorp.com</div>
  </div>

</body>
</html>"""
        return self.render_html_to_image(html, output_path, width, height)


# Singleton
html_renderer = HtmlMediaRenderer()

if __name__ == "__main__":
    print("Testing HtmlMediaRenderer...")
    out1 = Path("output/test_html_terminal.png")
    html_renderer.render_terminal_card({}, out1)
    print("Terminal rendered:", out1)

    out2 = Path("output/test_html_tweet.png")
    html_renderer.render_tweet_card({}, out2)
    print("Tweet rendered:", out2)

    out3 = Path("output/test_html_split.png")
    html_renderer.render_split_card({}, out3)
    print("Split rendered:", out3)
