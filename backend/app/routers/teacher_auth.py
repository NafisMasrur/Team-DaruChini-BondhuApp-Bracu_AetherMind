"""Teacher registration, independent workspaces, Bondhu IDs, secret invitation codes,
bidirectional student-teacher connections, private batches, and institutional invitations.
"""
import secrets
import time
from collections import defaultdict
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from .. import entitlements
from ..academic_models import Notification
from ..auth import check_pin, current_user, hash_pin, make_token, normalize_phone
from ..campus_models import Campus, CampusSection, CampusStaff, Enrollment, SectionTeacher
from ..db import get_db
from ..models import User
from ..teacher_models import (
    AuditLog,
    BatchMembership,
    InstitutionTeacherInvite,
    TeacherBatch,
    TeacherInviteCode,
    TeacherProfile,
    TeacherStudentConnection,
)

router = APIRouter(tags=["teacher ecosystem"])

_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
_CODE_ATTEMPTS: dict[int, list[float]] = defaultdict(list)


def _rand_code(prefix: str, length: int = 6) -> str:
    return prefix + "".join(secrets.choice(_ALPHABET) for _ in range(length))


def ensure_student_code(db: Session, user: User) -> str:
    if user.student_code:
        return user.student_code
    for _ in range(12):
        code = _rand_code("BND-STU-", 6)
        if not db.scalar(select(User.id).where(User.student_code == code)):
            user.student_code = code
            db.commit()
            return code
    raise HTTPException(500, "Could not allocate student code")


def _new_teacher_code(db: Session) -> str:
    for _ in range(12):
        code = _rand_code("BND-TCH-", 6)
        if not db.scalar(select(TeacherProfile.id).where(TeacherProfile.teacher_code == code)):
            return code
    raise HTTPException(500, "Could not allocate teacher code")


def _new_invite_code(db: Session, prefix: str = "TCH-") -> str:
    for _ in range(12):
        code = _rand_code(prefix, 8)
        if not db.scalar(select(TeacherInviteCode.id).where(TeacherInviteCode.code == code)):
            return code
    raise HTTPException(500, "Could not allocate invite code")


def _audit(db: Session, actor_id: int, action: str, target_type: str = "", target_id: int | None = None, detail: dict | None = None):
    db.add(AuditLog(actor_id=actor_id, action=action, target_type=target_type, target_id=target_id, detail=detail or {}, created_at=time.time()))


def _notify(db: Session, user_id: int, kind: str, title: str, body: str = "", ref_type: str = "", ref_id: int | None = None, campus_id: int | None = None):
    db.add(Notification(user_id=user_id, campus_id=campus_id, kind=kind, title=title[:200], body=body[:600],
                        ref_type=ref_type, ref_id=ref_id, created_at=time.time()))


def require_teacher(user: User = Depends(current_user), db: Session = Depends(get_db)) -> tuple[User, TeacherProfile]:
    tp = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user.id))
    if tp is None:
        raise HTTPException(403, "Teacher profile required. Activate or register as a teacher first.")
    return user, tp


def teacher_workspaces(db: Session, user: User) -> list[dict]:
    """Return the teacher's personal workspace plus every authorized institutional workspace."""
    workspaces = [{"id": "private", "kind": "private", "label": "আমার প্রাইভেট শিক্ষার্থী", "label_en": "My Private Students", "campus_id": None}]
    staff_rows = list(
        db.execute(
            select(CampusStaff, Campus)
            .join(Campus, Campus.id == CampusStaff.campus_id)
            .where(CampusStaff.user_id == user.id)
        )
    )
    for st, camp in staff_rows:
        sec_rows = list(
            db.execute(
                select(SectionTeacher, CampusSection)
                .join(CampusSection, CampusSection.id == SectionTeacher.section_id)
                .where(CampusSection.campus_id == camp.id, SectionTeacher.user_id == user.id)
            )
        )
        sections = [
            {
                "section_id": sec.id,
                "label": f"{sec.klass} · {sec.group} · {sec.section}".replace(" ·  · ", " · "),
                "subject": st_sec.subject,
                "paper": st_sec.paper,
                "is_class_teacher": st_sec.is_class_teacher,
            }
            for st_sec, sec in sec_rows
        ]
        workspaces.append(
            {
                "id": f"campus:{camp.id}",
                "kind": "institution",
                "campus_id": camp.id,
                "label": camp.name,
                "label_en": camp.name,
                "institution_kind": camp.kind,
                "role": st.role,
                "sections": sections,
            }
        )
    return workspaces


def _teacher_payload(db: Session, user: User, tp: TeacherProfile) -> dict:
    active_private = db.scalar(
        select(func.count(TeacherStudentConnection.id)).where(
            TeacherStudentConnection.teacher_id == user.id,
            TeacherStudentConnection.status == "active",
        )
    ) or 0
    return {
        "user_id": user.id,
        "name": user.name,
        "phone": user.phone,
        "language": user.language,
        "teacher_code": tp.teacher_code,
        "teacher_type": tp.teacher_type or "individual",
        "email": tp.email,
        "subjects": tp.subjects,
        "qualifications": tp.qualifications,
        "experience_years": tp.experience_years,
        "levels": tp.levels,
        "classes": tp.classes,
        "medium": tp.medium,
        "avatar_url": tp.avatar_url,
        "bio": tp.bio,
        "affiliations_note": tp.affiliations_note,
        "verification_status": tp.verification_status,
        "plan": tp.plan,
        "entitlements": entitlements.teacher_entitlements(tp.plan),
        "active_independent_students": active_private,
        "workspaces": teacher_workspaces(db, user),
    }


