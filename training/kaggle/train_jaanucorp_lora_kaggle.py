"""
Jaanucorp Solutions — Automated Kaggle Cloud GPU LoRA Trainer (Private Dataset -> Private Kaggle Model).
Triggered automatically by GitHub Actions (`daily_kaggle_train.yml`) via `kaggle kernels push`.
Reads the mounted Private Kaggle Dataset (`/kaggle/input/jaanucorp-ai-image-dataset`),
trains SDXL 1.0 LoRA for 7500 steps (~3.5-4 hrs on Kaggle GPU), and publishes a new
version to the Private Kaggle Model (`jaanucorp-image-lora`).
"""

import os
import sys
import subprocess
from pathlib import Path

print("=== Jaanucorp Cloud GPU LoRA Trainer (Private Kaggle Dataset & Model) ===")
try:
    subprocess.run(["nvidia-smi"], check=False)
except FileNotFoundError:
    print("nvidia-smi not found.")

# 1. Install required packages
subprocess.check_call([
    sys.executable, "-m", "pip", "install", "-q", "-U",
    "git+https://github.com/huggingface/diffusers.git",
    "transformers", "accelerate", "peft", "bitsandbytes",
    "datasets", "huggingface_hub", "kagglehub", "safetensors", "xformers"
])

# 2. Load Secrets from Kaggle UserSecretsClient (if configured)
try:
    from kaggle_secrets import UserSecretsClient
    secrets_client = UserSecretsClient()
    for secret_name in ("KAGGLE_USERNAME", "KAGGLE_KEY", "HF_TOKEN"):
        if not os.getenv(secret_name):
            try:
                val = secrets_client.get_secret(secret_name)
                if val:
                    os.environ[secret_name] = val
                    print(f"Loaded {secret_name} from Kaggle Secrets.")
            except Exception:
                pass
except Exception:
    pass

# 3. Clone diffusers examples
DIFFUSERS_DIR = Path("/kaggle/working/diffusers_repo")
if not DIFFUSERS_DIR.exists():
    subprocess.check_call(["git", "clone", "--depth", "1", "https://github.com/huggingface/diffusers.git", str(DIFFUSERS_DIR)])

# 4. Locate Mounted Private Kaggle Dataset (handle nested dir if --dir-mode zip creates one)
DATASET_ROOT = Path("/kaggle/input/jaanucorp-ai-image-dataset")
meta_matches = list(DATASET_ROOT.rglob("metadata.jsonl")) if DATASET_ROOT.exists() else []
DATASET_DIR = meta_matches[0].parent if meta_matches else DATASET_ROOT
if not DATASET_DIR.exists() or not any(DATASET_DIR.glob("*.jpg")):
    raise RuntimeError(f"Mounted Private Kaggle Dataset not found or empty at {DATASET_ROOT}")

imgs = list(DATASET_DIR.glob("*.jpg")) + list(DATASET_DIR.glob("*.png"))
print(f"Loaded {len(imgs)} training images from Private Kaggle Dataset: {DATASET_DIR}")

# 5. Run 1300-Step SDXL LoRA Training (~3.7 hrs/day on Kaggle GPU T4 x2)
OUTPUT_DIR = Path("/kaggle/working/sdxl_lora_output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

train_cmd = [
    "accelerate", "launch",
    "--num_processes=2",
    "--mixed_precision=fp16",
    str(DIFFUSERS_DIR / "examples/text_to_image/train_text_to_image_lora_sdxl.py"),
    "--pretrained_model_name_or_path=stabilityai/stable-diffusion-xl-base-1.0",
    "--pretrained_vae_model_name_or_path=madebyollin/sdxl-vae-fp16-fix",
    f"--train_data_dir={DATASET_DIR}",
    "--caption_column=text",
    "--resolution=1024",
    "--center_crop",
    "--random_flip",
    "--train_batch_size=1",
    "--gradient_accumulation_steps=4",
    "--gradient_checkpointing",
    "--use_8bit_adam",
    "--max_train_steps=1300",
    "--learning_rate=1e-4",
    "--lr_scheduler=cosine",
    "--lr_warmup_steps=100",
    "--rank=32",
    "--mixed_precision=fp16",
    "--checkpointing_steps=500",
    "--checkpoints_total_limit=2",
    "--seed=42",
    f"--output_dir={OUTPUT_DIR}",
]

print("Starting 1300-step SDXL LoRA training (~3.7 hrs/day on T4 x2, ~26 hrs/week of 30h Kaggle GPU quota)...")
subprocess.check_call(train_cmd)

# 6. Publish Trained LoRA Weights to Private Kaggle Model
KAGGLE_USERNAME = os.getenv("KAGGLE_USERNAME", "thillaivalavanas").strip()
KAGGLE_KEY = os.getenv("KAGGLE_KEY", "").strip()
MODEL_HANDLE = f"{KAGGLE_USERNAME}/jaanucorp-image-lora/pyTorch/sdxl-lora"

if KAGGLE_USERNAME and KAGGLE_KEY:
    import kagglehub
    print(f"Uploading trained LoRA weights to Private Kaggle Model: {MODEL_HANDLE}...")
    # Ensure checkpoint folders are not uploaded to keep the model clean
    import shutil
    for ckpt in OUTPUT_DIR.glob("checkpoint-*"):
        shutil.rmtree(ckpt, ignore_errors=True)
    kagglehub.model_upload(
        handle=MODEL_HANDLE,
        local_model_dir=str(OUTPUT_DIR),
        license_name="Apache 2.0",
        version_notes=f"Automated 1300-step SDXL LoRA ({len(imgs)} images, rank 32)",
    )
    print(f"Published Private Kaggle Model: https://www.kaggle.com/models/{KAGGLE_USERNAME}/jaanucorp-image-lora")
else:
    print("Note: Add KAGGLE_USERNAME and KAGGLE_KEY to Kaggle Secrets to auto-publish to Kaggle Models. Weights saved in /kaggle/working/sdxl_lora_output.")
