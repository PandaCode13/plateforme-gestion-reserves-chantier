import os
import secrets
import time
from dataclasses import dataclass
from threading import Lock

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from pwdlib import PasswordHash

router = APIRouter(prefix="/api/auth", tags=["authentication"])

SESSION_COOKIE_NAME = "teknosure_session"
SESSION_EXPIRATION_SECONDS = int(os.getenv("SESSION_EXPIRATION_TIME", "3600"))
if SESSION_EXPIRATION_SECONDS <= 0:
    raise ValueError("SESSION_EXPIRATION_TIME must be greater than zero.")

LOGIN_FAILURE_LIMIT = int(os.getenv("LOGIN_FAILURE_LIMIT", "5"))
LOGIN_FAILURE_WINDOW_SECONDS = int(os.getenv("LOGIN_FAILURE_WINDOW_SECONDS", "900"))
if LOGIN_FAILURE_LIMIT <= 0 or LOGIN_FAILURE_WINDOW_SECONDS <= 0:
    raise ValueError("Login rate-limit settings must be greater than zero.")

DEMO_USERS_ENABLED = os.getenv("ENABLE_DEMO_USERS", "false").strip().lower() == "true"
COOKIE_SECURE = os.getenv("APP_ENV", "development").strip().lower() == "production"
password_hasher = PasswordHash.recommended()


@dataclass(frozen=True)
class DemoUser:
    id: str
    email: str
    name: str
    role: str
    password_hash: str


@dataclass(frozen=True)
class Session:
    user_id: str
    expires_at: float


def _create_demo_user(user_id: str, email: str, name: str, role: str, password: str) -> DemoUser:
    return DemoUser(
        id=user_id,
        email=email,
        name=name,
        role=role,
        password_hash=password_hasher.hash(password),
    )


DEMO_USERS = {
    user.email: user
    for user in (
        _create_demo_user(
            "demo-admin",
            "admin@teknosure.test",
            "Alex Administrateur",
            "Administrateur",
            "DemoAdmin2026!",
        ),
        _create_demo_user(
            "demo-conducteur",
            "conducteur@teknosure.test",
            "Camille Conducteur",
            "Conducteur de travaux",
            "DemoChantier2026!",
        ),
        _create_demo_user(
            "demo-moe",
            "moe@teknosure.test",
            "Morgan Maître d’œuvre",
            "Maître d’œuvre / OPC",
            "DemoMoe2026!",
        ),
        _create_demo_user(
            "demo-entreprise",
            "entreprise@teknosure.test",
            "Morgan Entreprise",
            "Entreprise intervenante",
            "DemoEntreprise2026!",
        ),
    )
}
_DUMMY_PASSWORD_HASH = password_hasher.hash("not-a-real-demo-password")
_sessions: dict[str, Session] = {}
_login_failures: dict[str, list[float]] = {}
_login_failures_lock = Lock()


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


def _public_user(user: DemoUser) -> dict[str, str]:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "role": user.role,
    }


def _session_for(request: Request) -> Session:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    session = _sessions.get(token or "")
    if session is None:
        raise HTTPException(status_code=401, detail="Session absente ou expirée.")

    if session.expires_at <= time.time():
        _sessions.pop(token or "", None)
        raise HTTPException(status_code=401, detail="Session absente ou expirée.")

    return session


def _login_key(request: Request, email: str) -> str:
    # Include the client address so a typo or stale password does not lock
    # the account for every other user. The proxy must be configured to
    # provide trustworthy client addresses before enabling proxy headers.
    client_host = request.client.host if request.client else "unknown"
    return f"{client_host}:{email}"


def _login_is_limited(key: str, now: float) -> bool:
    with _login_failures_lock:
        attempts = [
            timestamp
            for timestamp in _login_failures.get(key, [])
            if now - timestamp < LOGIN_FAILURE_WINDOW_SECONDS
        ]
        if attempts:
            _login_failures[key] = attempts
        else:
            _login_failures.pop(key, None)
        return len(attempts) >= LOGIN_FAILURE_LIMIT


def _record_login_failure(key: str, now: float) -> None:
    with _login_failures_lock:
        attempts = [
            timestamp
            for timestamp in _login_failures.get(key, [])
            if now - timestamp < LOGIN_FAILURE_WINDOW_SECONDS
        ]
        attempts.append(now)
        _login_failures[key] = attempts


@router.post("/login")
def login(credentials: LoginRequest, request: Request, response: Response) -> dict[str, dict[str, str]]:
    if not DEMO_USERS_ENABLED:
        raise HTTPException(
            status_code=503,
            detail="Les comptes de démonstration sont désactivés.",
        )

    email = credentials.email.strip().lower()
    now = time.time()
    rate_limit_key = _login_key(request, email)
    if _login_is_limited(rate_limit_key, now):
        raise HTTPException(
            status_code=429,
            detail="Trop de tentatives de connexion. Réessayez dans quelques minutes.",
            headers={"Retry-After": str(LOGIN_FAILURE_WINDOW_SECONDS)},
        )

    user = DEMO_USERS.get(email)
    expected_hash = user.password_hash if user else _DUMMY_PASSWORD_HASH
    password_matches = password_hasher.verify(credentials.password, expected_hash)

    if user is None or not password_matches:
        _record_login_failure(rate_limit_key, now)
        raise HTTPException(status_code=401, detail="Adresse e-mail ou mot de passe incorrect.")

    with _login_failures_lock:
        _login_failures.pop(rate_limit_key, None)
    for token, session in list(_sessions.items()):
        if session.expires_at <= now:
            _sessions.pop(token, None)

    token = secrets.token_urlsafe(32)
    _sessions[token] = Session(
        user_id=user.id,
        expires_at=now + SESSION_EXPIRATION_SECONDS,
    )
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_EXPIRATION_SECONDS,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/",
    )

    return {"user": _public_user(user)}


@router.get("/me")
def current_user(request: Request) -> dict[str, dict[str, str]]:
    session = _session_for(request)
    user = next((item for item in DEMO_USERS.values() if item.id == session.user_id), None)
    if user is None:
        raise HTTPException(status_code=401, detail="Session absente ou expirée.")

    return {"user": _public_user(user)}


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response) -> None:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if token:
        _sessions.pop(token, None)
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/",
    )
