"""Evidence-based weakness detection and improvement measurement for independent teachers.

Reuses app/weakness.py's summarize(), student_topics(), trend(), and before_after()
so independent teacher analytics use the exact same rules and thresholds
(MIN_EVIDENCE=3, Strong >=75%, Practice 50-74%, Intervention <50%) as institutions.
"""
from collections import defaultdict

from sqlalchemy import select

from . import weakness
from .teacher_models import (
    BatchMembership,
    TeacherAssignment,
    TeacherCqAnswer,
    TeacherExam,
    TeacherSitting,
    TeacherStudentConnection,
)


def collect_teacher(
    db,
    teacher_id: int,
    student_ids: set[int] | None = None,
    batch_id: int | None = None,
    subject: str | None = None,
    include_assignments: bool = True,
) -> list[dict]:
    """Collect all submitted exam + assignment evidence items for one independent teacher."""
    conns = {
        c.student_id: c
        for c in db.scalars(
            select(TeacherStudentConnection).where(
                TeacherStudentConnection.teacher_id == teacher_id,
                TeacherStudentConnection.status == "active",
            )
        )
    }
    if not conns:
        return []

    allowed_ids = set(conns.keys())
    if student_ids is not None:
        allowed_ids &= set(student_ids)
    if batch_id is not None:
        batch_ids = set(
            db.scalars(
                select(BatchMembership.student_id).where(
                    BatchMembership.batch_id == batch_id,
                    BatchMembership.status == "active",
                )
            )
        )
        allowed_ids &= batch_ids
    if not allowed_ids:
        return []

    q = (
        select(TeacherSitting, TeacherExam)
        .join(TeacherExam, TeacherExam.id == TeacherSitting.exam_id)
        .where(
            TeacherExam.teacher_id == teacher_id,
            TeacherSitting.student_id.in_(allowed_ids),
            TeacherSitting.submitted_at.is_not(None),
        )
    )
    rows = list(db.execute(q))
    sitting_ids = [s.id for s, _ in rows]
    cq = defaultdict(dict)
    if sitting_ids:
        for a in db.scalars(select(TeacherCqAnswer).where(TeacherCqAnswer.sitting_id.in_(sitting_ids))):
            cq[a.sitting_id][(a.question_index, a.part)] = a

    out = []
    for s, e in rows:
        at = s.submitted_at
        for i, qq in enumerate(e.questions):
            q_subj = qq.get("subject") or e.subject
            if subject and q_subj != subject:
                continue
            q_copy = dict(qq)
            q_copy["level"] = e.level
            q_copy.setdefault("subject", e.subject)
            q_copy.setdefault("chapter", e.chapter or e.topic)
            q_copy.setdefault("topic", e.topic)
            for item in weakness._q_items(q_copy, i, s.answers or {}, None, cq[s.id]):
                item.update(
                    user_id=s.student_id,
                    source="exam",
                    exam_id=e.id,
                    exam=e.title,
                    sitting_id=s.id,
                    at=at,
                )
                out.append(item)

    if include_assignments:
        aq = select(TeacherAssignment).where(
            TeacherAssignment.teacher_id == teacher_id,
            TeacherAssignment.student_id.in_(allowed_ids),
            TeacherAssignment.status == "submitted",
        )
        for a in db.scalars(aq):
            if subject and a.subject != subject:
                continue
            for i, qq in enumerate(a.questions):
                q_copy = dict(qq)
                q_copy.setdefault("subject", a.subject)
                q_copy.setdefault("topic", a.topic)
                for item in weakness._q_items(q_copy, i, a.answers or {}, None, {}):
                    item.update(
                        user_id=a.student_id,
                        source=a.kind,
                        exam_id=None,
                        exam=a.title,
                        assignment_id=a.id,
                        at=a.submitted_at,
                    )
                    out.append(item)

    out.sort(key=lambda x: x["at"])
    return out


def students_needing_attention(db, teacher_id: int, batch_id: int | None = None, subject: str | None = None) -> list[dict]:
    """Proactive weakness detection: identifies struggling students even if they never asked for help."""
    items = collect_teacher(db, teacher_id, batch_id=batch_id, subject=subject)
    if not items:
        return []
    names = weakness.user_names(db, {x["user_id"] for x in items})
    out = []
    for (uid, subj, chap, topic), xs in weakness.by(items, "user_id", "subject", "chapter", "topic").items():
        s = weakness.summarize(xs)
        if s["status"] not in ("intervention", "practice"):
            continue
        # Count distinct exams with mistakes
        qtypes = sorted({x["question_type"] for x in xs if x["outcome"] in ("incorrect", "unanswered") and x.get("question_type")})
        out.append(
            {
                "student_id": uid,
                "student_name": names.get(uid, ""),
                "subject": subj,
                "chapter": chap,
                "topic": topic,
                "question_type": qtypes[0] if qtypes else "",
                "total_attempts": s["evidence"],
                "correct": s["correct"],
                "incorrect": s["incorrect"],
                "unanswered": s["unanswered"],
                "accuracy": s["mastery"],
                "status": s["status"],
                "confidence": s["confidence"],
                "repeated_exams": len(s["repeated"]) > 0 or s["exams"] >= 2,
                "mistake_kinds": s["mistake_kinds"],
                "recommended_action": "individual_consultation" if s["status"] == "intervention" else "targeted_practice",
            }
        )
    out.sort(key=lambda r: (0 if r["status"] == "intervention" else 1, r["accuracy"] if r["accuracy"] is not None else 101))
    return out
