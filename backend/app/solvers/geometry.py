"""Chapters 6, 8, 9, 10, 16: numerical geometry, trigonometry, heights and distances, mensuration."""
import math
import re

import sympy as sp

from .. import mathcheck
from .base import Result, Solver, Step, bn, clean, has, math_spans, num, numbers, parse, register, show
from ..textutil import to_ascii_digits

TRIG_WORDS = ("sin", "cos", "tan", "cot", "sec", "cosec")


# ================================================================ Ch 9: value of a trig expression

def _rec_trig_value(text: str):
    t = clean(text).lower()
    if "θ" in text or not re.search(r"(sin|cos|tan|cot|sec|cosec)\s*\^?\s*2?\s*\(?\s*\d+", t):
        return None
    if mathcheck.parse_trig_problem(text):
        return None
    spans = [x for x in math_spans(text, variables="") if re.search(r"sin|cos|tan|cot|sec|cosec", x) and "=" not in x]
    return {"expression": max(spans, key=len)} if spans else None


EXACT = {0: ("0", "1", "0"), 30: ("1/2", "√3/2", "1/√3"), 45: ("1/√2", "1/√2", "1"), 60: ("√3/2", "1/2", "√3"), 90: ("1", "0", "অসংজ্ঞায়িত / undefined")}


def _solve_trig_value(p: dict) -> Result:
    e = parse(p["expression"], "", degrees=True)
    v = sp.nsimplify(sp.simplify(e))
    angles = sorted({int(a) for a in re.findall(r"(?:sin|cos|tan|cot|sec|cosec)\s*\^?\s*2?\s*\(?\s*(\d+)", clean(p["expression"]).lower())})
    steps = [Step(bn(f"রাশি: {p['expression']}"), f"Expression: {p['expression']}")]
    for a in angles:
        if a in EXACT:
            s, c, tn = EXACT[a]
            steps.append(Step(bn(f"sin{a}° = {s}, cos{a}° = {c}, tan{a}° = {tn}"), f"sin{a}° = {s}, cos{a}° = {c}, tan{a}° = {tn}"))
    steps.append(Step("মানগুলো বসিয়ে সরল করি।", "Substitute the values and simplify."))
    steps.append(Step(bn(f"উত্তর: {num(v)}"), f"Answer: {num(v)}"))
    return Result("trig_value", num(v), bn(num(v)), steps, "৩০°, ৪৫°, ৬০° এর sin, cos, tan এর মানগুলো মনে করো।",
                  "Recall sin, cos and tan of 30°, 45° and 60°.", v)


register(Solver("trig_value", 9, "ত্রিকোণমিতিক রাশির মান", "Value of a trigonometric expression", {"expression": "expression with angles in degrees, e.g. 'sin^2(30) + cos^2(60)'"},
                _rec_trig_value, _solve_trig_value, ["sin^2 30 + cos^2 60 er man koto?", "Find tan45 + 2 sin30 cos60"]))


# ================================================================ Ch 9: one ratio given, find the others

def _rec_trig_ratio(text: str):
    t = clean(text).lower().replace("θ", "a")
    if re.search(r"\d\s*(sin|cos|tan|cot|sec|cosec)\s*\^?\s*2?\s*a", t) or re.search(r"(sin|cos|tan|cot|sec|cosec)\s*\^\s*2", t):
        return None
    if has(text, "find θ", "find theta", "find the angle", "solve", "সমাধান", "θ কত", "θ এর মান"):
        return None
    m = re.search(r"(?<![0-9])(sin|cos|tan|cot|sec|cosec)\s*a\s*=\s*(\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?|sqrt\s*\(?\d+\)?(?:\s*/\s*\d+)?)", t)
    if m and not re.search(r"=\s*0\s*$", t):
        return {"ratio": m.group(1), "value": m.group(2)}
    return None


def _solve_trig_ratio(p: dict) -> Result:
    v = parse(p["value"], "")
    fn = p["ratio"]
    # Build a right triangle (opposite, adjacent, hypotenuse) with the given ratio.
    num_, den = sp.fraction(sp.nsimplify(v))
    o, a, h = sp.symbols("o a h", positive=True)
    rel = {"sin": (o, h), "cos": (a, h), "tan": (o, a), "cot": (a, o), "sec": (h, a), "cosec": (h, o)}[fn]
    known = {rel[0]: num_, rel[1]: den}
    side_names = {o: ("লম্ব", "opposite"), a: ("ভূমি", "adjacent"), h: ("অতিভুজ", "hypotenuse")}
    missing = ({o, a, h} - set(known)).pop()
    if missing == h:
        val = sp.sqrt(known[o] ** 2 + known[a] ** 2)
    else:
        other = (set(known) - {h}).pop()
        if known[h] ** 2 - known[other] ** 2 <= 0:
            raise ValueError("impossible ratio")
        val = sp.sqrt(known[h] ** 2 - known[other] ** 2)
    known[missing] = sp.simplify(val)
    O, A, H = known[o], known[a], known[h]
    res = {"sin": O / H, "cos": A / H, "tan": O / A, "cot": A / O, "sec": H / A, "cosec": H / O}
    res = {k: sp.radsimp(sp.nsimplify(vv)) for k, vv in res.items()}
    steps = [Step(bn(f"{fn}A = {show(v)}, তাই {side_names[rel[0]][0]} = {show(num_)}, {side_names[rel[1]][0]} = {show(den)} ধরি।"),
                  f"{fn}A = {show(v)}, so take {side_names[rel[1]][1]} = {show(den)} and {side_names[rel[0]][1]} = {show(num_)}."),
             Step(bn(f"পিথাগোরাস: {side_names[missing][0]} = {show(known[missing])}"), f"Pythagoras: {side_names[missing][1]} = {show(known[missing])}")]
    ans = ", ".join(f"{k}A = {show(vv)}" for k, vv in res.items() if k != fn)
    steps.append(Step(bn(ans), ans))
    return Result("trig_ratios_from_one", ans, bn(ans), steps, "একটা সমকোণী ত্রিভুজ আঁকো, বাহু দুটি বসাও, তৃতীয়টা পিথাগোরাস দিয়ে বের করো।",
                  "Draw a right triangle, label the two sides, find the third with Pythagoras.", res)


