"""Math engine: SymPy works out the answer and checks each step, so the language model never decides a number.

Covers what the demo needs:
  * heights and distances (trigonometry), parsed from Bangla, Banglish or English word problems
  * single-variable equations such as "2x + 3 = 11"
  * checking a student's typed steps and naming the likely mistake
  * fresh variations of a question with new numbers
"""
import math
import random
import re
from dataclasses import dataclass, field

import sympy as sp
from sympy.parsing.sympy_parser import (convert_xor, implicit_multiplication_application, parse_expr,
                                        standard_transformations)

from .textutil import to_ascii_digits, to_bn_digits

_TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
_ALLOWED_WORDS = {"x", "y", "sin", "cos", "tan", "sqrt", "pi"}
_SAFE_CHARS = re.compile(r"^[0-9a-z+\-*/^().= ]+$")


def _deg(fn):
    return lambda a: fn(sp.pi * a / 180)


_DEG_FUNCS = {"sin": _deg(sp.sin), "cos": _deg(sp.cos), "tan": _deg(sp.tan), "sqrt": sp.sqrt, "pi": sp.pi}


def _clean_expr(expr: str) -> str:
    e = to_ascii_digits(expr).lower()
    e = e.replace("×", "*").replace("÷", "/").replace("−", "-").replace("°", "").replace("√", "sqrt")
    e = re.sub(r"\bdeg(ree)?s?\b", "", e)
    e = re.sub(r"(sin|cos|tan)\s*(\d+(?:\.\d+)?)", r"\1(\2)", e)  # "tan60" -> "tan(60)"
    return e.strip()


def safe_parse(expr: str, variables: tuple[str, ...] = ("x",)) -> sp.Expr:
    """Parse a short math expression. Only digits, operators, x/y and sin/cos/tan/sqrt are allowed,
    so user text can never reach Python eval with anything dangerous."""
    e = _clean_expr(expr)
    if not e or len(e) > 120 or not _SAFE_CHARS.match(e):
        raise ValueError("not a simple expression")
    for word in re.findall(r"[a-z]+", e):
        if word not in _ALLOWED_WORDS and word not in variables:
            raise ValueError(f"unknown word {word!r}")
    local = dict(_DEG_FUNCS)
    for v in variables:
        local[v] = sp.Symbol(v)
    return parse_expr(e, local_dict=local, global_dict={"__builtins__": {}, "Integer": sp.Integer,
                                                         "Float": sp.Float, "Rational": sp.Rational,
                                                         "Symbol": sp.Symbol}, transformations=_TRANSFORMS)


def number_from(text: str) -> float | None:
    """Pull the first number out of an answer like '৫১.৯৬ মিটার' or '51.96 m' or '18/sqrt(3)'."""
    t = _clean_expr(text)
    t = re.sub(r"(metre|meter|mitar|m|cm|মিটার|মি\.?|সেমি)\b", "", t).strip()
    try:
        val = safe_parse(t, variables=())
        return float(val.evalf())
    except Exception:
        m = re.search(r"-?\d+(?:\.\d+)?", t)
        return float(m.group()) if m else None


def close_enough(a: float, b: float) -> bool:
    return abs(a - b) <= max(0.05, abs(b) * 0.01)


# ---------------------------------------------------------------- heights and distances

_ROLE_WORDS = {
    "height": ["height", "tall", "high", "উচ্চতা", "উঁচু", "লম্বা", "uchchota", "uchota", "uchu", "lomba"],
    "base": ["shadow", "base", "distance", "away", "foot", "ছায়া", "ছায়া", "ভূমি", "দূরত্ব", "দূরে", "গোড়া",
             "chaya", "chhaya", "vumi", "bhumi", "durotto", "dure"],
    "hyp": ["ladder", "hypotenuse", "string", "rope", "wire", "মই", "অতিভুজ", "সুতা", "সুতো", "দড়ি", "তার",
            "moi", "otivuj", "suta", "dori"],
}
_ANGLE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:°|deg(?:ree)?s?\b|ডিগ্রি|degree)")
_ASK_WORDS = ["?", "find", "how", "what", "কত", "নির্ণয়", "নির্ণয়", "বের কর", "koto", "ber koro", "nirnoy"]
_TRIG_HINT = ["angle", "elevation", "কোণ", "উন্নতি", "kon", "°", "ডিগ্রি", "degree", "sun", "সূর্য"]

ROLE_NAMES = {
    "height": ("উচ্চতা", "height"), "base": ("ভূমি/দূরত্ব", "base (distance)"),
    "hyp": ("অতিভুজ", "hypotenuse"), "angle": ("কোণ", "angle"),
}


