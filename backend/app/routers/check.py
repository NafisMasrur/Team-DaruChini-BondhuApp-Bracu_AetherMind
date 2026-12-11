"""20-minute quick check: one question at a time, picked where Bondhu is least sure."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import bkt
from ..auth import current_user
from ..config import settings
from ..db import get_db
from ..models import CheckSession, Question, User
from ..schemas import AnswerIn
from ..services import get_mastery, is_correct, public_question, record, topics_with_mastery

router = APIRouter(prefix="/check", tags=["quick check"])


def _next_question(db: Session, user: User, asked: list[str]) -> Question | None:
    mastery = get_mastery(db, user)
    asked_topics = [db.get(Question, qid).topic_id for qid in asked if db.get(Question, qid)]
    candidates = [q for q in db.scalars(select(Question)) if q.id not in asked]
    if not candidates:
        return None

    def priority(q: Question) -> tuple:
        p = mastery[q.topic_id].p_known if q.topic_id in mastery else bkt.DEFAULT.p_init
        # Most informative = closest to 50/50; spread across topics; easier MCQs first in a topic.
        return (asked_topics.count(q.topic_id), abs(p - 0.5), q.qtype != "mcq", q.id)

    return min(candidates, key=priority)


@router.post("/start")
def start(user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = _next_question(db, user, [])
    if q is None:
        raise HTTPException(503, "No questions loaded. Run: python -m app.seed")
    s = CheckSession(user_id=user.id, asked=[q.id], current_question=q.id)
    db.add(s)
    db.commit()
    return {"session_id": s.id, "number": 1, "total": settings.check_length,
            "question": public_question(q, user.language)}


@router.post("/{session_id}/answer")
def answer(session_id: int, body: AnswerIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = db.get(CheckSession, session_id)
    if s is None or s.user_id != user.id:
        raise HTTPException(404, "Quick check not found")
    if s.done:
        raise HTTPException(409, "This quick check is finished")
    if body.question_id != s.current_question:
        raise HTTPException(409, "Answer the current question first")
    q = db.get(Question, body.question_id)
    correct = (not body.dont_know) and is_correct(q, body.answer)
    before, after = record(db, user, q, body.answer, correct, body.dont_know, body.seconds, source="check")
    asked = list(s.asked)
    nxt = _next_question(db, user, asked) if len(asked) < settings.check_length else None
    result = {"correct": correct, "dont_know": body.dont_know, "mastery_before": before, "mastery_after": after}
    if nxt is None:
        s.done, s.current_question = True, None
        db.commit()
        topics = [t for t in topics_with_mastery(db, user) if t["seen"]]
        topics.sort(key=lambda t: t["p_known"])
        return {**result, "finished": True, "weak_topics": [t for t in topics if t["status"] == "weak"],
                "topics": topics}
    s.asked = asked + [nxt.id]
    s.current_question = nxt.id
    db.commit()
    return {**result, "finished": False, "number": len(s.asked), "total": settings.check_length,
            "question": public_question(nxt, user.language)}