register(Solver("trig_ratios_from_one", 9, "একটি অনুপাত থেকে অন্যগুলো", "Other ratios from one given ratio", {"ratio": "sin/cos/tan/cot/sec/cosec", "value": "its value, e.g. '3/5'"},
                _rec_trig_ratio, _solve_trig_ratio, ["sinA = 3/5 hole cosA o tanA koto?", "If tanθ = 4/3, find the other ratios"]))


# ================================================================ Ch 9: trig equations (0° to 90°)

def _rec_trig_eq(text: str):
    t = clean(text).lower().replace("θ", "a")
    if not re.search(r"(sin|cos|tan|cot|sec|cosec)\s*\^?\s*2?\s*a", t) or "=" not in t:
        return None
    t = re.sub(r"(sin|cos|tan|cot|sec|cosec)\s*a\b", r"\1(a)", t)
    for x in math_spans(t, variables="a"):
        if "=" in x and re.search(r"sin|cos|tan|cot|sec|cosec", x) and not x.rstrip().endswith("="):
            return {"equation": x}
    return None


def _solve_trig_eq(p: dict) -> Result:
    L, R = p["equation"].split("=", 1)
    a = sp.Symbol("a")
    rad = sp.Symbol("r")
    conv = lambda s: parse(re.sub(r"(sin|cos|tan|cot|sec|cosec)\s*a\b", r"\1(a)", s), "a").subs(a, rad)
    eq = sp.Eq(conv(L), conv(R))
    sols = []
    for deg in range(0, 91):
        try:
            lv, rv = complex(eq.lhs.subs(rad, sp.pi * deg / 180).evalf()), complex(eq.rhs.subs(rad, sp.pi * deg / 180).evalf())
            if abs(lv - rv) < 1e-9:
                sols.append(deg)
        except (TypeError, ZeroDivisionError, ValueError):
            continue
    steps = [Step(bn(f"সমীকরণ: {p['equation'].replace('a', 'θ')}, যেখানে 0° ≤ θ ≤ 90°"), f"Equation: {p['equation'].replace('a', 'θ')}, with 0° ≤ θ ≤ 90°"),
             Step("একটি ত্রিকোণমিতিক অনুপাতে প্রকাশ করে আদর্শ কোণের মানের সাথে মিলাই।", "Rewrite it in one ratio and match a standard angle's value.")]
    ans = ", ".join(f"θ = {d}°" for d in sols) if sols else "0° থেকে 90° এর মধ্যে সমাধান নেই"
    steps.append(Step(bn(ans), ans if sols else "No solution between 0° and 90°"))
    return Result("trig_equation", ans if sols else "No solution in 0° to 90°", bn(ans), steps,
                  "sin²θ = 1 − cos²θ বা sec²θ = 1 + tan²θ ব্যবহার করে একটি অনুপাতে আনো।",
                  "Use sin²θ = 1 − cos²θ or sec²θ = 1 + tan²θ to get one ratio.", sols)


register(Solver("trig_equation", 9, "ত্রিকোণমিতিক সমীকরণ", "Trigonometric equations", {"equation": "equation in θ (write θ as a), e.g. '2 sin a = 1'"},
                _rec_trig_eq, _solve_trig_eq, ["2sinθ = 1 হলে θ = ?", "Solve 2cos^2 θ = 1 + sin θ"]))


# ================================================================ Ch 10: heights and distances

def _rec_height(text: str):
    two = _two_angle(text)
    if two:
        return two
    parsed = mathcheck.parse_trig_problem(text)
    return {"knowns": parsed[0], "unknown": parsed[1]} if parsed else None


def _two_angle(text: str):
    t = to_ascii_digits(text).lower()
    angles = re.findall(r"(\d+(?:\.\d+)?)\s*(?:°|deg|ডিগ্রি|degree)", t)
    if len(angles) == 2 and has(text, "towards", "closer", "এগিয়ে", "এগিয়ে", "agiye", "moves", "walk", "হেঁটে", "সরে"):
        d = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", re.sub(r"\d+(?:\.\d+)?\s*(?:°|deg|ডিগ্রি|degree)", "", t))]
        if d:
            a1, a2 = sorted(float(a) for a in angles)
            return {"two_angles": [a1, a2], "distance": d[0]}
    return None


