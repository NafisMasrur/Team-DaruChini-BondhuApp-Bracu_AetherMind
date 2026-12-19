"""Teacher Overview, Proactive Weakness Detection, Student Academic Profiles,
Real-time Teacher-Student Inbox, Consultations, Targeted Practice & Reassessment.
"""
import time
from collections import defaultdict
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import intervention_engine, teacher_weakness, theory_grader, topic_bank, weakness
from ..academic_models import Notification
from ..auth import current_user
from ..db import get_db
from ..models import User
from ..handles import handle_for
from ..teacher_models import (
    BatchMembership,
    TeacherAssignment,
    TeacherAttendance,
    TeacherBatch,
    TeacherClassSession,
    TeacherConsultation,
    TeacherConsultationStudent,
    TeacherExam,
    TeacherHelpMessage,
    TeacherHelpRequest,
    TeacherProfile,
    TeacherSitting,
    TeacherStudentConnection,
)
from .teacher_auth import _audit, _notify, require_teacher, teacher_workspaces

router = APIRouter(tags=["teacher academic support"])

VALID_STATUSES = (
    "new",
    "viewed",
    "in_progress",
    "awaiting_student",
    "consultation_scheduled",
    "reassessment_required",
    "resolved",
)


def _require_connected_student(db: Session, teacher_id: int, student_id: int) -> TeacherStudentConnection:
    c = db.scalar(
        select(TeacherStudentConnection).where(
            TeacherStudentConnection.teacher_id == teacher_id,
            TeacherStudentConnection.student_id == student_id,
            TeacherStudentConnection.status == "active",
        )
    )
    if not c:
        raise HTTPException(403, "This student is not actively connected to you")
    return c


# ---------------------------------------------------------------- overview & analytics

