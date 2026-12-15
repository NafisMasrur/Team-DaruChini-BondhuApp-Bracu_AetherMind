"""Bondhu tutor layer: turns a SymPy-checked answer into teaching, and the student's own practice into a study list.

Nothing here decides an answer. Every number shown comes from the solver (or from a new solver run on a twin
question), every fact about board papers comes from importance.py, and every mastery number comes from the
student's own answers. The AI provider, when there is one, may only reword sentences (llm.rewrite_friendly);
without an API key every part below still works.

    exam_layout     the answer laid out the way a board examiner expects: given, to find, formula, working, answer
    step_reasons    one short "why this step" line per solver step
    twin            a fresh practice question of the same type with new numbers, solved by the same solver
    mistakes        the usual mistakes for this problem type, written by hand
    recommend       what to study next: weakest chapters first, weighted by how often the board asks them
"""
import re
from datetime import date
from functools import lru_cache

from . import importance, planner, solvers, understand
from .textutil import to_bn_digits

# ---------- why each step ----------
_REASONS = [  # (pattern on the step text, Bangla, English)
    (r"^(দেওয়া আছে|দেয়া আছে|given)", "প্রশ্নের সংখ্যাগুলো নাম ও এককসহ আলাদা করে লেখা, যাতে কোনটা কী তা গুলিয়ে না যায়।",
     "Write each number with its name and unit so nothing gets mixed up."),
    (r"^(নির্ণেয়|to find|find)", "আগে ঠিক করা কী বের করতে হবে, তাহলে কোন সূত্র লাগবে বোঝা যায়।",
     "Decide what is asked first; that tells you which formula to use."),
    (r"^(সূত্র|formula)", "এই সূত্রটাই দেওয়া রাশি আর নির্ণেয় রাশিকে জোড়ে।", "This formula links what is given to what is asked."),
    (r"(উৎপাদক|factor)", "উৎপাদকে ভাঙলে প্রতিটি উৎপাদক শূন্য ধরে মূল পাওয়া যায়।", "Once factored, set each factor to zero to get the roots."),
    (r"(বাম পক্ষে আনি|সব পদ|bring all terms|one side)", "সব পদ এক পাশে আনলে সমীকরণটা = ০ আকারে আসে।",
     "Moving every term to one side gives the form ... = 0."),
    (r"(যাচাই|check|verify)", "উত্তরটা আবার বসিয়ে মিলিয়ে দেখা, এতে ভুল ধরা পড়ে।", "Put the answer back in to check it."),
    (r"(ত্রিভুজ আঁকো|draw|চিত্র আঁকো)", "ছবি আঁকলে কোন বাহু লম্ব, কোনটা ভূমি তা পরিষ্কার হয়।",
     "A sketch shows which side is the height and which is the base."),
    (r"(মান বসিয়ে|substitut|putting the values|বসিয়ে)", "এবার সংখ্যাগুলো সূত্রে বসিয়ে হিসাব।", "Now put the numbers into the formula."),
    (r"^(∴|অতএব|so,|hence|সমাধান:)", "শেষ লাইনে এককসহ উত্তর। পরীক্ষায় একক না লিখলে নম্বর কাটা যায়।",
     "The last line gives the answer with its unit; examiners cut marks for a missing unit."),
]


def step_reasons(steps: list[str], lang: str) -> list[dict]:
    out = []
    for i, s in enumerate(steps):
        why = None
        for pat, bn, en in _REASONS:
            if re.search(pat, s.strip(), re.I):
                why = bn if lang == "bn" else en
                break
        if why is None and i == len(steps) - 1 and len(steps) > 1:
            why = _REASONS[-1][1] if lang == "bn" else _REASONS[-1][2]
        out.append({"step": s, "why": why})
    return out


