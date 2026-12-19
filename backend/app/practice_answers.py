"""Exact references to the public practice sets. Never read institutional exams.

Retain signs, decimal points, units, case, subscripts, powers and every number.
A near match must go to the actual solvers, never a cached answer key.
"""
import json
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from . import creative
from .textutil import to_ascii_digits

DATA = Path(__file__).resolve().parents[1] / "data" / "topic_sets.json"
OPTION = re.compile(r"(?<!\S)[\[(]?([কখগঘa-dA-D])[\]).।:]\s*")
NEEDS_OPTIONS = re.compile(r"নিচের|নিম্নের|নিম্নলিখিত|কোনটি|which (?:of the )?following", re.I)


def key(text: str) -> str:
    text = unicodedata.normalize("NFC", to_ascii_digits(text))
    return " ".join(text.replace("−", "-").split()).rstrip("?। ")


@lru_cache(maxsize=1)
def index():
    """Build one immutable-by-convention index of the bundled learning material."""
    try:
        data = json.loads(DATA.read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {}, {}
    mcq, cq = defaultdict(list), defaultdict(list)
    for row in data["mcq"]:
        for stem in row["stem"].values():
            if stem:
                mcq[key(stem)].append(row)
    for row in data["cq"]:
        signature = (key(row["stem"]), *(key(part["q"]) for part in row["parts"]))
        cq[signature].append(row)
    return dict(mcq), dict(cq)


def _source(row: dict, lang: str, verified: bool) -> dict:
    subject, chapter = row["chapter"].rsplit("-", 1)
    return {"subject": subject, "chapter_no": int(chapter), "source_type": "practice_set",
            "language": lang, "verified": verified, "item_id": row["id"],
            "reference": row.get("cite", {}).get(lang) or row.get("cite", {}).get("bn")}


def _answer(row: dict, answer: str, steps: list[str], lang: str, verified: bool) -> dict:
    source = _source(row, lang, verified)
    return {"kind": "passage", "subject": source["subject"], "answer": answer,
            "steps": list(steps), "reply_language": lang, "source": source, "ai_written": False,
            "from_book_scan": False, "can_report": True}


def _options(text: str):
    matches = list(OPTION.finditer(text))
    for alphabet in ("কখগঘ", "abcd"):
        marks = [m for m in matches if m[1].lower() in alphabet]
        if "".join(m[1].lower() for m in marks) == alphabet:
            stops = [m.start() for m in marks[1:]] + [len(text)]
            return text[:marks[0].start()], sorted(key(text[m.end():end]) for m, end in zip(marks, stops))
    return text, None


def lookup(text: str, lang: str) -> dict | None:
    mcq, cq = index()
    stem, choices = _options(text)
    rows = mcq.get(key(stem))
    if rows:
        if choices is not None:
            rows = [row for row in rows if sorted(map(key, row["opts"])) == choices]
        elif NEEDS_OPTIONS.search(stem) or len({row["correct"] for row in rows}) != 1:
            return {"kind": "fallback", "reply_language": lang, "source": None, "examples": [],
                    "answer": ("প্রশ্নের সঙ্গে চারটি বিকল্প (ক), (খ), (গ), (ঘ) লিখে দাও।" if lang == "bn"
                               else "Include all four options, labelled (a), (b), (c), (d), with the question.")}
        if not rows or len({row["correct"] for row in rows}) != 1:
            return None
        row = rows[0]
        # For a bare book question prefer the existing calculator and dynamic
        # steps. An explicit MCQ with choices can use the practice solution.
        if row["src"] in ("book", "bank", "template", "generator") and choices is None:
            return None
        hint = row["hint"].get(lang) or row["hint"].get("bn")
        steps = row["steps"] or ([hint] if hint else [])
        return _answer(row, str(row["correct"]), steps, lang, row["verified"])
    parts = creative.split(text)
    if parts:
        stem, questions = parts
        many = cq.get((key(stem), *(key(q) for _, q in questions)), [])
        if len(many) == 1:
            row = many[0]
            out = []
            for (label, question), part in zip(questions, row["parts"]):
                lines = part["a"]
                if not lines:
                    return None
                solution = _answer(row, lines[-1], lines[:-1], lang, part["src"] == "computed")
                out.append({"part": label, "question": question, **solution})
            return {"kind": "creative", "stem": stem, "definitions": creative.definitions(stem),
                    "reply_language": lang, "parts": out}
    return None
