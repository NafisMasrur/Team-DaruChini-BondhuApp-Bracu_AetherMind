"""Board-question importance, read from data/board_importance.json (built by tools/build_board_importance.py).

Every number is a real count of creative questions in real SSC board papers, by the chapter tag the publisher
printed. Subjects without such tags are reported as not counted, never guessed.
"""
import json
from functools import lru_cache
from pathlib import Path

from .textutil import to_bn_digits

DATA = Path(__file__).resolve().parents[1] / "data" / "board_importance.json"
LEVEL_BN = {"high": "বেশি গুরুত্বপূর্ণ", "medium": "মাঝারি গুরুত্ব", "low": "কম এসেছে", "none": "আসেনি"}
LEVEL_EN = {"high": "High importance", "medium": "Medium importance", "low": "Rarely asked", "none": "Not asked"}
WEIGHT = {"high": 1.5, "medium": 1.2, "low": 1.0, "none": 0.9}   # used by the study recommender; unknown = 1.0
SUBJECT_ALIASES = {"chem": "chemistry", "phy": "physics"}


@lru_cache(maxsize=1)
def data() -> dict:
    try:
        return json.loads(DATA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"subjects": {}, "not_counted": []}


def chapter(subject: str | None, no: int | None) -> dict | None:
    """The importance row of one chapter with a ready sentence, or None when that subject was not counted."""
    if not subject or no is None:
        return None
    s = data()["subjects"].get(SUBJECT_ALIASES.get(subject, subject))
    if not s:
        return None
    row = next((r for r in s["chapters"] if r["no"] == int(no)), None)
    if row is None:
        return None
    src = s["source"]
    years = ", ".join(str(y) for y in src["years"])
    nb, total = len(s["boards"]), s["total_cq"]
    if row["cq"]:
        bn = (f"বোর্ড প্রশ্নে এই অধ্যায়: {src['level']} {to_bn_digits(years)}-এ {to_bn_digits(nb)}টি বোর্ডের মধ্যে "
              f"{to_bn_digits(row['board_count'])}টিতে, মোট {to_bn_digits(row['cq'])}টি সৃজনশীল প্রশ্ন "
              f"({to_bn_digits(total)}টির মধ্যে)।")
        en = (f"In board papers: {src['level']} {years}, {row['board_count']} of {nb} boards asked it, "
              f"{row['cq']} of {total} creative questions.")
    else:
        bn = f"{src['level']} {to_bn_digits(years)}-এর {to_bn_digits(nb)}টি বোর্ডের সৃজনশীল প্রশ্নে এই অধ্যায় আসেনি।"
        en = f"Not asked in the creative questions of {nb} boards in {src['level']} {years}."
    return {**row, "label_bn": LEVEL_BN[row["level"]], "label_en": LEVEL_EN[row["level"]], "sentence_bn": bn,
            "sentence_en": en, "source": src, "board_total": nb, "weight": WEIGHT[row["level"]]}


def weight(subject: str | None, no: int | None) -> float:
    row = chapter(subject, no)
    return row["weight"] if row else 1.0


def summary() -> dict:
    """Everything, ranked per subject, for GET /importance."""
    d = data()
    return {"method_bn": d.get("method_bn"), "method_en": d.get("method_en"), "levels": d.get("levels"),
            "subjects": d["subjects"], "not_counted": d.get("not_counted", [])}
