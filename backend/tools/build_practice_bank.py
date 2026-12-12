"""Build the topic-wise practice bank that the app's Practice / Mock test picker uses.

    python -m tools.build_practice_bank      ->  ../practice-bank.js   (run from the backend folder)

Every question comes from data that already exists in Bondhu, nothing is written by hand here except the
wrong options (distractors) and short hints for the checked NCTB book questions:
  * data/questions.json           MCQs as they are; numeric ones with a number template are expanded into
                                  every number set the template allows (each set is a real, distinct question)
  * data/book_questions.json      the hand-checked NCTB exercise questions (answers verified by the solvers,
                                  see tests/test_book_questions.py); only single-number / ratio answers become MCQs
  * the app's own practice generators (generatePracticeVariant in app.js), every number set they use
Chapter lists come from the NCTB book data (data/nctb_*_en.json), so the picker can show every chapter and
grey out the ones Bondhu has no questions for yet.

Every MCQ is validated: 4 options, all different (also after digit/space normalisation and not within 1% of
each other numerically), exactly one equal to the answer, and no template leftovers or broken characters.
A question that fails is dropped and listed in the report, never shipped.
"""
import itertools
import json
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT.parent / "practice-bank.js"

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
EN_TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


# ----------------------------------------------------------------------------------------------- subjects
SUBJECTS = [
    {"id": "math", "group": "general", "icon": "📐", "name": {"bn": "গণিত", "en": "Mathematics"}, "book": "nctb_math_en.json"},
    {"id": "physics", "group": "science", "icon": "🧲", "name": {"bn": "পদার্থবিজ্ঞান", "en": "Physics"}, "book": "nctb_physics_en.json"},
    {"id": "chemistry", "group": "science", "icon": "⚗️", "name": {"bn": "রসায়ন", "en": "Chemistry"}, "book": "nctb_chemistry_en.json"},
    {"id": "biology", "group": "science", "icon": "🌿", "name": {"bn": "জীববিজ্ঞান", "en": "Biology"}, "book": None,
     "chapters": [{"key": "biology-4", "no": 4, "name": {"bn": "জীবনীশক্তি (সালোকসংশ্লেষণ)", "en": "Bioenergetics (Photosynthesis)"}}]},
    {"id": "ict", "group": "general", "icon": "💻", "name": {"bn": "তথ্য ও যোগাযোগ প্রযুক্তি", "en": "ICT"}, "book": None,
     "chapters": [{"key": "ict-3", "no": 3, "name": {"bn": "সংখ্যা পদ্ধতি", "en": "Number Systems"}}]},
    {"id": "english", "group": "general", "icon": "🔤", "name": {"bn": "ইংরেজি", "en": "English"}, "book": None,
     "chapters": [{"key": "english-verb", "no": None, "name": {"bn": "Grammar: Right form of verbs", "en": "Grammar: Right form of verbs"}}]},
    {"id": "accounting", "group": "business", "icon": "📒", "name": {"bn": "হিসাববিজ্ঞান", "en": "Accounting"}, "book": None,
     "chapters": [{"key": "accounting-2", "no": 2, "name": {"bn": "হিসাব সমীকরণ", "en": "Accounting Equation"}}]},
]

# Chapters that the app's mastery map already tracks (state.chapters / generatePracticeVariant kinds).
LEGACY = {"math-10": "trig", "math-3": "algebra", "physics-11": "ohm", "physics-3": "force", "chemistry-5": "chemistry",
          "biology-4": "biology", "ict-3": "ict", "accounting-2": "accounting", "english-verb": "english"}

TOPIC_CHAPTER = {"math.trig.ratio": "math-9", "math.trig.height": "math-10", "math.algebra.linear": "math-5",
                 "math.mensuration": "math-16", "physics.motion": "physics-2", "physics.force": "physics-3",
                 "chem.mole": "chemistry-6", "bio.photosynthesis": "biology-4"}


