"""Gems' Paradise - FastAPI backend (Python) + JavaScript frontend, PostgreSQL database.

Python serves the HTML pages and a JSON API under /api.
The JavaScript files in static/js call that API with fetch().
"""
import os
import re
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

import phonenumbers
import psycopg
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from psycopg import errors
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db, init_db
from mailer import send_email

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
MSG_PHONE = "Please enter a valid phone number for the selected country."
MSG_EMAIL = "Please enter a valid email address."
MSG_PHONE_TAKEN = "This phone number is already registered."
MSG_EMAIL_TAKEN = "This email is already registered."
MSG_CODE_SENT = "If this email is registered, a code has been sent."
MSG_BAD_CODE = "Invalid or expired code."

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

RESET_CODE_MINUTES = 10   # a code is valid for 10 minutes
RESET_RESEND_SECONDS = 60  # at most one new code per minute
RESET_MAX_ATTEMPTS = 5     # wrong guesses allowed per code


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
    email: str | None = None
    phone: str | None = None
    country: str | None = None  # ISO region code, e.g. "MM", "JP", "US"


class ForgotIn(BaseModel):
    email: str | None = None


class ResetIn(BaseModel):
    email: str | None = None
    code: str | None = None
    password: str | None = None
    confirm_password: str | None = None


class LoginIn(BaseModel):
    username: str | None = None
    password: str | None = None


def is_blank(value):
    return value is None or value.strip() == ""


def normalize_phone(value, country):
    """Turn a phone number typed for `country` into international E.164 form.

    Works for every country: "08016544695" + "JP" -> "+818016544695",
    "09791234567" + "MM" -> "+959791234567". A number that already starts with
    "+" keeps its own country code. Returns None if the number is not valid.
    """
    region = (country or "").strip().upper() or None
    try:
        number = phonenumbers.parse(value or "", region)
    except phonenumbers.NumberParseException:
        return None
    if not phonenumbers.is_valid_number(number):
        return None
    return phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)


def phone_variants(e164):
    """The E.164 number plus the local "0..." form that older accounts were saved with."""
    number = phonenumbers.parse(e164)
    return [e164, "0" + phonenumbers.national_significant_number(number)]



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


@app.get("/forgot-password", include_in_schema=False)
def forgot_page():
    return page("forgot.html")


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
    email = (data.email or "").strip().lower()
    if (is_blank(username) or is_blank(email) or is_blank(data.phone)
            or is_blank(data.password) or is_blank(data.confirm_password)):
        raise HTTPException(400, MSG_REQUIRED)
    phone = normalize_phone(data.phone, data.country)
    if not phone:
        raise HTTPException(400, MSG_PHONE)
    if not EMAIL_RE.match(email):
        raise HTTPException(400, MSG_EMAIL)
    if not PASSWORD_RE.match(data.password):
        raise HTTPException(400, MSG_WEAK)
    if data.password != data.confirm_password:
        raise HTTPException(400, MSG_MISMATCH)
    if db.execute("SELECT 1 FROM users WHERE username = %s", (username,)).fetchone():
        raise HTTPException(400, MSG_TAKEN)
    if db.execute("SELECT 1 FROM users WHERE phone = ANY(%s)",
                  (phone_variants(phone),)).fetchone():
        raise HTTPException(400, MSG_PHONE_TAKEN)
    if db.execute("SELECT 1 FROM users WHERE lower(email) = %s", (email,)).fetchone():
        raise HTTPException(400, MSG_EMAIL_TAKEN)
    try:
        db.execute(
            "INSERT INTO users (username, password_hash, email, phone) VALUES (%s, %s, %s, %s)",
            (username, generate_password_hash(data.password), email, phone),
        )
        db.commit()
    except errors.UniqueViolation as e:  # second guard: UNIQUE constraints
        db.rollback()
        if e.diag.constraint_name == "users_phone_key":
            raise HTTPException(400, MSG_PHONE_TAKEN)
        if e.diag.constraint_name == "users_email_key":
            raise HTTPException(400, MSG_EMAIL_TAKEN)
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


