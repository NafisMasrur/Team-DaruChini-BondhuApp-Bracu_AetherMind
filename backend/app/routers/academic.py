"""Academic monitoring and teacher support for institutions.

    exam submitted -> automatic assessment (MCQ now, CQ after the teacher marks each subpart)
      -> topic-wise weakness (app/weakness.py) -> student result dashboard and institution dashboard
      -> "শিক্ষকের সাহায্য চাই" request -> routed to the right teacher (or the admin) -> teacher inbox
      -> reply / consultation / targeted practice -> reassessment -> measured improvement

Permissions are enforced here, never only in the page:
  * a student sees only their own results, requests (without private teacher notes) and consultations
  * a teacher sees only students in sections assigned to them, and only requests routed to them
  * an admin sees their own institution; nothing crosses institutions
"""
import re
import time
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import help_alerts, importance, topic_bank, weakness
from ..academic_models import (OfficeHour, Assignment, Consultation, ConsultationStudent, CqAnswer, HelpMessage, HelpRequest,
                               Notification, SharedPractice)
from ..auth import current_user
from ..campus_models import (Attendance, Campus, CampusExam, CampusSection, CampusSitting, CampusStaff, Enrollment,
                             SectionTeacher)
from ..db import get_db
from ..models import User
from .campus import (allowed_sections, check_section, get_campus, label, membership, released, role_in, staff_campus,
                     student_campus)

router = APIRouter(prefix='/campus', tags=['academic support'])
notes_router = APIRouter(prefix='/notifications', tags=['notifications'])

REQUEST_STATUSES = ('new', 'viewed', 'in_progress', 'consultation_scheduled', 'awaiting_student', 'resolved', 'reassessment_required')
OPEN_STATUSES = tuple(s for s in REQUEST_STATUSES if s != 'resolved')
REASONS = ('concept', 'question', 'calculation', 'another_explanation', 'diagram', 'consultation', 'shy', 'other')
WANTS = ('written', 'individual', 'group', 'practice')
SUBJECT_KEYS = {
    'math': ('math', 'গণিত', 'সাধারণ গণিত', 'mathematics', 'general math'),
    'higher_math': ('higher_math', 'উচ্চতর গণিত', 'higher math'),
    'physics': ('physics', 'পদার্থবিজ্ঞান', 'পদার্থ'),
    'chemistry': ('chemistry', 'রসায়ন'),
    'biology': ('biology', 'জীববিজ্ঞান'),
}


def subject_key(raw: str) -> str:
    r = (raw or '').strip().lower()
    for key, names in SUBJECT_KEYS.items():
        if r in names:
            return key
    return r


# ---------------------------------------------------------------- helpers

def notify(db, user_id, campus_id, kind, title, body='', ref_type='', ref_id=None):
    db.add(Notification(user_id=user_id, campus_id=campus_id, kind=kind, title=title[:200], body=body[:600],
                        ref_type=ref_type, ref_id=ref_id, created_at=time.time()))


def staff_role(db, c: Campus, user: User) -> str | None:
    return role_in(db, c, user)


def can_see_student(db, c, user, student_id) -> tuple[str, Enrollment]:
    """Staff access to one student: admin of this institution, or a teacher of the student's section."""
    role = role_in(db, c, user)
    if role is None:
        raise HTTPException(403, 'Institution access denied')
    m = membership(db, c.id, student_id)
    if not m or m.status != 'active':
        raise HTTPException(404, 'Student is not enrolled here')
    check_section(allowed_sections(db, c, user, role), m.section_id)
    return role, m


def route_teacher(db, c: Campus, section_id: int | None, subject: str) -> tuple[int, str]:
    """The teacher assigned to this section for this subject; a section teacher when no subject is given;
    otherwise the institution admin (owner), who can then reassign it."""
    rows = list(db.execute(select(SectionTeacher.user_id, SectionTeacher.subject).where(SectionTeacher.section_id == section_id)
                           .order_by(SectionTeacher.id))) if section_id else []
    key = subject_key(subject)
    if key:
        for uid, subj in rows:
            if subject_key(subj) == key:
                return uid, 'teacher'
    elif rows:
        return rows[0][0], 'teacher'
    return c.owner_id, 'admin'


def section_names(db, campus_id) -> dict:
    return {s.id: label(s) for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == campus_id))}


def bn_subject(key: str) -> str:
    return {'math': 'গণিত', 'higher_math': 'উচ্চতর গণিত', 'physics': 'পদার্থবিজ্ঞান', 'chemistry': 'রসায়ন'}.get(key, key)


def ts(x: float | None):
    return x


# ---------------------------------------------------------------- CQ answers and marks

class CqText(BaseModel):
    text: str = Field(default='', max_length=6000)


class SelfCheck(BaseModel):
    checks: list[int] = Field(default_factory=list, max_length=12)


class CqMarks(BaseModel):
    marks: float = Field(ge=0, le=10)
    feedback: str = Field(default='', max_length=1000)


def _cq_part(e: CampusExam, index: int, part: str) -> dict:
    if index < 0 or index >= len(e.questions) or e.questions[index].get('kind') != 'cq':
        raise HTTPException(404, 'CQ question not found')
    p = next((p for p in e.questions[index].get('parts', []) if p['label'] == part), None)
    if p is None:
        raise HTTPException(404, 'CQ part not found')
    return p


def _cq_row(db, sid, index, part) -> CqAnswer | None:
    return db.scalar(select(CqAnswer).where(CqAnswer.sitting_id == sid, CqAnswer.question_index == index, CqAnswer.part == part))


