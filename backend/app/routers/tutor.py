"""Open study helpers: board-question importance and "what to study next". No sign-in needed, nothing saved."""
from fastapi import APIRouter
from pydantic import BaseModel, Field

from .. import importance, tutor

router = APIRouter(tags=["tutor"])


class HistoryItem(BaseModel):
    chapter: str = Field(max_length=40)
    correct: int = Field(ge=0, le=10000)
    total: int = Field(ge=0, le=10000)


class NextIn(BaseModel):
    history: list[HistoryItem] = Field(default_factory=list, max_length=2000)
    exam_date: str | None = None
    subject: str | None = None
    language: str = "bn"
    k: int = Field(3, ge=1, le=10)


@router.get("/importance")
def board_importance():
    """How often each chapter came in real SSC board creative questions, with the source and method."""
    return importance.summary()


@router.get("/importance/{subject}/{chapter_no}")
def chapter_importance(subject: str, chapter_no: int):
    return {"importance": importance.chapter(subject, chapter_no)}


@router.post("/tutor/next")
def next_steps(body: NextIn):
    """The student's own practice (per chapter right/total) in, a short ranked study list with reasons out."""
    chapters = tutor.syllabus_chapters()
    if body.subject:
        chapters = [c for c in chapters if c["subject"] == body.subject]
    lang = "en" if body.language == "en" else "bn"
    items = tutor.recommend([h.model_dump() for h in body.history], chapters, tutor.days_left(body.exam_date), body.k, lang)
    return {"items": items, "method": ("দুর্বলতা × বোর্ডে আসার হার × পরীক্ষার কাছাকাছি হওয়া" if lang == "bn" else
                                        "weakness × how often the board asks it × how close the exam is")}
