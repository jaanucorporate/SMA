"""
Voiceover AI Service for Jaanucorp Solutions.
Generates human-like, high-authority neural voiceovers using Microsoft Edge TTS:
- Natural Indian English executive voices (en-IN-PrabhatNeural, en-IN-NeerjaExpressiveNeural)
- Broadcast audio mixing with ducked cinematic ambient background music (-18dB)
- Procedural Micro-SFX Sound Design (Sub-impact, swooshes, bell chime, brand outro)
- Precise temporal synchronization for 10-18 second short-form Reels & Shorts
"""

import os
import sys
import asyncio
import subprocess
import math
import wave
import struct
import random
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import edge_tts
import imageio_ffmpeg
import numpy as np

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from app.core import config


class VoiceService:
    def __init__(self, default_voice: str = "en-IN-PrabhatNeural", default_rate: str = "+5%"):
        self.default_voice = default_voice
        self.default_rate = default_rate
        self.ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        self.media_dir = config.MEDIA_DIR
        self.sfx_dir = Path("assets/sfx")
        self._ensure_sfx_library()

    def _ensure_sfx_library(self):
        """Generates studio-quality procedural micro-SFX if not present."""
        self.sfx_dir.mkdir(parents=True, exist_ok=True)
        sr = 44100

        def write_wav(filename: Path, samples: List[float]):
            with wave.open(str(filename), "w") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                raw = b"".join(struct.pack("<h", max(-32767, min(32767, int(s * 32767)))) for s in samples)
                wf.writeframes(raw)

        # 1. Sub Impact (45Hz deep bass drop, 0.6s)
        sub_p = self.sfx_dir / "sub_impact.wav"
        if not sub_p.exists():
            n = int(sr * 0.6)
            s = [math.sin(2 * math.pi * (80.0 - 45.0 * (i / n)) * (i / sr)) * math.exp(-(i / sr) * 5.5) * 0.95 for i in range(n)]
            write_wav(sub_p, s)

        # 2. Swoosh (Filtered noise sweep, 0.22s)
        sw_p = self.sfx_dir / "swoosh.wav"
        if not sw_p.exists():
            n = int(sr * 0.22)
            s = [random.uniform(-1, 1) * ((math.sin(math.pi * (i / sr) / 0.22)) ** 2) * math.sin(2 * math.pi * 950 * (i / sr)) * 0.65 for i in range(n)]
            write_wav(sw_p, s)

        # 3. High-Tech Chime (Harmonic bell chime at 1200Hz + 2400Hz, 0.5s)
        ch_p = self.sfx_dir / "chime.wav"
        if not ch_p.exists():
            n = int(sr * 0.5)
            s = [(0.6 * math.sin(2 * math.pi * 1200 * (i / sr)) + 0.4 * math.sin(2 * math.pi * 2400 * (i / sr))) * math.exp(-(i / sr) * 6.0) * 0.8 for i in range(n)]
            write_wav(ch_p, s)

        # 4. Brand Outro (Resonant cyber major chord: C5 523Hz + G5 784Hz + C6 1046Hz, 1.4s)
        out_p = self.sfx_dir / "brand_outro.wav"
        if not out_p.exists():
            n = int(sr * 1.4)
            s = [(0.45 * math.sin(2 * math.pi * 523.25 * (i / sr)) + 0.35 * math.sin(2 * math.pi * 783.99 * (i / sr)) + 0.20 * math.sin(2 * math.pi * 1046.50 * (i / sr))) * math.exp(-(i / sr) * 2.5) * 0.9 for i in range(n)]
            write_wav(out_p, s)

    def _load_wav_samples(self, path: Path) -> np.ndarray:
        with wave.open(str(path), "r") as wf:
            n_frames = wf.getnframes()
            data = wf.readframes(n_frames)
            return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32767.0

    def generate_composite_sfx_track(
        self,
        total_duration: float,
        t1_end: float,
        t2_end: float,
        outro_start: float,
        output_path: Path
    ) -> Path:
        """
        Creates a precisely timed composite SFX audio track:
        - Beat 1 start: sub_impact
        - Card entrances: swoosh
        - Beat 3 start: chime
        - Outro start: brand_outro
        """
        sr = 44100
        n_samples = int(math.ceil(total_duration * sr))
        mix_buffer = np.zeros(n_samples, dtype=np.float32)

        sub_samples = self._load_wav_samples(self.sfx_dir / "sub_impact.wav")
        swoosh_samples = self._load_wav_samples(self.sfx_dir / "swoosh.wav")
        chime_samples = self._load_wav_samples(self.sfx_dir / "chime.wav")
        outro_samples = self._load_wav_samples(self.sfx_dir / "brand_outro.wav")

        events = [
            (0.10, sub_samples, 0.85),
            (0.25, swoosh_samples, 0.55),
            (0.85, swoosh_samples, 0.55),
            (1.45, swoosh_samples, 0.55),
            (t1_end + 0.25, swoosh_samples, 0.55),
            (t1_end + 0.85, swoosh_samples, 0.55),
            (t1_end + 1.45, swoosh_samples, 0.55),
            (t2_end, chime_samples, 0.70),
            (t2_end + 0.25, swoosh_samples, 0.55),
            (t2_end + 0.85, swoosh_samples, 0.55),
            (t2_end + 1.45, swoosh_samples, 0.55),
            (outro_start, outro_samples, 0.90),
        ]

        for timestamp_sec, sfx_arr, vol in events:
            start_idx = int(timestamp_sec * sr)
            if start_idx >= n_samples:
                continue
            end_idx = min(n_samples, start_idx + len(sfx_arr))
            copy_len = end_idx - start_idx
            mix_buffer[start_idx:end_idx] += sfx_arr[:copy_len] * vol

        np.clip(mix_buffer, -0.98, 0.98, out=mix_buffer)

        with wave.open(str(output_path), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            int_data = (mix_buffer * 32767).astype(np.int16)
            wf.writeframes(int_data.tobytes())

        return output_path

    async def _generate_audio_async(self, text: str, output_path: Path, voice: Optional[str] = None, rate: Optional[str] = None):
        target_voice = voice or self.default_voice
        target_rate = rate or self.default_rate
        communicate = edge_tts.Communicate(text, voice=target_voice, rate=target_rate)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        await communicate.save(str(output_path))

    def generate_voiceover(self, text: str, output_path: Path, voice: Optional[str] = None, rate: Optional[str] = None) -> Path:
        """Synthesizes human neural voiceover from text."""
        print(f"[VoiceService] Synthesizing human voiceover ({len(text.split())} words, voice: {voice or self.default_voice})...")
        asyncio.run(self._generate_audio_async(text, output_path, voice, rate))
        print(f"[VoiceService] Voiceover generated: {output_path.name} ({output_path.stat().st_size:,} bytes)")
        return output_path

    def get_audio_duration(self, audio_path: Path) -> float:
        """Measures exact audio duration in seconds using FFmpeg."""
        import re
        cmd = [self.ffmpeg_exe, "-i", str(audio_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        m = re.search(r"Duration: (\d{2}):(\d{2}):(\d{2}\.\d+)", res.stderr)
        if m:
            h, m_, s = m.groups()
            return int(h) * 3600 + int(m_) * 60 + float(s)
        return 12.0

    def generate_synchronized_3beat_audio(
        self,
        b1_text: str,
        b2_text: str,
        b3_text: str,
        output_dir: Path,
        timestamp_str: str,
        voice: Optional[str] = None,
        rate: Optional[str] = None,
        bgm_path: Optional[Path] = None,
        tail_padding: float = 2.0
    ) -> Dict[str, Any]:
        """
        Synthesizes 3 separate neural speech tracks for Beat 1, Beat 2, Beat 3,
        measures each exact duration, synthesizes micro-SFX audio track, and
        mixes with ducked ambient BGM.
        Guarantees total video duration = sum of speech + tail_padding.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        p1 = output_dir / f"voice_b1_{timestamp_str}.mp3"
        p2 = output_dir / f"voice_b2_{timestamp_str}.mp3"
        p3 = output_dir / f"voice_b3_{timestamp_str}.mp3"

        self.generate_voiceover(b1_text, p1, voice=voice, rate=rate)
        self.generate_voiceover(b2_text, p2, voice=voice, rate=rate)
        self.generate_voiceover(b3_text, p3, voice=voice, rate=rate)

        d1 = self.get_audio_duration(p1)
        d2 = self.get_audio_duration(p2)
        d3 = self.get_audio_duration(p3)

        t1_end = d1 + 0.1
        t2_end = t1_end + d2 + 0.1
        total_duration = t2_end + d3 + tail_padding
        outro_start = t2_end + d3 + 0.15

        # Generate Synchronized Micro-SFX Composite Track
        sfx_track_path = output_dir / f"sfx_track_{timestamp_str}.wav"
        self.generate_composite_sfx_track(
            total_duration=total_duration,
            t1_end=t1_end,
            t2_end=t2_end,
            outro_start=outro_start,
            output_path=sfx_track_path
        )

        bgm_file = bgm_path or Path("assets/user_ref_audio.mp3")
        mixed_audio_path = output_dir / f"mixed_audio_{timestamp_str}.aac"

        filter_audio = (
            f"[0:a][1:a][2:a]concat=n=3:v=0:a=1[speech];"
            f"[speech]volume=1.20[v_boost];"
            f"[3:a]volume=0.10[bgm_duck];"
            f"[4:a]volume=0.90[sfx];"
            f"[v_boost][bgm_duck][sfx]amix=inputs=3:duration=first:dropout_transition=2,"
            f"afade=t=out:st={total_duration - 0.5}:d=0.5[aout]"
        )

        cmd = [
            self.ffmpeg_exe, "-y",
            "-i", str(p1),
            "-i", str(p2),
            "-i", str(p3),
            "-stream_loop", "-1", "-i", str(bgm_file),
            "-i", str(sfx_track_path),
            "-filter_complex", filter_audio,
            "-map", "[aout]",
            "-t", str(total_duration),
            "-c:a", "aac", "-b:a", "192k",
            str(mixed_audio_path)
        ]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not mixed_audio_path.exists():
            raise RuntimeError(f"FFmpeg audio mixing failed: {res.stderr}")

        print(f"[VoiceService] Synchronized 3-beat audio mix finalized: {mixed_audio_path.name} (Total: {total_duration:.2f}s, B1={d1:.2f}s, B2={d2:.2f}s, B3={d3:.2f}s, Outro={tail_padding:.2f}s)")

        return {
            "b1_duration": d1,
            "b2_duration": d2,
            "b3_duration": d3,
            "t1_end": t1_end,
            "t2_end": t2_end,
            "total_duration": total_duration,
            "outro_start": outro_start,
            "b1_audio": p1,
            "b2_audio": p2,
            "b3_audio": p3,
            "sfx_audio": sfx_track_path,
            "mixed_audio_path": mixed_audio_path,
        }

    def mix_voiceover_with_bgm(
        self,
        voice_path: Path,
        output_path: Path,
        bgm_path: Optional[Path] = None,
        bgm_volume: float = 0.12,
        voice_volume: float = 1.15,
        target_duration: Optional[float] = None,
        **kwargs
    ) -> Path:
        """
        Mixes speech track with background music using FFmpeg:
        - Voice boosted for executive clarity (volume ~ 1.15)
        - Background music looped and ducked into subtle ambient bed (volume ~ 0.12)
        - Encodes to stereo AAC (192 kbps)
        """
        bgm_file = bgm_path or Path("assets/user_ref_audio.mp3")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        duration_args = ["-t", str(target_duration)] if target_duration else []
        if not bgm_file.exists():
            print(f"[VoiceService] BGM file not found. Exporting direct speech.")
            cmd = [
                self.ffmpeg_exe, "-y",
                "-i", str(voice_path),
                "-c:a", "aac", "-b:a", "192k",
            ] + duration_args + [str(output_path)]
        else:
            filter_complex = f"[0:a]volume={voice_volume}[v];[1:a]volume={bgm_volume}[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2[a]"
            cmd = [
                self.ffmpeg_exe, "-y",
                "-i", str(voice_path),
                "-stream_loop", "-1", "-i", str(bgm_file),
                "-filter_complex", filter_complex,
                "-map", "[a]",
                "-c:a", "aac", "-b:a", "192k",
            ] + duration_args + [str(output_path)]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not output_path.exists():
            raise RuntimeError(f"FFmpeg audio mixing failed: {res.stderr}")

        print(f"[VoiceService] Broadcast audio mix finalized: {output_path.name} ({output_path.stat().st_size:,} bytes)")
        return output_path


voice_service = VoiceService()
