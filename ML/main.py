from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import auth
import database
import storage
from database import pool
from matcher import scores


@asynccontextmanager
async def lifespan(app):
    database.init_db()
    yield
    database.close_db()


app = FastAPI(title="ReFind API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(auth.router)


def for_matcher(row):
    return {"text": row["text"], "photo": storage.photo_path(row["photo"])}

@app.post("/items", status_code=201)
def create_item(
    kind: Literal["lost", "found"] = Form(),
    text: str = Form(max_length=500),
    photo: UploadFile | None = File(None),
    user=Depends(auth.current_user),
):
    text = text.strip()
    if len(text) < 3:
        raise HTTPException(422, "Description is too short")

    name = storage.save_photo(photo) if photo else None

    with pool.connection() as con:
        row = con.execute(
            "INSERT INTO items (kind, text, photo, user_id) "
            "VALUES (%s, %s, %s, %s) RETURNING id",
            (kind, text, name, user["id"]),
        ).fetchone()
    return {"id": row["id"]}


@app.get("/items/mine")
def my_items(user=Depends(auth.current_user)):
    with pool.connection() as con:
        return con.execute(
            "SELECT id, kind, text, created_at FROM items "
            "WHERE user_id = %s ORDER BY created_at DESC",
            (user["id"],),
        ).fetchall()


@app.get("/items/{item_id}/matches")
def get_matches(
    item_id: int,
    limit: int = Query(5, ge=1, le=20),
    user=Depends(auth.current_user),
):
    with pool.connection() as con:
        item = con.execute(
            "SELECT * FROM items WHERE id = %s AND user_id = %s",
            (item_id, user["id"]),
        ).fetchone()
        # same answer for "missing" and "not yours", so ids cannot be probed
        if not item:
            raise HTTPException(404, "Item not found")

        opposite = "found" if item["kind"] == "lost" else "lost"
        others = con.execute(
            "SELECT * FROM items WHERE kind = %s AND user_id IS DISTINCT FROM %s",
            (opposite, user["id"]),
        ).fetchall()

    matches = []
    for other in others:
        text, photo, final = scores(for_matcher(item), for_matcher(other))
        matches.append({
            "id": other["id"],
            "text": other["text"],
            "text_score": round(text, 3),
            "photo_score": None if photo is None else round(photo, 3),
            "score": round(final, 3),
        })
    matches.sort(key=lambda m: m["score"], reverse=True)
    return matches[:limit]