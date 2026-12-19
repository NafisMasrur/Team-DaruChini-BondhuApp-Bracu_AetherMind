"""Local-only Demo Access Centre API (/api/demo).

Only active when BONDHU_DEMO_CENTRE=1 (set by run_local.py for local demos).
Designed for fast, clutter-free browsing across 1,000+ school students (Class -> Section -> 50 students),
filtered teachers (Institutional / Private Tutor / Both), and 1-click Quick Start scenarios.
"""
import os
import threading
from collections import defaultdict
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .. import search
from ..auth import make_token
from ..campus_models import Campus, CampusSection, CampusStaff, Enrollment, SectionTeacher
from ..db import engine, get_db
from ..models import User
from ..teacher_models import TeacherProfile, TeacherStudentConnection
from .teacher_auth import ensure_student_code

router = APIRouter(prefix="/api/demo", tags=["demo centre"])
_RESET_LOCK = threading.Lock()


def _require_demo_mode():
    if os.getenv("BONDHU_DEMO_CENTRE") != "1":
        raise HTTPException(404, "Not found")


@router.get("/accounts")
def list_demo_accounts(_: None = Depends(_require_demo_mode), db: Session = Depends(get_db)):
    # 1. Admins
    admins = [
        {"user_id": u.id, "name": u.name, "phone": u.phone, "pin": "1111" if u.phone == "01700000001" else "1234", "campus": c.name}
        for _, u, c in db.execute(
            select(CampusStaff, User, Campus)
            .join(User, User.id == CampusStaff.user_id)
            .join(Campus, Campus.id == CampusStaff.campus_id)
            .where(CampusStaff.role == "admin", Campus.id == 1)
        )
    ]

    # 2. Teachers and institution affiliations
    teachers = []
    for tp, u in db.execute(select(TeacherProfile, User).join(User, User.id == TeacherProfile.user_id).order_by(User.id)):
        staff_camps = [
            c.name
            for _, c in db.execute(
                select(CampusStaff, Campus)
                .join(Campus, Campus.id == CampusStaff.campus_id)
                .where(CampusStaff.user_id == u.id, Campus.id == 1)
            )
        ]
        priv_count = db.scalar(
            select(func.count(TeacherStudentConnection.id)).where(
                TeacherStudentConnection.teacher_id == u.id,
                TeacherStudentConnection.status == "active",
            )
        ) or 0
        pin_hint = {"01700000002": "2222", "01700000005": "5555"}.get(u.phone, "1234" if tp.is_demo else "")
        teachers.append(
            {
                "user_id": u.id,
                "name": u.name,
                "phone": u.phone,
                "pin": pin_hint,
                "teacher_code": tp.teacher_code,
                "teacher_type": tp.teacher_type or "individual",
                "subjects": tp.subjects,
                "plan": tp.plan,
                "private_students": priv_count,
                "institutions": staff_camps,
            }
        )

    # 3. X School Class -> Section hierarchy (counts + assigned subject teachers)
    sec_counts = dict(
        db.execute(
            select(Enrollment.section_id, func.count(Enrollment.id))
            .where(Enrollment.campus_id == 1, Enrollment.status == "active")
            .group_by(Enrollment.section_id)
        ).all()
    )
    sec_teachers = defaultdict(list)
    for st, u in db.execute(
        select(SectionTeacher, User).join(User, User.id == SectionTeacher.user_id)
    ):
        sec_teachers[st.section_id].append({"name": u.name, "subject": st.subject})

    classes_map = defaultdict(list)
    total_school_students = 0
    for sec in db.scalars(select(CampusSection).where(CampusSection.campus_id == 1).order_by(CampusSection.klass, CampusSection.section)):
        cnt = sec_counts.get(sec.id, 0)
        total_school_students += cnt
        classes_map[sec.klass].append(
            {
                "section_id": sec.id,
                "klass": sec.klass,
                "section": sec.section,
                "code": sec.code,
                "student_count": cnt,
                "teachers": sec_teachers.get(sec.id, []),
            }
        )

    class_order = ["9", "10", "11", "12"]
    school_classes = [
        {
            "klass": k,
            "label": f"Class {k}" + (" (SSC)" if k == "10" else " (HSC)" if k == "12" else ""),
            "total_students": sum(s["student_count"] for s in classes_map[k]),
            "sections": classes_map[k],
        }
        for k in class_order
        if k in classes_map
    ]

    # 4. Featured quick-start students
    featured_phones = ["01700000003", "01999000001", "01999000002", "01999000003"]
    featured_students = []
    for ph in featured_phones:
        u = db.scalar(select(User).where(User.phone == ph))
        if not u:
            continue
        enr = db.scalar(select(Enrollment).where(Enrollment.campus_id == 1, Enrollment.user_id == u.id))
        featured_students.append(
            {
                "user_id": u.id,
                "name": u.name,
                "phone": u.phone,
                "pin": "3333" if ph == "01700000003" else ("2468" if ph == "01999000001" else "1234"),
                "student_code": ensure_student_code(db, u),
                "classroom": enr.classroom if enr else f"Class {u.klass}",
                "roll": enr.roll if enr else "",
                "tag": (
                    "লাইভ ডেমো শিক্ষার্থী (স্কুল + প্রাইভেট পরীক্ষা)"
                    if ph == "01700000003"
                    else "নীরব সংগ্রামী শিক্ষার্থী (পদার্থ ২৫%)"
                    if ph == "01999000001"
                    else "পুনর্মূল্যায়নে উন্নতি (৩০% → ৮০%)"
                    if ph == "01999000002"
                    else "স্কুল ও প্রাইভেট ব্যাচ শিক্ষার্থী"
                ),
            }
        )

    return {
        "admins": admins,
        "teachers": teachers,
        "featured_students": featured_students,
        "school": {
            "id": 1,
            "name": "X School",
            "total_students": total_school_students,
            "classes": school_classes,
        },
        # Keep first 50 students for backwards-compatible callers
        "students": featured_students,
    }