def _solve_height(p: dict) -> Result:
    if "two_angles" in p:
        a1, a2 = p["two_angles"]
        d = p["distance"]
        t1, t2 = sp.tan(sp.pi * sp.nsimplify(a1) / 180), sp.tan(sp.pi * sp.nsimplify(a2) / 180)
        h = sp.nsimplify(sp.simplify(d * t1 * t2 / (t2 - t1)))
        steps = [Step(bn(f"ধরি উচ্চতা h, দ্বিতীয় বিন্দু থেকে দূরত্ব x। কোণ {a2:g}° (কাছে) ও {a1:g}° (দূরে)।"),
                      f"Let the height be h and the distance from the nearer point be x. Angles: {a2:g}° (near), {a1:g}° (far)."),
                 Step(bn(f"কাছের বিন্দু থেকে: tan{a2:g}° = h/x, তাই x = h/tan{a2:g}°"), f"From the near point: tan{a2:g}° = h/x, so x = h/tan{a2:g}°"),
                 Step(bn(f"দূরের বিন্দু থেকে: tan{a1:g}° = h/(x + {d:g})"), f"From the far point: tan{a1:g}° = h/(x + {d:g})"),
                 Step(bn(f"x বসিয়ে সমাধান করি: h = {d:g} × tan{a1:g}° × tan{a2:g}° / (tan{a2:g}° − tan{a1:g}°)"),
                      f"Substitute x and solve: h = {d:g} × tan{a1:g}° × tan{a2:g}° / (tan{a2:g}° − tan{a1:g}°)"),
                 Step(bn(f"h = {num(h)} মিটার"), f"h = {num(h)} m")]
        return Result("height_distance", f"{num(h)} m", bn(f"{num(h)} মিটার"), steps, "দুটো সমকোণী ত্রিভুজ, একই উচ্চতা। দুটো tan সমীকরণ লেখো।",
                      "Two right triangles share the same height. Write a tan equation for each.", float(h))
    sol = mathcheck.solve_trig(p["knowns"], p["unknown"])
    if sol is None:
        raise ValueError("can't solve")
    steps = [Step(b, e) for b, e in zip(sol.steps_bn, sol.steps_en)]
    return Result("height_distance", sol.answer_text("en"), sol.answer_text("bn"), steps, sol.hint_bn, sol.hint_en, sol.answer)


register(Solver("height_distance", 10, "দূরত্ব ও উচ্চতা", "Heights and distances",
                {"knowns": "dict with any two of angle (degrees), height, base, hyp", "unknown": "height | base | hyp | angle",
                 "two_angles": "optional [smaller angle, larger angle] for 'moves closer' problems", "distance": "distance moved"},
                _rec_height, _solve_height, ["chaya 30 m, kon 60 degree, uchchota koto?",
                                             "From a point the angle of elevation of a tower is 30°. After walking 20 m towards it, the angle is 60°. Find the height."]))


# ================================================================ Ch 6/8: Pythagoras and polygon angles

def _rec_pyth(text: str):
    if not has(text, "right", "সমকোণী", "pythag", "পিথাগোরাস", "somokoni", "hypotenuse", "অতিভুজ"):
        return None
    stripped = re.sub(r"triangle|সমকোণী|সমকোণ|right[- ]angled", "", text.lower())
    if has(stripped, "angle", "কোণ", "°", "degree", "ডিগ্রি", "area", "ক্ষেত্রফল", "perimeter", "পরিসীমা"):
        return None
    ns = numbers(text)
    if len(ns) == 2:
        want_hyp = not has(text, "hypotenuse is", "অতিভুজ " + "", "hyp =") or has(text, "find the hypotenuse", "অতিভুজ কত", "otivuj koto")
        low = to_ascii_digits(text).lower()
        hyp_given = re.search(r"(hypotenuse|অতিভুজ|otivuj)\D{0,15}(\d+(?:\.\d+)?)", low)
        if hyp_given:
            h = float(hyp_given.group(2))
            other = [n for n in ns if n != h] or [ns[0]]
            return {"hyp": h, "leg": other[0]}
        return {"legs": ns}
    return None


def _solve_pyth(p: dict) -> Result:
    if "legs" in p:
        a, b = [sp.nsimplify(v) for v in p["legs"]]
        c = sp.sqrt(a**2 + b**2)
        steps = [Step("পিথাগোরাসের উপপাদ্য: অতিভুজ² = লম্ব² + ভূমি²", "Pythagoras: hypotenuse² = opposite² + adjacent²"),
                 Step(bn(f"অতিভুজ² = {show(a)}² + {show(b)}² = {show(a**2 + b**2)}"), f"hypotenuse² = {show(a)}² + {show(b)}² = {show(a**2 + b**2)}"),
                 Step(bn(f"অতিভুজ = {num(c)}"), f"hypotenuse = {num(c)}")]
        return Result("pythagoras", num(c), bn(num(c)), steps, "সবচেয়ে বড় বাহু অতিভুজ।", "The longest side is the hypotenuse.", float(c))
    h, l = sp.nsimplify(p["hyp"]), sp.nsimplify(p["leg"])
    o = sp.sqrt(h**2 - l**2)
    steps = [Step("পিথাগোরাসের উপপাদ্য: অতিভুজ² = লম্ব² + ভূমি²", "Pythagoras: hypotenuse² = opposite² + adjacent²"),
             Step(bn(f"অন্য বাহু² = {show(h)}² − {show(l)}² = {show(h**2 - l**2)}"), f"other side² = {show(h)}² − {show(l)}² = {show(h**2 - l**2)}"),
             Step(bn(f"অন্য বাহু = {num(o)}"), f"other side = {num(o)}")]
    return Result("pythagoras", num(o), bn(num(o)), steps, "অতিভুজ থেকে বিয়োগ করো।", "Subtract from the hypotenuse squared.", float(o))