@router.get("/teacher/overview")
def teacher_overview(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, tp = ctx
    conns = list(
        db.scalars(
            select(TeacherStudentConnection).where(
                TeacherStudentConnection.teacher_id == user.id,
                TeacherStudentConnection.status == "active",
            )
        )
    )
    batches = list(
        db.scalars(
            select(TeacherBatch).where(TeacherBatch.teacher_id == user.id, TeacherBatch.archived.is_(False))
        )
    )
    workspaces = teacher_workspaces(db, user)
    inst_classes = sum(len(w.get("sections", [])) for w in workspaces if w["kind"] == "institution")
    sessions = list(
        db.scalars(
            select(TeacherClassSession).where(
                TeacherClassSession.teacher_id == user.id,
                TeacherClassSession.status == "scheduled",
            )
        )
    )
    exams = list(db.scalars(select(TeacherExam).where(TeacherExam.teacher_id == user.id)))
    upcoming_exams = [e for e in exams if e.status in ("active", "scheduled")]
    exam_ids = [e.id for e in exams]
    pending_eval = (
        len(
            list(
                db.scalars(
                    select(TeacherSitting).where(
                        TeacherSitting.exam_id.in_(exam_ids),
                        TeacherSitting.status == "awaiting_evaluation",
                    )
                )
            )
        )
        if exam_ids
        else 0
    )
    open_reqs = list(
        db.scalars(
            select(TeacherHelpRequest).where(
                TeacherHelpRequest.teacher_id == user.id,
                TeacherHelpRequest.status != "resolved",
            )
        )
    )
    unread_msgs = sum(1 for r in open_reqs if r.status == "new")
    attention = teacher_weakness.students_needing_attention(db, user.id)
    consults = list(
        db.scalars(
            select(TeacherConsultation).where(
                TeacherConsultation.teacher_id == user.id,
                TeacherConsultation.status == "scheduled",
            )
        )
    )
    unread_notes = len(
        list(
            db.scalars(
                select(Notification).where(Notification.user_id == user.id, Notification.read_at.is_(None))
            )
        )
    )
    return {
        "teacher": {"name": user.name, "teacher_code": tp.teacher_code, "verification_status": tp.verification_status, "plan": tp.plan},
        "counts": {
            "connected_students": len(conns),
            "active_batches": len(batches),
            "institutional_classes": inst_classes,
            "scheduled_sessions": len(sessions),
            "upcoming_exams": len(upcoming_exams),
            "pending_evaluations": pending_eval,
            "unread_messages": unread_msgs,
            "open_requests": len(open_reqs),
            "students_needing_attention": len(attention),
            "scheduled_consultations": len(consults),
            "unread_notifications": unread_notes,
        },
        "attention_preview": attention[:5],
        "upcoming_exams": [{"id": e.id, "title": e.title, "subject": e.subject, "closes_at": e.closes_at} for e in upcoming_exams[:5]],
        "scheduled_consultations": [
            {"id": c.id, "subject": c.subject, "topic": c.topic, "starts_at": c.starts_at, "mode": c.mode}
            for c in consults[:5]
        ],
    }


@router.get("/teacher/attention")
def list_attention_students(
    batch_id: int | None = None,
    subject: str = "",
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    rows = teacher_weakness.students_needing_attention(db, user.id, batch_id=batch_id, subject=subject or None)
    return {"items": rows}


@router.get("/teacher/analytics")
def teacher_analytics(
    batch_id: int | None = None,
    subject: str = "",
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    items = teacher_weakness.collect_teacher(db, user.id, batch_id=batch_id, subject=subject or None)
    names = weakness.user_names(db, {x["user_id"] for x in items})
    topics = sorted({(x["subject"], x["topic"]) for x in items if x["topic"]})
    students_map = defaultdict(lambda: defaultdict(list))
    for x in items:
        if x["topic"]:
            students_map[x["user_id"]][(x["subject"], x["topic"])].append(x)

    rows = []
    for uid, tmap in students_map.items():
        cells = {}
        for subj, top in topics:
            xs = tmap.get((subj, top))
            if xs:
                s = weakness.summarize(xs)
                cells[f"{subj}::{top}"] = {"mastery": s["mastery"], "status": s["status"], "evidence": s["evidence"]}
        rows.append({"student_id": uid, "student_name": names.get(uid, ""), "cells": cells})
    return {
        "topics": [{"key": f"{s}::{t}", "subject": s, "topic": t} for s, t in topics],
        "rows": rows,
    }


@router.get("/teacher/students/{student_id}/profile")
def student_academic_profile(
    student_id: int,
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    conn = _require_connected_student(db, user.id, student_id)
    student = db.get(User, student_id)
    if not student:
        raise HTTPException(404, "Student not found")

    _audit(db, user.id, "viewed_student_profile", "user", student_id, {"teacher_id": user.id})
    db.commit()

    items = teacher_weakness.collect_teacher(db, user.id, student_ids={student_id})
    topics = weakness.student_topics(items)
    trend = weakness.trend(items)

    # Batches
    batches = [
        {"id": tb.id, "name": tb.name, "subject": tb.subject}
        for _, tb in db.execute(
            select(BatchMembership, TeacherBatch)
            .join(TeacherBatch, TeacherBatch.id == BatchMembership.batch_id)
            .where(BatchMembership.student_id == student_id, TeacherBatch.teacher_id == user.id, BatchMembership.status == "active")
        )
    ]

    # Attendance summary
    att = list(
        db.scalars(
            select(TeacherAttendance).where(
                TeacherAttendance.teacher_id == user.id,
                TeacherAttendance.student_id == student_id,
            )
        )
    )
    present = sum(1 for a in att if a.status == "present")
    att_pct = round(present / len(att) * 100) if att else None

    # Consultations & assignments
    consults = [
        {
            "id": c.id,
            "subject": c.subject,
            "topic": c.topic,
            "starts_at": c.starts_at,
            "status": c.status,
            "mode": c.mode,
            "outcome": c.outcome,
            "before_after": weakness.before_after(
                [x for x in items if not c.topic or x["topic"] == c.topic],
                c.starts_at,
            ),
        }
        for c, _ in db.execute(
            select(TeacherConsultation, TeacherConsultationStudent)
            .join(TeacherConsultationStudent, TeacherConsultationStudent.consultation_id == TeacherConsultation.id)
            .where(TeacherConsultation.teacher_id == user.id, TeacherConsultationStudent.user_id == student_id)
            .order_by(TeacherConsultation.starts_at.desc())
        )
    ]

    assigns = [
        {
            "id": a.id,
            "kind": a.kind,
            "title": a.title,
            "subject": a.subject,
            "topic": a.topic,
            "status": a.status,
            "score": a.score,
            "total": a.total,
            "before_mastery": a.before_mastery,
            "after_mastery": round(a.score / a.total * 100) if a.status == "submitted" and a.total else None,
        }
        for a in db.scalars(
            select(TeacherAssignment).where(
                TeacherAssignment.teacher_id == user.id,
                TeacherAssignment.student_id == student_id,
            ).order_by(TeacherAssignment.id.desc())
        )
    ]

    reqs = [
        {"id": r.id, "subject": r.subject, "topic": r.topic, "status": r.status, "note": r.note, "created_at": r.created_at}
        for r in db.scalars(
            select(TeacherHelpRequest).where(
                TeacherHelpRequest.teacher_id == user.id,
                TeacherHelpRequest.student_id == student_id,
            ).order_by(TeacherHelpRequest.id.desc())
        )
    ]

    return {
        "student": {
            "id": student.id,
            "name": student.name,
            "student_code": student.student_code,
            "student_handle": handle_for(db, student),
            "klass": student.klass,
            "group": student.group,
            "connected_subjects": conn.subjects,
            "sharing_prefs": conn.sharing_prefs,
        },
        "batches": batches,
        "attendance": {"total": len(att), "present": present, "percentage": att_pct},
        "topics": topics,
        "trend": trend,
        "consultations": consults,
        "assignments": assigns,
        "help_requests": reqs,
        "evidence": items[-40:],
    }


# ---------------------------------------------------------------- inbox & personal notes

class HelpRequestIn(BaseModel):
    teacher_id: int
    scope: Literal["exam", "subject", "chapter", "topic", "question", "cq_part"] = "question"
    exam_id: int | None = None
    sitting_id: int | None = None
    question_index: int | None = None
    part: str = Field(default="", max_length=8)
    subject: str = Field(default="", max_length=40)
    chapter: str = Field(default="", max_length=120)
    topic: str = Field(default="", max_length=120)
    reasons: list[str] = Field(default_factory=list)
    wants: list[str] = Field(default_factory=list)
    note: str = Field(min_length=1, max_length=3000)


class ReplyIn(BaseModel):
    body: str = Field(min_length=1, max_length=3000)
    kind: Literal["message", "explanation", "material"] = "message"
    link: str = Field(default="", max_length=300)
    private: bool = False
    status: str | None = None


@router.post("/student/teacher-help", status_code=status.HTTP_201_CREATED)
def student_send_help_request(body: HelpRequestIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    _require_connected_student(db, body.teacher_id, user.id)
    now = time.time()
    req = TeacherHelpRequest(
        teacher_id=body.teacher_id,
        student_id=user.id,
        scope=body.scope,
        exam_id=body.exam_id,
        sitting_id=body.sitting_id,
        question_index=body.question_index,
        part=body.part,
        subject=body.subject.strip(),
        chapter=body.chapter.strip(),
        topic=body.topic.strip(),
        reasons=body.reasons,
        wants=body.wants,
        note=body.note.strip(),
        status="new",
        created_at=now,
        updated_at=now,
    )
    db.add(req)
    db.flush()
    db.add(
        TeacherHelpMessage(
            request_id=req.id,
            author_id=user.id,
            role="student",
            kind="message",
            body=body.note.strip(),
            private=False,
            created_at=now,
        )
    )
    _notify(
        db,
        body.teacher_id,
        "help_request",
        f"{user.name} সাহায্য চেয়েছে",
        f"{body.topic or body.subject}: {body.note.strip()[:120]}",
        "teacher_help",
        req.id,
    )
    db.commit()
    return {"id": req.id, "status": req.status}


@router.get("/student/teacher-help")
def student_list_help_requests(user: User = Depends(current_user), db: Session = Depends(get_db)):
    reqs = list(
        db.scalars(
            select(TeacherHelpRequest)
            .where(TeacherHelpRequest.student_id == user.id)
            .order_by(TeacherHelpRequest.updated_at.desc())
        )
    )
    teachers = {u.id: u.name for u in db.scalars(select(User).where(User.id.in_([r.teacher_id for r in reqs])))} if reqs else {}
    req_ids = [r.id for r in reqs]
    msgs_by_req = defaultdict(list)
    if req_ids:
        for m in db.scalars(
            select(TeacherHelpMessage)
            .where(TeacherHelpMessage.request_id.in_(req_ids), TeacherHelpMessage.private.is_(False))
            .order_by(TeacherHelpMessage.created_at)
        ):
            msgs_by_req[m.request_id].append(
                {"id": m.id, "role": m.role, "kind": m.kind, "body": m.body, "link": m.link, "created_at": m.created_at}
            )
    return {
        "requests": [
            {
                "id": r.id,
                "teacher_id": r.teacher_id,
                "teacher_name": teachers.get(r.teacher_id, ""),
                "subject": r.subject,
                "topic": r.topic,
                "reasons": r.reasons,
                "wants": r.wants,
                "note": r.note,
                "status": r.status,
                "created_at": r.created_at,
                "updated_at": r.updated_at,
                "messages": msgs_by_req.get(r.id, []),
            }
            for r in reqs
        ]
    }


@router.post("/student/teacher-help/{req_id}/reply")
def student_reply_help(req_id: int, body: ReplyIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    r = db.get(TeacherHelpRequest, req_id)
    if not r or r.student_id != user.id:
        raise HTTPException(404, "Request not found")
    now = time.time()
    db.add(TeacherHelpMessage(request_id=req_id, author_id=user.id, role="student", kind="message", body=body.body.strip(), private=False, created_at=now))
    r.updated_at = now
    if r.status == "awaiting_student":
        r.status = "in_progress"
    _notify(db, r.teacher_id, "help_reply", f"{user.name} উত্তর দিয়েছে", body.body.strip()[:120], "teacher_help", r.id)
    db.commit()
    return {"ok": True}


@router.get("/teacher/inbox")
def teacher_inbox(status_filter: str = Query(default="", alias="status"), ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    stmt = select(TeacherHelpRequest).where(TeacherHelpRequest.teacher_id == user.id)
    if status_filter:
        stmt = stmt.where(TeacherHelpRequest.status == status_filter)
    reqs = list(db.scalars(stmt.order_by(TeacherHelpRequest.updated_at.desc())))
    names = weakness.user_names(db, {r.student_id for r in reqs})
    req_ids = [r.id for r in reqs]
    msgs_by_req = defaultdict(list)
    if req_ids:
        for m in db.scalars(select(TeacherHelpMessage).where(TeacherHelpMessage.request_id.in_(req_ids)).order_by(TeacherHelpMessage.created_at)):
            msgs_by_req[m.request_id].append(
                {"id": m.id, "role": m.role, "kind": m.kind, "body": m.body, "link": m.link, "private": m.private, "created_at": m.created_at}
            )
    return {
        "requests": [
            {
                "id": r.id,
                "student_id": r.student_id,
                "student_name": names.get(r.student_id, ""),
                "scope": r.scope,
                "subject": r.subject,
                "chapter": r.chapter,
                "topic": r.topic,
                "reasons": r.reasons,
                "wants": r.wants,
                "note": r.note,
                "status": r.status,
                "created_at": r.created_at,
                "updated_at": r.updated_at,
                "messages": msgs_by_req.get(r.id, []),
            }
            for r in reqs
        ]
    }


@router.post("/teacher/inbox/{req_id}/reply")
def teacher_reply_inbox(req_id: int, body: ReplyIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    r = db.get(TeacherHelpRequest, req_id)
    if not r or r.teacher_id != user.id:
        raise HTTPException(404, "Request not found")
    now = time.time()
    db.add(
        TeacherHelpMessage(
            request_id=req_id,
            author_id=user.id,
            role="teacher",
            kind=body.kind,
            body=body.body.strip(),
            link=body.link.strip(),
            private=body.private,
            created_at=now,
        )
    )
    if body.status and body.status in VALID_STATUSES:
        r.status = body.status
    elif not body.private and r.status == "new":
        r.status = "in_progress"
    r.updated_at = now
    if not body.private:
        _notify(db, r.student_id, "teacher_reply", f"{user.name} উত্তর দিয়েছেন", body.body.strip()[:120], "teacher_help", r.id)
    db.commit()
    return {"ok": True, "status": r.status}


# ---------------------------------------------------------------- consultations

class ConsultationIn(BaseModel):
    student_ids: list[int] = Field(min_length=1, max_length=30)
    kind: Literal["individual", "group"] = "individual"
    mode: Literal["physical", "online"] = "online"
    subject: str = Field(default="", max_length=40)
    topic: str = Field(default="", max_length=120)
    starts_at: float
    duration_minutes: int = Field(default=30, ge=10, le=180)
    location: str = Field(default="", max_length=300)
    instructions: str = Field(default="", max_length=1000)
    private_note: str = Field(default="", max_length=1000)
    request_id: int | None = None
    proactive: bool = False


class ConsultationPatchIn(BaseModel):
    status: Literal["scheduled", "completed", "cancelled"] | None = None
    outcome: str | None = Field(default=None, max_length=1000)


class ConsultationAckIn(BaseModel):
    ack: Literal["confirmed", "reschedule_requested"]
    note: str = Field(default="", max_length=300)


@router.get("/teacher/consultations")
def list_teacher_consultations(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    rows = list(db.scalars(select(TeacherConsultation).where(TeacherConsultation.teacher_id == user.id).order_by(TeacherConsultation.starts_at.desc())))
    cids = [c.id for c in rows]
    stu_map = defaultdict(list)
    if cids:
        for cs, u in db.execute(
            select(TeacherConsultationStudent, User)
            .join(User, User.id == TeacherConsultationStudent.user_id)
            .where(TeacherConsultationStudent.consultation_id.in_(cids))
        ):
            stu_map[cs.consultation_id].append(
                {"student_id": u.id, "student_name": u.name, "student_ack": cs.student_ack, "student_note": cs.student_note, "attended": cs.attended}
            )
    return {
        "consultations": [
            {
                "id": c.id,
                "kind": c.kind,
                "mode": c.mode,
                "subject": c.subject,
                "topic": c.topic,
                "starts_at": c.starts_at,
                "duration_minutes": c.duration_minutes,
                "location": c.location,
                "instructions": c.instructions,
                "private_note": c.private_note,
                "status": c.status,
                "proactive": c.proactive,
                "outcome": c.outcome,
                "students": stu_map.get(c.id, []),
            }
            for c in rows
        ]
    }


@router.post("/teacher/consultations", status_code=status.HTTP_201_CREATED)
def create_teacher_consultation(body: ConsultationIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    for sid in body.student_ids:
        _require_connected_student(db, user.id, sid)
    c = TeacherConsultation(
        teacher_id=user.id,
        kind=body.kind,
        mode=body.mode,
        subject=body.subject.strip(),
        topic=body.topic.strip(),
        starts_at=body.starts_at,
        duration_minutes=body.duration_minutes,
        location=body.location.strip(),
        instructions=body.instructions.strip(),
        private_note=body.private_note.strip(),
        request_id=body.request_id,
        proactive=body.proactive,
        created_at=time.time(),
    )
    db.add(c)
    db.flush()
    for sid in set(body.student_ids):
        db.add(TeacherConsultationStudent(consultation_id=c.id, user_id=sid))
        _notify(db, sid, "consultation", f"পরামর্শ সেশন: {c.topic or c.subject}", f"শিক্ষক: {user.name} · {c.location}", "teacher_consultation", c.id)
    if body.request_id:
        req = db.get(TeacherHelpRequest, body.request_id)
        if req and req.teacher_id == user.id:
            req.status = "consultation_scheduled"
            req.updated_at = time.time()
    db.commit()
    return {"id": c.id}


@router.patch("/teacher/consultations/{cid}")
def update_teacher_consultation(cid: int, body: ConsultationPatchIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    c = db.get(TeacherConsultation, cid)
    if not c or c.teacher_id != user.id:
        raise HTTPException(404, "Consultation not found")
    if body.status is not None:
        c.status = body.status
    if body.outcome is not None:
        c.outcome = body.outcome.strip()
    db.commit()
    return {"ok": True}


@router.get("/student/teacher-consultations")
def student_teacher_consultations(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = list(
        db.execute(
            select(TeacherConsultation, TeacherConsultationStudent, User)
            .join(TeacherConsultationStudent, TeacherConsultationStudent.consultation_id == TeacherConsultation.id)
            .join(User, User.id == TeacherConsultation.teacher_id)
            .where(TeacherConsultationStudent.user_id == user.id)
            .order_by(TeacherConsultation.starts_at.desc())
        )
    )
    # Never expose private_note or outcome to student!
    return {
        "consultations": [
            {
                "id": c.id,
                "teacher_id": c.teacher_id,
                "teacher_name": tu.name,
                "kind": c.kind,
                "mode": c.mode,
                "subject": c.subject,
                "topic": c.topic,
                "starts_at": c.starts_at,
                "duration_minutes": c.duration_minutes,
                "location": c.location,
                "instructions": c.instructions,
                "status": c.status,
                "student_ack": cs.student_ack,
                "student_note": cs.student_note,
            }
            for c, cs, tu in rows
        ]
    }


@router.post("/student/teacher-consultations/{cid}/ack")
def student_ack_consultation(cid: int, body: ConsultationAckIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    cs = db.scalar(
        select(TeacherConsultationStudent).where(
            TeacherConsultationStudent.consultation_id == cid,
            TeacherConsultationStudent.user_id == user.id,
        )
    )
    if not cs:
        raise HTTPException(404, "Consultation not found")
    cs.student_ack = body.ack
    cs.student_note = body.note.strip()
    c = db.get(TeacherConsultation, cid)
    if c:
        _notify(db, c.teacher_id, "consultation_ack", f"{user.name} পরামর্শের সময় নিয়ে জানিয়েছে: {body.ack}", body.note.strip(), "teacher_consultation", cid)
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- targeted practice & reassessment

class ReassessmentIn(BaseModel):
    student_id: int
    kind: Literal["practice", "reassessment"] = "reassessment"
    title: str = Field(min_length=2, max_length=160)
    subject: str = Field(default="physics", max_length=40)
    topic: str = Field(default="", max_length=120)
    note: str = Field(default="", max_length=600)
    questions: list[dict] = Field(default_factory=list)
    consultation_id: int | None = None
    request_id: int | None = None


class AssignmentSubmitIn(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)


@router.get("/teacher/reassessments")
def list_teacher_reassessments(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    rows = list(db.scalars(select(TeacherAssignment).where(TeacherAssignment.teacher_id == user.id).order_by(TeacherAssignment.id.desc())))
    names = weakness.user_names(db, {r.student_id for r in rows})
    return {
        "assignments": [
            {
                "id": a.id,
                "student_id": a.student_id,
                "student_name": names.get(a.student_id, ""),
                "kind": a.kind,
                "title": a.title,
                "subject": a.subject,
                "topic": a.topic,
                "status": a.status,
                "score": a.score,
                "total": a.total,
                "before_mastery": a.before_mastery,
                "after_mastery": round(a.score / a.total * 100) if a.status == "submitted" and a.total else None,
                "improvement": (round(a.score / a.total * 100) - a.before_mastery) if a.status == "submitted" and a.total and a.before_mastery is not None else None,
                "created_at": a.created_at,
                "submitted_at": a.submitted_at,
            }
            for a in rows
        ]
    }


@router.post("/teacher/reassessments", status_code=status.HTTP_201_CREATED)
def create_teacher_reassessment(body: ReassessmentIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    _require_connected_student(db, user.id, body.student_id)
    items = teacher_weakness.collect_teacher(db, user.id, student_ids={body.student_id}, subject=body.subject or None)
    if body.topic:
        topic_items = [x for x in items if x["topic"] == body.topic]
    else:
        topic_items = items
    before = weakness.summarize(topic_items)["mastery"] if topic_items else None

    qs = list(body.questions)
    if not qs:
        qs = topic_bank.for_topic(body.subject, body.topic, 3)
    if not qs:
        raise HTTPException(422, "Provide questions or select a topic with available questions")

    a = TeacherAssignment(
        teacher_id=user.id,
        student_id=body.student_id,
        kind=body.kind,
        title=body.title.strip(),
        subject=body.subject.strip(),
        topic=body.topic.strip(),
        note=body.note.strip(),
        questions=qs,
        total=len(qs),
        before_mastery=before,
        consultation_id=body.consultation_id,
        request_id=body.request_id,
        created_at=time.time(),
    )
    db.add(a)
    db.flush()
    _notify(db, body.student_id, "reassessment", f"নতুন {'পুনর্মূল্যায়ন' if body.kind == 'reassessment' else 'অনুশীলন'}: {a.title}", f"শিক্ষক: {user.name}", "teacher_assignment", a.id)
    db.commit()
    return {"id": a.id, "total": a.total, "before_mastery": before}


@router.get("/student/teacher-assignments")
def student_teacher_assignments(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = list(db.scalars(select(TeacherAssignment).where(TeacherAssignment.student_id == user.id).order_by(TeacherAssignment.id.desc())))
    teachers = {u.id: u.name for u in db.scalars(select(User).where(User.id.in_([r.teacher_id for r in rows])))} if rows else {}
    return {
        "assignments": [
            {
                "id": a.id,
                "teacher_id": a.teacher_id,
                "teacher_name": teachers.get(a.teacher_id, ""),
                "kind": a.kind,
                "title": a.title,
                "subject": a.subject,
                "topic": a.topic,
                "note": a.note,
                "status": a.status,
                "score": a.score,
                "total": a.total,
                "before_mastery": a.before_mastery,
                "questions": (
                    [{"index": i, "text": q.get("text"), "options": q.get("options", [])} for i, q in enumerate(a.questions)]
                    if a.status == "assigned"
                    else a.questions
                ),
                "result": a.result if a.status == "submitted" else [],
            }
            for a in rows
        ]
    }


@router.post("/student/teacher-assignments/{aid}/submit")
def submit_teacher_assignment(aid: int, body: AssignmentSubmitIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = db.get(TeacherAssignment, aid)
    if not a or a.student_id != user.id:
        raise HTTPException(404, "Assignment not found")
    if a.status == "submitted":
        return {"score": a.score, "total": a.total}
    score = 0
    res = []
    for i, q in enumerate(a.questions):
        chosen = body.answers.get(str(i))
        ok = chosen is not None and chosen == q.get("correct")
        if ok:
            score += 1
        res.append({"question": i, "outcome": "correct" if ok else ("unanswered" if chosen is None else "incorrect")})
    a.answers = body.answers
    a.result = res
    a.score = score
    a.status = "submitted"
    a.submitted_at = time.time()
    after = round(score / a.total * 100) if a.total else 0
    _notify(db, a.teacher_id, "assignment_submitted", f"{user.name} '{a.title}' সম্পন্ন করেছে", f"স্কোর: {score}/{a.total} ({after}%)", "teacher_assignment", a.id)
    db.commit()
    return {"score": score, "total": a.total, "after_mastery": after, "before_mastery": a.before_mastery}


# ---------------------------------------------------------------- non-LLM intelligence endpoints

class TheorySuggestIn(BaseModel):
    answer_text: str = ""
    model_answer: str = ""
    rubric: list[dict | str] | None = None
    max_marks: float = 2.0
    keywords: list[str] | None = None


class MistakeExplainIn(BaseModel):
    question: dict
    chosen_index: int | None = None
    student_history: dict | None = None
    lang: str = "bn"


@router.get("/teacher/recommendations")
def get_teacher_recommendations(
    batch_id: int | None = None,
    subject: str | None = None,
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    return {"recommendations": intervention_engine.teacher_recommendations(db, user.id, batch_id=batch_id, subject=subject)}


@router.get("/teacher/class-analysis")
def get_teacher_class_analysis(
    batch_id: int | None = None,
    subject: str | None = None,
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    return intervention_engine.class_analysis(db, user.id, batch_id=batch_id, subject=subject)


@router.post("/teacher/cq/auto-suggest")
def cq_auto_suggest(
    body: TheorySuggestIn,
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
):
    return theory_grader.grade_theory_answer(
        answer_text=body.answer_text,
        model_answer=body.model_answer,
        rubric=body.rubric,
        max_marks=body.max_marks,
        keywords=body.keywords,
    )


@router.post("/explain/mistake")
def explain_mistake(body: MistakeExplainIn, user: User = Depends(current_user)):
    return intervention_engine.personalized_explanation(
        question=body.question,
        chosen_index=body.chosen_index,
        student_history=body.student_history,
        lang=body.lang or user.language or "bn",
    )
