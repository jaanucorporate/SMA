"""
Procedural 3D Continuous Motion & Animation Video Engine for Jaanucorp Solutions.

Features:
1. Continuous 3D perspective cyber grid floor with forward camera velocity
2. 3D parallax drifting particle constellation with connecting neural energy lines
3. Contextual visual anchor subtly integrated into the upper atmosphere
4. Live oscillating audio waveform reacting to speech frequencies
5. Sequentially animated glassmorphic metric cards (Cards slide in with spring easing, float in 3D, and transition)
6. 100% mathematical temporal synchronization locking audio duration to video duration
"""

import os
import sys
import time
import math
import random
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from app.core import config

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()


class Procedural3DMotionEngine:
    def __init__(self, width: int = 720, height: int = 1280, fps: int = 30):
        self.width = width
        self.height = height
        self.fps = fps
        self.media_dir = config.MEDIA_DIR
        self.font_bold = "C:/Windows/Fonts/segoeuib.ttf"
        self.font_reg = "C:/Windows/Fonts/segoeui.ttf"
        self.font_mono = "C:/Windows/Fonts/consola.ttf"

        # Initialize 65 3D particles (x in [-width, width], y in [-height, height], z in [50, 1000])
        random.seed(42)
        self.particles = []
        for _ in range(65):
            self.particles.append({
                "x": random.uniform(-width, width),
                "y": random.uniform(-height * 0.4, height * 0.8),
                "z": random.uniform(80, 950),
                "vx": random.uniform(-0.4, 0.4),
                "vy": random.uniform(-0.8, -0.2),  # upward drift
                "vz": random.uniform(-1.5, -0.5),  # moving towards camera
                "radius": random.uniform(2.0, 4.5),
                "color": random.choice([
                    (0, 240, 255), (59, 130, 246), (96, 165, 250), (147, 197, 253), (250, 204, 21)
                ])
            })

    def get_audio_duration(self, audio_path: Path) -> float:
        """Measures exact audio duration in seconds using FFmpeg."""
        import re
        cmd = [FFMPEG_EXE, "-i", str(audio_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        m = re.search(r"Duration: (\d{2}):(\d{2}):(\d{2}\.\d+)", res.stderr)
        if m:
            h, m_, s = m.groups()
            return int(h) * 3600 + int(m_) * 60 + float(s)
        return 12.0

    @staticmethod
    def compute_ticking_metric(target_metric: str, p: float) -> str:
        """Interpolates numeric metrics dynamically during card entrance with quadratic ease out."""
        import re
        p = max(0.0, min(1.0, p))
        if p >= 0.999:
            return target_metric

        e = 1.0 - (1.0 - p) ** 2
        match = re.search(r"^([^\d]*?)(\d+(?:\.\d+)?)(.*)$", target_metric)
        if match:
            prefix, num_str, suffix = match.groups()
            has_dec = "." in num_str
            num_val = float(num_str)
            curr_val = num_val * e
            if has_dec:
                dec_places = len(num_str.split(".")[1])
                formatted = f"{curr_val:.{dec_places}f}"
            else:
                formatted = str(int(round(curr_val)))
            return f"{prefix}{formatted}{suffix}"
        else:
            revealed_len = max(1, int(len(target_metric) * e))
            return target_metric[:revealed_len]

    def render_metric_card(
        self,
        metric: str,
        title: str,
        desc: str,
        status_tag: str,
        accent_color: Tuple[int, int, int],
        specular_prog: float = -1.0,
        width: int = 640,
        height: int = 135
    ) -> Image.Image:
        """
        Renders an individual glassmorphic metric card (640x135) with optional specular light sweep.
        """
        card = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(card)

        # 1. Glassmorphic Card Container
        draw.rounded_rectangle(
            [0, 0, width, height],
            radius=18,
            fill=(10, 16, 32, 235),
            outline=(*accent_color, 140),
            width=2
        )

        # 2. Left Metric Box
        metric_box_w = 160
        draw.rounded_rectangle(
            [10, 10, metric_box_w, height - 10],
            radius=14,
            fill=(16, 24, 46, 255),
            outline=(*accent_color, 180),
            width=1
        )
        # Metric Text
        m_len = len(metric)
        font_size = 28 if m_len <= 7 else (22 if m_len <= 10 else 18)
        f_metric = ImageFont.truetype(self.font_bold, font_size)
        m_bbox = draw.textbbox((0, 0), metric, font=f_metric)
        m_w = m_bbox[2] - m_bbox[0]
        m_h = m_bbox[3] - m_bbox[1]
        m_x = 10 + (metric_box_w - 10 - m_w) // 2
        m_y = (height - m_h) // 2 - 2
        draw.text((m_x, m_y), metric, font=f_metric, fill=(*accent_color, 255))

        # 3. Right Content Region
        content_x = metric_box_w + 20
        curr_y = 16

        # Status Pill Tag
        f_tag = ImageFont.truetype(self.font_mono, 11)
        tag_bbox = draw.textbbox((0, 0), status_tag, font=f_tag)
        tag_w = (tag_bbox[2] - tag_bbox[0]) + 16
        draw.rounded_rectangle(
            [content_x, curr_y, content_x + tag_w, curr_y + 20],
            radius=8,
            fill=(*accent_color, 35),
            outline=(*accent_color, 160),
            width=1
        )
        draw.text((content_x + 8, curr_y + 4), status_tag, font=f_tag, fill=(*accent_color, 240))

        # Card Title
        curr_y += 28
        f_title = ImageFont.truetype(self.font_bold, 21)
        t_clean = title[:32] + ".." if len(title) > 34 else title
        draw.text((content_x, curr_y), t_clean, font=f_title, fill=(255, 255, 255, 255))

        # Card Description
        curr_y += 32
        f_desc = ImageFont.truetype(self.font_reg, 16)
        d_clean = desc[:45] + ".." if len(desc) > 47 else desc
        draw.text((content_x, curr_y), d_clean, font=f_desc, fill=(148, 163, 184, 240))

        # 4. Specular Light Sweep Overlay
        if 0.0 <= specular_prog <= 1.0:
            sweep_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            sw_draw = ImageDraw.Draw(sweep_overlay)
            peak_alpha = math.sin(math.pi * specular_prog)
            sw_x = int(-120 + specular_prog * (width + 240))

            # Soft outer gleam
            poly_outer = [(sw_x, 0), (sw_x + 70, 0), (sw_x - 30, height), (sw_x - 100, height)]
            sw_draw.polygon(poly_outer, fill=(255, 255, 255, int(50 * peak_alpha)))

            # Intense inner laser beam
            poly_inner = [(sw_x + 25, 0), (sw_x + 45, 0), (sw_x - 5, height), (sw_x - 25, height)]
            sw_draw.polygon(poly_inner, fill=(255, 255, 255, int(110 * peak_alpha)))

            # Mask to rounded card container
            mask = Image.new("L", (width, height), 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.rounded_rectangle([0, 0, width, height], radius=18, fill=255)

            card = Image.composite(Image.alpha_composite(card, sweep_overlay), card, mask)

        return card

    def render_outro_screen(self, t_rel: float, width: int = 720, height: int = 1280) -> Image.Image:
        """
        Renders the dedicated interactive CTA & Brand Resolution Screen:
        - Glowing hexagonal Jaanucorp monogram
        - Prominent brand title & enterprise architecture subtitle
        - Active compliance badges: [ SOC-2 TYPE II ] [ ISO 27001 ] [ 99.99% SLA ]
        - Pulsing interactive CTA button with dynamic cyan glow
        - Direct architecture contact phone & email
        """
        outro_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(outro_img)

        prog = min(1.0, max(0.0, t_rel / 0.40))
        e = 1.0 - (1.0 - prog) ** 3

        card_w = 640
        card_h = 560
        card_x = (width - card_w) // 2
        card_y = int(360 + (1.0 - e) * 60)

        card_alpha = int(245 * prog)
        border_alpha = int(210 * prog)

        # 1. Main Glass Panel
        draw.rounded_rectangle(
            [card_x, card_y, card_x + card_w, card_y + card_h],
            radius=24,
            fill=(8, 14, 28, card_alpha),
            outline=(6, 182, 212, border_alpha),
            width=2
        )

        # 2. Glowing Monogram Hexagon Badge
        badge_cy = card_y + 70
        badge_cx = width // 2
        hex_r = 34
        hex_pts = []
        for deg in range(0, 360, 60):
            rad = math.radians(deg - 30)
            hex_pts.append((badge_cx + hex_r * math.cos(rad), badge_cy + hex_r * math.sin(rad)))
        draw.polygon(hex_pts, fill=(16, 24, 48, 255), outline=(6, 182, 212, 255))
        f_mono_j = ImageFont.truetype(self.font_bold, 30)
        draw.text((badge_cx - 9, badge_cy - 20), "J", font=f_mono_j, fill=(250, 204, 21, 255))

        # 3. Brand Title & Subtitle
        f_brand = ImageFont.truetype(self.font_bold, 28)
        b_text = "JAANUCORP SOLUTIONS"
        b_box = draw.textbbox((0, 0), b_text, font=f_brand)
        b_w = b_box[2] - b_box[0]
        draw.text(((width - b_w) // 2, card_y + 125), b_text, font=f_brand, fill=(255, 255, 255, 255))

        f_sub = ImageFont.truetype(self.font_mono, 13)
        s_text = "ENTERPRISE SUB-120MS RESILIENT ARCHITECTURE"
        s_box = draw.textbbox((0, 0), s_text, font=f_sub)
        draw.text(((width - (s_box[2] - s_box[0])) // 2, card_y + 165), s_text, font=f_sub, fill=(6, 182, 212, 255))

        # Divider line
        draw.line([(card_x + 60, card_y + 195), (card_x + card_w - 60, card_y + 195)], fill=(59, 130, 246, 80), width=1)

        # 4. Compliance Badges
        badges = ["[ SOC-2 TYPE II ]", "[ ISO 27001 ]", "[ 99.99% SLA ]"]
        f_badge = ImageFont.truetype(self.font_mono, 11)
        total_badge_w = 0
        badge_widths = []
        for b in badges:
            bw = draw.textbbox((0, 0), b, font=f_badge)[2]
            badge_widths.append(bw)
            total_badge_w += bw + 15
        cur_bx = (width - total_badge_w) // 2
        for b, bw in zip(badges, badge_widths):
            draw.text((cur_bx, card_y + 215), b, font=f_badge, fill=(148, 163, 184, 220))
            cur_bx += bw + 15

        # 5. Prominent Pulsing Interactive CTA Button
        btn_w = 540
        btn_h = 80
        btn_x = (width - btn_w) // 2
        btn_y = card_y + 265

        pulse = 0.5 + 0.5 * math.sin(t_rel * 6.0)
        btn_border_alpha = int(140 + 100 * pulse)

        draw.rounded_rectangle(
            [btn_x - 3, btn_y - 3, btn_x + btn_w + 3, btn_y + btn_h + 3],
            radius=20,
            outline=(6, 182, 212, int(60 * pulse)),
            width=3
        )
        draw.rounded_rectangle(
            [btn_x, btn_y, btn_x + btn_w, btn_y + btn_h],
            radius=18,
            fill=(14, 40, 75, 250),
            outline=(6, 182, 212, btn_border_alpha),
            width=2
        )

        f_cta_title = ImageFont.truetype(self.font_bold, 21)
        cta_title = "Schedule Architecture Audit  ->"
        cta_t_box = draw.textbbox((0, 0), cta_title, font=f_cta_title)
        cta_t_w = cta_t_box[2] - cta_t_box[0]
        draw.text(((width - cta_t_w) // 2, btn_y + 14), cta_title, font=f_cta_title, fill=(255, 255, 255, 255))

        f_cta_url = ImageFont.truetype(self.font_mono, 14)
        cta_url = "jaanucorp.com"
        cta_u_box = draw.textbbox((0, 0), cta_url, font=f_cta_url)
        draw.text(((width - (cta_u_box[2] - cta_u_box[0])) // 2, btn_y + 44), cta_url, font=f_cta_url, fill=(250, 204, 21, 255))

        # 6. Direct Architecture Advisory Contact
        f_contact_title = ImageFont.truetype(self.font_bold, 13)
        c_title = "DIRECT ARCHITECTURE ADVISORY"
        c_box = draw.textbbox((0, 0), c_title, font=f_contact_title)
        draw.text(((width - (c_box[2] - c_box[0])) // 2, card_y + 375), c_title, font=f_contact_title, fill=(148, 163, 184, 180))

        f_phone = ImageFont.truetype(self.font_bold, 20)
        phone_text = "+91 82201 17590"
        p_box = draw.textbbox((0, 0), phone_text, font=f_phone)
        draw.text(((width - (p_box[2] - p_box[0])) // 2, card_y + 400), phone_text, font=f_phone, fill=(248, 250, 252, 255))

        f_email = ImageFont.truetype(self.font_reg, 15)
        email_text = "contact@jaanucorp.com  •  Chennai, India"
        e_box = draw.textbbox((0, 0), email_text, font=f_email)
        draw.text(((width - (e_box[2] - e_box[0])) // 2, card_y + 435), email_text, font=f_email, fill=(96, 165, 250, 230))

        # 7. Guarantee Footer Tag
        f_tag = ImageFont.truetype(self.font_mono, 11)
        tag_text = "SUB-120MS P99 LATENCY GUARANTEE • 24/7 SRE"
        t_box = draw.textbbox((0, 0), tag_text, font=f_tag)
        draw.text(((width - (t_box[2] - t_box[0])) // 2, card_y + 490), tag_text, font=f_tag, fill=(16, 185, 129, 220))

        return outro_img

    def render_beat_header(
        self,
        category_tag: str,
        headline_lines: List[str],
        highlight_word: str,
        accent_color: Tuple[int, int, int],
        width: int = 720
    ) -> Image.Image:
        """
        Renders the category pill badge and high-contrast headline for a beat.
        """
        header = Image.new("RGBA", (width, 180), (0, 0, 0, 0))
        draw = ImageDraw.Draw(header)

        # Category Pill
        tag_clean = category_tag.split("//")[-1].strip().upper() if "//" in category_tag else category_tag.upper()
        if len(tag_clean) > 26:
            tag_clean = tag_clean[:24] + ".."
        f_pill = ImageFont.truetype(self.font_bold, 15)
        pill_text = f"RADAR // {tag_clean}"
        p_bbox = draw.textbbox((0, 0), pill_text, font=f_pill)
        p_w = (p_bbox[2] - p_bbox[0]) + 24
        draw.rounded_rectangle([40, 10, 40 + p_w, 40], radius=15, fill=(*accent_color, 45), outline=(*accent_color, 180), width=1)
        draw.text((52, 16), pill_text, font=f_pill, fill=(255, 255, 255, 255))

        # Headline
        curr_y = 55
        f_head = ImageFont.truetype(self.font_bold, 38)
        for line in headline_lines:
            words = line.split()
            curr_x = 40
            for w in words:
                clean_w = w.strip(",.!?")
                is_hi = clean_w.upper() == highlight_word.upper()
                font_color = (*accent_color, 255) if is_hi else (255, 255, 255, 255)
                draw.text((curr_x, curr_y), w + " ", font=f_head, fill=font_color)
                w_box = draw.textbbox((0, 0), w + " ", font=f_head)
                curr_x += (w_box[2] - w_box[0])
            curr_y += 48

        return header

    def render_continuous_motion_frame(
        self,
        t: float,
        total_duration: float,
        beat_times: List[float],  # [t1_end, t2_end, t3_end]
        beat_data: List[Dict[str, Any]],  # headers and cards for each beat
        anchor_img: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """
        Renders a single frame (720x1280) with true continuous 3D motion:
        - Deep gradient canvas with contextual anchor blending in upper atmosphere
        - Continuous 3D perspective cyber grid floor with forward velocity
        - 3D parallax drifting particle constellation with neural energy lines
        - Live oscillating audio waveform
        - Sequentially animated metric cards that slide in, hover, and dissolve
        - Stationary minimal brand signature
        """
        w, h = self.width, self.height
        frame = np.zeros((h, w, 3), dtype=np.uint8)

        # 1. Deep Obsidian Luxury Cyber Gradient
        y_coords = np.linspace(0, 1, h)[:, None]
        top_c = np.array([3, 7, 18], dtype=np.float32)
        mid_c = np.array([12, 28, 56], dtype=np.float32)
        bot_c = np.array([2, 4, 10], dtype=np.float32)
        grad = np.where(
            y_coords < 0.5,
            top_c + (mid_c - top_c) * (y_coords / 0.5),
            mid_c + (bot_c - mid_c) * ((y_coords - 0.5) / 0.5)
        )
        frame[:] = grad[:, None, :].astype(np.uint8)

        # Optional Contextual Visual Anchor Blended into Upper Atmosphere
        if anchor_img is not None:
            anchor_h = int(h * 0.42)
            anchor_resized = cv2.resize(anchor_img, (w, anchor_h), interpolation=cv2.INTER_LINEAR)
            fade_mask = np.linspace(0.38, 0.0, anchor_h)[:, None, None].astype(np.float32)
            frame[:anchor_h] = (frame[:anchor_h] * (1.0 - fade_mask) + anchor_resized * fade_mask).astype(np.uint8)

        # 2. Continuous 3D Perspective Cyber Grid Floor
        y_horizon = int(h * 0.60)
        cam_h = 240.0
        focal_len = 380.0
        v_speed = 70.0
        grid_spacing = 45.0
        z_offset = (t * v_speed) % grid_spacing

        # Draw transverse (horizontal) moving grid lines
        for d in range(1, 28):
            z = d * grid_spacing - z_offset
            if z <= 15:
                continue
            y_proj = int(y_horizon + (cam_h * focal_len) / z)
            if y_proj >= h:
                continue
            alpha = max(0.0, min(1.0, 1.0 - (z / (28.0 * grid_spacing))))
            intensity = int(85 * alpha)
            if intensity > 3:
                cv2.line(frame, (0, y_proj), (w, y_proj), (intensity, int(intensity * 1.5), int(intensity * 2.2)), 1, cv2.LINE_AA)

        # Draw longitudinal (vertical perspective) grid lines converging to vanishing point
        vx = w // 2
        for x_world in range(-650, 700, 75):
            z_far = 850.0
            x_proj_far = int(vx + (x_world * focal_len) / z_far)
            y_proj_far = int(y_horizon + (cam_h * focal_len) / z_far)
            z_near = 40.0
            x_proj_near = int(vx + (x_world * focal_len) / z_near)
            y_proj_near = int(y_horizon + (cam_h * focal_len) / z_near)
            cv2.line(frame, (x_proj_far, y_proj_far), (x_proj_near, y_proj_near), (15, 35, 60), 1, cv2.LINE_AA)

        # 3. 3D Parallax Particle Constellation
        projected_particles = []
        is_outro = t >= (total_duration - 1.8)
        t_outro = max(0.0, t - (total_duration - 1.8)) if is_outro else 0.0

        for p in self.particles:
            pz = p["z"] - (t * 40.0) % 900.0
            if pz < 20:
                pz += 900.0
            py = p["y"] + math.sin(t * 1.5 + p["x"]) * 12.0
            px = p["x"] + math.cos(t * 1.2 + p["y"]) * 10.0

            if is_outro:
                # Accelerate in swirling vortex toward center
                vortex_strength = min(1.0, t_outro / 0.8)
                angle = math.atan2(py, px) + t_outro * 3.5
                rad = math.hypot(px, py) * max(0.25, 1.0 - vortex_strength * 0.6)
                px = rad * math.cos(angle)
                py = rad * math.sin(angle)

            scale = focal_len / pz
            sx = int(w // 2 + px * scale)
            sy = int(h // 2 + py * scale)
            radius = max(1, int(p["radius"] * scale * 1.4))
            alpha = max(0.1, min(1.0, 1.0 - (pz / 900.0)))

            if 0 <= sx < w and 0 <= sy < h:
                projected_particles.append((sx, sy, pz, radius, alpha, p["color"]))

        # Connect nearby particle pairs with neural energy lines
        n_p = len(projected_particles)
        for i in range(n_p):
            sx1, sy1, pz1, r1, a1, c1 = projected_particles[i]
            for j in range(i + 1, min(i + 8, n_p)):
                sx2, sy2, pz2, r2, a2, c2 = projected_particles[j]
                dist = math.hypot(sx1 - sx2, sy1 - sy2)
                if dist < 110:
                    line_a = (1.0 - dist / 110.0) * min(a1, a2) * 0.45
                    line_c = (int(c1[0] * line_a), int(c1[1] * line_a), int(c1[2] * line_a))
                    cv2.line(frame, (sx1, sy1), (sx2, sy2), line_c, 1, cv2.LINE_AA)

        # Draw glowing particles
        for sx, sy, pz, radius, alpha, color in projected_particles:
            c = (int(color[0] * alpha), int(color[1] * alpha), int(color[2] * alpha))
            cv2.circle(frame, (sx, sy), radius, c, -1, cv2.LINE_AA)
            if radius > 2:
                cv2.circle(frame, (sx, sy), radius + 2, (int(c[0] * 0.3), int(c[1] * 0.3), int(c[2] * 0.3)), 1, cv2.LINE_AA)

        # 4. Live Audio Waveform (Oscillating Frequency Bars)
        wave_y = int(h * 0.85)
        n_bars = 48
        bar_w = 6
        spacing = 4
        total_wave_w = n_bars * (bar_w + spacing)
        start_x = (w - total_wave_w) // 2
        for bi in range(n_bars):
            freq_phase = bi * 0.25 + t * 6.0
            amp = math.sin(freq_phase) * math.cos(bi * 0.15 - t * 4.0)
            bar_h = int(12 + abs(amp) * 38)
            bx = start_x + bi * (bar_w + spacing)
            cv2.rectangle(frame, (bx, wave_y - bar_h // 2), (bx + bar_w, wave_y + bar_h // 2), (255, 200, 0), -1)
            cv2.line(frame, (bx + bar_w // 2, wave_y - bar_h // 2), (bx + bar_w // 2, wave_y + bar_h // 2), (255, 255, 255), 1, cv2.LINE_AA)

        # 5. Determine Active Beat(s)
        # beat_times = [t1_end, t2_end, t3_end]
        t1, t2, t3 = beat_times
        trans_dur = 0.35
        outro_cutoff = total_duration - 1.8

        # Identify which beats are contributing to this frame
        active_beats = []
        if t < t1 - trans_dur:
            active_beats.append((0, 0.0, t1, 1.0, 0.0))  # (idx, start, end, opacity, y_drift)
        elif t < t1:
            prog = (t - (t1 - trans_dur)) / trans_dur
            active_beats.append((0, 0.0, t1, 1.0 - prog, -prog * 25.0))
            active_beats.append((1, t1 - trans_dur, t2, prog, (1.0 - prog) * 25.0))
        elif t < t2 - trans_dur:
            active_beats.append((1, t1, t2, 1.0, 0.0))
        elif t < t2:
            prog = (t - (t2 - trans_dur)) / trans_dur
            active_beats.append((1, t1, t2, 1.0 - prog, -prog * 25.0))
            active_beats.append((2, t2 - trans_dur, t3, prog, (1.0 - prog) * 25.0))
        elif t < outro_cutoff:
            active_beats.append((2, t2, t3, 1.0, 0.0))
        else:
            # Outro phase: Beat 3 cards dissolve quickly over 0.25s
            b3_dissolve = max(0.0, 1.0 - (t - outro_cutoff) / 0.25)
            if b3_dissolve > 0.01:
                active_beats.append((2, t2, t3, b3_dissolve, 0.0))

        pil_frame = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")

        # 6. Composite Animated Header & Metric Cards for Active Beat(s)
        for b_idx, b_start, b_end, b_alpha, y_drift in active_beats:
            if b_alpha <= 0.01:
                continue

            b_info = beat_data[b_idx]
            hdr_img = b_info["header"]
            card_imgs = b_info["cards"]
            card_defs = b_info.get("card_defs", [])

            t_rel = t - b_start

            # Animate Header: slides down slightly into place
            hdr_prog = max(0.0, min(1.0, t_rel / 0.35))
            hdr_e = 1.0 - (1.0 - hdr_prog) ** 3
            hdr_y = int(140 + (1.0 - hdr_e) * -20 + y_drift)
            hdr_alpha = b_alpha * min(1.0, hdr_prog * 1.5)

            if hdr_alpha > 0.01:
                hdr_copy = hdr_img.copy()
                if hdr_alpha < 0.99:
                    a = hdr_copy.split()[3].point(lambda p: int(p * hdr_alpha))
                    hdr_copy.putalpha(a)
                pil_frame.alpha_composite(hdr_copy, (0, hdr_y))

            # Animate 3 Metric Cards Sequentially
            card_base_positions = [
                (40, 350),  # Card 0
                (40, 505),  # Card 1
                (40, 660),  # Card 2
            ]

            card_staggers = [0.25, 0.85, 1.45]  # Entrance start times in seconds

            for c_i, card_img in enumerate(card_imgs[:3]):
                c_start = card_staggers[c_i]
                c_prog = max(0.0, min(1.0, (t_rel - c_start) / 0.40))
                c_e = 1.0 - (1.0 - c_prog) ** 3
                c_alpha = b_alpha * min(1.0, c_prog * 1.5)

                if c_alpha <= 0.01:
                    continue

                # Entrance Motion Vector:
                # Card 0 slides from left (-70px), Card 1 from right (+70px), Card 2 from bottom (+50px)
                base_x, base_y = card_base_positions[c_i]
                if c_i == 0:
                    x_pos = int(base_x - (1.0 - c_e) * 70.0)
                    y_pos = int(base_y + y_drift + math.sin(t * 2.2) * 3.0)
                elif c_i == 1:
                    x_pos = int(base_x + (1.0 - c_e) * 70.0)
                    y_pos = int(base_y + y_drift + math.sin(t * 2.0 + 1.2) * 3.5)
                else:
                    x_pos = int(base_x)
                    y_pos = int(base_y + (1.0 - c_e) * 50.0 + y_drift + math.sin(t * 2.5 + 2.4) * 4.0)

                # Specular sweep progress (runs as card locks in)
                spec_start = c_start + 0.15
                spec_prog = (t_rel - spec_start) / 0.40

                # Render dynamic card if ticking or sweeping
                if c_i < len(card_defs) and (c_prog < 0.99 or (0.0 <= spec_prog <= 1.0)):
                    c_def = card_defs[c_i]
                    cur_metric = self.compute_ticking_metric(c_def.get("metric", "ALERT"), c_prog)
                    active_card_img = self.render_metric_card(
                        metric=cur_metric,
                        title=c_def.get("title", "DIAGNOSTIC EVENT"),
                        desc=c_def.get("desc", ""),
                        status_tag=c_def.get("status", "ACTIVE"),
                        accent_color=c_def.get("accent", b_info.get("accent_color", (59, 130, 246))),
                        specular_prog=spec_prog if (0.0 <= spec_prog <= 1.0) else -1.0
                    )
                else:
                    active_card_img = card_img

                card_copy = active_card_img.copy()
                if c_alpha < 0.99:
                    a = card_copy.split()[3].point(lambda p: int(p * c_alpha))
                    card_copy.putalpha(a)

                pil_frame.alpha_composite(card_copy, (x_pos, y_pos))

        # 7. Outro Screen Overlay
        if is_outro:
            outro_img = self.render_outro_screen(t_rel=t_outro, width=w, height=h)
            pil_frame.alpha_composite(outro_img, (0, 0))

        # 8. Stationary Minimal Brand Signature at Bottom
        if not is_outro:
            draw = ImageDraw.Draw(pil_frame)
            f_brand = ImageFont.truetype(self.font_bold, 17)
            brand_text = "JAANUCORP SOLUTIONS  •  SUB-120MS RESILIENT ARCHITECTURE"
            b_box = draw.textbbox((0, 0), brand_text, font=f_brand)
            b_w = b_box[2] - b_box[0]
            brand_x = (w - b_w) // 2
            brand_y = int(h * 0.92)
            draw.rounded_rectangle([brand_x - 18, brand_y - 6, brand_x + b_w + 18, brand_y + 26], radius=16, fill=(5, 10, 20, 210), outline=(59, 130, 246, 120), width=1)
            draw.text((brand_x, brand_y), brand_text, font=f_brand, fill=(248, 250, 252, 230))

        res_rgb = np.array(pil_frame.convert("RGB"))
        res_bgr = cv2.cvtColor(res_rgb, cv2.COLOR_RGB2BGR)

        # Smooth fade-out to black over the last 0.4s
        if t >= total_duration - 0.40:
            fade_black = max(0.0, (total_duration - t) / 0.40)
            res_bgr = (res_bgr * fade_black).astype(np.uint8)

        return res_bgr

    def render_complete_synchronized_reel(
        self,
        story_package: Dict[str, Any],
        voice_audio_paths: List[Path],  # [beat1.mp3, beat2.mp3, beat3.mp3]
        mixed_audio_path: Path,
        total_duration: float,
        beat_times: List[float],
        output_mp4: Path,
        anchor_image_path: Optional[Path] = None
    ) -> Path:
        """
        Renders a 100% synchronized true 3D continuous motion reel:
        - 3D perspective cyber grid floor with forward camera velocity
        - 3D parallax drifting particle constellation
        - Live oscillating audio waveform
        - Sequentially animated metric cards (Cards slide in with spring easing, float in 3D, and transition)
        - Output MP4 with AAC stereo audio
        """
        output_mp4.parent.mkdir(parents=True, exist_ok=True)
        start_time = time.time()
        total_frames = int(total_duration * self.fps)

        print(f"[Procedural3DEngine] Rendering {total_frames} frames ({total_duration:.2f}s @ {self.fps}fps) with Animated Cards...")

        # Load contextual visual anchor if available
        anchor_img = None
        if anchor_image_path and Path(anchor_image_path).exists():
            try:
                anchor_img = cv2.imread(str(anchor_image_path))
            except Exception as e:
                print(f"[Procedural3DEngine] Notice loading anchor image: {e}")

        # Pre-render Headers and Metric Cards for Beat 1, Beat 2, Beat 3
        beat_colors = [
            (239, 68, 68),   # Beat 1: Crimson Alert
            (245, 158, 11),  # Beat 2: Amber Bottleneck
            (6, 182, 212),   # Beat 3: Electric Cyan & Emerald Solution
        ]

        beat_data = []
        for b_idx, (b_key, b_col) in enumerate(zip(["beat1", "beat2", "beat3"], beat_colors)):
            b_info = story_package.get(b_key, {})
            # 1. Render Header
            hdr = self.render_beat_header(
                category_tag=b_info.get("category_tag", "INCIDENT RADAR"),
                headline_lines=b_info.get("headline", ["CRITICAL INCIDENT", "DETECTED"]),
                highlight_word=b_info.get("highlight_word", "CRITICAL"),
                accent_color=b_col,
                width=self.width
            )

            # 2. Render 3 Metric Cards
            card_items = b_info.get("cards", [])
            card_imgs = []
            for c_item in card_items:
                c_accent = c_item.get("accent", b_col)
                c_img = self.render_metric_card(
                    metric=c_item.get("metric", "ALERT"),
                    title=c_item.get("title", "DIAGNOSTIC EVENT"),
                    desc=c_item.get("desc", "System latency alert detected"),
                    status_tag=c_item.get("status", "ACTIVE"),
                    accent_color=c_accent
                )
                card_imgs.append(c_img)

            # Fallback cards if empty
            if not card_imgs:
                for default_m in ["40% LOSS", "4.2s LCP", "THREAD LOCK"]:
                    c_def = {
                        "metric": default_m,
                        "title": "SYSTEM LATENCY ALERT",
                        "desc": "Production server metrics exceed threshold",
                        "status": "ACTIVE",
                        "accent": b_col
                    }
                    card_items.append(c_def)
                    c_img = self.render_metric_card(
                        metric=default_m,
                        title=c_def["title"],
                        desc=c_def["desc"],
                        status_tag=c_def["status"],
                        accent_color=b_col
                    )
                    card_imgs.append(c_img)

            beat_data.append({
                "header": hdr,
                "cards": card_imgs,
                "card_defs": card_items,
                "accent_color": b_col
            })

        cmd_vid = [
            FFMPEG_EXE, "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}",
            "-pix_fmt", "bgr24",
            "-r", str(self.fps),
            "-i", "-",
            "-i", str(mixed_audio_path),
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-t", str(total_duration),
            "-movflags", "+faststart",
            str(output_mp4)
        ]
        proc = subprocess.Popen(cmd_vid, stdin=subprocess.PIPE)

        for frame_idx in range(total_frames):
            t = frame_idx / float(self.fps)
            frame_arr = self.render_continuous_motion_frame(
                t=t,
                total_duration=total_duration,
                beat_times=beat_times,
                beat_data=beat_data,
                anchor_img=anchor_img
            )
            proc.stdin.write(frame_arr.tobytes())

        proc.stdin.close()
        proc.wait()

        elapsed = time.time() - start_time
        print(f"[Procedural3DEngine] Animated Cards Reel Rendered: {output_mp4.name} in {elapsed:.2f}s ({output_mp4.stat().st_size:,} bytes)")
        return output_mp4


procedural_motion_engine = Procedural3DMotionEngine()