def nctb_chapters(subject):
    rows = json.loads((DATA / subject["book"]).read_text(encoding="utf-8"))
    seen = {}
    for r in rows:
        no = r.get("chapter_no")
        if no and no not in seen:
            seen[no] = {"key": f"{subject['id']}-{no}", "no": no, "name": {"bn": r["chapter"], "en": r["chapter_en"]}}
    return [seen[k] for k in sorted(seen)]


# ----------------------------------------------------------------------------------------------- formatting
def fnum(x, dp=2):
    """Same idea as fmt() in app.js: integers stay integers, others are rounded and trailing zeros dropped."""
    x = round(float(x), dp)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.{dp}f}".rstrip("0").rstrip(".")


SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(mant, exp, unit):
    return f"{fnum(mant, 2)} × 10{str(exp).translate(SUP)}" + (f" {unit}" if unit else "")


def with_unit(v, unit):
    return f"{v} {unit}".strip() if unit else v


def numeric_distractors(x, dp, unit, rng, extra=()):
    """Plausible wrong numbers: the given likely-mistake values first, then scaled values."""
    cands = list(extra)
    step = max(1.0, round(abs(x) * 0.1)) if dp == 0 else None
    pool = [x * 2, x / 2, x * 1.5, x * 0.75, x * 1.25]
    if step:
        pool += [x + step, x - step, x + 2 * step]
    rng.shuffle(pool)
    cands += pool
    out = []
    for c in cands:
        if c is None or not math.isfinite(c):
            continue
        if dp == 0 and abs(c - round(c)) > 1e-9:
            continue
        lab = with_unit(fnum(c, dp), unit)
        if lab == with_unit(fnum(x, dp), unit) or lab in out:
            continue
        if abs(x) > 1e-9 and abs(c - x) / abs(x) < 0.01:
            continue
        out.append(lab)
        if len(out) == 3:
            break
    return out


# ----------------------------------------------------------------------------------------------- validation
def _norm(s):
    s = unicodedata.normalize("NFC", str(s)).translate(BN_DIGITS)
    return re.sub(r"\s+", " ", s).strip().lower()


SUP_BACK = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")


def _num(s):
    """The number an option stands for, or None when it is not a plain number (e.g. 2πr, 10011₂, a word)."""
    t = _norm(s).replace("৳", "").replace(",", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)(\s+\S+)?", t)
    if m:
        return float(m.group(1)) * 10 ** int(m.group(2).translate(SUP_BACK))
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(°|\s+[a-zΩ/²μ]+)?", t)
    return float(m.group(1)) if m else None


BROKEN = re.compile(r"[{}�]|undefined|nan\b|none\b|\bnull\b", re.I)


def validate(q):
    """Return a list of problems; empty means the MCQ is safe to ship."""
    errs = []
    opts = q.get("opts") or []
    if len(opts) != 4:
        errs.append(f"needs 4 options, has {len(opts)}")
    norm = [_norm(o) for o in opts]
    if any(not o for o in norm):
        errs.append("empty option")
    if len(set(norm)) != len(norm):
        errs.append("duplicate options")
    nums = [_num(o) for o in opts]
    for a, b in itertools.combinations([n for n in nums if n is not None], 2):
        if abs(a - b) <= 0.01 * max(abs(a), abs(b), 1e-9):
            errs.append("two options are (almost) the same number")
            break
    if sum(1 for o in norm if o == _norm(q.get("correct", ""))) != 1:
        errs.append("the answer must appear exactly once in the options")
    for lang in ("bn", "en"):
        stem = (q.get("stem") or {}).get(lang, "")
        if len(stem.strip()) < 8:
            errs.append(f"stem[{lang}] missing")
        if BROKEN.search(stem):
            errs.append(f"stem[{lang}] has template leftovers or broken characters")
    for o in opts:
        if BROKEN.search(str(o)):
            errs.append(f"option has broken text: {o!r}")
    return errs