# ---------- the answer in board-exam layout ----------
def exam_layout(text: str, steps: list[str], answer: str, lang: str) -> dict | None:
    try:
        u = understand.understand(text)
    except Exception:
        return None
    bn = lang == "bn"
    given = [f"{g[('name_bn' if bn else 'name_en')]}{(' ' + g['symbol']) if g.get('symbol') else ''} = "
             f"{to_bn_digits(g['value']) if bn else g['value']} {g['unit']}".strip()
             for g in u.get("given", []) if g.get("why") != "not_used"]
    find = u.get("find") or {}
    find_txt = (find.get("name_bn" if bn else "name_en") or "") + (f" {find['symbol']}" if find.get("symbol") else "")
    working = [s for s in steps if not re.match(r"^(দেওয়া আছে|দেয়া আছে|given|নির্ণেয়|to find|সূত্র|formula)", s.strip(), re.I)]
    if not given and not u.get("expression"):
        return None
    return {
        "given": given or ([u["expression"]] if u.get("expression") else []),
        "find": find_txt or None, "formula": u.get("formula"), "working": working, "answer": answer,
        "tip": ("পরীক্ষার খাতায় এই ক্রমেই লেখো: প্রদত্ত → নির্ণেয় → সূত্র → সমাধান → উত্তর (এককসহ)।" if bn else
                "In the exam script write it in this order: given → to find → formula → working → answer with unit."),
    }


# ---------- a twin question with new numbers ----------
_ANGLES = [30, 45, 60]


def _new_value(v: str, unit: str, k: int, after: str = "") -> str | None:
    try:
        x = float(v.replace(",", ""))
    except ValueError:
        return None
    if unit in ("°",) or "deg" in unit or re.match(r"\s*(°|deg|ডিগ্রি|degree)", after, re.I):
        options = [a for a in _ANGLES if a != x]
        return str(options[k % len(options)])
    if x == 0:
        return None
    factor = (2, 3, 1.5)[k % 3]
    y = x * factor
    return str(int(y)) if float(y).is_integer() else f"{y:.1f}"


def twin(text: str, type_id: str, lang: str) -> dict | None:
    """Same problem type, new numbers; the solver must solve it again or no twin is offered."""
    from .textutil import to_ascii_digits
    plain = to_ascii_digits(text)
    given = understand.editable(plain)
    if not given:
        return None
    for k in range(3):
        new, changed = plain, 0
        for g in sorted(given, key=lambda g: -g["start"]):
            nv = _new_value(g["value"], g.get("unit") or "", k + changed, plain[g["end"]:g["end"] + 12])
            if nv is None or g["value"] == "0":
                continue
            new = new[:g["start"]] + nv + new[g["end"]:]
            changed += 1
        if not changed or new == plain:
            continue
        try:
            res = solvers.solve_rules(new)
        except Exception:
            res = None
        if res is not None and res.type_id == type_id:
            d = res.to_dict(lang)
            return {"question": new, "answer": d["answer"], "verified_by": "SymPy",
                    "note": ("একই ধরনের, নতুন সংখ্যা। আগে নিজে করো, তারপর উত্তর মিলিয়ে নাও।" if lang == "bn" else
                             "Same type, new numbers. Try it yourself first, then check the answer.")}
    return None


# ---------- usual mistakes, by problem type or subject (written by hand) ----------
MISTAKES = {
    "height_distance": [("লম্ব আর ভূমি দেখলে tan, অতিভুজ থাকলে sin বা cos — উল্টে ফেলো না।",
                         "Height with base means tan; with the hypotenuse use sin or cos. Don't swap them."),
                        ("ক্যালকুলেটর degree মোডে আছে কিনা দেখো।", "Check the calculator is in degree mode.")],
    "equation_one_var": [("পক্ষান্তরে চিহ্ন বদলাতে ভুলো না।", "When a term changes side, its sign changes."),
                         ("দুটি মূলই লেখো, আর একটা বসিয়ে যাচাই করো।", "Write both roots and check one by putting it back.")],
    "phy_motion": [("একক মিলিয়ে নাও: km/h থাকলে আগে m/s এ রূপান্তর (× 5/18)।", "Match units: change km/h to m/s first (× 5/18)."),
                   ("থেমে যাওয়া মানে শেষবেগ v = 0, ত্বরণ ঋণাত্মক।", "Coming to rest means v = 0 and the acceleration is negative.")],
    "phy_network": [("সমান্তরালে 1/R যোগ হয়, শেষে উল্টে R বের করতে ভুলো না।", "In parallel you add 1/R; remember to flip it at the end."),
                    ("শ্রেণিতে রোধ সরাসরি যোগ হয়।", "In series the resistances simply add.")],
}
SUBJECT_MISTAKES = {
    "physics": [("প্রতিটি রাশি SI এককে নিয়ে তারপর সূত্রে বসাও।", "Convert every quantity to SI units before using the formula."),
                ("উত্তরের সাথে একক লেখো।", "Write the unit with the answer.")],
    "chemistry": [("মোল হিসাবে আণবিক ভর ঠিকমতো যোগ করো (যেমন H₂O = 18)।", "Add up the molar mass carefully (H₂O = 18)."),
                  ("সমীকরণ সমতা করা আছে কিনা আগে দেখো।", "Check the equation is balanced first.")],
    "math": [("প্রতিটি ধাপে চিহ্ন (+/−) মিলিয়ে নাও।", "Check the sign (+/−) at every step.")],
}


