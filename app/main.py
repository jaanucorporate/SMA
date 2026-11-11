"""
FastAPI Server Factory: Autonomous Social Studio & Buffer-Like Localhost Dashboard.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.core import config
from app.api.posts import router as posts_router
from app.api.analytics import router as analytics_router
from app.api.vault import router as vault_router
from app.api.pipeline import router as pipeline_router

app = FastAPI(
    title="JaanuPulse Social Studio",
    description="Buffer Automation & 30-Day Multi-Media Retention Studio",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(posts_router)
app.include_router(analytics_router)
app.include_router(vault_router)
app.include_router(pipeline_router)

# Mount Static Assets & Local Media
app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
app.mount("/media", StaticFiles(directory=str(config.MEDIA_DIR)), name="media")
app.mount("/output", StaticFiles(directory=str(config.OUTPUT_DIR)), name="output")
app.mount("/assets", StaticFiles(directory=str(config.ASSETS_DIR)), name="assets")


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "app": "Jaanucorp Social Studio",
        "version": "2.0.0",
        "buffer_configured": bool(config.BUFFER_ACCESS_TOKEN and config.BUFFER_ACCESS_TOKEN != "YOUR_BUFFER_TOKEN_HERE"),
        "retention_policy_days": config.RETENTION_DAYS
    }


@app.get("/")
def serve_dashboard():
    """Serves the single-page application dashboard."""
    index_file = config.STATIC_DIR / "index.html"
    if not index_file.exists():
        return {"status": "error", "message": "index.html not found in app/static/"}
    return FileResponse(index_file)
