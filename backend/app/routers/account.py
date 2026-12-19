from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import check_pin, current_user, hash_pin, make_token, normalize_phone
from ..db import get_db
from ..models import Attempt, User
from ..handles import check_availability, handle_for, normalize_handle, rename
from ..schemas import LoginIn, RegisterIn

router = APIRouter(tags=["account"])


def _profile(user: User, db: Session) -> dict:
    days = {a.created_at.date() for a in db.scalars(select(Attempt).where(Attempt.user_id == user.id))}
    streak, d = 0, date.today()
    if d not in days:
        d -= timedelta(days=1)  # today's practice may not have started yet
    while d in days:
        streak += 1
        d -= timedelta(days=1)
    return {"id": user.id, "handle": handle_for(db, user), "phone": user.phone, "name": user.name, "klass": user.klass, "group": user.group,
            "plan": user.plan, "language": user.language, "exam_date": user.exam_date, "streak_days": streak}


@router.post("/auth/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    phone = normalize_phone(body.phone)
    if db.scalar(select(User).where(User.phone == phone)):
        raise HTTPException(status.HTTP_409_CONFLICT, "This number already has an account. Sign in instead.")
    custom_handle = body.handle.strip()
    if custom_handle:
        st = check_availability(db, custom_handle)
        if not st["valid"]:
            raise HTTPException(422, "Invalid username")
        if not st["available"]:
            raise HTTPException(409, "Username already taken")
    user = User(phone=phone, pin_hash=hash_pin(body.pin), name=body.name.strip()[:80], klass=body.klass,
                group=body.group, language=body.language if body.language in ("bn", "en") else "bn",
                exam_date=body.exam_date,
                parent_phone=normalize_phone(body.parent_phone) if body.parent_phone else None)
    db.add(user)
    db.flush()
    if custom_handle:
        try:
            rename(db, user, custom_handle)
        except HTTPException:
            db.rollback()
            raise
    else:
        db.commit()
    return {"token": make_token(user), "user": _profile(user, db)}


@router.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.phone == normalize_phone(body.phone)))
    if user is None or not check_pin(body.pin, user.pin_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong number or PIN")
    return {"token": make_token(user), "user": _profile(user, db)}


@router.get("/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return _profile(user, db)
