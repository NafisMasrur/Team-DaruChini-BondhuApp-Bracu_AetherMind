"""Weekly progress. Parents see totals and topics, never the student's private questions."""
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import bkt
from ..auth import current_user
from ..db import get_db
from ..models import Attempt, Mastery, Topic, User
from ..textutil import to_bn_digits

router = APIRouter(prefix="/report", tags=["report"])


def weekly_stats(db: Session, user: User) -> dict:
    since = datetime.now(timezone.utc) - timedelta(days=7)
    attempts = list(db.scalars(select(Attempt).where(Attempt.user_id == user.id, Attempt.created_at >= since)))
    topics = {t.id: t for t in db.scalars(select(Topic))}
    mastery = list(db.scalars(select(Mastery).where(Mastery.user_id == user.id)))
    days_active = len({a.created_at.date() for a in attempts})
    correct = sum(a.correct for a in attempts)
    improved = [m for m in mastery if m.p_known - m.first_p >= 0.15]
    newly_mastered = [m for m in mastery if m.p_known >= bkt.MASTERED and m.first_p < bkt.MASTERED]
    weak = sorted([m for m in mastery if m.p_known < bkt.WEAK], key=lambda m: m.p_known)
    name = lambda m, lang: getattr(topics[m.topic_id], f"name_{lang}") if m.topic_id in topics else m.topic_id
    return {
        "questions": len(attempts), "correct": correct,
        "accuracy": round(correct / len(attempts), 2) if attempts else None,
        "minutes": round(sum(a.seconds for a in attempts) / 60), "days_active": days_active,
        "improved": [{"topic_id": m.topic_id, "name_bn": name(m, "bn"), "name_en": name(m, "en"),
                      "from": round(m.first_p, 2), "to": round(m.p_known, 2)} for m in improved],
        "newly_mastered": [name(m, "en") for m in newly_mastered],
        "needs_practice": [{"topic_id": m.topic_id, "name_bn": name(m, "bn"), "name_en": name(m, "en"),
                            "p_known": round(m.p_known, 2)} for m in weak[:3]],
    }


def summary_text(user: User, s: dict, lang: str) -> str:
    who = user.name or ("আপনার সন্তান" if lang == "bn" else "Your child")
    if lang == "bn":
        lines = [f"বন্ধু সাপ্তাহিক রিপোর্ট: {who}",
                 f"এই সপ্তাহে {to_bn_digits(s['days_active'])} দিন পড়েছে, {to_bn_digits(s['minutes'])} মিনিট, "
                 f"{to_bn_digits(s['questions'])}টি প্রশ্ন।"]
        if s["improved"]:
            lines.append("উন্নতি হয়েছে: " + ", ".join(i["name_bn"] for i in s["improved"]))
        if s["needs_practice"]:
            lines.append("আরও অনুশীলন দরকার: " + ", ".join(i["name_bn"] for i in s["needs_practice"]))
        lines.append("নিয়মিত পড়ার জন্য একটু উৎসাহ দিন। 💚")
    else:
        lines = [f"Bondhu weekly report: {who}",
                 f"Studied {s['days_active']} days this week, {s['minutes']} minutes, {s['questions']} questions."]
        if s["improved"]:
            lines.append("Improved: " + ", ".join(i["name_en"] for i in s["improved"]))
        if s["needs_practice"]:
            lines.append("Needs more practice: " + ", ".join(i["name_en"] for i in s["needs_practice"]))
        lines.append("A little encouragement goes a long way.")
    return "\n".join(lines)


@router.get("/weekly")
def weekly(user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = weekly_stats(db, user)
    out = {"stats": s, "summary_bn": summary_text(user, s, "bn"), "summary_en": summary_text(user, s, "en")}
    if user.plan == "family" and user.parent_phone:
        # A share link keeps the demo simple; the WhatsApp Business API needs Meta approval.
        out["whatsapp_link"] = f"https://wa.me/88{user.parent_phone}?text={quote(out['summary_bn'])}"
    return out


@router.get("/parent")
def parent_view(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.plan != "family":
        raise HTTPException(403, "Parent reports are part of the Family plan")
    s = weekly_stats(db, user)
    return {"summary_bn": summary_text(user, s, "bn"), "stats": {k: s[k] for k in
            ("days_active", "minutes", "questions", "improved", "needs_practice")}}
