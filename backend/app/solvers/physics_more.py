"""Physics problem types that the formula engine alone could not read: dimensions, velocity-time graphs from points,
the hydraulic press, mixing hot and cold bodies, area and volume expansion, mixed series-parallel circuits,
half-life, number systems and logic gates. Each one reads its own numbers, does the arithmetic in code and writes
the steps in Bangla and English, like the other solvers."""
import math
import re
from fractions import Fraction

import sympy as sp

from .. import figures
from .base import Result, Solver, Step, bn, register
from .science import (SI, UNITS, Formula, Topic, Var, fmt, has, normalize, quantities, register_topic, unit_bn)

PHY = "physics"
G = 9.8


def _near(pos: int, low: str, words, window: int = 40) -> int | None:
    """Distance from pos to the nearest of the words, if within the window."""
    best = None
    for w in words:
        for m in re.finditer(re.escape(w), low):
            d = min(abs(pos - m.start()), abs(pos - m.end()))
            if d <= window and (best is None or d < best):
                best = d
    return best


# ================================================================ Ch 1: dimensions

# name -> (bn, en, {M, L, T, I, K}, how it is built)
DIMS = {
    "length": ("দৈর্ঘ্য", "length", {"L": 1}, "fundamental"),
    "mass": ("ভর", "mass", {"M": 1}, "fundamental"),
    "time": ("সময়", "time", {"T": 1}, "fundamental"),
    "area": ("ক্ষেত্রফল", "area", {"L": 2}, "length × width"),
    "volume": ("আয়তন", "volume", {"L": 3}, "length × width × height"),
    "density": ("ঘনত্ব", "density", {"M": 1, "L": -3}, "mass ÷ volume"),
    "velocity": ("বেগ", "velocity", {"L": 1, "T": -1}, "displacement ÷ time"),
    "speed": ("দ্রুতি", "speed", {"L": 1, "T": -1}, "distance ÷ time"),
    "acceleration": ("ত্বরণ", "acceleration", {"L": 1, "T": -2}, "velocity ÷ time"),
    "force": ("বল", "force", {"M": 1, "L": 1, "T": -2}, "mass × acceleration"),
    "weight": ("ওজন", "weight", {"M": 1, "L": 1, "T": -2}, "mass × g"),
    "momentum": ("ভরবেগ", "momentum", {"M": 1, "L": 1, "T": -1}, "mass × velocity"),
    "impulse": ("বলের ঘাত", "impulse", {"M": 1, "L": 1, "T": -1}, "force × time"),
    "work": ("কাজ", "work", {"M": 1, "L": 2, "T": -2}, "force × displacement"),
    "energy": ("শক্তি", "energy", {"M": 1, "L": 2, "T": -2}, "same as work: force × displacement"),
    "kinetic energy": ("গতিশক্তি", "kinetic energy", {"M": 1, "L": 2, "T": -2}, "½ × mass × velocity²"),
    "potential energy": ("বিভবশক্তি", "potential energy", {"M": 1, "L": 2, "T": -2}, "mass × g × height"),
    "heat": ("তাপ", "heat", {"M": 1, "L": 2, "T": -2}, "heat is energy"),
    "power": ("ক্ষমতা", "power", {"M": 1, "L": 2, "T": -3}, "work ÷ time"),
    "pressure": ("চাপ", "pressure", {"M": 1, "L": -1, "T": -2}, "force ÷ area"),
    "frequency": ("কম্পাঙ্ক", "frequency", {"T": -1}, "1 ÷ time period"),
    "wavelength": ("তরঙ্গদৈর্ঘ্য", "wavelength", {"L": 1}, "a length"),
    "angular velocity": ("কৌণিক বেগ", "angular velocity", {"T": -1}, "angle ÷ time (angle has no dimension)"),
    "torque": ("টর্ক", "torque", {"M": 1, "L": 2, "T": -2}, "force × perpendicular distance"),
    "gravitational constant": ("মহাকর্ষীয় ধ্রুবক", "gravitational constant G", {"M": -1, "L": 3, "T": -2}, "G = F r² / (m₁ m₂)"),
    "spring constant": ("স্প্রিং ধ্রুবক", "spring constant", {"M": 1, "T": -2}, "force ÷ extension"),
    "surface tension": ("পৃষ্ঠটান", "surface tension", {"M": 1, "T": -2}, "force ÷ length"),
    "specific heat": ("আপেক্ষিক তাপ", "specific heat", {"L": 2, "T": -2, "K": -1}, "heat ÷ (mass × temperature change)"),
    "latent heat": ("সুপ্ত তাপ", "latent heat", {"L": 2, "T": -2}, "heat ÷ mass"),
    "coefficient of linear expansion": ("দৈর্ঘ্য প্রসারণ সহগ", "coefficient of linear expansion", {"K": -1}, "length change ÷ (length × temperature change)"),
    "charge": ("আধান", "charge", {"I": 1, "T": 1}, "current × time"),
    "current": ("তড়িৎ প্রবাহ", "current", {"I": 1}, "fundamental"),
    "potential difference": ("বিভব পার্থক্য", "potential difference", {"M": 1, "L": 2, "T": -3, "I": -1}, "work ÷ charge"),
    "resistance": ("রোধ", "resistance", {"M": 1, "L": 2, "T": -3, "I": -2}, "potential difference ÷ current"),
    "resistivity": ("আপেক্ষিক রোধ", "resistivity", {"M": 1, "L": 3, "T": -3, "I": -2}, "resistance × area ÷ length"),
    "capacitance": ("ধারকত্ব", "capacitance", {"M": -1, "L": -2, "T": 4, "I": 2}, "charge ÷ potential difference"),
}
DIM_WORDS = {  # word in the question -> key of DIMS (longest are tried first)
    "length": "length", "দৈর্ঘ্য": "length", "mass": "mass", "ভর": "mass", "time": "time", "সময়": "time",
    "area": "area", "ক্ষেত্রফল": "area", "volume": "volume", "আয়তন": "volume", "আয়তন": "volume", "density": "density", "ঘনত্ব": "density",
    "velocity": "velocity", "বেগ": "velocity", "speed": "speed", "দ্রুতি": "speed", "acceleration": "acceleration", "ত্বরণ": "acceleration",
    "force": "force", "বল": "force", "weight": "weight", "ওজন": "weight", "momentum": "momentum", "ভরবেগ": "momentum",
    "impulse": "impulse", "বলের ঘাত": "impulse", "work": "work", "কাজ": "work", "energy": "energy", "শক্তি": "energy",
    "kinetic energy": "kinetic energy", "গতিশক্তি": "kinetic energy", "potential energy": "potential energy", "বিভবশক্তি": "potential energy",
    "বিভব শক্তি": "potential energy", "heat": "heat", "তাপ": "heat", "power": "power", "ক্ষমতা": "power", "pressure": "pressure", "চাপ": "pressure",
    "frequency": "frequency", "কম্পাঙ্ক": "frequency", "wavelength": "wavelength", "তরঙ্গদৈর্ঘ্য": "wavelength", "angular velocity": "angular velocity",
    "কৌণিক বেগ": "angular velocity", "torque": "torque", "টর্ক": "torque", "gravitational constant": "gravitational constant",
    "মহাকর্ষীয় ধ্রুবক": "gravitational constant", "spring constant": "spring constant", "স্প্রিং ধ্রুবক": "spring constant",
    "surface tension": "surface tension", "পৃষ্ঠটান": "surface tension", "specific heat": "specific heat", "আপেক্ষিক তাপ": "specific heat",
    "latent heat": "latent heat", "সুপ্ত তাপ": "latent heat", "linear expansion": "coefficient of linear expansion",
    "দৈর্ঘ্য প্রসারণ সহগ": "coefficient of linear expansion", "charge": "charge", "আধান": "charge", "current": "current", "প্রবাহ": "current",
    "potential difference": "potential difference", "voltage": "potential difference", "বিভব পার্থক্য": "potential difference",
    "resistance": "resistance", "রোধ": "resistance", "resistivity": "resistivity", "আপেক্ষিক রোধ": "resistivity",
    "capacitance": "capacitance", "ধারকত্ব": "capacitance",
}
_SUPS = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
BASE_ORDER = ["M", "L", "T", "I", "K"]
BASE_NAME = {"M": ("ভর", "mass"), "L": ("দৈর্ঘ্য", "length"), "T": ("সময়", "time"), "I": ("তড়িৎ প্রবাহ", "current"), "K": ("তাপমাত্রা", "temperature")}

# letters in an equation -> dimension, for checking an equation's dimensions
LETTER_DIM = {"s": "length", "h": "length", "d": "length", "x": "length", "l": "length", "r": "length", "λ": "wavelength",
              "t": "time", "T": "time", "v": "velocity", "u": "velocity", "a": "acceleration", "g": "acceleration", "m": "mass",
              "F": "force", "W": "work", "E": "energy", "K": "kinetic energy", "U": "potential energy", "P": "power", "p": "momentum",
              "ρ": "density", "f": "frequency", "Q": "heat", "V": "volume", "A": "area"}


def dim_str(d: dict) -> str:
    parts = []
    for b in BASE_ORDER:
        e = d.get(b, 0)
        if e:
            parts.append(b + ("" if e == 1 else str(e).translate(_SUPS)))
    s = "".join(parts).replace("K", "θ")
    return f"[{s}]" if s else "[1] (dimensionless)"


