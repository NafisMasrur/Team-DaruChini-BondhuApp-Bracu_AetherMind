"""Teacher Question Bank, Independent/Batch Examinations, CQ Grading, Homework,
Class Routines, and Attendance — plus Student-side delivery endpoints.
"""
import random
import time
from collections import defaultdict
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import topic_bank
from ..auth import current_user
from ..db import get_db
from ..models import User
from ..teacher_models import (
    BatchMembership,
    HomeworkSubmission,
    TeacherAttendance,
    TeacherBatch,
    TeacherClassSession,
    TeacherCqAnswer,
    TeacherExam,
    TeacherExamAssignment,
    TeacherHomework,
    TeacherProfile,
    TeacherQuestion,
    TeacherSitting,
    TeacherStudentConnection,
)
from .teacher_auth import _notify, require_teacher

router = APIRouter(tags=["teacher coursework"])


def _active_student_ids(db: Session, teacher_id: int) -> set[int]:
    return set(
        db.scalars(
            select(TeacherStudentConnection.student_id).where(
                TeacherStudentConnection.teacher_id == teacher_id,
                TeacherStudentConnection.status == "active",
            )
        )
    )


def _assigned_students_for_exam(db: Session, exam_id: int) -> set[int]:
    assigns = list(db.scalars(select(TeacherExamAssignment).where(TeacherExamAssignment.exam_id == exam_id)))
    out = {a.student_id for a in assigns if a.student_id is not None}
    batch_ids = [a.batch_id for a in assigns if a.batch_id is not None]
    if batch_ids:
        out |= set(
            db.scalars(
                select(BatchMembership.student_id).where(
                    BatchMembership.batch_id.in_(batch_ids),
                    BatchMembership.status == "active",
                )
            )
        )
    return out


# ---------------------------------------------------------------- question bank

class QuestionIn(BaseModel):
    folder: str = Field(default="General", max_length=80)
    kind: Literal["mcq", "cq", "short", "numeric", "theory", "diagram", "graph", "reaction", "passage"] = "mcq"
    subject: str = Field(default="math", max_length=40)
    level: Literal["SSC", "HSC"] = "SSC"
    paper: str = Field(default="", max_length=20)
    chapter: str = Field(default="", max_length=120)
    chapter_no: int | None = None
    topic: str = Field(default="", max_length=120)
    subtopic: str = Field(default="", max_length=120)
    question_type: str = Field(default="", max_length=120)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    marks: float = Field(default=1.0, gt=0, le=50)
    negative_marks: float = Field(default=0.0, ge=0, le=10)
    text: str = Field(min_length=1, max_length=4000)
    stimulus: str = Field(default="", max_length=4000)
    options: list[str] = Field(default_factory=list, max_length=6)
    correct: int = Field(default=0, ge=0, le=5)
    parts: list[dict] = Field(default_factory=list, max_length=4)
    concept: str = Field(default="", max_length=3000)
    solution: str = Field(default="", max_length=4000)
    book_ref: str = Field(default="", max_length=300)
    image_data: str = Field(default="", max_length=500000)
    distractors: dict[str, str] = Field(default_factory=dict)
    status: Literal["draft", "active", "archived"] = "active"


@router.get("/teacher/questions")
def list_questions(
    subject: str = "",
    kind: str = "",
    folder: str = "",
    q_status: str = Query(default="active", alias="status"),
    q: str = "",
    ctx: tuple[User, TeacherProfile] = Depends(require_teacher),
    db: Session = Depends(get_db),
):
    user, _ = ctx
    stmt = select(TeacherQuestion).where(TeacherQuestion.owner_id == user.id)
    if q_status and q_status != "all":
        stmt = stmt.where(TeacherQuestion.status == q_status)
    if subject:
        stmt = stmt.where(TeacherQuestion.subject == subject)
    if kind:
        stmt = stmt.where(TeacherQuestion.kind == kind)
    if folder:
        stmt = stmt.where(TeacherQuestion.folder == folder)
    rows = list(db.scalars(stmt.order_by(TeacherQuestion.id.desc())))
    if q.strip():
        needle = q.strip().lower()
        rows = [r for r in rows if needle in (r.text + " " + r.topic + " " + r.chapter).lower()]
    return {
        "questions": [
            {
                "id": r.id,
                "folder": r.folder,
                "kind": r.kind,
                "subject": r.subject,
                "level": r.level,
                "paper": r.paper,
                "chapter": r.chapter,
                "chapter_no": r.chapter_no,
                "topic": r.topic,
                "subtopic": r.subtopic,
                "question_type": r.question_type,
                "difficulty": r.difficulty,
                "marks": r.marks,
                "negative_marks": r.negative_marks,
                "text": r.text,
                "stimulus": r.stimulus,
                "options": r.options,
                "correct": r.correct,
                "parts": r.parts,
                "concept": r.concept,
                "solution": r.solution,
                "book_ref": r.book_ref,
                "image_data": r.image_data,
                "distractors": r.distractors,
                "status": r.status,
                "version": r.version,
                "updated_at": r.updated_at,
            }
            for r in rows
        ]
    }


