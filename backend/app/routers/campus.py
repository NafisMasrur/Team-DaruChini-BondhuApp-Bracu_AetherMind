"""Institutions: section-code enrollment with approval -> exams -> topic/type evidence -> support.

Roles inside one institution:
  admin    owner or staff admin: sections, invitation codes, approvals, staff, everything below
  teacher  assigned sections only: attendance, exams, learning reports, consultations
  student  an approved (active) enrollment in exactly one section of that institution
A pending or rejected enrollment can see its own request status and nothing else.
"""
import math
import secrets
import time
from datetime import date, datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import help_alerts
from ..auth import current_user, normalize_phone
from ..bdtime import BD, today as bd_today
from ..campus_models import (Attendance, Campus, CampusExam, CampusSection, CampusSitting, CampusStaff,
                             Enrollment, Intervention, RecoveryCredit, SectionTeacher)
from ..config import settings
from ..handles import handle_for
from ..db import get_db
from ..models import User

router = APIRouter(prefix='/campus', tags=['institutions'])

PAID_PLANS = ('private', 'family', 'premium', 'plus')
CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'  # no 0/O, 1/I: codes are read aloud and copied by hand
SIMS = Literal['trig_height', 'mole_mass', 'incline', 'motion', 'freefall', 'ohm', 'quadratic']


# ---------------------------------------------------------------- request bodies

