"""
Pure Video Engine with Native Audio (H.264 / AAC).
Renders clean, edge-to-edge HD video while preserving 100% of the native
audio track (dialogue, sound effects, cartoon audio) using FFmpeg.
"""

import os
import sys
import subprocess
import imageio_ffmpeg

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def render_clean_video_with_audio(
    input_video_path: str,
    output_video_path: str,
    target_width: int = 1280,
    target_height: int = 720,
    crf: int = 18,
):
    """
    Renders clean edge-to-edge HD video with pristine H.264 video and stereo AAC audio.
    Preserves dialogue, sound effects, and music from the original clip without stripping audio.
    """
    if not os.path.exists(input_video_path):
        raise FileNotFoundError(f"Input video not found: {input_video_path}")

    os.makedirs(os.path.dirname(output_video_path), exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    print(f"[VideoEngine] Processing clean video + audio: {input_video_path}")
    print(f"[VideoEngine] Target: {target_width}x{target_height} HD with Stereo AAC audio")

    cmd = [
        ffmpeg_exe,
        "-y",
        "-i", input_video_path,
        "-vf", f"scale={target_width}:{target_height}:flags=lanczos",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", str(crf),
        "-preset", "medium",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        output_video_path,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg render failed: {result.stderr}")

    print(f"[VideoEngine] Successfully rendered video with audio to: {output_video_path}")
    return output_video_path


if __name__ == "__main__":
    input_vid = r"D:\Antigravity\DM automation\assets\test_video.mp4"
    output_vid = r"D:\Antigravity\DM automation\output\pure_video_with_sound.mp4"
    render_clean_video_with_audio(input_vid, output_vid)