# ----------------------------------------------------------------------------------------------- sources
def from_questions_json(report):
    out = []
    rng = random.Random(7)
    # Likely-mistake formulas per number template (the right formula with a common slip).
    wrong_exprs = {
        "b*tan(a)": ["b*sin(a)", "b*cos(a)", "b/tan(a)"],
        "l*sin(a)": ["l*cos(a)", "l*tan(a)", "l/sin(a)"],
        "(c-b)/a": ["(c+b)/a", "(c-b)*a", "c/a"],
        "l*w": ["2*(l+w)", "l+w", "l*w/2"],
        "d/t": ["d*t", "t/d*100", "d/t/2"],
        "a*t": ["a+t", "a*t*t/2", "a*t*2"],
        "m*a": ["m/a", "m+a", "m*a*2"],
    }
    fixed_opts = {  # numeric questions without a template: answer + likely slips, checked by validate()
        "th4": ["30°", "45°", "60°", "90°"],
        "al2": ["8", "1", "-8", "16"],
        "me2": ["30", "60", "16", "15"],
        "ch2": ["1", "2", "18", "0.5"],
        "ch3": ["1", "2", "44", "0.5"],
    }
    fixed_correct = {"th4": "30°"}

    def ev(expr, vals):
        env = {"sin": lambda d: math.sin(math.radians(d)), "cos": lambda d: math.cos(math.radians(d)),
               "tan": lambda d: math.tan(math.radians(d)), "__builtins__": {}}
        env.update({k: float(v) for k, v in vals.items()})
        return eval(expr, env)  # noqa: S307 - expressions are our own templates from questions.json

    for q in json.loads((DATA / "questions.json").read_text(encoding="utf-8")):
        chapter = TOPIC_CHAPTER.get(q["topic_id"])
        if not chapter:
            report["skipped"].append((q["id"], "topic not mapped to an NCTB chapter"))
            continue
        hint = {"bn": q.get("hint_bn") or "", "en": q.get("hint_en") or ""}
        tpl = q.get("template")
        if q["qtype"] == "mcq":
            out.append({"id": f"q-{q['id']}", "chapter": chapter, "src": "bank",
                        "stem": {"bn": q["text_bn"], "en": q["text_en"]}, "opts": list(q["options"]),
                        "correct": q["answer"], "hint": hint})
        elif tpl:
            names = list(tpl["params"])
            for combo in itertools.product(*(tpl["params"][n] for n in names)):
                vals = dict(zip(names, combo))
                ans = ev(tpl["expr"], vals)
                unit = tpl.get("unit", "")
                correct = with_unit(fnum(ans), unit)
                extra = []
                for w in wrong_exprs.get(tpl["expr"], []):
                    try:
                        extra.append(ev(w, vals))
                    except ZeroDivisionError:
                        pass
                opts = [correct] + numeric_distractors(ans, 2, unit, rng, extra)
                fb = {k: fnum(v) for k, v in vals.items()}
                fig = None
                if tpl["expr"] == "b*tan(a)":
                    fig = {"t": "trig", "b": vals["b"], "a": vals["a"]}
                out.append({"id": f"q-{q['id']}-" + "-".join(fb[n] for n in names), "group": f"q-{q['id']}", "chapter": chapter,
                            "src": "template", "stem": {"bn": tpl["text_bn"].format(**{k: v.translate(EN_TO_BN) for k, v in fb.items()}),
                                                        "en": tpl["text_en"].format(**fb)},
                            "opts": opts, "correct": correct, "hint": hint, "fig": fig})
        elif q["id"] in fixed_opts:
            out.append({"id": f"q-{q['id']}", "chapter": chapter, "src": "bank", "stem": {"bn": q["text_bn"], "en": q["text_en"]},
                        "opts": fixed_opts[q["id"]], "correct": fixed_correct.get(q["id"], q["answer"].translate(BN_DIGITS)), "hint": hint})
        else:
            report["skipped"].append((q["id"], "numeric question without template or checked options"))
    return out


