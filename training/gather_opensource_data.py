"""
Open-Source Training Dataset Gatherer & Daily Deduplicated Harvester for Jaanucorp AI Image LoRA.

Features:
1. Collects curated Jaanucorp brand visuals (assets/archetypes/*.jpg, audit poster ref)
   and any user-supplied images in training/raw_images/.
2. Gathers open-source CC0/CC-BY/public tech, server, fiber-optic, semiconductor, and
   night-architecture images from Openverse API + Wikimedia Commons.
3. Strict Dark-Luxury Aesthetic Filter: rejects bright/white-background documentary shots
   (mean luminance > 125) and low-contrast/corrupt frames.
4. Strict Deduplication: discards duplicates by source URL, SHA-256 hash, AND perceptual
   64-bit dHash (Hamming distance <= 4) across daily runs.
5. Persistent State: maintains `training/dataset_manifest.json` and syncs `dataset_bundle.zip`
   with HuggingFace Dataset CDN (`Horacehoney45/marketing-media-cdn`) for daily GitHub Actions runs.
"""

import os
import sys
import json
import time
import hashlib
import zipfile
import argparse
from io import BytesIO
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Set, Tuple
import requests
import numpy as np
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
TRAINING_DIR = ROOT_DIR / "training"
RAW_DIR = TRAINING_DIR / "raw_images"
PROCESSED_DIR = TRAINING_DIR / "dataset"
BUNDLE_ZIP = TRAINING_DIR / "dataset_bundle.zip"
MANIFEST_PATH = TRAINING_DIR / "dataset_manifest.json"

TRIGGER_TOKEN = "jaanucorp_style"

OPENVERSE_QUERIES = [
    ("server room", "dark luxury server room aisle with illuminated racks, volumetric lighting, high tech infrastructure, 8k"),
    ("data center", "enterprise data center corridor with glowing blue and amber LED telemetry, dark obsidian atmosphere, 8k"),
    ("circuit board", "macro shot of dark silicon circuit board pathways and microchips, glowing traces, 8k"),
    ("skyline night", "modern glass financial district skyscraper skyline at night with glowing city light trails, 8k"),
    ("neon light", "dark futuristic architectural corridor with glowing cyan and amber neon light lines, 8k"),
    ("technology dark", "high-contrast dark technology infrastructure and fiber optic network hardware, 8k"),
    ("network cables", "enterprise network switch rack with structured fiber patch cables, dark studio lighting, 8k"),
    ("motherboard", "dark high-performance GPU motherboard hardware close-up with metallic heatsinks, 8k"),
    ("supercomputer", "high-density supercomputer compute cluster with glowing indicator lights, dark room, 8k"),
    ("fiber optic", "glowing fiber optic data streams, photonic network conduits in dark obsidian space, 8k"),
    ("futuristic architecture", "sleek dark glass futuristic enterprise architecture at night, moody volumetric lighting, 8k"),
    ("microchip", "precision silicon microchip processor die under dark moody lighting, 8k"),
]

WIKIMEDIA_QUERIES = [
    ("data center server rack", "dark luxury server room aisle with illuminated racks, volumetric lighting, high tech infrastructure, 8k"),
    ("printed circuit board macro", "macro shot of intricate dark silicon circuit board pathways and microchips, 8k"),
    ("semiconductor wafer", "iridescent silicon semiconductor wafer in cleanroom, precision hardware engineering, 8k"),
    ("supercomputer cluster", "high-density supercomputer compute cluster with glowing LED telemetry, dark obsidian room, 8k"),
    ("modern skyscraper night glass", "sleek dark glass enterprise skyscraper architecture at night with city light trails, 8k"),
]