register(Solver("pythagoras", 6, "পিথাগোরাসের উপপাদ্য", "Pythagoras' theorem", {"legs": "two shorter sides (to find the hypotenuse)", "hyp": "hypotenuse if given", "leg": "the known shorter side"},
                _rec_pyth, _solve_pyth, ["সমকোণী ত্রিভুজের দুই বাহু ৬ ও ৮ সেমি, অতিভুজ কত?", "A right triangle has hypotenuse 13 and one side 5. Find the other side."]))


def _rec_polygon(text: str):
    if not has(text, "polygon", "বহুভুজ", "bohubhuj", "-sided", "বাহুবিশিষ্ট", "interior angle", "অন্তঃকোণ", "exterior angle", "বহিঃকোণ"):
        return None
    ns = numbers(text)
    if not ns:
        names = {"triangle": 3, "ত্রিভুজ": 3, "quadrilateral": 4, "চতুর্ভুজ": 4, "pentagon": 5, "পঞ্চভুজ": 5, "hexagon": 6, "ষড়ভুজ": 6,
                 "heptagon": 7, "সপ্তভুজ": 7, "octagon": 8, "অষ্টভুজ": 8, "nonagon": 9, "decagon": 10, "দশভুজ": 10}
        n = next((v for k, v in names.items() if k in text.lower()), None)
        return {"sides": n} if n else None
    if has(text, "each exterior angle is", "প্রতিটি বহিঃকোণ", "exterior angle is"):
        return {"exterior": ns[0]}
    return {"sides": int(ns[0])}


def _solve_polygon(p: dict) -> Result:
    if "exterior" in p:
        n = 360 / p["exterior"]
        steps = [Step("সুষম বহুভুজের বহিঃকোণগুলোর যোগফল = 360°", "The exterior angles of a polygon add up to 360°"),
                 Step(bn(f"বাহুর সংখ্যা = 360° ÷ {p['exterior']:g}° = {n:g}"), f"Number of sides = 360° ÷ {p['exterior']:g}° = {n:g}")]
        return Result("polygon_angles", f"{n:g} sides", bn(f"{n:g}টি বাহু"), steps, "বহিঃকোণের যোগফল সবসময় ৩৬০°।", "Exterior angles always total 360°.", n)
    n = p["sides"]
    total = (n - 2) * 180
    steps = [Step("n বাহুবিশিষ্ট বহুভুজের অন্তঃকোণগুলোর যোগফল = (n − 2) × 180°", "Sum of interior angles of an n-sided polygon = (n − 2) × 180°"),
             Step(bn(f"= ({n} − 2) × 180° = {total}°"), f"= ({n} − 2) × 180° = {total}°"),
             Step(bn(f"সুষম হলে প্রতিটি অন্তঃকোণ = {total}° ÷ {n} = {total / n:g}°, বহিঃকোণ = {360 / n:g}°"),
                  f"If regular, each interior angle = {total}° ÷ {n} = {total / n:g}°, each exterior angle = {360 / n:g}°")]
    ans = f"sum {total}°, each interior {total / n:g}°, each exterior {360 / n:g}°"
    return Result("polygon_angles", ans, bn(f"যোগফল {total}°, প্রতিটি অন্তঃকোণ {total / n:g}°, বহিঃকোণ {360 / n:g}°"), steps,
                  "বহুভুজকে ত্রিভুজে ভাগ করলে কয়টি ত্রিভুজ হয়?", "How many triangles does the polygon split into?", total)


register(Solver("polygon_angles", 6, "বহুভুজের কোণ", "Polygon angles", {"sides": "number of sides", "exterior": "each exterior angle, if given instead"},
                _rec_polygon, _solve_polygon, ["Find the sum of interior angles of an 8-sided polygon", "প্রতিটি বহিঃকোণ ৪০° হলে বহুভুজের বাহু কয়টি?"]))


# ================================================================ Ch 16: mensuration