def mistakes(type_id: str | None, subject: str | None, lang: str) -> list[str]:
    rows = MISTAKES.get(type_id or "") or SUBJECT_MISTAKES.get(subject or "", [])
    return [bn if lang == "bn" else en for bn, en in rows]


def for_solved(text: str, type_id: str, subject: str, chapter_no: int | None, steps: list[str], answer: str,
               lang: str) -> dict:
    """The tutor block for a solved math or numerical answer."""
    return {
        "exam_layout": exam_layout(text, steps, answer, lang),
        "step_reasons": step_reasons(steps, lang),
        "twin": twin(text, type_id, lang),
        "mistakes": mistakes(type_id, subject, lang),
        "importance": importance.chapter(subject, chapter_no),
    }


# ---------- what to study next ----------
def recommend(history: list[dict], chapters: list[dict], days_left: int | None = None, k: int = 3,
              lang: str = "bn") -> list[dict]:
    """history: [{chapter: "physics-2", correct, total}] from the student's own practice (summed per chapter).
    chapters: [{chapter, subject, no, name_bn, name_en}] the syllabus to choose from.
    Mastery is (correct + 1) / (total + 2), so one lucky answer can't mark a chapter strong. A chapter with no
    practice yet only comes up if the board asks it a lot. Each pick says why, in plain words."""
    seen: dict[str, dict] = {}
    for h in history:
        key = h.get("chapter")
        if not key:
            continue
        s = seen.setdefault(key, {"correct": 0, "total": 0})
        s["correct"] += max(0, int(h.get("correct", 0)))
        s["total"] += max(0, int(h.get("total", 0)))
    bn = lang == "bn"
    picks = []
    for c in chapters:
        imp = importance.chapter(c["subject"], c["no"])
        w = imp["weight"] if imp else 1.0
        s = seen.get(c["chapter"])
        if s and s["total"]:
            m = (s["correct"] + 1) / (s["total"] + 2)
            if m >= 0.8 and s["total"] >= 5:
                continue
            score = planner.score(m, w, days_left)
            acc = round(100 * s["correct"] / s["total"])
            why = (f"তোমার অনুশীলনে {to_bn_digits(s['total'])}টির মধ্যে {to_bn_digits(s['correct'])}টি ঠিক ({to_bn_digits(acc)}%)।"
                   if bn else f"You got {s['correct']} of {s['total']} right in practice ({acc}%).")
            status = "weak" if m < 0.55 else "learning"
        elif imp and imp["level"] == "high":
            m, score = None, planner.score(0.5, w, days_left) * 0.9
            why = "এখনো অনুশীলন করোনি।" if bn else "Not practised yet."
            status = "not_started"
        else:
            continue
        if imp and imp["cq"]:
            why += " " + (imp["sentence_bn"] if bn else imp["sentence_en"])
        picks.append({**c, "mastery": None if m is None else round(m * 100), "status": status, "score": round(score, 3),
                      "why": why, "importance": imp["level"] if imp else None})
    picks.sort(key=lambda p: -p["score"])
    return picks[:k]


@lru_cache(maxsize=1)
def _syllabus() -> tuple:
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "data" / "topic_sets.json"
    try:
        sets = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ()
    return tuple({"chapter": c["key"], "subject": s["id"], "no": c["no"], "name_bn": c["name"]["bn"], "name_en": c["name"]["en"]}
                 for s in sets["subjects"] for c in s["chapters"])


def syllabus_chapters() -> list[dict]:
    return [dict(c) for c in _syllabus()]


def days_left(exam_date: str | None) -> int | None:
    return planner.days_until(exam_date, date.today())