ARCHETYPE_CAPTIONS = {
    "consumer_traffic_surge": "futuristic high-scale mobile commerce network surge, glowing cyan and amber traffic streams over dark city skyline, 8k",
    "cyber_lockdown": "high-security cyber server vault under red alert lockdown, illuminated firewall barrier, dark obsidian atmosphere, 8k",
    "fiber_photonic": "subsea photonic fiber optic light channels carrying terabit data streams, electric cyan glow, dark luxury tech, 8k",
    "financial_conduit": "abstract dark luxury financial payment network grid with flowing golden UPI data rivers and cyan conduits, 8k",
    "high_speed_rack_dolly": "low-angle dolly perspective down an infinite dark enterprise server rack corridor with royal blue and gold LEDs, 8k",
    "neural_ai_core": "glowing neural AI compute core with interconnected holographic nodes and volumetric cyan light rays, dark background, 8k",
    "orbital_mesh": "global multi-region cloud mesh topology with glowing orbital failover links over dark earth horizon, 8k",
    "quick_commerce_logistics": "automated dark-store fulfillment and hyperlocal delivery routing grid glowing in amber and cyan, 8k",
    "silicon_hardware": "macro close-up of next-generation AI GPU silicon processor die with golden microscopic traces, dark studio lighting, 8k",
    "jaanucorp_audit_poster_ref": "luxury dark obsidian and gold corporate technology architecture visual, enterprise dashboard aesthetic, 8k",
}


def compute_dhash(img: Image.Image, hash_size: int = 8) -> str:
    """Computes 64-bit perceptual difference hash (dHash) for near-duplicate detection."""
    gray = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    arr = np.asarray(gray, dtype=np.int16)
    diff = arr[:, 1:] > arr[:, :-1]
    bits = "".join("1" if b else "0" for b in diff.flatten())
    return f"{int(bits, 2):016x}"


def hamming_distance(h1: str, h2: str) -> int:
    """Computes Hamming distance between two 16-char hex dHashes."""
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def is_near_duplicate(dhash: str, existing_dhashes: List[str], max_dist: int = 4) -> bool:
    for h in existing_dhashes:
        if hamming_distance(dhash, h) <= max_dist:
            return True
    return False


def passes_dark_aesthetic_filter(img: Image.Image) -> Tuple[bool, str]:
    """
    Filters out bright/white-background documentary photos and flat/corrupt images.
    Returns (passed, reason).
    """
    small = img.convert("RGB").resize((128, 128), Image.Resampling.BILINEAR)
    arr = np.asarray(small, dtype=np.float32)
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    mean_luma = float(np.mean(luma))
    std_luma = float(np.std(luma))

    if mean_luma > 125.0:
        return False, f"too bright (luma={mean_luma:.1f})"
    if mean_luma < 10.0:
        return False, f"too dark/empty (luma={mean_luma:.1f})"
    if std_luma < 20.0:
        return False, f"low contrast (std={std_luma:.1f})"
    return True, f"ok (luma={mean_luma:.1f}, std={std_luma:.1f})"


def fetch_openverse_images(query: str, base_caption: str, page: int = 1, page_size: int = 20) -> List[Dict[str, str]]:
    """Queries Openverse API for open-source photography."""
    url = "https://api.openverse.org/v1/images/"
    params = {
        "q": query,
        "page": page,
        "page_size": page_size,
    }
    headers = {"User-Agent": "JaanucorpDatasetBot/1.0 (https://jaanucorp.com; contact@jaanucorp.com)"}
    results = []
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=20)
        if resp.status_code != 200:
            print(f"[Gather] Openverse HTTP {resp.status_code} for '{query}' (page {page})")
            return results
        data = resp.json()
        for item in data.get("results", []):
            w = item.get("width") or 0
            h = item.get("height") or 0
            if w < 640 or h < 480:
                continue
            img_url = item.get("url") or item.get("thumbnail")
            if img_url:
                results.append({
                    "url": img_url,
                    "caption": f"{TRIGGER_TOKEN}, {base_caption}",
                    "source": f"openverse:{item.get('source', 'cc')}",
                })
    except Exception as e:
        print(f"[Gather] Openverse error for '{query}': {e}")
    return results


def fetch_wikimedia_images(query: str, base_caption: str, limit: int = 15) -> List[Dict[str, str]]:
    """Queries Wikimedia Commons API for open-source tech/infrastructure images."""
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": 1280,
        "format": "json",
    }
    headers = {"User-Agent": "JaanucorpDatasetBot/1.0 (https://jaanucorp.com; contact@jaanucorp.com)"}
    results = []
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=20)
        if resp.status_code != 200:
            return results
        pages = resp.json().get("query", {}).get("pages", {})
        for _pid, page in pages.items():
            info_list = page.get("imageinfo", [])
            if not info_list:
                continue
            info = info_list[0]
            mime = info.get("mime", "")
            width = info.get("width", 0)
            height = info.get("height", 0)
            if mime not in ("image/jpeg", "image/png") or width < 640 or height < 480:
                continue
            img_url = info.get("thumburl") or info.get("url")
            if img_url:
                results.append({
                    "url": img_url,
                    "caption": f"{TRIGGER_TOKEN}, {base_caption}",
                    "source": "wikimedia",
                })
    except Exception as e:
        print(f"[Gather] Wikimedia error for '{query}': {e}")
    return results