class CreateCampus(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    kind: Literal['school', 'college', 'coaching'] = 'school'


class SectionIn(BaseModel):
    klass: str = Field(min_length=1, max_length=20)
    group: str = Field(default='', max_length=40)
    section: str = Field(min_length=1, max_length=20)
    code_expires_at: float | None = None


class CodeChange(BaseModel):
    active: bool | None = None
    expires_at: float | None = None
    clear_expiry: bool = False
    regenerate: bool = False


class TeacherIn(BaseModel):
    phone: str
    subject: str = Field(default='', max_length=40)


class StaffIn(BaseModel):
    phone: str
    role: Literal['admin', 'teacher']


class CodeIn(BaseModel):
    code: str = Field(min_length=4, max_length=30)


class JoinIn(CodeIn):
    roll: str = Field(min_length=1, max_length=30)


class Decision(BaseModel):
    action: Literal['approve', 'reject']
    note: str = Field(default='', max_length=300)


class StudentChange(BaseModel):
    section_id: int | None = None
    roll: str | None = Field(default=None, min_length=1, max_length=30)


class RubricStep(BaseModel):
    step: str = Field(min_length=1, max_length=500)
    marks: float = Field(gt=0, le=10)


class CqPart(BaseModel):
    """One subpart of a CQ (সৃজনশীল) question: ক, খ, গ or ঘ, with its marks and a step-by-step rubric."""
    label: Literal['ক', 'খ', 'গ', 'ঘ']
    text: str = Field(min_length=1, max_length=2000)
    marks: float = Field(gt=0, le=10)
    level: str = Field(default='', max_length=30)        # জ্ঞানমূলক | অনুধাবন | প্রয়োগ | উচ্চতর দক্ষতা
    topic: str = Field(default='', max_length=100)       # empty: the question's topic
    rubric: list[RubricStep] = Field(default_factory=list, max_length=12)
    answer: str = Field(default='', max_length=3000)     # model answer, shown after the exam closes


class Item(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
    subject: Literal['math', 'higher_math', 'physics', 'chemistry']
    topic: str = Field(min_length=1, max_length=100)
    question_type: str = Field(min_length=1, max_length=100)
    kind: Literal['mcq', 'cq'] = 'mcq'
    options: list[str] = Field(default_factory=list, max_length=6)
    correct: int = Field(default=0, ge=0, le=5)
    parts: list[CqPart] = Field(default_factory=list, max_length=4)
    # question metadata used by the academic reports (all optional)
    level: str = Field(default='', max_length=10)          # SSC | HSC
    paper: str = Field(default='', max_length=30)          # ১ম পত্র | ২য় পত্র
    chapter: str = Field(default='', max_length=120)
    chapter_no: int | None = Field(default=None, ge=1, le=20)
    subtopic: str = Field(default='', max_length=120)
    difficulty: Literal['', 'easy', 'medium', 'hard'] = ''
    concept_tested: str = Field(default='', max_length=300)
    marks: float = Field(default=1, gt=0, le=40)
    book_ref: str = Field(default='', max_length=300)
    distractors: dict[str, str] = Field(default_factory=dict, max_length=6)   # wrong option -> concept | calculation | unit | reading
    concept: str = Field(default='', max_length=3000)
    solution: str = Field(default='', max_length=3000)  # step-by-step, one step per line
    video_id: str | None = Field(default=None, pattern=r'^[A-Za-z0-9_-]{11}$')
    video_start: int = Field(default=0, ge=0, le=86400)
    simulation_id: SIMS | None = None

    @model_validator(mode='after')
    def valid_options(self):
        if self.kind == 'cq':
            if not self.parts or len({p.label for p in self.parts}) != len(self.parts):
                raise ValueError('A CQ question needs its parts (ক, খ, গ, ঘ), each once')
            return self
        if len(self.options) < 2 or self.correct >= len(self.options) or len(set(self.options)) != len(self.options) or any(not x.strip() or len(x) > 1000 for x in self.options):
            raise ValueError('Provide distinct nonempty options and a valid correct option')
        return self


class ExamIn(BaseModel):
    paper: bool = False
    title: str = Field(min_length=2, max_length=120)
    section_id: int | None = None
    classroom: str = Field(default='', max_length=80)  # legacy free-text class; use section_id
    duration_minutes: int = Field(ge=1, le=240)
    opens_at: float
    closes_at: float
    questions: list[Item] = Field(min_length=1, max_length=100)
    release_after: Literal['close', 'submit'] = 'close'

    @model_validator(mode='after')
    def dates(self):
        if not math.isfinite(self.opens_at) or not math.isfinite(self.closes_at) or self.closes_at <= self.opens_at:
            raise ValueError('Closing time must follow opening time')
        if self.section_id is None and not self.classroom.strip():
            raise ValueError('Choose a section')
        return self


class Answers(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict, max_length=100)


class SupportIn(BaseModel):
    user_id: int
    topic: str = Field(min_length=1, max_length=100)
    question_type: str = Field(min_length=1, max_length=100)
    status: Literal['open', 'scheduled', 'resolved']
    note: str = Field(default='', max_length=1000)              # private to staff
    student_message: str = Field(default='', max_length=500)    # shown to the student
    scheduled_at: float | None = None


class AttendanceMark(BaseModel):
    status: Literal['present', 'absent', 'late', 'excused']


# ---------------------------------------------------------------- helpers

def new_code(db) -> str:
    while True:
        code = ''.join(secrets.choice(CODE_ALPHABET) for _ in range(8))
        if not db.scalar(select(CampusSection.id).where(CampusSection.code == code)):
            return code


def clean_code(raw: str) -> str:
    return ''.join(ch for ch in raw.upper() if ch.isalnum())


def show_code(code: str) -> str:
    return code[:4] + '-' + code[4:] if len(code) == 8 else code


def label(s: CampusSection) -> str:
    parts = ['Class ' + s.klass] + ([s.group] if s.group else []) + ['Section ' + s.section]
    return ' · '.join(parts)


def role_in(db, c: Campus, user: User) -> str | None:
    if c.owner_id == user.id:
        return 'admin'
    return db.scalar(select(CampusStaff.role).where(CampusStaff.campus_id == c.id, CampusStaff.user_id == user.id))


def get_campus(db, campus_id) -> Campus:
    c = db.get(Campus, campus_id)
    if not c:
        raise HTTPException(404, 'Institution not found')
    return c


def staff_campus(db, campus_id, user, admin=False) -> tuple[Campus, str]:
    c = get_campus(db, campus_id)
    role = role_in(db, c, user)
    if role is None or (admin and role != 'admin'):
        raise HTTPException(403, 'Institution access denied')
    return c, role


def allowed_sections(db, c, user, role) -> set[int] | None:
    """None means every section (admin). Teachers see only sections they are assigned to."""
    if role == 'admin':
        return None
    return set(db.scalars(select(SectionTeacher.section_id).join(CampusSection, CampusSection.id == SectionTeacher.section_id)
                          .where(CampusSection.campus_id == c.id, SectionTeacher.user_id == user.id)))


def check_section(sections, section_id):
    if sections is not None and section_id not in sections:
        raise HTTPException(403, 'This section is not assigned to you')


def section_for(db, c, section_id) -> CampusSection:
    s = db.get(CampusSection, section_id)
    if not s or s.campus_id != c.id:
        raise HTTPException(404, 'Section not found')
    return s


def membership(db, campus_id, user_id) -> Enrollment | None:
    return db.scalar(select(Enrollment).where(Enrollment.campus_id == campus_id, Enrollment.user_id == user_id))


def student_campus(db, campus_id, user) -> tuple[Campus, Enrollment]:
    c = get_campus(db, campus_id)
    m = membership(db, c.id, user.id)
    if not m:
        raise HTTPException(403, 'Institution access denied')
    if m.status != 'active':
        raise HTTPException(403, 'Your enrollment is waiting for approval' if m.status == 'pending' else 'Enrollment not approved')
    return c, m


def active(c):
    if c.access_until < time.time():
        raise HTTPException(402, 'Institution trial expired. Subscription activation is not connected yet.')


def exam_visible_to(e: CampusExam, m: Enrollment) -> bool:
    return e.section_id == m.section_id if e.section_id is not None else e.classroom == m.classroom


def exam_for_student(db, exam_id, user) -> tuple[CampusExam, Campus]:
    e = db.get(CampusExam, exam_id)
    if not e:
        raise HTTPException(404, 'Exam not found')
    c = get_campus(db, e.campus_id)
    if role_in(db, c, user):
        raise HTTPException(403, 'Staff cannot take an institution exam')
    c, m = student_campus(db, e.campus_id, user)
    if not exam_visible_to(e, m):
        raise HTTPException(403, 'This exam is for a different section')
    return e, c


def finish(s, e):
    """Grade the MCQs. A CQ waits for the teacher's marks ('pending'), or is 'unanswered' if nothing was written."""
    written = _cq_written(s)
    s.result = [dict(question=i, subject=q['subject'], topic=q['topic'], question_type=q['question_type'],
                     outcome=('pending' if i in written else 'unanswered') if q.get('kind') == 'cq' else
                     'unanswered' if str(i) not in s.answers else 'correct' if s.answers[str(i)] == q['correct'] else 'incorrect')
                for i, q in enumerate(e.questions)]
    s.submitted_at = time.time()


def _cq_written(s) -> set[int]:
    """Question indexes of the CQs this sitting has any written answer for."""
    from sqlalchemy.orm import object_session
    from ..academic_models import CqAnswer
    db = object_session(s)
    if db is None or s.id is None:
        return set()
    return {a.question_index for a in db.scalars(select(CqAnswer).where(CqAnswer.sitting_id == s.id)) if a.text.strip()}


def released(e, s) -> bool:
    """May this submitted sitting see answers and solutions yet?"""
    if s is None or s.submitted_at is None:
        return False
    return (getattr(e, 'release_after', 'close') == 'submit') or time.time() >= e.closes_at


def phase(e, now=None) -> str:
    now = now or time.time()
    return 'upcoming' if now < e.opens_at else 'ongoing' if now < e.closes_at else 'completed'


def public_exam(e, section=None):
    return dict(id=e.id, campus_id=e.campus_id, title=e.title, classroom=section and label(section) or e.classroom,
                section_id=e.section_id, duration_minutes=e.duration_minutes, opens_at=e.opens_at, closes_at=e.closes_at,
                count=len(e.questions), phase=phase(e), subjects=sorted({q['subject'] for q in e.questions}))


def user_by_phone(db, phone) -> User:
    u = db.scalar(select(User).where(User.phone == normalize_phone(phone)))
    if not u:
        raise HTTPException(404, 'No Bondhu account uses this number. Ask them to create one first.')
    return u


def masked(phone: str) -> str:
    return phone[:3] + '•••••' + phone[-3:] if phone and len(phone) >= 6 else ''


# ---------------------------------------------------------------- learning-help credits

def period_start(now=None) -> float:
    """Credits spent after this moment count against the allowance (see config.free_help_reset)."""
    now = datetime.fromtimestamp(now or time.time(), BD)   # days and months turn over at Bangladesh midnight
    if settings.free_help_reset == 'daily':
        return now.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    if settings.free_help_reset == 'monthly':
        return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).timestamp()
    return 0.0  # lifetime: the account total never resets


def credits(db, user) -> dict:
    spent = list(db.scalars(select(RecoveryCredit).where(RecoveryCredit.user_id == user.id)))
    used = sum(1 for c in spent if c.created_at >= period_start())
    paid = user.plan in PAID_PLANS
    from ..meter import summary
    return dict(ai=summary(db, user), free_total=settings.free_help_credits, used=used, remaining=max(0, settings.free_help_credits - used),
                reset=settings.free_help_reset, paid=paid, ever=len(spent))


@router.get('/help-credits')
def help_credits(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return credits(db, user)


# ---------------------------------------------------------------- my institutions

@router.get('/mine')
def mine(user: User = Depends(current_user), db: Session = Depends(get_db)):
    out = []
    staff_ids = dict(db.execute(select(CampusStaff.campus_id, CampusStaff.role).where(CampusStaff.user_id == user.id)).all())
    for c in db.scalars(select(Campus).where((Campus.owner_id == user.id) | Campus.id.in_(list(staff_ids)))):
        out.append(dict(id=c.id, name=c.name, kind=c.kind, role='admin' if c.owner_id == user.id else staff_ids[c.id],
                        access_until=c.access_until))
    for m, c in db.execute(select(Enrollment, Campus).join(Campus, Campus.id == Enrollment.campus_id).where(Enrollment.user_id == user.id)):
        s = db.get(CampusSection, m.section_id) if m.section_id else None
        out.append(dict(id=c.id, name=c.name, kind=c.kind, role='student', status=m.status, roll=m.roll,
                        section_id=m.section_id, classroom=label(s) if s else m.classroom,
                        klass=s.klass if s else '', group=s.group if s else '', section=s.section if s else '',
                        requested_at=m.requested_at, decision_note=m.decision_note if m.status == 'rejected' else ''))
    return {'institutions': out, 'personal_learning': user.plan in PAID_PLANS, 'billing_connected': False,
            'help': credits(db, user), 'user': dict(id=user.id, name=user.name, handle=handle_for(db, user), phone=user.phone, plan=user.plan)}


@router.post('', status_code=201)
def create(body: CreateCampus, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = Campus(owner_id=user.id, name=body.name.strip(), kind=body.kind, join_code=secrets.token_urlsafe(12),
               access_until=time.time() + 7 * 86400)
    db.add(c)
    db.flush()
    db.add(CampusStaff(campus_id=c.id, user_id=user.id, role='admin'))
    db.commit()
    return {'id': c.id, 'access_until': c.access_until, 'mode': '7-day local pilot; no payment taken'}


# ---------------------------------------------------------------- overview

@router.get('/{campus_id}/overview')
def overview(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    sections = allowed_sections(db, c, user, role)
    members = [m for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == c.id))
               if sections is None or m.section_id in sections]
    act = [m for m in members if m.status == 'active']
    today = bd_today().isoformat()
    marks = {a.enrollment_id: a.status for a in db.scalars(select(Attendance).where(Attendance.day == today, Attendance.enrollment_id.in_([m.id for m in act])))}
    tally = {k: sum(1 for v in marks.values() if v == k) for k in ('present', 'absent', 'late', 'excused')}
    exams = [e for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == c.id))
             if sections is None or e.section_id in sections]
    report = evidence(db, c.id, sections=sections)['students']
    follow = [r for r in report if r['signal'] == 'needs_support' and r['support']['status'] != 'resolved']
    secs = {s.id: s for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == c.id))}
    return dict(name=c.name, kind=c.kind, role=role, access_until=c.access_until, today=today,
                students=len(act), pending=sum(1 for m in members if m.status == 'pending') if role == 'admin' else None,
                sections=len(secs) if sections is None else len(sections),
                attendance=dict(marked=len(marks), total=len(act), **tally),
                upcoming=[public_exam(e, secs.get(e.section_id)) for e in sorted(exams, key=lambda e: e.opens_at) if phase(e) != 'completed'][:5],
                follow_up=len(follow))


