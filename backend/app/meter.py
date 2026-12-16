"""Meter personal Gemini calls only. No student content is stored here."""
import os
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone

from fastapi import Depends, Request
from sqlalchemy import UniqueConstraint, select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from .auth import current_user
from .db import Base, SessionLocal


class AIUse(Base):
    __tablename__ = "ai_use"
    __table_args__ = (UniqueConstraint("user_id", "period", "slot"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]
    period: Mapped[str]
    slot: Mapped[int]
    kind: Mapped[str]
    calls: Mapped[int] = mapped_column(default=0)
    tokens: Mapped[int] = mapped_column(default=0)
    cost_bdt: Mapped[float | None]


active = ContextVar("personal_meter", default=None)


def allowance(user):
    limit = {"lite": 30, "premium": 100, "private": 100, "family": 100, "plus": 200}.get(user.plan)
    month = datetime.now(timezone(timedelta(hours=6))).strftime("%Y-%m")
    return (month, limit) if limit else ("trial", 3)


def summary(db, user):
    period, limit = allowance(user)
    used = db.scalar(select(func.count()).select_from(AIUse).where(
        AIUse.user_id == user.id, AIUse.period == period))
    return dict(period=period, limit=limit, used=used, remaining=max(0, limit-used))


async def personal(request: Request, user=Depends(current_user)):
    state = dict(uid=user.id, allowance=allowance(user), kind=request.url.path,
                 row=None, calls=0, tokens=0, cost=0.0)
    token = active.set(state)
    try:
        yield
    finally:
        active.reset(token)
        if state["row"]:
            with SessionLocal() as db:
                row = db.get(AIUse, state["row"])
                if state["calls"]:
                    row.calls, row.tokens, row.cost_bdt = state["calls"], state["tokens"], state["cost"]
                else:
                    db.delete(row)
                db.commit()


def reserve():
    state = active.get()
    if not state or state["row"]:
        return
    period, limit = state["allowance"]
    with SessionLocal() as db:
        occupied = set(db.scalars(select(AIUse.slot).where(
            AIUse.user_id == state["uid"], AIUse.period == period)))
        for slot in range(limit):
            if slot in occupied:
                continue
            row = AIUse(user_id=state["uid"], period=period, slot=slot, kind=state["kind"])
            db.add(row)
            try:
                db.commit()
            except IntegrityError:
                db.rollback()
                continue
            state["row"] = row.id
            return
    from .llm import LLMUnavailable
    raise LLMUnavailable("ব্যক্তিগত AI ব্যবহারের সীমা শেষ।")


def record(response, embedding):
    state = active.get()
    if not state:
        return
    state["calls"] += 1
    usage = response.get("usageMetadata") or {}
    total = usage.get("totalTokenCount", 0)
    inputs = usage.get("promptTokenCount", 0)
    state["tokens"] += total
    if state["cost"] is None:
        return
    try:
        if not total or not inputs:
            raise ValueError
        rate = float(os.environ["AI_EMBED_BDT_PER_M" if embedding else "AI_INPUT_BDT_PER_M"])
        out = 0 if embedding else float(os.environ["AI_OUTPUT_BDT_PER_M"])
        state["cost"] += (inputs * rate + max(0, total-inputs) * out) / 1_000_000
    except (ValueError, KeyError):
        state["cost"] = None