# ---------------------------------------------------------------- registration, activation & login

class TeachingContext(BaseModel):
    institution_name: str = Field(default="", max_length=120)
    institution_code: str = Field(default="", max_length=32)


class TeacherRegisterIn(TeachingContext):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(min_length=10, max_length=20)
    pin: str = Field(min_length=4, max_length=6)
    teacher_type: Literal["individual", "institutional", "both"] = "individual"
    email: str = Field(default="", max_length=120)
    subjects: list[str] = Field(default_factory=list, max_length=12)
    qualifications: str = Field(default="", max_length=300)
    experience_years: int = Field(default=0, ge=0, le=60)
    levels: list[str] = Field(default_factory=lambda: ["SSC"])
    classes: list[int] = Field(default_factory=lambda: [9, 10])
    medium: Literal["bn", "en", "both"] = "bn"
    avatar_url: str = Field(default="", max_length=500)
    bio: str = Field(default="", max_length=2000)
    affiliations_note: str = Field(default="", max_length=300)
    language: Literal["bn", "en"] = "bn"


class TeacherActivateIn(TeachingContext):
    teacher_type: Literal["individual", "institutional", "both"] = "individual"
    email: str = Field(default="", max_length=120)
    subjects: list[str] = Field(default_factory=list, max_length=12)
    qualifications: str = Field(default="", max_length=300)
    experience_years: int = Field(default=0, ge=0, le=60)
    levels: list[str] = Field(default_factory=lambda: ["SSC"])
    classes: list[int] = Field(default_factory=lambda: [9, 10])
    medium: Literal["bn", "en", "both"] = "bn"
    bio: str = Field(default="", max_length=2000)
    affiliations_note: str = Field(default="", max_length=300)


class TeacherLoginIn(BaseModel):
    phone: str
    pin: str


class TeacherUpdateIn(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    teacher_type: Literal["individual", "institutional", "both"] | None = None
    email: str | None = Field(default=None, max_length=120)
    subjects: list[str] | None = None
    qualifications: str | None = Field(default=None, max_length=300)
    experience_years: int | None = Field(default=None, ge=0, le=60)
    levels: list[str] | None = None
    classes: list[int] | None = None
    medium: Literal["bn", "en", "both"] | None = None
    avatar_url: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=2000)
    affiliations_note: str | None = Field(default=None, max_length=300)
    request_verification: bool = False


def _validate_assignments(db, campus_id, assignments):
    for a in assignments:
        sec = db.get(CampusSection, a["section_id"]) if type(a.get("section_id")) is int else None
        if not sec or sec.campus_id != campus_id or not isinstance(a.get("subject"), str) or not a["subject"].strip():
            raise HTTPException(422, "Choose a section and subject in this institution")


def _join_at_signup(db, user, body):
    if body.teacher_type == "individual":
        return
    inv = db.scalar(select(InstitutionTeacherInvite).where(
        InstitutionTeacherInvite.invite_code == body.institution_code.strip().upper()))
    if (not inv or inv.status != "pending" or inv.teacher_user_id not in (None, user.id)
            or not inv.assignments or db.get(Campus, inv.campus_id).name.strip().casefold() != body.institution_name.strip().casefold()):
        raise HTTPException(422, "প্রতিষ্ঠানের নাম ও শিক্ষক কোড যাচাই করুন। প্রয়োজনে নতুন কোড নিন।")
    _validate_assignments(db, inv.campus_id, inv.assignments)
    if not all(a["subject"].strip() in body.subjects for a in inv.assignments):
        raise HTTPException(422, "আমন্ত্রণে নির্ধারিত বিষয় নির্বাচন করুন।")
    claimed = db.execute(update(InstitutionTeacherInvite).where(
        InstitutionTeacherInvite.id == inv.id, InstitutionTeacherInvite.status == "pending"
    ).values(status="accepted", teacher_user_id=user.id, decided_at=time.time()))
    if claimed.rowcount != 1:
        raise HTTPException(409, "Invitation already used")
    if not db.scalar(select(CampusStaff).filter_by(campus_id=inv.campus_id, user_id=user.id)):
        db.add(CampusStaff(campus_id=inv.campus_id, user_id=user.id, role="teacher"))
    for a in inv.assignments:
        key = dict(section_id=a["section_id"], user_id=user.id, subject=a["subject"].strip())
        if not db.scalar(select(SectionTeacher).filter_by(**key)):
            db.add(SectionTeacher(**key, paper=str(a.get("paper") or ""), is_class_teacher=bool(a.get("is_class_teacher"))))
    _audit(db, user.id, "accepted_signup_invite", "institution_invite", inv.id)


@router.get("/teacher/signup-options")
def signup_options():
    return {"types": ["individual", "institutional", "both"], "invite_days": None}