def _dim_word_hits(text: str):
    low = text.lower()
    found, taken = [], []
    for w in sorted(DIM_WORDS, key=len, reverse=True):
        pat = (r"(?<![a-z])" + re.escape(w) + r"(?![a-z])") if w.isascii() else (r"(?<![ঀ-৿])" + re.escape(w))
        for m in re.finditer(pat, low):
            if any(a <= m.start() < b or a < m.end() <= b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            found.append((m.start(), DIM_WORDS[w]))
    seen, out = set(), []
    for _, k in sorted(found):
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def _rec_dimension(text: str):
    if not (has(text, "dimension", "dimensional") or re.search(r"(?<![ঀ-৿])মাত্রা|\bmatra\b", text.lower())):
        return None
    if re.search(r"\d", normalize(text).split("=")[0]) and "=" not in text:
        return None  # "a box of dimensions 3 × 4 × 5" is mensuration
    low = text.lower()
    if re.search(r"dimensions?\s+(?:are|is|of\s+\d)|\d+\s*(?:cm|m)\s*[x×*]", low):
        return None
    eq = re.search(r"(?<![A-Za-z])([A-Za-zλρ]{1,2}(?:\^?2|²)?)\s*=\s*([A-Za-zλρ0-9 ²^½+\-*/().]+)", text.replace("·", "*"))
    if eq and has(text, "check", "correct", "যাচাই", "সঠিক", "homogen", "সমমাত্রিক", "verify", "test", "শুদ্ধ"):
        rhs = []
        for tok in re.split(r"(\s+)", eq.group(2)):
            w = re.sub(r"[²^0-9]", "", tok.strip())
            if re.fullmatch(r"[A-Za-z]{2,}", w) and any(ch not in LETTER_DIM for ch in w) or re.fullmatch(r"[A-Za-z]{4,}", w):
                break
            rhs.append(tok)
        rhs = "".join(rhs).strip(" .")
        if rhs:
            return {"equation": f"{eq.group(1)} = {rhs}"}
    names = _dim_word_hits(text)
    if not names:
        return None
    return {"quantities": names[:6]}


def _dim_of_expr(expr: str):
    M, L, T, I, K = sp.symbols("M L T I K", positive=True)
    base = {"M": "M", "L": "L", "T": "T", "I": "I", "K": "K"}
    out = []
    for ch in expr.replace(" ", "").replace("²", "^2").replace("½", "(1/2)").replace("^", "**"):
        if ch.isalpha():
            if ch not in LETTER_DIM:
                raise ValueError(f"unknown letter {ch}")
            d = DIMS[LETTER_DIM[ch]][2]
            out.append("(" + "*".join(f"{base[b]}**{p}" for b, p in d.items()) + ")")
        else:
            out.append(ch)
    e = "".join(out)
    e = re.sub(r"\)\s*\(", ")*(", e)
    e = re.sub(r"(\d)\(", r"\1*(", e)
    e = re.sub(r"\)(\d)", r")*\1", e)
    expr_ = sp.expand(sp.sympify(e, locals={"M": M, "L": L, "T": T, "I": I, "K": K}))
    syms = {"M": M, "L": L, "T": T, "I": I, "K": K}
    res = []
    for term in sp.Add.make_args(expr_):
        _, rest = term.as_coeff_Mul()
        powers = rest.as_powers_dict()
        res.append({b: int(powers.get(syms[b], 0)) for b in BASE_ORDER if powers.get(syms[b], 0)})
    return res


def _solve_dimension(p: dict) -> Result:
    if "equation" in p:
        lhs, rhs = p["equation"].split("=", 1)
        L, R = _dim_of_expr(lhs), _dim_of_expr(rhs)
        steps = [Step("প্রতিটি পদের মাত্রা বের করি (সংখ্যা যেমন ½, 2 এর কোনো মাত্রা নেই)।", "Find the dimension of every term (numbers such as ½ or 2 have none).")]
        steps.append(Step(bn("বামপক্ষ: " + ", ".join(dim_str(d) for d in L)), "Left side: " + ", ".join(dim_str(d) for d in L)))
        steps.append(Step(bn("ডানপক্ষ: " + ", ".join(dim_str(d) for d in R)), "Right side: " + ", ".join(dim_str(d) for d in R)))
        ok = all(d == L[0] for d in L + R)
        en = f"{p['equation']} is dimensionally correct: every term is {dim_str(L[0])}" if ok else f"{p['equation']} is not dimensionally correct: the terms have different dimensions"
        bn_ = (f"{p['equation']} সমীকরণটি মাত্রাগতভাবে সঠিক: সব পদের মাত্রা {dim_str(L[0])}" if ok else f"{p['equation']} সমীকরণটি মাত্রাগতভাবে সঠিক নয়: পদগুলোর মাত্রা আলাদা")
        steps.append(Step(bn(bn_), en))
        return Result("phy_dimension", en, bn(bn_), steps, "সমীকরণের প্রতিটি পদের মাত্রা সমান হতে হবে।", "Every term of a correct equation has the same dimension.",
                      ok, {"subject": PHY})
    steps, en_parts, bn_parts = [], [], []
    for k in p["quantities"]:
        nb, ne, d, how = DIMS[k]
        steps.append(Step(bn(f"{nb} = {how if how != 'fundamental' else 'মৌলিক রাশি'} → {dim_str(d)}"), f"{ne.capitalize()} = {how if how != 'fundamental' else 'a fundamental quantity'} → {dim_str(d)}"))
        en_parts.append(f"{ne}: {dim_str(d)}")
        bn_parts.append(f"{nb}: {dim_str(d)}")
    steps.append(Step("M = ভর, L = দৈর্ঘ্য, T = সময়, I = তড়িৎ প্রবাহ, θ = তাপমাত্রা", "M = mass, L = length, T = time, I = current, θ = temperature"))
    return Result("phy_dimension", "; ".join(en_parts), bn("; ".join(bn_parts)), steps, "রাশিটিকে মৌলিক রাশি (ভর, দৈর্ঘ্য, সময়) দিয়ে লেখো।",
                  "Write the quantity using the fundamental quantities (mass, length, time).", [dim_str(DIMS[k][2]) for k in p["quantities"]], {"subject": PHY})


register(Solver("phy_dimension", 1, "রাশির মাত্রা ও মাত্রা সমীকরণ", "Dimensions of quantities", {"quantities": "list of quantity names", "equation": "or an equation to check"},
                _rec_dimension, _solve_dimension, ["Find the dimension of force.", "Check whether s = ut + ½at² is dimensionally correct.", "চাপের মাত্রা কী?"], PHY))


# ================================================================ Ch 2: velocity-time graph from its points

def _rec_vt(text: str):
    if not has(text, "velocity-time", "velocity time", "v-t", "speed-time", "speed time", "বেগ-সময়", "বেগ-সময়", "বেগ সময়", "বেগ-কাল", "দ্রুতি-সময়"):
        return None
    t = normalize(text)
    pts = [(float(a), float(b)) for a, b in re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*(?:s|sec|সে)?\s*,\s*(-?\d+(?:\.\d+)?)\s*(?:m/s|মি/সে)?\s*\)", t)]
    if len(pts) < 2:
        ts = re.search(r"\bt\s*(?:\([^)]*\))?\s*[=:]\s*((?:-?\d+(?:\.\d+)?\s*,\s*)+-?\d+(?:\.\d+)?)", t)
        vs = re.search(r"\bv\s*(?:\([^)]*\))?\s*[=:]\s*((?:-?\d+(?:\.\d+)?\s*,\s*)+-?\d+(?:\.\d+)?)", t)
        if not ts or not vs:
            return None
        tt = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", ts.group(1))]
        vv = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", vs.group(1))]
        if len(tt) != len(vv):
            return None
        pts = list(zip(tt, vv))
    if any(b[0] <= a[0] for a, b in zip(pts, pts[1:])):
        return None
    m = re.search(r"(?:at|when)\s*t\s*=\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:s|sec|seconds?|সেকেন্ডে)\s*(?:সময়ে|সময়ে|এ)", t)
    return {"points": [list(p) for p in pts], "at": float(m.group(1) or m.group(2)) if m else None}


def _solve_vt(p: dict) -> Result:
    pts = [tuple(map(float, x)) for x in p["points"]]
    steps = [Step("বেগ-সময় লেখচিত্রে: ঢাল = ত্বরণ, রেখার নিচের ক্ষেত্রফল = অতিক্রান্ত দূরত্ব।", "On a velocity-time graph: slope = acceleration, area under the line = distance travelled.")]
    dist, accs = 0.0, []
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        a = (v1 - v0) / (t1 - t0)
        s = (v0 + v1) / 2 * (t1 - t0)
        dist += s
        accs.append((t0, t1, a))
        kind_en = "uniform velocity" if a == 0 else ("acceleration" if a > 0 else "retardation")
        kind_bn = "সুষম বেগ" if a == 0 else ("ত্বরণ" if a > 0 else "মন্দন")
        steps.append(Step(bn(f"{fmt(t0)} থেকে {fmt(t1)} সে: a = ({fmt(v1)} − {fmt(v0)}) / ({fmt(t1)} − {fmt(t0)}) = {fmt(a)} মি/সে² ({kind_bn}); "
                             f"ক্ষেত্রফল = ½ × ({fmt(v0)} + {fmt(v1)}) × {fmt(t1 - t0)} = {fmt(s)} মি"),
                          f"{fmt(t0)} to {fmt(t1)} s: a = ({fmt(v1)} − {fmt(v0)}) / ({fmt(t1)} − {fmt(t0)}) = {fmt(a)} m/s² ({kind_en}); "
                          f"area = ½ × ({fmt(v0)} + {fmt(v1)}) × {fmt(t1 - t0)} = {fmt(s)} m"))
    total_t = pts[-1][0] - pts[0][0]
    steps.append(Step(bn(f"মোট দূরত্ব = {fmt(dist)} মি; গড় বেগ = {fmt(dist)} / {fmt(total_t)} = {fmt(dist / total_t)} মি/সে"),
                      f"Total distance = {fmt(dist)} m; average velocity = {fmt(dist)} / {fmt(total_t)} = {fmt(dist / total_t)} m/s"))
    en = f"distance = {fmt(dist)} m; " + ", ".join(f"a({fmt(a0)}–{fmt(a1)} s) = {fmt(a)} m/s²" for a0, a1, a in accs)
    bn_ = f"দূরত্ব = {fmt(dist)} মি; " + ", ".join(f"a({fmt(a0)}–{fmt(a1)} সে) = {fmt(a)} মি/সে²" for a0, a1, a in accs)
    if p.get("at") is not None:
        at = p["at"]
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t0 <= at <= t1:
                v = v0 + (v1 - v0) * (at - t0) / (t1 - t0)
                steps.append(Step(bn(f"t = {fmt(at)} সে তে বেগ = {fmt(v)} মি/সে"), f"At t = {fmt(at)} s the velocity is {fmt(v)} m/s"))
                en += f"; v at {fmt(at)} s = {fmt(v)} m/s"
                bn_ += f"; {fmt(at)} সে তে বেগ = {fmt(v)} মি/সে"
                break
    plot = figures.Plot((pts[0][0], pts[-1][0]), (min(0, min(v for _, v in pts)), max(v for _, v in pts)), "বেগ-সময় লেখচিত্র / v-t graph", "t (s)", "v (m/s)")
    plot.line(pts, figures.COLORS[0])
    plot.dots(pts, figures.COLORS[0], label=True)
    fig = {"type": "svg", "svg": plot.svg(), "tables": [{"label": "v-t", "points": [[fmt(a), fmt(b)] for a, b in pts]}]}
    return Result("phy_vt_graph", en, bn(bn_), steps, "ঢাল থেকে ত্বরণ, ক্ষেত্রফল থেকে দূরত্ব।", "Slope gives acceleration, area gives distance.", dist,
                  {"subject": PHY, "unit": "m", "figure": fig})


register(Solver("phy_vt_graph", 2, "বেগ-সময় লেখচিত্র থেকে ত্বরণ ও দূরত্ব", "Velocity-time graph: acceleration and distance", {"points": "list of [t in s, v in m/s]"},
                _rec_vt, _solve_vt, ["A velocity-time graph passes through (0, 0), (4, 20), (10, 20) and (14, 0). Find the acceleration in each part and the total distance."], PHY))


# ================================================================ Ch 5: hydraulic press

SMALL = ["small", "smaller", "narrow", "ছোট", "ক্ষুদ্র", "সরু", "input", "first", "প্রথম"]
LARGE = ["large", "larger", "big", "bigger", "wide", "বড়", "বড়", "প্রশস্ত", "output", "second", "দ্বিতীয়", "load", "car", "গাড়ি", "গাড়ি", "lift"]


def _rec_hydraulic(text: str):
    if not has(text, "hydraulic", "হাইড্রোলিক", "জলচাপ যন্ত্র", "পাস্কেল", "pascal's", "piston", "পিস্টন", "ব্রামা"):
        return None
    low = normalize(text).lower()
    qs = quantities(text)
    F = {"1": None, "2": None}
    A = {"1": None, "2": None}
    notes = []

    def side(pos):
        # the sentence the number is in: if it names only one piston, that's the one
        a = max(low.rfind(". ", 0, pos), low.rfind("।", 0, pos), 0)
        b = min([x for x in (low.find(". ", pos), low.find("।", pos)) if x >= 0] or [len(low)])
        sent = low[a:b]
        s_in, l_in = any(w in sent for w in SMALL), any(w in sent for w in LARGE)
        if s_in != l_in:
            return "1" if s_in else "2"
        before = low[max(0, pos - 50):pos]
        bs = max((before.rfind(w) for w in SMALL), default=-1)
        bl = max((before.rfind(w) for w in LARGE), default=-1)
        if bs >= 0 or bl >= 0:
            return "1" if bs > bl else "2"
        ds, dl = _near(pos, low, SMALL, 25), _near(pos, low, LARGE, 25)
        if ds is None and dl is None:
            return None
        return "1" if dl is None or (ds is not None and ds <= dl) else "2"
    # "the small and large pistons have radii 2 cm and 20 cm": both named before both numbers, so go by order
    both_first = re.search(r"(small|smaller|ছোট)\w*\s+(?:and|ও|এবং)\s+(?:the\s+)?(large|larger|big|বড়|বড়)", low)
    order_sides = iter(["1", "2"]) if both_first else None
    free_areas, free_forces = [], []
    last_len = None
    for q in qs:
        if q.dim == "force" or q.dim == "mass":
            val = q.value * (G if q.dim == "mass" else 1)
            if q.dim == "mass":
                notes.append(q.raw)
            s = side(q.pos)
            if s and F[s] is None:
                F[s] = val
            else:
                free_forces.append((q.pos, val))
        elif q.dim in ("area", "len"):
            if q.dim == "len":
                d = _near(q.pos, low, ["diameter", "ব্যাস"], 60)
                r = _near(q.pos, low, ["radius", "radii", "ব্যাসার্ধ"], 60)
                if d is None and r is None and last_len and q.pos - last_len[0] < 25:
                    d, r = last_len[1]   # "2 cm and 20 cm": the second is the same kind as the first
                if d is None and r is None:
                    continue
                last_len = (q.pos + len(q.raw), (d, r))
                rad = q.value / 2 if (d is not None and (r is None or d < r)) else q.value
                val = math.pi * rad * rad
            else:
                val = q.value
            s = next(order_sides) if order_sides else side(q.pos)
            if s and A[s] is None:
                A[s] = val
            else:
                free_areas.append(val)
    for val in sorted(free_areas):
        k = "1" if A["1"] is None else "2"
        if A[k] is None:
            A[k] = val
    for _, val in free_forces:
        k = "1" if F["1"] is None else "2" if F["2"] is None else None
        if k:
            F[k] = val
    ratio = re.search(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)", low)
    if ratio and A["1"] is None and A["2"] is None and has(text, "area", "ক্ষেত্রফল", "radius", "ব্যাসার্ধ", "diameter", "ব্যাস"):
        a, b = float(ratio.group(1)), float(ratio.group(2))
        if has(text, "radius", "ব্যাসার্ধ", "diameter", "ব্যাস"):
            a, b = a * a, b * b
        A["1"], A["2"] = a, b
    known = sum(v is not None for v in (F["1"], F["2"], A["1"], A["2"]))
    if known != 3:
        return None
    want_mass = has(text, "mass", "ভর", "how heavy", "kg can", "কত কেজি")
    return {"F1": F["1"], "F2": F["2"], "A1": A["1"], "A2": A["2"], "mass_out": want_mass and F["2"] is None}


def _solve_hydraulic(p: dict) -> Result:
    F1, F2, A1, A2 = (p.get(k) for k in ("F1", "F2", "A1", "A2"))
    steps = [Step("প্যাসকেলের সূত্র: দুই পিস্টনে চাপ সমান, তাই F₁/A₁ = F₂/A₂", "Pascal's law: the pressure is the same on both pistons, so F₁/A₁ = F₂/A₂")]
    given = ", ".join(f"{k} = {fmt(v)} {'N' if k[0] == 'F' else 'm²' if v < 10 else ''}".strip() for k, v in (("F1", F1), ("F2", F2), ("A1", A1), ("A2", A2)) if v is not None)
    steps.append(Step(bn("দেওয়া আছে: " + given.replace("m²", "মি²").replace(" N", " নিউটন")), "Given: " + given))
    if F2 is None:
        F2 = F1 * A2 / A1
        steps.append(Step(bn(f"F₂ = F₁ × A₂ / A₁ = {fmt(F1)} × {fmt(A2)} / {fmt(A1)} = {fmt(F2)} নিউটন"), f"F₂ = F₁ × A₂ / A₁ = {fmt(F1)} × {fmt(A2)} / {fmt(A1)} = {fmt(F2)} N"))
        val, name, unit = F2, "F₂ (large piston)", "N"
        if p.get("mass_out"):
            steps.append(Step(bn(f"তোলা যাবে এমন ভর = F₂ / g = {fmt(F2)} / 9.8 = {fmt(F2 / G)} কেজি"), f"Mass that can be lifted = F₂ / g = {fmt(F2)} / 9.8 = {fmt(F2 / G)} kg"))
            en = f"F₂ = {fmt(F2)} N, so it can lift {fmt(F2 / G)} kg"
            return Result("phy_hydraulic", en, bn(f"F₂ = {fmt(F2)} নিউটন, অর্থাৎ {fmt(F2 / G)} কেজি তোলা যাবে"), steps, "F₁/A₁ = F₂/A₂", "F₁/A₁ = F₂/A₂", F2, {"subject": PHY, "unit": "N"})
    elif F1 is None:
        F1 = F2 * A1 / A2
        steps.append(Step(bn(f"F₁ = F₂ × A₁ / A₂ = {fmt(F2)} × {fmt(A1)} / {fmt(A2)} = {fmt(F1)} নিউটন"), f"F₁ = F₂ × A₁ / A₂ = {fmt(F2)} × {fmt(A1)} / {fmt(A2)} = {fmt(F1)} N"))
        val, name, unit = F1, "F₁ (small piston)", "N"
    elif A2 is None:
        A2 = F2 * A1 / F1
        steps.append(Step(bn(f"A₂ = F₂ × A₁ / F₁ = {fmt(A2)} মি²"), f"A₂ = F₂ × A₁ / F₁ = {fmt(A2)} m²"))
        val, name, unit = A2, "A₂ (large piston)", "m²"
    else:
        A1 = F1 * A2 / F2
        steps.append(Step(bn(f"A₁ = F₁ × A₂ / F₂ = {fmt(A1)} মি²"), f"A₁ = F₁ × A₂ / F₂ = {fmt(A1)} m²"))
        val, name, unit = A1, "A₁ (small piston)", "m²"
    steps.append(Step(bn(f"বল বৃদ্ধি (যান্ত্রিক সুবিধা) = A₂/A₁ = {fmt(A2 / A1)}"), f"Force multiplied (mechanical advantage) = A₂/A₁ = {fmt(A2 / A1)}"))
    en = f"{name} = {fmt(val)} {unit}"
    return Result("phy_hydraulic", en, bn(en.replace("small piston", "ছোট পিস্টন").replace("large piston", "বড় পিস্টন").replace(" N", " নিউটন").replace("m²", "মি²")),
                  steps, "দুই পিস্টনে চাপ সমান: F₁/A₁ = F₂/A₂", "Equal pressure on both pistons: F₁/A₁ = F₂/A₂", val, {"subject": PHY, "unit": unit})


register(Solver("phy_hydraulic", 5, "হাইড্রোলিক প্রেস (প্যাসকেলের সূত্র)", "Hydraulic press (Pascal's law)", {"F1": "N", "F2": "N", "A1": "m²", "A2": "m²"},
                _rec_hydraulic, _solve_hydraulic, ["In a hydraulic press the small piston has an area of 10 cm² and the large piston 500 cm². A force of 100 N is applied on the small piston. Find the force on the large piston."], PHY))


# ================================================================ Ch 6: mixing (heat lost = heat gained)

FINAL = ["final", "resulting", "result", "mixture", "equilibrium", "becomes", "চূড়ান্ত", "চূড়ান্ত", "মিশ্রণের", "সাম্য", "শেষ তাপমাত্রা", "হয়", "দাঁড়ায়", "দাঁড়ায়", "common"]
WATER = ["water", "পানি", "জল"]
OTHER_SUBSTANCES = ["copper", "iron", "metal", "brass", "aluminium", "aluminum", "lead", "steel", "glass", "oil", "kerosene", "tea", "milk", "ball", "কপার", "তামা", "লোহা", "ধাতু", "পিতল", "অ্যালুমিনিয়াম", "সীসা", "কাচ", "তেল", "কেরোসিন", "বল"]


def _rec_mixing(text: str):
    if not has(text, "mix", "মিশ্র", "মেশা", "মিশা", "poured", "ঢাল", "dropped into", "placed in", "put into", "immersed in", "ডুবা", "ছেড়ে দেওয়া হয়", "রাখা হয়"):
        return None
    low = normalize(text).lower()
    qs = quantities(text)
    temps = [q for q in qs if q.dim == "temp"]
    if len(temps) < 2:
        return None
    final = None
    bodies = []
    for q in temps:
        before = low[max(0, q.pos - 40):q.pos]
        after = low[q.pos + len(q.raw):q.pos + len(q.raw) + 12]
        if final is None and (any(w in before for w in FINAL[:9] + ["শেষ", "common"]) or re.search(r"temperature (?:of the mixture|becomes|is)\s*$", before)
                              or ("হয়" in after or "দাঁড়ায়" in after or "দাঁড়ায়" in after)) and len(temps) >= 3:
            final = q.value
            continue
        if final is None and len(temps) == 3 and q is temps[-1]:
            final = q.value
            continue
        bodies.append({"T": q.value, "pos": q.pos, "m": None, "c": None})
    if len(bodies) != 2:
        return None
    for q in qs:
        if q.dim not in ("mass", "shc"):
            continue
        cand = sorted((abs(b["pos"] - q.pos), i) for i, b in enumerate(bodies) if b["m" if q.dim == "mass" else "c"] is None)
        if cand:
            bodies[cand[0][1]]["m" if q.dim == "mass" else "c"] = q.value
    bangla = bool(re.search(r"[ঀ-৿]", text))
    for b in bodies:
        # the substance is named before "at 20 °C" in English, after "২০ °C তাপমাত্রার" in Bangla
        b["ctx"] = low[b["pos"]:b["pos"] + 40] if bangla else low[max(0, b["pos"] - 35):b["pos"]]
    asks_c = has(text, "specific heat", "আপেক্ষিক তাপ")
    same = False
    if all(b["c"] is None for b in bodies) and not asks_c:
        if any(any(w in low for w in WATER) for _ in [0]) and not has(text, *OTHER_SUBSTANCES):
            for b in bodies:
                b["c"] = 4200.0
        elif not has(text, *OTHER_SUBSTANCES):
            bodies[0]["c"] = bodies[1]["c"] = 1.0  # same liquid: c cancels
            same = True
        else:
            return None
    else:
        for b in bodies:
            if b["c"] is None and any(w in b["ctx"] for w in WATER):
                b["c"] = 4200.0
    for b in bodies:
        b.pop("ctx", None)
    unknown = [k for k in ("m", "c") for b in bodies if b[k] is None] + ([] if final is not None else ["θ"])
    if len(unknown) != 1:
        return None
    return {"bodies": [{k: b[k] for k in ("m", "c", "T")} for b in bodies], "final": final, "same_c": same}


def _solve_mixing(p: dict) -> Result:
    th = sp.Symbol("θ")
    b1, b2 = p["bodies"]
    syms = {}
    vals = []
    for i, b in enumerate((b1, b2), 1):
        m = b["m"] if b["m"] is not None else syms.setdefault("m", sp.Symbol(f"m{i}"))
        c = b["c"] if b["c"] is not None else syms.setdefault("c", sp.Symbol(f"c{i}"))
        vals.append((m, c, b["T"]))
    final = p["final"] if p["final"] is not None else th
    hot, cold = sorted(vals, key=lambda v: -v[2])
    eq = sp.Eq(hot[0] * hot[1] * (hot[2] - final), cold[0] * cold[1] * (final - cold[2]))
    unk = list(eq.free_symbols)[0]
    sol = float(sp.solve(eq, unk)[0])

    def c_txt(c):
        return "c" if p["same_c"] else (fmt(c) if not isinstance(c, sp.Symbol) else str(c))
    m_txt = lambda m: fmt(m) if not isinstance(m, sp.Symbol) else str(m)
    f_txt = fmt(final) if not isinstance(final, sp.Symbol) else "θ"
    steps = [Step("গরম বস্তু যে তাপ হারায় = ঠান্ডা বস্তু যে তাপ পায় (তাপের আদান-প্রদানে তাপ হারায় না)।", "Heat lost by the hot body = heat gained by the cold body."),
             Step("Q = mcΔθ (ভর কেজিতে, c জুল/(কেজি·কেলভিন), পানির c = 4200)", "Q = mcΔθ (mass in kg, c in J/(kg·K); water c = 4200)")]
    if p["same_c"]:
        steps.append(Step("দুটোই একই পদার্থ, তাই c দুই পাশে কেটে যায়।", "Both are the same substance, so c cancels."))
    line = f"{m_txt(hot[0])} × {c_txt(hot[1])} × ({fmt(hot[2])} − {f_txt}) = {m_txt(cold[0])} × {c_txt(cold[1])} × ({f_txt} − {fmt(cold[2])})"
    steps.append(Step(bn(line), line))
    name_en = {"θ": "final temperature θ", "m1": "mass m", "m2": "mass m", "c1": "specific heat c", "c2": "specific heat c"}[str(unk)]
    name_bn = {"θ": "মিশ্রণের তাপমাত্রা θ", "m1": "ভর m", "m2": "ভর m", "c1": "আপেক্ষিক তাপ c", "c2": "আপেক্ষিক তাপ c"}[str(unk)]
    unit = {"θ": "°C", "m1": "kg", "m2": "kg", "c1": "J/(kg·K)", "c2": "J/(kg·K)"}[str(unk)]
    steps.append(Step(bn(f"∴ {name_bn} = {fmt(sol)} {unit_bn(unit)}"), f"∴ {name_en} = {fmt(sol)} {unit}"))
    if unit == "kg" and sol < 1:
        steps.append(Step(bn(f"= {fmt(sol * 1000)} গ্রাম"), f"= {fmt(sol * 1000)} g"))
    en = f"{name_en} = {fmt(sol)} {unit}"
    return Result("phy_mixing", en, bn(f"{name_bn} = {fmt(sol)} {unit_bn(unit)}"), steps, "হারানো তাপ = গৃহীত তাপ; m₁c₁(θ₁ − θ) = m₂c₂(θ − θ₂)",
                  "Heat lost = heat gained; m₁c₁(θ₁ − θ) = m₂c₂(θ − θ₂)", sol, {"subject": PHY, "unit": unit})


register(Solver("phy_mixing", 6, "গরম ও ঠান্ডা মেশানো (হারানো তাপ = গৃহীত তাপ)", "Mixing hot and cold bodies (heat lost = heat gained)",
                {"bodies": "two of {m kg, c J/(kg·K), T °C}", "final": "final temperature °C or null"}, _rec_mixing, _solve_mixing,
                ["200 g of water at 80 °C is mixed with 300 g of water at 20 °C. Find the final temperature.",
                 "A 0.5 kg piece of copper at 100 °C is dropped into 1 kg of water at 20 °C. The final temperature is 23.6 °C. Find the specific heat of copper."], PHY))


# ================================================================ Ch 6: area and volume expansion

def V(name, dim, words, bn_="", en="", default=None):
    return Var(name, dim, words, bn_, en, default)


S, E = sp.Symbol, sp.Eq
_AV = register_topic(Topic("phy_expansion_av", 6, PHY, "ক্ষেত্র ও আয়তন প্রসারণ", "Area and volume expansion",
    ["expansion", "প্রসারণ", "expand", "প্রসারিত", "heated", "উত্তপ্ত"],
    [V("α", "alpha", ["linear", "দৈর্ঘ্য প্রসারণ", "α"], "দৈর্ঘ্য প্রসারণ সহগ", "linear expansion coefficient"),
     V("β", "alpha", ["area expansion", "superficial", "areal", "ক্ষেত্র প্রসারণ", "β"], "ক্ষেত্র প্রসারণ সহগ", "area expansion coefficient"),
     V("γ", "alpha", ["volume expansion", "cubical", "আয়তন প্রসারণ", "আয়তন প্রসারণ", "γ"], "আয়তন প্রসারণ সহগ", "volume expansion coefficient"),
     V("A1", "area", ["area", "ক্ষেত্রফল", "plate", "পাত"], "আদি ক্ষেত্রফল", "initial area"),
     V("A2", "area", ["new area", "final area", "শেষ ক্ষেত্রফল", "নতুন ক্ষেত্রফল", "area become", "ক্ষেত্রফল কত হবে"], "শেষ ক্ষেত্রফল", "final area"),
     V("V1", "vol", ["volume", "আয়তন", "আয়তন"], "আদি আয়তন", "initial volume"),
     V("V2", "vol", ["new volume", "final volume", "শেষ আয়তন", "নতুন আয়তন", "volume become", "আয়তন কত হবে"], "শেষ আয়তন", "final volume"),
     V("ΔA", "area", ["increase in area", "ক্ষেত্রফল বৃদ্ধি", "change in area"], "ক্ষেত্রফল বৃদ্ধি", "increase in area"),
     V("ΔV", "vol", ["increase in volume", "আয়তন বৃদ্ধি", "change in volume"], "আয়তন বৃদ্ধি", "increase in volume"),
     V("θ1", "temp", ["from", "থেকে", "initial", "আদি", "at"], "আদি তাপমাত্রা", "initial temperature"),
     V("θ2", "temp", ["to", "পর্যন্ত", "final", "শেষ"], "শেষ তাপমাত্রা", "final temperature"),
     V("Δθ", "temp", ["rise", "increase in temperature", "তাপমাত্রা বৃদ্ধি", "by"], "তাপমাত্রা বৃদ্ধি", "temperature rise")],
    [Formula("β = 2α", E(S("β"), 2 * S("α"))), Formula("γ = 3α", E(S("γ"), 3 * S("α"))),
     Formula("Δθ = θ₂ − θ₁", E(S("Δθ"), S("θ2") - S("θ1"))),
     Formula("ΔA = βA₁Δθ", E(S("ΔA"), S("β") * S("A1") * S("Δθ"))), Formula("A₂ = A₁ + ΔA", E(S("A2"), S("A1") + S("ΔA"))),
     Formula("ΔV = γV₁Δθ", E(S("ΔV"), S("γ") * S("V1") * S("Δθ"))), Formula("V₂ = V₁ + ΔV", E(S("V2"), S("V1") + S("ΔV")))],
    ["The linear expansion coefficient of copper is 1.7 × 10^-5 /°C. Find its volume expansion coefficient.",
     "A metal plate of area 2 m² is heated from 20 °C to 120 °C. α = 1.2 × 10^-5 /°C. Find the new area."],
    "β = 2α, γ = 3α; বৃদ্ধি = সহগ × আদি মান × তাপমাত্রা বৃদ্ধি।", "β = 2α, γ = 3α; increase = coefficient × initial value × temperature rise.", needs=1,
    ask_words={"β": ["area expansion", "ক্ষেত্র প্রসারণ"], "γ": ["volume expansion", "আয়তন প্রসারণ", "আয়তন প্রসারণ"], "α": ["linear expansion", "দৈর্ঘ্য প্রসারণ"]}))
_av_rec = None


def _wrap_av():
    from .base import REGISTRY
    from .science import TOPICS, assign, asked, chain, solve_topic
    s = REGISTRY["phy_expansion_av"]
    topic = TOPICS["phy_expansion_av"]
    coef = [("α", ["linear", "দৈর্ঘ্য প্রসারণ", "দৈর্ঘ্য-প্রসারণ", "α"]), ("β", ["area", "superficial", "areal", "ক্ষেত্র", "β"]),
            ("γ", ["volume", "cubical", "আয়তন", "আয়তন", "γ"])]

    def which(segment):
        best = None
        for name, words in coef:
            for w in words:
                i = segment.rfind(w)
                if i >= 0 and (best is None or i > best[0]):
                    best = (i, name)
        return best[1] if best else None

    def read(text):
        low = normalize(text).lower()
        known, _ = assign(topic, text)
        for k in ("α", "β", "γ"):
            known.pop(k, None)
        for q in quantities(text):
            if q.dim == "alpha":
                name = which(low[max(0, q.pos - 60):q.pos]) or which(low[q.pos:q.pos + 40]) or "α"
                known.setdefault(name, q.value)
        target = None
        m = re.search(r"(find|calculate|determine|what|নির্ণয়|নির্ণয়|কত|বের)", low)
        tail = low[m.start():] if m else low
        if re.search(r"(volume|cubical|আয়তন|আয়তন)\s*(expansion|প্রসারণ)\s*(coefficient|সহগ)?|coefficient of (volume|cubical)", tail):
            target = "γ"
        elif re.search(r"(area|superficial|areal|ক্ষেত্র)\s*(expansion|প্রসারণ)\s*(coefficient|সহগ)?|coefficient of (area|superficial)", tail):
            target = "β"
        elif re.search(r"(linear|দৈর্ঘ্য)\s*(expansion|প্রসারণ)", tail):
            target = "α"
        elif re.search(r"increase in area|ক্ষেত্রফল বৃদ্ধি|change in area", tail):
            target = "ΔA"
        elif re.search(r"increase in volume|আয়তন বৃদ্ধি|আয়তন বৃদ্ধি|change in volume", tail):
            target = "ΔV"
        elif re.search(r"area|ক্ষেত্রফল", tail):
            target = "A2"
        elif re.search(r"volume|আয়তন|আয়তন", tail):
            target = "V2"
        if target in known:
            target = None
        return known, target or asked(topic, text, known)

    def rec(text):
        if not has(text, "area", "ক্ষেত্র", "volume", "আয়তন", "আয়তন", "superficial", "cubical", "areal", "β", "γ"):
            return None
        if not has(text, "expansion", "প্রসারণ", "expand", "প্রসারিত", "heated", "উত্তপ্ত", "α", "β", "γ"):
            return None
        known, target = read(text)
        if not known or not target or not chain(topic, known, target):
            return None
        return {"known": known, "target": target, "text": text}

    def sol(p):
        r = solve_topic(topic, p.get("text", ""), p["target"], {k: float(v) for k, v in p["known"].items()})
        t = p["target"]
        if t in ("A2", "V2"):
            got = chain(topic, {k: float(v) for k, v in p["known"].items()}, t)[0]
            inc = got["ΔA" if t == "A2" else "ΔV"]
            u = "m²" if t == "A2" else "m³"
            nm = ("final area", "শেষ ক্ষেত্রফল") if t == "A2" else ("final volume", "শেষ আয়তন")
            r.answer_en = f"{nm[0]} {t} = {r.value:.6g} {u} (increase {inc:.4g} {u})"
            r.answer_bn = bn(f"{nm[1]} {t} = {r.value:.6g} {unit_bn(u)} (বৃদ্ধি {inc:.4g} {unit_bn(u)})")
        return r
    s.recognize, s.solve = rec, sol
_wrap_av()


# ================================================================ Ch 11: mixed series-parallel circuits

_R = r"(\d+(?:\.\d+)?)\s*(?:ohms?\b|ω|ওহম|ওহম|ওম)"
_KIND = [("p", r"parallel|সমান্তরাল"), ("s", r"series|শ্রেণি|শ্রেণী|সিরিজ")]


def _comb(kind, vals):
    vals = [Fraction(v).limit_denominator(10 ** 6) for v in vals]
    return sum(vals) if kind == "s" else 1 / sum(1 / v for v in vals)


def _rec_mixed_circuit(text: str):
    t = normalize(text).lower()
    if not (re.search(_KIND[0][1], t) and re.search(_KIND[1][1], t)):
        return None
    if not re.search(_R, t):
        return None
    events = []
    # "a parallel combination of 6 Ω and 3 Ω": a group that comes after its marker
    fwd = []
    for m in re.finditer(r"(parallel|series|সমান্তরাল|শ্রেণি|শ্রেণী)\w*\s+(?:combination|arrangement|connection|সমবায়|সমবায়)\s+of\s+((?:" + _R + r"[\s,]*(?:and|ও|এবং)?\s*)+)", t):
        vals = [float(x) for x in re.findall(_R, m.group(2))]
        if len(vals) >= 2:
            kind = "p" if m.group(1).startswith(("parallel", "সমান্তরাল")) else "s"
            fwd.append((m.start(), m.end(), kind, vals))
    def inside(pos):
        return any(a <= pos < b for a, b, _, _ in fwd)
    for a, b, kind, vals in fwd:
        events.append((a, "G", (kind, vals)))
    for m in re.finditer(_R, t):
        if not inside(m.start()):
            events.append((m.start(), "R", float(m.group(1))))
    for kind, pat in _KIND:
        for m in re.finditer(pat, t):
            if not inside(m.start()):
                events.append((m.start(), "M", kind))
    events.sort(key=lambda e: e[0])
    groups, pending, connectors = [], [], []
    for _, typ, val in events:
        if typ == "R":
            pending.append(val)
        elif typ == "G":
            groups.append(val)
        else:
            if len(pending) >= 2:
                groups.append((val, pending))
                pending = []
            else:
                connectors.append(val)
    if not groups or (not pending and len(groups) < 2):
        return None
    kinds = {g[0] for g in groups}
    conn = connectors[-1] if connectors else ({"s", "p"} - kinds).pop() if len(kinds) == 1 else None
    if conn is None:
        return None
    volt = next((q.value for q in quantities(text) if q.dim == "volt"), None)
    return {"groups": [[k, v] for k, v in groups], "rest": pending, "join": conn, "voltage": volt}


def _solve_mixed_circuit(p: dict) -> Result:
    word = {"s": ("শ্রেণি", "series"), "p": ("সমান্তরাল", "parallel")}
    steps, parts = [], []
    for i, (kind, vals) in enumerate(p["groups"], 1):
        r = _comb(kind, vals)
        rule = " + ".join(fmt(v) for v in vals) if kind == "s" else "1/(" + " + ".join(f"1/{fmt(v)}" for v in vals) + ")"
        steps.append(Step(bn(f"{word[kind][0]} সমবায় ({', '.join(fmt(v) for v in vals)} ওহম): R = {rule} = {fmt(float(r))} ওহম"),
                          f"{word[kind][1].capitalize()} group ({', '.join(fmt(v) for v in vals)} Ω): R = {rule} = {fmt(float(r))} Ω"))
        parts.append(r)
    parts += [Fraction(v).limit_denominator(10 ** 6) for v in p["rest"]]
    total = _comb(p["join"], parts)
    j = p["join"]
    rule = " + ".join(fmt(float(v)) for v in parts) if j == "s" else "1/(" + " + ".join(f"1/{fmt(float(v))}" for v in parts) + ")"
    steps.append(Step(bn(f"এগুলো {word[j][0]}তে যুক্ত: R = {rule} = {fmt(float(total))} ওহম"), f"These are joined in {word[j][1]}: R = {rule} = {fmt(float(total))} Ω"))
    frac = f" ({total.numerator}/{total.denominator})" if total.denominator != 1 and total.denominator < 100 else ""
    en = f"Equivalent resistance R = {fmt(float(total))} Ω{frac}"
    bn_ = f"তুল্যরোধ R = {fmt(float(total))} ওহম{frac}"
    if p.get("voltage"):
        I = p["voltage"] / float(total)
        steps.append(Step(bn(f"মোট প্রবাহ I = V / R = {fmt(p['voltage'])} / {fmt(float(total))} = {fmt(I)} অ্যাম্পিয়ার"), f"Total current I = V / R = {fmt(p['voltage'])} / {fmt(float(total))} = {fmt(I)} A"))
        en += f"; current I = {fmt(I)} A"
        bn_ += f"; প্রবাহ I = {fmt(I)} অ্যাম্পিয়ার"
    return Result("phy_network_mixed", en, bn(bn_), steps, "আগে ভেতরের সমবায়টির তুল্যরোধ বের করো, তারপর বাকিগুলোর সাথে যোগ করো।",
                  "First find the inner group's resistance, then combine it with the rest.", float(total), {"subject": PHY, "unit": "Ω"})


register(Solver("phy_network_mixed", 11, "শ্রেণি ও সমান্তরাল মিশ্র সমবায়", "Series and parallel resistors together",
                {"groups": "list of [s|p, [ohms]]", "rest": "other resistances", "join": "s|p", "voltage": "optional V"}, _rec_mixed_circuit, _solve_mixed_circuit,
                ["Two resistors of 6 Ω and 3 Ω are connected in parallel and the combination is connected in series with a 4 Ω resistor. Find the equivalent resistance."], PHY))


# ================================================================ Ch 13: half-life

HALF = ["half-life", "half life", "halflife", "অর্ধায়ু", "অর্ধ-আয়ু", "অর্ধ আয়ু", "অর্ধজীবন", "ardhayu"]
REMAIN = ["remain", "left", "অবশিষ্ট", "থাকবে", "থাকে", "বাকি", "undecayed"]
INITIAL = ["initial", "originally", "আদি", "শুরুতে", "প্রথমে", "start"]


def _rec_half_life(text: str):
    if not has(text, *HALF):
        return None
    low = normalize(text).lower()
    qs = quantities(text)
    times = [q for q in qs if q.dim == "time"]
    T = t = None
    unit = None
    near = sorted(((_near(q.pos, low, HALF, 70) if _near(q.pos, low, HALF, 70) is not None else 999, i) for i, q in enumerate(times)))
    asks_T = bool(re.search(r"(?:find|calculate|determine|what is|what's)\s+(?:the\s+|its\s+)?(?:half[- ]?life)|(?:অর্ধায়ু|অর্ধ-আয়ু|অর্ধজীবন)\s*(?:কত|নির্ণয়|নির্ণয়|বের)", low))
    if times and near[0][0] < 999 and not asks_T:
        Tq = times[near[0][1]]
        T = Tq.value
        unit = re.sub(r"^[-\d.\s×x*^()e]+", "", Tq.raw).strip().lower()
        rest = [q for i, q in enumerate(times) if i != near[0][1]]
    else:
        rest = list(times)
    if rest:
        t = rest[0].value
        unit = unit or re.sub(r"^[-\d.\s×x*^()e]+", "", rest[0].raw).strip().lower()
    amounts = [q for q in qs if q.dim == "mass"]
    kind = "g"
    if not amounts:
        amounts = [q for q in qs if q.dim == "pct"]
        kind = "%"
    vals = [(q.value, q.pos) for q in amounts]
    if not vals:
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:(?:x|×|\*)\s*10\s*\^?\s*(-?\d+))?\s*(?:atoms|nuclei|পরমাণু|নিউক্লিয়াস|নিউক্লিয়াস)", low):
            vals.append((float(m.group(1)) * 10 ** int(m.group(2) or 0), m.start()))
        kind = "atoms"
    N0 = N = None
    for v, pos in vals:
        if N is None and _near(pos, low, REMAIN, 30) is not None and (N0 is not None or _near(pos, low, INITIAL, 20) is None) and len(vals) > 1:
            N = v
        elif N0 is None:
            N0 = v
        elif N is None:
            N = v
    frac = has(text, "fraction", "ভগ্নাংশ", "অংশ", "percentage", "শতকরা", "how much", "কত")
    if kind == "%" and N0 is not None and N is None and len(vals) == 1:
        N, N0 = N0, 100.0
    if N0 is None and frac:
        N0 = 1.0 if kind != "%" else 100.0
        kind = "fraction" if kind != "%" else kind
    if has(text, "1/2", "1/4", "1/8", "1/16", "এক-চতুর্থাংশ", "one-fourth", "one fourth", "one-eighth") and N is None:
        m = re.search(r"1\s*/\s*(\d+)", low)
        n = float(m.group(1)) if m else (4.0 if has(text, "চতুর্থ", "fourth") else 8.0)
        N0, N, kind = 1.0, 1.0 / n, "fraction"
    unknown = [k for k, v in (("N0", N0), ("N", N), ("t", t), ("T", T)) if v is None]
    if len(unknown) != 1:
        return None
    return {"N0": N0, "N": N, "t": t, "T": T, "unit": unit or "s", "kind": kind}