def process_pil_to_square(img: Image.Image, dest_path: Path, target_size: int = 1024) -> Tuple[str, str]:
    """Center-crops, resizes, saves as JPEG, and returns (sha256, dhash)."""
    img = img.convert("RGB")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    cropped = img.crop((left, top, left + side, top + side))
    resized = cropped.resize((target_size, target_size), Image.Resampling.LANCZOS)
    dhash = compute_dhash(resized)

    buf = BytesIO()
    resized.save(buf, format="JPEG", quality=95)
    raw_bytes = buf.getvalue()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()

    dest_path.write_bytes(raw_bytes)
    return sha256, dhash


def sync_existing_dataset_from_kaggle(kaggle_dataset: str):
    """If PROCESSED_DIR is empty (e.g., fresh GitHub Actions runner), downloads existing private Kaggle dataset."""
    existing_imgs = list(PROCESSED_DIR.glob("*.jpg"))
    if existing_imgs:
        return
    import subprocess
    import shutil
    try:
        print(f"[Gather] Syncing existing private Kaggle dataset: {kaggle_dataset}...")
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        res = subprocess.run(
            ["kaggle", "datasets", "download", "-d", kaggle_dataset, "-p", str(PROCESSED_DIR), "--unzip"],
            capture_output=True, text=True, timeout=180
        )
        if res.returncode == 0:
            # Flatten any nested subdirectories created by --dir-mode zip
            for nested_jpg in list(PROCESSED_DIR.rglob("*.jpg")):
                if nested_jpg.parent != PROCESSED_DIR:
                    shutil.move(str(nested_jpg), str(PROCESSED_DIR / nested_jpg.name))
            restored = len(list(PROCESSED_DIR.glob("*.jpg")))
            print(f"[Gather] Restored {restored} existing images from Kaggle dataset.")
        else:
            print(f"[Gather] No existing Kaggle dataset found yet (will create on push): {res.stderr.strip()}")
    except Exception as e:
        print(f"[Gather] Notice syncing Kaggle dataset: {e}")


def push_dataset_to_kaggle(kaggle_dataset: str, total_count: int):
    """Creates or versions the Private Kaggle Dataset with all harvested images + metadata.jsonl."""
    import subprocess
    jpg_count = len(list(PROCESSED_DIR.glob("*.jpg")))
    if jpg_count == 0:
        raise RuntimeError("Refusing to push empty dataset (0 .jpg files) to Kaggle!")

    meta = {
        "title": "Jaanucorp AI Image Training Dataset",
        "id": kaggle_dataset,
        "licenses": [{"name": "CC0-1.0"}],
    }
    meta_file = PROCESSED_DIR / "dataset-metadata.json"
    meta_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Try versioning first; if dataset doesn't exist yet, create it as private
    ver_cmd = [
        "kaggle", "datasets", "version",
        "-p", str(PROCESSED_DIR),
        "-m", f"Daily deduplicated harvest ({jpg_count} unique dark-tech images)",
        "--dir-mode", "zip",
    ]
    res = subprocess.run(ver_cmd, capture_output=True, text=True, timeout=300)
    if res.returncode == 0:
        print(f"[Gather] Versioned Private Kaggle Dataset ({jpg_count} images): https://www.kaggle.com/datasets/{kaggle_dataset}")
        return

    print(f"[Gather] Dataset version failed ({res.stderr.strip()}); attempting initial private dataset creation...")
    create_cmd = [
        "kaggle", "datasets", "create",
        "-p", str(PROCESSED_DIR),
        "--dir-mode", "zip",
    ]
    res2 = subprocess.run(create_cmd, capture_output=True, text=True, timeout=300)
    if res2.returncode == 0:
        print(f"[Gather] Created Private Kaggle Dataset ({jpg_count} images): https://www.kaggle.com/datasets/{kaggle_dataset}")
    else:
        raise RuntimeError(f"Failed to push Kaggle dataset: {res2.stdout} {res2.stderr}")