@router.post("/teacher/register", status_code=status.HTTP_201_CREATED)
def register_teacher(body: TeacherRegisterIn, db: Session = Depends(get_db)):
    phone = normalize_phone(body.phone)
    if db.scalar(select(User).where(User.phone == phone)):
        raise HTTPException(409, "This number already has a Bondhu account. Sign in and activate your teacher profile.")
    user = User(
        phone=phone,
        pin_hash=hash_pin(body.pin),
        name=body.name.strip(),
        klass=10,
        group="science",
        language=body.language,
        student_code=_rand_code("BND-STU-", 6),
    )
    db.add(user)
    db.flush()
    tp = TeacherProfile(
        user_id=user.id,
        teacher_code=_new_teacher_code(db),
        teacher_type=body.teacher_type,
        email=body.email.strip(),
        subjects=body.subjects,
        qualifications=body.qualifications.strip(),
        experience_years=body.experience_years,
        levels=body.levels,
        classes=body.classes,
        medium=body.medium,
        avatar_url=body.avatar_url.strip(),
        bio=body.bio.strip(),
        affiliations_note=body.affiliations_note.strip(),
        verification_status="unverified",
        plan="free",
        created_at=time.time(),
    )
    db.add(tp)
    _join_at_signup(db, user, body)
    _audit(db, user.id, "teacher_registered", "teacher_profile", user.id, {"teacher_code": tp.teacher_code})
    db.commit()
    return {"token": make_token(user), "teacher": _teacher_payload(db, user, tp)}


