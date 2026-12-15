import os
from datetime import datetime, timedelta, timezone

import jwt
import psycopg
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field

from database import pool

SECRET = os.environ["JWT_SECRET"]
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false") == "true"  # true on HTTPS
SESSION_DAYS = 7

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash("not-a-real-password")  # keeps login timing equal

router = APIRouter(prefix="/auth", tags=["auth"])


class Signup(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class Login(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


def start_session(response: Response, user_id: int):
    token = jwt.encode(
        {"sub": str(user_id),
         "exp": datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)},
        SECRET,
        algorithm="HS256",
    )
    response.set_cookie(
        "session", token,
        max_age=SESSION_DAYS * 86400,
        httponly=True,        # JavaScript cannot read it
        samesite="lax",       # not sent on cross-site POSTs
        secure=COOKIE_SECURE,
        path="/",
    )


def current_user(request: Request):
    """Use as a dependency on any route that needs a logged-in user."""
    token = request.cookies.get("session")
    if not token:
        raise HTTPException(401, "Not logged in")
    try:
        payload = jwt.decode(token, SECRET, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(401, "Not logged in")

    with pool.connection() as con:
        user = con.execute(
            "SELECT id, name, email FROM users WHERE id = %s", (user_id,)
        ).fetchone()
    if not user:
        raise HTTPException(401, "Not logged in")
    return user


@router.post("/signup", status_code=201)
def signup(data: Signup, response: Response):
    email = data.email.lower()
    try:
        with pool.connection() as con:
            user = con.execute(
                "INSERT INTO users (name, email, password_hash) "
                "VALUES (%s, %s, %s) RETURNING id, name, email",
                (data.name.strip(), email, hasher.hash(data.password)),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "An account with this email already exists")

    start_session(response, user["id"])
    return user


@router.post("/login")
def login(data: Login, response: Response):
    with pool.connection() as con:
        user = con.execute(
            "SELECT * FROM users WHERE email = %s", (data.email.lower(),)
        ).fetchone()

    # always run one hash check, so response time does not reveal valid emails
    stored = user["password_hash"] if user else DUMMY_HASH
    try:
        hasher.verify(stored, data.password)
        valid = user is not None
    except VerifyMismatchError:
        valid = False

    if not valid:
        raise HTTPException(401, "Incorrect email or password")

    start_session(response, user["id"])
    return {"id": user["id"], "name": user["name"], "email": user["email"]}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("session", path="/")
    return {"ok": True}


@router.get("/me")
def me(request: Request):
    return current_user(request)