def sync_existing_bundle_from_hf(hf_repo: str, hf_token: Optional[str]):
    """If PROCESSED_DIR is empty (e.g., fresh GitHub Actions runner), downloads existing dataset_bundle.zip from HF."""
    existing_imgs = list(PROCESSED_DIR.glob("*.jpg"))
    if existing_imgs:
        return
    url = f"https://huggingface.co/datasets/{hf_repo}/resolve/main/training/dataset_bundle.zip"
    headers = {"Authorization": f"Bearer {hf_token}"} if hf_token else {}
    try:
        print(f"[Gather] Checking for existing dataset bundle at {url}...")
        resp = requests.get(url, headers=headers, stream=True, timeout=60)
        if resp.status_code == 200:
            tmp_zip = TRAINING_DIR / "existing_bundle.zip"
            with open(tmp_zip, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
            PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(tmp_zip, "r") as zf:
                zf.extractall(PROCESSED_DIR)
            tmp_zip.unlink(missing_ok=True)
            print(f"[Gather] Restored {len(list(PROCESSED_DIR.glob('*.jpg')))} existing images from HF CDN.")
        else:
            print(f"[Gather] No existing remote bundle found (HTTP {resp.status_code}); starting fresh.")
    except Exception as e:
        print(f"[Gather] Notice syncing existing bundle: {e}")


def load_manifest() -> Dict[str, Any]:
    if MANIFEST_PATH.exists():
        try:
            return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"total_images": 0, "entries": [], "seen_urls": [], "last_updated": None}


def save_manifest(manifest: Dict[str, Any]):
    manifest["total_images"] = len(manifest["entries"])
    manifest["last_updated"] = datetime.now().isoformat()
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


