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

            candidate = Path("output/multi_shot_base_ltx_ai_clip_20261108_144148_ltx_ai_clip_20261108_144243.mp4")
            if not candidate.exists():
                candidate = Path("output/test_xfade_base.mp4")

            if candidate.exists():

                shutil.copy2(candidate, dest_path)

                print(f"[LtxVideoService] Fallback: selected High-Tension Server Vault ({dest_path.name})")

                return dest_path



        # Archetype 2: Serene royal blue & cyan architectural tracking

        candidate = Path("media/2026-11/ltx_ai_clip_20261108_144243.mp4")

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

    def generate_anchor_image(self, prompt: str, output_path: Path, width: int = 720, height: int = 1280) -> Path:
        """
        Synthesizes a high-contrast, context-anchored 9:16 vertical keyframe via FLUX.1-schnell.
        Falls back to local thematic archetype if offline or queueing.
        """
        import numpy as np
        from PIL import Image

        hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")
        if hf_token and prompt:
            spaces = [
                "black-forest-labs/FLUX.1-schnell",
                "multimodalart/flux-schnell",
                "mrfakename/FLUX.1-schnell"
            ]
            for space in spaces:
                try:
                    from gradio_client import Client
                    print(f"[LtxVideoService] Synthesizing contextual anchor via {space}...")
                    client = Client(space, token=hf_token)
                    result, seed = client.predict(
                        prompt=prompt,
                        seed=0,
                        randomize_seed=True,
                        width=768,
                        height=1024,
                        num_inference_steps=4,
                        api_name="/infer"
                    )
                    raw_path = Path(result["path"] if isinstance(result, dict) else result)
                    if raw_path.exists():
                        img = Image.open(raw_path).convert("RGB")
                        img_resized = img.resize((width, height), Image.Resampling.LANCZOS)
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        img_resized.save(output_path, format="JPEG", quality=95)
                        print(f"[LtxVideoService] Generated Anchor Image: {output_path.name} ({output_path.stat().st_size:,} bytes)")
                        return output_path
                except Exception as e:
                    print(f"[LtxVideoService] Notice: Could not generate via {space}: {e}")

        # Semantic Local Fallback based on prompt keywords
        print(f"[LtxVideoService] Using semantic local archetype keyframe.")
        p_lower = prompt.lower()
        if any(k in p_lower for k in ["financial", "payment", "bank", "upi", "money", "fund"]):
            fallback_art = Path("assets/archetypes/financial_conduit.jpg")
        elif any(k in p_lower for k in ["cyber", "security", "audit", "breach", "zero-day", "hack"]):
            fallback_art = Path("assets/archetypes/cyber_lockdown.jpg")
        elif any(k in p_lower for k in ["traffic", "concurrency", "scale", "checkout", "mobile", "user", "latency", "conversion"]):
            fallback_art = Path("assets/archetypes/consumer_traffic_surge.jpg")
        elif any(k in p_lower for k in ["cloud", "topology", "network", "failover", "routing"]):
            fallback_art = Path("assets/archetypes/neural_ai_core.jpg")
        else:
            fallback_art = Path("assets/archetypes/silicon_hardware.jpg")

        if not fallback_art.exists():
            fallback_art = list(Path("assets/archetypes").glob("*.jpg"))[0]
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.open(fallback_art).convert("RGB")
        img_resized = img.resize((width, height), Image.Resampling.LANCZOS)
        img_resized.save(output_path, format="JPEG", quality=95)
        return output_path

    def create_smooth_narrative_video(
        self,
        image_paths: list,
        durations: list,
        output_mp4: Path,
        fps: int = 30,
        width: int = 720,
        height: int = 1280,
        fade_duration: float = 0.5
    ) -> Path:
        """
        Creates liquid-smooth continuous cinematic motion from 3 contextual keyframe images:
        - Shot 1 (0 to 3.8s): Dramatic push-in (zoom 1.0 -> 1.12)
        - Transition 1->2: Smooth cross-dissolve fade
        - Shot 2 (3.8 to 7.8s): Subtle lateral drift pan
        - Transition 2->3: Smooth cross-dissolve fade
        - Shot 3 (7.8 to 11.2s): Reveal pull-back (zoom 1.10 -> 1.0)
        """
        import time
        import subprocess
        import numpy as np
        from PIL import Image
        import imageio_ffmpeg

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        start_t = time.time()
        output_mp4.parent.mkdir(parents=True, exist_ok=True)

        loaded_imgs = [Image.open(p).convert("RGB").resize((width, height), Image.Resampling.LANCZOS) for p in image_paths]
        shot_frames = [int(d * fps) for d in durations]
        fade_frames = int(fade_duration * fps)

        cmd = [
            ffmpeg_exe, "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{width}x{height}",
            "-pix_fmt", "rgb24",
            "-r", str(fps),
            "-i", "-",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-preset", "veryfast",
            "-crf", "18",
            str(output_mp4)
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

        def get_frame(img: Image.Image, zoom: float, pan_x: float = 0.0, pan_y: float = 0.0) -> np.ndarray:
            w_crop = width / zoom
            h_crop = height / zoom
            cx = width / 2.0 + pan_x
            cy = height / 2.0 + pan_y
            left = max(0, min(width - w_crop, cx - w_crop / 2.0))
            top = max(0, min(height - h_crop, cy - h_crop / 2.0))
            cropped = img.crop((left, top, left + w_crop, top + h_crop))
            scaled = cropped.resize((width, height), Image.Resampling.BILINEAR)
            return np.array(scaled)

        s1_frames = [get_frame(loaded_imgs[0], zoom=1.0 + 0.12 * ((f / float(shot_frames[0])) ** 1.3)) for f in range(shot_frames[0])]
        s2_frames = [get_frame(loaded_imgs[1], zoom=1.06 + 0.04 * np.sin((f / float(shot_frames[1])) * np.pi), pan_x=np.sin((f / float(shot_frames[1])) * np.pi) * 24.0) for f in range(shot_frames[1])]
        s3_frames = [get_frame(loaded_imgs[2], zoom=1.10 - 0.10 * ((f / float(shot_frames[2])) ** 0.8)) for f in range(shot_frames[2])]

        timeline = []
        cutoff_1 = shot_frames[0] - fade_frames
        for f in range(cutoff_1):
            timeline.append(s1_frames[f])
        for f in range(fade_frames):
            alpha = f / float(fade_frames)
            timeline.append((s1_frames[cutoff_1 + f] * (1.0 - alpha) + s2_frames[f] * alpha).astype(np.uint8))
        cutoff_2 = shot_frames[1] - fade_frames
        for f in range(fade_frames, cutoff_2):
            timeline.append(s2_frames[f])
        for f in range(fade_frames):
            alpha = f / float(fade_frames)
            timeline.append((s2_frames[cutoff_2 + f] * (1.0 - alpha) + s3_frames[f] * alpha).astype(np.uint8))
        for f in range(fade_frames, shot_frames[2]):
            timeline.append(s3_frames[f])

        for frame_arr in timeline:
            proc.stdin.write(frame_arr.tobytes())

        proc.stdin.close()
        proc.wait()

        elapsed = time.time() - start_t
        print(f"[LtxVideoService] Continuous 3-beat motion video rendered in {elapsed:.2f}s -> {output_mp4.name} ({output_mp4.stat().st_size:,} bytes)")
        return output_mp4

    def generate_3beat_narrative_video(self, story_package: Dict[str, Any], output_path: Path) -> Path:
        """
        Orchestrates 3-beat contextual keyframe generation and continuous cinematic motion.
        """
        month_str = datetime.now().strftime("%Y-%m")
        month_dir = self.media_dir / month_str
        month_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        b1 = story_package.get("beat1", {})
        b2 = story_package.get("beat2", {})
        b3 = story_package.get("beat3", {})

        p1 = month_dir / f"anchor_beat1_{timestamp}.jpg"
        p2 = month_dir / f"anchor_beat2_{timestamp}.jpg"
        p3 = month_dir / f"anchor_beat3_{timestamp}.jpg"

        print("[LtxVideoService] Generating 3 Contextual Visual Anchors...")
        self.generate_anchor_image(b1.get("visual_prompt", ""), p1)
        self.generate_anchor_image(b2.get("visual_prompt", ""), p2)
        self.generate_anchor_image(b3.get("visual_prompt", ""), p3)

        durations = [b1.get("duration", 3.8), b2.get("duration", 4.0), b3.get("duration", 3.7)]
        return self.create_smooth_narrative_video([p1, p2, p3], durations, output_path)


ltx_video_service = LtxVideoService()

