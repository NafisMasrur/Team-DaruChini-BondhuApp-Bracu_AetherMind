"""Shared logic used by several routers."""
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import bkt, mathcheck
from .models import Attempt, Mastery, Question, Topic, User

log = logging.getLogger("bondhu.services")

# Optional features (app/features) add a function here: hook(db, user, question, attempt). Each runs inside
# record(), after the attempt and mastery are staged and just before the commit, so all land together.
RECORD_HOOKS: list = []


def get_mastery(db: Session, user: User) -> dict[str, Mastery]:
    rows = db.scalars(select(Mastery).where(Mastery.user_id == user.id))
    return {m.topic_id: m for m in rows}


def is_correct(q: Question, answer: str, expected: str | None = None) -> bool:
    expected = expected if expected is not None else q.answer
    if q.qtype == "mcq":
        return answer.strip() == expected.strip()
    got, want = mathcheck.number_from(answer), mathcheck.number_from(expected)
    return got is not None and want is not None and mathcheck.close_enough(got, want)


def record(db: Session, user: User, q: Question, answer: str, correct: bool, dont_know: bool, seconds: int,
           source: str, hint_used: bool = False, question_id: str | None = None) -> tuple[float, float]:
    """Save the attempt and update mastery with BKT. Returns (before, after)."""
    attempt = Attempt(user_id=user.id, question_id=question_id or q.id, topic_id=q.topic_id, source=source,
                      answer=answer[:200], correct=correct, dont_know=dont_know, hint_used=hint_used,
                      seconds=max(0, min(seconds, 3600)))
    db.add(attempt)
    m = db.scalar(select(Mastery).where(Mastery.user_id == user.id, Mastery.topic_id == q.topic_id))
    before = m.p_known if m else bkt.DEFAULT.p_init
    after = bkt.update(before, correct, dont_know, qtype=q.qtype, n_options=len(q.options or []) or None)
    if m is None:
        m = Mastery(user_id=user.id, topic_id=q.topic_id, p_known=after, first_p=after)
        db.add(m)
    else:
        m.p_known = after
        m.updated_at = datetime.now(timezone.utc)
    for hook in RECORD_HOOKS:
        try:
            hook(db, user, q, attempt)
        except Exception:  # an optional feature must never lose the student's answer
            log.exception("Record hook %s failed", getattr(hook, "__name__", hook))
    db.commit()
    return before, after


def public_question(q: Question, lang: str) -> dict:
    return {"id": q.id, "topic_id": q.topic_id, "type": q.qtype,
            "text": q.text_bn if lang == "bn" else q.text_en, "text_bn": q.text_bn, "text_en": q.text_en,
            "options": q.options, "can_vary": bool(q.template)}


def topics_with_mastery(db: Session, user: User) -> list[dict]:
    mastery = get_mastery(db, user)
    out = []
    for t in db.scalars(select(Topic).order_by(Topic.id)):
        p = mastery[t.id].p_known if t.id in mastery else bkt.DEFAULT.p_init
        out.append({"id": t.id, "subject": t.subject, "chapter": t.chapter, "name_bn": t.name_bn,
                    "name_en": t.name_en, "marks_weight": t.marks_weight, "p_known": round(p, 3),
                    "status": bkt.label(p), "seen": t.id in mastery})
    return out


def recent_mistakes(db: Session, user: User, days: int = 7) -> list[str]:
    since = datetime.now(timezone.utc) - timedelta(days=days)
    rows = db.scalars(select(Attempt).where(Attempt.user_id == user.id, Attempt.correct.is_(False),
                                            Attempt.created_at >= since).order_by(Attempt.created_at.desc()))
    seen, out = set(), []
    for a in rows:
        base_id = a.question_id.split(":")[0]
        if base_id not in seen:
            seen.add(base_id)
            out.append(base_id)
    return out