SHAPES = {
    "cylinder": ["cylinder", "cylindrical", "বেলন", "সিলিন্ডার", "belon"],
    "cone": ["cone", "কোণক", "শঙ্কু", "konok"],
    "sphere": ["sphere", "গোলক", "golok", "ball"],
    "cuboid": ["cuboid", "আয়তাকার ঘনবস্তু", "আয়তাকার ঘনবস্তু", "box", "বাক্স", "ayatakar ghonobostu"],
    "cube": ["cube", "ঘনক", "ghonok"],
    "circle": ["circle", "বৃত্ত", "brittwo", "britto"],
    "trapezium": ["trapezium", "trapezoid", "ট্রাপিজিয়াম", "ট্রাপিজিয়াম"],
    "rhombus": ["rhombus", "রম্বস"],
    "parallelogram": ["parallelogram", "সামান্তরিক"],
    "equilateral": ["equilateral", "সমবাহু", "shombahu"],
    "triangle": ["triangle", "ত্রিভুজ", "tribhuj", "trivuj"],
    "square": ["square", "বর্গক্ষেত্র", "borgokhetro", "বর্গাকার"],
    "rectangle": ["rectangle", "আয়তক্ষেত্র", "আয়তক্ষেত্র", "ayotokhetro", "rectangular", "আয়তাকার"],
}
LABELS = {
    "radius": ["radius", "ব্যাসার্ধ", "bashardho", "r ="], "diameter": ["diameter", "ব্যাস", "bash"],
    "height": ["height", "high", "tall", "উচ্চতা", "uchchota", "h ="], "length": ["length", "দৈর্ঘ্য", "doirgho", "long"],
    "width": ["width", "breadth", "প্রস্থ", "prostho", "wide"], "side": ["side", "বাহু", "bahu"],
    "base": ["base", "ভূমি", "vumi"], "slant": ["slant", "হেলানো", "তির্যক"],
    "diag1": ["diagonal", "কর্ণ", "korno"],
}


def _labelled_numbers(text: str) -> dict:
    t = to_ascii_digits(text).lower()
    mentions = [(m.start(), lab) for lab, words in LABELS.items() for w in words for m in re.finditer(re.escape(w), t)]
    # "ব্যাসার্ধ" contains "ব্যাস": drop diameter mentions that are part of radius mentions
    rad_pos = {p for p, l in mentions if l == "radius"}
    mentions = [(p, l) for p, l in mentions if not (l == "diameter" and p in rad_pos)]
    out: dict = {}
    for m in re.finditer(r"\d+(?:\.\d+)?", t):
        free = [(abs(p - m.start()), l) for p, l in mentions if l not in out]
        if free:
            out[min(free)[1]] = float(m.group())
        elif "_unlabelled" in out:
            out.setdefault("_more", []).append(float(m.group()))
        else:
            out["_unlabelled"] = float(m.group())
    return out


_DIMENSIONS = {
    "cylinder": ("radius", "diameter", "height"),
    "cone": ("radius", "diameter", "height", "slant"),
    "sphere": ("radius", "diameter"), "circle": ("radius", "diameter"),
    "cube": ("side",), "square": ("side",), "equilateral": ("side",),
    "rectangle": ("length", "width"), "cuboid": ("length", "width", "height"),
}
_UNIT_NAMES = {
    "mm": r"mm|millimet(?:er|re)s?|মিলিমিটার|মি\.?মি\.?",
    "cm": r"cm|centimet(?:er|re)s?|সেন্টিমিটার|সে\.?\s*মি\.?",
    "km": r"km|kilomet(?:er|re)s?|কিলোমিটার|কি\.?\s*মি\.?",
    "m": r"m|met(?:er|re)s?|মিটার|মি\.?",
}
_MM = {"mm": 1, "cm": 10, "m": 1000, "km": 1000000}
_UNIT_BN = {"mm": "মিমি", "cm": "সেমি", "km": "কিমি", "m": "মি"}
_MEASURE = re.compile(
    r"(?<![\d.])(-?\d+(?:\.\d+)?)\s*(?:" +
    "|".join(f"(?P<{k}>{v})" for k, v in _UNIT_NAMES.items()) + r")?(?![a-z\d])"
)


def _read_dimensions(t: str, shape: str) -> dict | None:
    """Pair dimensions with values in their stated order, including '... respectively'.

    Distance to a label alone swaps height and radius in longer sentences like
    'height of a right circular cylinder is 10 cm and radius of the base is 7 cm'.
    Only use this path when all measurements have a corresponding dimension.
    """
    if shape not in _DIMENSIONS:
        return None
    t = to_ascii_digits(t).lower().replace("−", "-")
    t = re.sub(r"slant height|তির্যক উচ্চতা", "slant", t)
    t = re.sub(r"\b([rh])\s*=", r"\1 =", t)
    t = re.sub(r"ব্যাসার্ধ", "radius", t)
    tokens = list(_MEASURE.finditer(t))
    if not tokens or len(tokens) > 3:
        return None
    labels = []
    for key in _DIMENSIONS[shape]:
        for word in LABELS[key]:
            for m in re.finditer(r"(?<![a-z])" + re.escape(word) + r"(?![a-z])", t):
                labels.append((m.start(), key))
    ordered = list(dict.fromkeys(label for _, label in sorted(labels)))
    if len(ordered) != len(tokens) or {"radius", "diameter"} <= set(ordered):
        return None
    units = {m.lastgroup for m in tokens if m.lastgroup}
    if len(units) > 1 and any(not m.lastgroup for m in tokens):
        return None
    unit = min(units, key=_MM.get) if units else None
    values = {}
    for label, token in zip(ordered, tokens):
        v = sp.Rational(token[1])
        if token.lastgroup:
            v *= sp.Rational(_MM[token.lastgroup], _MM[unit])
        values[label] = v
    return {"values": values, "unit": unit}


