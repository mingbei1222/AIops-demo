from pathlib import Path

# backend/ 根目录（本文件位于 backend/src/core/paths.py）
BACKEND_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = BACKEND_ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
