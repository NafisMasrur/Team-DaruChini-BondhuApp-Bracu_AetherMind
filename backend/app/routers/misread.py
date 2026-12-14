""""ভুল বুঝেছে? জানাও": a student reports that a photo was read wrongly and sends the right text.

Bondhu's learning loop: each report keeps what the photo reader read and what the student says the question
really is, so the team can see which misreads happen most (for example ² read as ?, × read as x) and fix the
reader. Works fully offline; no AI is used. A report holds only the two texts and what the app already
knew about the reading (OCR engine, note, subject, chapter), never the photo or the student's phone number.

Students see their own reports. The review list is for the Bondhu team, which on a local run means any
institution admin or teacher (or a phone listed in BONDHU_REVIEW_PHONES).
"""
import difflib
import os
import re
from collections import Counter
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from ..auth import current_user
from ..campus_models import CampusStaff
from ..db import Base, get_db
from ..models import User

router = APIRouter(prefix="/misread", tags=["misread"])

STATUSES = ("new", "seen", "fixed")


class PhotoMisread(Base):
    """One misread report. Its own table: nothing else in the database changes."""
    __tablename__ = "photo_misreads"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    read_text: Mapped[str] = mapped_column(Text)
    corrected_text: Mapped[str] = mapped_column(Text)
    ocr_engine: Mapped[str] = mapped_column(String(40), default="")
    ocr_note: Mapped[str] = mapped_column(String(40), default="")
    subject: Mapped[str] = mapped_column(String(40), default="")
    chapter: Mapped[str] = mapped_column(String(120), default="")
    klass: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(10), default="new")  # new | seen | fixed
    team_note: Mapped[str] = mapped_column(String(300), default="")


class MisreadIn(BaseModel):
    read_text: str = Field(min_length=1, max_length=4000)
    corrected_text: str = Field(min_length=1, max_length=4000)
    ocr_engine: str = Field("", max_length=40)
    ocr_note: str = Field("", max_length=40)
    subject: str = Field("", max_length=40)
    chapter: str = Field("", max_length=120)

    @field_validator("read_text", "corrected_text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Write the question text")
        return v


class ReviewIn(BaseModel):
    status: str | None = None
    team_note: str | None = Field(None, max_length=300)


def changes(read: str, fixed: str, limit: int = 8) -> list[dict]:
    """What the reader got wrong, piece by piece: [{"read": "x2", "fixed": "x²"}, ...] (character diff,
    each change widened to its whole word so it reads well). A pure insertion has read ""."""
    out = []
    sm = difflib.SequenceMatcher(None, read, fixed, autojunk=False)
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal":
            continue
        # widen to word edges on both sides, so "x2 + 3" vs "x² + 3" gives "x2" -> "x²"
        while a1 > 0 and b1 > 0 and not read[a1 - 1].isspace() and read[a1 - 1] == fixed[b1 - 1]:
            a1 -= 1; b1 -= 1
        while a2 < len(read) and b2 < len(fixed) and not read[a2].isspace() and read[a2] == fixed[b2]:
            a2 += 1; b2 += 1
        piece = {"read": read[a1:a2].strip(), "fixed": fixed[b1:b2].strip()}
        if piece["read"] != piece["fixed"] and piece not in out:
            out.append(piece)
        if len(out) >= limit:
            break
    return out


def _is_reviewer(db: Session, user: User) -> bool:
    phones = {p.strip()[-11:] for p in os.getenv("BONDHU_REVIEW_PHONES", "").split(",") if p.strip()}
    if user.phone in phones:
        return True
    return db.scalar(select(func.count()).select_from(CampusStaff).where(CampusStaff.user_id == user.id)) > 0


def _require_reviewer(db: Session, user: User) -> None:
    if not _is_reviewer(db, user):
        raise HTTPException(403, "Only the Bondhu team can see the review list")


def _out(m: PhotoMisread, with_changes: bool = True) -> dict:
    d = {"id": m.id, "created_at": m.created_at.isoformat(timespec="seconds") if m.created_at else None,
         "read_text": m.read_text, "corrected_text": m.corrected_text, "ocr_engine": m.ocr_engine,
         "ocr_note": m.ocr_note, "subject": m.subject, "chapter": m.chapter, "klass": m.klass,
         "status": m.status, "team_note": m.team_note}
    if with_changes:
        d["changes"] = changes(m.read_text, m.corrected_text)
    return d


@router.post("", status_code=201)
def report_misread(body: MisreadIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if re.sub(r"\s+", " ", body.read_text) == re.sub(r"\s+", " ", body.corrected_text):
        raise HTTPException(422, "The corrected text is the same as what was read")
    m = PhotoMisread(user_id=user.id, read_text=body.read_text, corrected_text=body.corrected_text,
                     ocr_engine=body.ocr_engine, ocr_note=body.ocr_note, subject=body.subject,
                     chapter=body.chapter, klass=user.klass)
    db.add(m)
    db.commit()
    db.refresh(m)
    return {**_out(m), "message": "ধন্যবাদ! তোমার ঠিক করা লেখাটা জমা হয়েছে। এতে Bondhu ছবি পড়া আরও ভালো শিখবে."}


@router.get("/mine")
def my_reports(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(PhotoMisread).where(PhotoMisread.user_id == user.id)
                      .order_by(PhotoMisread.id.desc()).limit(50))
    return {"items": [_out(m) for m in rows]}


@router.get("/can-review")
def can_review(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return {"reviewer": _is_reviewer(db, user)}


@router.get("/review")
def review_list(status: str | None = Query(None), user: User = Depends(current_user), db: Session = Depends(get_db)):
    _require_reviewer(db, user)
    if status is not None and status not in STATUSES:
        raise HTTPException(422, "Unknown status")
    q = select(PhotoMisread).order_by(PhotoMisread.id.desc()).limit(300)
    if status:
        q = q.where(PhotoMisread.status == status)
    items = [_out(m) for m in db.scalars(q)]
    every = list(db.scalars(select(PhotoMisread)))
    counts = Counter(m.status for m in every)
    # the learning loop: which misreads come up again and again
    pairs = Counter((c["read"], c["fixed"]) for m in every for c in changes(m.read_text, m.corrected_text))
    common = [{"read": r, "fixed": f, "times": n} for (r, f), n in pairs.most_common(10)]
    return {"total": len(every), "counts": {s: counts.get(s, 0) for s in STATUSES},
            "common": common, "items": items}


@router.patch("/{report_id}")
def review_one(report_id: int, body: ReviewIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    _require_reviewer(db, user)
    m = db.get(PhotoMisread, report_id)
    if m is None:
        raise HTTPException(404, "Not found")
    if body.status is not None:
        if body.status not in STATUSES:
            raise HTTPException(422, "Unknown status")
        m.status = body.status
    if body.team_note is not None:
        m.team_note = body.team_note.strip()
    db.commit()
    return _out(m)
