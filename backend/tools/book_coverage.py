"""Type-by-type book math coverage: extract every exercise item from the OCR'd
NCTB Class 9-10 math book (Bangla + English chunks), run each through Bondhu's
solvers, and report solved/unsolved per chapter and per problem type.

    python -m tools.book_coverage   ->  data/book_coverage.json + summary

Unlike build_book_questions.py (which keeps only items solvers already solve),
this keeps everything that looks like an exercise question, so the unsolved
list is the real work queue for "solve every math in the book".
"""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import solvers  # noqa: E402

BOOKS = ["nctb_math_bn", "nctb_math_en"]
HEADER = re.compile(r"অনুশীলনী\s*[-–]?\s*[০-৯0-9]|Exercises?\s*\d", re.I)
ITEM = re.compile(r"(?:^|\s)(?:\d{1,2}|[০-৯]{1,2})[.।)]\s+")
ASK = re.compile(r"(\?|find|calculate|determine|solve|prove|show|what|how|কত|নির্ণয়|সমাধান|প্রমাণ|দেখাও|বের কর|হিসাব|লেখ|উল্লেখ)", re.I)
GOOD = re.compile(r"[A-Za-z0-9ঀ-৿\s.,;:?!()=+\\-−×÷*/^%°'\"’।²³√π<>≤≥|{}[\]]")
JUNK = re.compile(r"(@|®|»|©|\bZ[A-Z]|_\b)")


def clean_ratio(s: str) -> float:
    return sum(bool(GOOD.match(c)) for c in s) / max(1, len(s))


def exercise_items(chunks):
    """Yield (chapter_no, page, item_text) for numbered items in exercise sections.

    An exercise section starts at an অনুশীলনী/Exercise header and runs to the
    end of that chapter (exercises close each chapter in this book).
    """
    chunks = sorted(chunks, key=lambda c: c["page"])
    in_exercise_chapter = None
    for ch in chunks:
        if HEADER.search(ch["text"]):
            in_exercise_chapter = ch["chapter_no"]
        if in_exercise_chapter != ch["chapter_no"]:
            continue
        parts = ITEM.split(ch["text"])
        for part in parts[1:]:  # parts[0] is text before the first number
            item = re.sub(r"\s+", " ", part).strip()
            # Cut trailing MCQ option blocks / next-section spillover.
            item = re.split(r"\s(?:ক|খ|গ|ঘ)\)\s", item)[0].strip()
            if not (25 <= len(item) <= 420):
                continue
            if not re.search(r"[0-9০-৯]", item) or not ASK.search(item):
                continue
            if clean_ratio(item) < 0.92 or JUNK.search(item):
                continue
            yield ch["chapter_no"], ch["page"], item


def main():
    rows, seen = [], set()
    for name in BOOKS:
        f = ROOT / "data" / f"{name}.json"
        if not f.exists():
            continue
        chunks = json.loads(f.read_text(encoding="utf-8"))
        lang = "bn" if name.endswith("_bn") else "en"
        for chapter_no, page, item in exercise_items(chunks):
            key = re.sub(r"\s+", " ", item.lower())
            if key in seen:
                continue
            seen.add(key)
            try:
                res = solvers.solve(item)
            except Exception:
                res = None
            rows.append({
                "chapter_no": chapter_no, "page": page, "language": lang,
                "text": item, "solved": res is not None,
                "type": res.type_id if res else None,
                "answer_en": res.answer_en if res else None,
            })
    out = ROOT / "data" / "book_coverage.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    by_chapter = collections.defaultdict(lambda: [0, 0])
    by_type = collections.Counter()
    for r in rows:
        by_chapter[r["chapter_no"]][0] += 1
        by_chapter[r["chapter_no"]][1] += r["solved"]
        if r["type"]:
            by_type[r["type"]] += 1
    total, solved = len(rows), sum(r["solved"] for r in rows)
    print(f"exercise items extracted: {total}, solved: {solved} ({solved / max(1, total):.0%})")
    for n in sorted(by_chapter):
        t, s = by_chapter[n]
        print(f"  ch{n:>2}: {s}/{t}")
    print("types used:", dict(by_type.most_common()))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
