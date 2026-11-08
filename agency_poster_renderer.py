"""
Agency-Grade Commercial Poster Renderer for Jaanucorp Solutions.
Faithfully reproduces the luxury Gold & Black corporate agency aesthetic:
- 3D perspective MacBook Pro dashboard mockup
- Metallic textured gold typography (Foil gradients)
- 3D Gold Ribbon Shield Badge ("100% FREE NO HIDDEN CHARGES")
- Gold circular icon checklists
- Bullseye Target CTA & Contact Footer (+91 82201 17590, www.jaanucorp.com)
- Pixel-perfect Chromium headless rendering in Portrait (1080x1350), Square (1080x1080), Landscape (1200x675)
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

class AgencyPosterRenderer:
    def __init__(self, output_dir: Optional[Path] = None):
        self.edge_path = EDGE_PATH
        self.output_dir = output_dir or Path("output")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def render_html_to_image(self, html_content: str, output_path: Path, width: int = 1080, height: int = 1350) -> str:
        temp_html = self.output_dir / f"temp_{output_path.stem}.html"
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(html_content)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        abs_html_uri = temp_html.resolve().as_uri()
        abs_out_str = str(output_path.resolve())

        cmd = [
            self.edge_path,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--screenshot={abs_out_str}",
            abs_html_uri
        ]

        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
        if result.returncode != 0:
            raise RuntimeError(f"Edge headless failed: {result.stderr}")
        return abs_out_str

    def generate_audit_poster(
        self,
        output_path: Path,
        super_title: str = "GET A",
        highlight_word: str = "FREE",
        main_title: str = "BUSINESS AUDIT",
        sub_title: str = "Discover what's stopping your business from growing online.",
        badge_text: str = "100% FREE",
        badge_sub: str = "NO HIDDEN CHARGES",
        badge_ribbon: str = "LIMITED TIME OFFER!",
        checklist_tag: str = "WHAT'S INCLUDED:",
        checklist_items: Optional[List[Dict[str, str]]] = None,
        cta_title: str = "BOOK YOUR FREE AUDIT",
        cta_script: str = "Today!",
        cta_btn: str = "LET'S GROW YOUR BUSINESS",
        phone: str = "+91 82201 17590",
        website: str = "www.jaanucorp.com",
        width: int = 1080,
        height: int = 1350,
    ) -> str:
        """Generates the signature Jaanucorp Gold & Black Audit Poster."""
        is_landscape = (height <= 720)
        is_square = (width == height)

        if checklist_items is None:
            checklist_items = [
                {"title": "WEBSITE PERFORMANCE AUDIT", "desc": "Desktop & mobile core web vitals"},
                {"title": "SEO HEALTH CHECK", "desc": "Keywords, technical rank & backlinks"},
                {"title": "GOOGLE BUSINESS PROFILE", "desc": "Local search optimization & trust"},
                {"title": "SOCIAL MEDIA ANALYSIS", "desc": "Engagement & conversion funnel audit"},
                {"title": "COMPETITOR INSIGHTS", "desc": "Identify untapped digital revenue gaps"},
                {"title": "DIGITAL GROWTH ROADMAP", "desc": "Step-by-step technical scaling strategy"},
            ]

        # In landscape or square, take top 4 items to maintain spacious, luxurious layout
        display_items = checklist_items[:4] if (is_landscape or is_square) else checklist_items

        svg_icons = [
            '<svg viewBox="0 0 24 24" width="22" height="22" stroke="#eab308" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>',
            '<svg viewBox="0 0 24 24" width="22" height="22" stroke="#eab308" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
            '<svg viewBox="0 0 24 24" width="22" height="22" stroke="#eab308" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>',
            '<svg viewBox="0 0 24 24" width="22" height="22" stroke="#eab308" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path></svg>',
            '<svg viewBox="0 0 24 24" width="22" height="22" stroke="#eab308" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>',
            '<svg viewBox="0 0 24 24" width="22" height="22" stroke="#eab308" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>',
        ]

        items_html = ""
        for i, item in enumerate(display_items):
            icon_svg = svg_icons[i % len(svg_icons)]
            items_html += f"""
            <div class="checklist-row">
                <div class="icon-circle">
                    {icon_svg}
                </div>
                <div class="checklist-text">
                    <div class="item-title">{item['title']}</div>
                    <div class="item-desc">{item.get('desc', '')}</div>
                </div>
            </div>
            """

        # Dynamic CSS sizing based on orientation
        if is_landscape:
            pad = "28px 48px 20px 48px"
            super_size = "26px"
            free_size = "76px"
            main_size = "36px"
            sub_size = "15px"
            laptop_w = "400px"
            laptop_h = "280px"
            shield_w = "180px"
            shield_free = "30px"
            checklist_gap = "10px"
            item_t_size = "13px"
            cta_pad = "12px 20px"
            cta_txt_size = "18px"
            cta_btn_pad = "10px 18px"
            cta_btn_size = "12px"
            footer_pad = "8px"
        elif is_square:
            pad = "36px 44px 24px 44px"
            super_size = "34px"
            free_size = "110px"
            main_size = "48px"
            sub_size = "18px"
            laptop_w = "440px"
            laptop_h = "360px"
            shield_w = "200px"
            shield_free = "38px"
            checklist_gap = "12px"
            item_t_size = "15px"
            cta_pad = "14px 24px"
            cta_txt_size = "20px"
            cta_btn_pad = "12px 22px"
            cta_btn_size = "13px"
            footer_pad = "10px"
        else: # Portrait 1080x1350
            pad = "48px 56px 36px 56px"
            super_size = "42px"
            free_size = "136px"
            main_size = "58px"
            sub_size = "21px"
            laptop_w = "520px"
            laptop_h = "440px"
            shield_w = "230px"
            shield_free = "44px"
            checklist_gap = "16px"
            item_t_size = "17px"
            cta_pad = "18px 28px"
            cta_txt_size = "24px"
            cta_btn_pad = "14px 26px"
            cta_btn_size = "15px"
            footer_pad = "14px"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,400;0,600;0,700;0,800;0,900;1,700&family=Playfair+Display:ital,wght@1,600;1,700&display=swap');

    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }}

    body {{
        width: {width}px;
        height: {height}px;
        background-color: #06070a;
        font-family: 'Montserrat', -apple-system, sans-serif;
        color: #ffffff;
        position: relative;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}

    .bg-overlay {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: 
            radial-gradient(circle at 85% 15%, rgba(234, 179, 8, 0.12) 0%, transparent 40%),
            radial-gradient(circle at 15% 50%, rgba(202, 138, 4, 0.08) 0%, transparent 35%),
            radial-gradient(circle at 50% 90%, rgba(234, 179, 8, 0.06) 0%, transparent 40%),
            linear-gradient(180deg, #07080c 0%, #030407 100%);
        z-index: 0;
    }}

    .golden-trend-bg {{
        position: absolute;
        top: 20px;
        right: 40px;
        width: 480px;
        height: 240px;
        z-index: 1;
        opacity: 0.35;
    }}

    .poster-content {{
        position: relative;
        z-index: 10;
        width: 100%;
        height: 100%;
        padding: {pad};
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}

    /* TOP HEADER */
    .header-section {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        position: relative;
    }}

    .title-block {{
        max-width: 650px;
    }}

    .super-title {{
        font-size: {super_size};
        font-weight: 800;
        letter-spacing: 2px;
        color: #ffffff;
        text-transform: uppercase;
        line-height: 1;
        margin-bottom: 2px;
    }}

    .highlight-free {{
        font-size: {free_size};
        font-weight: 900;
        line-height: 0.92;
        letter-spacing: 3px;
        background: linear-gradient(180deg, #FFF3BF 0%, #F5D061 25%, #E6B325 55%, #A87610 85%, #6B4905 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 8px 30px rgba(234, 179, 8, 0.4);
        display: inline-block;
        filter: drop-shadow(0 4px 15px rgba(230, 179, 37, 0.45));
    }}

    .main-title {{
        font-size: {main_size};
        font-weight: 900;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #ffffff;
        line-height: 1.05;
        margin-top: 4px;
        text-shadow: 0 4px 12px rgba(0,0,0,0.8);
    }}

    .sub-title {{
        margin-top: 8px;
        font-size: {sub_size};
        color: #cbd5e1;
        font-weight: 500;
        line-height: 1.35;
    }}
    .sub-title span {{
        color: #fbbf24;
        font-weight: 700;
    }}

    .brand-logo-badge {{
        display: flex;
        align-items: center;
        gap: 12px;
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(234, 179, 8, 0.35);
        padding: 10px 18px;
        border-radius: 12px;
        backdrop-filter: blur(8px);
    }}
    .brand-logo-svg {{
        width: 32px;
        height: 32px;
    }}
    .brand-name-box {{
        display: flex;
        flex-direction: column;
    }}
    .brand-title {{
        font-size: 20px;
        font-weight: 800;
        color: #ffffff;
    }}
    .brand-subtitle {{
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #fbbf24;
    }}

    /* MIDDLE CONTENT AREA */
    .middle-section {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        position: relative;
        flex: 1;
    }}

    .checklist-column {{
        max-width: 460px;
        z-index: 5;
    }}

    .tag-badge {{
        display: inline-flex;
        align-items: center;
        padding: 4px 14px;
        background: linear-gradient(90deg, #F5D061 0%, #D49B1A 100%);
        color: #0b0f19;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 1.5px;
        border-radius: 20px;
        margin-bottom: 12px;
        text-transform: uppercase;
    }}

    .checklist-rows {{
        display: flex;
        flex-direction: column;
        gap: {checklist_gap};
    }}

    .checklist-row {{
        display: flex;
        align-items: center;
        gap: 14px;
    }}

    .icon-circle {{
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 35%, #2a200a 0%, #100d05 100%);
        border: 1.5px solid #d49b1a;
        box-shadow: 0 0 10px rgba(234, 179, 8, 0.25);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}

    .checklist-text {{
        display: flex;
        flex-direction: column;
    }}

    .item-title {{
        font-size: {item_t_size};
        font-weight: 800;
        color: #f8fafc;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }}

    .item-desc {{
        font-size: 12px;
        color: #94a3b8;
        font-weight: 500;
    }}

    /* LAPTOP MOCKUP */
    .laptop-showcase {{
        position: relative;
        width: {laptop_w};
        height: {laptop_h};
        perspective: 1200px;
        display: flex;
        align-items: center;
        justify-content: center;
    }}

    .laptop-container {{
        width: 95%;
        transform: rotateY(-16deg) rotateX(8deg);
        transform-style: preserve-3d;
        filter: drop-shadow(0 20px 40px rgba(0,0,0,0.9)) drop-shadow(0 0 30px rgba(234,179,8,0.2));
    }}

    .laptop-lid {{
        background: #1e293b;
        border: 4px solid #334155;
        border-radius: 14px 14px 2px 2px;
        padding: 8px;
        box-shadow: inset 0 0 0 1px #475569;
        position: relative;
    }}

    .laptop-screen {{
        background: #0f172a;
        border-radius: 6px;
        padding: 12px;
        color: #ffffff;
    }}

    .dashboard-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid rgba(255,255,255,0.08);
        padding-bottom: 6px;
        margin-bottom: 10px;
    }}
    .dashboard-title {{
        font-size: 11px;
        font-weight: 800;
        color: #f1f5f9;
        text-transform: uppercase;
    }}

    .dashboard-grid {{
        display: grid;
        grid-template-columns: 1fr 1.2fr;
        gap: 10px;
    }}

    .score-card {{
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(234, 179, 8, 0.25);
        border-radius: 8px;
        padding: 10px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }}
    .score-ring {{
        width: 58px;
        height: 58px;
        border-radius: 50%;
        border: 5px solid #22c55e;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        margin: 4px 0;
        box-shadow: 0 0 12px rgba(34, 197, 94, 0.35);
    }}
    .score-num {{
        font-size: 16px;
        font-weight: 800;
        color: #ffffff;
    }}
    .score-label {{
        font-size: 8px;
        font-weight: 700;
        color: #22c55e;
        text-transform: uppercase;
    }}

    .metrics-card {{
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 8px;
        padding: 8px;
        display: flex;
        flex-direction: column;
        gap: 6px;
        font-size: 10px;
    }}
    .metric-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .metric-bar-bg {{
        width: 100%;
        height: 5px;
        background: #1e293b;
        border-radius: 3px;
        overflow: hidden;
        margin-top: 2px;
    }}
    .metric-bar-fill {{
        height: 100%;
        background: linear-gradient(90deg, #eab308, #22c55e);
        border-radius: 3px;
    }}

    .laptop-base {{
        height: 10px;
        background: linear-gradient(180deg, #64748b 0%, #334155 60%, #1e293b 100%);
        border-radius: 0 0 12px 12px;
    }}

    /* SHIELD BADGE */
    .shield-badge-wrapper {{
        position: absolute;
        right: -8px;
        bottom: -15px;
        z-index: 20;
        display: flex;
        flex-direction: column;
        align-items: center;
        filter: drop-shadow(0 12px 25px rgba(0,0,0,0.9));
    }}

    .shield-badge {{
        width: {shield_w};
        background: radial-gradient(circle at 50% 25%, #2a1f06 0%, #120d02 70%, #080601 100%);
        border: 2.5px solid #eab308;
        border-radius: 16px 16px 70px 70px;
        padding: 14px 10px 18px 10px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        box-shadow: 0 0 25px rgba(234, 179, 8, 0.4), inset 0 0 15px rgba(234, 179, 8, 0.25);
    }}

    .shield-big-free {{
        font-size: {shield_free};
        font-weight: 900;
        line-height: 1;
        background: linear-gradient(180deg, #FFFFFF 0%, #F5D061 40%, #E6B325 70%, #A87610 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .shield-no-hidden {{
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1px;
        color: #ffffff;
        margin-top: 3px;
        text-transform: uppercase;
    }}

    .shield-ribbon {{
        margin-top: -10px;
        background: linear-gradient(90deg, #D49B1A 0%, #F5D061 50%, #D49B1A 100%);
        color: #0b0f19;
        font-size: 10px;
        font-weight: 900;
        letter-spacing: 0.8px;
        padding: 5px 14px;
        border-radius: 3px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.6);
        text-transform: uppercase;
        border: 1px solid #FFF3BF;
    }}

    /* BOTTOM CTA */
    .cta-banner {{
        background: #ffffff;
        border-radius: 14px;
        padding: {cta_pad};
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 10px 30px rgba(0,0,0,0.7), 0 0 18px rgba(234, 179, 8, 0.2);
    }}

    .cta-left {{
        display: flex;
        align-items: center;
        gap: 14px;
    }}

    .bullseye-icon {{
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: #0f172a;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .bullseye-inner1 {{
        width: 30px;
        height: 30px;
        border-radius: 50%;
        border: 3px solid #ffffff;
        display: flex;
        align-items: center;
        justify-content: center;
    }}
    .bullseye-dot {{
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: #eab308;
    }}

    .cta-label-book {{
        font-size: {cta_txt_size};
        font-weight: 900;
        color: #0f172a;
        text-transform: uppercase;
    }}

    .cta-label-gold {{
        font-size: {cta_txt_size};
        font-weight: 900;
        color: #d97706;
        text-transform: uppercase;
    }}

    .cta-script {{
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: {cta_txt_size};
        font-weight: 700;
        color: #0f172a;
        margin-left: 4px;
    }}

    .cta-button {{
        background: #0b0f19;
        color: #ffffff;
        padding: {cta_btn_pad};
        border-radius: 50px;
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: {cta_btn_size};
        font-weight: 800;
        border: 1px solid rgba(234, 179, 8, 0.4);
    }}

    .cta-btn-arrow {{
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: linear-gradient(135deg, #F5D061 0%, #D49B1A 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #0b0f19;
        font-weight: 900;
        font-size: 12px;
    }}

    /* FOOTER BAR */
    .footer-bar {{
        display: flex;
        justify-content: space-around;
        align-items: center;
        padding-top: {footer_pad};
        border-top: 1px solid rgba(234, 179, 8, 0.2);
        margin-top: 8px;
    }}

    .footer-item {{
        display: flex;
        align-items: center;
        gap: 10px;
    }}

    .footer-icon-circle {{
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background: rgba(234, 179, 8, 0.1);
        border: 1px solid #d49b1a;
        display: flex;
        align-items: center;
        justify-content: center;
    }}

    .footer-label {{
        font-size: 10px;
        color: #94a3b8;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
    }}

    .footer-val {{
        font-size: 14px;
        font-weight: 800;
        color: #ffffff;
    }}

    .footer-divider {{
        width: 1px;
        height: 22px;
        background: rgba(234, 179, 8, 0.25);
    }}
</style>
</head>
<body>
    <div class="bg-overlay"></div>

    <svg class="golden-trend-bg" viewBox="0 0 500 250" fill="none">
        <path d="M 20 200 L 100 170 L 180 190 L 260 120 L 340 130 L 420 50 L 480 30" stroke="url(#goldGradientLine)" stroke-width="3" stroke-linecap="round"/>
        <polygon points="475,20 495,30 480,45" fill="#f5d061"/>
        <circle cx="100" cy="170" r="4" fill="#f5d061"/>
        <circle cx="180" cy="190" r="4" fill="#f5d061"/>
        <circle cx="260" cy="120" r="4" fill="#f5d061"/>
        <circle cx="340" cy="130" r="4" fill="#f5d061"/>
        <circle cx="420" cy="50" r="5" fill="#f5d061"/>
        <defs>
            <linearGradient id="goldGradientLine" x1="0%" y1="100%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#ca8a04" stop-opacity="0.2"/>
                <stop offset="60%" stop-color="#facc15" stop-opacity="0.8"/>
                <stop offset="100%" stop-color="#fef08a" stop-opacity="1"/>
            </linearGradient>
        </defs>
    </svg>

    <div class="poster-content">
        <div class="header-section">
            <div class="title-block">
                <div class="super-title">{super_title}</div>
                <div class="highlight-free">{highlight_word}</div>
                <div class="main-title">{main_title}</div>
                <div class="sub-title">{sub_title}</div>
            </div>

            <div class="brand-logo-badge">
                <svg class="brand-logo-svg" viewBox="0 0 40 40" fill="none">
                    <polygon points="20,2 38,12 38,28 20,38 2,28 2,12" stroke="#f5d061" stroke-width="2.5" fill="#1e1808"/>
                    <path d="M 14 14 L 26 14 M 20 14 L 20 26 M 15 26 L 20 26" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round"/>
                </svg>
                <div class="brand-name-box">
                    <span class="brand-title">Jaanucorp</span>
                    <span class="brand-subtitle">Corporate Solutions</span>
                </div>
            </div>
        </div>

        <div class="middle-section">
            <div class="checklist-column">
                <div class="tag-badge">{checklist_tag}</div>
                <div class="checklist-rows">
                    {items_html}
                </div>
            </div>

            <div class="laptop-showcase">
                <div class="laptop-container">
                    <div class="laptop-lid">
                        <div class="laptop-screen">
                            <div class="dashboard-header">
                                <span class="dashboard-title">BUSINESS AUDIT OVERVIEW</span>
                                <span style="color:#22c55e; font-weight:700;">● LIVE MONITORED</span>
                            </div>
                            <div class="dashboard-grid">
                                <div class="score-card">
                                    <div style="font-size:9px; color:#94a3b8; font-weight:700;">Overall Score</div>
                                    <div class="score-ring">
                                        <span class="score-num">85%</span>
                                        <span class="score-label">GOOD</span>
                                    </div>
                                    <div style="font-size:8px; color:#cbd5e1; margin-top:1px;">Top 5% in Sector</div>
                                </div>
                                <div class="metrics-card">
                                    <div class="metric-row">
                                        <span style="color:#94a3b8;">Website Speed</span>
                                        <span style="color:#22c55e; font-weight:700;">94 / 100</span>
                                    </div>
                                    <div class="metric-bar-bg"><div class="metric-bar-fill" style="width:94%;"></div></div>

                                    <div class="metric-row" style="margin-top:2px;">
                                        <span style="color:#94a3b8;">SEO Health</span>
                                        <span style="color:#eab308; font-weight:700;">82%</span>
                                    </div>
                                    <div class="metric-bar-bg"><div class="metric-bar-fill" style="width:82%;"></div></div>

                                    <div class="metric-row" style="margin-top:2px;">
                                        <span style="color:#94a3b8;">Backlinks</span>
                                        <span style="color:#38bdf8; font-weight:700;">1,250 ▲ 12%</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="laptop-base"></div>
                </div>

                <div class="shield-badge-wrapper">
                    <div class="shield-badge">
                        <div style="font-size:20px; margin-bottom:2px;">🎁</div>
                        <div class="shield-big-free">{badge_text}</div>
                        <div class="shield-no-hidden">{badge_sub}</div>
                    </div>
                    <div class="shield-ribbon">{badge_ribbon}</div>
                </div>
            </div>
        </div>

        <div>
            <div class="cta-banner">
                <div class="cta-left">
                    <div class="bullseye-icon">
                        <div class="bullseye-inner1">
                            <div class="bullseye-dot"></div>
                        </div>
                    </div>
                    <div class="cta-label-row">
                        <span class="cta-label-book">BOOK YOUR</span>
                        <span class="cta-label-gold">FREE AUDIT</span>
                        <span class="cta-script">{cta_script}</span>
                    </div>
                </div>
                <div class="cta-button">
                    <div class="cta-btn-arrow">➔</div>
                    <span>{cta_btn}</span>
                </div>
            </div>

            <div class="footer-bar">
                <div class="footer-item">
                    <div class="footer-icon-circle">
                        <svg viewBox="0 0 24 24" width="16" height="16" stroke="#f5d061" stroke-width="2" fill="none">
                            <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>
                        </svg>
                    </div>
                    <div class="footer-text-col">
                        <span class="footer-label">CALL US NOW</span>
                        <span class="footer-val">{phone}</span>
                    </div>
                </div>

                <div class="footer-divider"></div>

                <div class="footer-item">
                    <div class="footer-icon-circle">
                        <svg viewBox="0 0 24 24" width="16" height="16" stroke="#f5d061" stroke-width="2" fill="none">
                            <circle cx="12" cy="12" r="10"></circle>
                            <line x1="2" y1="12" x2="22" y2="12"></line>
                            <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
                        </svg>
                    </div>
                    <div class="footer-text-col">
                        <span class="footer-label">VISIT OUR WEBSITE</span>
                        <span class="footer-val">{website}</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>"""
        return self.render_html_to_image(html, output_path, width, height)

    def generate_poster_pack(
        self,
        base_name: str,
        super_title: str = "GET A",
        highlight_word: str = "FREE",
        main_title: str = "BUSINESS AUDIT",
        sub_title: str = "Discover what's stopping your business from growing online.",
        badge_text: str = "100% FREE",
        badge_sub: str = "NO HIDDEN CHARGES",
        badge_ribbon: str = "LIMITED TIME OFFER!",
        checklist_tag: str = "WHAT'S INCLUDED:",
        checklist_items: Optional[List[Dict[str, str]]] = None,
        cta_title: str = "BOOK YOUR FREE AUDIT",
        cta_script: str = "Today!",
        cta_btn: str = "LET'S GROW YOUR BUSINESS",
        output_dir: Optional[Path] = None,
    ) -> Dict[str, str]:
        """Generates the full multi-aspect pack: Portrait, Square, and Landscape."""
        target_dir = output_dir or (Path("media") / datetime.now().strftime("%Y-%m"))
        target_dir.mkdir(parents=True, exist_ok=True)

        portrait_path = target_dir / f"{base_name}_portrait_4x5.png"
        square_path = target_dir / f"{base_name}_square_1x1.png"
        landscape_path = target_dir / f"{base_name}_landscape_16x9.png"

        # 1. Portrait (1080x1350) - 4:5 for Instagram, Facebook, LinkedIn
        self.generate_audit_poster(
            output_path=portrait_path,
            super_title=super_title,
            highlight_word=highlight_word,
            main_title=main_title,
            sub_title=sub_title,
            badge_text=badge_text,
            badge_sub=badge_sub,
            badge_ribbon=badge_ribbon,
            checklist_tag=checklist_tag,
            checklist_items=checklist_items,
            cta_title=cta_title,
            cta_script=cta_script,
            cta_btn=cta_btn,
            width=1080,
            height=1350,
        )

        # 2. Square (1080x1080) - 1:1
        self.generate_audit_poster(
            output_path=square_path,
            super_title=super_title,
            highlight_word=highlight_word,
            main_title=main_title,
            sub_title=sub_title,
            badge_text=badge_text,
            badge_sub=badge_sub,
            badge_ribbon=badge_ribbon,
            checklist_tag=checklist_tag,
            checklist_items=checklist_items,
            cta_title=cta_title,
            cta_script=cta_script,
            cta_btn=cta_btn,
            width=1080,
            height=1080,
        )

        # 3. Landscape (1200x675) - 16:9
        self.generate_audit_poster(
            output_path=landscape_path,
            super_title=super_title,
            highlight_word=highlight_word,
            main_title=main_title,
            sub_title=sub_title,
            badge_text=badge_text,
            badge_sub=badge_sub,
            badge_ribbon=badge_ribbon,
            checklist_tag=checklist_tag,
            checklist_items=checklist_items,
            cta_title=cta_title,
            cta_script=cta_script,
            cta_btn=cta_btn,
            width=1200,
            height=675,
        )

        return {
            "portrait": str(portrait_path),
            "square": str(square_path),
            "landscape": str(landscape_path),
        }

agency_poster_renderer = AgencyPosterRenderer()
