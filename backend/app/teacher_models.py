"""Database models for the Bondhu Teacher Management & Academic Intervention ecosystem.

Supports:
- Independent teacher profiles (TeacherProfile) with permanent Bondhu Teacher IDs (BND-TCH-XXXXXX)
- Bidirectional connections by account handle and historical invitation records
- Private tuition batches (TeacherBatch, BatchMembership)
- Institutional teacher invitations (InstitutionTeacherInvite)
- Teacher-owned question bank with versioning (TeacherQuestion)
- Private/batch examinations, sittings, and CQ rubric grading (TeacherExam, TeacherExamAssignment, TeacherSitting, TeacherCqAnswer)
- Homework & submissions (TeacherHomework, HomeworkSubmission)
- Class routines & attendance (TeacherClassSession, TeacherAttendance)
- Independent teacher-student inbox, consultations, targeted practice & reassessments
- Sensitive access & permission audit logs (AuditLog)
"""
from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class TeacherProfile(Base):
    __tablename__ = "teacher_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    teacher_code: Mapped[str] = mapped_column(String(24), unique=True, index=True)  # e.g. BND-TCH-7P2X81
    teacher_type: Mapped[str] = mapped_column(String(20), default="individual")      # individual | institutional | both
    email: Mapped[str] = mapped_column(String(120), default="")
    subjects: Mapped[list] = mapped_column(JSON, default=list)        # ["math", "physics"]
    qualifications: Mapped[str] = mapped_column(String(300), default="")
    experience_years: Mapped[int] = mapped_column(Integer, default=0)
    levels: Mapped[list] = mapped_column(JSON, default=list)          # ["SSC", "HSC"]
    classes: Mapped[list] = mapped_column(JSON, default=list)         # [9, 10, 11, 12]
    medium: Mapped[str] = mapped_column(String(12), default="bn")     # bn | en | both
    avatar_url: Mapped[str] = mapped_column(String(500), default="")
    bio: Mapped[str] = mapped_column(Text, default="")
    affiliations_note: Mapped[str] = mapped_column(String(300), default="")
    verification_status: Mapped[str] = mapped_column(String(20), default="unverified")  # unverified | pending | verified
    plan: Mapped[str] = mapped_column(String(20), default="free")     # free | basic | pro
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherBatch(Base):
    __tablename__ = "teacher_batches"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    subject: Mapped[str] = mapped_column(String(40), default="")
    level: Mapped[str] = mapped_column(String(12), default="SSC")     # SSC | HSC
    paper: Mapped[str] = mapped_column(String(20), default="")        # "" | 1 | 2
    schedule: Mapped[str] = mapped_column(String(240), default="")
    archived: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class BatchMembership(Base):
    __tablename__ = "teacher_batch_members"
    __table_args__ = (UniqueConstraint("batch_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("teacher_batches.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="active")  # active | removed
    joined_at: Mapped[float] = mapped_column(Float)


class TeacherInviteCode(Base):
    """Historical records referenced by connections made before username lookup."""
    __tablename__ = "teacher_invite_codes"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_batches.id"), nullable=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    kind: Mapped[str] = mapped_column(String(20), default="teacher")   # teacher | batch
    subjects: Mapped[list] = mapped_column(JSON, default=list)
    max_uses: Mapped[int] = mapped_column(Integer, default=1)          # 1 = single-use, >1 = batch/multi
    uses_count: Mapped[int] = mapped_column(Integer, default=0)
    expires_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherStudentConnection(Base):
    __tablename__ = "teacher_student_connections"
    __table_args__ = (UniqueConstraint("teacher_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    subjects: Mapped[list] = mapped_column(JSON, default=list)         # authorized subjects only
    # pending_student (teacher invited student) | pending_teacher (student requested) | active | rejected | revoked
    status: Mapped[str] = mapped_column(String(20), default="pending_student")
    initiated_by: Mapped[str] = mapped_column(String(16), default="teacher")  # teacher | student | code
    invite_code_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_invite_codes.id"), nullable=True)
    pending_batch_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_batches.id"), nullable=True)
    sharing_prefs: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "subject_perf": True,
            "personal_mock": False,
            "personal_practice": False,
            "institutional_results": False,
        },
    )
    guardian_consent: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[str] = mapped_column(String(300), default="")
    created_at: Mapped[float] = mapped_column(Float)
    decided_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class InstitutionTeacherInvite(Base):
    __tablename__ = "campus_teacher_invites"
    id: Mapped[int] = mapped_column(primary_key=True)
    campus_id: Mapped[int] = mapped_column(ForeignKey("campuses.id"), index=True)
    invited_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    teacher_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    invite_code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    assignments: Mapped[list] = mapped_column(JSON, default=list)      # [{section_id, subject, paper, is_class_teacher}]
    status: Mapped[str] = mapped_column(String(16), default="pending")  # pending | accepted | rejected | revoked
    created_at: Mapped[float] = mapped_column(Float)
    decided_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherQuestion(Base):
    __tablename__ = "teacher_questions"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    campus_id: Mapped[int | None] = mapped_column(ForeignKey("campuses.id"), nullable=True, index=True)
    folder: Mapped[str] = mapped_column(String(80), default="General")
    kind: Mapped[str] = mapped_column(String(20), default="mcq")       # mcq | cq | short | numeric | theory | diagram | graph | reaction | passage
    subject: Mapped[str] = mapped_column(String(40), default="math")
    level: Mapped[str] = mapped_column(String(12), default="SSC")
    paper: Mapped[str] = mapped_column(String(20), default="")
    chapter: Mapped[str] = mapped_column(String(120), default="")
    chapter_no: Mapped[int | None] = mapped_column(Integer, nullable=True)
    topic: Mapped[str] = mapped_column(String(120), default="")
    subtopic: Mapped[str] = mapped_column(String(120), default="")
    question_type: Mapped[str] = mapped_column(String(120), default="")
    difficulty: Mapped[str] = mapped_column(String(16), default="medium")  # easy | medium | hard
    marks: Mapped[float] = mapped_column(Float, default=1.0)
    negative_marks: Mapped[float] = mapped_column(Float, default=0.0)
    text: Mapped[str] = mapped_column(Text)
    stimulus: Mapped[str] = mapped_column(Text, default="")
    options: Mapped[list] = mapped_column(JSON, default=list)
    correct: Mapped[int] = mapped_column(Integer, default=0)
    parts: Mapped[list] = mapped_column(JSON, default=list)            # CQ parts ক/খ/গ/ঘ
    concept: Mapped[str] = mapped_column(Text, default="")
    solution: Mapped[str] = mapped_column(Text, default="")
    book_ref: Mapped[str] = mapped_column(String(300), default="")
    image_data: Mapped[str] = mapped_column(Text, default="")
    distractors: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(16), default="active")  # draft | active | archived
    version: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[float] = mapped_column(Float)
    updated_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherExam(Base):
    __tablename__ = "teacher_exams"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(160))
    exam_type: Mapped[str] = mapped_column(String(24), default="mcq")  # mcq | cq | mixed | short | quiz | diagnostic | remedial | reassessment | model | full_syllabus
    subject: Mapped[str] = mapped_column(String(40), default="math")
    level: Mapped[str] = mapped_column(String(12), default="SSC")
    paper: Mapped[str] = mapped_column(String(20), default="")
    chapter: Mapped[str] = mapped_column(String(120), default="")
    topic: Mapped[str] = mapped_column(String(120), default="")
    subtopic: Mapped[str] = mapped_column(String(120), default="")
    difficulty: Mapped[str] = mapped_column(String(16), default="medium")
    total_marks: Mapped[float] = mapped_column(Float, default=10.0)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=20)
    opens_at: Mapped[float] = mapped_column(Float)
    closes_at: Mapped[float] = mapped_column(Float)
    randomize_questions: Mapped[bool] = mapped_column(Boolean, default=False)
    randomize_options: Mapped[bool] = mapped_column(Boolean, default=False)
    negative_marking: Mapped[float] = mapped_column(Float, default=0.0)
    retake_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    release_after: Mapped[str] = mapped_column(String(12), default="submit")  # submit | close | manual
    show_solutions: Mapped[bool] = mapped_column(Boolean, default=True)
    status: Mapped[str] = mapped_column(String(20), default="active")  # draft | scheduled | active | closed | archived
    questions: Mapped[list] = mapped_column(JSON, default=list)        # immutable snapshot per exam
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherExamAssignment(Base):
    __tablename__ = "teacher_exam_assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey("teacher_exams.id"), index=True)
    student_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_batches.id"), nullable=True, index=True)