@dataclass
class Solution:
    kind: str
    answer: float
    unit: str
    steps_bn: list[str]
    steps_en: list[str]
    hint_bn: str
    hint_en: str
    knowns: dict = field(default_factory=dict)
    unknown: str = ""

    def answer_text(self, lang: str) -> str:
        val = f"{self.answer:.2f}".rstrip("0").rstrip(".")
        if lang == "bn":
            if self.unit == "°":
                return f"{to_bn_digits(val)}°"
            unit = {"m": "মিটার"}.get(self.unit, self.unit)
            return f"{to_bn_digits(val)} {unit}".strip()
        return f"{val}°" if self.unit == "°" else f"{val} {self.unit}".strip()


def _role_of(clause: str) -> str | None:
    c = clause.lower()
    for role, words in _ROLE_WORDS.items():
        if any(w in c for w in words):
            return role
    return None


def _surds_to_numbers(t: str) -> str:
    """"9√3" or "9 root 3" -> "15.588..." so the parser sees one number."""
    def repl(m):
        coef = float(m.group(1)) if m.group(1) else 1.0
        return f"{coef * math.sqrt(float(m.group(2))):.6f}"
    return re.sub(r"(\d+(?:\.\d+)?)?\s*(?:√|root\s*|sqrt\s*)\(?(\d+(?:\.\d+)?)\)?", repl, t)


def parse_trig_problem(text: str) -> tuple[dict, str] | None:
    t = _surds_to_numbers(to_ascii_digits(text))
    if not any(h in t.lower() for h in _TRIG_HINT):
        return None
    knowns: dict[str, float] = {}
    angle = _ANGLE_RE.search(t)
    if angle:
        knowns["angle"] = float(angle.group(1))
        t = t[:angle.start()] + " " + t[angle.end():]
    low = t.lower()
    mentions = []  # (position, role)
    for role, words in _ROLE_WORDS.items():
        for w in words:
            for m in re.finditer(re.escape(w), low):
                mentions.append((m.start(), role))
    numbers = [(m.start(), float(m.group())) for m in re.finditer(r"\d+(?:\.\d+)?", low)]
    # Give each number the role word closest to it ("shadow of 30 m", "৩০ মিটার ছায়া").
    for pos, val in numbers:
        free = [(abs(mp - pos), role) for mp, role in mentions if role not in knowns]
        if free:
            knowns[min(free)[1]] = val
    unknown = None
    asks = [m.start() for a in _ASK_WORDS for m in re.finditer(re.escape(a), low)]
    left = [(mp, role) for mp, role in mentions if role not in knowns]
    if left and asks:
        unknown = min(left, key=lambda x: min(abs(x[0] - a) for a in asks))[1]
    elif left:
        unknown = left[0][1]
    if unknown is None:
        if "angle" not in knowns and len(knowns) >= 2 and any(a in t.lower() for a in _ASK_WORDS):
            unknown = "angle"
        else:
            missing = [r for r in ("height", "base", "hyp") if r not in knowns]
            if "angle" in knowns and len(knowns) == 2 and missing:
                unknown = "height" if "height" in missing else missing[0]
    if unknown is None or len(knowns) < 2:
        return None
    return knowns, unknown


def solve_trig(knowns: dict, unknown: str) -> Solution | None:
    h, b, l, th = sp.symbols("h b l theta", positive=True)
    rad = sp.pi / 180
    eqs = [sp.Eq(h, b * sp.tan(th * rad)), sp.Eq(h, l * sp.sin(th * rad)), sp.Eq(b, l * sp.cos(th * rad))]
    sym = {"height": h, "base": b, "hyp": l, "angle": th}
    subs = {sym[k]: v for k, v in knowns.items()}
    target = sym[unknown]
    for eq in eqs:
        eq_s = eq.subs(subs)
        if eq_s.free_symbols == {target}:
            sols = [s for s in sp.solve(eq_s, target) if s.is_real and float(s) > 0]
            if sols:
                return _trig_solution(knowns, unknown, float(sols[0]))
    return None


