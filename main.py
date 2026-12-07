"""Gems' Paradise - FastAPI backend (Python) + JavaScript frontend, PostgreSQL database.

Python serves the HTML pages and a JSON API under /api.
The JavaScript files in static/js call that API with fetch().
"""
import os
import re
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from psycopg import errors
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db, init_db

BASE_DIR = Path(__file__).resolve().parent
PAGES = BASE_DIR / "pages"

# Starts with an uppercase letter, at least 8 characters, at least one digit.
PASSWORD_RE = re.compile(r"^[A-Z](?=.*\d).{7,}$")

MSG_REQUIRED = "All fields are required."
MSG_WEAK = ("Password must start with an uppercase letter, be at least "
            "8 characters long, and contain at least one number.")
MSG_MISMATCH = "Passwords do not match."
MSG_TAKEN = "Username already exists. Please choose another."
MSG_BAD_LOGIN = "Invalid username or password"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create database, tables and gem data on startup
    yield


app = FastAPI(title="Gems' Paradise", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    same_site="lax",
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


# --------------------------------------------------------------------------
# Request bodies (sent as JSON by the JavaScript)
# --------------------------------------------------------------------------
class RegisterIn(BaseModel):
    username: str | None = None
    password: str | None = None
    confirm_password: str | None = None


class LoginIn(BaseModel):
    username: str | None = None
    password: str | None = None


def is_blank(value):
    return value is None or value.strip() == ""


def current_user(request: Request) -> str:
    """Dependency for API routes that need a logged-in user."""
    username = request.session.get("username")
    if not username:
        raise HTTPException(status_code=401, detail="Please log in.")
    return username


# --------------------------------------------------------------------------
# HTML pages
# --------------------------------------------------------------------------
def page(name):
    return FileResponse(PAGES / name)


def logged_in(request: Request):
    return "username" in request.session


@app.get("/", include_in_schema=False)
def index(request: Request):
    return RedirectResponse("/dashboard" if logged_in(request) else "/login", 303)


@app.get("/login", include_in_schema=False)
def login_page():
    return page("login.html")


@app.get("/register", include_in_schema=False)
def register_page():
    return page("register.html")


@app.get("/dashboard", include_in_schema=False)
def dashboard_page(request: Request):
    if not logged_in(request):
        return RedirectResponse("/login", 303)
    return page("dashboard.html")


@app.get("/gem/{gem_id}", include_in_schema=False)
def gem_page(gem_id: int, request: Request):
    if not logged_in(request):
        return RedirectResponse("/login", 303)
    return page("gem.html")


@app.get("/logout", include_in_schema=False)
def logout_page(request: Request):
    request.session.clear()
    return RedirectResponse("/login", 303)


# --------------------------------------------------------------------------
# JSON API
# --------------------------------------------------------------------------
@app.post("/api/register", status_code=201)
def register(data: RegisterIn, db: psycopg.Connection = Depends(get_db)):
    username = (data.username or "").strip()
    if is_blank(username) or is_blank(data.password) or is_blank(data.confirm_password):
        raise HTTPException(400, MSG_REQUIRED)
    if not PASSWORD_RE.match(data.password):
        raise HTTPException(400, MSG_WEAK)
    if data.password != data.confirm_password:
        raise HTTPException(400, MSG_MISMATCH)
    if db.execute("SELECT 1 FROM users WHERE username = %s", (username,)).fetchone():
        raise HTTPException(400, MSG_TAKEN)
    try:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, generate_password_hash(data.password)),
        )
        db.commit()
    except errors.UniqueViolation:  # second guard: UNIQUE constraint
        db.rollback()
        raise HTTPException(400, MSG_TAKEN)
    return {"message": "Account created. Please log in."}


@app.post("/api/login")
def login(data: LoginIn, request: Request, db: psycopg.Connection = Depends(get_db)):
    username = (data.username or "").strip()
    if is_blank(username) or is_blank(data.password):
        raise HTTPException(400, MSG_REQUIRED)
    user = db.execute(
        "SELECT username, password_hash FROM users WHERE username = %s", (username,)
    ).fetchone()
    if not user or not check_password_hash(user["password_hash"], data.password):
        raise HTTPException(401, MSG_BAD_LOGIN)
    request.session.clear()
    request.session["username"] = user["username"]
    return {"username": user["username"]}


@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()
    return {"message": "Logged out."}


@app.get("/api/me")
def me(username: str = Depends(current_user)):
    return {"username": username}


@app.get("/api/gems")
def search_gems(q: str = "", username: str = Depends(current_user),
                db: psycopg.Connection = Depends(get_db)):
    q = q.strip()
    if q:
        like = f"%{q}%"
        return db.execute(
            """SELECT * FROM gems
               WHERE name ILIKE %s OR myanmar_name ILIKE %s
                  OR family ILIKE %s OR color ILIKE %s
               ORDER BY name""",
            (like, like, like, like),
        ).fetchall()
    return db.execute("SELECT * FROM gems ORDER BY name").fetchall()


@app.get("/api/gems/{gem_id}")
def gem_detail(gem_id: int, username: str = Depends(current_user),
               db: psycopg.Connection = Depends(get_db)):
    gem = db.execute("SELECT * FROM gems WHERE id = %s", (gem_id,)).fetchone()
    if gem is None:
        raise HTTPException(404, "Gem not found.")
    return gem


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
