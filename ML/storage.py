import io
import os
import uuid
from pathlib import Path

from fastapi import HTTPException
from PIL import Image, ImageOps

DATA = Path(os.getenv("DATA_DIR", Path(__file__).parent))
UPLOADS = DATA / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)
MAX_BYTES = 5 * 1024 * 1024  # 5 MB


def save_photo(upload):
    """Validates and re-saves the photo. Returns its file name."""
    data = upload.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Photo must be under 5 MB")
    try:
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except (OSError, Image.DecompressionBombError):
        raise HTTPException(400, "File is not a valid image")

    image.thumbnail((1024, 1024))
    name = f"{uuid.uuid4().hex}.jpg"
    image.save(UPLOADS / name)  # re-saving also removes GPS data
    return name


def photo_path(name):
    """Full path for the matcher, or None if there is no photo."""
    return str(UPLOADS / name) if name else None