BOOK_HINTS = [  # (match in English text, hint bn, hint en)
    ("hexagon", "সুষম ষড়ভুজ = ৬টি সমবাহু ত্রিভুজ। প্রতিটির ক্ষেত্রফল (√3/4)a²।", "A regular hexagon is 6 equilateral triangles, each (√3/4)a²."),
    ("included between", "দুই বাহু ও অন্তর্ভুক্ত কোণ জানা থাকলে ক্ষেত্রফল = ½ab sin θ।", "With two sides and the included angle, area = ½ab sin θ."),
    ("three sides", "হেরনের সূত্র: s = (a+b+c)/2, ক্ষেত্রফল = √(s(s−a)(s−b)(s−c))।", "Heron: s = (a+b+c)/2, area = √(s(s−a)(s−b)(s−c))."),
    ("natural numbers", "প্রথম n টি স্বাভাবিক সংখ্যার যোগফল = n(n+1)/2।", "Sum of the first n natural numbers = n(n+1)/2."),
    ("number of terms", "n-তম পদ = a + (n−1)d। শেষ পদ বসিয়ে n বের করো।", "Use a + (n−1)d = last term and solve for n."),
    ("12 + 24", "গুণোত্তর ধারা: r = 2, সমষ্টি = a(rⁿ − 1)/(r − 1)।", "Geometric series: r = 2, sum = a(rⁿ − 1)/(r − 1)."),
    ("term of an arithmetic", "বিজোড় সংখ্যক পদের সমষ্টি = পদসংখ্যা × মাঝের পদ। মাঝের পদটা কোনটা?", "An odd number of terms sums to (number of terms) × (middle term). Which term is in the middle?"),
    ("loss", "ক্রয়মূল্য ১০০ ধরো, তাহলে বিক্রয়মূল্য কত?", "Take the cost price as 100. What is the selling price?"),
    ("similar", "সদৃশ ত্রিভুজের ক্ষেত্রফলের অনুপাত = অনুরূপ বাহুর অনুপাতের বর্গ।", "Areas of similar triangles are in the ratio of the squares of their sides."),
    ("square root", "3.6² = 12.96 আর 3.61² ≈ 13.03। এর মাঝে খোঁজো।", "3.6² = 12.96 and 3.61² ≈ 13.03. Look in between."),
    ("ladder", "মই হলো অতিভুজ। দেওয়ালের উচ্চতা = মই × sin θ।", "The ladder is the hypotenuse. Wall height = ladder × sin θ."),
    ("moving", "দুই অবস্থান থেকে দুটি tan সমীকরণ লেখো, তারপর দূরত্ব বাদ দাও।", "Write tan for both positions, then eliminate the unknown distance."),
    ("distance of the point", "tan θ = লম্ব/ভূমি, তাই ভূমি = উচ্চতা / tan θ।", "tan θ = opposite/adjacent, so distance = height / tan θ."),
    ("angle of elevation", "tan θ = লম্ব/ভূমি, তাই উচ্চতা = দূরত্ব × tan θ।", "tan θ = opposite/adjacent, so height = distance × tan θ."),
    ("pressure", "তরলের চাপ p = hρg (পানির ঘনত্ব 1000 kg/m³, g = 9.8 m/s²)।", "Liquid pressure p = hρg (water 1000 kg/m³, g = 9.8 m/s²)."),
    ("resistance", "ওহমের সূত্র: R = V / I।", "Ohm's law: R = V / I."),
    ("kinetic energy", "গতিশক্তি E = ½mv², তাই v = √(2E/m)।", "Kinetic energy E = ½mv², so v = √(2E/m)."),
    ("capacitor", "ধারকে সঞ্চিত শক্তি W = ½CV² (1 μF = 10⁻⁶ F)।", "Energy in a capacitor W = ½CV² (1 μF = 10⁻⁶ F)."),
    ("Hydrogen", "H₂ এর মোলার ভর 2 g। STP তে ১ মোল গ্যাস = 22.4 L।", "H₂ has molar mass 2 g. 1 mol of gas at STP = 22.4 L."),
    ("mole", "STP তে ১ মোল যেকোনো গ্যাসের আয়তন 22.4 L।", "1 mol of any gas at STP takes 22.4 L."),
]


