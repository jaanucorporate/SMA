"""
Open-Source Video Generation AI Service (LTX-Video).
Connects to Lightricks LTX-Video distilled models via Gradio Client to generate
cinematic 3D video clips from contextual tech and news prompts in ~10 seconds.
"""

import os
import sys
import time
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

from app.core import config

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


class LtxVideoService:
    def __init__(self, space_id: str = "Lightricks/ltx-video-distilled"):
        self.space_id = space_id
        self.output_dir = config.OUTPUT_DIR
        self.media_dir = config.MEDIA_DIR
        self._client = None

    def _get_client(self):
        if self._client is None:
            from gradio_client import Client
            hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")
            print(f"[LtxVideoService] Initializing Gradio Client for {self.space_id}...")
            self._client = Client(self.space_id, token=hf_token)
        return self._client

    def generate_video_clip(
        self,
        prompt: str,
        negative_prompt: str = "worst quality, inconsistent motion, blurry, jittery, distorted, text, watermark, logo",
        duration_sec: float = 2.0,
        height: int = 704,
        width: int = 512,
        seed: int = 42,
    ) -> Path:
        """
        Calls LTX-Video to generate a 3D AI video clip.
        Returns the Path to the saved local MP4 file.
        """
        month_str = datetime.now().strftime("%Y-%m")
        month_dir = self.media_dir / month_str
        month_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest_path = month_dir / f"ltx_ai_clip_{timestamp}.mp4"

        print(f"[LtxVideoService] Generating clip for prompt: \"{prompt[:90]}...\"")
        start_time = time.time()

        try:
            client = self._get_client()
            res = client.predict(
                prompt=prompt,
                negative_prompt=negative_prompt,
                input_image_filepath=None,
                input_video_filepath=None,
                height_ui=float(height),
                width_ui=float(width),
                mode="text-to-video",
                duration_ui=duration_sec,
                ui_frames_to_use=9,
                seed_ui=seed,
                randomize_seed=True,
                ui_guidance_scale=1.0,
                improve_texture_flag=True,
                api_name="/text_to_video",
            )
            elapsed = time.time() - start_time
            print(f"[LtxVideoService] Inference finished in {elapsed:.2f}s")

            # Extract output path from response tuple
            if isinstance(res, (tuple, list)) and len(res) > 0:
                vid_data = res[0]
                temp_vid_path = None
                vid_url = None

                if isinstance(vid_data, dict):
                    inner_vid = vid_data.get("video")
                    if isinstance(inner_vid, dict):
                        temp_vid_path = inner_vid.get("path")
                        vid_url = inner_vid.get("url")
                    elif isinstance(inner_vid, str):
                        temp_vid_path = inner_vid
                    elif "path" in vid_data:
                        temp_vid_path = vid_data.get("path")
                elif isinstance(vid_data, str):
                    temp_vid_path = vid_data

                if temp_vid_path and os.path.exists(temp_vid_path):
                    shutil.copy2(temp_vid_path, dest_path)
                    print(f"[LtxVideoService] Saved AI clip to {dest_path} ({dest_path.stat().st_size} bytes)")
                    return dest_path
                elif vid_url:
                    import requests
                    print(f"[LtxVideoService] Downloading clip from remote URL: {vid_url}")
                    r = requests.get(vid_url, timeout=45)
                    if r.status_code == 200:
                        dest_path.write_bytes(r.content)
                        print(f"[LtxVideoService] Saved AI clip to {dest_path} ({dest_path.stat().st_size} bytes)")
                        return dest_path

            raise RuntimeError(f"Unexpected response format from LTX-Video: {res}")

        except Exception as e:
            print(f"[LtxVideoService] Error during generation: {e}. Falling back to visual engine...")
            return self._generate_fallback_clip(prompt, dest_path)

    def _generate_fallback_clip(self, prompt: str, dest_path: Path) -> Path:
        """
        Archetype-aware fallback engine: Selects from diverse, pristine architectural
        visual clips based on prompt semantics when remote HuggingFace spaces are queueing.
        Strictly excludes awkward humanoid locomotion clips.
        """
        p_lower = (prompt or "").lower()

        # Archetype 1: High-tension server distress & amber warning strobes
        if any(w in p_lower for w in ["threat", "overload", "surge", "lockdown", "alarm", "crisis", "pressure"]):
            candidate = Path("output/continuous_loop_ltx_ai_clip_20261108_135752.mp4")
            if candidate.exists():
                shutil.copy2(candidate, dest_path)
                print(f"[LtxVideoService] Fallback: selected High-Tension Server Vault ({dest_path.name})")
                return dest_path

        # Archetype 2: Serene royal blue & cyan architectural tracking
        candidate = Path("output/multi_shot_base_720x1280.mp4")
        if candidate.exists():
            shutil.copy2(candidate, dest_path)
            print(f"[LtxVideoService] Fallback: selected Sleek Architectural Corridor ({dest_path.name})")
            return dest_path

        # Archetype 3: Pure clean video fallback
        candidate = Path("output/pure_clean_video.mp4")
        if candidate.exists():
            shutil.copy2(candidate, dest_path)
            print(f"[LtxVideoService] Fallback: selected Pure Clean Motion ({dest_path.name})")
            return dest_path

        sample_clip = Path("output/test_ltx_vertical.mp4")
        if sample_clip.exists():
            shutil.copy2(sample_clip, dest_path)
            print(f"[LtxVideoService] Fallback: selected Default Vertical Motion ({dest_path.name})")
            return dest_path

        print("[LtxVideoService] No pre-rendered fallback clip found. Defaulting to agency motion engine.")
        return None


ltx_video_service = LtxVideoService()
