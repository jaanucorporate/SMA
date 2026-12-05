"""
Open-Source AI Picture Maker Service for Jaanucorp Solutions.

Supports:
1. Custom fine-tuned LoRA weights on HuggingFace Hub (via `HF_IMAGE_LORA_REPO` env var)
   trained via `training/Jaanucorp_Image_LoRA_Colab.ipynb`.
2. Open-source FLUX.1-schnell via HuggingFace Gradio Spaces.
3. Semantic local archetype fallback (`assets/archetypes/*.jpg`) if offline/queued.
"""

import os
import sys
from pathlib import Path
from typing import Optional
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


class ImageGenerationService:
    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")
        self.custom_lora_repo = os.getenv("HF_IMAGE_LORA_REPO", "").strip()
        self.trigger_token = "jaanucorp_style"

    def _generate_via_hf_inference_lora(
        self, prompt: str, output_path: Path, width: int, height: int
    ) -> Optional[Path]:
        """Generates an image using HuggingFace InferenceClient if a custom LoRA/model repo is configured."""
        if not self.hf_token or not self.custom_lora_repo:
            return None
        try:
            from huggingface_hub import InferenceClient

            styled_prompt = (
                f"{self.trigger_token}, {prompt}"
                if self.trigger_token not in prompt.lower()
                else prompt
            )
            print(f"[ImageGenService] Querying custom HF model/LoRA: {self.custom_lora_repo}...")
            client = InferenceClient(token=self.hf_token)
            img = client.text_to_image(
                prompt=styled_prompt,
                model=self.custom_lora_repo,
                width=min(width, 1024),
                height=min(height, 1280),
            )
            img_rgb = img.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img_rgb.save(output_path, format="JPEG", quality=95)
            print(f"[ImageGenService] Generated custom LoRA image: {output_path.name}")
            return output_path
        except Exception as e:
            print(f"[ImageGenService] Custom HF LoRA inference note: {e}")
            return None

    def generate_image(
        self,
        prompt: str,
        output_path: Path,
        width: int = 1080,
        height: int = 1350,
    ) -> Path:
        """
        Generates a high-resolution contextual AI picture (default 1080x1350 4:5 portrait)
        for Jaanucorp's image-only social posts.
        """
        # 1. Try custom trained Colab LoRA on HuggingFace Hub (if configured)
        if self.custom_lora_repo:
            custom_res = self._generate_via_hf_inference_lora(prompt, output_path, width, height)
            if custom_res and custom_res.exists():
                return custom_res

        # 2. Try Open-Source FLUX.1-schnell via Gradio Spaces
        if self.hf_token and prompt:
            spaces = [
                "black-forest-labs/FLUX.1-schnell",
                "multimodalart/flux-schnell",
                "mrfakename/FLUX.1-schnell",
            ]
            for space in spaces:
                try:
                    from gradio_client import Client

                    print(f"[ImageGenService] Generating AI picture via {space}...")
                    client = Client(space, token=self.hf_token)
                    result, _seed = client.predict(
                        prompt=prompt,
                        seed=0,
                        randomize_seed=True,
                        width=768,
                        height=960,
                        num_inference_steps=4,
                        api_name="/infer",
                    )
                    raw_path = Path(result["path"] if isinstance(result, dict) else result)
                    if raw_path.exists():
                        img = Image.open(raw_path).convert("RGB")
                        img_resized = img.resize((width, height), Image.Resampling.LANCZOS)
                        output_path.parent.mkdir(parents=True, exist_ok=True)
                        img_resized.save(output_path, format="JPEG", quality=95)
                        print(f"[ImageGenService] Generated AI Image: {output_path.name} ({output_path.stat().st_size:,} bytes)")
                        return output_path
                except Exception as e:
                    print(f"[ImageGenService] Notice: Could not generate via {space}: {e}")

        # 3. Semantic Local Archetype Fallback
        print("[ImageGenService] Using semantic local archetype hero image.")
        p_lower = (prompt or "").lower()
        if any(k in p_lower for k in ["financial", "payment", "bank", "upi", "money", "fund"]):
            fallback_art = Path("assets/archetypes/financial_conduit.jpg")
        elif any(k in p_lower for k in ["cyber", "security", "audit", "breach", "zero-day", "hack"]):
            fallback_art = Path("assets/archetypes/cyber_lockdown.jpg")
        elif any(k in p_lower for k in ["traffic", "concurrency", "scale", "checkout", "mobile", "user", "latency", "conversion"]):
            fallback_art = Path("assets/archetypes/consumer_traffic_surge.jpg")
        elif any(k in p_lower for k in ["cloud", "topology", "network", "failover", "routing", "ai", "neural"]):
            fallback_art = Path("assets/archetypes/neural_ai_core.jpg")
        else:
            fallback_art = Path("assets/archetypes/silicon_hardware.jpg")

        if not fallback_art.exists():
            fallback_art = list(Path("assets/archetypes").glob("*.jpg"))[0]

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(fallback_art) as img:
            img_rgb = img.convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
            img_rgb.save(output_path, format="JPEG", quality=95)
        return output_path


image_generation_service = ImageGenerationService()
