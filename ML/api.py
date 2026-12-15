import io
import sqlite3
import uuid
import os
from contextlib import closing
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageOps

from matcher import embed_photo, embed_text, scores

BASE = Path(__file__).parent
DATA = Path(os.getenv("DATA_DIR", BASE))
UPLOADS = DATA / "uploads"
DB = DATA / "refind.db"
MAX_BYTES = 5 * 1024 * 1024  # 5 MB
UPLOADS.mkdir(parents=True, exist_ok=True)

def run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        cursor = con.execute(sql, args)
        return cursor.fetchall(), cursor.lastrowid


run("""CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY, kind TEXT NOT NULL,
    text TEXT NOT NULL, photo TEXT)""")

app = FastAPI(title="ReFind API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # your React app
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def save_photo(upload):
    data = upload.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Photo must be under 5 MB")
    try:
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    except (OSError, Image.DecompressionBombError):
        raise HTTPException(400, "File is not a valid image")

    image.thumbnail((1024, 1024))
    path = UPLOADS / f"{uuid.uuid4().hex}.jpg"
    image.save(path)  # re-saving also removes GPS data
    return str(path)


@app.post("/items", status_code=201)
def create_item(
    kind: Literal["lost", "found"] = Form(),
    text: str = Form(max_length=500),
    photo: UploadFile | None = File(None),
):
    text = text.strip()
    if len(text) < 3:
        raise HTTPException(422, "Description is too short")

    path = save_photo(photo) if photo else None
    embed_text(text)
    if path:
        embed_photo(path)

    _, item_id = run("INSERT INTO items (kind, text, photo) VALUES (?, ?, ?)",
                     (kind, text, path))
    return {"id": item_id}


@app.get("/items/{item_id}/matches")
def get_matches(item_id: int, limit: int = Query(5, ge=1, le=20)):
    rows, _ = run("SELECT * FROM items WHERE id = ?", (item_id,))
    if not rows:
        raise HTTPException(404, "Item not found")

    item = dict(rows[0])
    opposite = "found" if item["kind"] == "lost" else "lost"
    others, _ = run("SELECT * FROM items WHERE kind = ?", (opposite,))

    matches = []
    for o in others:
        text, photo, final = scores(item, dict(o))
        matches.append({
            "id": o["id"],
            "text": o["text"],
            "text_score": round(text, 3),
            "photo_score": None if photo is None else round(photo, 3),
            "score": round(final, 3),
        })
    matches.sort(key=lambda m: m["score"], reverse=True)
    return matches[:limit]