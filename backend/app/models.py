from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    pin_hash: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(80), default="")
    klass: Mapped[int] = mapped_column(Integer, default=10)  # class 9 to 12
    group: Mapped[str] = mapped_column(String(20), default="science")
    plan: Mapped[str] = mapped_column(String(10), default="free")  # free | private | family
    language: Mapped[str] = mapped_column(String(5), default="bn")
    exam_date: Mapped[str | None] = mapped_column(String(10), nullable=True)  # YYYY-MM-DD
    parent_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    student_code: Mapped[str | None] = mapped_column(String(24), unique=True, nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class AccountHandle(Base):
    """One editable public name for both roles. Relationships stay on user IDs."""
    __tablename__ = "account_handles"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    username: Mapped[str] = mapped_column(String(24), unique=True)


class Topic(Base):
    __tablename__ = "topics"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)  # e.g. "math.trig.height"
    subject: Mapped[str] = mapped_column(String(20))
    chapter: Mapped[str] = mapped_column(String(80))
    name_bn: Mapped[str] = mapped_column(String(120))
    name_en: Mapped[str] = mapped_column(String(120))
    marks_weight: Mapped[float] = mapped_column(Float, default=1.0)


class Question(Base):
    __tablename__ = "questions"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"), index=True)
    qtype: Mapped[str] = mapped_column(String(10), default="mcq")  # mcq | numeric | cq
    text_bn: Mapped[str] = mapped_column(Text)
    text_en: Mapped[str] = mapped_column(Text)
    options: Mapped[list | None] = mapped_column(JSON, nullable=True)
    answer: Mapped[str] = mapped_column(String(80))
    hint_bn: Mapped[str] = mapped_column(Text, default="")
    hint_en: Mapped[str] = mapped_column(Text, default="")
    # For numeric questions that can make fresh variations: a SymPy expression and parameter ranges.
    template: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class Attempt(Base):
    __tablename__ = "attempts"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    question_id: Mapped[str] = mapped_column(String(60))
    topic_id: Mapped[str] = mapped_column(String(40), index=True)
    source: Mapped[str] = mapped_column(String(10), default="practice")  # check | practice | plan
    answer: Mapped[str] = mapped_column(String(200), default="")
    correct: Mapped[bool] = mapped_column(Boolean, default=False)
    dont_know: Mapped[bool] = mapped_column(Boolean, default=False)
    hint_used: Mapped[bool] = mapped_column(Boolean, default=False)
    seconds: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)


class Mastery(Base):
    __tablename__ = "mastery"
    __table_args__ = (UniqueConstraint("user_id", "topic_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    topic_id: Mapped[str] = mapped_column(String(40))
    p_known: Mapped[float] = mapped_column(Float)
    first_p: Mapped[float] = mapped_column(Float)  # value after the quick check, for "moved to mastered"
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class CheckSession(Base):
    __tablename__ = "check_sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    asked: Mapped[list] = mapped_column(JSON, default=list)
    current_question: Mapped[str | None] = mapped_column(String(40), nullable=True)
    done: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Plan(Base):
    __tablename__ = "plans"
    __table_args__ = (UniqueConstraint("user_id", "date"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    date: Mapped[str] = mapped_column(String(10))
    items: Mapped[list] = mapped_column(JSON)


class NctbChunk(Base):
    __tablename__ = "nctb_chunks"
    id: Mapped[int] = mapped_column(primary_key=True)
    subject: Mapped[str] = mapped_column(String(20), index=True)
    language: Mapped[str] = mapped_column(String(5), default="bn", index=True)
    book: Mapped[str] = mapped_column(String(120))
    klass: Mapped[str] = mapped_column(String(10))
    chapter_no: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    chapter: Mapped[str] = mapped_column(String(120))
    chapter_en: Mapped[str | None] = mapped_column(String(120), nullable=True)
    page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    text: Mapped[str] = mapped_column(Text)
    keywords: Mapped[str] = mapped_column(Text, default="")  # extra search terms, incl. Banglish
    verified: Mapped[bool] = mapped_column(Boolean, default=False)  # True once checked against the printed book
    source_type: Mapped[str] = mapped_column(String(10), default="written")  # ocr = scanned from the book; written = team notes
    embedding: Mapped[list | None] = mapped_column(JSON, nullable=True)


class Doubt(Base):
    __tablename__ = "doubts"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    question_text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(10))
    kind: Mapped[str] = mapped_column(String(20))  # math | passage | fallback
    answer: Mapped[dict] = mapped_column(JSON)
    source_chunk_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    flagged: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
