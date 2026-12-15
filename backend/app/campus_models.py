"""Institution records. Exams, attendance and reports stay inside one institution and never mix
with a student's personal practice history. One student account can belong to several
institutions (for example a school and a coaching centre); each sees only its own records."""
from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, inspect, text
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base


class Campus(Base):
    __tablename__ = 'campuses'
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    name: Mapped[str] = mapped_column(String(120))
    # Legacy institution-level code from the first prototype. Students now join with a
    # section code (CampusSection.code); this column is kept only so old rows stay valid.
    join_code: Mapped[str] = mapped_column(String(40), unique=True)
    access_until: Mapped[float]
    kind: Mapped[str] = mapped_column(String(20), default='school')  # school | college | coaching


class CampusStaff(Base):
    """Institution admins and teachers. The campus owner is always an admin."""
    __tablename__ = 'campus_staff'
    __table_args__ = (UniqueConstraint('campus_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    role: Mapped[str] = mapped_column(String(12))  # admin | teacher


class CampusSection(Base):
    """Class -> group -> section, e.g. Class 10 / Science / A. The secret code fixes all three."""
    __tablename__ = 'campus_sections'
    __table_args__ = (UniqueConstraint('campus_id', 'klass', 'group', 'section'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'))
    klass: Mapped[str] = mapped_column(String(20))
    group: Mapped[str] = mapped_column(String(40), default='')
    section: Mapped[str] = mapped_column(String(20))
    code: Mapped[str] = mapped_column(String(20), unique=True)
    code_active: Mapped[bool] = mapped_column(default=True)
    code_expires_at: Mapped[float | None] = mapped_column(nullable=True)


class SectionTeacher(Base):
    __tablename__ = 'campus_section_teachers'
    __table_args__ = (UniqueConstraint('section_id', 'user_id', 'subject'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    section_id: Mapped[int] = mapped_column(ForeignKey('campus_sections.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    subject: Mapped[str] = mapped_column(String(40), default='')
    paper: Mapped[str] = mapped_column(String(20), default='')
    is_class_teacher: Mapped[bool] = mapped_column(default=False)


class Enrollment(Base):
    """A student's place in one institution: pending until the institution approves it."""
    __tablename__ = 'campus_enrollments'
    __table_args__ = (UniqueConstraint('campus_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    classroom: Mapped[str] = mapped_column(String(80))  # display label, e.g. "Class 10 · Science · A"
    section_id: Mapped[int | None] = mapped_column(ForeignKey('campus_sections.id'), nullable=True)
    roll: Mapped[str] = mapped_column(String(30), default='')
    status: Mapped[str] = mapped_column(String(12), default='pending')  # pending | active | rejected
    requested_at: Mapped[float | None] = mapped_column(nullable=True)
    decided_at: Mapped[float | None] = mapped_column(nullable=True)
    decision_note: Mapped[str] = mapped_column(String(300), default='')


class CampusExam(Base):
    __tablename__ = 'campus_exams'
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'))
    title: Mapped[str] = mapped_column(String(120))
    classroom: Mapped[str] = mapped_column(String(80))
    duration_minutes: Mapped[int]
    opens_at: Mapped[float]
    closes_at: Mapped[float]
    questions: Mapped[list] = mapped_column(JSON)
    section_id: Mapped[int | None] = mapped_column(ForeignKey('campus_sections.id'), nullable=True)
    # when a student who submitted may see answers and solutions: 'close' (after the exam window, the default)
    # or 'submit' (right after their own submission, for practice tests)
    release_after: Mapped[str] = mapped_column(String(10), default='close')


class CampusSitting(Base):
    __tablename__ = 'campus_sittings'
    __table_args__ = (UniqueConstraint('exam_id', 'user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey('campus_exams.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    deadline: Mapped[float]
    submitted_at: Mapped[float | None] = mapped_column(nullable=True)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[list] = mapped_column(JSON, default=list)


class Intervention(Base):
    """Teacher follow-up for one student on one topic + question type.
    `note` is private to staff; `student_message` is what the student sees."""
    __tablename__ = 'campus_interventions'
    __table_args__ = (UniqueConstraint('campus_id', 'user_id', 'topic', 'question_type'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey('campuses.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    topic: Mapped[str] = mapped_column(String(100))
    question_type: Mapped[str] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default='open')  # open | scheduled | resolved
    note: Mapped[str] = mapped_column(String(1000), default='')
    student_message: Mapped[str] = mapped_column(String(500), default='')
    scheduled_at: Mapped[float | None] = mapped_column(nullable=True)


class RecoveryCredit(Base):
    """One free learning-help credit spent on one new question. Re-opening the same question
    is free. `slot` counts every credit the account ever spent, so a double click cannot
    spend two credits for one question."""
    __tablename__ = 'campus_recovery_credits'
    __table_args__ = (UniqueConstraint('user_id', 'slot'), UniqueConstraint('sitting_id', 'question_index'))
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    slot: Mapped[int]
    sitting_id: Mapped[int] = mapped_column(ForeignKey('campus_sittings.id'))
    question_index: Mapped[int]
    created_at: Mapped[float] = mapped_column(default=0.0)


class Attendance(Base):
    __tablename__ = 'campus_attendance'
    enrollment_id: Mapped[int] = mapped_column(ForeignKey('campus_enrollments.id'), primary_key=True)
    day: Mapped[str] = mapped_column(String(10), primary_key=True)
    status: Mapped[str] = mapped_column(String(12))


# Columns added after the first prototype. create_all() does not alter existing tables, so a
# local bondhu.db from the earlier prototype gets them here. Old enrollments become 'active'
# (they were accepted under the old rules) and keep working with their free-text classroom.
_ADDED_COLUMNS = {
    'users': [('student_code', 'VARCHAR(24)')],
    'teacher_profiles': [('teacher_type', "VARCHAR(20) NOT NULL DEFAULT 'individual'")],
    'campuses': [('kind', "VARCHAR(20) NOT NULL DEFAULT 'school'")],
    'campus_section_teachers': [('paper', "VARCHAR(20) NOT NULL DEFAULT ''"),
                                ('is_class_teacher', 'BOOLEAN NOT NULL DEFAULT 0')],
    'campus_enrollments': [('section_id', 'INTEGER'), ('roll', "VARCHAR(30) NOT NULL DEFAULT ''"),
                           ('status', "VARCHAR(12) NOT NULL DEFAULT 'active'"), ('requested_at', 'FLOAT'),
                           ('decided_at', 'FLOAT'), ('decision_note', "VARCHAR(300) NOT NULL DEFAULT ''")],
    'campus_exams': [('section_id', 'INTEGER'), ('release_after', "VARCHAR(10) NOT NULL DEFAULT 'close'")],
    'campus_interventions': [('student_message', "VARCHAR(500) NOT NULL DEFAULT ''"), ('scheduled_at', 'FLOAT')],
    'campus_recovery_credits': [('created_at', 'FLOAT NOT NULL DEFAULT 0')],
}


def upgrade_schema(engine) -> None:
    info = inspect(engine)
    tables = set(info.get_table_names())
    with engine.begin() as conn:
        for table, columns in _ADDED_COLUMNS.items():
            if table not in tables:
                continue
            have = {c['name'] for c in info.get_columns(table)}
            for name, ddl in columns:
                if name not in have:
                    conn.execute(text(f'ALTER TABLE {table} ADD COLUMN {name} {ddl}'))
