"""
Jaanucorp Solutions — Automated Kaggle Cloud GPU LoRA Trainer (1+ Hour Run).
Triggered automatically by GitHub Actions (`daily_kaggle_train.yml`) via `kaggle kernels push`.
Downloads the latest deduplicated dataset from HuggingFace, trains SDXL 1.0 LoRA
for 3000 steps (~60-90 mins on Kaggle GPU), and pushes weights to HuggingFace Hub.
"""

import os
import sys
import zipfile
import subprocess
from pathlib import Path

print("=== Jaanucorp Cloud GPU LoRA Trainer (Kaggle) ===")
try:
    subprocess.run(["nvidia-smi"], check=False)
except FileNotFoundError:
    print("nvidia-smi not found (CPU fallback check).")

# 1. Install required packages
subprocess.check_call([
    sys.executable, "-m", "pip", "install", "-q", "-U",
    "git+https://github.com/huggingface/diffusers.git",
    "transformers", "accelerate", "peft", "bitsandbytes",
    "datasets", "huggingface_hub", "safetensors", "xformers"
])

# 2. Retrieve HF_TOKEN from Kaggle Secrets (if configured)
HF_TOKEN = os.getenv("HF_TOKEN", "")
if not HF_TOKEN:
    try:
        from kaggle_secrets import UserSecretsClient
        HF_TOKEN = UserSecretsClient().get_secret("HF_TOKEN")
        print("Loaded HF_TOKEN from Kaggle Secrets.")
    except Exception as e:
        print(f"Notice: HF_TOKEN not found in Kaggle Secrets ({e}).")

if HF_TOKEN:
    from huggingface_hub import login
    login(token=HF_TOKEN)

# 3. Clone diffusers examples
DIFFUSERS_DIR = Path("/kaggle/working/diffusers_repo")
if not DIFFUSERS_DIR.exists():
    subprocess.check_call(["git", "clone", "--depth", "1", "https://github.com/huggingface/diffusers.git", str(DIFFUSERS_DIR)])

# 4. Download latest deduplicated dataset from HuggingFace
import requests
DATASET_URL = "https://huggingface.co/datasets/Horacehoney45/marketing-media-cdn/resolve/main/training/dataset_bundle.zip"
DATASET_DIR = Path("/kaggle/working/jaanucorp_dataset")
DATASET_DIR.mkdir(parents=True, exist_ok=True)
ZIP_PATH = Path("/kaggle/working/dataset_bundle.zip")

print(f"Downloading dataset bundle from {DATASET_URL}...")
headers = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}
resp = requests.get(DATASET_URL, headers=headers, stream=True, timeout=120)
resp.raise_for_status()
with open(ZIP_PATH, "wb") as f:
    for chunk in resp.iter_content(chunk_size=8192):
        f.write(chunk)

with zipfile.ZipFile(ZIP_PATH, "r") as zf:
    zf.extractall(DATASET_DIR)

imgs = list(DATASET_DIR.glob("*.jpg")) + list(DATASET_DIR.glob("*.png"))
print(f"Extracted {len(imgs)} training images.")

# 5. Run 1+ Hour SDXL LoRA Training
OUTPUT_DIR = Path("/kaggle/working/sdxl_lora_output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

train_cmd = [
    "accelerate", "launch",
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
    "--max_train_steps=7500",
    "--learning_rate=1e-4",
    "--lr_scheduler=cosine",
    "--lr_warmup_steps=300",
    "--rank=32",
    "--mixed_precision=fp16",
    "--checkpointing_steps=1000",
    "--checkpoints_total_limit=2",
    "--seed=42",
    f"--output_dir={OUTPUT_DIR}",
]

print("Starting 7500-step SDXL LoRA training (~3.5-4 hrs/day, ~25-28 hrs/week of 30h Kaggle GPU quota)...")
subprocess.check_call(train_cmd)

# 6. Push trained LoRA weights to HuggingFace Hub
HF_OUTPUT_LORA_REPO = "Horacehoney45/jaanucorp-image-lora"
if HF_TOKEN:
    from huggingface_hub import HfApi
    api = HfApi(token=HF_TOKEN)
    api.create_repo(repo_id=HF_OUTPUT_LORA_REPO, repo_type="model", exist_ok=True, private=False)
    api.upload_folder(
        folder_path=str(OUTPUT_DIR),
        repo_id=HF_OUTPUT_LORA_REPO,
        repo_type="model",
        ignore_patterns=["checkpoint-*"],
        commit_message=f"Automated Kaggle GPU LoRA training ({len(imgs)} images, 7500 steps, rank 32)",
    )
    print(f"Published trained LoRA weights to https://huggingface.co/{HF_OUTPUT_LORA_REPO}")
else:
    print("Training complete! Add HF_TOKEN to Kaggle Secrets to auto-upload weights to HuggingFace.")