def _solve_half_life(p: dict) -> Result:
    f = UNITS.get(p["unit"], ("time", 1))[1]
    N0, N, t, T = p["N0"], p["N"], p["t"], p["T"]
    tu = (lambda x: fmt(x / f) + " " + p["unit"])
    qu = {"g": " kg", "%": "%", "atoms": " atoms", "fraction": ""}[p["kind"]]
    q = (lambda x: fmt(x * 1000) + " g") if p["kind"] == "g" else (lambda x: fmt(x) + qu)
    steps = [Step("তেজস্ক্রিয় ক্ষয়: N = N₀ × (½)^n, যেখানে n = t / T (অর্ধায়ুর সংখ্যা)", "Radioactive decay: N = N₀ × (½)^n, where n = t / T (number of half-lives)")]
    if N is None:
        n = t / T
        N = N0 * 0.5 ** n
        steps.append(Step(bn(f"n = {tu(t)} / {tu(T)} = {fmt(n)}"), f"n = {tu(t)} / {tu(T)} = {fmt(n)}"))
        steps.append(Step(bn(f"N = {q(N0)} × (½)^{fmt(n)} = {q(N)}"), f"N = {q(N0)} × (½)^{fmt(n)} = {q(N)}"))
        if p["kind"] in ("g", "atoms"):
            steps.append(Step(bn(f"ক্ষয় হয়েছে = {q(N0 - N)}"), f"Decayed = {q(N0 - N)}"))
        en, val = f"Remaining N = {q(N)}" + (f" (= {fmt(N / N0)} of the original)" if p["kind"] != "fraction" else f" of the original (= {fmt(100 * N / N0)}%)"), N
        bn_ = f"অবশিষ্ট N = {q(N)}"
        if p["kind"] == "fraction":
            fr = Fraction(N).limit_denominator(1024)
            en = f"Remaining fraction = {fr.numerator}/{fr.denominator} (= {fmt(100 * N)}%)"
            bn_ = f"অবশিষ্ট অংশ = {fr.numerator}/{fr.denominator} (= {fmt(100 * N)}%)"
    elif N0 is None:
        n = t / T
        N0 = N / 0.5 ** n
        steps.append(Step(bn(f"n = {fmt(n)}; N₀ = N × 2^n = {q(N)} × 2^{fmt(n)} = {q(N0)}"), f"n = {fmt(n)}; N₀ = N × 2^n = {q(N)} × 2^{fmt(n)} = {q(N0)}"))
        en, bn_, val = f"Initial amount N₀ = {q(N0)}", f"আদি পরিমাণ N₀ = {q(N0)}", N0
    else:
        n = math.log(N0 / N, 2)
        steps.append(Step(bn(f"N₀/N = {fmt(N0 / N)} = 2^n → n = {fmt(n)}"), f"N₀/N = {fmt(N0 / N)} = 2^n → n = {fmt(n)}"))
        if t is None:
            t = n * T
            steps.append(Step(bn(f"t = n × T = {fmt(n)} × {tu(T)} = {tu(t)}"), f"t = n × T = {fmt(n)} × {tu(T)} = {tu(t)}"))
            en, bn_, val = f"Time t = {tu(t)}", f"সময় t = {tu(t)}", t / f
        else:
            T = t / n
            steps.append(Step(bn(f"T = t / n = {tu(t)} / {fmt(n)} = {tu(T)}"), f"T = t / n = {tu(t)} / {fmt(n)} = {tu(T)}"))
            en, bn_, val = f"Half-life T = {tu(T)}", f"অর্ধায়ু T = {tu(T)}", T / f
    unit_bn_map = {"days": "দিন", "day": "দিন", "years": "বছর", "year": "বছর", "hours": "ঘণ্টা", "hour": "ঘণ্টা", "minutes": "মিনিট", "minute": "মিনিট", "s": "সেকেন্ড"}
    bn_ = bn_.replace(" " + p["unit"], " " + unit_bn_map.get(p["unit"], p["unit"])).replace(" g", " গ্রাম").replace(" atoms", " পরমাণু")
    return Result("phy_half_life", en, bn(bn_), steps, "প্রতি অর্ধায়ুতে পরিমাণ অর্ধেক হয়: N = N₀(½)^(t/T)", "Every half-life the amount halves: N = N₀(½)^(t/T)",
                  val, {"subject": PHY})