@router.get("/teacher/questions/bondhu-bank")
def browse_bondhu_bank(subject: str = "", ctx: tuple[User, TeacherProfile] = Depends(require_teacher)):
    """Allow teachers to import curated questions from Bondhu's existing topic_bank."""
    items = []
    for key, qs in topic_bank.BANK.items():
        for idx, q in enumerate(qs):
            if subject and q.get("subject") != subject:
                continue
            items.append({**q, "bank_key": f"{key}:{idx}"})
    return {"items": items[:120]}


@router.post("/teacher/questions", status_code=status.HTTP_201_CREATED)
def create_question(body: QuestionIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    now = time.time()
    q = TeacherQuestion(
        owner_id=user.id,
        folder=body.folder.strip() or "General",
        kind=body.kind,
        subject=body.subject,
        level=body.level,
        paper=body.paper,
        chapter=body.chapter.strip(),
        chapter_no=body.chapter_no,
        topic=body.topic.strip(),
        subtopic=body.subtopic.strip(),
        question_type=body.question_type.strip() or body.topic.strip(),
        difficulty=body.difficulty,
        marks=body.marks,
        negative_marks=body.negative_marks,
        text=body.text.strip(),
        stimulus=body.stimulus.strip(),
        options=body.options,
        correct=body.correct,
        parts=body.parts,
        concept=body.concept.strip(),
        solution=body.solution.strip(),
        book_ref=body.book_ref.strip(),
        image_data=body.image_data,
        distractors=body.distractors,
        status=body.status,
        version=1,
        created_at=now,
        updated_at=now,
    )
    db.add(q)
    db.commit()
    return {"id": q.id, "version": q.version}


@router.patch("/teacher/questions/{qid}")
def update_question(qid: int, body: QuestionIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    q = db.get(TeacherQuestion, qid)
    if not q or q.owner_id != user.id:
        raise HTTPException(404, "Question not found")
    for f in ("folder", "kind", "subject", "level", "paper", "chapter", "chapter_no", "topic", "subtopic",
              "question_type", "difficulty", "marks", "negative_marks", "text", "stimulus", "options", "correct",
              "parts", "concept", "solution", "book_ref", "image_data", "distractors", "status"):
        setattr(q, f, getattr(body, f))
    q.version += 1
    q.updated_at = time.time()
    db.commit()
    return {"id": q.id, "version": q.version}


@router.post("/teacher/questions/{qid}/duplicate", status_code=status.HTTP_201_CREATED)
def duplicate_question(qid: int, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    q = db.get(TeacherQuestion, qid)
    if not q or q.owner_id != user.id:
        raise HTTPException(404, "Question not found")
    now = time.time()
    copy_q = TeacherQuestion(
        owner_id=user.id,
        folder=q.folder,
        kind=q.kind,
        subject=q.subject,
        level=q.level,
        paper=q.paper,
        chapter=q.chapter,
        chapter_no=q.chapter_no,
        topic=q.topic,
        subtopic=q.subtopic,
        question_type=q.question_type,
        difficulty=q.difficulty,
        marks=q.marks,
        negative_marks=q.negative_marks,
        text=q.text + " (Copy)",
        stimulus=q.stimulus,
        options=list(q.options or []),
        correct=q.correct,
        parts=list(q.parts or []),
        concept=q.concept,
        solution=q.solution,
        book_ref=q.book_ref,
        image_data=q.image_data,
        distractors=dict(q.distractors or {}),
        status="draft",
        version=1,
        created_at=now,
        updated_at=now,
    )
    db.add(copy_q)
    db.commit()
    return {"id": copy_q.id}


# ---------------------------------------------------------------- examinations

class ExamQuestionIn(BaseModel):
    kind: Literal["mcq", "cq", "short", "numeric"] = "mcq"
    subject: str = Field(default="math", max_length=40)
    chapter: str = Field(default="", max_length=120)
    topic: str = Field(default="", max_length=120)
    subtopic: str = Field(default="", max_length=120)
    question_type: str = Field(default="", max_length=120)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    marks: float = Field(default=1.0, gt=0, le=50)
    text: str = Field(min_length=1, max_length=4000)
    options: list[str] = Field(default_factory=list, max_length=6)
    correct: int = Field(default=0, ge=0, le=5)
    parts: list[dict] = Field(default_factory=list, max_length=4)
    concept: str = Field(default="", max_length=3000)
    solution: str = Field(default="", max_length=3000)
    book_ref: str = Field(default="", max_length=300)
    distractors: dict[str, str] = Field(default_factory=dict)


class TeacherExamIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    exam_type: str = Field(default="mcq", max_length=24)
    subject: str = Field(default="math", max_length=40)
    level: Literal["SSC", "HSC"] = "SSC"
    paper: str = Field(default="", max_length=20)
    chapter: str = Field(default="", max_length=120)
    topic: str = Field(default="", max_length=120)
    subtopic: str = Field(default="", max_length=120)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    duration_minutes: int = Field(default=20, ge=1, le=240)
    opens_at: float | None = None
    closes_at: float | None = None
    randomize_questions: bool = False
    randomize_options: bool = False
    negative_marking: float = Field(default=0.0, ge=0, le=5)
    retake_allowed: bool = False
    release_after: Literal["submit", "close", "manual"] = "submit"
    show_solutions: bool = True
    status: Literal["draft", "scheduled", "active"] = "active"
    questions: list[ExamQuestionIn] = Field(min_length=1, max_length=100)
    student_ids: list[int] = Field(default_factory=list)
    batch_ids: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates(self):
        now = time.time()
        if self.opens_at is None:
            self.opens_at = now
        if self.closes_at is None:
            self.closes_at = self.opens_at + 7 * 86400
        if self.closes_at <= self.opens_at:
            raise ValueError("Closing time must follow opening time")
        return self


@router.get("/teacher/exams")
def list_teacher_exams(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    exams = list(db.scalars(select(TeacherExam).where(TeacherExam.teacher_id == user.id).order_by(TeacherExam.id.desc())))
    out = []
    for e in exams:
        sittings = list(db.scalars(select(TeacherSitting).where(TeacherSitting.exam_id == e.id)))
        submitted = [s for s in sittings if s.submitted_at is not None]
        pending_eval = sum(1 for s in submitted if s.status == "awaiting_evaluation")
        assigned = _assigned_students_for_exam(db, e.id)
        out.append(
            {
                "id": e.id,
                "title": e.title,
                "exam_type": e.exam_type,
                "subject": e.subject,
                "level": e.level,
                "paper": e.paper,
                "chapter": e.chapter,
                "topic": e.topic,
                "total_marks": e.total_marks,
                "question_count": len(e.questions),
                "duration_minutes": e.duration_minutes,
                "opens_at": e.opens_at,
                "closes_at": e.closes_at,
                "release_after": e.release_after,
                "status": e.status,
                "assigned_count": len(assigned),
                "submitted_count": len(submitted),
                "pending_evaluation": pending_eval,
                "created_at": e.created_at,
            }
        )
    return {"exams": out}


@router.post("/teacher/exams", status_code=status.HTTP_201_CREATED)
def create_teacher_exam(body: TeacherExamIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    active_ids = _active_student_ids(db, user.id)
    for sid in body.student_ids:
        if sid not in active_ids:
            raise HTTPException(403, f"Student {sid} is not actively connected to you")
    for bid in body.batch_ids:
        b = db.get(TeacherBatch, bid)
        if not b or b.teacher_id != user.id:
            raise HTTPException(404, f"Batch {bid} not found")

    q_dicts = []
    total_marks = 0.0
    for q in body.questions:
        d = q.model_dump()
        if d["kind"] == "cq" and d["parts"]:
            d["marks"] = sum(float(p.get("marks", 0)) for p in d["parts"])
        total_marks += float(d["marks"])
        q_dicts.append(d)

    exam = TeacherExam(
        teacher_id=user.id,
        title=body.title.strip(),
        exam_type=body.exam_type,
        subject=body.subject,
        level=body.level,
        paper=body.paper,
        chapter=body.chapter.strip(),
        topic=body.topic.strip(),
        subtopic=body.subtopic.strip(),
        difficulty=body.difficulty,
        total_marks=round(total_marks, 2),
        duration_minutes=body.duration_minutes,
        opens_at=body.opens_at,
        closes_at=body.closes_at,
        randomize_questions=body.randomize_questions,
        randomize_options=body.randomize_options,
        negative_marking=body.negative_marking,
        retake_allowed=body.retake_allowed,
        release_after=body.release_after,
        show_solutions=body.show_solutions,
        status=body.status,
        questions=q_dicts,
        created_at=time.time(),
    )
    db.add(exam)
    db.flush()

    for sid in set(body.student_ids):
        db.add(TeacherExamAssignment(exam_id=exam.id, student_id=sid))
    for bid in set(body.batch_ids):
        db.add(TeacherExamAssignment(exam_id=exam.id, batch_id=bid))
    db.flush()

    if exam.status in ("active", "scheduled"):
        for sid in _assigned_students_for_exam(db, exam.id):
            _notify(db, sid, "teacher_exam", f"নতুন পরীক্ষা: {exam.title}", f"শিক্ষক: {user.name} · {exam.duration_minutes} মিনিট", "teacher_exam", exam.id)

    db.commit()
    return {"id": exam.id, "total_marks": exam.total_marks, "assigned_students": len(_assigned_students_for_exam(db, exam.id))}


@router.patch("/teacher/exams/{exam_id}")
def update_teacher_exam_status(exam_id: int, status_val: Literal["draft", "scheduled", "active", "closed", "archived"] = Query(alias="status"), ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    e = db.get(TeacherExam, exam_id)
    if not e or e.teacher_id != user.id:
        raise HTTPException(404, "Exam not found")
    was_draft = e.status == "draft"
    e.status = status_val
    if was_draft and status_val in ("active", "scheduled"):
        for sid in _assigned_students_for_exam(db, e.id):
            _notify(db, sid, "teacher_exam", f"নতুন পরীক্ষা: {e.title}", f"শিক্ষক: {user.name}", "teacher_exam", e.id)
    db.commit()
    return {"ok": True, "status": e.status}


@router.get("/teacher/exams/{exam_id}/submissions")
def exam_submissions(exam_id: int, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    e = db.get(TeacherExam, exam_id)
    if not e or e.teacher_id != user.id:
        raise HTTPException(404, "Exam not found")
    rows = list(
        db.execute(
            select(TeacherSitting, User)
            .join(User, User.id == TeacherSitting.student_id)
            .where(TeacherSitting.exam_id == exam_id)
            .order_by(TeacherSitting.submitted_at.desc())
        )
    )
    cq_map = defaultdict(list)
    sids = [s.id for s, _ in rows]
    if sids:
        for a in db.scalars(select(TeacherCqAnswer).where(TeacherCqAnswer.sitting_id.in_(sids))):
            cq_map[a.sitting_id].append(
                {
                    "id": a.id,
                    "question_index": a.question_index,
                    "part": a.part,
                    "text": a.text,
                    "teacher_marks": a.teacher_marks,
                    "feedback": a.feedback,
                }
            )
    return {
        "exam": {"id": e.id, "title": e.title, "total_marks": e.total_marks, "questions": e.questions},
        "sittings": [
            {
                "sitting_id": s.id,
                "student_id": u.id,
                "student_name": u.name,
                "status": s.status,
                "score": s.score,
                "max_score": s.max_score,
                "submitted_at": s.submitted_at,
                "cq_answers": cq_map.get(s.id, []),
            }
            for s, u in rows
        ],
    }


class TeacherCqMarkIn(BaseModel):
    question_index: int = Field(ge=0)
    part: Literal["ক", "খ", "গ", "ঘ"]
    marks: float = Field(ge=0, le=20)
    feedback: str = Field(default="", max_length=1000)


@router.post("/teacher/sittings/{sitting_id}/mark-cq")
def mark_teacher_cq(sitting_id: int, body: TeacherCqMarkIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    s = db.get(TeacherSitting, sitting_id)
    if not s:
        raise HTTPException(404, "Sitting not found")
    e = db.get(TeacherExam, s.exam_id)
    if not e or e.teacher_id != user.id:
        raise HTTPException(403, "Not your exam")
    if body.question_index >= len(e.questions) or e.questions[body.question_index].get("kind") != "cq":
        raise HTTPException(422, "Invalid CQ index")

    q = e.questions[body.question_index]
    part_obj = next((p for p in q.get("parts", []) if p.get("label") == body.part), None)
    max_p = float(part_obj.get("marks", 10)) if part_obj else 10.0
    if body.marks > max_p:
        raise HTTPException(422, f"Marks cannot exceed {max_p}")

    ans = db.scalar(
        select(TeacherCqAnswer).where(
            TeacherCqAnswer.sitting_id == sitting_id,
            TeacherCqAnswer.question_index == body.question_index,
            TeacherCqAnswer.part == body.part,
        )
    )
    if not ans:
        ans = TeacherCqAnswer(sitting_id=sitting_id, question_index=body.question_index, part=body.part, text="")
        db.add(ans)
    ans.teacher_marks = body.marks
    ans.feedback = body.feedback.strip()
    ans.marked_at = time.time()
    db.flush()

    # Recompute sitting total score (MCQ + marked CQ parts)
    mcq_score = sum(float(r.get("marks", 0)) for r in (s.result or []) if r.get("kind") != "cq")
    all_cq = list(db.scalars(select(TeacherCqAnswer).where(TeacherCqAnswer.sitting_id == sitting_id)))
    cq_score = sum(float(a.teacher_marks or 0) for a in all_cq)
    s.score = round(mcq_score + cq_score, 2)

    # Check if any written CQ parts still ungraded
    ungraded = any(a.text.strip() and a.teacher_marks is None for a in all_cq)
    if not ungraded:
        s.status = "evaluated"
        _notify(db, s.student_id, "exam_evaluated", f"মূল্যায়ন সম্পন্ন: {e.title}", f"প্রাপ্ত নম্বর: {s.score}/{s.max_score}", "teacher_sitting", s.id)
    db.commit()
    return {"ok": True, "score": s.score, "max_score": s.max_score, "status": s.status}


# ---------------------------------------------------------------- student-side private/batch exams

@router.get("/student/teacher-exams")
def student_teacher_exams(user: User = Depends(current_user), db: Session = Depends(get_db)):
    active_teachers = _active_teachers_of_student(db, user.id)
    if not active_teachers:
        return {"exams": []}
    exams = list(
        db.scalars(
            select(TeacherExam)
            .where(TeacherExam.teacher_id.in_(active_teachers), TeacherExam.status.in_(["scheduled", "active", "closed"]))
            .order_by(TeacherExam.id.desc())
        )
    )
    sittings = {s.exam_id: s for s in db.scalars(select(TeacherSitting).where(TeacherSitting.student_id == user.id))}
    teachers = {u.id: u.name for u in db.scalars(select(User).where(User.id.in_(active_teachers)))}
    out = []
    for e in exams:
        if user.id not in _assigned_students_for_exam(db, e.id):
            continue
        s = sittings.get(e.id)
        out.append(
            {
                "id": e.id,
                "source": "independent_teacher",
                "teacher_id": e.teacher_id,
                "teacher_name": teachers.get(e.teacher_id, ""),
                "title": e.title,
                "exam_type": e.exam_type,
                "subject": e.subject,
                "level": e.level,
                "total_marks": e.total_marks,
                "question_count": len(e.questions),
                "duration_minutes": e.duration_minutes,
                "opens_at": e.opens_at,
                "closes_at": e.closes_at,
                "status": e.status,
                "sitting": (
                    {
                        "id": s.id,
                        "status": s.status,
                        "score": s.score,
                        "max_score": s.max_score,
                        "submitted_at": s.submitted_at,
                    }
                    if s
                    else None
                ),
            }
        )
    return {"exams": out}


def _active_teachers_of_student(db: Session, student_id: int) -> set[int]:
    return set(
        db.scalars(
            select(TeacherStudentConnection.teacher_id).where(
                TeacherStudentConnection.student_id == student_id,
                TeacherStudentConnection.status == "active",
            )
        )
    )


def _strip_keys(questions: list[dict]) -> list[dict]:
    out = []
    for i, q in enumerate(questions):
        item = {
            "index": i,
            "kind": q.get("kind", "mcq"),
            "subject": q.get("subject", ""),
            "topic": q.get("topic", ""),
            "marks": q.get("marks", 1),
            "text": q.get("text", ""),
            "options": q.get("options", []),
        }
        if item["kind"] == "cq":
            item["parts"] = [{"label": p.get("label"), "text": p.get("text"), "marks": p.get("marks")} for p in q.get("parts", [])]
        out.append(item)
    return out


def _finish_teacher_sitting(db: Session, s: TeacherSitting, e: TeacherExam) -> None:
    answers = s.answers or {}
    results = []
    total_score = 0.0
    has_pending_cq = False
    cq_written = set(
        db.scalars(
            select(TeacherCqAnswer.question_index).where(
                TeacherCqAnswer.sitting_id == s.id,
                TeacherCqAnswer.text != "",
            )
        )
    )
    for i, q in enumerate(e.questions):
        kind = q.get("kind", "mcq")
        marks = float(q.get("marks", 1))
        if kind == "cq":
            written = i in cq_written
            if written:
                has_pending_cq = True
            results.append({"question": i, "kind": "cq", "outcome": "pending" if written else "unanswered", "marks": 0.0, "max_marks": marks})
        else:
            chosen = answers.get(str(i))
            if chosen is None:
                results.append({"question": i, "kind": kind, "outcome": "unanswered", "marks": 0.0, "max_marks": marks})
            elif chosen == q.get("correct"):
                total_score += marks
                results.append({"question": i, "kind": kind, "outcome": "correct", "marks": marks, "max_marks": marks})
            else:
                neg = float(e.negative_marking or 0.0)
                total_score -= neg
                results.append({"question": i, "kind": kind, "outcome": "incorrect", "marks": -neg if neg else 0.0, "max_marks": marks})

    s.result = results
    s.score = round(max(0.0, total_score), 2)
    s.max_score = e.total_marks
    s.submitted_at = time.time()
    s.status = "awaiting_evaluation" if has_pending_cq else "evaluated"


@router.post("/student/teacher-exams/{exam_id}/start")
def start_teacher_exam(exam_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e = db.get(TeacherExam, exam_id)
    if not e or e.status not in ("active", "scheduled"):
        raise HTTPException(404, "Exam is not open")
    if e.teacher_id not in _active_teachers_of_student(db, user.id) or user.id not in _assigned_students_for_exam(db, e.id):
        raise HTTPException(403, "You are not assigned to this exam")
    now = time.time()
    if now < e.opens_at or now > e.closes_at:
        raise HTTPException(409, "Exam is not open right now")

    s = db.scalar(select(TeacherSitting).where(TeacherSitting.exam_id == exam_id, TeacherSitting.student_id == user.id))
    if s and s.submitted_at is not None and not e.retake_allowed:
        return {"sitting_id": s.id, "submitted": True, "status": s.status}
    if not s:
        s = TeacherSitting(
            exam_id=exam_id,
            student_id=user.id,
            started_at=now,
            deadline=min(e.closes_at, now + e.duration_minutes * 60),
            answers={},
            max_score=e.total_marks,
            status="in_progress",
        )
        db.add(s)
        db.commit()
    return {
        "sitting_id": s.id,
        "exam_title": e.title,
        "deadline": s.deadline,
        "answers": s.answers,
        "questions": _strip_keys(e.questions),
        "submitted": s.submitted_at is not None,
    }


class TeacherAnswersIn(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)
    cq_texts: dict[str, str] = Field(default_factory=dict)  # "0:ক" -> written text


@router.put("/student/teacher-sittings/{sitting_id}/answers")
def save_teacher_sitting_answers(sitting_id: int, body: TeacherAnswersIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = db.get(TeacherSitting, sitting_id)
    if not s or s.student_id != user.id:
        raise HTTPException(404, "Sitting not found")
    if s.submitted_at is not None:
        raise HTTPException(409, "Already submitted")
    e = db.get(TeacherExam, s.exam_id)
    if time.time() > s.deadline:
        _finish_teacher_sitting(db, s, e)
        db.commit()
        raise HTTPException(409, "Time expired; saved answers submitted")

    s.answers = body.answers
    for key, txt in body.cq_texts.items():
        if ":" not in key:
            continue
        idx_str, part = key.split(":", 1)
        if not idx_str.isdigit():
            continue
        idx = int(idx_str)
        ans = db.scalar(select(TeacherCqAnswer).where(TeacherCqAnswer.sitting_id == sitting_id, TeacherCqAnswer.question_index == idx, TeacherCqAnswer.part == part))
        if not ans:
            ans = TeacherCqAnswer(sitting_id=sitting_id, question_index=idx, part=part, text=txt)
            db.add(ans)
        else:
            ans.text = txt
    db.commit()
    return {"ok": True}


@router.post("/student/teacher-sittings/{sitting_id}/submit")
def submit_teacher_sitting(sitting_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = db.get(TeacherSitting, sitting_id)
    if not s or s.student_id != user.id:
        raise HTTPException(404, "Sitting not found")
    if s.submitted_at is not None:
        return {"sitting_id": s.id, "score": s.score, "max_score": s.max_score, "status": s.status}
    e = db.get(TeacherExam, s.exam_id)
    _finish_teacher_sitting(db, s, e)
    _notify(db, e.teacher_id, "exam_submitted", f"{user.name} '{e.title}' জমা দিয়েছে", f"স্কোর: {s.score}/{s.max_score}", "teacher_sitting", s.id)
    db.commit()
    return {"sitting_id": s.id, "score": s.score, "max_score": s.max_score, "status": s.status}


@router.get("/student/teacher-sittings/{sitting_id}/result")
def student_teacher_sitting_result(sitting_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = db.get(TeacherSitting, sitting_id)
    if not s or s.student_id != user.id:
        raise HTTPException(404, "Sitting not found")
    if s.submitted_at is None:
        raise HTTPException(409, "Submit the exam first")
    e = db.get(TeacherExam, s.exam_id)
    released = e.release_after == "submit" or (e.release_after == "close" and time.time() >= e.closes_at) or s.status == "evaluated"
    cq_rows = list(db.scalars(select(TeacherCqAnswer).where(TeacherCqAnswer.sitting_id == sitting_id)))
    cq_map = {(a.question_index, a.part): a for a in cq_rows}

    questions_out = []
    for i, q in enumerate(e.questions):
        r = s.result[i] if s.result and i < len(s.result) else {}
        if not r and q.get("kind", "mcq") != "cq":
            # no stored per-question result (older or seeded sittings): derive it from the saved answer, as grading does
            chosen = (s.answers or {}).get(str(i))
            ok = chosen is not None and chosen == q.get("correct")
            r = {"outcome": "unanswered" if chosen is None else "correct" if ok else "incorrect",
                 "marks": q.get("marks", 1) if ok else 0}
        item = {
            "index": i,
            "kind": q.get("kind", "mcq"),
            "subject": q.get("subject", e.subject),
            "topic": q.get("topic", e.topic),
            "text": q.get("text", ""),
            "marks": q.get("marks", 1),
            "outcome": r.get("outcome", "unanswered"),
            "got_marks": r.get("marks", 0),
        }
        if item["kind"] == "cq":
            item["parts"] = [
                {
                    "label": p.get("label"),
                    "text": p.get("text"),
                    "marks": p.get("marks"),
                    "student_text": cq_map[(i, p.get("label"))].text if (i, p.get("label")) in cq_map else "",
                    "teacher_marks": cq_map[(i, p.get("label"))].teacher_marks if (i, p.get("label")) in cq_map else None,
                    "feedback": cq_map[(i, p.get("label"))].feedback if (i, p.get("label")) in cq_map else "",
                    "model_answer": p.get("answer", "") if released and e.show_solutions else "",
                }
                for p in q.get("parts", [])
            ]
        else:
            item["options"] = q.get("options", [])
            item["chosen"] = (s.answers or {}).get(str(i))
            if released:
                item["correct"] = q.get("correct")
                if e.show_solutions:
                    item["concept"] = q.get("concept", "")
                    item["solution"] = q.get("solution", "")
                    item["book_ref"] = q.get("book_ref", "")
        questions_out.append(item)

    return {
        "sitting_id": s.id,
        "exam_id": e.id,
        "teacher_id": e.teacher_id,
        "title": e.title,
        "subject": e.subject,
        "score": s.score,
        "max_score": s.max_score,
        "percentage": round(s.score / s.max_score * 100) if s.max_score else 0,
        "status": s.status,
        "released": released,
        "questions": questions_out,
    }


# ---------------------------------------------------------------- homework, routine & attendance

class HomeworkIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    subject: str = Field(default="", max_length=40)
    topic: str = Field(default="", max_length=120)
    instructions: str = Field(default="", max_length=3000)
    batch_id: int | None = None
    student_id: int | None = None
    due_at: float | None = None


class HomeworkSubIn(BaseModel):
    content: str = Field(min_length=1, max_length=5000)


class HomeworkEvalIn(BaseModel):
    marks: float = Field(ge=0, le=100)
    feedback: str = Field(default="", max_length=1000)


@router.get("/teacher/homework")
def list_teacher_homework(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    hws = list(db.scalars(select(TeacherHomework).where(TeacherHomework.teacher_id == user.id).order_by(TeacherHomework.id.desc())))
    out = []
    for h in hws:
        subs = list(
            db.execute(
                select(HomeworkSubmission, User)
                .join(User, User.id == HomeworkSubmission.student_id)
                .where(HomeworkSubmission.homework_id == h.id)
            )
        )
        out.append(
            {
                "id": h.id,
                "title": h.title,
                "subject": h.subject,
                "topic": h.topic,
                "instructions": h.instructions,
                "batch_id": h.batch_id,
                "student_id": h.student_id,
                "due_at": h.due_at,
                "created_at": h.created_at,
                "submissions": [
                    {
                        "id": sub.id,
                        "student_id": u.id,
                        "student_name": u.name,
                        "content": sub.content,
                        "status": sub.status,
                        "marks": sub.marks,
                        "feedback": sub.feedback,
                        "submitted_at": sub.submitted_at,
                    }
                    for sub, u in subs
                ],
            }
        )
    return {"homework": out}


@router.post("/teacher/homework", status_code=status.HTTP_201_CREATED)
def create_homework(body: HomeworkIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    hw = TeacherHomework(
        teacher_id=user.id,
        batch_id=body.batch_id,
        student_id=body.student_id,
        title=body.title.strip(),
        subject=body.subject.strip(),
        topic=body.topic.strip(),
        instructions=body.instructions.strip(),
        due_at=body.due_at,
        created_at=time.time(),
    )
    db.add(hw)
    db.flush()
    targets = set()
    if body.student_id:
        targets.add(body.student_id)
    if body.batch_id:
        targets |= set(db.scalars(select(BatchMembership.student_id).where(BatchMembership.batch_id == body.batch_id, BatchMembership.status == "active")))
    for sid in targets:
        _notify(db, sid, "homework", f"নতুন বাড়ির কাজ: {hw.title}", f"শিক্ষক: {user.name}", "homework", hw.id)
    db.commit()
    return {"id": hw.id}


@router.post("/teacher/homework/{hw_id}/evaluate/{sub_id}")
def evaluate_homework(hw_id: int, sub_id: int, body: HomeworkEvalIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    hw = db.get(TeacherHomework, hw_id)
    sub = db.get(HomeworkSubmission, sub_id)
    if not hw or hw.teacher_id != user.id or not sub or sub.homework_id != hw_id:
        raise HTTPException(404, "Submission not found")
    sub.marks = body.marks
    sub.feedback = body.feedback.strip()
    sub.status = "evaluated"
    sub.evaluated_at = time.time()
    _notify(db, sub.student_id, "homework_evaluated", f"বাড়ির কাজের মূল্যায়ন: {hw.title}", f"নম্বর: {sub.marks}", "homework", hw.id)
    db.commit()
    return {"ok": True}


@router.get("/student/teacher-homework")
def student_homework(user: User = Depends(current_user), db: Session = Depends(get_db)):
    active_teachers = _active_teachers_of_student(db, user.id)
    if not active_teachers:
        return {"homework": []}
    my_batches = set(db.scalars(select(BatchMembership.batch_id).where(BatchMembership.student_id == user.id, BatchMembership.status == "active")))
    hws = list(db.scalars(select(TeacherHomework).where(TeacherHomework.teacher_id.in_(active_teachers)).order_by(TeacherHomework.id.desc())))
    subs = {s.homework_id: s for s in db.scalars(select(HomeworkSubmission).where(HomeworkSubmission.student_id == user.id))}
    teachers = {u.id: u.name for u in db.scalars(select(User).where(User.id.in_(active_teachers)))}
    out = []
    for h in hws:
        if h.student_id != user.id and (h.batch_id not in my_batches):
            continue
        sub = subs.get(h.id)
        out.append(
            {
                "id": h.id,
                "teacher_name": teachers.get(h.teacher_id, ""),
                "title": h.title,
                "subject": h.subject,
                "topic": h.topic,
                "instructions": h.instructions,
                "due_at": h.due_at,
                "submission": (
                    {"id": sub.id, "content": sub.content, "status": sub.status, "marks": sub.marks, "feedback": sub.feedback, "submitted_at": sub.submitted_at}
                    if sub
                    else None
                ),
            }
        )
    return {"homework": out}


@router.post("/student/teacher-homework/{hw_id}/submit")
def submit_homework(hw_id: int, body: HomeworkSubIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    hw = db.get(TeacherHomework, hw_id)
    if not hw or hw.teacher_id not in _active_teachers_of_student(db, user.id):
        raise HTTPException(404, "Homework not found")
    now = time.time()
    sub = db.scalar(select(HomeworkSubmission).where(HomeworkSubmission.homework_id == hw_id, HomeworkSubmission.student_id == user.id))
    late = bool(hw.due_at and now > hw.due_at)
    if sub:
        sub.content = body.content.strip()
        sub.submitted_at = now
        sub.status = "late" if late else "submitted"
    else:
        db.add(HomeworkSubmission(homework_id=hw_id, student_id=user.id, content=body.content.strip(), status="late" if late else "submitted", submitted_at=now))
    _notify(db, hw.teacher_id, "homework_submitted", f"{user.name} '{hw.title}' জমা দিয়েছে", "", "homework", hw.id)
    db.commit()
    return {"ok": True}


class RoutineIn(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    subject: str = Field(default="", max_length=40)
    batch_id: int | None = None
    student_id: int | None = None
    day_of_week: str = Field(default="", max_length=16)
    date_str: str = Field(default="", max_length=10)
    start_time: str = Field(default="17:00", max_length=10)
    duration_minutes: int = Field(default=60, ge=15, le=240)
    location: str = Field(default="", max_length=240)


@router.get("/teacher/routine")
def list_routine(ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    rows = list(db.scalars(select(TeacherClassSession).where(TeacherClassSession.teacher_id == user.id).order_by(TeacherClassSession.id.desc())))
    return {
        "sessions": [
            {
                "id": r.id,
                "title": r.title,
                "subject": r.subject,
                "batch_id": r.batch_id,
                "student_id": r.student_id,
                "day_of_week": r.day_of_week,
                "date_str": r.date_str,
                "start_time": r.start_time,
                "duration_minutes": r.duration_minutes,
                "location": r.location,
                "status": r.status,
            }
            for r in rows
        ]
    }


@router.post("/teacher/routine", status_code=status.HTTP_201_CREATED)
def create_routine(body: RoutineIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    r = TeacherClassSession(
        teacher_id=user.id,
        batch_id=body.batch_id,
        student_id=body.student_id,
        title=body.title.strip(),
        subject=body.subject.strip(),
        day_of_week=body.day_of_week.strip(),
        date_str=body.date_str.strip(),
        start_time=body.start_time.strip(),
        duration_minutes=body.duration_minutes,
        location=body.location.strip(),
        created_at=time.time(),
    )
    db.add(r)
    db.commit()
    return {"id": r.id}


@router.patch("/teacher/routine/{session_id}")
def update_routine_status(session_id: int, status_val: Literal["scheduled", "cancelled", "completed"] = Query(alias="status"), ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    r = db.get(TeacherClassSession, session_id)
    if not r or r.teacher_id != user.id:
        raise HTTPException(404, "Session not found")
    r.status = status_val
    db.commit()
    return {"ok": True}


class AttendanceRow(BaseModel):
    student_id: int
    status: Literal["present", "absent", "late"]
    note: str = Field(default="", max_length=200)


class AttendanceBulkIn(BaseModel):
    day: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    batch_id: int = 0
    records: list[AttendanceRow] = Field(min_length=1)


@router.get("/teacher/attendance")
def get_teacher_attendance(day: str = "", batch_id: int | None = None, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    stmt = select(TeacherAttendance).where(TeacherAttendance.teacher_id == user.id)
    if day:
        stmt = stmt.where(TeacherAttendance.day == day)
    if batch_id is not None:
        stmt = stmt.where(TeacherAttendance.batch_id == batch_id)
    rows = list(db.scalars(stmt.order_by(TeacherAttendance.day.desc())))
    names = {u.id: u.name for u in db.scalars(select(User).where(User.id.in_([r.student_id for r in rows])))} if rows else {}
    return {
        "records": [
            {"id": r.id, "student_id": r.student_id, "student_name": names.get(r.student_id, ""), "batch_id": r.batch_id, "day": r.day, "status": r.status, "note": r.note}
            for r in rows
        ]
    }


@router.post("/teacher/attendance")
def save_teacher_attendance(body: AttendanceBulkIn, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    active = _active_student_ids(db, user.id)
    for rec in body.records:
        if rec.student_id not in active:
            raise HTTPException(403, f"Student {rec.student_id} is not connected to you")
        row = db.scalar(
            select(TeacherAttendance).where(
                TeacherAttendance.teacher_id == user.id,
                TeacherAttendance.student_id == rec.student_id,
                TeacherAttendance.day == body.day,
                TeacherAttendance.batch_id == body.batch_id,
            )
        )
        if row:
            row.status = rec.status
            row.note = rec.note
        else:
            db.add(TeacherAttendance(teacher_id=user.id, batch_id=body.batch_id, student_id=rec.student_id, day=body.day, status=rec.status, note=rec.note))
    db.commit()
    return {"ok": True}