def clean_en(t):
    t = re.sub(r"^Question:\s*", "", t)
    t = t.replace("Ifthe", "If the").replace(" uF", " μF").replace("AABC: ADEF", "△ABC : △DEF")
    t = re.sub(r"\b(are|and)(\d)", r"\1 \2", t)
    t = re.sub(r"(\d)(cm)\b", r"\1 \2", t)
    t = re.sub(r"\s*\+\s*-{3}\s*\+\s*", " + ··· + ", t)
    t = re.sub(r"(\d)\+\s", r"\1 + ", t)
    return re.sub(r"\s+", " ", t).strip()


def parse_answer(ans):
    """-> (correct label, list of distractor labels) or None when the answer is not a single value."""
    a = re.sub(r"^[A-Za-z ]+?\b[a-zA-Z]\s*=\s*", "", ans.strip())  # 'pressure p = ...' -> '...'
    m = re.fullmatch(r"(\d+)\s*:\s*(\d+)", a)
    if m:
        p, q = int(m.group(1)), int(m.group(2))
        cands = [f"{q} : {p}"]
        rp, rq = math.isqrt(p), math.isqrt(q)
        if rp * rp == p and rq * rq == q:
            cands += [f"{rp} : {rq}", f"{rp ** 3} : {rq ** 3}"]
        cands += [f"{p + q} : {q}", f"{p} : {p + q}", f"{p - 1} : {q + 1}"]
        out = []
        for c in cands:
            if c != f"{p} : {q}" and c not in out:
                out.append(c)
        return f"{p} : {q}", out[:3]
    m = re.fullmatch(r"([\d.]+)\s*×\s*10\^(-?\d+)\s*(.*)", a)
    if m:
        mant, exp, unit = float(m.group(1)), int(m.group(2)), m.group(3).strip()
        d2 = mant * 2
        d2e = exp
        if d2 >= 10:
            d2, d2e = d2 / 10, exp + 1
        return sci(mant, exp, unit), [sci(mant, exp - 1, unit), sci(mant, exp + 1, unit), sci(d2, d2e, unit)]
    if "≈" in a:
        a = a.split("≈", 1)[1]
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(m|L|Ω|m/s|J|Pa|terms)?(?:\s+at STP)?\s*", a)
    if not m:
        return None
    raw, unit = m.group(1), m.group(2) or ""
    unit = "" if unit == "terms" else unit
    dp = len(raw.split(".")[1]) if "." in raw else 0
    x = float(raw)
    return with_unit(fnum(x, max(dp, 0) or 0), unit), numeric_distractors(x, dp, unit, random.Random(raw))


BOOK_NAME = {  # the 2026 NCTB Class 9-10 books the questions and pages come from
    "math": {"bn": "NCTB গণিত (৯ম-১০ম), ২০২৬", "en": "NCTB Mathematics, Classes IX-X, 2026"},
    "physics": {"bn": "NCTB পদার্থবিজ্ঞান (৯ম-১০ম), ২০২৬", "en": "NCTB Physics, Classes IX-X, 2026"},
    "chemistry": {"bn": "NCTB রসায়ন (৯ম-১০ম), ২০২৬", "en": "NCTB Chemistry, Classes IX-X, 2026"},
}


def from_book(report):
    out, seen = [], set()
    for i, q in enumerate(json.loads((DATA / "book_questions.json").read_text(encoding="utf-8"))):
        en = clean_en(q.get("text_en") or q["text"])
        if en in seen:
            continue
        seen.add(en)
        parsed = parse_answer(q["answer_en"])
        if not parsed:
            report["skipped"].append((en[:60], f"answer is not a single value ({q['answer_en']})"))
            continue
        correct, wrong = parsed
        hint = next(({"bn": b, "en": e} for k, b, e in BOOK_HINTS if k.lower() in en.lower()), None)
        if not hint:
            report["skipped"].append((en[:60], "no hint written for this type"))
            continue
        bn = (q.get("text_bn") or q["text"]).replace("··· +", "··· +")
        page_bn = q.get("page_bn") or q["page"]
        page_en = q.get("page_en") or q["page"]
        out.append({"id": f"b-{q['subject']}-{q['chapter_no']}-{i}", "chapter": f"{q['subject']}-{q['chapter_no']}", "src": "book",
                    "stem": {"bn": bn, "en": en}, "opts": [correct] + wrong, "correct": correct, "hint": hint,
                    "cite": {"bn": f"{BOOK_NAME[q['subject']]['bn']}, পৃষ্ঠা {str(page_bn).translate(EN_TO_BN)}",
                             "en": f"{BOOK_NAME[q['subject']]['en']}, p. {page_en}"}})
    return out