# ---------------------------------------------------------------- classes & sections

def section_view(db, s, role, with_code):
    teachers = [dict(user_id=u.id, name=u.name, subject=t.subject) for t, u in
                db.execute(select(SectionTeacher, User).join(User, User.id == SectionTeacher.user_id).where(SectionTeacher.section_id == s.id))]
    counts = dict(db.execute(select(Enrollment.status, func.count()).where(Enrollment.section_id == s.id).group_by(Enrollment.status)).all())
    out = dict(id=s.id, klass=s.klass, group=s.group, section=s.section, label=label(s), teachers=teachers,
               active=counts.get('active', 0), pending=counts.get('pending', 0))
    if with_code:
        expired = s.code_expires_at is not None and s.code_expires_at < time.time()
        out.update(code=show_code(s.code), code_active=s.code_active, code_expires_at=s.code_expires_at,
                   code_state='disabled' if not s.code_active else 'expired' if expired else 'open')
    return out


@router.get('/{campus_id}/sections')
def sections_list(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    rows = db.scalars(select(CampusSection).where(CampusSection.campus_id == c.id).order_by(CampusSection.klass, CampusSection.group, CampusSection.section))
    return [section_view(db, s, role, role == 'admin') for s in rows if allowed is None or s.id in allowed]


@router.post('/{campus_id}/sections', status_code=201)
def section_create(campus_id: int, body: SectionIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user, admin=True)
    s = CampusSection(campus_id=c.id, klass=body.klass.strip(), group=body.group.strip(), section=body.section.strip().upper(),
                      code=new_code(db), code_active=True, code_expires_at=body.code_expires_at)
    db.add(s)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'This class, group and section already exists')
    return section_view(db, s, role, True)


