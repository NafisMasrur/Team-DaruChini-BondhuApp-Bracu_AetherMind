"""Load topics, questions and NCTB demo passages from data/*.json. Safe to run again: it upserts.

    python -m app.seed            # load data
    python -m app.seed --embed    # also compute embeddings (needs LLM_PROVIDER=gemini)
"""
import json
import sys
from pathlib import Path

from sqlalchemy import select

from . import hsc_books, llm
from .db import Base, SessionLocal, engine
from .models import NctbChunk, Question, Topic

DATA = Path(__file__).resolve().parent.parent / "data"
# nctb_math_*.json: passages OCR'd from the NCTB Math 9-10 books (Bangla and English versions), with printed page numbers.
# nctb_demo.json: short notes for the other subjects, written by the team, until those books are added.
PASSAGE_FILES = [
    "nctb_math_bn.json", "nctb_math_en.json",
    "nctb_physics_bn.json", "nctb_physics_en.json",
    "nctb_chemistry_bn.json", "nctb_chemistry_en.json",
    "nctb_demo.json",
    "hsc_physics_1_bn.json", "hsc_physics_2_bn.json",
    "hsc_chemistry_1_bn.json", "hsc_chemistry_2_bn.json",
    "hsc_higher_math_1_bn.json", "hsc_higher_math_2_bn.json",
]


def load(embed: bool = False) -> dict:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        for t in json.loads((DATA / "topics.json").read_text("utf-8")):
            db.merge(Topic(**t))
        for q in json.loads((DATA / "questions.json").read_text("utf-8")):
            db.merge(Question(**q))
        existing = {(c.chapter, c.page, c.text[:80]) for c in db.scalars(select(NctbChunk))}
        for name in PASSAGE_FILES:
            path = DATA / name
            if not path.exists():
                continue
            for c in json.loads(path.read_text("utf-8")):
                key = (c["chapter"], c.get("page"), c["text"][:80])
                if key not in existing:
                    existing.add(key)
                    db.add(NctbChunk(**c))
        hsc_books.seed_hsc_chunks(db)
        db.commit()
        if embed:
            for c in db.scalars(select(NctbChunk).where(NctbChunk.embedding.is_(None))):
                c.embedding = llm.embed(c.text + " " + c.keywords)
            db.commit()
        return {"topics": db.query(Topic).count(), "questions": db.query(Question).count(),
                "chunks": db.query(NctbChunk).count()}


if __name__ == "__main__":
    print(load(embed="--embed" in sys.argv))