def _measure_targets(text: str, shape: str) -> list[str]:
    """Identify requested quantities, keeping surface area distinct from base area."""
    targets = []
    if shape in ("cylinder", "cone", "sphere", "cube", "cuboid"):
        if has(text, "volume", "আয়তন", "আয়তন", "ayoton", "capacity", "ধারণক্ষমতা"):
            targets.append("volume")
        curved = r"(?:curved|lateral)\s+(?:surface(?: area)?|area)|বক্রতল(?:ের)?(?: ক্ষেত্রফল)?|পার্শ্বতল(?:ের)?(?: ক্ষেত্রফল)?"
        if re.search(curved, text):
            targets.append("curved")
            text = re.sub(curved, "", text)
        if has(text, "surface", "তলের ক্ষেত্রফল", "পৃষ্ঠ", "talar", "সমগ্রতল"):
            targets.append("surface")
    elif shape in ("circle", "rectangle", "square", "equilateral", "triangle"):
        if has(text, "area", "ক্ষেত্রফল", "khetrofol"):
            targets.append("area")
        if has(text, "perimeter", "circumference", "পরিসীমা", "পরিধি", "porishima", "poridhi"):
            targets.append("perimeter")
    if shape in ("rectangle", "square", "cube", "cuboid") and has(text, "diagonal", "কর্ণ", "korno"):
        targets.append("diagonal")
    return targets


def _rec_mensuration(text: str):
    low = text.lower()
    shape = next((s for s, words in SHAPES.items() if any(w in low for w in words)), None)
    if shape is None or (shape == "triangle" and _rec_pyth(text)):
        return None
    if has(text, "স্ক্রু গজ", "ভার্নিয়ার", "স্লাইড ক্যালিপার্স", "অর্ধবৃত্তস্থ", "বৃত্তস্থ", "জ্যা", "chord", "∠", "°",
           "পরাবৃত্ত", "উপবৃত্ত", "অধিবৃত্ত", "parabola", "ellipse", "hyperbola", "parabritto", "porabritto",
           "upobritto", "odhibritto", "upokendro", "niyamok", "utkendrikota",
           "উপকেন্দ্র", "উৎকেন্দ্রিকতা", "নিয়ামক", "শীর্ষবিন্দু", "focus", "directrix", "eccentricity", "arc", "বৃত্তচাপ", "subtended", "revolving", "ঘোরালে"):
        return None
    if re.search(r"\b[xy]\s*(?:square|squared)\b", low):
        return None
    if shape == "sphere" and has(text, "velocity", "speed", "acceleration", "momentum", "force", "kinetic", "potential",
                                 "throw", "thrown", "bounce", "wall", "m/s", "km/h", "newton", "বেগ", "ত্বরণ", "ভরবেগ", "নিক্ষেপ") and not has(
        text, "radius", "diameter", "volume", "surface", "area", "ব্যাসার্ধ", "ব্যাস", "আয়তন", "ক্ষেত্রফল"
    ):
        return None
    if re.search(r"x\s*(?:\^2|²)\s*[+-]\s*y\s*(?:\^2|²)|y\s*(?:\^2|²)\s*=|x\s*(?:\^2|²)\s*=", low):
        return None
    if shape == "triangle" and has(text, "right", "সমকোণী") and has(text, "angle", "কোণ", "°"):
        return None
    if shape in ("rectangle", "square") and has(text, "diagonal", "কর্ণ", "korno"):
        want = "diagonal"
    elif has(text, "volume", "আয়তন", "আয়তন", "ayoton", "capacity", "ধারণ"):
        want = "volume"
    elif has(text, "surface", "তলের ক্ষেত্রফল", "পৃষ্ঠ", "talar"):
        want = "surface"
    elif has(text, "perimeter", "circumference", "পরিসীমা", "পরিধি", "porishima", "poridhi"):
        want = "perimeter"
    else:
        want = "area"
    targets = _measure_targets(low, shape)
    if targets:
        want = targets[0]
    read = _read_dimensions(low, shape)
    vals = read["values"] if read else _labelled_numbers(text)
    if not vals:
        return None
    nums3 = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", to_ascii_digits(text))]
    if shape == "triangle" and len(nums3) == 3 and not {"base", "height"} <= set(vals):
        perimeter = re.search(r"(?:perimeter|পরিসীমা)\s*(?:is|=|হল|হলে)?\s*(\d+(?:\.\d+)?)", to_ascii_digits(low))
        if perimeter and "area" in targets:
            total = float(perimeter[1])
            nums3.remove(total)
            nums3.append(total - sum(nums3))
            return {"shape": "triangle3", "want": "area", "sides": nums3, "perimeter": total}
        return {"shape": "triangle3", "want": want, "sides": nums3, "targets": targets}
    return {"shape": shape, "want": want, "values": vals, "targets": targets,
            "unit": read["unit"] if read else None}