@router.post("/teacher/activate", status_code=status.HTTP_201_CREATED)
def activate_teacher(body: TeacherActivateIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Existing Bondhu users activate a TeacherProfile on the same account without creating duplicates."""
    existing = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user.id))
    if existing:
        return {"teacher": _teacher_payload(db, user, existing)}
    ensure_student_code(db, user)
    tp = TeacherProfile(
        user_id=user.id,
        teacher_code=_new_teacher_code(db),
        teacher_type=body.teacher_type,
        email=body.email.strip(),
        subjects=body.subjects,
        qualifications=body.qualifications.strip(),
        experience_years=body.experience_years,
        levels=body.levels,
        classes=body.classes,
        medium=body.medium,
        bio=body.bio.strip(),
        affiliations_note=body.affiliations_note.strip(),
        verification_status="unverified",
        plan="free",
        created_at=time.time(),
    )
    db.add(tp)
    _join_at_signup(db, user, body)
    _audit(db, user.id, "teacher_activated", "teacher_profile", user.id, {"teacher_code": tp.teacher_code})
    db.commit()
    return {"teacher": _teacher_payload(db, user, tp)}


@router.post("/teacher/login")
def login_teacher(body: TeacherLoginIn, db: Session = Depends(get_db)):
    phone = normalize_phone(body.phone)
    user = db.scalar(select(User).where(User.phone == phone))
    if not user or not check_pin(body.pin, user.pin_hash):
        raise HTTPException(401, "Wrong number or PIN")
    tp = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user.id))
    if tp is None:
        raise HTTPException(403, "No teacher profile on this account yet. Use teacher registration or activation.")
    return {"token": make_token(user), "teacher": _teacher_payload(db, user, tp)}


@router.get("/teacher/me")
def teacher_me(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, tp = ctx
    return _teacher_payload(db, user, tp)


@router.patch("/teacher/me")
def update_teacher(body: TeacherUpdateIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, tp = ctx
    if body.name is not None:
        user.name = body.name.strip()
    for field in ("teacher_type", "email", "subjects", "qualifications", "experience_years", "levels", "classes", "medium", "avatar_url", "bio", "affiliations_note"):
        val = getattr(body, field)
        if val is not None:
            setattr(tp, field, val.strip() if isinstance(val, str) else val)
    if body.request_verification and tp.verification_status == "unverified":
        tp.verification_status = "pending"
    db.commit()
    return _teacher_payload(db, user, tp)


# ---------------------------------------------------------------- private batches

class BatchIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    subject: str = Field(default="", max_length=40)
    level: Literal["SSC", "HSC"] = "SSC"
    paper: str = Field(default="", max_length=20)
    schedule: str = Field(default="", max_length=240)


class BatchPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    subject: str | None = Field(default=None, max_length=40)
    level: Literal["SSC", "HSC"] | None = None
    paper: str | None = Field(default=None, max_length=20)
    schedule: str | None = Field(default=None, max_length=240)
    archived: bool | None = None


class BatchMemberIn(BaseModel):
    student_id: int


@router.get("/teacher/batches")
def list_batches(include_archived: bool = False, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    q = select(TeacherBatch).where(TeacherBatch.teacher_id == user.id)
    if not include_archived:
        q = q.where(TeacherBatch.archived.is_(False))
    batches = list(db.scalars(q.order_by(TeacherBatch.id.desc())))
    out = []
    for b in batches:
        mems = list(
            db.execute(
                select(BatchMembership, User)
                .join(User, User.id == BatchMembership.student_id)
                .where(BatchMembership.batch_id == b.id, BatchMembership.status == "active")
            )
        )
        codes = list(
            db.scalars(
                select(TeacherInviteCode).where(
                    TeacherInviteCode.batch_id == b.id,
                    TeacherInviteCode.active.is_(True),
                )
            )
        )
        out.append(
            {
                "id": b.id,
                "name": b.name,
                "subject": b.subject,
                "level": b.level,
                "paper": b.paper,
                "schedule": b.schedule,
                "archived": b.archived,
                "created_at": b.created_at,
                "student_count": len(mems),
                "students": [{"id": u.id, "name": u.name, "klass": u.klass, "student_code": u.student_code} for _, u in mems],
                "invite_codes": [{"id": c.id, "code": c.code, "uses_count": c.uses_count, "max_uses": c.max_uses, "expires_at": c.expires_at} for c in codes],
            }
        )
    return {"batches": out}


@router.post("/teacher/batches", status_code=status.HTTP_201_CREATED)
def create_batch(body: BatchIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, tp = ctx
    b = TeacherBatch(
        teacher_id=user.id,
        name=body.name.strip(),
        subject=body.subject.strip(),
        level=body.level,
        paper=body.paper.strip(),
        schedule=body.schedule.strip(),
        created_at=time.time(),
    )
    db.add(b)
    db.flush()
    code = TeacherInviteCode(
        teacher_id=user.id,
        batch_id=b.id,
        code=_new_invite_code(db, "BAT-"),
        kind="batch",
        subjects=[body.subject.strip()] if body.subject.strip() else [],
        max_uses=50,
        expires_at=time.time() + 30 * 86400,
        created_at=time.time(),
    )
    db.add(code)
    db.commit()
    return {"id": b.id, "name": b.name, "invite_code": code.code}


@router.patch("/teacher/batches/{batch_id}")
def update_batch(batch_id: int, body: BatchPatch, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    b = db.get(TeacherBatch, batch_id)
    if not b or b.teacher_id != user.id:
        raise HTTPException(404, "Batch not found")
    for f in ("name", "subject", "level", "paper", "schedule", "archived"):
        v = getattr(body, f)
        if v is not None:
            setattr(b, f, v.strip() if isinstance(v, str) else v)
    db.commit()
    return {"ok": True}


@router.post("/teacher/batches/{batch_id}/members")
def add_batch_member(batch_id: int, body: BatchMemberIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    b = db.get(TeacherBatch, batch_id)
    if not b or b.teacher_id != user.id:
        raise HTTPException(404, "Batch not found")
    conn = db.scalar(
        select(TeacherStudentConnection).where(
            TeacherStudentConnection.teacher_id == user.id,
            TeacherStudentConnection.student_id == body.student_id,
            TeacherStudentConnection.status == "active",
        )
    )
    if not conn:
        raise HTTPException(403, "Student must be actively connected to you first")
    mem = db.scalar(select(BatchMembership).where(BatchMembership.batch_id == batch_id, BatchMembership.student_id == body.student_id))
    if mem:
        mem.status = "active"
    else:
        db.add(BatchMembership(batch_id=batch_id, student_id=body.student_id, joined_at=time.time()))
    db.commit()
    return {"ok": True}


@router.delete("/teacher/batches/{batch_id}/members/{student_id}")
def remove_batch_member(batch_id: int, student_id: int, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    b = db.get(TeacherBatch, batch_id)
    if not b or b.teacher_id != user.id:
        raise HTTPException(404, "Batch not found")
    mem = db.scalar(select(BatchMembership).where(BatchMembership.batch_id == batch_id, BatchMembership.student_id == student_id))
    if not mem:
        raise HTTPException(404, "Student is not in this batch")
    mem.status = "removed"
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- invite codes & connections

class InviteCodeIn(BaseModel):
    kind: Literal["teacher", "batch"] = "teacher"
    batch_id: int | None = None
    subjects: list[str] = Field(default_factory=list)
    max_uses: int = Field(default=1, ge=1, le=500)
    expires_in_days: int = Field(default=14, ge=1, le=365)


class InviteStudentIn(BaseModel):
    student_code: str = Field(min_length=6, max_length=24)
    subjects: list[str] = Field(min_length=1, max_length=12)
    batch_id: int | None = None
    note: str = Field(default="", max_length=300)


class DecideIn(BaseModel):
    accept: bool
    batch_id: int | None = None
    sharing_prefs: dict | None = None
    guardian_consent: bool = True


@router.get("/teacher/invite-codes")
def list_invite_codes(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    rows = list(db.scalars(select(TeacherInviteCode).where(TeacherInviteCode.teacher_id == user.id).order_by(TeacherInviteCode.id.desc())))
    return {
        "codes": [
            {
                "id": c.id,
                "code": c.code,
                "kind": c.kind,
                "batch_id": c.batch_id,
                "subjects": c.subjects,
                "max_uses": c.max_uses,
                "uses_count": c.uses_count,
                "expires_at": c.expires_at,
                "active": c.active,
            }
            for c in rows
        ]
    }


@router.post("/teacher/invite-codes", status_code=status.HTTP_201_CREATED)
def create_invite_code(body: InviteCodeIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    if body.batch_id is not None:
        b = db.get(TeacherBatch, body.batch_id)
        if not b or b.teacher_id != user.id:
            raise HTTPException(404, "Batch not found")
    c = TeacherInviteCode(
        teacher_id=user.id,
        batch_id=body.batch_id,
        code=_new_invite_code(db, "BAT-" if body.batch_id else "TCH-"),
        kind="batch" if body.batch_id else body.kind,
        subjects=body.subjects,
        max_uses=body.max_uses,
        expires_at=time.time() + body.expires_in_days * 86400,
        active=True,
        created_at=time.time(),
    )
    db.add(c)
    db.commit()
    return {"id": c.id, "code": c.code, "expires_at": c.expires_at, "max_uses": c.max_uses}


@router.delete("/teacher/invite-codes/{code_id}")
def revoke_invite_code(code_id: int, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    c = db.get(TeacherInviteCode, code_id)
    if not c or c.teacher_id != user.id:
        raise HTTPException(404, "Invite code not found")
    c.active = False
    db.commit()
    return {"ok": True}


@router.post("/teacher/invite-student", status_code=status.HTTP_201_CREATED)
def teacher_invites_student(body: InviteStudentIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    """METHOD A: Teacher enters the student's shared Bondhu Student Code (BND-STU-XXXXXX)."""
    user, tp = ctx
    code = body.student_code.strip().upper()
    student = db.scalar(select(User).where(User.student_code == code))
    if not student:
        raise HTTPException(404, "No student found with that Bondhu Student ID")
    if student.id == user.id:
        raise HTTPException(400, "Cannot connect to your own account")

    active_count = db.scalar(
        select(func.count(TeacherStudentConnection.id)).where(
            TeacherStudentConnection.teacher_id == user.id,
            TeacherStudentConnection.status == "active",
        )
    ) or 0
    allowed, limit = entitlements.can_add_independent_student(tp.plan, active_count)
    if not allowed:
        raise HTTPException(403, f"Independent student limit reached ({limit}) for your current plan.")

    if body.batch_id is not None:
        b = db.get(TeacherBatch, body.batch_id)
        if not b or b.teacher_id != user.id:
            raise HTTPException(404, "Batch not found")

    existing = db.scalar(
        select(TeacherStudentConnection).where(
            TeacherStudentConnection.teacher_id == user.id,
            TeacherStudentConnection.student_id == student.id,
        )
    )
    if existing:
        if existing.status == "active":
            raise HTTPException(409, "Already connected with this student")
        if existing.status in ("pending_student", "pending_teacher"):
            raise HTTPException(409, "A connection invitation is already pending")
        existing.status = "pending_student"
        existing.subjects = body.subjects
        existing.pending_batch_id = body.batch_id
        existing.note = body.note.strip()
        existing.initiated_by = "teacher"
        existing.created_at = time.time()
        existing.decided_at = None
        conn = existing
    else:
        conn = TeacherStudentConnection(
            teacher_id=user.id,
            student_id=student.id,
            subjects=body.subjects,
            status="pending_student",
            initiated_by="teacher",
            pending_batch_id=body.batch_id,
            note=body.note.strip(),
            created_at=time.time(),
        )
        db.add(conn)
    db.flush()
    _notify(
        db,
        student.id,
        "teacher_invite",
        f"{user.name} তোমাকে যুক্ত হওয়ার আমন্ত্রণ পাঠিয়েছেন",
        f"বিষয়: {', '.join(body.subjects)}",
        ref_type="connection",
        ref_id=conn.id,
    )
    _audit(db, user.id, "teacher_invited_student", "connection", conn.id, {"student_id": student.id, "subjects": body.subjects})
    db.commit()
    return {"connection_id": conn.id, "student_name": student.name, "status": conn.status}


@router.get("/teacher/connections")
def list_teacher_connections(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    rows = list(
        db.execute(
            select(TeacherStudentConnection, User)
            .join(User, User.id == TeacherStudentConnection.student_id)
            .where(TeacherStudentConnection.teacher_id == user.id)
            .order_by(TeacherStudentConnection.id.desc())
        )
    )
    batch_rows = list(
        db.execute(
            select(BatchMembership, TeacherBatch)
            .join(TeacherBatch, TeacherBatch.id == BatchMembership.batch_id)
            .where(TeacherBatch.teacher_id == user.id, BatchMembership.status == "active")
        )
    )
    student_batches: dict[int, list[dict]] = defaultdict(list)
    for bm, tb in batch_rows:
        student_batches[bm.student_id].append({"id": tb.id, "name": tb.name, "subject": tb.subject})

    return {
        "connections": [
            {
                "id": c.id,
                "student_id": s.id,
                "student_name": s.name,
                "student_code": ensure_student_code(db, s),
                "klass": s.klass,
                "group": s.group,
                "subjects": c.subjects,
                "status": c.status,
                "initiated_by": c.initiated_by,
                "sharing_prefs": c.sharing_prefs,
                "batches": student_batches.get(s.id, []),
                "note": c.note,
                "created_at": c.created_at,
                "decided_at": c.decided_at,
            }
            for c, s in rows
        ]
    }


@router.post("/teacher/connections/{conn_id}/decide")
def teacher_decide_connection(conn_id: int, body: DecideIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, tp = ctx
    c = db.get(TeacherStudentConnection, conn_id)
    if not c or c.teacher_id != user.id:
        raise HTTPException(404, "Connection request not found")
    if c.status != "pending_teacher":
        raise HTTPException(409, "This request is not awaiting teacher approval")
    if body.accept:
        active_count = db.scalar(
            select(func.count(TeacherStudentConnection.id)).where(
                TeacherStudentConnection.teacher_id == user.id,
                TeacherStudentConnection.status == "active",
            )
        ) or 0
        allowed, limit = entitlements.can_add_independent_student(tp.plan, active_count)
        if not allowed:
            raise HTTPException(403, f"Independent student limit reached ({limit})")
        c.status = "active"
        c.decided_at = time.time()
        target_batch = body.batch_id or c.pending_batch_id
        if target_batch:
            b = db.get(TeacherBatch, target_batch)
            if b and b.teacher_id == user.id:
                mem = db.scalar(select(BatchMembership).where(BatchMembership.batch_id == target_batch, BatchMembership.student_id == c.student_id))
                if mem:
                    mem.status = "active"
                else:
                    db.add(BatchMembership(batch_id=target_batch, student_id=c.student_id, joined_at=time.time()))
        _notify(db, c.student_id, "connection_accepted", f"{user.name} তোমার অনুরোধ গ্রহণ করেছেন", "", "connection", c.id)
    else:
        c.status = "rejected"
        c.decided_at = time.time()
    _audit(db, user.id, "teacher_decided_connection", "connection", c.id, {"accept": body.accept})
    db.commit()
    return {"ok": True, "status": c.status}


@router.delete("/teacher/connections/{conn_id}")
def teacher_disconnect_student(conn_id: int, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    c = db.get(TeacherStudentConnection, conn_id)
    if not c or c.teacher_id != user.id:
        raise HTTPException(404, "Connection not found")
    c.status = "revoked"
    c.decided_at = time.time()
    _audit(db, user.id, "teacher_disconnected_student", "connection", c.id, {"student_id": c.student_id})
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- student-side My Teachers

class JoinCodeIn(BaseModel):
    code: str = Field(min_length=4, max_length=32)
    subjects: list[str] = Field(default_factory=list)
    sharing_prefs: dict | None = None
    guardian_consent: bool = True


class SharingPatchIn(BaseModel):
    sharing_prefs: dict


@router.get("/student/teachers")
def student_my_teachers(user: User = Depends(current_user), db: Session = Depends(get_db)):
    code = ensure_student_code(db, user)
    conns = list(
        db.execute(
            select(TeacherStudentConnection, User, TeacherProfile)
            .join(User, User.id == TeacherStudentConnection.teacher_id)
            .join(TeacherProfile, TeacherProfile.user_id == User.id)
            .where(TeacherStudentConnection.student_id == user.id)
            .order_by(TeacherStudentConnection.id.desc())
        )
    )
    inst_rows = list(
        db.execute(
            select(Enrollment, Campus, SectionTeacher, User)
            .join(Campus, Campus.id == Enrollment.campus_id)
            .join(SectionTeacher, SectionTeacher.section_id == Enrollment.section_id)
            .join(User, User.id == SectionTeacher.user_id)
            .where(Enrollment.user_id == user.id, Enrollment.status == "active")
        )
    )
    return {
        "student_code": code,
        "connections": [
            {
                "id": c.id,
                "teacher_id": tu.id,
                "teacher_name": tu.name,
                "teacher_code": tp.teacher_code,
                "teacher_subjects": tp.subjects,
                "qualifications": tp.qualifications,
                "bio": tp.bio,
                "verification_status": tp.verification_status,
                "subjects": c.subjects,
                "status": c.status,
                "initiated_by": c.initiated_by,
                "sharing_prefs": c.sharing_prefs,
                "guardian_consent": c.guardian_consent,
                "note": c.note,
                "created_at": c.created_at,
            }
            for c, tu, tp in conns
        ],
        "institutional_teachers": [
            {
                "campus_id": camp.id,
                "campus_name": camp.name,
                "teacher_id": tu.id,
                "teacher_name": tu.name,
                "subject": st.subject,
                "paper": st.paper,
                "is_class_teacher": st.is_class_teacher,
            }
            for _, camp, st, tu in inst_rows
        ],
    }


@router.post("/student/teachers/join-code")
def student_join_by_code(body: JoinCodeIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """METHOD B & C: Student joins a teacher or private batch using a secret invite code."""
    now = time.time()
    recent = [t for t in _CODE_ATTEMPTS[user.id] if now - t < 60]
    if len(recent) >= 15:
        raise HTTPException(429, "Too many code attempts. Please wait a minute.")
    _CODE_ATTEMPTS[user.id] = recent + [now]

    code_str = body.code.strip().upper()
    ic = db.scalar(select(TeacherInviteCode).where(TeacherInviteCode.code == code_str))
    if not ic or not ic.active:
        raise HTTPException(404, "Invite code is invalid or revoked")
    if ic.expires_at and now > ic.expires_at:
        raise HTTPException(410, "Invite code has expired")
    if ic.uses_count >= ic.max_uses:
        raise HTTPException(410, "Invite code usage limit reached")
    if ic.teacher_id == user.id:
        raise HTTPException(400, "Cannot join your own teacher code")

    existing = db.scalar(
        select(TeacherStudentConnection).where(
            TeacherStudentConnection.teacher_id == ic.teacher_id,
            TeacherStudentConnection.student_id == user.id,
        )
    )
    if existing and existing.status == "active":
        if ic.batch_id:
            mem = db.scalar(select(BatchMembership).where(BatchMembership.batch_id == ic.batch_id, BatchMembership.student_id == user.id))
            if not mem:
                db.add(BatchMembership(batch_id=ic.batch_id, student_id=user.id, joined_at=now))
                ic.uses_count += 1
                db.commit()
                return {"connection_id": existing.id, "status": "active", "joined_batch": ic.batch_id}
        raise HTTPException(409, "You are already connected with this teacher")
    if existing and existing.status in ("pending_teacher", "pending_student"):
        raise HTTPException(409, "A connection request is already pending")

    prefs = body.sharing_prefs or {"subject_perf": True, "personal_mock": False, "personal_practice": False, "institutional_results": False}
    subjects = body.subjects or ic.subjects or []
    if existing:
        existing.status = "pending_teacher"
        existing.initiated_by = "code"
        existing.invite_code_id = ic.id
        existing.pending_batch_id = ic.batch_id
        existing.subjects = subjects
        existing.sharing_prefs = prefs
        existing.guardian_consent = body.guardian_consent
        existing.created_at = now
        existing.decided_at = None
        conn = existing
    else:
        conn = TeacherStudentConnection(
            teacher_id=ic.teacher_id,
            student_id=user.id,
            subjects=subjects,
            status="pending_teacher",
            initiated_by="code",
            invite_code_id=ic.id,
            pending_batch_id=ic.batch_id,
            sharing_prefs=prefs,
            guardian_consent=body.guardian_consent,
            created_at=now,
        )
        db.add(conn)
    ic.uses_count += 1
    db.flush()
    _notify(db, ic.teacher_id, "student_join_request", f"{user.name} যুক্ত হওয়ার অনুরোধ পাঠিয়েছে", f"Code: {ic.code}", "connection", conn.id)
    _audit(db, user.id, "student_requested_teacher_by_code", "connection", conn.id, {"teacher_id": ic.teacher_id, "batch_id": ic.batch_id})
    db.commit()
    return {"connection_id": conn.id, "status": conn.status, "teacher_id": ic.teacher_id, "batch_id": ic.batch_id}


@router.post("/student/teachers/connections/{conn_id}/decide")
def student_decide_connection(conn_id: int, body: DecideIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = db.get(TeacherStudentConnection, conn_id)
    if not c or c.student_id != user.id:
        raise HTTPException(404, "Invitation not found")
    if c.status != "pending_student":
        raise HTTPException(409, "This invitation is not awaiting your decision")
    if body.accept:
        c.status = "active"
        c.decided_at = time.time()
        c.guardian_consent = body.guardian_consent
        if body.sharing_prefs:
            c.sharing_prefs = body.sharing_prefs
        if c.pending_batch_id:
            mem = db.scalar(select(BatchMembership).where(BatchMembership.batch_id == c.pending_batch_id, BatchMembership.student_id == user.id))
            if mem:
                mem.status = "active"
            else:
                db.add(BatchMembership(batch_id=c.pending_batch_id, student_id=user.id, joined_at=time.time()))
        _notify(db, c.teacher_id, "connection_accepted", f"{user.name} আপনার আমন্ত্রণ গ্রহণ করেছে", "", "connection", c.id)
    else:
        c.status = "rejected"
        c.decided_at = time.time()
    _audit(db, user.id, "student_decided_connection", "connection", c.id, {"accept": body.accept})
    db.commit()
    return {"ok": True, "status": c.status}


@router.patch("/student/teachers/connections/{conn_id}/sharing")
def student_update_sharing(conn_id: int, body: SharingPatchIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = db.get(TeacherStudentConnection, conn_id)
    if not c or c.student_id != user.id:
        raise HTTPException(404, "Connection not found")
    allowed_keys = {"subject_perf", "personal_mock", "personal_practice", "institutional_results"}
    updated = dict(c.sharing_prefs or {})
    for k, v in body.sharing_prefs.items():
        if k in allowed_keys:
            updated[k] = bool(v)
    c.sharing_prefs = updated
    _audit(db, user.id, "sharing_prefs_updated", "connection", c.id, updated)
    db.commit()
    return {"ok": True, "sharing_prefs": c.sharing_prefs}


@router.delete("/student/teachers/connections/{conn_id}")
def student_disconnect_teacher(conn_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = db.get(TeacherStudentConnection, conn_id)
    if not c or c.student_id != user.id:
        raise HTTPException(404, "Connection not found")
    c.status = "revoked"
    c.decided_at = time.time()
    _audit(db, user.id, "student_disconnected_teacher", "connection", c.id, {"teacher_id": c.teacher_id})
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------- institutional teacher invites

class InstInviteIn(BaseModel):
    teacher_code: str = Field(default="", max_length=24)
    phone: str = Field(default="", max_length=20)
    assignments: list[dict] = Field(default_factory=list)  # [{section_id, subject, paper, is_class_teacher}]


@router.post("/campus/{campus_id}/invite-teacher", status_code=status.HTTP_201_CREATED)
def invite_teacher_to_campus(campus_id: int, body: InstInviteIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    camp = db.get(Campus, campus_id)
    if not camp:
        raise HTTPException(404, "Institution not found")
    st = db.scalar(select(CampusStaff).where(CampusStaff.campus_id == campus_id, CampusStaff.user_id == user.id))
    if not st or st.role != "admin":
        raise HTTPException(403, "Only institution admins can invite teachers")

    target_user = None
    if body.teacher_code.strip():
        tp = db.scalar(select(TeacherProfile).where(TeacherProfile.teacher_code == body.teacher_code.strip().upper()))
        if not tp:
            raise HTTPException(404, "No teacher found with that Bondhu Teacher ID")
        target_user = db.get(User, tp.user_id)
    elif body.phone.strip():
        phone = normalize_phone(body.phone)
        target_user = db.scalar(select(User).where(User.phone == phone))
        if not target_user:
            raise HTTPException(404, "No Bondhu account uses this number")

    _validate_assignments(db, campus_id, body.assignments)
    if not target_user and not body.assignments:
        raise HTTPException(422, "Choose a section and subject for the signup code")
    inv = InstitutionTeacherInvite(
        campus_id=campus_id,
        invited_by=user.id,
        teacher_user_id=target_user.id if target_user else None,
        invite_code=_rand_code("INST-", 12),
        assignments=body.assignments,
        status="pending",
        created_at=time.time(),
    )
    db.add(inv)
    db.flush()
    if target_user:
        _notify(db, target_user.id, "institution_invite", f"{camp.name} আপনাকে শিক্ষক হিসেবে আমন্ত্রণ জানিয়েছে", "", "institution_invite", inv.id, campus_id=campus_id)
    _audit(db, user.id, "campus_invited_teacher", "institution_invite", inv.id, {"campus_id": campus_id, "teacher_user_id": inv.teacher_user_id})
    db.commit()
    return {"id": inv.id, "invite_code": inv.invite_code, "status": inv.status}


@router.get("/campus/{campus_id}/teacher-invites")
def list_campus_teacher_invites(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    st = db.scalar(select(CampusStaff).where(CampusStaff.campus_id == campus_id, CampusStaff.user_id == user.id))
    if not st or st.role != "admin":
        raise HTTPException(403, "Admin access required")
    invs = list(db.scalars(select(InstitutionTeacherInvite).where(InstitutionTeacherInvite.campus_id == campus_id).order_by(InstitutionTeacherInvite.id.desc())))
    names = {u.id: u.name for u in db.scalars(select(User).where(User.id.in_([i.teacher_user_id for i in invs if i.teacher_user_id])))} if any(i.teacher_user_id for i in invs) else {}
    return {
        "invites": [
            {
                "id": i.id,
                "invite_code": i.invite_code,
                "teacher_user_id": i.teacher_user_id,
                "teacher_name": names.get(i.teacher_user_id, ""),
                "assignments": i.assignments,
                "status": i.status,
                "created_at": i.created_at,
            }
            for i in invs
        ]
    }


@router.delete("/campus/{campus_id}/teacher-invites/{invite_id}")
def revoke_campus_teacher_invite(campus_id: int, invite_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    st = db.scalar(select(CampusStaff).where(CampusStaff.campus_id == campus_id, CampusStaff.user_id == user.id))
    if not st or st.role != "admin":
        raise HTTPException(403, "Admin access required")
    inv = db.get(InstitutionTeacherInvite, invite_id)
    if not inv or inv.campus_id != campus_id:
        raise HTTPException(404, "Invite not found")
    inv.status = "revoked"
    inv.decided_at = time.time()
    db.commit()
    return {"ok": True}


@router.get("/teacher/institution-invites")
def list_my_institution_invites(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    rows = list(
        db.execute(
            select(InstitutionTeacherInvite, Campus)
            .join(Campus, Campus.id == InstitutionTeacherInvite.campus_id)
            .where(InstitutionTeacherInvite.teacher_user_id == user.id)
            .order_by(InstitutionTeacherInvite.id.desc())
        )
    )
    return {
        "invites": [
            {
                "id": inv.id,
                "campus_id": c.id,
                "campus_name": c.name,
                "campus_kind": c.kind,
                "invite_code": inv.invite_code,
                "assignments": inv.assignments,
                "status": inv.status,
                "created_at": inv.created_at,
            }
            for inv, c in rows
        ]
    }


@router.post("/teacher/institution-invites/{invite_id}/decide")
def decide_institution_invite(invite_id: int, body: DecideIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    inv = db.get(InstitutionTeacherInvite, invite_id)
    if not inv or inv.teacher_user_id != user.id:
        raise HTTPException(404, "Invitation not found")
    if inv.status != "pending":
        raise HTTPException(409, "Already decided")
    if body.accept:
        _validate_assignments(db, inv.campus_id, inv.assignments)
        inv.status = "accepted"
        inv.decided_at = time.time()
        staff = db.scalar(select(CampusStaff).where(CampusStaff.campus_id == inv.campus_id, CampusStaff.user_id == user.id))
        if not staff:
            db.add(CampusStaff(campus_id=inv.campus_id, user_id=user.id, role="teacher"))
        for a in inv.assignments or []:
            sec_id = a.get("section_id")
            subj = (a.get("subject") or "").strip()
            if not sec_id:
                continue
            exists = db.scalar(
                select(SectionTeacher).where(
                    SectionTeacher.section_id == sec_id,
                    SectionTeacher.user_id == user.id,
                    SectionTeacher.subject == subj,
                )
            )
            if not exists:
                db.add(
                    SectionTeacher(
                        section_id=sec_id,
                        user_id=user.id,
                        subject=subj,
                        paper=str(a.get("paper") or ""),
                        is_class_teacher=bool(a.get("is_class_teacher")),
                    )
                )
    else:
        inv.status = "rejected"
        inv.decided_at = time.time()
    _audit(db, user.id, "teacher_decided_institution_invite", "institution_invite", inv.id, {"accept": body.accept})
    db.commit()
    return {"ok": True, "status": inv.status, "workspaces": teacher_workspaces(db, user)}