@app.post("/api/forgot-password")
def forgot_password(data: ForgotIn, db: psycopg.Connection = Depends(get_db)):
    email = (data.email or "").strip().lower()
    if not email:
        raise HTTPException(400, MSG_REQUIRED)
    if not EMAIL_RE.match(email):
        raise HTTPException(400, MSG_EMAIL)

    user = db.execute("SELECT id FROM users WHERE lower(email) = %s", (email,)).fetchone()
    if user:
        recent = db.execute(
            """SELECT 1 FROM password_resets
               WHERE user_id = %s AND NOT used
                 AND created_at > now() - make_interval(secs => %s)""",
            (user["id"], RESET_RESEND_SECONDS),
        ).fetchone()
        if not recent:
            code = f"{secrets.randbelow(1_000_000):06d}"
            db.execute("UPDATE password_resets SET used = TRUE WHERE user_id = %s AND NOT used",
                       (user["id"],))
            db.execute(
                """INSERT INTO password_resets (user_id, code_hash, expires_at)
                   VALUES (%s, %s, now() + make_interval(mins => %s))""",
                (user["id"], generate_password_hash(code), RESET_CODE_MINUTES),
            )
            try:
                send_email(
                    email,
                    "Your Gems' Paradise password reset code",
                    f"Your password reset code is: {code}\n\n"
                    f"It is valid for {RESET_CODE_MINUTES} minutes. If you did not ask "
                    "to reset your password, you can ignore this email.",
                )
            except RuntimeError:
                db.rollback()
                raise HTTPException(503, "Could not send the code. Please try again later.")
            db.commit()
    # Same answer whether or not the email is registered.
    # `resend_after` drives the "Resend code in 60s" countdown.
    return {"message": MSG_CODE_SENT, "email": email, "resend_after": RESET_RESEND_SECONDS}


@app.post("/api/reset-password")
def reset_password(data: ResetIn, db: psycopg.Connection = Depends(get_db)):
    email = (data.email or "").strip().lower()
    if (is_blank(email) or is_blank(data.code)
            or is_blank(data.password) or is_blank(data.confirm_password)):
        raise HTTPException(400, MSG_REQUIRED)
    if not PASSWORD_RE.match(data.password):
        raise HTTPException(400, MSG_WEAK)
    if data.password != data.confirm_password:
        raise HTTPException(400, MSG_MISMATCH)

    reset = db.execute(
        """SELECT r.id, r.user_id, r.code_hash, r.attempts
           FROM password_resets r JOIN users u ON u.id = r.user_id
           WHERE lower(u.email) = %s AND NOT r.used AND r.expires_at > now()
           ORDER BY r.created_at DESC LIMIT 1""",
        (email,),
    ).fetchone()
    if not reset or reset["attempts"] >= RESET_MAX_ATTEMPTS:
        raise HTTPException(400, MSG_BAD_CODE)
    if not check_password_hash(reset["code_hash"], data.code.strip()):
        db.execute("UPDATE password_resets SET attempts = attempts + 1 WHERE id = %s",
                   (reset["id"],))
        db.commit()
        raise HTTPException(400, MSG_BAD_CODE)

    db.execute("UPDATE users SET password_hash = %s WHERE id = %s",
               (generate_password_hash(data.password), reset["user_id"]))
    db.execute("UPDATE password_resets SET used = TRUE WHERE user_id = %s", (reset["user_id"],))
    db.commit()
    return {"message": "Password updated. Please log in."}


@app.get("/api/countries")
def countries():
    """Every country/region with its dialling code, for the phone dropdowns."""
    return sorted(
        ({"code": region, "dial": f"+{phonenumbers.country_code_for_region(region)}"}
         for region in phonenumbers.SUPPORTED_REGIONS),
        key=lambda c: c["code"],
    )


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