@router.patch('/{campus_id}/sections/{section_id}/code')
def section_code(campus_id: int, section_id: int, body: CodeChange, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user, admin=True)
    s = section_for(db, c, section_id)
    if body.regenerate:
        s.code = new_code(db)   # the old code stops working at once
        s.code_active = True
    if body.active is not None:
        s.code_active = body.active
    if body.clear_expiry:
        s.code_expires_at = None
    elif body.expires_at is not None:
        if not math.isfinite(body.expires_at):
            raise HTTPException(422, 'Invalid expiry')
        s.code_expires_at = body.expires_at
    db.commit()
    return section_view(db, s, role, True)


@router.post('/{campus_id}/sections/{section_id}/teachers', status_code=201)
def section_teacher(campus_id: int, section_id: int, body: TeacherIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user, admin=True)
    s = section_for(db, c, section_id)
    t = user_by_phone(db, body.phone)
    if membership(db, c.id, t.id):
        raise HTTPException(409, 'This account is enrolled here as a student')
    if role_in(db, c, t) is None:
        db.add(CampusStaff(campus_id=c.id, user_id=t.id, role='teacher'))
    db.add(SectionTeacher(section_id=s.id, user_id=t.id, subject=body.subject.strip()))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Already assigned')
    return section_view(db, s, role, True)


@router.delete('/{campus_id}/sections/{section_id}/teachers/{teacher_id}')
def section_teacher_remove(campus_id: int, section_id: int, teacher_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user, admin=True)
    s = section_for(db, c, section_id)
    for row in db.scalars(select(SectionTeacher).where(SectionTeacher.section_id == s.id, SectionTeacher.user_id == teacher_id)):
        db.delete(row)
    db.commit()
    return section_view(db, s, role, True)


# ---------------------------------------------------------------- student joins with a section code

def open_section(db, raw_code) -> tuple[CampusSection, Campus]:
    s = db.scalar(select(CampusSection).where(CampusSection.code == clean_code(raw_code)))
    if not s or not s.code_active:
        raise HTTPException(404, 'This code is not valid. Check it with your institution.')
    if s.code_expires_at is not None and s.code_expires_at < time.time():
        raise HTTPException(410, 'This code has expired. Ask your institution for a new one.')
    c = db.get(Campus, s.campus_id)
    active(c)
    return s, c


