"""
Vault Router: 30-Day Multi-Media Storage Explorer & Resilient Media Streaming.
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse
from typing import Optional, Dict, Any, List
from pathlib import Path
import os
import re
import urllib.parse
import mimetypes

from app.services.vault_service import vault_service
from app.core import config

router = APIRouter(prefix="/api/vault", tags=["vault"])


@router.get("/assets")
def list_assets(type: Optional[str] = Query(default="all")):
    """Returns scanned assets in media/ and output/ with retention countdowns."""
    assets = vault_service.get_all_assets(category_filter=type)
    return {
        "status": "success",
        "filter": type,
        "count": len(assets),
        "retention_days_policy": config.RETENTION_DAYS,
        "assets": assets
    }


@router.get("/stats")
def get_vault_stats() -> Dict[str, Any]:
    """Returns total storage stats, file type counts, and expiring items count."""
    assets = vault_service.get_all_assets()
    total_bytes = sum(a["size_bytes"] for a in assets)
    videos = [a for a in assets if a["type"] == "video"]
    images = [a for a in assets if a["type"] == "image"]
    texts = [a for a in assets if a["type"] == "text"]
    expiring_soon = [a for a in assets if a["remaining_days"] <= 5]

    return {
        "status": "success",
        "total_files": len(assets),
        "total_size_bytes": total_bytes,
        "total_size_formatted": f"{total_bytes / (1024 * 1024):.1f} MB",
        "videos_count": len(videos),
        "images_count": len(images),
        "texts_count": len(texts),
        "expiring_soon_count": len(expiring_soon),
        "retention_policy_days": config.RETENTION_DAYS
    }


def _serve_file_internal(file_path: str):
    """
    Ultra-resilient file resolver and streamer:
    Handles relative paths, absolute paths, missing 'media/' prefix,
    and automatic filename search in media/ and output/.
    """
    decoded = urllib.parse.unquote(file_path).replace("\\", "/").strip("/")

    # Strip ROOT_DIR if prefixed
    root_str = str(config.ROOT_DIR).replace("\\", "/").strip("/")
    if decoded.startswith(root_str):
        decoded = decoded[len(root_str):].strip("/")

    # If path begins with year-month (e.g. 2026-11/...), prepend media/
    if re.match(r"^\d{4}-\d{2}/", decoded):
        decoded = f"media/{decoded}"

    target_path = (config.ROOT_DIR / decoded).resolve()

    # If file does not exist directly, attempt fallback resolution
    if not target_path.exists() or not target_path.is_file():
        # Check inside media/
        cand_media = (config.MEDIA_DIR / decoded).resolve()
        # Check inside output/
        cand_output = (config.OUTPUT_DIR / decoded).resolve()

        if cand_media.exists() and cand_media.is_file():
            target_path = cand_media
        elif cand_output.exists() and cand_output.is_file():
            target_path = cand_output
        else:
            # Match by filename anywhere in media/ or output/
            filename = Path(decoded).name
            matches = list(config.MEDIA_DIR.glob(f"**/{filename}")) + list(config.OUTPUT_DIR.glob(f"**/{filename}"))
            if matches:
                target_path = matches[0].resolve()

    # Safety constraint: target must be inside ROOT_DIR
    allowed_roots = [config.MEDIA_DIR.resolve(), config.OUTPUT_DIR.resolve(), config.ASSETS_DIR.resolve()]
    is_safe = any(target_path.is_relative_to(root) for root in allowed_roots)

    if not is_safe or not target_path.exists() or not target_path.is_file():
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")

    mime_type, _ = mimetypes.guess_type(target_path.name)
    if not mime_type:
        mime_type = "application/octet-stream"

    return FileResponse(
        path=target_path,
        media_type=mime_type,
        filename=target_path.name,
        headers={"Accept-Ranges": "bytes"}
    )


@router.get("/file/{file_path:path}")
def serve_vault_file(file_path: str):
    """Safely streams files from media/ or output/ directories with Range request support."""
    return _serve_file_internal(file_path)


@router.get("/raw/{file_path:path}")
def serve_vault_raw_file(file_path: str):
    """Direct alias for file streaming to match asset download_url."""
    return _serve_file_internal(file_path)


@router.post("/prune")
def prune_expired_assets():
    """Manually triggers pruning of files older than 30 days."""
    deleted_count = vault_service.prune_expired()
    return {
        "status": "success",
        "pruned_count": deleted_count
    }
