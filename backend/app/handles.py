"""Public Bondhu usernames. Store the normalized name and render one leading @."""
import re
import secrets
import unicodedata
from collections.abc import Iterable

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import AccountHandle, User


def _letter(c: str) -> bool:
    return "a" <= c <= "z" or "\u0980" <= c <= "\u09ff" and c.isalpha()


def _allowed(c: str) -> bool:
    return (_letter(c) or c in "._0123456789" or
            "\u0980" <= c <= "\u09ff" and unicodedata.category(c) in {"Mn", "Mc", "Nd"})


def normalize_handle(value: str) -> str:
    name = unicodedata.normalize("NFC", value.strip().removeprefix("@").lower())
    if (not 3 <= len(name) <= 24 or not all(map(_allowed, name))
            or not any(map(_letter, name)) or name.startswith(".") or name.endswith(".")
            or ".." in name or unicodedata.category(name[0]).startswith("M")):
        raise HTTPException(422, "Invalid username")
    return name


def _suggest(name: str) -> str:
    # Never derive the public ID from a login phone, PIN or sequential user ID.
    first = re.split(r"[\s.(]+", unicodedata.normalize("NFC", name.strip().lower()))[0]
    base = "".join(c for c in first if _letter(c) or
                   "\u0980" <= c <= "\u09ff" and unicodedata.category(c).startswith("M"))[:18]
    if not base or not _letter(base[0]):
        base = "bondhu"
    return f"{base}.{secrets.randbelow(90000) + 10000}"


def handles_for(db: Session, users: Iterable[User]) -> dict[int, str]:
    """Allocate names lazily for older accounts, including an entire roster in one transaction."""
    names = {user.id: user.name for user in users}
    if not names:
        return {}
    for _ in range(6):
        result = {uid: "@" + name for uid, name in db.execute(
            select(AccountHandle.user_id, AccountHandle.username).where(AccountHandle.user_id.in_(names))
        )}
        if len(result) == len(names):
            return result
        for uid in names.keys() - result.keys():
            username = _suggest(names[uid])
            db.add(AccountHandle(user_id=uid, username=username))
            result[uid] = "@" + username
        try:
            db.commit()
            return result
        except IntegrityError:
            # Another request may have just allocated this user's handle or the same name.
            db.rollback()
    raise HTTPException(409, "Please retry username allocation")


def handle_for(db: Session, user: User) -> str:
    return handles_for(db, [user])[user.id]


def rename(db: Session, user: User, value: str) -> str:
    name = normalize_handle(value)
    row = db.get(AccountHandle, user.id)
    if row:
        row.username = name
    else:
        db.add(AccountHandle(user_id=user.id, username=name))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Username already taken") from None
    return "@" + name


def check_availability(db: Session, value: str, current_user_id: int | None = None) -> dict:
    """Validate and check if a @username is available without leaking who owns taken handles."""
    try:
        name = normalize_handle(value)
    except HTTPException:
        return {"valid": False, "available": False, "handle": "", "reason": "invalid"}
    owner_id = db.scalar(select(AccountHandle.user_id).where(AccountHandle.username == name))
    own = current_user_id is not None and owner_id == current_user_id
    available = owner_id is None or own
    return {
        "valid": True,
        "available": available,
        "own": own,
        "handle": "@" + name,
        "reason": "own" if own else ("available" if available else "taken"),
    }


def resolve(db: Session, value: str, expected_id: int | None = None) -> User:
    user = db.scalar(select(User).join(AccountHandle).where(AccountHandle.username == normalize_handle(value)))
    if user is None:
        raise HTTPException(404, "Username not found")
    if expected_id is not None and user.id != expected_id:
        raise HTTPException(409, "Username has changed. Search again.")
    return user