register(Solver("phy_half_life", 13, "অর্ধায়ু ও তেজস্ক্রিয় ক্ষয়", "Half-life and radioactive decay", {"N0": "initial amount", "N": "remaining", "t": "time", "T": "half-life", "unit": "time unit"},
                _rec_half_life, _solve_half_life, ["The half-life of a radioactive substance is 5 days. How much of 80 g remains after 15 days?",
                                                   "100 g of a radioactive element becomes 25 g in 12 years. Find its half-life."], PHY))


# ================================================================ Ch 13: number systems (binary, octal, hexadecimal)

BASES = {"binary": 2, "বাইনারি": 2, "দ্বিমিক": 2, "দ্বি-আংকিক": 2, "octal": 8, "অক্টাল": 8, "hexadecimal": 16, "hex": 16, "হেক্সাডেসিমাল": 16,
         "decimal": 10, "দশমিক": 10, "ডেসিমাল": 10}
DIG = "0123456789ABCDEF"


def _base_word_at(s: str):
    s = s.lower()
    for w in sorted(BASES, key=len, reverse=True):
        if re.search((r"(?<![a-z])" + w + r"(?![a-z])") if w.isascii() else re.escape(w), s):
            return BASES[w]
    return None


def to_base(value: Fraction, base: int, places: int = 8):
    whole, frac = int(value), value - int(value)
    digits, steps = "", []
    n = whole
    if n == 0:
        digits = "0"
    while n > 0:
        steps.append((n, n // base, n % base))
        digits = DIG[n % base] + digits
        n //= base
    fsteps, fd = [], ""
    k = 0
    while frac and k < places:
        frac *= base
        d = int(frac)
        fsteps.append((frac, d))
        fd += DIG[d]
        frac -= d
        k += 1
    return digits + ("." + fd if fd else ""), steps, fsteps


def from_base(s: str, base: int) -> Fraction:
    s = s.upper()
    if "." in s:
        w, f = s.split(".", 1)
    else:
        w, f = s, ""
    v = Fraction(0)
    for ch in w:
        v = v * base + DIG.index(ch)
    for i, ch in enumerate(f, 1):
        v += Fraction(DIG.index(ch), base ** i)
    return v


def _rec_number_system(text: str):
    t = normalize(text).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    named = re.search(r"(?<![a-z])(binary|octal|hexadecimal|hex|base\s*(?:2|8|16))(?![a-z])|বাইনারি|দ্বিমিক|দ্বি-আংকিক|অক্টাল|হেক্সাডেসিমাল", t.lower())
    if not named and \
            not re.search(r"\(\s*[0-9A-Fa-f]+(?:\.[0-9A-Fa-f]+)?\s*\)\s*_?\s*(2|8|16)\b", t):
        return None
    low = t.lower()
    # binary arithmetic: "1011 + 110", "add 1011 and 1101 in binary"
    ar = re.search(r"\b([01]+(?:\.[01]+)?)\s*([+\-×x*])\s*([01]+(?:\.[01]+)?)\b", t)
    if ar and _base_word_at(low) == 2 and not re.search(r"\b[2-9]", ar.group(0)):
        return {"op": ar.group(2), "a": ar.group(1), "b": ar.group(3)}
    ar2 = re.search(r"(add|sum|যোগ|subtract|বিয়োগ|বিয়োগ|multiply|গুণ)\D{0,20}?\b([01]+)\b\D{0,10}?\b([01]+)\b", low)
    if ar2 and _base_word_at(low) == 2:
        op = {"add": "+", "sum": "+", "যোগ": "+", "subtract": "-", "বিয়োগ": "-", "বিয়োগ": "-", "multiply": "*", "গুণ": "*"}[ar2.group(1)]
        return {"op": op, "a": ar2.group(2), "b": ar2.group(3)}
    # conversion
    m = re.search(r"\(\s*([0-9A-Fa-f]+(?:\.[0-9A-Fa-f]+)?)\s*\)\s*_?\s*(2|8|10|16)\b", t) or re.search(r"\b([0-9A-Fa-f]+(?:\.[0-9A-Fa-f]+)?)\s*(?:base|_)\s*(2|8|10|16)\b", t)
    if m:
        num, src = m.group(1), int(m.group(2))
        rest = low[m.end():]
    else:
        m = re.search(r"\b(\d+(?:\.\d+)?|[0-9a-f]*[a-f][0-9a-f]*)\b", low)
        if not m:
            return None
        num = m.group(1)
        before = low[max(0, m.start() - 30):m.start()]
        after = low[m.end():m.end() + 30]
        src = _base_word_at(before) or (_base_word_at(after) if re.match(r"\s*(?:এর|কে|is|in)?\s*(?:binary|octal|hex|বাইনারি|দ্বিমিক|অক্টাল|হেক্সা)\s*(?:number|সংখ্যা)", after) else None) or 10
        rest = low[m.end():]
        if re.search(r"(?:from|থেকে)\s*$", before) or "from" in before:
            src = _base_word_at(before.split("from")[-1]) or src
    to = None
    tm = re.search(r"(?:to|into|in|এ|কে|তে)\s*(?:its\s*)?(?:an?\s*)?(binary|octal|hexadecimal|hex|decimal|বাইনারি|দ্বিমিক|অক্টাল|হেক্সাডেসিমাল|দশমিক|ডেসিমাল)", rest) \
        or re.search(r"(binary|octal|hexadecimal|hex|decimal|বাইনারি|দ্বিমিক|অক্টাল|হেক্সাডেসিমাল|দশমিক|ডেসিমাল)\s*(?:equivalent|সংখ্যায়|সংখ্যায়|এ|তে|রূপ|মান|সমতুল্য)", rest) \
        or re.search(r"(binary|octal|hexadecimal|hex|decimal|বাইনারি|দ্বিমিক|অক্টাল|হেক্সাডেসিমাল|দশমিক|ডেসিমাল)", rest)
    if tm:
        to = BASES[tm.group(1)]
    m2 = re.search(r"\b(?:to|into)\s*base\s*(2|8|10|16)", rest)
    if m2:
        to = int(m2.group(1))
    if to is None:
        to = 10 if src != 10 else None
    if to is None or to == src:
        return None
    try:
        from_base(num, src)
    except ValueError:
        return None
    return {"number": num, "from": src, "to": to}


def _solve_number_system(p: dict) -> Result:
    if "op" in p:
        a, b = from_base(p["a"], 2), from_base(p["b"], 2)
        op = p["op"]
        r = a + b if op == "+" else a - b if op == "-" else a * b
        neg = r < 0
        rs, _, _ = to_base(abs(r), 2)
        rs = ("-" if neg else "") + rs
        sym = {"+": "+", "-": "−", "*": "×", "×": "×", "x": "×"}[op]
        steps = [Step("বাইনারি নিয়ম: 0+0 = 0, 0+1 = 1, 1+1 = 10 (হাতে ১), 1+1+1 = 11", "Binary rules: 0+0 = 0, 0+1 = 1, 1+1 = 10 (carry 1), 1+1+1 = 11"),
                 Step(bn(f"যাচাই: ({p['a']})₂ = {a}, ({p['b']})₂ = {b}; {a} {sym} {b} = {r}"), f"Check: ({p['a']})₂ = {a}, ({p['b']})₂ = {b}; {a} {sym} {b} = {r}"),
                 Step(bn(f"{r} = ({rs})₂"), f"{r} = ({rs})₂")]
        ans = f"({p['a']})₂ {sym} ({p['b']})₂ = ({rs})₂"
        return Result("phy_number_system", ans, bn(ans), steps, "ডান দিক থেকে কলাম ধরে যোগ করো, ১+১ হলে ০ লিখে ১ হাতে রাখো।",
                      "Add column by column from the right; 1+1 is 0 carry 1.", rs, {"subject": PHY})
    num, src, to = p["number"].upper(), p["from"], p["to"]
    val = from_base(num, src)
    steps = []
    if src != 10:
        w = num.split(".")[0]
        terms = " + ".join(f"{d}×{src}^{len(w) - 1 - i}" for i, d in enumerate(w))
        if "." in num:
            terms += " + " + " + ".join(f"{d}×{src}^-{i}" for i, d in enumerate(num.split(".")[1], 1))
        dec = fmt(float(val))
        steps.append(Step(bn(f"স্থানীয় মান দিয়ে: ({num})_{src} = {terms} = {dec}"), f"By place values: ({num})_{src} = {terms} = {dec}"))
    if to == 10:
        res = fmt(float(val))
    else:
        res, whole, frac = to_base(val, to)
        if whole:
            steps.append(Step(bn(f"{to} দিয়ে বারবার ভাগ করি, ভাগশেষগুলো নিচ থেকে উপরে পড়ি:"), f"Divide by {to} again and again, read the remainders from bottom to top:"))
            for n, q, r_ in whole:
                steps.append(Step(bn(f"{n} ÷ {to} = {q}, ভাগশেষ {DIG[r_]}"), f"{n} ÷ {to} = {q}, remainder {DIG[r_]}"))
        if frac:
            steps.append(Step(bn(f"ভগ্নাংশ অংশকে {to} দিয়ে গুণ করি, পূর্ণ অংশগুলো উপর থেকে নিচে পড়ি:"), f"Multiply the fraction part by {to}, read the whole parts from top to bottom:"))
            for v, d in frac:
                steps.append(Step(bn(f"× {to} = {fmt(float(v))} → {DIG[d]}"), f"× {to} = {fmt(float(v))} → {DIG[d]}"))
    ans = f"({num})_{src} = ({res})_{to}"
    return Result("phy_number_system", ans, bn(ans), steps, "অন্য ভিত্তি থেকে দশমিকে: স্থানীয় মান; দশমিক থেকে অন্য ভিত্তিতে: বারবার ভাগ।",
                  "To decimal: place values; from decimal: divide repeatedly.", res, {"subject": PHY})


register(Solver("phy_number_system", 13, "সংখ্যা পদ্ধতি (বাইনারি, অক্টাল, হেক্সাডেসিমাল)", "Number systems (binary, octal, hexadecimal)",
                {"number": "digits", "from": "base", "to": "base", "op": "or + − × for binary arithmetic", "a": "binary", "b": "binary"},
                _rec_number_system, _solve_number_system, ["Convert 45 to binary.", "(101101)2 কে দশমিকে রূপান্তর কর।", "Add the binary numbers 1011 and 1101."], PHY))


# ================================================================ Ch 13: logic gates and Boolean expressions

GATES = {"and": "A.B", "or": "A+B", "not": "A'", "nand": "(A.B)'", "nor": "(A+B)'", "xor": "A⊕B", "xnor": "(A⊕B)'", "x-or": "A⊕B", "ex-or": "A⊕B", "exor": "A⊕B"}
GATES_BN = {"অ্যান্ড": "and", "এন্ড": "and", "অর": "or", "নট": "not", "ন্যান্ড": "nand", "নর": "nor", "এক্সঅর": "xor"}


class _BoolParser:
    """expr := term ('+' term)* ; term := xterm (['.'] xterm)* ; xterm := factor ('⊕' factor)* ; factor := atom "'"* | '(' expr ')' "'"* | ('!'|'¬') factor"""

    def __init__(self, s: str):
        self.s = s.replace(" ", "")
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def parse(self):
        node = self.expr()
        if self.i != len(self.s):
            raise ValueError("unexpected " + self.s[self.i:])
        return node

    def expr(self):
        node = self.term()
        while self.peek() == "+":
            self.i += 1
            node = ("or", node, self.term())
        return node

    def term(self):
        node = self.xterm()
        while self.peek() in (".", "*", "·") or (self.peek() and (self.peek().isalpha() or self.peek() in "(01!¬")):
            if self.peek() in (".", "*", "·"):
                self.i += 1
            node = ("and", node, self.xterm())
        return node

    def xterm(self):
        node = self.factor()
        while self.peek() == "⊕":
            self.i += 1
            node = ("xor", node, self.factor())
        return node

    def factor(self):
        c = self.peek()
        if c in ("!", "¬"):
            self.i += 1
            return ("not", self.factor())
        if c == "(":
            self.i += 1
            node = self.expr()
            if self.peek() != ")":
                raise ValueError("missing )")
            self.i += 1
        elif c.isalpha() and c.isupper():
            self.i += 1
            node = ("var", c)
        elif c in "01":
            self.i += 1
            node = ("const", int(c))
        else:
            raise ValueError("bad token")
        while self.peek() in ("'", "’"):
            self.i += 1
            node = ("not", node)
        return node


def _ev(n, env):
    k = n[0]
    if k == "var":
        return env[n[1]]
    if k == "const":
        return n[1]
    if k == "not":
        return 1 - _ev(n[1], env)
    a, b = _ev(n[1], env), _ev(n[2], env)
    return a & b if k == "and" else a | b if k == "or" else a ^ b


def _vars(n, acc):
    if n[0] == "var":
        acc.add(n[1])
    for c in n[1:]:
        if isinstance(c, tuple):
            _vars(c, acc)
    return acc


def _rec_logic(text: str):
    low = text.lower()
    if not has(text, "gate", "গেট", "truth table", "সত্যক সারণি", "সত্যক সারণী", "সত্য সারণি", "সত্যসারণি", "boolean", "বুলিয়ান", "বুলিয়ান", "logic", "লজিক"):
        return None
    t = normalize(text)
    for w, g in GATES_BN.items():
        low = low.replace(w, " " + g + " ")
    expr = None
    m = re.search(r"\b[Yy]\s*=\s*([A-D01().+·*'’⊕!¬ ]+)", t)
    if m and re.search(r"[A-D]", m.group(1)):
        expr = m.group(1).strip()
    gate = None
    if expr is None:
        gm = re.search(r"\b(xnor|nand|nor|xor|x-or|ex-or|exor|and|or|not)\b(?:\s*-?\s*gate|\s*গেট)?", low)
        if not gm:
            return None
        gate = gm.group(1)
        expr = GATES[gate]
        if has(text, "three-input", "three input", "3-input", "3 input", "তিন ইনপুট", "তিনটি ইনপুট") and gate not in ("not",):
            expr = expr.replace("B", "B" + {"and": ".C", "or": "+C", "nand": ".C", "nor": "+C", "xor": "⊕C", "xnor": "⊕C", "x-or": "⊕C", "ex-or": "⊕C", "exor": "⊕C"}[gate])
    try:
        tree = _BoolParser(expr.replace("’", "'")).parse()
    except (ValueError, IndexError):
        return None
    env = {}
    for v, b in re.findall(r"\b([A-D])\s*=\s*([01])\b", t):
        env[v] = int(b)
    return {"expr": expr, "gate": gate, "inputs": env or None}


def _solve_logic(p: dict) -> Result:
    tree = _BoolParser(p["expr"]).parse()
    vs = sorted(_vars(tree, set()))
    name = (p["gate"] or "").upper()
    steps = [Step(bn(f"বুলিয়ান রাশি: Y = {p['expr']}" + (f" ({name} গেট)" if name else "")), f"Boolean expression: Y = {p['expr']}" + (f" ({name} gate)" if name else "")),
             Step("চিহ্ন: A.B = AND (দুটোই ১ হলে ১), A+B = OR (যেকোনো একটি ১ হলে ১), A' = NOT (উল্টো), ⊕ = XOR (ভিন্ন হলে ১)",
                  "Symbols: A.B = AND (1 only if both are 1), A+B = OR (1 if any is 1), A' = NOT (opposite), ⊕ = XOR (1 if they differ)")]
    if p.get("inputs") and set(vs) <= set(p["inputs"]):
        y = _ev(tree, p["inputs"])
        ins = ", ".join(f"{v} = {p['inputs'][v]}" for v in vs)
        steps.append(Step(bn(f"{ins} বসিয়ে Y = {y}"), f"With {ins}: Y = {y}"))
        ans = f"Y = {y}"
        return Result("phy_logic_gate", ans, bn(ans), steps, "প্রতিটি গেটের নিয়ম মেনে ভেতর থেকে বাইরে হিসাব করো।", "Work from the inside out using each gate's rule.", y, {"subject": PHY})
    rows = []
    for i in range(2 ** len(vs)):
        env = {v: (i >> (len(vs) - 1 - k)) & 1 for k, v in enumerate(vs)}
        rows.append([env[v] for v in vs] + [_ev(tree, env)])
    head = " ".join(vs) + " | Y"
    steps.append(Step("সত্যক সারণি:", "Truth table:"))
    steps.append(Step(head, head))
    for r in rows:
        line = " ".join(map(str, r[:-1])) + " | " + str(r[-1])
        steps.append(Step(line, line))
    outs = "".join(str(r[-1]) for r in rows)
    ans = f"Truth table of Y = {p['expr']}: outputs {outs} for inputs {' '.join(vs)} = " + ", ".join("".join(map(str, r[:-1])) for r in rows)
    return Result("phy_logic_gate", ans, bn(f"Y = {p['expr']} এর সত্যক সারণির আউটপুট: {outs}"), steps, "সব ইনপুটের সম্ভাব্য ০/১ মান নিয়ে সারি বানাও।",
                  "Make a row for every combination of 0/1 inputs.", outs, {"subject": PHY, "table": {"columns": vs + ["Y"], "rows": rows}})


register(Solver("phy_logic_gate", 13, "লজিক গেট ও সত্যক সারণি", "Logic gates and truth tables", {"expr": "Boolean expression in A, B, C", "gate": "gate name", "inputs": "optional {A: 0|1}"},
                _rec_logic, _solve_logic, ["Draw the truth table of a NAND gate.", "Y = A.B + C', A = 1, B = 0, C = 0. Find the output of the logic circuit."], PHY))