_WHAT = {"area": ("ক্ষেত্রফল", "Area"), "perimeter": ("পরিসীমা/পরিধি", "Perimeter"),
         "volume": ("আয়তন", "Volume"), "surface": ("সমগ্রতলের ক্ষেত্রফল", "Total surface area"),
         "curved": ("বক্রতলের ক্ষেত্রফল", "Curved surface area"), "diagonal": ("কর্ণ", "Diagonal")}


def _solve_mensuration(p: dict) -> Result:
    shape, want = p["shape"], p["want"]
    targets = p.get("targets", [])
    if len(targets) > 1:
        # Compute every part from the same dimensions. Never return a partial
        # answer as though all requested quantities had been found.
        parts = [_solve_mensuration(dict(p, want=target, targets=[])) for target in targets]
        steps = []
        for part in parts:
            steps.extend(step for step in part.steps if step not in steps)
        en = ", ".join(f"{_WHAT[k][1]} = {v.answer_en}" for k, v in zip(targets, parts))
        bangla = ", ".join(f"{_WHAT[k][0]} = {v.answer_bn}" for k, v in zip(targets, parts))
        return Result("mensuration", en, bangla, steps,
                      "একই মাপ থেকে প্রতিটি রাশি আলাদাভাবে বের করো।",
                      "Use the same measurements in each formula.")
    pi = sp.pi
    steps: list[Step] = []
    if shape == "triangle3":
        a, b, c = [sp.nsimplify(v) for v in p["sides"]]
        if min(a, b, c) <= 0 or 2*max(a, b, c) >= a+b+c:
            raise ValueError("invalid triangle")
        s = (a + b + c) / 2
        area = sp.sqrt(s * (s - a) * (s - b) * (s - c))
        steps = [Step(bn(f"অর্ধপরিসীমা s = ({show(a)} + {show(b)} + {show(c)})/2 = {show(s)}"), f"Semi-perimeter s = ({show(a)} + {show(b)} + {show(c)})/2 = {show(s)}"),
                 Step("হেরনের সূত্র: ক্ষেত্রফল = √{s(s − a)(s − b)(s − c)}", "Heron's formula: area = √(s(s − a)(s − b)(s − c))"),
                 Step(bn(f"= √({show(s)} × {show(s-a)} × {show(s-b)} × {show(s-c)}) = {num(area)}"), f"= √({show(s)} × {show(s-a)} × {show(s-b)} × {show(s-c)}) = {num(area)}")]
        if "perimeter" in p:
            steps.insert(0, Step(bn(f"তৃতীয় বাহু = {num(p['perimeter'])} − {num(a)} − {num(b)} = {num(c)}"),
                                 f"Third side = {num(p['perimeter'])} − {num(a)} − {num(b)} = {num(c)}"))
        if want == "perimeter":
            v = a + b + c
            steps = [Step(bn(f"পরিসীমা = {show(a)} + {show(b)} + {show(c)} = {show(v)}"), f"Perimeter = {show(a)} + {show(b)} + {show(c)} = {show(v)}")]
            return Result("mensuration", num(v), bn(num(v)), steps, "তিন বাহু যোগ করো।", "Add the three sides.", float(v))
        return Result("mensuration", num(area), bn(num(area)), steps, "তিন বাহু জানা থাকলে হেরনের সূত্র।", "Three sides known: use Heron's formula.", float(area))
    v = {k: sp.nsimplify(x) for k, x in p["values"].items() if not k.startswith("_")}
    if any(x <= 0 for x in v.values()):
        raise ValueError("nonpositive dimension")
    u = p["values"].get("_unlabelled")
    if "diameter" in v and "radius" not in v:
        v["radius"] = v["diameter"] / 2
        steps.append(Step(bn(f"ব্যাসার্ধ = ব্যাস ÷ ২ = {show(v['radius'])}"), f"radius = diameter ÷ 2 = {show(v['radius'])}"))
    if u is not None:
        for key in {"circle": "radius", "sphere": "radius", "cube": "side", "square": "side", "equilateral": "side", "rhombus": "side"}.get(shape, "").split():
            v.setdefault(key, sp.nsimplify(u))
    r, h = v.get("radius"), v.get("height")
    F = {  # shape: {want: (formula_bn, formula_en, expression)}
        "circle": {"area": ("πr²", "πr²", lambda: pi * r**2), "perimeter": ("2πr", "2πr", lambda: 2 * pi * r)},
        "sphere": {"volume": ("(4/3)πr³", "(4/3)πr³", lambda: sp.Rational(4, 3) * pi * r**3), "surface": ("4πr²", "4πr²", lambda: 4 * pi * r**2),
                   "area": ("4πr²", "4πr²", lambda: 4 * pi * r**2)},
        "cylinder": {"volume": ("πr²h", "πr²h", lambda: pi * r**2 * h), "surface": ("2πr(r + h)", "2πr(r + h)", lambda: 2 * pi * r * (r + h)),
                     "curved": ("2πrh", "2πrh", lambda: 2*pi*r*h),
                     "area": ("2πr(r + h)", "2πr(r + h)", lambda: 2 * pi * r * (r + h))},
        "cone": {"volume": ("(1/3)πr²h", "(1/3)πr²h", lambda: pi * r**2 * h / 3),
                 "curved": ("πrl", "πrl", lambda: pi*r*(v.get("slant") or sp.sqrt(r**2+h**2))),
                 "surface": ("πr(r + l), l = √(r² + h²)", "πr(r + l), l = √(r² + h²)", lambda: pi * r * (r + (v.get("slant") or sp.sqrt(r**2 + h**2))))},
        "cuboid": {"volume": ("দৈর্ঘ্য × প্রস্থ × উচ্চতা", "length × width × height", lambda: v["length"] * v["width"] * v["height"]),
                   "diagonal": ("√(a²+b²+c²)", "√(a²+b²+c²)", lambda: sp.sqrt(v["length"]**2+v["width"]**2+v["height"]**2)),
                   "surface": ("2(ab + bc + ca)", "2(ab + bc + ca)", lambda: 2 * (v["length"] * v["width"] + v["width"] * v["height"] + v["height"] * v["length"]))},
        "cube": {"volume": ("a³", "a³", lambda: v["side"]**3), "surface": ("6a²", "6a²", lambda: 6 * v["side"]**2),
                 "diagonal": ("a√3", "a√3", lambda: sp.sqrt(3)*v["side"])},
        "rectangle": {"area": ("দৈর্ঘ্য × প্রস্থ", "length × width", lambda: v["length"] * v["width"]),
                      "perimeter": ("২(দৈর্ঘ্য + প্রস্থ)", "2(length + width)", lambda: 2 * (v["length"] + v["width"])),
                      "diagonal": ("√(দৈর্ঘ্য² + প্রস্থ²)", "√(length² + width²)", lambda: sp.sqrt(v["length"]**2 + v["width"]**2))},
        "square": {"area": ("a²", "a²", lambda: v["side"]**2), "perimeter": ("4a", "4a", lambda: 4 * v["side"]),
                   "diagonal": ("a√2", "a√2", lambda: v["side"] * sp.sqrt(2))},
        "triangle": {"area": ("½ × ভূমি × উচ্চতা", "½ × base × height", lambda: v["base"] * v["height"] / 2)},
        "equilateral": {"area": ("(√3/4)a²", "(√3/4)a²", lambda: sp.sqrt(3) / 4 * v["side"]**2), "perimeter": ("3a", "3a", lambda: 3 * v["side"])},
        "parallelogram": {"area": ("ভূমি × উচ্চতা", "base × height", lambda: v["base"] * v["height"])},
        "trapezium": {"area": ("½ × (সমান্তরাল বাহু দুটির যোগফল) × উচ্চতা", "½ × (sum of parallel sides) × height",
                               lambda: (p["values"]["_unlabelled"] + p["values"]["_more"][0]) * v["height"] / 2)},
        "rhombus": {"area": ("½ × কর্ণ১ × কর্ণ২", "½ × d₁ × d₂", lambda: v["diag1"] * sp.nsimplify(p["values"]["_unlabelled"]) / 2),
                    "perimeter": ("4a", "4a", lambda: 4 * v["side"])},
    }
    if shape not in F or want not in F[shape]:
        raise ValueError(f"{want} of {shape} not supported")
    f_bn, f_en, fn = F[shape][want]
    try:
        val = sp.nsimplify(fn())
    except (KeyError, TypeError, IndexError):
        raise ValueError("missing measurements")
    what = _WHAT[want]
    unit = p.get("unit")
    given = ", ".join(f"{k} = {show(x)}" + (f" {unit}" if unit else "") for k, x in v.items())
    steps += [Step(bn(f"দেওয়া আছে: {given}"), f"Given: {given}"), Step(f"{what[0]} = {f_bn}", f"{what[1]} = {f_en}"),
              Step(bn(f"= {num(val)}" + (" (π ≈ ৩.১৪১৬)" if val.has(sp.pi) else "")), f"= {num(val)}" + (" (π ≈ 3.1416)" if val.has(sp.pi) else ""))]
    power = {"area": "²", "surface": "²", "curved": "²", "volume": "³", "perimeter": "", "diagonal": ""}[want]
    ans = f"{num(val)} " + (unit + power if unit else f"(unit{power})")
    ans_bn = bn(f"{num(val)} " + (_UNIT_BN[unit] + power if unit else f"(একক{power})"))
    return Result("mensuration", ans, ans_bn, steps, f"{what[0]} এর সূত্রটা কী? মাপগুলো একই এককে আছে কি না দেখো।",
                  f"What's the formula for the {what[1].lower()}? Check all lengths are in the same unit.", float(val))


register(Solver("mensuration", 16, "পরিমিতি", "Mensuration", {"shape": "circle|sphere|cylinder|cone|cuboid|cube|rectangle|square|triangle|equilateral|parallelogram|trapezium|rhombus",
                "want": "area|perimeter|volume|surface", "values": "dict: radius, diameter, height, length, width, side, base, slant"},
                _rec_mensuration, _solve_mensuration, ["একটি বেলনের ব্যাসার্ধ ৭ সেমি ও উচ্চতা ১০ সেমি হলে আয়তন কত?",
                                                     "Find the area of a triangle with sides 13, 14 and 15 cm"]))
