"""Phone + PIN sign-in. Shared family phones are common, so the PIN identifies the student."""
import re
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import User

_bearer = HTTPBearer(auto_error=False)
PHONE_RE = re.compile(r"^(?:\+?88)?01[3-9]\d{8}$")  # Bangladeshi mobile numbers


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"[\s-]", "", phone)
    if not PHONE_RE.match(digits):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Use a Bangladeshi mobile number, e.g. 01712345678")
    return digits[-11:]


def hash_pin(pin: str) -> str:
    if not re.fullmatch(r"\d{4,6}", pin):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "PIN must be 4 to 6 digits")
    return bcrypt.hashpw(pin.encode(), bcrypt.gensalt()).decode()


def check_pin(pin: str, pin_hash: str) -> bool:
    return bcrypt.checkpw(pin.encode(), pin_hash.encode())


def make_token(user: User) -> str:
    exp = datetime.now(timezone.utc) + timedelta(days=settings.jwt_days)
    return jwt.encode({"sub": str(user.id), "exp": exp}, settings.jwt_secret, algorithm="HS256")


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer), db: Session = Depends(get_db)
) -> User:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in first")
    try:
        data = jwt.decode(creds.credentials, settings.jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session expired, sign in again")
    user = db.get(User, int(data["sub"]))
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Account not found")
    return user


def optional_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer), db: Session = Depends(get_db)
) -> User | None:
    if creds is None:
        return None
    try:
        data = jwt.decode(creds.credentials, settings.jwt_secret, algorithms=["HS256"])
        return db.get(User, int(data["sub"]))
    except Exception:
        return None