def from_app_generators():
    """The same number sets generatePracticeVariant() in app.js uses, so the counts match what the app can ask."""
    out = []
    for s in [{"b": 12, "a": 45}, {"b": 20, "a": 45}, {"b": 20, "a": 30}, {"b": 10, "a": 60}]:
        ans = s["b"] * math.tan(math.radians(s["a"]))
        c = f"{fnum(ans)} m"
        out.append({"id": f"g-trig-{s['b']}-{s['a']}", "group": "g-trig", "chapter": "math-10", "src": "generator",
                    "stem": {"bn": f"একটি গাছের ছায়া {s['b']} মিটার ও উন্নতি কোণ {s['a']}° হলে উচ্চতা (h) কত?".translate(EN_TO_BN),
                             "en": f"A tree casts a {s['b']} m shadow at {s['a']}° elevation. What is its height (h)?"},
                    "opts": [c, f"{fnum(s['b'] / 2)} m", f"{fnum(s['b'] * 2)} m", f"{fnum(ans + 4)} m"], "correct": c,
                    "hint": {"bn": f"হিন্ট: tan {s['a']}° = উচ্চতা / ছায়া, তাই উচ্চতা = {s['b']} × tan {s['a']}°!",
                             "en": f"Hint: tan {s['a']}° = height / shadow, so multiply {s['b']} × tan {s['a']}°!"},
                    "fig": {"t": "trig", "b": s["b"], "a": s["a"]}})
    for k in (5, 6, 7):
        ans = k * k - 2
        out.append({"id": f"g-alg-{k}", "group": "g-alg", "chapter": "math-3", "src": "generator",
                    "stem": {"bn": f"যদি a + 1/a = {k} হয়, তবে a² + 1/a² এর মান কত?", "en": f"If a + 1/a = {k}, find a² + 1/a²:"},
                    "opts": [str(ans), str(k * k), str(k * k + 2), str(ans - 2)], "correct": str(ans),
                    "hint": {"bn": f"হিন্ট: সূত্র হলো (a + 1/a)² − 2। শুধু {k} এর বর্গ করে ২ বাদ দাও!", "en": f"Hint: Use (a + 1/a)² − 2. Square {k} and subtract 2!"}})
    for s in [{"V": 12, "R": 4}, {"V": 24, "R": 6}, {"V": 15, "R": 5}]:
        ans = s["V"] / s["R"]
        c = f"{fnum(ans)} A"
        out.append({"id": f"g-ohm-{s['V']}-{s['R']}", "group": "g-ohm", "chapter": "physics-11", "src": "generator",
                    "stem": {"bn": f"{s['V']} V বিভব পার্থক্যে {s['R']} Ω রোধের মধ্য দিয়ে কত অ্যাম্পিয়ার তড়িৎ প্রবাহ (I) চলবে?",
                             "en": f"A {s['R']} Ω resistor is connected across {s['V']} V. What is the electric current (I)?"},
                    "opts": [c, f"{fnum(s['V'] * s['R'])} A", f"{fnum(ans + 2)} A", f"{fnum(max(1, ans - 1))} A"], "correct": c,
                    "hint": {"bn": f"হিন্ট: ওহমের সূত্র I = V / R। {s['V']} কে {s['R']} দিয়ে ভাগ করো!", "en": f"Hint: By Ohm’s Law I = V / R, divide {s['V']} by {s['R']}!"},
                    "fig": {"t": "ohm", "V": s["V"], "R": s["R"]}})
    for s in [{"m": 5, "F": 35, "f": 5}, {"m": 6, "F": 36, "f": 6}, {"m": 4, "F": 24, "f": 4}]:
        ans = (s["F"] - s["f"]) / s["m"]
        c = f"{fnum(ans)} m/s²"
        out.append({"id": f"g-force-{s['m']}-{s['F']}", "group": "g-force", "chapter": "physics-3", "src": "generator",
                    "stem": {"bn": f"{s['m']} কেজি ভরের বস্তুতে {s['F']} N বল ও {s['f']} N ঘর্ষণ থাকলে ত্বরণ (a) কত?",
                             "en": f"A {s['m']} kg block is pushed with {s['F']} N against {s['f']} N friction. Find acceleration (a):"},
                    "opts": [c, f"{fnum(s['F'] / s['m'])} m/s²", f"{fnum(ans + 2)} m/s²", f"{fnum(max(1, ans - 1))} m/s²"], "correct": c,
                    "hint": {"bn": f"হিন্ট: আগে ঘর্ষণ বিয়োগ করো ({s['F']} − {s['f']}), তারপর {s['m']} দিয়ে ভাগ করো!",
                             "en": f"Hint: Subtract friction ({s['F']} − {s['f']}) first, then divide by {s['m']}!"}})
    for s in [{"d": 19, "b": "10011"}, {"d": 29, "b": "11101"}, {"d": 14, "b": "1110"}]:
        c = f"{s['b']}₂"
        out.append({"id": f"g-ict-{s['d']}", "group": "g-ict", "chapter": "ict-3", "src": "generator",
                    "stem": {"bn": f"({s['d']})₁₀ দশমিক সংখ্যাটির বাইনারি (Binary) মান কত?", "en": f"Convert the decimal integer ({s['d']})₁₀ to binary (base 2):"},
                    "opts": [c, "10110₂", "11001₂", "10001₂"], "correct": c,
                    "hint": {"bn": f"হিন্ট: {s['d']}-কে বারবার ২ দিয়ে ভাগ করে ভাগশেষ নিচ থেকে ওপরে লেখো!", "en": f"Hint: Divide {s['d']} repeatedly by 2 and read remainders bottom-to-top!"}})
    for s in [{"A": 120000, "L": 45000}, {"A": 250000, "L": 90000}, {"A": 180000, "L": 55000}]:
        ans = s["A"] - s["L"]
        lab = lambda v: f"৳{v:,}"  # noqa: E731
        out.append({"id": f"g-acc-{s['A']}", "group": "g-acc", "chapter": "accounting-2", "src": "generator",
                    "stem": {"bn": f"একটি প্রতিষ্ঠানের মোট সম্পদ {s['A']:,} টাকা এবং বহির্দায় {s['L']:,} টাকা হলে মালিকানাস্বত্ব (E) কত?",
                             "en": f"A business has total Assets of Tk {s['A']:,} and Liabilities of Tk {s['L']:,}. Find Owner’s Equity (E):"},
                    "opts": [lab(ans), lab(s["A"] + s["L"]), lab(ans - 10000), lab(s["L"])], "correct": lab(ans),
                    "hint": {"bn": f"হিন্ট: হিসাব সমীকরণ A = L + E থেকে E = সম্পদ − দায়।", "en": "Hint: From A = L + E, Equity = Assets − Liabilities."}})
    out.append({"id": "g-chem-ionic", "chapter": "chemistry-5", "src": "generator",
                "stem": {"bn": "নিচের কোন যৌগটি ধাতু ও অধাতুর মধ্যে ইলেকট্রন আদান-প্রদানের মাধ্যমে আয়নিক বন্ধন গঠন করে?",
                         "en": "Which compound forms an ionic bond by transferring an electron from a metal to a non-metal?"},
                "opts": ["NaCl (Ionic)", "H₂O (Water)", "CO₂ (Carbon Dioxide)", "CH₄ (Methane)"], "correct": "NaCl (Ionic)",
                "hint": {"bn": "হিন্ট: ধাতু + অধাতু খুঁজো! Na হলো ধাতু আর Cl হলো অধাতু।", "en": "Hint: Look for Metal + Non-metal! Na is a metal and Cl is a non-metal."}})
    out.append({"id": "g-bio-o2", "chapter": "biology-4", "src": "generator",
                "stem": {"bn": "সালোকসংশ্লেষণ প্রক্রিয়ায় নির্গত অক্সিজেনের (O₂) মূল উৎস কোনটি?",
                         "en": "In photosynthesis, what is the source of the oxygen (O₂) gas released by green plants?"},
                "opts": ["H₂O (Water)", "CO₂ (Carbon Dioxide)", "Glucose (C₆H₁₂O₆)", "Nitrogen (N₂)"], "correct": "H₂O (Water)",
                "hint": {"bn": "হিন্ট: আলোক পর্যায়ে পানি (H₂O) ভেঙে অক্সিজেন মুক্ত হয়!", "en": "Hint: During the light-dependent phase, water (H₂O) is split by photolysis!"}})
    out.append({"id": "g-eng-verb", "chapter": "english-verb", "src": "generator",
                "stem": {"bn": "Choose the right form of verb: “Arad ___ (read) since 7 PM.”", "en": "Choose the right form of verb: “Arad ___ (read) since 7 PM.”"},
                "opts": ["has been reading", "is reading", "reads", "read"], "correct": "has been reading",
                "hint": {"bn": "হিন্ট: “since 7 PM” থাকায় Present Perfect Continuous (has been + V-ing) বসবে!", "en": "Hint: “since 7 PM” signals Present Perfect Continuous (has been + V-ing)!"}})
    return out