@router.get("/students")
def browse_school_students(
    section_id: int | None = None,
    klass: str = "",
    q: str = Query(default="", max_length=80),
    limit: int = Query(default=50, ge=1, le=100),
    _: None = Depends(_require_demo_mode),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Enrollment, User, CampusSection)
        .join(User, User.id == Enrollment.user_id)
        .outerjoin(CampusSection, CampusSection.id == Enrollment.section_id)
        .where(Enrollment.campus_id == 1, Enrollment.status == "active")
    )
    if section_id is not None:
        stmt = stmt.where(Enrollment.section_id == section_id)
    elif klass:
        stmt = stmt.where(CampusSection.klass == klass)

    if q.strip():
        needle = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                User.name.ilike(needle),
                User.student_code.ilike(needle),
                User.phone.ilike(needle),
                Enrollment.roll.ilike(needle),
            )
        )

    rows = list(db.execute(stmt.order_by(Enrollment.roll, User.id).limit(limit)))
    # A student's private-tutor links belong to the student: the school roster never sees them.

    return {
        "students": [
            {
                "user_id": u.id,
                "name": u.name,
                "phone": u.phone,
                "student_code": u.student_code or "",
                "roll": enr.roll,
                "klass": sec.klass if sec else str(u.klass),
                "section": sec.section if sec else "",
                "classroom": enr.classroom,
            }
            for enr, u, sec in rows
        ]
    }


class DemoTokenIn(BaseModel):
    user_id: int


@router.post("/token")
def issue_demo_token(body: DemoTokenIn, _: None = Depends(_require_demo_mode), db: Session = Depends(get_db)):
    u = db.get(User, body.user_id)
    if not u:
        raise HTTPException(404, "Demo user not found")
    return {"token": make_token(u), "user_id": u.id, "name": u.name, "phone": u.phone}


@router.get("/status")
def demo_status(_: None = Depends(_require_demo_mode)):
    """Lightweight check used by local demo portals to decide whether to show the 1-click Reset Demo button."""
    return {"demo": True, "can_reset": engine.url.drivername.startswith("sqlite") and bool(engine.url.database)}


@router.post("/reset")
def reset_demo_state(_: None = Depends(_require_demo_mode)):
    """Reset the local demo SQLite database back to the clean Demo Day baseline while preserving all SSC/HSC textbooks."""
    if not engine.url.drivername.startswith("sqlite") or not engine.url.database or engine.url.database == ":memory:":
        raise HTTPException(400, "Demo reset is only supported on the local SQLite demo database.")
    db_path = Path(engine.url.database)
    if not db_path.is_absolute():
        # Relative sqlite:///./bondhu.db resolves against current working directory (backend/)
        db_path = db_path.resolve()
        if not db_path.exists():
            db_path = (Path(__file__).resolve().parents[2] / engine.url.database).resolve()
    from tools import demo_lean  # noqa: E402

    with _RESET_LOCK:
        engine.dispose()
        try:
            meta = demo_lean.reset_lean(db_path)
        except Exception as exc:
            raise HTTPException(500, f"Demo reset failed: {exc}") from exc
        finally:
            engine.dispose()
            search._index = None
    return {
        "ok": True,
        "message_bn": "ডেমো সফলভাবে আগের অবস্থায় রিসেট হয়েছে!",
        "message_en": "Demo has been reset to its clean starting state!",
        "built_at": meta.get("built_at"),
        "live_exam": meta.get("live_exam"),
        "live_exam_title": meta.get("live_exam_title"),
        "tasnim_sittings": meta.get("tasnim_sittings", 0),
        "open_exams": meta.get("open_exams", 1),
        "simulated_sittings": meta.get("simulated_sittings", 0),
        "story_students": meta.get("story_students", 50),
        "textbook_chunks": meta.get("textbook_chunks", 0),
    }
