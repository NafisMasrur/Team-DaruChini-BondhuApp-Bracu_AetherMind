"""Academic support records for institutions: CQ marks, "শিক্ষকের সাহায্য চাই" requests and their
conversation, consultations, targeted practice and reassessment, in-app notifications and practice
results a student chose to share.

All of these are new tables: nothing here changes the older campus tables. Times are Unix seconds (float),
like the rest of the institution records. `is_demo` marks rows made by tools/seed_support_demo.py.
"""
from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class CqAnswer(Base):
    """A student's written answer to one subpart (ক/খ/গ/ঘ) of a CQ question in an institution exam.
    self_marks: the student's own step-by-step check against the rubric (never used for reports).
    teacher_marks: the teacher's marks; only these count in reports and weakness detection."""
    __tablename__ = 'campus_cq_answers'
    __table_args__ = (UniqueConstraint('sitting_id', 'question_index', 'part'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    sitting_id: Mapped[int] = mapped_column(ForeignKey('campus_sittings.id'), index=True)
    question_index: Mapped[int]
    part: Mapped[str] = mapped_column(String(8))           # ক | খ | গ | ঘ
    text: Mapped[str] = mapped_column(Text, default='')
    self_checks: Mapped[list] = mapped_column(JSON, default=list)   # rubric step indexes the student ticked
    self_marks: Mapped[float | None] = mapped_column(Float, nullable=True)
    teacher_marks: Mapped[float | None] = mapped_column(Float, nullable=True)
    teacher_id: Mapped[int | None] = mapped_column(ForeignKey('users.id'), nullable=True)
    feedback: Mapped[str] = mapped_column(String(1000), default='')     # shown to the student
    marked_at: Mapped[float | None] = mapped_column(Float, nullable=True)


class HelpRequest(Base):
    """"শিক্ষকের সাহায্য চাই": a student's request for help on an exam, subject, chapter, topic, question or CQ part."""
    __tablename__ = 'campus_help_requests'
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    section_id: Mapped[int | None] = mapped_column(ForeignKey('campus_sections.id'), nullable=True)
    scope: Mapped[str] = mapped_column(String(12))      # exam | subject | chapter | topic | question | cq_part
    exam_id: Mapped[int | None] = mapped_column(ForeignKey('campus_exams.id'), nullable=True)
    sitting_id: Mapped[int | None] = mapped_column(ForeignKey('campus_sittings.id'), nullable=True)
    question_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    part: Mapped[str] = mapped_column(String(8), default='')
    subject: Mapped[str] = mapped_column(String(40), default='')
    chapter: Mapped[str] = mapped_column(String(120), default='')
    topic: Mapped[str] = mapped_column(String(120), default='')
    reasons: Mapped[list] = mapped_column(JSON, default=list)
    wants: Mapped[list] = mapped_column(JSON, default=list)   # written | individual | group | practice
    note: Mapped[str] = mapped_column(Text, default='')
    assigned_to: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    assigned_role: Mapped[str] = mapped_column(String(10))    # teacher | admin
    status: Mapped[str] = mapped_column(String(24), default='new')
    created_at: Mapped[float] = mapped_column(Float)
    updated_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class HelpMessage(Base):
    """One message in a request's conversation. private=True is a teacher's own note: never sent to students."""
    __tablename__ = 'campus_help_messages'
    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey('campus_help_requests.id'), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    role: Mapped[str] = mapped_column(String(10))          # student | teacher | admin
    kind: Mapped[str] = mapped_column(String(12), default='message')   # message | explanation | material | status
    body: Mapped[str] = mapped_column(Text)
    link: Mapped[str] = mapped_column(String(300), default='')
    private: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[float] = mapped_column(Float)


class Consultation(Base):
    """An individual or group consultation, online or in person. private_note is staff-only."""
    __tablename__ = 'campus_consultations'
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'), index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    kind: Mapped[str] = mapped_column(String(12), default='individual')   # individual | group
    mode: Mapped[str] = mapped_column(String(10), default='physical')     # physical | online
    subject: Mapped[str] = mapped_column(String(40), default='')
    topic: Mapped[str] = mapped_column(String(120), default='')
    starts_at: Mapped[float] = mapped_column(Float)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30)
    location: Mapped[str] = mapped_column(String(300), default='')       # room, or the meeting link
    instructions: Mapped[str] = mapped_column(String(1000), default='')  # shown to the students
    private_note: Mapped[str] = mapped_column(String(1000), default='')
    status: Mapped[str] = mapped_column(String(12), default='scheduled')  # scheduled | completed | cancelled
    request_id: Mapped[int | None] = mapped_column(ForeignKey('campus_help_requests.id'), nullable=True)
    proactive: Mapped[bool] = mapped_column(Boolean, default=False)    # started by the teacher, not a request
    rescheduled: Mapped[int] = mapped_column(Integer, default=0)
    outcome: Mapped[str] = mapped_column(String(1000), default='')      # teacher's summary after it, staff-only
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class ConsultationStudent(Base):
    __tablename__ = 'campus_consultation_students'
    __table_args__ = (UniqueConstraint('consultation_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    consultation_id: Mapped[int] = mapped_column(ForeignKey('campus_consultations.id'), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    attended: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class Assignment(Base):
    """Targeted practice or a reassessment for one student on one topic: a short MCQ set the student
    answers in the portal. before_mastery is the topic score just before it was assigned, so the
    improvement shown later is measured, not guessed."""
    __tablename__ = 'campus_assignments'
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'), index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    student_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    kind: Mapped[str] = mapped_column(String(14), default='practice')   # practice | reassessment
    title: Mapped[str] = mapped_column(String(160))
    subject: Mapped[str] = mapped_column(String(40), default='')
    topic: Mapped[str] = mapped_column(String(120), default='')
    note: Mapped[str] = mapped_column(String(600), default='')          # shown to the student
    questions: Mapped[list] = mapped_column(JSON, default=list)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[list] = mapped_column(JSON, default=list)
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total: Mapped[int] = mapped_column(Integer, default=0)
    before_mastery: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(12), default='assigned')  # assigned | submitted
    consultation_id: Mapped[int | None] = mapped_column(ForeignKey('campus_consultations.id'), nullable=True)
    request_id: Mapped[int | None] = mapped_column(ForeignKey('campus_help_requests.id'), nullable=True)
    due_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[float] = mapped_column(Float)
    submitted_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class Notification(Base):
    __tablename__ = 'notifications'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    campus_id: Mapped[int | None] = mapped_column(ForeignKey('campuses.id'), nullable=True)
    kind: Mapped[str] = mapped_column(String(24))
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(String(600), default='')
    ref_type: Mapped[str] = mapped_column(String(20), default='')      # request | consultation | assignment
    ref_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[float] = mapped_column(Float)
    read_at: Mapped[float | None] = mapped_column(Float, nullable=True)


class SharedPractice(Base):
    """A personal practice or mock result that the student chose to share with one institution.
    Personal practice stays private unless a row exists here."""
    __tablename__ = 'campus_shared_practice'
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    title: Mapped[str] = mapped_column(String(160))
    subject: Mapped[str] = mapped_column(String(40), default='')
    topic: Mapped[str] = mapped_column(String(120), default='')
    score: Mapped[int] = mapped_column(Integer)
    total: Mapped[int] = mapped_column(Integer)
    taken_at: Mapped[float] = mapped_column(Float)
    shared_at: Mapped[float] = mapped_column(Float)


class OfficeHour(Base):
    """One teacher offers a 30 minute interval, shared across their sections."""
    __tablename__ = 'office_hours'
    __table_args__ = (UniqueConstraint('teacher_id', 'starts_at'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'))
    teacher_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    starts_at: Mapped[int]
    request_id: Mapped[int | None] = mapped_column(nullable=True, unique=True)


class HelpAlert(Base):
    """A "স্মার্ট সতর্কতা" sent to one teacher: this student needs help in this topic, with the reason and the answers
    behind it. Made by app/help_alerts.py from the engine's numbers (mastery, wrong answers, repeated mistakes,
    score drop); the wording is a fixed Bangla template (`wording` = 'template'), never written by an AI.
    One row per teacher, student and new piece of evidence (an exam sitting or a submitted assignment)."""
    __tablename__ = 'campus_help_alerts'
    __table_args__ = (UniqueConstraint('teacher_id', 'student_id', 'source', 'source_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'), index=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    section_id: Mapped[int | None] = mapped_column(ForeignKey('campus_sections.id'), nullable=True)
    subject: Mapped[str] = mapped_column(String(40), default='')
    chapter: Mapped[str] = mapped_column(String(120), default='')
    topic: Mapped[str] = mapped_column(String(120), default='')
    score: Mapped[int] = mapped_column(Integer, default=0)
    level: Mapped[str] = mapped_column(String(12), default='watch')      # urgent | high | watch
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(String(600), default='')
    reasons: Mapped[list] = mapped_column(JSON, default=list)            # [{code, text}]
    evidence: Mapped[list] = mapped_column(JSON, default=list)           # the wrong / skipped answers behind it
    other_topics: Mapped[list] = mapped_column(JSON, default=list)       # other weak topics of the same student
    source: Mapped[str] = mapped_column(String(14), default='exam')      # exam | practice | reassessment
    source_id: Mapped[int] = mapped_column(Integer)
    wording: Mapped[str] = mapped_column(String(12), default='template')  # template | ai (ai is off; see alert_wording.py)
    status: Mapped[str] = mapped_column(String(10), default='open')      # open | done
    created_at: Mapped[float] = mapped_column(Float)
    done_at: Mapped[float | None] = mapped_column(Float, nullable=True)