def prepare_dataset(
    target_new: int = 200,
    reset_oss: bool = False,
    push_hf: bool = False,
    hf_repo: Optional[str] = None,
    sync_hf_first: bool = False,
    sync_kaggle_first: bool = False,
    push_kaggle: bool = False,
    kaggle_dataset: Optional[str] = None,
):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_HUB_TOKEN")
    target_repo = hf_repo or os.getenv("HF_MEDIA_REPO", "Horacehoney45/marketing-media-cdn")
    kaggle_user = os.getenv("KAGGLE_USERNAME", "thillaivalavanas").strip()
    target_kaggle_ds = kaggle_dataset or f"{kaggle_user}/jaanucorp-ai-image-dataset"

    if reset_oss:
        print("[Gather] Resetting previous unfiltered dataset...")
        for f in PROCESSED_DIR.glob("*"):
            f.unlink(missing_ok=True)
        if MANIFEST_PATH.exists():
            MANIFEST_PATH.unlink()
    elif sync_kaggle_first:
        sync_existing_dataset_from_kaggle(target_kaggle_ds)
        if not list(PROCESSED_DIR.glob("*.jpg")):
            print("[Gather] Kaggle dataset had 0 images; restoring from HF backup bundle...")
            sync_existing_bundle_from_hf(target_repo, hf_token)
    elif sync_hf_first:
        sync_existing_bundle_from_hf(target_repo, hf_token)

    manifest = load_manifest()
    # Keep only entries whose .jpg file actually exists on disk
    entries: List[Dict[str, str]] = [
        e for e in manifest.get("entries", [])
        if (PROCESSED_DIR / e.get("file_name", "")).exists()
    ]
    seen_urls: Set[str] = set(manifest.get("seen_urls", []))
    seen_sha256: Set[str] = {e["sha256"] for e in entries if "sha256" in e}
    seen_dhashes: List[str] = [e["dhash"] for e in entries if "dhash" in e]
    existing_files: Set[str] = {e["file_name"] for e in entries}

    # Ensure manifest matches files on disk (in case bundle was restored without manifest)
    if not entries and (PROCESSED_DIR / "metadata.jsonl").exists():
        for line in (PROCESSED_DIR / "metadata.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            fp = PROCESSED_DIR / obj["file_name"]
            if fp.exists():
                with Image.open(fp) as im:
                    dh = compute_dhash(im)
                sha = hashlib.sha256(fp.read_bytes()).hexdigest()
                entries.append({"file_name": obj["file_name"], "text": obj["text"], "sha256": sha, "dhash": dh, "source": "restored"})
                seen_sha256.add(sha)
                seen_dhashes.append(dh)
                existing_files.add(obj["file_name"])

    next_idx = len(entries) + 1
    added_count = 0

    def try_add_pil(img: Image.Image, out_name: str, caption: str, source: str, apply_dark_filter: bool = True) -> bool:
        nonlocal next_idx, added_count
        w, h = img.size
        if min(w, h) < 400:
            return False
        if apply_dark_filter:
            ok, _reason = passes_dark_aesthetic_filter(img)
            if not ok:
                return False

        # Compute hashes before saving
        temp_img = img.convert("RGB")
        side = min(w, h)
        left, top = (w - side) // 2, (h - side) // 2
        sq = temp_img.crop((left, top, left + side, top + side)).resize((1024, 1024), Image.Resampling.LANCZOS)
        dh = compute_dhash(sq)
        if is_near_duplicate(dh, seen_dhashes, max_dist=4):
            return False

        buf = BytesIO()
        sq.save(buf, format="JPEG", quality=95)
        raw_bytes = buf.getvalue()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        if sha in seen_sha256:
            return False

        out_path = PROCESSED_DIR / out_name
        out_path.write_bytes(raw_bytes)
        entries.append({"file_name": out_name, "text": caption, "sha256": sha, "dhash": dh, "source": source})
        seen_sha256.add(sha)
        seen_dhashes.append(dh)
        existing_files.add(out_name)
        next_idx += 1
        added_count += 1
        return True

    # 1. Curated Jaanucorp Brand Visuals
    local_sources = list((ROOT_DIR / "assets" / "archetypes").glob("*.jpg"))
    ref_poster = ROOT_DIR / "assets" / "jaanucorp_audit_poster_ref.jpg"
    if ref_poster.exists():
        local_sources.append(ref_poster)

    for src in local_sources:
        out_name = f"brand_{src.stem}.jpg"
        if out_name in existing_files:
            continue
        try:
            with Image.open(src) as im:
                cap = f"{TRIGGER_TOKEN}, {ARCHETYPE_CAPTIONS.get(src.stem, 'dark luxury futuristic enterprise technology architecture, 8k')}"
                if try_add_pil(im, out_name, cap, "brand_asset", apply_dark_filter=False):
                    print(f"  + Added brand image: {out_name}")
        except Exception as e:
            print(f"  - Brand image error {src.name}: {e}")

    # 2. User-supplied images in training/raw_images/
    user_raw = [p for p in RAW_DIR.glob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    for src in user_raw:
        out_name = f"custom_{src.stem}.jpg"
        if out_name in existing_files:
            continue
        try:
            with Image.open(src) as im:
                clean_label = src.stem.replace("_", " ").replace("-", " ")
                cap = f"{TRIGGER_TOKEN}, {clean_label}, dark luxury enterprise tech aesthetic, 8k"
                if try_add_pil(im, out_name, cap, "user_raw", apply_dark_filter=False):
                    print(f"  + Added custom image: {out_name}")
        except Exception:
            pass

    # 3. Harvest Open-Source Images from Openverse (paginated, rotated daily by day-of-year)
    print(f"[Gather] Harvesting up to {target_new} new dark-aesthetic, deduplicated open-source images...")
    day_offset = datetime.now().timetuple().tm_yday % 5
    headers = {"User-Agent": "JaanucorpDatasetBot/1.0 (https://jaanucorp.com)"}

    for page in range(1 + day_offset, 18 + day_offset):
        if added_count >= target_new:
            break
        for query, base_caption in OPENVERSE_QUERIES:
            if added_count >= target_new:
                break
            candidates = fetch_openverse_images(query, base_caption, page=page, page_size=20)
            for item in candidates:
                if added_count >= target_new:
                    break
                u = item["url"]
                if u in seen_urls:
                    continue
                seen_urls.add(u)
                try:
                    r = requests.get(u, headers=headers, timeout=15)
                    if r.status_code != 200:
                        continue
                    with Image.open(BytesIO(r.content)) as im:
                        out_name = f"oss_{next_idx:04d}.jpg"
                        if try_add_pil(im, out_name, item["caption"], item["source"], apply_dark_filter=True):
                            print(f"  + [{added_count}/{target_new}] {out_name} ({query})")
                except Exception:
                    continue
            time.sleep(0.15)

    # 4. Top up with filtered Wikimedia Commons if still below target_new
    if added_count < target_new:
        for query, base_caption in WIKIMEDIA_QUERIES:
            if added_count >= target_new:
                break
            candidates = fetch_wikimedia_images(query, base_caption, limit=15)
            for item in candidates:
                if added_count >= target_new:
                    break
                u = item["url"]
                if u in seen_urls:
                    continue
                seen_urls.add(u)
                try:
                    r = requests.get(u, headers=headers, timeout=15)
                    if r.status_code != 200:
                        continue
                    with Image.open(BytesIO(r.content)) as im:
                        out_name = f"oss_{next_idx:04d}.jpg"
                        if try_add_pil(im, out_name, item["caption"], item["source"], apply_dark_filter=True):
                            print(f"  + [{added_count}/{target_new}] {out_name} (wikimedia: {query})")
                except Exception:
                    continue

    # 5. Write metadata.jsonl & dataset_manifest.json
    meta_path = PROCESSED_DIR / "metadata.jsonl"
    with open(meta_path, "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps({"file_name": e["file_name"], "text": e["text"]}, ensure_ascii=False) + "\n")

    manifest["entries"] = entries
    manifest["seen_urls"] = list(seen_urls)[-5000:]  # Keep recent URLs bounded
    save_manifest(manifest)

    print(f"\n[Gather] Dataset updated: +{added_count} new images | Total: {len(entries)} unique dark-aesthetic images.")

    # 6. Package into dataset_bundle.zip
    with zipfile.ZipFile(BUNDLE_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_p in sorted(PROCESSED_DIR.iterdir()):
            zf.write(file_p, arcname=file_p.name)
    print(f"[Gather] Created Colab bundle: {BUNDLE_ZIP} ({BUNDLE_ZIP.stat().st_size / (1024*1024):.2f} MB)")

    # 7. Push to Private Kaggle Dataset
    if push_kaggle:
        push_dataset_to_kaggle(target_kaggle_ds, len(entries))

    # 8. Push to HuggingFace Dataset CDN (optional)
    if push_hf:
        if hf_token:
            from huggingface_hub import HfApi
            api = HfApi(token=hf_token)
            api.upload_file(
                path_or_fileobj=str(BUNDLE_ZIP),
                path_in_repo="training/dataset_bundle.zip",
                repo_id=target_repo,
                repo_type="dataset",
                commit_message=f"Update Jaanucorp LoRA training dataset ({len(entries)} unique images)",
            )
            print(f"[Gather] Pushed dataset_bundle.zip to HF Dataset: {target_repo}/training/dataset_bundle.zip")
        else:
            print("[Gather] HF_TOKEN not set; skipping HuggingFace upload.")

    return len(entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-new", type=int, default=200, help="Target number of new unique images to harvest")
    parser.add_argument("--reset-oss", action="store_true", help="Clear previous unfiltered dataset and rebuild")
    parser.add_argument("--sync-hf-first", action="store_true", help="Download existing bundle from HF before harvesting")
    parser.add_argument("--push-hf", action="store_true", help="Upload updated dataset_bundle.zip to HuggingFace Dataset CDN")
    parser.add_argument("--hf-repo", type=str, default=None, help="Target HF Dataset repo")
    parser.add_argument("--sync-kaggle-first", action="store_true", help="Download existing Private Kaggle Dataset before harvesting")
    parser.add_argument("--push-kaggle", action="store_true", help="Create/version Private Kaggle Dataset")
    parser.add_argument("--kaggle-dataset", type=str, default=None, help="Target Kaggle Dataset slug (username/slug)")
    args = parser.parse_args()
    prepare_dataset(
        target_new=args.target_new,
        reset_oss=args.reset_oss,
        push_hf=args.push_hf,
        hf_repo=args.hf_repo,
        sync_hf_first=args.sync_hf_first,
        sync_kaggle_first=args.sync_kaggle_first,
        push_kaggle=args.push_kaggle,
        kaggle_dataset=args.kaggle_dataset,
    )