# ----------------------------------------------------------------------------------------------- build
def build():
    report = {"skipped": [], "invalid": []}
    subjects = []
    for s in SUBJECTS:
        chapters = s.get("chapters") or nctb_chapters(s)
        subjects.append({k: v for k, v in s.items() if k not in ("book", "chapters")} | {"chapters": chapters})
    keys = {c["key"] for s in subjects for c in s["chapters"]}

    questions = []
    for q in from_questions_json(report) + from_book(report) + from_app_generators():
        if q["chapter"] not in keys:
            report["skipped"].append((q["id"], f"unknown chapter {q['chapter']}"))
            continue
        errs = validate(q)
        if errs:
            report["invalid"].append((q["id"], errs))
            continue
        if LEGACY.get(q["chapter"]):
            q["legacy"] = LEGACY[q["chapter"]]
        questions.append({k: v for k, v in q.items() if v is not None})

    ids = [q["id"] for q in questions]
    assert len(ids) == len(set(ids)), "duplicate question ids"
    counts = {}
    for q in questions:
        counts[q["chapter"]] = counts.get(q["chapter"], 0) + 1
    for s in subjects:
        for c in s["chapters"]:
            c["count"] = counts.get(c["key"], 0)
        s["count"] = sum(c["count"] for c in s["chapters"])
    return {"version": 1, "subjects": subjects, "questions": questions}, report


def main():
    bank, report = build()
    js = ("// Generated by backend/tools/build_practice_bank.py from backend/data. Do not edit by hand.\n"
          "window.BONDHU_PRACTICE_BANK = " + json.dumps(bank, ensure_ascii=False, separators=(",", ":")) + ";\n")
    OUT.write_text(js, encoding="utf-8")
    print(f"wrote {OUT.name}: {len(bank['questions'])} questions")
    for s in bank["subjects"]:
        print(f"  {s['name']['en']}: {s['count']}")
        for c in s["chapters"]:
            print(f"     {'·' if c['count'] else ' '} {c['key']:<14} {c['count']:>3}  {c['name']['en']}")
    for what in ("skipped", "invalid"):
        if report[what]:
            print(f"{what}: {len(report[what])}")
            for row in report[what]:
                print("   ", *row)
    return 1 if report["invalid"] else 0


if __name__ == "__main__":
    sys.exit(main())