@router.put('/sittings/{sid}/cq/{index}/{part}')
def save_cq(sid: int, index: int, part: str, body: CqText, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = db.get(CampusSitting, sid)
    if not s or s.user_id != user.id:
        raise HTTPException(404, 'Exam sitting not found')
    e = db.get(CampusExam, s.exam_id)
    _cq_part(e, index, part)
    if s.submitted_at is not None:
        raise HTTPException(409, 'Already submitted')
    if time.time() >= s.deadline:
        raise HTTPException(409, 'Time expired; saved answers submitted')
    row = _cq_row(db, sid, index, part)
    if row is None:
        db.add(CqAnswer(sitting_id=sid, question_index=index, part=part, text=body.text))
    else:
        row.text = body.text
    db.commit()
    return {'saved': True}


@router.get('/sittings/{sid}/cq')
def my_cq(sid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    s = db.get(CampusSitting, sid)
    if not s or s.user_id != user.id:
        raise HTTPException(404, 'Exam sitting not found')
    return [dict(index=a.question_index, part=a.part, text=a.text) for a in db.scalars(select(CqAnswer).where(CqAnswer.sitting_id == sid))]


@router.put('/sittings/{sid}/cq/{index}/{part}/self-check')
def self_check(sid: int, index: int, part: str, body: SelfCheck, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Option B: the student ticks the rubric steps they really wrote and sees their own marks, step by step.
    Only after the answers are released; it never changes the teacher's marks or the reports."""
    s = db.get(CampusSitting, sid)
    if not s or s.user_id != user.id:
        raise HTTPException(404, 'Exam sitting not found')
    e = db.get(CampusExam, s.exam_id)
    p = _cq_part(e, index, part)
    if not released(e, s):
        raise HTTPException(409, 'Solutions release after the exam window closes')
    rubric = p.get('rubric', [])
    checks = sorted({c for c in body.checks if 0 <= c < len(rubric)})
    row = _cq_row(db, sid, index, part)
    if row is None:
        row = CqAnswer(sitting_id=sid, question_index=index, part=part, text='')
        db.add(row)
    row.self_checks = checks
    row.self_marks = min(float(p['marks']), sum(float(rubric[c]['marks']) for c in checks))
    db.commit()
    return {'self_marks': row.self_marks, 'max': p['marks'], 'checks': checks}


def _refresh_cq_outcome(db, s: CampusSitting, e: CampusExam, index: int):
    """When every written part of a CQ has teacher marks, its result row says correct / partial / incorrect."""
    q = e.questions[index]
    rows = {a.part: a for a in db.scalars(select(CqAnswer).where(CqAnswer.sitting_id == s.id, CqAnswer.question_index == index))}
    written = [p for p in q['parts'] if rows.get(p['label']) and rows[p['label']].text.strip()]
    if not written:
        outcome = 'unanswered'
    elif any(rows[p['label']].teacher_marks is None for p in written):
        outcome = 'pending'
    else:
        got = sum(rows[p['label']].teacher_marks for p in written)
        mx = sum(float(p['marks']) for p in q['parts'])
        outcome = 'correct' if got >= mx else 'partial' if got > 0 else 'incorrect'
    result = [dict(r) for r in s.result]
    for r in result:
        if r['question'] == index:
            r['outcome'] = outcome
    s.result = result


@router.get('/{campus_id}/cq-marking')
def cq_marking(campus_id: int, exam_id: int | None = None, show: Literal['pending', 'all'] = 'pending',
               user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    names = section_names(db, c.id)
    q = select(CampusSitting, CampusExam, User).join(CampusExam, CampusExam.id == CampusSitting.exam_id) \
        .join(User, User.id == CampusSitting.user_id).where(CampusExam.campus_id == c.id, CampusSitting.submitted_at.is_not(None))
    if exam_id:
        q = q.where(CampusExam.id == exam_id)
    out = []
    for s, e, u in db.execute(q):
        if allowed is not None and e.section_id not in allowed:
            continue
        cqs = [(i, qq) for i, qq in enumerate(e.questions) if qq.get('kind') == 'cq']
        if not cqs:
            continue
        m = membership(db, c.id, u.id)
        answers = {(a.question_index, a.part): a for a in db.scalars(select(CqAnswer).where(CqAnswer.sitting_id == s.id))}
        for i, qq in cqs:
            parts = []
            for p in qq['parts']:
                a = answers.get((i, p['label']))
                parts.append(dict(label=p['label'], text=p['text'], marks=p['marks'], rubric=p.get('rubric', []), model_answer=p.get('answer', ''),
                                  answer=a.text if a else '', teacher_marks=a.teacher_marks if a else None,
                                  self_marks=a.self_marks if a else None, feedback=a.feedback if a else ''))
            pending = any(x['answer'].strip() and x['teacher_marks'] is None for x in parts)
            if show == 'pending' and not pending:
                continue
            out.append(dict(sitting_id=s.id, exam_id=e.id, exam=e.title, index=i, question=qq['text'], topic=qq['topic'],
                            subject=qq['subject'], student_id=u.id, name=u.name, roll=m.roll if m else '',
                            classroom=names.get(e.section_id, e.classroom), pending=pending, parts=parts))
    return sorted(out, key=lambda r: (not r['pending'], r['exam_id'], r['roll'].zfill(6)))


@router.put('/{campus_id}/sittings/{sid}/cq/{index}/{part}/marks')
def mark_cq(campus_id: int, sid: int, index: int, part: str, body: CqMarks, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    s = db.get(CampusSitting, sid)
    e = db.get(CampusExam, s.exam_id) if s else None
    if not s or not e or e.campus_id != c.id or s.submitted_at is None:
        raise HTTPException(404, 'Exam sitting not found')
    check_section(allowed_sections(db, c, user, role), e.section_id)
    p = _cq_part(e, index, part)
    if body.marks > float(p['marks']):
        raise HTTPException(422, f"Marks cannot be more than {p['marks']}")
    row = _cq_row(db, sid, index, part)
    if row is None:
        row = CqAnswer(sitting_id=sid, question_index=index, part=part, text='')
        db.add(row)
    row.teacher_marks = body.marks
    row.feedback = body.feedback.strip()
    row.teacher_id = user.id
    row.marked_at = time.time()
    db.flush()
    _refresh_cq_outcome(db, s, e, index)
    db.commit()
    return {'saved': True, 'outcome': next(r['outcome'] for r in s.result if r['question'] == index)}


# ---------------------------------------------------------------- student result dashboard

def _similar(e_questions_by_topic: dict, topic: str, exclude_text: str, limit=3) -> list[dict]:
    out = []
    for q in topic_bank.BANK.get(topic, []) + e_questions_by_topic.get(topic, []):
        if q['text'] != exclude_text and q.get('kind', 'mcq') == 'mcq' and all(o['text'] != q['text'] for o in out):
            out.append(dict(text=q['text'], options=q.get('options', []), subtopic=q.get('subtopic', '')))
        if len(out) >= limit:
            break
    return out


@router.get('/sittings/{sid}/dashboard')
def result_dashboard(sid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Everything a student sees after an exam: totals, subject / chapter / topic breakdowns, each question with
    their answer, and (once released) the correct answer, solution, book reference, video and simulation."""
    s = db.get(CampusSitting, sid)
    if not s or s.user_id != user.id:
        raise HTTPException(404, 'Exam sitting not found')
    e = db.get(CampusExam, s.exam_id)
    student_campus(db, e.campus_id, user)
    if s.submitted_at is None:
        raise HTTPException(409, 'Submit the exam first')
    open_ = released(e, s)
    items = weakness.collect(db, e.campus_id, student_ids={user.id}, exam_id=e.id)
    cq = {(a.question_index, a.part): a for a in db.scalars(select(CqAnswer).where(CqAnswer.sitting_id == s.id))}
    by_topic = {}
    for ex in db.scalars(select(CampusExam).where(CampusExam.campus_id == e.campus_id)):
        for q in ex.questions:
            by_topic.setdefault(q.get('topic'), []).append(q)
    questions = []
    for i, q in enumerate(e.questions):
        row = dict(index=i, kind=q.get('kind', 'mcq'), text=q['text'], subject=q['subject'], chapter=q.get('chapter') or q['topic'],
                   chapter_no=q.get('chapter_no'), topic=q['topic'], subtopic=q.get('subtopic', ''), question_type=q['question_type'],
                   difficulty=q.get('difficulty', ''), marks=q.get('marks', 1), book_ref=q.get('book_ref', ''),
                   simulation_id=q.get('simulation_id'), video_id=q.get('video_id') or None, video_start=q.get('video_start', 0))
        mine = [x for x in items if x['index'] == i]
        if row['kind'] == 'cq':
            parts = []
            for p in q['parts']:
                a = cq.get((i, p['label']))
                x = next((x for x in mine if x['part'] == p['label']), None)
                part = dict(label=p['label'], text=p['text'], marks=p['marks'], level=p.get('level', ''), answer=a.text if a else '',
                            outcome=x['outcome'] if x else 'unanswered', teacher_marks=a.teacher_marks if a else None,
                            feedback=a.feedback if a else '', self_marks=a.self_marks if a else None,
                            self_checks=a.self_checks if a else [])
                if open_:
                    part.update(rubric=p.get('rubric', []), model_answer=p.get('answer', ''))
                parts.append(part)
            row['parts'] = parts
            row['outcome'] = ('pending' if any(p['outcome'] == 'pending' for p in parts) else
                              'unanswered' if all(p['outcome'] == 'unanswered' for p in parts) else
                              'correct' if all(p['outcome'] == 'correct' for p in parts) else
                              'incorrect' if all(p['outcome'] in ('incorrect', 'unanswered') for p in parts) else 'partial')
            row['got'] = sum(p['teacher_marks'] or 0 for p in parts)
            row['marks'] = sum(float(p['marks']) for p in q['parts'])
        else:
            x = mine[0] if mine else None
            chosen = (s.answers or {}).get(str(i))
            row.update(options=q['options'], your_answer=q['options'][chosen] if chosen is not None else None, your_index=chosen,
                       outcome=x['outcome'] if x else 'unanswered', got=x['marks'] if x else 0,
                       mistake=x['mistake'] if x else None)
            if open_:
                row.update(correct_index=q['correct'], correct_answer=q['options'][q['correct']], concept=q.get('concept', ''),
                           steps=[t.strip() for t in q.get('solution', '').splitlines() if t.strip()])
        if row['outcome'] != 'correct':
            row['similar'] = _similar(by_topic, q['topic'], q['text'])
        questions.append(row)
    total = weakness.summarize(items)

    def breakdown(*keys):
        out = []
        for k, xs in weakness.by(items, *keys).items():
            sm = weakness.summarize(xs)
            out.append(dict(zip(keys, k), **{x: sm[x] for x in ('mastery', 'marks', 'max_marks', 'correct', 'incorrect', 'partial',
                                                                 'unanswered', 'pending', 'evidence', 'status')}))
        return sorted(out, key=lambda r: r['mastery'] if r['mastery'] is not None else 101)

    # overall topic picture across all this student's exams in the institution (for recommendations)
    all_items = weakness.collect(db, e.campus_id, student_ids={user.id})
    overall = weakness.student_topics(all_items)
    recommend = [dict(topic=t['topic'], subject=t['subject'], chapter=t['chapter'], mastery=t['mastery'], evidence=t['evidence'],
                      status=t['status']) for t in overall if t['status'] in ('intervention', 'practice')][:5]
    requests = [r.id for r in db.scalars(select(HelpRequest).where(HelpRequest.sitting_id == s.id, HelpRequest.student_id == user.id))]
    return dict(sitting_id=s.id, exam=dict(id=e.id, title=e.title, campus_id=e.campus_id, closes_at=e.closes_at),
                released=open_, submitted_at=s.submitted_at, total=dict(marks=total['marks'], max_marks=total['max_marks'],
                mastery=total['mastery'], correct=total['correct'], incorrect=total['incorrect'], partial=total['partial'],
                unanswered=total['unanswered'], pending=total['pending']),
                subjects=breakdown('subject'), chapters=breakdown('subject', 'chapter'), topics=breakdown('subject', 'chapter', 'topic'),
                questions=questions, recommend=recommend, requests=requests)


@router.get('/{campus_id}/my-history')
def my_history(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Every submitted institution exam, for "request help later" from exam history, with each exam's score."""
    _, m = student_campus(db, campus_id, user)
    items = weakness.collect(db, campus_id, student_ids={user.id})
    out = []
    for s, e in db.execute(select(CampusSitting, CampusExam).join(CampusExam, CampusExam.id == CampusSitting.exam_id)
                           .where(CampusExam.campus_id == campus_id, CampusSitting.user_id == user.id, CampusSitting.submitted_at.is_not(None))
                           .order_by(CampusSitting.submitted_at.desc())):
        sm = weakness.summarize([x for x in items if x.get('sitting_id') == s.id])
        out.append(dict(sitting_id=s.id, exam_id=e.id, title=e.title, submitted_at=s.submitted_at, mastery=sm['mastery'],
                        marks=sm['marks'], max_marks=sm['max_marks'], pending=sm['pending'], released=released(e, s),
                        subjects=sorted({q['subject'] for q in e.questions})))
    return dict(exams=out, topics=weakness.student_topics(items))


# ---------------------------------------------------------------- "শিক্ষকের সাহায্য চাই"

class HourIn(BaseModel):
    starts_at: int


def busy(db, teacher_id, start, seconds=1800):
    return db.scalar(select(Consultation.id).where(
        Consultation.teacher_id == teacher_id, Consultation.status == 'scheduled',
        Consultation.starts_at < start + seconds,
        Consultation.starts_at + Consultation.duration_minutes * 60 > start))


@router.post('/{campus_id}/hours', status_code=201)
def publish_hour(campus_id: int, body: HourIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    staff_campus(db, campus_id, user)
    if not db.scalar(select(SectionTeacher.id).join(CampusSection, CampusSection.id == SectionTeacher.section_id)
                     .where(CampusSection.campus_id == campus_id, SectionTeacher.user_id == user.id)):
        raise HTTPException(403, 'সময় প্রকাশের আগে সেকশনে শিক্ষক হিসেবে যুক্ত হোন।')
    start = body.starts_at
    if not time.time() < start < time.time() + 90 * 86400 or start % 1800:
        raise HTTPException(422, 'পরবর্তী ৯০ দিনের মধ্যে ঘণ্টা বা আধঘণ্টার শুরু বাছুন।')
    if busy(db, user.id, start) or db.scalar(select(OfficeHour.id).where(
            OfficeHour.teacher_id == user.id, OfficeHour.starts_at == start)):
        raise HTTPException(409, 'এই সময়টি আগেই ব্যবহার করা হয়েছে।')
    h = OfficeHour(campus_id=campus_id, teacher_id=user.id, starts_at=start)
    from sqlalchemy.exc import IntegrityError
    db.add(h)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'এই সময়টি আগেই ব্যবহার করা হয়েছে।')
    return {'id': h.id}


@router.get('/{campus_id}/hours')
def hours(campus_id: int, mine: bool = False, user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = select(OfficeHour, User.name).join(User, User.id == OfficeHour.teacher_id).where(
        OfficeHour.campus_id == campus_id, OfficeHour.starts_at > time.time())
    if mine:
        staff_campus(db, campus_id, user)
        q = q.where(OfficeHour.teacher_id == user.id)
    else:
        _, m = student_campus(db, campus_id, user)
        q = q.where(OfficeHour.request_id.is_(None), OfficeHour.teacher_id.in_(
            select(SectionTeacher.user_id).where(SectionTeacher.section_id == m.section_id)))
    subjects = {}
    if not mine:
        for uid, sub in db.execute(select(SectionTeacher.user_id, SectionTeacher.subject).where(
                SectionTeacher.section_id == m.section_id)):
            subjects.setdefault(uid, []).append(subject_key(sub))
    return [dict(id=h.id, teacher=name, starts_at=h.starts_at, requested=bool(h.request_id),
                 subjects=subjects.get(h.teacher_id, []))
            for h, name in db.execute(q.order_by(OfficeHour.starts_at))
            if mine or not busy(db, h.teacher_id, h.starts_at)]


@router.post('/{campus_id}/hours/{hid}/withdraw')
def withdraw_hour(campus_id: int, hid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    staff_campus(db, campus_id, user)
    if not db.query(OfficeHour).filter_by(id=hid, teacher_id=user.id, campus_id=campus_id, request_id=None).delete():
        raise HTTPException(409, 'শুধু নিজের খালি সময় সরানো যায়।')
    db.commit()
    return {'ok': True}


class HelpIn(BaseModel):
    hour_id: int | None = None
    scope: Literal['exam', 'subject', 'chapter', 'topic', 'question', 'cq_part']
    sitting_id: int | None = None
    question_index: int | None = Field(default=None, ge=0, le=200)
    part: str = Field(default='', max_length=8)
    subject: str = Field(default='', max_length=40)
    chapter: str = Field(default='', max_length=120)
    topic: str = Field(default='', max_length=120)
    reasons: list[str] = Field(default_factory=list, max_length=8)
    wants: list[str] = Field(default_factory=list, max_length=4)
    note: str = Field(default='', max_length=2000)


@router.post('/{campus_id}/help-requests', status_code=201)
def create_request(campus_id: int, body: HelpIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, m = student_campus(db, campus_id, user)
    if not body.reasons and not body.note.strip():
        raise HTTPException(422, 'Choose a reason or write a note for your teacher')
    if any(r not in REASONS for r in body.reasons) or any(w not in WANTS for w in body.wants):
        raise HTTPException(422, 'Unknown reason or help type')
    subject, chapter, topic, exam_id = subject_key(body.subject), body.chapter.strip(), body.topic.strip(), None
    if body.sitting_id is not None:
        s = db.get(CampusSitting, body.sitting_id)
        if not s or s.user_id != user.id or s.submitted_at is None:
            raise HTTPException(404, 'Exam sitting not found')
        e = db.get(CampusExam, s.exam_id)
        if e.campus_id != c.id:
            raise HTTPException(404, 'Exam sitting not found')
        exam_id = e.id
        if body.scope in ('question', 'cq_part'):
            if body.question_index is None or body.question_index >= len(e.questions):
                raise HTTPException(422, 'Choose the question')
            q = e.questions[body.question_index]
            if body.scope == 'cq_part':
                _cq_part(e, body.question_index, body.part)
            subject, chapter, topic = q['subject'], q.get('chapter') or q['topic'], q['topic']
            if body.scope == 'cq_part':
                p = next(p for p in q['parts'] if p['label'] == body.part)
                topic = p.get('topic') or topic
        elif body.scope == 'exam':
            subs = sorted({q['subject'] for q in e.questions})
            subject = subs[0] if len(subs) == 1 else ''
    elif body.scope in ('question', 'cq_part', 'exam'):
        raise HTTPException(422, 'Choose the exam')
    if body.scope in ('subject', 'chapter', 'topic') and not subject:
        raise HTTPException(422, 'Choose the subject')
    to, role = route_teacher(db, c, m.section_id, subject)
    now = time.time()
    if body.hour_id is not None:
        from datetime import datetime, timezone, timedelta
        hour = db.get(OfficeHour, body.hour_id)
        if not hour or hour.campus_id != campus_id or hour.request_id or hour.starts_at <= now:
            raise HTTPException(409, 'সময়টি আর খালি নেই।')
        subjects = db.scalars(select(SectionTeacher.subject).where(
            SectionTeacher.user_id == hour.teacher_id, SectionTeacher.section_id == m.section_id))
        if not any(not sub or subject_key(sub) == subject for sub in subjects):
            raise HTTPException(403, 'এই বিষয়ে সেকশনের নির্ধারিত শিক্ষক বাছুন।')
        to, role = hour.teacher_id, 'teacher'
        if busy(db, to, hour.starts_at):
            raise HTTPException(409, 'সময়টি আর খালি নেই।')
        local = datetime.fromtimestamp(hour.starts_at, timezone(timedelta(hours=6)))
        body.note = f'অনুরোধের সময় (ঢাকা) {local:%d/%m/%Y %H:%M} · ৩০ মিনিট। {body.note}'[:2000]
    r = HelpRequest(campus_id=c.id, student_id=user.id, section_id=m.section_id, scope=body.scope, exam_id=exam_id,
                    sitting_id=body.sitting_id, question_index=body.question_index if body.scope in ('question', 'cq_part') else None,
                    part=body.part if body.scope == 'cq_part' else '', subject=subject, chapter=chapter, topic=topic,
                    reasons=body.reasons, wants=body.wants, note=body.note.strip(), assigned_to=to, assigned_role=role,
                    status='new', created_at=now, updated_at=now)
    db.add(r)
    db.flush()
    if body.hour_id is not None:
        claimed = db.query(OfficeHour).filter_by(id=body.hour_id, request_id=None).update({'request_id': r.id})
        if not claimed:
            db.rollback()
            raise HTTPException(409, 'সময়টি আর খালি নেই।')
    if body.note.strip():
        db.add(HelpMessage(request_id=r.id, author_id=user.id, role='student', body=body.note.strip(), created_at=now))
    what = topic or chapter or bn_subject(subject) or 'পরীক্ষা'
    notify(db, to, c.id, 'request_new', f'নতুন সাহায্যের অনুরোধ: {user.name}', f'{what} · ' + (body.note.strip()[:200] or 'নোট নেই'),
           'request', r.id)
    db.commit()
    return request_view(db, r, viewer='student')


def request_view(db, r: HelpRequest, viewer: str, full=False) -> dict:
    student = db.get(User, r.student_id)
    to = db.get(User, r.assigned_to)
    exam = db.get(CampusExam, r.exam_id) if r.exam_id else None
    out = dict(id=r.id, campus_id=r.campus_id, scope=r.scope, exam_id=r.exam_id, exam=exam.title if exam else '', sitting_id=r.sitting_id,
               question_index=r.question_index, part=r.part, subject=r.subject, chapter=r.chapter, topic=r.topic, reasons=r.reasons,
               wants=r.wants, note=r.note, status=r.status, created_at=r.created_at, updated_at=r.updated_at,
               assigned_to=dict(id=to.id, name=to.name) if to else None, assigned_role=r.assigned_role, is_demo=r.is_demo,
               student=dict(id=student.id, name=student.name))
    msgs = db.scalars(select(HelpMessage).where(HelpMessage.request_id == r.id).order_by(HelpMessage.created_at, HelpMessage.id))
    out['messages'] = [dict(id=x.id, role=x.role, kind=x.kind, body=x.body, link=x.link, private=x.private, created_at=x.created_at,
                            author=db.get(User, x.author_id).name) for x in msgs if viewer != 'student' or not x.private]
    out['requested_start'] = db.scalar(select(OfficeHour.starts_at).where(OfficeHour.request_id == r.id))
    out['consultations'] = [consultation_view(db, k, viewer) for k in db.scalars(select(Consultation).where(Consultation.request_id == r.id))]
    out['assignments'] = [assignment_view(a, viewer) for a in db.scalars(select(Assignment).where(Assignment.request_id == r.id))]
    if full and exam is not None and r.question_index is not None and r.question_index < len(exam.questions):
        q = exam.questions[r.question_index]
        s = db.get(CampusSitting, r.sitting_id) if r.sitting_id else None
        ctx = dict(text=q['text'], kind=q.get('kind', 'mcq'), subject=q['subject'], topic=q['topic'], chapter=q.get('chapter', ''),
                   question_type=q['question_type'])
        if q.get('kind') == 'cq':
            p = next((p for p in q['parts'] if p['label'] == r.part), None) or (q['parts'][0] if q['parts'] else None)
            a = _cq_row(db, r.sitting_id, r.question_index, p['label']) if p and s else None
            ctx.update(part=p['label'] if p else '', part_text=p['text'] if p else '', marks=p['marks'] if p else None,
                       your_answer=a.text if a else '', teacher_marks=a.teacher_marks if a else None,
                       correct_answer=p.get('answer', '') if p else '', rubric=p.get('rubric', []) if p else [])
        else:
            chosen = (s.answers or {}).get(str(r.question_index)) if s else None
            ctx.update(options=q['options'], your_answer=q['options'][chosen] if chosen is not None else None,
                       correct_answer=q['options'][q['correct']], solution=q.get('solution', ''),
                       mistake=(q.get('distractors') or {}).get(str(chosen)) if chosen is not None and chosen != q['correct'] else None)
        out['question'] = ctx
    return out


def _teacher_requests(db, c, user):
    """Routing alone is insufficient after teacher removal or a student transfer."""
    sections = allowed_sections(db, c, user, 'teacher')
    enrolled = select(Enrollment.user_id).where(
        Enrollment.campus_id == c.id, Enrollment.status == 'active',
        Enrollment.section_id == HelpRequest.section_id).correlate(HelpRequest)
    return (HelpRequest.assigned_to == user.id, HelpRequest.section_id.in_(sections),
            HelpRequest.student_id.in_(enrolled))


def _request_for_staff(db, rid, user) -> tuple[HelpRequest, Campus, str]:
    r = db.get(HelpRequest, rid)
    if not r:
        raise HTTPException(404, 'Request not found')
    c = get_campus(db, r.campus_id)
    role = role_in(db, c, user)
    if role is None:
        raise HTTPException(404, 'Request not found')
    if role != 'admin' and not db.scalar(select(HelpRequest.id).where(
            HelpRequest.id == rid, *_teacher_requests(db, c, user))):
        raise HTTPException(404, 'Request not found')   # a teacher sees only requests routed to them
    return r, c, role


@router.get('/{campus_id}/my-help')
def my_help(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    rows = db.scalars(select(HelpRequest).where(HelpRequest.campus_id == campus_id, HelpRequest.student_id == user.id)
                      .order_by(HelpRequest.updated_at.desc()))
    return [request_view(db, r, 'student', full=True) for r in rows]


@router.get('/{campus_id}/inbox')
def inbox(campus_id: int, status: str | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    q = select(HelpRequest).where(HelpRequest.campus_id == c.id)
    scope = () if role == 'admin' else _teacher_requests(db, c, user)
    q = q.where(*scope)
    if status == 'open':
        q = q.where(HelpRequest.status.in_(OPEN_STATUSES))
    elif status:
        q = q.where(HelpRequest.status == status)
    names = section_names(db, c.id)
    out = []
    for r in db.scalars(q.order_by(HelpRequest.updated_at.desc())):
        st = db.get(User, r.student_id)
        m = membership(db, c.id, r.student_id)
        last = db.scalar(select(HelpMessage).where(HelpMessage.request_id == r.id, HelpMessage.private.is_(False))
                         .order_by(HelpMessage.created_at.desc(), HelpMessage.id.desc()).limit(1))
        exam = db.get(CampusExam, r.exam_id) if r.exam_id else None
        out.append(dict(id=r.id, status=r.status, scope=r.scope, subject=r.subject, chapter=r.chapter, topic=r.topic, part=r.part,
                        exam=exam.title if exam else '', note=r.note, reasons=r.reasons, wants=r.wants,
                        created_at=r.created_at, updated_at=r.updated_at, student=dict(id=st.id, name=st.name),
                        roll=m.roll if m else '', classroom=names.get(r.section_id, ''), assigned_role=r.assigned_role,
                        assigned_to=db.get(User, r.assigned_to).name, mine=r.assigned_to == user.id, is_demo=r.is_demo,
                        last=dict(role=last.role, body=last.body[:160], at=last.created_at) if last else None))
    counts = dict(db.execute(select(HelpRequest.status, func.count()).where(HelpRequest.campus_id == c.id,
                  *scope).group_by(HelpRequest.status)).all())
    return dict(items=out, counts=counts, role=role)


@router.get('/help-requests/{rid}')
def request_detail(rid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    r = db.get(HelpRequest, rid)
    if r and r.student_id == user.id:
        return request_view(db, r, 'student', full=True)
    r, c, role = _request_for_staff(db, rid, user)
    if r.status == 'new' and r.assigned_to == user.id:
        r.status, r.updated_at = 'viewed', time.time()
        db.commit()
    out = request_view(db, r, 'staff', full=True)
    m = membership(db, c.id, r.student_id)
    out['roll'] = m.roll if m else ''
    out['classroom'] = section_names(db, c.id).get(r.section_id, '')
    # the evidence behind this topic: identified weakness and previous performance
    items = weakness.collect(db, c.id, student_ids={r.student_id})
    if r.topic:
        mine = [x for x in items if x['topic'] == r.topic]
        out['topic_summary'] = dict(weakness.summarize(mine), trend=weakness.trend(mine)) if mine else None
    elif r.subject:
        mine = [x for x in items if x['subject'] == r.subject]
        out['topic_summary'] = dict(weakness.summarize(mine), trend=weakness.trend(mine)) if mine else None
    out['weak_topics'] = [t for t in weakness.student_topics(items) if t['status'] in ('intervention', 'practice')][:5]
    out['can_reassign'] = role == 'admin'
    out['teachers'] = [dict(id=u.id, name=u.name) for u in db.scalars(select(User).join(CampusStaff, CampusStaff.user_id == User.id)
                                                                     .where(CampusStaff.campus_id == c.id))] if role == 'admin' else []
    return out


class MessageIn(BaseModel):
    body: str = Field(min_length=1, max_length=4000)
    kind: Literal['message', 'explanation', 'material'] = 'message'
    link: str = Field(default='', max_length=300)
    private: bool = False


@router.post('/help-requests/{rid}/messages', status_code=201)
def add_message(rid: int, body: MessageIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    r = db.get(HelpRequest, rid)
    now = time.time()
    if r and r.student_id == user.id:
        if body.private or body.kind != 'message':
            raise HTTPException(422, 'Students send plain messages')
        db.add(HelpMessage(request_id=r.id, author_id=user.id, role='student', body=body.body.strip(), created_at=now))
        if r.status in ('awaiting_student', 'resolved', 'viewed'):
            r.status = 'in_progress' if r.status != 'resolved' else 'in_progress'
        r.updated_at = now
        notify(db, r.assigned_to, r.campus_id, 'student_reply', f'{user.name} উত্তর দিয়েছে', body.body[:200], 'request', r.id)
        db.commit()
        return request_view(db, r, 'student', full=True)
    r, c, role = _request_for_staff(db, rid, user)
    if body.link and not re.match(r'^(https?://|/|sims\.html|lessons\.html)', body.link):
        raise HTTPException(422, 'Use a web link or a Bondhu page')
    db.add(HelpMessage(request_id=r.id, author_id=user.id, role=role, kind=body.kind, body=body.body.strip(), link=body.link.strip(),
                       private=body.private, created_at=now))
    if not body.private:
        if r.status in ('new', 'viewed'):
            r.status = 'awaiting_student' if body.kind == 'message' else 'in_progress'
        notify(db, r.student_id, r.campus_id, 'teacher_reply', f'{user.name} তোমার অনুরোধের উত্তর দিয়েছেন',
               body.body[:200], 'request', r.id)
    r.updated_at = now
    db.commit()
    return request_detail(rid, user, db)


class RequestPatch(BaseModel):
    status: str | None = None
    assigned_to: int | None = None


@router.patch('/help-requests/{rid}')
def patch_request(rid: int, body: RequestPatch, user: User = Depends(current_user), db: Session = Depends(get_db)):
    r, c, role = _request_for_staff(db, rid, user)
    now = time.time()
    if body.status is not None:
        if body.status not in REQUEST_STATUSES:
            raise HTTPException(422, 'Unknown status')
        old = r.status
        r.status = body.status
        if body.status == 'resolved' and old != 'resolved':
            notify(db, r.student_id, c.id, 'request_resolved', 'তোমার সাহায্যের অনুরোধ সমাধান হয়েছে বলে চিহ্নিত',
                   (r.topic or r.chapter or bn_subject(r.subject)) + ' · কিছু বাকি থাকলে আবার লিখতে পারো।', 'request', r.id)
        if old == 'resolved' and body.status != 'resolved':
            notify(db, r.student_id, c.id, 'request_reopened', 'তোমার অনুরোধটি আবার খোলা হয়েছে', r.topic or '', 'request', r.id)
        db.add(HelpMessage(request_id=r.id, author_id=user.id, role=role, kind='status', body=f'{old} → {body.status}',
                           private=True, created_at=now))
    if body.assigned_to is not None:
        if role != 'admin':
            raise HTTPException(403, 'Only an admin can reassign a request')
        target = db.get(User, body.assigned_to)
        trole = role_in(db, c, target) if target else None
        if trole is None:
            raise HTTPException(422, 'Choose a teacher of this institution')
        m = membership(db, c.id, r.student_id)
        if trole == 'teacher' and (not m or m.status != 'active' or m.section_id != r.section_id or
                                  m.section_id not in allowed_sections(db, c, target, trole)):
            raise HTTPException(422, 'This teacher is not assigned to the student\'s section')
        r.assigned_to, r.assigned_role = target.id, trole
        notify(db, target.id, c.id, 'request_assigned', f'একটি সাহায্যের অনুরোধ আপনাকে দেওয়া হয়েছে', r.topic or r.note[:120], 'request', r.id)
    r.updated_at = now
    db.commit()
    return request_detail(rid, user, db)


# ---------------------------------------------------------------- consultations (individual / group)

class ConsultIn(BaseModel):
    student_ids: list[int] = Field(min_length=1, max_length=60)
    kind: Literal['individual', 'group'] = 'individual'
    mode: Literal['physical', 'online'] = 'physical'
    subject: str = Field(default='', max_length=40)
    topic: str = Field(default='', max_length=120)
    starts_at: float
    duration_minutes: int = Field(default=30, ge=5, le=240)
    location: str = Field(default='', max_length=300)
    instructions: str = Field(default='', max_length=1000)
    private_note: str = Field(default='', max_length=1000)
    request_id: int | None = None


class ConsultPatch(BaseModel):
    starts_at: float | None = None
    duration_minutes: int | None = Field(default=None, ge=5, le=240)
    location: str | None = Field(default=None, max_length=300)
    instructions: str | None = Field(default=None, max_length=1000)
    private_note: str | None = Field(default=None, max_length=1000)
    status: Literal['scheduled', 'completed', 'cancelled'] | None = None
    outcome: str | None = Field(default=None, max_length=1000)
    attended: list[int] | None = None


def consultation_view(db, k: Consultation, viewer: str, student_id: int | None = None) -> dict:
    t = db.get(User, k.teacher_id)
    rows = list(db.execute(select(ConsultationStudent, User).join(User, User.id == ConsultationStudent.user_id)
                           .where(ConsultationStudent.consultation_id == k.id)))
    out = dict(id=k.id, kind=k.kind, mode=k.mode, subject=k.subject, topic=k.topic, starts_at=k.starts_at,
               duration_minutes=k.duration_minutes, location=k.location, instructions=k.instructions, status=k.status,
               teacher=t.name if t else '', request_id=k.request_id, proactive=k.proactive, rescheduled=k.rescheduled,
               is_demo=k.is_demo, size=len(rows))
    if viewer == 'student':
        me = next((cs for cs, u in rows if u.id == student_id), None)
        out['attended'] = me.attended if me else None
    else:
        out.update(private_note=k.private_note, outcome=k.outcome,
                   students=[dict(id=u.id, name=u.name, attended=cs.attended) for cs, u in rows])
    return out


@router.post('/{campus_id}/meetings', status_code=201)
def create_consultation(campus_id: int, body: ConsultIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    ids = list(dict.fromkeys(body.student_ids))
    for sid in ids:
        can_see_student(db, c, user, sid)
    if body.kind == 'individual' and len(ids) != 1:
        raise HTTPException(422, 'An individual consultation is for one student')
    if body.starts_at < time.time() - 7 * 86400:
        raise HTTPException(422, 'Choose a date and time for the consultation')
    req = None
    if body.request_id is not None:
        req, _, _ = _request_for_staff(db, body.request_id, user)
        if req.campus_id != campus_id or req.student_id not in ids:
            raise HTTPException(422, 'Request must match this campus and student')
        if busy(db, user.id, body.starts_at, body.duration_minutes * 60):
            raise HTTPException(409, 'এই সময়ে অন্য সেশন আছে।')
    k = Consultation(campus_id=c.id, teacher_id=user.id, kind=body.kind, mode=body.mode, subject=subject_key(body.subject),
                     topic=body.topic.strip(), starts_at=body.starts_at, duration_minutes=body.duration_minutes,
                     location=body.location.strip(), instructions=body.instructions.strip(), private_note=body.private_note.strip(),
                     request_id=req.id if req else None, proactive=req is None, created_at=time.time())
    db.add(k)
    db.flush()
    for sid in ids:
        db.add(ConsultationStudent(consultation_id=k.id, user_id=sid))
        notify(db, sid, c.id, 'consultation', f'{user.name} তোমাকে {"গ্রুপ " if body.kind == "group" else ""}পরামর্শ সেশনে ডেকেছেন',
               (body.topic or '') + (' · ' + body.location if body.location else ''), 'consultation', k.id)
    if req is not None:
        req.status, req.updated_at = 'consultation_scheduled', time.time()
    # the school sees every follow-up: its admins are told a consultation was scheduled
    names = ', '.join(db.scalars(select(User.name).where(User.id.in_(ids))))
    for aid in db.scalars(select(CampusStaff.user_id).where(CampusStaff.campus_id == c.id, CampusStaff.role == 'admin', CampusStaff.user_id != user.id)):
        notify(db, aid, c.id, 'consultation', f'পরামর্শ নির্ধারিত: {user.name} · {names}'[:200],
               (body.topic or '') + (' · ' + body.location if body.location else ''), 'consultation', k.id)
    db.commit()
    return consultation_view(db, k, 'staff')


@router.get('/{campus_id}/meetings')
def list_consultations(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    out = []
    for k in db.scalars(select(Consultation).where(Consultation.campus_id == c.id).order_by(Consultation.starts_at)):
        if role != 'admin' and k.teacher_id != user.id:
            # another teacher's session: visible only when every student in it is in this teacher's sections
            sids = list(db.scalars(select(ConsultationStudent.user_id).where(ConsultationStudent.consultation_id == k.id)))
            secs = {m.section_id for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == c.id, Enrollment.user_id.in_(sids)))}
            if not secs or not secs <= (allowed or set()):
                continue
        v = consultation_view(db, k, 'staff')
        v['mine'] = k.teacher_id == user.id
        # improvement on this topic after the session, from real answers
        if k.status == 'completed' and k.topic:
            changes = []
            for st in v['students']:
                items = [x for x in weakness.collect(db, c.id, student_ids={st['id']}) if x['topic'] == k.topic]
                ba = weakness.before_after(items, k.starts_at)
                if ba:
                    changes.append(dict(name=st['name'], **ba))
            v['improvement'] = changes
        out.append(v)
    return out


@router.patch('/meetings/{kid}')
def patch_consultation(kid: int, body: ConsultPatch, user: User = Depends(current_user), db: Session = Depends(get_db)):
    k = db.get(Consultation, kid)
    if not k:
        raise HTTPException(404, 'Consultation not found')
    c, role = staff_campus(db, k.campus_id, user)
    if role != 'admin' and k.teacher_id != user.id:
        raise HTTPException(403, 'Only the consultation\'s teacher or an admin can change it')
    sids = list(db.scalars(select(ConsultationStudent.user_id).where(ConsultationStudent.consultation_id == k.id)))
    if body.starts_at is not None and body.starts_at != k.starts_at:
        k.starts_at, k.rescheduled = body.starts_at, k.rescheduled + 1
        for sid in sids:
            notify(db, sid, c.id, 'consultation_moved', 'পরামর্শ সেশনের সময় বদলেছে', k.topic, 'consultation', k.id)
    for f in ('duration_minutes', 'location', 'instructions', 'private_note', 'outcome'):
        v = getattr(body, f)
        if v is not None:
            setattr(k, f, v.strip() if isinstance(v, str) else v)
    if body.status is not None:
        k.status = body.status
        if body.status == 'cancelled':
            for sid in sids:
                notify(db, sid, c.id, 'consultation_cancelled', 'পরামর্শ সেশন বাতিল হয়েছে', k.topic, 'consultation', k.id)
        if body.status == 'completed' and k.request_id:
            r = db.get(HelpRequest, k.request_id)
            if r and r.status == 'consultation_scheduled':
                r.status, r.updated_at = 'reassessment_required', time.time()
    if body.attended is not None:
        for cs in db.scalars(select(ConsultationStudent).where(ConsultationStudent.consultation_id == k.id)):
            cs.attended = cs.user_id in body.attended
    db.commit()
    return consultation_view(db, k, 'staff')


@router.get('/{campus_id}/my-meetings')
def my_consultations(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    rows = db.scalars(select(Consultation).join(ConsultationStudent, ConsultationStudent.consultation_id == Consultation.id)
                      .where(Consultation.campus_id == campus_id, ConsultationStudent.user_id == user.id).order_by(Consultation.starts_at.desc()))
    return [consultation_view(db, k, 'student', user.id) for k in rows]


# ---------------------------------------------------------------- targeted practice and reassessment

class AssignIn(BaseModel):
    student_ids: list[int] = Field(min_length=1, max_length=60)
    kind: Literal['practice', 'reassessment'] = 'practice'
    topic: str = Field(min_length=1, max_length=120)
    subtopic: str = Field(default='', max_length=120)
    count: int = Field(default=5, ge=2, le=10)
    note: str = Field(default='', max_length=600)
    consultation_id: int | None = None
    request_id: int | None = None
    due_at: float | None = None


def assignment_view(a: Assignment, viewer: str) -> dict:
    out = dict(id=a.id, kind=a.kind, title=a.title, subject=a.subject, topic=a.topic, note=a.note, status=a.status,
               score=a.score, total=a.total, before_mastery=a.before_mastery, created_at=a.created_at, submitted_at=a.submitted_at,
               due_at=a.due_at, consultation_id=a.consultation_id, request_id=a.request_id, is_demo=a.is_demo)
    if a.status == 'submitted' and a.total:
        out['after_mastery'] = round(a.score / a.total * 100)
        out['change'] = out['after_mastery'] - a.before_mastery if a.before_mastery is not None else None
    return out


def topic_questions(db, campus_id, topic, subtopic='', count=5) -> list[dict]:
    extra = [q for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == campus_id)) for q in e.questions]
    return topic_bank.for_topic(topic, extra, count, prefer=subtopic)


@router.get('/{campus_id}/topic-bank')
def topic_bank_count(campus_id: int, topic: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    staff_campus(db, campus_id, user)
    qs = topic_questions(db, campus_id, topic, count=10)
    return dict(topic=topic, available=len(qs), subtopics=sorted({q.get('subtopic', '') for q in qs} - {''}))


@router.post('/{campus_id}/assignments', status_code=201)
def assign(campus_id: int, body: AssignIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    qs = topic_questions(db, c.id, body.topic, body.subtopic, body.count)
    if len(qs) < 2:
        raise HTTPException(422, 'Not enough questions on this topic yet')
    made = []
    for sid in dict.fromkeys(body.student_ids):
        can_see_student(db, c, user, sid)
        items = [x for x in weakness.collect(db, c.id, student_ids={sid}) if x['topic'] == body.topic]
        before = weakness.summarize(items)['mastery'] if items else None
        title = ('পুনঃমূল্যায়ন: ' if body.kind == 'reassessment' else 'অনুশীলন: ') + body.topic
        a = Assignment(campus_id=c.id, teacher_id=user.id, student_id=sid, kind=body.kind, title=title, subject=qs[0]['subject'],
                       topic=body.topic, note=body.note.strip(), questions=qs, total=len(qs), before_mastery=before,
                       consultation_id=body.consultation_id, request_id=body.request_id, due_at=body.due_at, created_at=time.time())
        db.add(a)
        db.flush()
        notify(db, sid, c.id, 'reassessment' if body.kind == 'reassessment' else 'practice',
               ('নতুন পুনঃমূল্যায়ন: ' if body.kind == 'reassessment' else 'শিক্ষক অনুশীলন দিয়েছেন: ') + body.topic,
               body.note[:200], 'assignment', a.id)
        if body.request_id:
            r = db.get(HelpRequest, body.request_id)
            if r and r.student_id == sid and r.campus_id == c.id:
                r.status = 'reassessment_required' if body.kind == 'reassessment' else 'in_progress'
                r.updated_at = time.time()
        made.append(a)
    db.commit()
    return [assignment_view(a, 'staff') for a in made]


@router.get('/{campus_id}/assignments')
def list_assignments(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    out = []
    for a, u in db.execute(select(Assignment, User).join(User, User.id == Assignment.student_id).where(Assignment.campus_id == c.id)
                           .order_by(Assignment.created_at.desc())):
        m = membership(db, c.id, u.id)
        if allowed is not None and (not m or m.section_id not in allowed):
            continue
        out.append(dict(assignment_view(a, 'staff'), student=dict(id=u.id, name=u.name)))
    return out


@router.get('/{campus_id}/my-assignments')
def my_assignments(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    return [assignment_view(a, 'student') for a in db.scalars(select(Assignment).where(
        Assignment.campus_id == campus_id, Assignment.student_id == user.id).order_by(Assignment.created_at.desc()))]


def _my_assignment(db, aid, user) -> Assignment:
    a = db.get(Assignment, aid)
    if not a or a.student_id != user.id:
        raise HTTPException(404, 'Assignment not found')
    student_campus(db, a.campus_id, user)
    return a


@router.get('/assignments/{aid}')
def open_assignment(aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _my_assignment(db, aid, user)
    out = assignment_view(a, 'student')
    done = a.status == 'submitted'
    out['answers'] = a.answers
    out['questions'] = [dict(text=q['text'], options=q['options'], topic=q['topic'],
                             **(dict(correct=q['correct'], solution=q.get('solution', ''), concept=q.get('concept', ''),
                                     outcome=a.result[i]['outcome'] if i < len(a.result) else None) if done else {}))
                        for i, q in enumerate(a.questions)]
    return out


class AssignAnswers(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict, max_length=20)


@router.post('/assignments/{aid}/submit')
def submit_assignment(aid: int, body: AssignAnswers, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _my_assignment(db, aid, user)
    if a.status == 'submitted':
        raise HTTPException(409, 'Already submitted')
    for k, v in body.answers.items():
        if not k.isdigit() or int(k) >= len(a.questions) or not 0 <= v < len(a.questions[int(k)]['options']):
            raise HTTPException(422, 'Invalid answer index')
    a.answers = body.answers
    a.result = [dict(question=i, outcome='unanswered' if str(i) not in body.answers else
                     'correct' if body.answers[str(i)] == q['correct'] else 'incorrect') for i, q in enumerate(a.questions)]
    a.score = sum(r['outcome'] == 'correct' for r in a.result)
    a.status, a.submitted_at = 'submitted', time.time()
    pct = round(a.score / a.total * 100) if a.total else 0
    notify(db, a.teacher_id, a.campus_id, 'assignment_done', f'{user.name} {a.title} শেষ করেছে',
           f'{a.score}/{a.total} ({pct}%)' + (f', আগে {a.before_mastery}%' if a.before_mastery is not None else ''), 'assignment', a.id)
    db.commit()
    help_alerts.safe_on_new_answers(db, a.campus_id, user.id, a.kind, a.id)
    return open_assignment(aid, user, db)


# ---------------------------------------------------------------- institution dashboard and heatmap

def _scope(db, c, user, role, section_id):
    allowed = allowed_sections(db, c, user, role)
    if section_id is not None:
        check_section(allowed, section_id)
        allowed = {section_id}
    return allowed


@router.get('/{campus_id}/academic')
def academic_dashboard(campus_id: int, section_id: int | None = None, klass: str | None = None, subject: str | None = None,
                       chapter: str | None = None, topic: str | None = None, exam_id: int | None = None,
                       date_from: float | None = None, date_to: float | None = None,
                       user: User = Depends(current_user), db: Session = Depends(get_db)):
    c, role = staff_campus(db, campus_id, user)
    allowed = _scope(db, c, user, role, section_id)
    secs = {s.id: s for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == c.id))}
    # the filter lists show only the sections this person may open: a teacher never sees other sections' names or classes,
    # whatever class or section is selected
    base = allowed_sections(db, c, user, role)
    visible = [s for s in secs.values() if base is None or s.id in base]
    if klass:
        allowed = {sid for sid in (allowed if allowed is not None else secs) if secs[sid].klass == klass}
    items = weakness.collect(db, c.id, sections=allowed, exam_id=exam_id, since=date_from, until=date_to)
    if subject:
        items = [x for x in items if x['subject'] == subject]
    if chapter:
        items = [x for x in items if x['chapter'] == chapter]
    if topic:
        items = [x for x in items if x['topic'] == topic]
    members = [m for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == c.id, Enrollment.status == 'active'))
               if allowed is None or m.section_id in allowed]
    member_ids = {m.user_id for m in members}
    names = weakness.user_names(db, member_ids)
    per_student = weakness.by(items, 'user_id')
    # heatmap: students x topics
    cells, rows = {}, []
    attention = set()
    for m in sorted(members, key=lambda m: (secs[m.section_id].klass if m.section_id in secs else '', m.section_id or 0, m.roll.zfill(6))):
        xs = per_student.get((m.user_id,), [])
        row = dict(user_id=m.user_id, name=names.get(m.user_id, ''), roll=m.roll, section_id=m.section_id,
                   classroom=label(secs[m.section_id]) if m.section_id in secs else m.classroom)
        sm = weakness.summarize(xs) if xs else None
        row['mastery'] = sm['mastery'] if sm else None
        for (sub, ch, tp), ts_ in weakness.by(xs, 'subject', 'chapter', 'topic').items():
            s = weakness.summarize(ts_)
            cells[f'{m.user_id}|{sub}|{ch}|{tp}'] = cells[f'{m.user_id}|{tp}'] = dict(status=s['status'], mastery=s['mastery'], evidence=s['evidence'], confidence=s['confidence'])
            if s['status'] == 'intervention':
                attention.add(m.user_id)
        rows.append(row)
    ranked_topics = []
    for (sub, ch, tp), evidence in weakness.by(items, 'subject', 'chapter', 'topic').items():
        board = importance.board_evidence(sub, evidence, secs)
        group = [cells[f'{uid}|{sub}|{ch}|{tp}'] for uid in {x['user_id'] for x in evidence}]
        gaps = [100 - x['mastery'] for x in group if x['status'] == 'intervention']
        ranked_topics.append(dict(subject=sub, chapter=ch, topic=tp, board=board,
                                  priority_score=importance.priority_score(gaps, board)))
    ranked_topics.sort(key=lambda x: (x['subject'], x['chapter'], x['topic']))
    # requests and consultations in scope
    req_q = select(HelpRequest).where(HelpRequest.campus_id == c.id)
    if role != 'admin':
        req_q = req_q.where(*_teacher_requests(db, c, user))
    reqs = [r for r in db.scalars(req_q) if r.student_id in member_ids]
    pending = [r for r in reqs if r.status in OPEN_STATUSES]
    attention |= {r.student_id for r in pending}
    now = time.time()
    cons = []
    for k in db.scalars(select(Consultation).where(Consultation.campus_id == c.id)):
        sids = set(db.scalars(select(ConsultationStudent.user_id).where(ConsultationStudent.consultation_id == k.id)))
        if sids & member_ids and (role == 'admin' or k.teacher_id == user.id or sids <= member_ids):
            cons.append(k)
    upcoming = [k for k in cons if k.status == 'scheduled' and k.starts_at >= now - 3600]
    done = [k for k in cons if k.status == 'completed']
    # improvement: submitted reassessments that beat the score before, plus students whose topic got better after a session
    improved = set()
    for a in db.scalars(select(Assignment).where(Assignment.campus_id == c.id, Assignment.status == 'submitted')):
        if a.student_id in member_ids and a.before_mastery is not None and a.total and a.score / a.total * 100 > a.before_mastery:
            improved.add(a.student_id)
    # topic difficulty and most frequently incorrect questions
    difficult = []
    for (sub, ch, tp), xs in weakness.by(items, 'subject', 'chapter', 'topic').items():
        s = weakness.summarize(xs)
        studs = weakness.by(xs, 'user_id')
        weak_n = sum(1 for v in studs.values() if weakness.summarize(v)['status'] == 'intervention')
        difficult.append(dict(subject=sub, chapter=ch, topic=tp, mastery=s['mastery'], evidence=s['evidence'], students=len(studs),
                              intervention=weak_n, mistake_kinds=s['mistake_kinds']))
    difficult.sort(key=lambda r: (r['mastery'] if r['mastery'] is not None else 101))
    wrong_q = {}
    for x in items:
        if x['source'] != 'exam' or x['outcome'] == 'pending':
            continue
        k = (x['exam_id'], x['index'], x['part'])
        w = wrong_q.setdefault(k, dict(exam_id=x['exam_id'], exam=x['exam'], index=x['index'], part=x['part'], text=x['text'],
                                        topic=x['topic'], subject=x['subject'], wrong=0, unanswered=0, responses=0))
        w['responses'] += 1
        if x['outcome'] in ('incorrect', 'partial'):
            w['wrong'] += 1
        elif x['outcome'] == 'unanswered':
            w['unanswered'] += 1
    frequent = sorted([dict(w, rate=round((w['wrong'] + w['unanswered']) / w['responses'] * 100)) for w in wrong_q.values()
                       if w['responses'] >= 3 and w['wrong'] + w['unanswered']], key=lambda w: (-w['rate'], -w['responses']))[:10]
    subjects = []
    for (sub,), xs in weakness.by(items, 'subject').items():
        s = weakness.summarize(xs)
        subjects.append(dict(subject=sub, mastery=s['mastery'], evidence=s['evidence']))
    sections_cmp = []
    for sid in sorted({m.section_id for m in members if m.section_id}):
        xs = [x for x in items if x['section_id'] == sid]
        if not xs:
            continue
        s = weakness.summarize(xs)
        sections_cmp.append(dict(section_id=sid, label=label(secs[sid]), mastery=s['mastery'], evidence=s['evidence'],
                                 by_subject={k[0]: weakness.summarize(v)['mastery'] for k, v in weakness.by(xs, 'subject').items()}))
    exams = [dict(id=e.id, title=e.title, section_id=e.section_id) for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == c.id))
             if allowed is None or e.section_id in allowed]
    return dict(
        role=role,
        kpi=dict(students=len(members), attention=len(attention & member_ids), pending_requests=len(pending),
                 upcoming_consultations=len(upcoming), completed_consultations=len(done), improved=len(improved)),
        heatmap=dict(rows=rows, topics=ranked_topics, cells=cells),
        difficult_topics=difficult[:8], frequent_wrong=frequent, subjects=sorted(subjects, key=lambda r: r['subject']),
        sections=sections_cmp,
        filters=dict(sections=[dict(id=s.id, label=label(s), klass=s.klass) for s in visible],
                     classes=sorted({s.klass for s in visible}), exams=exams,
                     subjects=sorted({x['subject'] for x in items}), chapters=sorted({x['chapter'] for x in items})),
        legend=dict(strong=f'≥ {weakness.STRONG}%', practice=f'{weakness.PRACTICE}–{weakness.STRONG - 1}%',
                    intervention=f'< {weakness.PRACTICE}%', insufficient=f'{weakness.MIN_EVIDENCE}টির কম উত্তর'),
        upcoming=[consultation_view(db, k, 'staff') for k in sorted(upcoming, key=lambda k: k.starts_at)[:5]])


@router.get('/{campus_id}/academic/cell')
def heatmap_cell(campus_id: int, student_id: int, topic: str, subject: str | None = None, chapter: str | None = None, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = get_campus(db, campus_id)
    can_see_student(db, c, user, student_id)
    items = [x for x in weakness.collect(db, c.id, student_ids={student_id}) if x['topic'] == topic
             and (subject is None or x['subject'] == subject) and (chapter is None or x['chapter'] == chapter)]
    st = db.get(User, student_id)
    return dict(student=dict(id=st.id, name=st.name), topic=topic, summary=weakness.summarize(items) if items else None,
                trend=weakness.trend(items),
                evidence=[dict(exam=x['exam'], source=x['source'], at=x['at'], text=x['text'], part=x['part'], outcome=x['outcome'],
                               marks=x['marks'], max_marks=x['max_marks'], answer=x.get('answer'), correct_answer=x.get('correct_answer'),
                               mistake=x['mistake'], question_type=x['question_type'], subtopic=x['subtopic']) for x in reversed(items)])


@router.get('/{campus_id}/students/{student_id}/profile')
def student_profile(campus_id: int, student_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    c = get_campus(db, campus_id)
    role, m = can_see_student(db, c, user, student_id)
    st = db.get(User, student_id)
    items = weakness.collect(db, c.id, student_ids={student_id})
    topics = weakness.student_topics(items)
    subjects = []
    for (sub,), xs in weakness.by(items, 'subject').items():
        s = weakness.summarize(xs)
        subjects.append(dict(subject=sub, mastery=s['mastery'], evidence=s['evidence'], status=s['status'],
                             strongest=[t['topic'] for t in topics if t['subject'] == sub and t['status'] == 'strong'][:3],
                             weakest=[t['topic'] for t in topics if t['subject'] == sub and t['status'] in ('intervention', 'practice')][:3]))
    repeated = []
    for t in topics:
        for qt in t['repeated']:
            repeated.append(dict(topic=t['topic'], question_type=qt))
    marks = list(db.scalars(select(Attendance).where(Attendance.enrollment_id == m.id).order_by(Attendance.day.desc())))
    att = dict(marked=len(marks), **{k: sum(1 for a in marks if a.status == k) for k in ('present', 'absent', 'late', 'excused')},
               recent=[dict(day=a.day, status=a.status) for a in marks[:20]])
    att['rate'] = round((att['present'] + att['late']) / len(marks) * 100) if marks else None
    req_q = select(HelpRequest).where(HelpRequest.campus_id == c.id, HelpRequest.student_id == student_id)
    if role != 'admin':
        req_q = req_q.where(*_teacher_requests(db, c, user))
    requests = [dict(id=r.id, status=r.status, topic=r.topic, subject=r.subject, note=r.note, created_at=r.created_at, scope=r.scope)
                for r in db.scalars(req_q.order_by(HelpRequest.created_at.desc()))]
    cons = [consultation_view(db, k, 'staff') for k in db.scalars(
        select(Consultation).join(ConsultationStudent, ConsultationStudent.consultation_id == Consultation.id)
        .where(Consultation.campus_id == c.id, ConsultationStudent.user_id == student_id).order_by(Consultation.starts_at.desc()))]
    for k in cons:
        if k['status'] == 'completed' and k['topic']:
            k['improvement'] = weakness.before_after([x for x in items if x['topic'] == k['topic']], k['starts_at'])
    assignments = [assignment_view(a, 'staff') for a in db.scalars(select(Assignment).where(
        Assignment.campus_id == c.id, Assignment.student_id == student_id).order_by(Assignment.created_at.desc()))]
    feedback = [dict(exam=e.title, part=a.part, index=a.question_index, marks=a.teacher_marks, feedback=a.feedback, at=a.marked_at)
                for a, s, e in db.execute(select(CqAnswer, CampusSitting, CampusExam).join(CampusSitting, CampusSitting.id == CqAnswer.sitting_id)
                                          .join(CampusExam, CampusExam.id == CampusSitting.exam_id)
                                          .where(CampusSitting.user_id == student_id, CampusExam.campus_id == c.id, CqAnswer.feedback != ''))]
    shared = [dict(title=p.title, subject=p.subject, topic=p.topic, score=p.score, total=p.total, taken_at=p.taken_at)
              for p in db.scalars(select(SharedPractice).where(SharedPractice.campus_id == c.id, SharedPractice.user_id == student_id))]
    exams = []
    for s, e in db.execute(select(CampusSitting, CampusExam).join(CampusExam, CampusExam.id == CampusSitting.exam_id)
                           .where(CampusExam.campus_id == c.id, CampusSitting.user_id == student_id, CampusSitting.submitted_at.is_not(None))
                           .order_by(CampusSitting.submitted_at)):
        sm = weakness.summarize([x for x in items if x.get('sitting_id') == s.id])
        exams.append(dict(title=e.title, at=s.submitted_at, mastery=sm['mastery'], marks=sm['marks'], max_marks=sm['max_marks'], pending=sm['pending']))
    return dict(student=dict(id=st.id, name=st.name, roll=m.roll, classroom=label(db.get(CampusSection, m.section_id)) if m.section_id else m.classroom),
                role=role, overall=weakness.summarize(items) if items else None, timeline=weakness.trend(items), exams=exams,
                subjects=subjects, topics=topics, repeated=repeated, attendance=att, requests=requests, consultations=cons,
                assignments=assignments, feedback=feedback, shared_practice=shared)


# ---------------------------------------------------------------- sharing personal practice (opt-in)

class ShareIn(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    subject: str = Field(default='', max_length=40)
    topic: str = Field(default='', max_length=120)
    score: int = Field(ge=0, le=1000)
    total: int = Field(ge=1, le=1000)
    taken_at: float


@router.post('/{campus_id}/share-practice', status_code=201)
def share_practice(campus_id: int, body: ShareIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Personal mock and practice results stay private; this shares one result with one institution, on purpose."""
    student_campus(db, campus_id, user)
    if body.score > body.total:
        raise HTTPException(422, 'Score is more than the total')
    dup = db.scalar(select(SharedPractice).where(SharedPractice.campus_id == campus_id, SharedPractice.user_id == user.id,
                                                 SharedPractice.taken_at == body.taken_at))
    if dup:
        return dict(id=dup.id, shared=True)
    p = SharedPractice(campus_id=campus_id, user_id=user.id, shared_at=time.time(), **body.model_dump())
    db.add(p)
    db.commit()
    return dict(id=p.id, shared=True)


@router.get('/{campus_id}/my-shared')
def my_shared(campus_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    student_campus(db, campus_id, user)
    return [dict(id=p.id, title=p.title, score=p.score, total=p.total, taken_at=p.taken_at)
            for p in db.scalars(select(SharedPractice).where(SharedPractice.campus_id == campus_id, SharedPractice.user_id == user.id))]


@router.delete('/{campus_id}/shared/{pid}')
def unshare(campus_id: int, pid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = db.get(SharedPractice, pid)
    if not p or p.user_id != user.id or p.campus_id != campus_id:
        raise HTTPException(404, 'Not found')
    db.delete(p)
    db.commit()
    return {'removed': True}


# ---------------------------------------------------------------- notifications

@notes_router.get('')
def notifications(limit: int = Query(30, ge=1, le=100), user: User = Depends(current_user), db: Session = Depends(get_db)):
    # Recheck access before returning a saved preview, even after reassignment.
    visible = HelpRequest.student_id == user.id
    for campus in db.scalars(select(Campus).where(Campus.id.in_(
            select(Notification.campus_id).where(Notification.user_id == user.id, Notification.ref_type == 'request')))):
        role = role_in(db, campus, user)
        if role:
            scope = () if role == 'admin' else _teacher_requests(db, campus, user)
            permitted = HelpRequest.campus_id == campus.id
            for condition in scope:
                permitted = permitted & condition
            visible = visible | permitted
    filters = (Notification.user_id == user.id,
               (Notification.ref_type != 'request') | Notification.ref_id.in_(select(HelpRequest.id).where(visible)))
    # a smart alert disappears once its teacher no longer teaches that student's section
    hidden = help_alerts.hidden_alert_ids(db, user)
    if hidden:
        filters += (~((Notification.ref_type == 'help_alert') & Notification.ref_id.in_(hidden)),)
    rows = list(db.scalars(select(Notification).where(*filters).order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit)))
    unread = db.scalar(select(func.count()).select_from(Notification).where(*filters, Notification.read_at.is_(None)))
    return dict(unread=unread, items=[dict(id=n.id, kind=n.kind, title=n.title, body=n.body, ref_type=n.ref_type, ref_id=n.ref_id,
                                           campus_id=n.campus_id, created_at=n.created_at, read=n.read_at is not None) for n in rows])


@notes_router.post('/{nid}/read')
def read_one(nid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    n = db.get(Notification, nid)
    if not n or n.user_id != user.id:
        raise HTTPException(404, 'Not found')
    n.read_at = n.read_at or time.time()
    db.commit()
    return {'read': True}


@notes_router.post('/read-all')
def read_all(user: User = Depends(current_user), db: Session = Depends(get_db)):
    now = time.time()
    for n in db.scalars(select(Notification).where(Notification.user_id == user.id, Notification.read_at.is_(None))):
        n.read_at = now
    db.commit()
    return {'read': True}
