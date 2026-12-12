"""Find exercise questions in the OCR'd NCTB books that Bondhu's solvers can solve, and save them with chapter and page.

    python -m tools.build_book_questions        ->  data/book_questions_candidates.json

OCR noise is filtered out (odd characters, very short or very long pieces, anything the solvers don't
recognize), but a solver can still misread a sentence. So these are only candidates: each one was checked
by hand and the correct ones were copied into data/book_questions.json by tools/curate_book_questions.py.
"Give me a question from the book" picks only from that checked list.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import solvers  # noqa: E402

BOOKS = ["nctb_math_bn", "nctb_math_en", "nctb_physics_bn", "nctb_physics_en", "nctb_chemistry_bn", "nctb_chemistry_en"]
ASK = re.compile(r"(\?|find|calculate|determine|solve|what is|how (much|many)|কত|নির্ণয়|নির্ণয়|সমাধান|বের কর|হিসাব কর)", re.I)
GOOD_CHARS = re.compile(r"[A-Za-z0-9ঀ-৿\s.,;:?!()=+\-−×÷*/^%°'\"’।²³√π<>≤≥]")
ITEM_SPLIT = re.compile(r"(?:(?<=[।?!.])\s+)|(?:\s(?=(?:\d{1,2}|[০-৯]{1,2})[.।)]\s))|(?:\s(?=\(?[কখগঘabcd]\)\s))")


def clean_ratio(s: str) -> float:
    return sum(bool(GOOD_CHARS.match(ch)) for ch in s) / max(1, len(s))


NOT_A_QUESTION = re.compile(r"(solution|example|answer|scenario|work:|do yourself|সমাধান|উদাহরণ|উত্তর|কাজ|উদ্দীপক|নিচের কোনটি|প্রমাণ|দেখাও|show that|prove|"
                            r"\||[@®»©]|\bZ[A-Z]|\b[a-z]\?|\s[?:;]\s|_)", re.I)


def tidy(piece: str) -> bool:
    """A whole, readable question: starts like a sentence, one question mark at most (at the end), no OCR junk."""
    if NOT_A_QUESTION.search(piece) or "?" in piece[:-1]:
        return False
    if not re.match(r"[A-Zঀ-৿]", piece) or not re.search(r"[?।.]$", piece):
        return False
    return clean_ratio(piece) > 0.985


def candidates(text: str):
    """Pieces of one to three sentences that end in a question."""
    parts = [p.strip() for p in ITEM_SPLIT.split(text) if p and p.strip()]
    for i, p in enumerate(parts):
        for j in range(max(0, i - 2), i + 1):
            piece = " ".join(parts[j:i + 1]).strip()
            piece = re.sub(r"^\(?(?:\d{1,2}|[০-৯]{1,2}|[কখগঘabcd])[.।)]\s*", "", piece)
            if 30 <= len(piece) <= 260 and ASK.search(p) and re.search(r"[0-9০-৯]", piece) and tidy(piece):
                yield piece


def main():
    out, seen = [], set()
    for name in BOOKS:
        f = ROOT / "data" / f"{name}.json"
        if not f.exists():
            continue
        found = 0
        for ch in json.loads(f.read_text(encoding="utf-8")):
            for q in candidates(ch["text"]):
                key = re.sub(r"\s+", " ", q.lower())
                if key in seen:
                    continue
                seen.add(key)
                res = solvers.solve(q)
                if not res or not res.steps or res.type_id in ("arithmetic", "simplify", "factorise", "scientific_form", "statistics"):
                    continue
                if re.search(r"\(unit|^0\b|= 0 |^π|^x$", res.answer_en) or len(res.answer_en) > 80:
                    continue  # answers that show the text was misread
                sv = solvers.REGISTRY[res.type_id]
                if sv.subject != ch["subject"]:
                    continue  # a physics sentence "solved" by a math type is usually a misread
                out.append({"text": q, "subject": ch["subject"], "language": ch["language"], "book": ch["book"],
                            "chapter_no": ch["chapter_no"], "chapter": ch["chapter"], "chapter_en": ch.get("chapter_en"),
                            "page": ch["page"], "type": res.type_id, "answer_en": res.answer_en})
                found += 1
        print(f"{name}: {found}")
    (ROOT / "data" / "book_questions_candidates.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("total", len(out))


if __name__ == "__main__":
    main()
