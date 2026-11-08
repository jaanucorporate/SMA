import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
MEDIA_DIR = ROOT_DIR / "media"
OUTPUT_DIR = ROOT_DIR / "output"
ASSETS_DIR = ROOT_DIR / "assets"
VIDEO_MEMES_DIR = ASSETS_DIR / "video_memes"
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

MEDIA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
VIDEO_MEMES_DIR.mkdir(parents=True, exist_ok=True)
STATIC_DIR.mkdir(parents=True, exist_ok=True)

BUFFER_ACCESS_TOKEN = os.getenv("BUFFER_ACCESS_TOKEN", "")
BUFFER_GRAPHQL_ENDPOINT = "https://api.buffer.com"
BUFFER_ORGANIZATION_ID = "6ae9a29b9e6e686829f22472"

RETENTION_DAYS = 30
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8080