def _fmt(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def _trig_solution(knowns: dict, unknown: str, value: float) -> Solution:
    a = knowns.get("angle")
    pair = frozenset(k for k in knowns if k != "angle") | {unknown}
    if unknown == "angle":
        sides = [k for k in knowns]
        if set(sides) == {"height", "base"}:
            ratio, fn, fn_bn = knowns["height"] / knowns["base"], "tan", "tan"
            rel = "tanθ = height / base"
        elif set(sides) == {"height", "hyp"}:
            ratio, fn, fn_bn = knowns["height"] / knowns["hyp"], "sin", "sin"
            rel = "sinθ = height / hypotenuse"
        else:
            ratio, fn, fn_bn = knowns["base"] / knowns["hyp"], "cos", "cos"
            rel = "cosθ = base / hypotenuse"
        steps_en = [f"Use {rel}.", f"{fn}θ = {_fmt(ratio)}", f"θ = {fn}⁻¹({_fmt(ratio)}) = {_fmt(value)}°"]
        steps_bn = [f"সূত্র: {rel}", f"{fn_bn}θ = {to_bn_digits(_fmt(ratio))}",
                    f"θ = {fn_bn}⁻¹({to_bn_digits(_fmt(ratio))}) = {to_bn_digits(_fmt(value))}°"]
        return Solution("trig", value, "°", steps_bn, steps_en,
                        f"কোন দুটি বাহু জানা আছে? সেই দুটি দিয়ে কোন অনুপাত (sin, cos না tan) হয় ভাবো।",
                        "Which two sides do you know? Pick the ratio (sin, cos or tan) that uses exactly those two.",
                        knowns, unknown)
    if pair == {"height", "base"}:
        fn, rel_en, rel_bn = "tan", "tanθ = height / base", "tanθ = লম্ব / ভূমি"
    elif pair == {"height", "hyp"}:
        fn, rel_en, rel_bn = "sin", "sinθ = height / hypotenuse", "sinθ = লম্ব / অতিভুজ"
    else:
        fn, rel_en, rel_bn = "cos", "cosθ = base / hypotenuse", "cosθ = ভূমি / অতিভুজ"
    known_side = next(k for k in knowns if k != "angle")
    kv = knowns[known_side]
    trig_val = float(getattr(math, fn)(math.radians(a)))
    if (fn == "tan" and unknown == "height") or (fn == "sin" and unknown == "height") or (fn == "cos" and unknown == "base"):
        op_en = f"{ROLE_NAMES[unknown][1]} = {_fmt(kv)} × {fn}{_fmt(a)}°"
        calc = f"= {_fmt(kv)} × {trig_val:.4f}"
    else:
        op_en = f"{ROLE_NAMES[unknown][1]} = {_fmt(kv)} ÷ {fn}{_fmt(a)}°"
        calc = f"= {_fmt(kv)} ÷ {trig_val:.4f}"
    steps_en = [f"Draw a right triangle; the angle is {_fmt(a)}°.", f"Use {rel_en}.", op_en, calc,
                f"= {_fmt(value)} m"]
    op_bn = op_en.replace(ROLE_NAMES[unknown][1], ROLE_NAMES[unknown][0])
    steps_bn = [f"একটা সমকোণী ত্রিভুজ আঁকো; কোণ {to_bn_digits(_fmt(a))}°।", f"সূত্র: {rel_bn}",
                to_bn_digits(op_bn), to_bn_digits(calc), f"= {to_bn_digits(_fmt(value))} মিটার"]
    hint_bn = f"জানা বাহু আর যে বাহু খুঁজছ, এই দুটোকে কোন অনুপাত যুক্ত করে? ({rel_bn.split('=')[0].strip()} কি?)"
    hint_en = f"Which ratio links the side you know and the side you want? Think about {fn}."
    return Solution("trig", value, "m", steps_bn, steps_en, hint_bn, hint_en, knowns, unknown)


# ---------------------------------------------------------------- equations

_EQ_RE = re.compile(r"([0-9xy+\-*/^(). ×÷−]+=[0-9xy+\-*/^(). ×÷−]+)")


def solve_equation(text: str) -> Solution | None:
    t = _clean_expr(text)
    m = _EQ_RE.search(t)
    if not m or "x" not in m.group(1):
        return None
    left, right = m.group(1).split("=", 1)
    try:
        x = sp.Symbol("x")
        eq = sp.Eq(safe_parse(left), safe_parse(right))
        sols = sp.solve(eq, x)
    except Exception:
        return None
    real = [s for s in sols if s.is_real]
    if not real:
        return None
    val = float(real[0])
    lhs_minus = sp.simplify(safe_parse(left) - safe_parse(right))
    steps_en = [f"{left.strip()} = {right.strip()}", f"Move everything to one side: {sp.sstr(lhs_minus)} = 0",
                f"x = {sp.sstr(real[0])}" + (f"  (≈ {_fmt(val)})" if not real[0].is_Integer else "")]
    steps_bn = [to_bn_digits(s.replace("Move everything to one side", "সব পদ এক পাশে নাও")) for s in steps_en]
    return Solution("equation", val, "", steps_bn, steps_en,
                    "x আছে এমন পদগুলো এক পাশে, সংখ্যাগুলো অন্য পাশে নাও।",
                    "Put the x terms on one side and the numbers on the other.", {}, "x")


def solve(text: str) -> Solution | None:
    parsed = parse_trig_problem(text)
    if parsed:
        sol = solve_trig(*parsed)
        if sol:
            return sol
    return solve_equation(text)


# ---------------------------------------------------------------- step checker

def check_steps(solution: Solution, steps: list[str]) -> dict:
    """Evaluate each typed step and find where the student went wrong."""
    if not steps:
        return {"ok": False, "reason_en": "No steps given.", "reason_bn": "কোনো ধাপ দেওয়া হয়নি।"}
    results = []
    for raw in steps:
        rhs = raw.split("=")[-1]
        val = number_from(rhs)
        results.append({"step": raw, "value": val})
    final = next((r["value"] for r in reversed(results) if r["value"] is not None), None)
    if final is not None and close_enough(final, solution.answer):
        return {"ok": True, "steps": results, "reason_en": "Every step checks out.",
                "reason_bn": "সব ধাপ ঠিক আছে। দারুণ!"}
    mistake_en, mistake_bn = _diagnose(solution, final)
    return {"ok": False, "steps": results, "your_value": final, "reason_en": mistake_en, "reason_bn": mistake_bn}


def _diagnose(sol: Solution, value: float | None) -> tuple[str, str]:
    if value is None:
        return ("I couldn't read a number in your last step.", "তোমার শেষ ধাপে কোনো সংখ্যা পাইনি।")
    if sol.kind == "trig" and "angle" in sol.knowns and sol.unknown != "angle":
        a = math.radians(sol.knowns["angle"])
        kv = next(v for k, v in sol.knowns.items() if k != "angle")
        candidates = {
            "sin": (kv * math.sin(a), kv / math.sin(a)), "cos": (kv * math.cos(a), kv / math.cos(a)),
            "tan": (kv * math.tan(a), kv / math.tan(a)),
        }
        for fn, (mul, div) in candidates.items():
            if close_enough(value, mul) or close_enough(value, div):
                op = "multiplied by" if close_enough(value, mul) else "divided by"
                op_bn = "গুণ" if op == "multiplied by" else "ভাগ"
                return (f"It looks like you {op} {fn}{_fmt(sol.knowns['angle'])}°. Check which ratio links these two sides.",
                        f"মনে হচ্ছে তুমি {fn}{to_bn_digits(_fmt(sol.knowns['angle']))}° দিয়ে {op_bn} করেছ। "
                        f"এই দুই বাহুকে কোন অনুপাত যুক্ত করে, আবার দেখো।")
        comp = math.radians(90 - sol.knowns["angle"])
        if close_enough(value, kv * math.tan(comp)) or close_enough(value, kv / math.tan(comp)):
            return ("You used the other angle (90° minus the given one). Use the angle at the base.",
                    "তুমি অন্য কোণটা (৯০° থেকে বিয়োগ) ব্যবহার করেছ। ভূমির কোণটা নাও।")
    if abs(value) > 0 and close_enough(value * 10, sol.answer) or close_enough(value / 10, sol.answer):
        return ("Your method looks right but the decimal point moved.", "পদ্ধতি ঠিক, কিন্তু দশমিক বিন্দু সরে গেছে।")
    return ("That value doesn't match. Recheck your formula, then the calculation.",
            "মানটা মিলছে না। আগে সূত্রটা, তারপর হিসাবটা আবার দেখো।")


# ---------------------------------------------------------------- variations

def make_variation(template: dict, seed: int | None = None, avoid: dict | None = None) -> dict:
    """template = {expr, params: {name: [choices]}, unit, text_bn, text_en}. Returns a new question."""
    rng = random.Random(seed)
    for _ in range(20):
        values = {k: rng.choice(v) for k, v in template["params"].items()}
        if avoid and values == avoid:
            continue
        break
    expr = safe_parse(template["expr"], variables=tuple(values.keys()))
    answer = float(expr.subs({sp.Symbol(k): v for k, v in values.items()}).evalf())
    fmt = {k: _fmt(v) for k, v in values.items()}
    fmt_bn = {k: to_bn_digits(v) for k, v in fmt.items()}
    return {"params": values, "text_en": template["text_en"].format(**fmt), "text_bn": template["text_bn"].format(**fmt_bn),
            "answer": round(answer, 2), "unit": template.get("unit", "")}