class TeacherSitting(Base):
    __tablename__ = "teacher_sittings"
    __table_args__ = (UniqueConstraint("exam_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey("teacher_exams.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    started_at: Mapped[float] = mapped_column(Float)
    deadline: Mapped[float] = mapped_column(Float)
    submitted_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[list] = mapped_column(JSON, default=list)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    max_score: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(24), default="in_progress")  # in_progress | submitted | awaiting_evaluation | evaluated
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherCqAnswer(Base):
    __tablename__ = "teacher_cq_answers"
    __table_args__ = (UniqueConstraint("sitting_id", "question_index", "part"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    sitting_id: Mapped[int] = mapped_column(ForeignKey("teacher_sittings.id"), index=True)
    question_index: Mapped[int]
    part: Mapped[str] = mapped_column(String(8))
    text: Mapped[str] = mapped_column(Text, default="")
    teacher_marks: Mapped[float | None] = mapped_column(Float, nullable=True)
    feedback: Mapped[str] = mapped_column(String(1000), default="")
    marked_at: Mapped[float | None] = mapped_column(Float, nullable=True)


class TeacherHomework(Base):
    __tablename__ = "teacher_homework"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    campus_id: Mapped[int | None] = mapped_column(ForeignKey("campuses.id"), nullable=True, index=True)
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_batches.id"), nullable=True, index=True)
    student_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(160))
    subject: Mapped[str] = mapped_column(String(40), default="")
    topic: Mapped[str] = mapped_column(String(120), default="")
    instructions: Mapped[str] = mapped_column(Text, default="")
    questions: Mapped[list] = mapped_column(JSON, default=list)
    due_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class HomeworkSubmission(Base):
    __tablename__ = "teacher_homework_submissions"
    __table_args__ = (UniqueConstraint("homework_id", "student_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    homework_id: Mapped[int] = mapped_column(ForeignKey("teacher_homework.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    content: Mapped[str] = mapped_column(Text, default="")
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(16), default="submitted")  # submitted | late | evaluated
    marks: Mapped[float | None] = mapped_column(Float, nullable=True)
    feedback: Mapped[str] = mapped_column(String(1000), default="")
    submitted_at: Mapped[float] = mapped_column(Float)
    evaluated_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherClassSession(Base):
    __tablename__ = "teacher_routines"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    campus_id: Mapped[int | None] = mapped_column(ForeignKey("campuses.id"), nullable=True)
    batch_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_batches.id"), nullable=True)
    student_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(160))
    subject: Mapped[str] = mapped_column(String(40), default="")
    day_of_week: Mapped[str] = mapped_column(String(16), default="")   # Sat..Fri or "" for one-off
    date_str: Mapped[str] = mapped_column(String(10), default="")      # YYYY-MM-DD
    start_time: Mapped[str] = mapped_column(String(10), default="17:00")
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60)
    location: Mapped[str] = mapped_column(String(240), default="")
    status: Mapped[str] = mapped_column(String(16), default="scheduled")  # scheduled | cancelled | completed
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherAttendance(Base):
    __tablename__ = "teacher_attendance"
    __table_args__ = (UniqueConstraint("teacher_id", "student_id", "day", "batch_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    batch_id: Mapped[int] = mapped_column(Integer, default=0)          # 0 = individual session
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    day: Mapped[str] = mapped_column(String(10))                       # YYYY-MM-DD
    status: Mapped[str] = mapped_column(String(12))                    # present | absent | late
    note: Mapped[str] = mapped_column(String(200), default="")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherHelpRequest(Base):
    __tablename__ = "teacher_help_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    scope: Mapped[str] = mapped_column(String(16), default="question")  # exam | subject | chapter | topic | question | cq_part
    exam_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_exams.id"), nullable=True)
    sitting_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_sittings.id"), nullable=True)
    question_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    part: Mapped[str] = mapped_column(String(8), default="")
    subject: Mapped[str] = mapped_column(String(40), default="")
    chapter: Mapped[str] = mapped_column(String(120), default="")
    topic: Mapped[str] = mapped_column(String(120), default="")
    reasons: Mapped[list] = mapped_column(JSON, default=list)
    wants: Mapped[list] = mapped_column(JSON, default=list)
    note: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(24), default="new")
    created_at: Mapped[float] = mapped_column(Float)
    updated_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherHelpMessage(Base):
    __tablename__ = "teacher_help_messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("teacher_help_requests.id"), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    role: Mapped[str] = mapped_column(String(12))                      # student | teacher
    kind: Mapped[str] = mapped_column(String(16), default="message")   # message | explanation | material | status
    body: Mapped[str] = mapped_column(Text)
    link: Mapped[str] = mapped_column(String(300), default="")
    private: Mapped[bool] = mapped_column(Boolean, default=False)      # True = teacher-only observation
    read_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[float] = mapped_column(Float)


class TeacherConsultation(Base):
    __tablename__ = "teacher_consultations"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(12), default="individual")  # individual | group
    mode: Mapped[str] = mapped_column(String(10), default="online")      # physical | online
    subject: Mapped[str] = mapped_column(String(40), default="")
    topic: Mapped[str] = mapped_column(String(120), default="")
    starts_at: Mapped[float] = mapped_column(Float)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30)
    location: Mapped[str] = mapped_column(String(300), default="")
    instructions: Mapped[str] = mapped_column(String(1000), default="")
    private_note: Mapped[str] = mapped_column(String(1000), default="")
    status: Mapped[str] = mapped_column(String(16), default="scheduled")  # scheduled | completed | cancelled
    request_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_help_requests.id"), nullable=True)
    proactive: Mapped[bool] = mapped_column(Boolean, default=False)
    outcome: Mapped[str] = mapped_column(String(1000), default="")
    created_at: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class TeacherConsultationStudent(Base):
    __tablename__ = "teacher_consultation_students"
    __table_args__ = (UniqueConstraint("consultation_id", "user_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    consultation_id: Mapped[int] = mapped_column(ForeignKey("teacher_consultations.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    student_ack: Mapped[str] = mapped_column(String(24), default="pending")  # pending | confirmed | reschedule_requested
    student_note: Mapped[str] = mapped_column(String(300), default="")
    attended: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class TeacherAssignment(Base):
    __tablename__ = "teacher_assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(16), default="practice")  # practice | reassessment
    title: Mapped[str] = mapped_column(String(160))
    subject: Mapped[str] = mapped_column(String(40), default="")
    topic: Mapped[str] = mapped_column(String(120), default="")
    note: Mapped[str] = mapped_column(String(600), default="")
    questions: Mapped[list] = mapped_column(JSON, default=list)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[list] = mapped_column(JSON, default=list)
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total: Mapped[int] = mapped_column(Integer, default=0)
    before_mastery: Mapped[int | None] = mapped_column(Integer, nullable=True)
    consultation_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_consultations.id"), nullable=True)
    request_id: Mapped[int | None] = mapped_column(ForeignKey("teacher_help_requests.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="assigned")  # assigned | submitted
    due_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[float] = mapped_column(Float)
    submitted_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    action: Mapped[str] = mapped_column(String(60))
    target_type: Mapped[str] = mapped_column(String(40), default="")
    target_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    detail: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[float] = mapped_column(Float)