@router.post('/join/preview')
def join_preview(body: CodeIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s, c = open_section(db, body.code)
    m = membership(db, c.id, user.id)
    already = 'staff' if role_in(db, c, user) else m.status if m else None   # staff cannot join their own institution
    return dict(institution=c.name, kind=c.kind, klass=s.klass, group=s.group, section=s.section, label=label(s),
                already=already)


@router.post('/join')
def join(body: JoinIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s, c = open_section(db, body.code)
    if role_in(db, c, user):
        raise HTTPException(403, 'Staff accounts cannot join their own institution as a student')
    m = membership(db, c.id, user.id)
    if m and m.status in ('pending', 'active'):
        raise HTTPException(409, 'You already have a request or enrollment at this institution')
    if m is None:
        m = Enrollment(campus_id=c.id, user_id=user.id)
        db.add(m)
    # The section always comes from the code; the student cannot type or change it.
    m.section_id, m.classroom, m.roll = s.id, label(s), body.roll.strip()
    m.status, m.requested_at, m.decided_at, m.decision_note = 'pending', time.time(), None, ''
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'You already have a request at this institution')
    return {'id': c.id, 'status': 'pending', 'institution': c.name, 'label': label(s)}


@router.delete('/{campus_id}/my-request')
def cancel_request(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    m = membership(db, campus_id, user.id)
    if not m or m.status == 'active':
        raise HTTPException(409, 'No pending request to cancel')
    db.delete(m)
    db.commit()
    return {'cancelled': True}


# ---------------------------------------------------------------- students (approval, roll, transfer)

@router.get('/{campus_id}/students')
def students(campus_id: int, status: str | None = None, section_id: int | None = None,
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    secs = {s.id: s for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == c.id))}
    q = select(Enrollment, User).join(User, User.id == Enrollment.user_id).where(Enrollment.campus_id == c.id)
    if status:
        q = q.where(Enrollment.status == status)
    if section_id:
        q = q.where(Enrollment.section_id == section_id)
    out = []
    for m, u in db.execute(q.order_by(Enrollment.requested_at.desc())):
        if allowed is not None and (m.section_id not in allowed or m.status != 'active'):
            continue
        s = secs.get(m.section_id)
        dup = bool(m.roll) and m.status == 'pending' and db.scalar(select(Enrollment.id).where(
            Enrollment.section_id == m.section_id, Enrollment.roll == m.roll, Enrollment.status == 'active', Enrollment.id != m.id)) is not None
        out.append(dict(enrollment_id=m.id, user_id=u.id, name=u.name, phone=masked(u.phone), roll=m.roll, status=m.status,
                        section_id=m.section_id, classroom=label(s) if s else m.classroom, requested_at=m.requested_at,
                        roll_taken=dup))
    return out


def enrollment_for(db, c, enrollment_id) -> Enrollment:
    m = db.get(Enrollment, enrollment_id)
    if not m or m.campus_id != c.id:
        raise HTTPException(404, 'Enrollment not found')
    return m


def roll_free(db, m, section_id, roll):
    if roll and db.scalar(select(Enrollment.id).where(Enrollment.section_id == section_id, Enrollment.roll == roll,
                                                       Enrollment.status == 'active', Enrollment.id != m.id)):
        raise HTTPException(409, 'Another active student in this section already has this roll')


@router.post('/{campus_id}/students/{enrollment_id}/decision')
def decide(campus_id: int, enrollment_id: int, body: Decision, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, _ = staff_campus(db, campus_id, user, admin=True)
    m = enrollment_for(db, c, enrollment_id)
    if m.status != 'pending':
        raise HTTPException(409, 'This request was already decided')
    if body.action == 'approve':
        roll_free(db, m, m.section_id, m.roll)
        m.status = 'active'
    else:
        m.status = 'rejected'
    m.decided_at, m.decision_note = time.time(), body.note.strip()
    db.commit()
    return {'status': m.status}


@router.patch('/{campus_id}/students/{enrollment_id}')
def change_student(campus_id: int, enrollment_id: int, body: StudentChange, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, _ = staff_campus(db, campus_id, user, admin=True)
    m = enrollment_for(db, c, enrollment_id)
    section_id = m.section_id
    if body.section_id is not None:
        section_id = section_for(db, c, body.section_id).id
    roll = body.roll.strip() if body.roll is not None else m.roll
    if m.status == 'active':
        roll_free(db, m, section_id, roll)
    m.section_id, m.roll = section_id, roll
    m.classroom = label(db.get(CampusSection, section_id)) if section_id else m.classroom
    db.commit()
    return {'section_id': m.section_id, 'roll': m.roll, 'classroom': m.classroom}


# ---------------------------------------------------------------- exams

@router.get('/{campus_id}/exams')
def exams(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = get_campus(db, campus_id)
    secs = {s.id: s for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == c.id))}
    rows = list(db.scalars(select(CampusExam).where(CampusExam.campus_id == c.id).order_by(CampusExam.opens_at.desc())))
    role = role_in(db, c, user)
    if role:
        allowed = allowed_sections(db, c, user, role)
        out = []
        for e in rows:
            if allowed is not None and e.section_id not in allowed:
                continue
            item = public_exam(e, secs.get(e.section_id))
            item['offline_mcq'] = bool(e.section_id) and all(q.get('kind') != 'cq' for q in e.questions)
            item['submitted'] = db.scalar(select(func.count()).select_from(CampusSitting).where(
                CampusSitting.exam_id == e.id, CampusSitting.submitted_at.is_not(None)))
            out.append(item)
        return out
    _, m = student_campus(db, campus_id, user)
    out = []
    for e in rows:
        if not exam_visible_to(e, m):
            continue
        item = public_exam(e, secs.get(e.section_id))
        s = db.scalar(select(CampusSitting).where(CampusSitting.exam_id == e.id, CampusSitting.user_id == user.id))
        if s and s.submitted_at is None and time.time() >= s.deadline:
            finish(s, e)
            db.commit()
        item['sitting_id'] = s.id if s else None
        item['submitted'] = bool(s and s.submitted_at)
        item['score'] = sum(r['outcome'] == 'correct' for r in s.result) if s and s.submitted_at else None
        item['explain_ready'] = released(e, s)
        out.append(item)
    return out


@router.post('/{campus_id}/exams', status_code=201)
def publish(campus_id: int, body: ExamIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    active(c)
    if body.paper:
        if not body.section_id or body.closes_at > time.time() or any(q.kind == 'cq' for q in body.questions):
            raise HTTPException(422, 'শেষ হওয়া সেকশনভিত্তিক MCQ পরীক্ষার সময় দিন।')
    elif body.closes_at <= time.time():
        raise HTTPException(422, 'Exam already closed')
    section = None
    if body.section_id is not None:
        section = section_for(db, c, body.section_id)
        check_section(allowed_sections(db, c, user, role), section.id)
    elif role != 'admin':
        raise HTTPException(403, 'Choose one of your sections')
    data = body.model_dump(exclude={'paper'})
    data['classroom'] = label(section) if section else body.classroom.strip()
    e = CampusExam(campus_id=c.id, **data)
    db.add(e)
    db.commit()
    return public_exam(e, section)


@router.post('/{campus_id}/exams/{exam_id}/offline/{student_id}', status_code=201)
def offline_answers(campus_id: int, exam_id: int, student_id: int, body: Answers,
                    user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    e = db.get(CampusExam, exam_id)
    if not e or e.campus_id != c.id or not e.section_id:
        raise HTTPException(404, 'Section exam not found')
    check_section(allowed_sections(db, c, user, role), e.section_id)
    m = membership(db, campus_id, student_id)
    if not m or m.status != 'active' or not exam_visible_to(e, m):
        raise HTTPException(404, 'Student not enrolled in this section')
    if phase(e) != 'completed' or any(q.get('kind') == 'cq' for q in e.questions):
        raise HTTPException(422, 'Only closed MCQ exams accept paper answers')
    if not body.answers or any(key not in {str(i) for i in range(len(e.questions))}
                               or not 0 <= value < len(e.questions[int(key)]['options'])
                               for key, value in body.answers.items()):
        raise HTTPException(422, 'Check the answer numbers and options')
    sitting = CampusSitting(exam_id=e.id, user_id=student_id, deadline=e.closes_at, answers=body.answers)
    finish(sitting, e)
    db.add(sitting)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'এই শিক্ষার্থীর উত্তর আগে থেকেই আছে।')
    return dict(id=sitting.id, score=sum(r['outcome'] == 'correct' for r in sitting.result))


@router.get('/{campus_id}/exams/{exam_id}/results')
def exam_results(campus_id: int, exam_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    e = db.get(CampusExam, exam_id)
    if not e or e.campus_id != c.id:
        raise HTTPException(404, 'Exam not found')
    if role != 'admin':
        check_section(allowed_sections(db, c, user, role), e.section_id)
    rows = []
    for s, u in db.execute(select(CampusSitting, User).join(User, User.id == CampusSitting.user_id).where(CampusSitting.exam_id == e.id)):
        if s.submitted_at is None and time.time() >= s.deadline:
            finish(s, e)
        m = membership(db, c.id, u.id)
        rows.append(dict(user_id=u.id, name=u.name, roll=m.roll if m else '', submitted=s.submitted_at is not None,
                         score=sum(r['outcome'] == 'correct' for r in s.result) if s.submitted_at else None,
                         unanswered=sum(r['outcome'] == 'unanswered' for r in s.result) if s.submitted_at else None))
    db.commit()
    return dict(exam=public_exam(e, db.get(CampusSection, e.section_id) if e.section_id else None), total=len(e.questions), rows=rows)


@router.post('/exams/{exam_id}/start')
def start(exam_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    e, c = exam_for_student(db, exam_id, user)
    s = db.scalar(select(CampusSitting).where(CampusSitting.exam_id == e.id, CampusSitting.user_id == user.id))
    if s is None:
        active(c)
        if not e.opens_at <= time.time() < e.closes_at:
            raise HTTPException(409, 'Exam is not open')
        s = CampusSitting(exam_id=e.id, user_id=user.id, deadline=min(e.closes_at, time.time() + 60 * e.duration_minutes))
        db.add(s)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            s = db.scalar(select(CampusSitting).where(CampusSitting.exam_id == e.id, CampusSitting.user_id == user.id))
    if s.submitted_at is None and time.time() >= s.deadline:
        finish(s, e)
        db.commit()
    return dict(sitting_id=s.id, deadline=s.deadline, server_time=time.time(), submitted=s.submitted_at is not None,
                answers=s.answers, result=s.result,
                questions=[student_question(q) for q in e.questions])


def student_question(q) -> dict:
    """What a student sees while sitting the exam: never the answer, the rubric or the model answer."""
    out = {k: q.get(k, '') for k in ('text', 'subject', 'topic', 'question_type')}
    out['kind'] = q.get('kind', 'mcq')
    out['marks'] = q.get('marks', 1)
    if out['kind'] == 'cq':
        out['options'] = []
        out['parts'] = [{k: p.get(k) for k in ('label', 'text', 'marks')} for p in q.get('parts', [])]
    else:
        out['options'] = q['options']
    return out


def sitting_for(db, sid, user):
    s = db.get(CampusSitting, sid)
    if not s or s.user_id != user.id:
        raise HTTPException(404, 'Exam sitting not found')
    return s, db.get(CampusExam, s.exam_id)


@router.put('/sittings/{sid}/answers')
def save(sid: int, body: Answers, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s, e = sitting_for(db, sid, user)
    if s.submitted_at is not None:
        raise HTTPException(409, 'Already submitted')
    if time.time() >= s.deadline:
        finish(s, e)
        db.commit()
        help_alerts.safe_on_new_answers(db, e.campus_id, user.id, 'exam', s.id)
        raise HTTPException(409, 'Time expired; saved answers submitted')
    for k, v in body.answers.items():
        if not k.isdigit() or str(int(k)) != k or int(k) >= len(e.questions) or v < 0 or v >= len(e.questions[int(k)].get('options', [])):
            raise HTTPException(422, 'Invalid answer index')
    s.answers = body.answers
    db.commit()
    return {'saved': True}


@router.post('/sittings/{sid}/submit')
def submit(sid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s, e = sitting_for(db, sid, user)
    if s.submitted_at is None:
        finish(s, e)
        db.commit()
        # স্মার্ট সতর্কতা: tell the subject teacher at once if these answers show a student who needs help
        help_alerts.safe_on_new_answers(db, e.campus_id, user.id, 'exam', s.id)
    return {'result': s.result, 'score': sum(r['outcome'] == 'correct' for r in s.result), 'total': len(s.result)}


# ---------------------------------------------------------------- learning reports

@router.get('/{campus_id}/difficult-questions')
def difficult_questions(campus_id: int, section_id: int | None = None,
                        user: User = Depends(current_user), db: Session = Depends(get_db)):
    campus, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, campus, user, role)
    if section_id is not None:
        section_for(db, campus, section_id)
        check_section(allowed, section_id)
        allowed = {section_id}
    query = select(CampusSitting, CampusExam, User).join(
        CampusExam, CampusExam.id == CampusSitting.exam_id
    ).join(User, User.id == CampusSitting.user_id).where(CampusExam.campus_id == campus_id)
    questions = {}
    for sitting, exam, student in db.execute(query):
        if allowed is not None and exam.section_id not in allowed:
            continue
        if sitting.submitted_at is None:
            continue
        for result in sitting.result:
            if result['outcome'] not in ('correct', 'incorrect', 'unanswered'):
                continue   # a CQ still waiting for marks, or with partial marks (see the academic reports)
            index = result['question']
            question = exam.questions[index]
            row = questions.setdefault((exam.id, index), dict(
                exam_id=exam.id, exam=exam.title, classroom=exam.classroom, index=index, question=question['text'],
                topic=question['topic'], question_type=question['question_type'],
                correct=0, incorrect=0, unanswered=0, learners=[]))
            row[result['outcome']] += 1
            if result['outcome'] != 'correct':
                chosen = sitting.answers.get(str(index))
                row['learners'].append(dict(name=student.name, outcome=result['outcome'],
                    answer=question['options'][chosen] if chosen is not None and question.get('options') else None))
    rows = []
    for row in questions.values():
        row['responses'] = row['correct'] + row['incorrect'] + row['unanswered']
        row['support_rate'] = round(100 * (row['incorrect'] + row['unanswered']) / row['responses'])
        if row['learners']:
            rows.append(row)
    return sorted(rows, key=lambda row: (-row['support_rate'], -row['responses'], row['exam_id'], row['index']))

@router.get('/{campus_id}/report')
def report(campus_id: int, section_id: int | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    if section_id is not None:
        check_section(allowed, section_id)
        allowed = {section_id}
    return evidence(db, c.id, sections=allowed)


@router.get('/{campus_id}/my-report')
def my_report(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    data = evidence(db, campus_id, user.id)
    # Wrong and unanswered questions, so the student can open "explain it" next to each one.
    items = []
    for s, e in db.execute(select(CampusSitting, CampusExam).join(CampusExam, CampusExam.id == CampusSitting.exam_id)
                           .where(CampusExam.campus_id == campus_id, CampusSitting.user_id == user.id, CampusSitting.submitted_at.is_not(None))):
        for r in s.result:
            if r['outcome'] in ('incorrect', 'unanswered') and e.questions[r['question']].get('kind') != 'cq':
                items.append(dict(sitting_id=s.id, exam=e.title, index=r['question'], text=e.questions[r['question']]['text'],
                                  topic=r['topic'], question_type=r['question_type'], outcome=r['outcome'],
                                  explain_ready=released(e, s)))
    data['mistakes'] = items
    return data


def evidence(db, campus_id, student_id=None, sections=None):
    query = select(CampusSitting, CampusExam, User).join(CampusExam, CampusExam.id == CampusSitting.exam_id) \
        .join(User, User.id == CampusSitting.user_id).where(CampusExam.campus_id == campus_id)
    if student_id is not None:
        query = query.where(CampusSitting.user_id == student_id)
    members = {m.user_id: m for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == campus_id))}
    groups = {}
    for s, e, u in db.execute(query).all():
        m = members.get(u.id)
        if sections is not None and (m is None or m.section_id not in sections or e.section_id not in sections):
            continue
        if s.submitted_at is None and time.time() >= s.deadline:
            finish(s, e)
        if s.submitted_at is None:
            continue
        for r in s.result:
            if r['outcome'] not in ('correct', 'incorrect', 'unanswered'):
                continue   # CQ marks (pending or partial) are counted by the academic reports
            key = (u.id, r['subject'], r['topic'], r['question_type'])
            g = groups.setdefault(key, dict(user_id=u.id, name=u.name, roll=m.roll if m else '', section_id=m.section_id if m else None,
                                            classroom=m.classroom if m else e.classroom, subject=r['subject'], topic=r['topic'],
                                            question_type=r['question_type'], correct=0, incorrect=0, unanswered=0))
            g[r['outcome']] += 1
    db.commit()
    interventions = list(db.scalars(select(Intervention).where(Intervention.campus_id == campus_id)))
    for g in groups.values():
        total = g['correct'] + g['incorrect'] + g['unanswered']
        g['evidence_count'] = total
        g['accuracy'] = round(g['correct'] / total * 100)
        g['signal'] = 'needs_support' if total >= 3 and g['accuracy'] < 60 else 'early_signal' if g['accuracy'] < 60 else 'on_track'
        found = next((i for i in interventions if (i.user_id, i.topic, i.question_type) == (g['user_id'], g['topic'], g['question_type'])), None)
        g['support'] = dict(status=found.status if found else 'open', scheduled_at=found.scheduled_at if found else None,
                            student_message=found.student_message if found else '')
        if student_id is None:
            g['support']['note'] = found.note if found else ''   # private teacher note: staff only
    return {'students': list(groups.values()),
            'note': 'Unanswered questions are separate evidence; fewer than 3 questions is an early signal, not a diagnosis.'}


# ---------------------------------------------------------------- consultations

@router.put('/{campus_id}/support')
def support(campus_id: int, body: SupportIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    m = membership(db, c.id, body.user_id)
    if not m or m.status != 'active':
        raise HTTPException(404, 'Student is not enrolled here')
    check_section(allowed_sections(db, c, user, role), m.section_id)
    if body.status == 'scheduled' and body.scheduled_at is None:
        raise HTTPException(422, 'Choose a date and time for the consultation')
    row = db.scalar(select(Intervention).where(Intervention.campus_id == c.id, Intervention.user_id == body.user_id,
                                               Intervention.topic == body.topic, Intervention.question_type == body.question_type))
    data = body.model_dump()
    if row:
        for k, v in data.items():
            setattr(row, k, v)
    else:
        db.add(Intervention(campus_id=c.id, **data))
    db.commit()
    return {'saved': True}


@router.get('/{campus_id}/consultations')
def consultations(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    out = []
    for i, u in db.execute(select(Intervention, User).join(User, User.id == Intervention.user_id).where(Intervention.campus_id == c.id)):
        m = membership(db, c.id, u.id)
        if allowed is not None and (not m or m.section_id not in allowed):
            continue
        out.append(dict(user_id=u.id, name=u.name, roll=m.roll if m else '', classroom=m.classroom if m else '', topic=i.topic,
                        question_type=i.question_type, status=i.status, scheduled_at=i.scheduled_at, note=i.note,
                        student_message=i.student_message))
    return sorted(out, key=lambda r: (r['status'] == 'resolved', r['scheduled_at'] or 9e12))


@router.get('/{campus_id}/my-support')
def my_support(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    return [dict(topic=i.topic, question_type=i.question_type, status=i.status, scheduled_at=i.scheduled_at,
                 message=i.student_message)
            for i in db.scalars(select(Intervention).where(Intervention.campus_id == campus_id, Intervention.user_id == user.id))
            if i.status != 'open' or i.student_message]


# ---------------------------------------------------------------- "explain it" with free credits

@router.get('/sittings/{sid}/recovery')
def recovery(sid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s, e = sitting_for(db, sid, user)
    if s.submitted_at is None:
        raise HTTPException(409, 'Submit the exam first')
    if not released(e, s):
        raise HTTPException(409, 'Solutions release after the exam window closes')
    opened = set(db.scalars(select(RecoveryCredit.question_index).where(RecoveryCredit.user_id == user.id, RecoveryCredit.sitting_id == sid)))
    help_ = credits(db, user)
    items = []
    for index, question in enumerate(e.questions):
        if s.result[index]['outcome'] == 'correct' or question.get('kind') == 'cq':
            continue   # CQs are reviewed in the result dashboard with their model answer and rubric
        item = dict(index=index, question=question['text'], topic=question['topic'], outcome=s.result[index]['outcome'],
                    question_type=question['question_type'], unlocked=help_['paid'] or index in opened)
        if item['unlocked']:
            item.update(answer=question['options'][question['correct']], concept=question.get('concept', ''),
                        steps=[x.strip() for x in question.get('solution', '').splitlines() if x.strip()],
                        video_id=question.get('video_id'), video_start=question.get('video_start', 0),
                        simulation_id=question.get('simulation_id'), video_match='No reviewed video for this type yet')
        items.append(item)
    return dict(items=items, remaining=help_['remaining'], free_total=help_['free_total'], paid=help_['paid'], reset=help_['reset'])


@router.post('/sittings/{sid}/recovery/{index}')
def unlock(sid: int, index: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    for _ in range(4):
        catalog = recovery(sid, user, db)
        item = next((q for q in catalog['items'] if q['index'] == index), None)
        if item is None:
            raise HTTPException(404, 'Recovery question not found')
        if item['unlocked']:
            return item | {'remaining': catalog['remaining']}   # re-opening never spends a credit
        if not catalog['remaining']:
            raise HTTPException(402, f"{settings.free_help_credits} free questions used. Personal learning subscription required.")
        ever = db.scalar(select(func.count()).select_from(RecoveryCredit).where(RecoveryCredit.user_id == user.id))
        db.add(RecoveryCredit(user_id=user.id, sitting_id=sid, question_index=index, slot=ever + 1, created_at=time.time()))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
    raise HTTPException(409, 'Please reopen the question')


# ---------------------------------------------------------------- attendance

@router.get('/{campus_id}/attendance/{day}')
def roster(campus_id: int, day: date, section_id: int | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    if section_id is not None:
        check_section(allowed, section_id)
        allowed = {section_id}
    return attendance_rows(db, campus_id, day, sections=allowed)


@router.get('/{campus_id}/my-attendance/{day}')
def my_attendance(campus_id: int, day: date, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    return attendance_rows(db, campus_id, day, user.id)


@router.get('/{campus_id}/my-attendance')
def my_attendance_summary(campus_id: int, days: int = Query(30, ge=1, le=366), user: User = Depends(current_user), db: Session = Depends(get_db)):
    _, m = student_campus(db, campus_id, user)
    since = (bd_today() - timedelta(days=days - 1)).isoformat()
    marks = list(db.scalars(select(Attendance).where(Attendance.enrollment_id == m.id, Attendance.day >= since).order_by(Attendance.day.desc())))
    tally = {k: sum(1 for a in marks if a.status == k) for k in ('present', 'absent', 'late', 'excused')}
    return dict(days=days, marked=len(marks), **tally, recent=[dict(day=a.day, status=a.status) for a in marks[:14]])


@router.get('/{campus_id}/attendance-report')
def attendance_report(campus_id: int, section_id: int | None = None, days: int = Query(30, ge=1, le=366),
                      user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    if section_id is not None:
        check_section(allowed, section_id)
        allowed = {section_id}
    since = (bd_today() - timedelta(days=days - 1)).isoformat()
    out = []
    for m, u in db.execute(select(Enrollment, User).join(User, User.id == Enrollment.user_id)
                           .where(Enrollment.campus_id == c.id, Enrollment.status == 'active')):
        if allowed is not None and m.section_id not in allowed:
            continue
        marks = list(db.scalars(select(Attendance.status).where(Attendance.enrollment_id == m.id, Attendance.day >= since)))
        row = dict(user_id=u.id, name=u.name, roll=m.roll, classroom=m.classroom, marked=len(marks),
                   **{k: marks.count(k) for k in ('present', 'absent', 'late', 'excused')})
        row['rate'] = round((row['present'] + row['late']) / len(marks) * 100) if marks else None
        out.append(row)
    return out


def attendance_rows(db, campus_id, day, student_id=None, sections=None):
    query = select(Enrollment, User).join(User, User.id == Enrollment.user_id) \
        .where(Enrollment.campus_id == campus_id, Enrollment.status == 'active')
    if student_id is not None:
        query = query.where(Enrollment.user_id == student_id)
    rows = []
    for member, student in db.execute(query):
        if sections is not None and member.section_id not in sections:
            continue
        mark = db.get(Attendance, (member.id, day.isoformat()))
        rows.append(dict(user_id=student.id, name=student.name, roll=member.roll, section_id=member.section_id,
                         classroom=member.classroom, status=mark.status if mark else None))
    return sorted(rows, key=lambda r: (r['classroom'], r['roll'].zfill(6)))


@router.put('/{campus_id}/attendance/{day}/{student_id}')
def mark_attendance(campus_id: int, day: date, student_id: int, body: AttendanceMark, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    active(c)
    member = membership(db, campus_id, student_id)
    if not member or member.status != 'active':
        raise HTTPException(404, 'Student not enrolled')
    check_section(allowed_sections(db, c, user, role), member.section_id)
    db.merge(Attendance(enrollment_id=member.id, day=day.isoformat(), status=body.status))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Attendance changed. Refresh the register.')
    return {'status': body.status}


# ---------------------------------------------------------------- settings: staff

@router.get('/{campus_id}/staff')
def staff(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, _ = staff_campus(db, campus_id, user, admin=True)
    rows = [dict(user_id=u.id, name=u.name, phone=masked(u.phone), role='admin' if u.id == c.owner_id else s.role, owner=u.id == c.owner_id)
            for s, u in db.execute(select(CampusStaff, User).join(User, User.id == CampusStaff.user_id).where(CampusStaff.campus_id == c.id))]
    if not any(r['owner'] for r in rows):
        o = db.get(User, c.owner_id)
        rows.insert(0, dict(user_id=o.id, name=o.name, phone=masked(o.phone), role='admin', owner=True))
    return dict(staff=rows, access_until=c.access_until, billing_connected=False, kind=c.kind, name=c.name)


@router.post('/{campus_id}/staff', status_code=201)
def staff_add(campus_id: int, body: StaffIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, _ = staff_campus(db, campus_id, user, admin=True)
    u = user_by_phone(db, body.phone)
    if membership(db, c.id, u.id):
        raise HTTPException(409, 'This account is enrolled here as a student')
    row = db.scalar(select(CampusStaff).where(CampusStaff.campus_id == c.id, CampusStaff.user_id == u.id))
    if row:
        row.role = body.role
    else:
        db.add(CampusStaff(campus_id=c.id, user_id=u.id, role=body.role))
    db.commit()
    return {'saved': True}


@router.delete('/{campus_id}/staff/{staff_id}')
def staff_remove(campus_id: int, staff_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, _ = staff_campus(db, campus_id, user, admin=True)
    if staff_id == c.owner_id:
        raise HTTPException(409, 'The institution owner cannot be removed')
    for row in db.scalars(select(CampusStaff).where(CampusStaff.campus_id == c.id, CampusStaff.user_id == staff_id)):
        db.delete(row)
    for row in db.scalars(select(SectionTeacher).join(CampusSection, CampusSection.id == SectionTeacher.section_id)
                          .where(CampusSection.campus_id == c.id, SectionTeacher.user_id == staff_id)):
        db.delete(row)
    db.commit()
    return {'removed': True}
