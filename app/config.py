"""Configuration and path management for PhotoMate AI."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
EDITED_DIR = DATA_DIR / "edited"
JOURNAL_DIR = DATA_DIR / "journal"
CACHE_DIR = DATA_DIR / "cache"
MODELS_DIR = BASE_DIR / "models"
STATIC_DIR = BASE_DIR / "static"
DB_PATH = DATA_DIR / "photomate.db"

for _folder in (DATA_DIR, UPLOAD_DIR, EDITED_DIR, JOURNAL_DIR, CACHE_DIR, MODELS_DIR):
    _folder.mkdir(parents=True, exist_ok=True)

# Avoid slow / access-denied matplotlib cache warnings when mediapipe loads
os.environ.setdefault("MPLCONFIGDIR", str(CACHE_DIR / "matplotlib"))
(CACHE_DIR / "matplotlib").mkdir(parents=True, exist_ok=True)

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
OPENAI_API_KEY = (os.getenv("OPENAI_API_KEY") or "").strip()
GEMINI_MODEL = (os.getenv("GEMINI_MODEL") or "gemini-2.5-flash").strip()
OPENAI_MODEL = (os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
_raw_mp_model = (os.getenv("MEDIAPIPE_POSE_MODEL") or "").strip()
if _raw_mp_model:
    _mp_path = Path(_raw_mp_model)
    MEDIAPIPE_POSE_MODEL = str(_mp_path if _mp_path.is_absolute() else (BASE_DIR / _mp_path))
else:
    MEDIAPIPE_POSE_MODEL = str(MODELS_DIR / "pose_landmarker_lite.task")

HOST = os.getenv("PHOTOMATE_HOST", "127.0.0.1")
PORT = int(os.getenv("PHOTOMATE_PORT", "8000"))

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
MAX_UPLOAD_MB = 15
