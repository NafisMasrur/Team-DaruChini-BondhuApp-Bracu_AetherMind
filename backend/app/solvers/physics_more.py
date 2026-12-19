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


# ---------------------------------------------------------------- a trip told in stages -> v-t points
_V_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:m/s|ms-1|m s-1|মি/সে|মিটার/সেকেন্ড|meter/second|metre/second)")
_T_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:seconds?|secs?|s|সেকেন্ড|সে)(?![a-z/A-Z])")
_STOP = ("stops", "stop", "comes to rest", "come to rest", "brought to rest", "brakes", "theme jay", "theme jai", "theme", "থেমে",
         "থামে", "থামল", "থেমে যায়", "at rest at the end")
_UNIFORM = ("uniform", "constant velocity", "constant speed", "same velocity", "same speed", "steady", "sushom", "সুষম",
            "একই বেগে", "সমবেগে", "shomo bege")
_REST = ("from rest", "starts from rest", "stir obostha", "sthir obostha", "স্থির অবস্থা", "স্থিরাবস্থা", "স্থির থেকে")


def _rec_motion_stages(text: str):
    t = normalize(text)
    low = t.lower()
    if not has(text, "distance", "দূরত্ব", "durotto", "duroto", "acceleration", "ত্বরণ", "graph", "লেখচিত্র", "lekhchitro"):
        return None
    if not has(text, *_REST):
        return None
    clauses = re.split(r",|;|\.(?!\d)|।|\bthen\b|\btarpor\b|\bthereafter\b|তারপর|এরপর|পরে", low)
    pts, v, tnow, stages = [(0.0, 0.0)], 0.0, 0.0, 0
    for c in clauses:
        vm = _V_RE.search(c)
        tm = _T_RE.search(_V_RE.sub(" ", c))
        if not tm:
            continue
        dt = float(tm.group(1))
        if dt <= 0:
            return None
        if any(w in c for w in _STOP):
            nv = 0.0
        elif any(w in c for w in _UNIFORM):
            nv = v
        elif vm:
            nv = float(vm.group(1))
        else:
            continue
        tnow += dt
        pts.append((tnow, nv))
        v = nv
        stages += 1
    if stages < 2:
        return None  # one stage is an ordinary equation-of-motion sum
    return {"points": [list(p) for p in pts], "at": None}


def _solve_motion_stages(p: dict) -> Result:
    r = _solve_vt(p)
    pts = p["points"]
    first = Step(bn("ঘটনাগুলোকে বেগ-সময় বিন্দুতে সাজাই: " + ", ".join(f"({fmt(a)} সে, {fmt(b)} মি/সে)" for a, b in pts)),
                 "Turn the stages into velocity-time points: " + ", ".join(f"({fmt(a)} s, {fmt(b)} m/s)" for a, b in pts))
    return Result("phy_motion_stages", r.answer_en, r.answer_bn, [first] + r.steps, r.hint_bn, r.hint_en, r.value, r.extra)


register(Solver("phy_motion_stages", 2, "কয়েক ধাপের গতি: বেগ-সময় লেখচিত্র ও মোট দূরত্ব", "Motion in stages: v-t graph and total distance",
                {"points": "v-t points built from the stages"}, _rec_motion_stages, _solve_motion_stages,
                ["A car starts from rest, reaches 20 m/s in 4 s, moves uniformly for 6 s, then stops in 4 s. Find the total distance travelled."], PHY))


# ---------------------------------------------------------------- distance-time graph
def _rec_dt(text: str):
    if not has(text, "distance-time", "distance time", "d-t graph", "s-t graph", "displacement-time", "দূরত্ব-সময়", "দূরত্ব-সময়",
               "দূরত্ব সময়", "সরণ-সময়", "durotto-somoy", "durotto somoy"):
        return None
    t = normalize(text)
    pts = [(float(a), float(b)) for a, b in re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*(?:s|sec|সে)?\s*,\s*(-?\d+(?:\.\d+)?)\s*(?:m|মি)?\s*\)", t)]
    if len(pts) < 2:
        ts = re.search(r"\bt\s*(?:\([^)]*\))?\s*[=:]\s*((?:-?\d+(?:\.\d+)?\s*,\s*)+-?\d+(?:\.\d+)?)", t)
        ds = re.search(r"\b[sdx]\s*(?:\([^)]*\))?\s*[=:]\s*((?:-?\d+(?:\.\d+)?\s*,\s*)+-?\d+(?:\.\d+)?)", t)
        if not ts or not ds:
            return None
        tt = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", ts.group(1))]
        dd = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", ds.group(1))]
        if len(tt) != len(dd):
            return None
        pts = list(zip(tt, dd))
    if any(b[0] <= a[0] for a, b in zip(pts, pts[1:])):
        return None
    return {"points": [list(p) for p in pts]}


def _solve_dt(p: dict) -> Result:
    pts = [tuple(map(float, x)) for x in p["points"]]
    steps = [Step("দূরত্ব-সময় লেখচিত্রে ঢাল = দ্রুতি (বেগ)। সরলরেখা হলে দ্রুতি সুষম।",
                  "On a distance-time graph the slope is the speed. A straight line means uniform speed.")]
    speeds = []
    for (t0, d0), (t1, d1) in zip(pts, pts[1:]):
        v = (d1 - d0) / (t1 - t0)
        speeds.append((t0, t1, v))
        steps.append(Step(bn(f"{fmt(t0)} থেকে {fmt(t1)} সে: দ্রুতি = ({fmt(d1)} − {fmt(d0)}) / ({fmt(t1)} − {fmt(t0)}) = {fmt(v)} মি/সে"),
                          f"{fmt(t0)} to {fmt(t1)} s: speed = ({fmt(d1)} − {fmt(d0)}) / ({fmt(t1)} − {fmt(t0)}) = {fmt(v)} m/s"))
    same = all(abs(v - speeds[0][2]) < 1e-9 for _, _, v in speeds)
    total_t = pts[-1][0] - pts[0][0]
    avg = (pts[-1][1] - pts[0][1]) / total_t
    if same:
        en = f"speed = {fmt(speeds[0][2])} m/s (uniform: the graph is a straight line)"
        b = f"দ্রুতি = {fmt(speeds[0][2])} মি/সে (সুষম: লেখচিত্রটি সরলরেখা)"
    else:
        en = "speeds: " + ", ".join(f"{fmt(a)}–{fmt(c)} s: {fmt(v)} m/s" for a, c, v in speeds) + f"; average speed = {fmt(avg)} m/s"
        b = "দ্রুতি: " + ", ".join(f"{fmt(a)}–{fmt(c)} সে: {fmt(v)} মি/সে" for a, c, v in speeds) + f"; গড় দ্রুতি = {fmt(avg)} মি/সে"
        steps.append(Step(bn(f"গড় দ্রুতি = মোট দূরত্ব ÷ মোট সময় = {fmt(pts[-1][1] - pts[0][1])} / {fmt(total_t)} = {fmt(avg)} মি/সে"),
                          f"Average speed = total distance ÷ total time = {fmt(pts[-1][1] - pts[0][1])} / {fmt(total_t)} = {fmt(avg)} m/s"))
    plot = figures.Plot((pts[0][0], pts[-1][0]), (min(0, min(d for _, d in pts)), max(d for _, d in pts)),
                        "দূরত্ব-সময় লেখচিত্র / distance-time graph", "t (s)", "s (m)")
    plot.line(pts, figures.COLORS[0])
    plot.dots(pts, figures.COLORS[0], label=True)
    fig = {"type": "svg", "svg": plot.svg(), "tables": [{"label": "t, s", "points": [[fmt(a), fmt(b)] for a, b in pts]}]}
    return Result("phy_dt_graph", en, bn(b), steps, "ঢাল = দূরত্ব ÷ সময় = দ্রুতি।", "Slope = distance ÷ time = speed.",
                  speeds[0][2] if same else avg, {"subject": PHY, "unit": "m/s", "figure": fig})


register(Solver("phy_dt_graph", 2, "দূরত্ব-সময় লেখচিত্র থেকে দ্রুতি", "Distance-time graph: speed", {"points": "list of [t in s, distance in m]"},
                _rec_dt, _solve_dt, ["A distance-time graph is a straight line from (0, 0) to (5, 50). Find the speed."], PHY))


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


# ---------------------------------------------------------------- one series OR parallel group + a battery
def _rec_group_current(text: str):
    t = normalize(text).lower()
    kinds = [k for k, pat in _KIND if re.search(pat, t)]
    if len(kinds) != 1:
        return None  # both words: the mixed-circuit solver above
    vals = [float(x) for x in re.findall(_R, t)]
    if len(vals) < 2 or any(v <= 0 for v in vals):
        return None
    volt = [q.value for q in quantities(text) if q.dim == "volt"]
    if len(volt) != 1:
        return None
    if not has(text, "current", "প্রবাহ", "ampere", "অ্যাম্পিয়ার", "potential difference across", "বিভব পার্থক্য কত",
               "voltage across", "প্রত্যেকটির"):
        return None
    return {"kind": kinds[0], "vals": vals, "V": volt[0]}


def _solve_group_current(p: dict) -> Result:
    kind, vals, V = p["kind"], p["vals"], p["V"]
    R = float(_comb(kind, vals))
    I = V / R
    if kind == "s":
        rule = " + ".join(fmt(v) for v in vals)
        steps = [Step(bn(f"শ্রেণি সমবায়ে তুল্যরোধ R = {rule} = {fmt(R)} ওহম"), f"Series: R = {rule} = {fmt(R)} Ω"),
                 Step(bn(f"প্রবাহ I = V / R = {fmt(V)} / {fmt(R)} = {fmt(I)} অ্যাম্পিয়ার (সব রোধে একই প্রবাহ)"),
                      f"Current I = V / R = {fmt(V)} / {fmt(R)} = {fmt(I)} A (the same through every resistor)")]
        for v in vals:
            steps.append(Step(bn(f"{fmt(v)} ওহম রোধের দুই প্রান্তে বিভব = {fmt(I)} × {fmt(v)} = {fmt(I * v)} V"),
                              f"Voltage across {fmt(v)} Ω = {fmt(I)} × {fmt(v)} = {fmt(I * v)} V"))
        en = f"Equivalent resistance R = {fmt(R)} Ω; current I = {fmt(I)} A"
        b = f"তুল্যরোধ R = {fmt(R)} ওহম; প্রবাহ I = {fmt(I)} অ্যাম্পিয়ার"
    else:
        rule = "1/(" + " + ".join(f"1/{fmt(v)}" for v in vals) + ")"
        steps = [Step(bn(f"সমান্তরাল সমবায়ে তুল্যরোধ R = {rule} = {fmt(R)} ওহম"), f"Parallel: R = {rule} = {fmt(R)} Ω"),
                 Step(bn(f"মোট প্রবাহ I = V / R = {fmt(V)} / {fmt(R)} = {fmt(I)} অ্যাম্পিয়ার"),
                      f"Total current I = V / R = {fmt(V)} / {fmt(R)} = {fmt(I)} A")]
        for v in vals:
            steps.append(Step(bn(f"{fmt(v)} ওহম রোধে প্রবাহ = {fmt(V)} / {fmt(v)} = {fmt(V / v)} অ্যাম্পিয়ার (সবগুলোর দুই প্রান্তে একই {fmt(V)} V)"),
                              f"Current in {fmt(v)} Ω = {fmt(V)} / {fmt(v)} = {fmt(V / v)} A (each has the full {fmt(V)} V)"))
        en = f"Equivalent resistance R = {fmt(R)} Ω; total current I = {fmt(I)} A"
        b = f"তুল্যরোধ R = {fmt(R)} ওহম; মোট প্রবাহ I = {fmt(I)} অ্যাম্পিয়ার"
    return Result("phy_group_current", en, bn(b), steps,
                  "আগে তুল্যরোধ, তারপর I = V/R।", "Equivalent resistance first, then I = V/R.", I, {"subject": PHY, "unit": "A"})


register(Solver("phy_group_current", 11, "শ্রেণি/সমান্তরাল রোধে প্রবাহ", "Current through a series or parallel group",
                {"kind": "s|p", "vals": "ohms", "V": "volts"}, _rec_group_current, _solve_group_current,
                ["Two resistors of 10 Ω and 15 Ω are connected in series to a 12 V battery. Find the current."], PHY))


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
    explicit_paren = re.search(r"\(\s*[0-9A-Fa-f]+(?:\.[0-9A-Fa-f]+)?\s*\)(?:_|\s*base\s*|(?!\s))(2|8|16)\b", t)
    if not named and not explicit_paren:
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
    m = re.search(r"\(\s*([0-9A-Fa-f]+(?:\.[0-9A-Fa-f]+)?)\s*\)(?:_|\s*base\s*|(?!\s))(2|8|10|16)\b", t) or re.search(r"\b([0-9A-Fa-f]+(?:\.[0-9A-Fa-f]+)?)\s*(?:base|_)\s*(2|8|10|16)\b", t)
    if m:
        num, src = m.group(1), int(m.group(2))
        if not named and len(num) == 1 and num.lower() in "abcd":
            return None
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
    if not re.search(r"\b(?:gate|gates|truth\s+table|boolean|logic)\b", low) and not has(
        text, "গেট", "সত্যক সারণি", "সত্যক সারণী", "সত্য সারণি", "সত্যসারণি", "বুলিয়ান", "লজিক"
    ):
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

# ================================================================ Gap batch 1 (2026-12-17 taxonomy)
# Custom type solvers: parameters are read from the question, never fitted to book numbers.

_NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*[-+]?\d+|e[-+]?\d+)?", re.I)

def _nums(text):
    t = normalize(text)
    out = []
    for m in _NUM_RE.finditer(t):
        raw = m.group(0).replace(" ", "")
        try:
            if "×10" in raw or "x10" in raw.lower() or "*10" in raw:
                a, b = re.split(r"(?:×|x|\*)10\^?", raw, flags=re.I)
                v = float(a) * 10 ** int(b)
            else:
                v = float(raw)
        except ValueError:
            continue
        out.append((v, m.start(), m.end()))
    return out

def _low(text):
    return normalize(text).lower()

def _near_num(text, words, after=True, window=70):
    t = _low(text)
    best = None
    for w in words:
        for m in re.finditer(re.escape(w.lower()), t):
            for v, s, e in _nums(text):
                d = s - m.end() if after else m.start() - e
                if -5 <= d <= window and (best is None or abs(d) < best[0]):
                    best = (abs(d), v)
    return best[1] if best else None

def _res(tid, ans_en, ans_bn, steps, hint_bn, hint_en, value=None):
    return Result(tid, ans_en, bn(ans_bn), [Step(bn(b), e) for b, e in steps], hint_bn, hint_en, value, {"subject": PHY})

def _f(v):
    return fmt(v)

# ---- 9.2/9.3 Snell + relative RI (wrong-target fix: angle, not speed)
def _rec_snell(text):
    t = _low(text)
    if not has(t, "snell", "আপতন কোণ", "প্রতিসরণ কোণ", "incidence angle", "angle of incidence", "refraction angle", "angle of refraction", "আপেক্ষিক প্রতিসরণাঙ্ক", "relative refractive", "প্রতিসরণাঙ্ক"):
        return None
    if has(t, "speed of light", "আলোর বেগ") and not has(t, "কোণ", "angle", "আপেক্ষিক", "relative"):
        return None
    ns = [v for v, s, e in _nums(text) if 1 <= v <= 3 and "." in normalize(text)[s:e]]
    angles = [v for v, s, e in _nums(text) if 0 < v < 90 and ("°" in normalize(text)[e:e+3] or "degree" in t[e:e+12] or "ডিগ্রি" in t[e:e+12])]
    if has(t, "আপেক্ষিক", "relative") and len(ns) >= 2:
        return {"kind": "relative", "na": ns[0], "nb": ns[1]}
    # explicit n1/n2 / theta labels
    def lab(pats):
        for p in pats:
            m = re.search(p + r"\s*=\s*([-+]?\d+(?:\.\d+)?)", t)
            if m: return float(m.group(1))
    n1, n2 = lab([r"n1", r"n₁"]), lab([r"n2", r"n₂"])
    th1 = lab([r"(?:θ1|theta1|incidence angle|angle of incidence|আপতন কোণ)"])
    th2 = lab([r"(?:θ2|theta2|refraction angle|angle of refraction|প্রতিসরণ কোণ)"])
    if th1 is None and angles: th1 = angles[0]
    if th2 is None and len(angles) > 1: th2 = angles[1]
    # one index given and the ray leaves that medium for air ("from water ... into air", "পানি থেকে বায়ুতে")
    leaving = re.search(r"from\s+(?:the\s+)?(?:water|glass|oil|diamond|denser)|(?:পানি|কাচ|কাঁচ|তেল|হীরা)\s*(?:থেকে|হতে)", t) \
        and re.search(r"(?:into|to)\s+(?:the\s+)?air|বায়ুতে|বাতাসে", t)
    if leaving and len(ns) == 1 and n1 is None and n2 is None:
        n1, n2 = ns[0], 1.0
    if n2 is None and ns: n2 = ns[-1]
    if n1 is None and len(ns) > 1: n1 = ns[0]
    if n1 is None: n1 = 1.0
    # find n from two angles
    if has(t, "প্রতিসরণাঙ্ক কত", "refractive index", "find n", "n = কত", "n koto") and th1 and th2 and not ns:
        return {"kind": "find_n", "n1": n1, "th1": th1, "th2": th2}
    if th1 is not None and n2:
        return {"kind": "angle", "n1": n1, "n2": n2, "th1": th1}
    if th2 is not None and n2:
        return {"kind": "angle1", "n1": n1, "n2": n2, "th2": th2}
    return None

def _solve_snell(p):
    if p["kind"] == "relative":
        v = p["nb"] / p["na"]
        return _res("phy_snell", f"relative refractive index = {_f(v)}", f"আপেক্ষিক প্রতিসরণাঙ্ক = {_f(v)}",
            [(f"আপেক্ষিক প্রতিসরণাঙ্ক = {_f(p['nb'])} ÷ {_f(p['na'])} = {_f(v)}", f"Relative index = {_f(p['nb'])} ÷ {_f(p['na'])} = {_f(v)}")],
            "দ্বিতীয় মাধ্যমের n কে প্রথম মাধ্যমের n দিয়ে ভাগ করো।", "Divide the second medium's n by the first medium's n.", v)
    if p["kind"] == "find_n":
        v = p["n1"] * math.sin(math.radians(p["th1"])) / math.sin(math.radians(p["th2"]))
        return _res("phy_snell", f"refractive index n = {_f(v)}", f"প্রতিসরণাঙ্ক n = {_f(v)}",
            [(f"স্নেলের সূত্র: n₁ sinθ₁ = n₂ sinθ₂", "Snell's law: n₁ sinθ₁ = n₂ sinθ₂"),
             (f"n₂ = {_f(p['n1'])} × sin{_f(p['th1'])}° ÷ sin{_f(p['th2'])}° = {_f(v)}", f"n₂ = {_f(p['n1'])} × sin{_f(p['th1'])}° ÷ sin{_f(p['th2'])}° = {_f(v)}")],
            "স্নেলের সূত্রে মান বসাও।", "Put the values into Snell's law.", v)
    if p["kind"] == "angle":
        s = p["n1"] * math.sin(math.radians(p["th1"])) / p["n2"]
        if s > 1:
            return _res("phy_snell", "total internal reflection occurs; no refracted ray", "পূর্ণ অভ্যন্তরীণ প্রতিফলন হবে; প্রতিসরিত রশ্মি থাকবে না",
                [("sinθ₂ > 1, তাই প্রতিসরণ সম্ভব নয়।", "sinθ₂ > 1, so refraction is impossible.")],
                "sinθ₂ এর মান 1 এর বেশি হলে পূর্ণ অভ্যন্তরীণ প্রতিফলন।", "If sinθ₂ exceeds 1, total internal reflection occurs.", None)
        v = math.degrees(math.asin(s))
        return _res("phy_snell", f"refraction angle = {_f(v)}°", f"প্রতিসরণ কোণ = {_f(v)}°",
            [("স্নেলের সূত্র: n₁ sinθ₁ = n₂ sinθ₂", "Snell's law: n₁ sinθ₁ = n₂ sinθ₂"),
             (f"sinθ₂ = {_f(p['n1'])} × sin{_f(p['th1'])}° ÷ {_f(p['n2'])} = {_f(s)}", f"sinθ₂ = {_f(p['n1'])} × sin{_f(p['th1'])}° ÷ {_f(p['n2'])} = {_f(s)}"),
             (f"θ₂ = {_f(v)}°", f"θ₂ = {_f(v)}°")],
            *(("ঘন মাধ্যমে গেলে রশ্মি অভিলম্বের দিকে বাঁকে।", "Entering a denser medium, the ray bends towards the normal.")
              if p["n2"] >= p["n1"] else
              ("হালকা মাধ্যমে গেলে রশ্মি অভিলম্ব থেকে দূরে সরে যায়।", "Entering a rarer medium, the ray bends away from the normal.")), v)
    s = p["n2"] * math.sin(math.radians(p["th2"])) / p["n1"]
    if s > 1:
        return _res("phy_snell", "no such incidence angle (sinθ₁ > 1)", "এমন আপতন কোণ সম্ভব নয় (sinθ₁ > 1)",
            [("sinθ₁ > 1 হতে পারে না।", "sinθ₁ cannot exceed 1.")], "স্নেলের সূত্র যাচাই করো।", "Check Snell's law.", None)
    v = math.degrees(math.asin(s))
    return _res("phy_snell", f"incidence angle = {_f(v)}°", f"আপতন কোণ = {_f(v)}°",
        [("স্নেলের সূত্র: n₁ sinθ₁ = n₂ sinθ₂", "Snell's law: n₁ sinθ₁ = n₂ sinθ₂"),
         (f"sinθ₁ = {_f(p['n2'])} × sin{_f(p['th2'])}° ÷ {_f(p['n1'])} = {_f(s)}", f"sinθ₁ = {_f(p['n2'])} × sin{_f(p['th2'])}° ÷ {_f(p['n1'])} = {_f(s)}"),
         (f"θ₁ = {_f(v)}°", f"θ₁ = {_f(v)}°")],
        "স্নেলের সূত্র উল্টে ব্যবহার করো।", "Rearrange Snell's law.", v)

register(Solver("phy_snell", 9, "স্নেলের সূত্র ও আপেক্ষিক প্রতিসরণাঙ্ক", "Snell's law and relative refractive index",
    {"n1": "index 1", "n2": "index 2", "th1": "incidence angle deg", "th2": "refraction angle deg"},
    _rec_snell, _solve_snell,
    ["Light enters glass of refractive index 1.6 from air at incidence angle 45 degrees. Find the refraction angle.",
     "কাচের প্রতিসরণাঙ্ক ১.৫২ ও পানির ১.৩৩ হলে পানির সাপেক্ষে কাচের আপেক্ষিক প্রতিসরণাঙ্ক কত?"], PHY))

# ---- 5.5 floating fraction (wrong-target fix vs chem_percent)
def _rec_floating(text):
    t = _low(text)
    if not has(t, "ভাস", "ডুবে থাক", "ডুবন্ত", "floating", "submerged", "vasbe", "dube thak"):
        return None
    dens = [q.value for q in quantities(text) if q.dim == "den"]
    plain = [v for v, s, e in _nums(text) if 0 < v < 3 and "." in normalize(text)[s:e]]
    body = dens[0] if dens else (plain[0] * 1000 if plain else None)
    liquid = dens[1] if len(dens) > 1 else (plain[1] * 1000 if len(plain) > 1 else 1000.0)
    if body:
        return {"body": body, "liquid": liquid}
    return None

def _solve_floating(p):
    frac = p["body"] / p["liquid"]
    if frac >= 1:
        return _res("phy_floating", "it sinks (body density ≥ liquid density)", "ডুবে যাবে (বস্তুর ঘনত্ব ≥ তরলের ঘনত্ব)",
            [(f"{_f(p['body'])} ≥ {_f(p['liquid'])} kg/m³", f"{_f(p['body'])} ≥ {_f(p['liquid'])} kg/m³")],
            "ভাসার শর্ত: বস্তুর ঘনত্ব তরলের চেয়ে কম।", "Floating needs body density below liquid density.", frac * 100)
    v = frac * 100
    return _res("phy_floating", f"{_f(v)}% submerged, {_f(100-v)}% above the surface", f"{_f(v)}% ডুবে থাকবে, {_f(100-v)}% উপরে থাকবে",
        [(f"ডুবন্ত অংশের ভগ্নাংশ = বস্তুর ঘনত্ব ÷ তরলের ঘনত্ব = {_f(p['body'])} ÷ {_f(p['liquid'])} = {_f(frac)}",
          f"Submerged fraction = body density ÷ liquid density = {_f(p['body'])} ÷ {_f(p['liquid'])} = {_f(frac)}"),
         (f"শতাংশে = {_f(v)}%", f"As a percentage = {_f(v)}%")],
        "ভাসমান বস্তুর ওজন = অপসারিত তরলের ওজন।", "Weight of floating body = weight of liquid displaced.", v)

register(Solver("phy_floating", 5, "ভাসমান বস্তুর ডুবন্ত অংশ", "Floating fraction submerged",
    {"body": "body density kg/m3", "liquid": "liquid density kg/m3"}, _rec_floating, _solve_floating,
    ["কাঠের ঘনত্ব 500 kg/m3 হলে পানিতে কত শতাংশ ডুবে থাকবে?", "A block of density 0.8 g/cc floats in water. What percentage is submerged?"], PHY))

# ---- 6.7 latent heat target Q vs L; 6.9 ice mixing
def _mass_kg(text):
    qs = [q for q in quantities(text) if q.dim == "mass"]
    return qs

def _ice_to_warm_water(text, t):
    """'m kg ice at 0 °C into water at T °C': melting (mL) plus warming the melt water (mcT)."""
    if not (has(t, "বরফ", "ice", "borof") and has(t, "পানি", "water", "pani")):
        return None
    if has(t, "মিশ", "mix", "final temperature", "শেষ তাপমাত্রা", "sesh tapmatra", "steam", "বাষ্প"):
        return None
    temps = [q.value for q in quantities(text) if q.dim == "temp"]
    masses = _mass_kg(text)
    if len(temps) < 2 or temps[0] != 0 or temps[-1] <= 0 or not masses:
        return None
    L = _near_num(text, ["সুপ্ত তাপ", "latent heat", "supto tap", "l ="])
    if L is not None and L < 1000: L *= 1000
    c = _near_num(text, ["আপেক্ষিক তাপ", "specific heat", "c ="])
    return {"kind": "Q_warm", "m": masses[0].value, "L": L or 336000.0, "c": c or 4200.0, "T": temps[-1]}

def _rec_latent(text):
    t = _low(text)
    warm = _ice_to_warm_water(text, t)
    if warm:
        return warm
    if has(t, "মিশ", "mix", "final temperature", "শেষ তাপমাত্রা", "sesh tapmatra"):
        return None
    if not has(t, "সুপ্ত", "latent", "গলাতে", "গলন", "melt", "বাষ্পীভবন", "vaporis", "vaporiz", "supto"):
        return None
    if has(t, "latent heat of fusion", "latent heat of vaporisation", "latent heat of vaporization"):
        return None  # phy_heat already targets Q correctly for this wording
    masses = _mass_kg(text)
    L = _near_num(text, ["সুপ্ত তাপ", "latent heat", "supto tap", "l ="]) 
    if L is not None and L < 1000: L *= 1000  # kJ/kg stated
    Q = _near_num(text, ["তাপ লাগবে", "heat needed", "heat required", "q ="])
    if masses and L:
        return {"kind": "Q", "m": masses[0].value, "L": L}
    if masses and Q:
        return {"kind": "L", "m": masses[0].value, "Q": Q}
    if masses and has(t, "কত তাপ", "how much heat", "koto tap"):
        return {"kind": "Q", "m": masses[0].value, "L": 336000.0}
    return None

def _solve_latent(p):
    if p["kind"] == "Q_warm":
        q1 = p["m"] * p["L"]; q2 = p["m"] * p["c"] * p["T"]; v = q1 + q2
        return _res("phy_latent_heat", f"heat needed Q = {_f(v)} J", f"প্রয়োজনীয় তাপ Q = {_f(v)} J",
            [(f"গলাতে: Q₁ = mL = {_f(p['m'])} × {_f(p['L'])} = {_f(q1)} J", f"Melting: Q₁ = mL = {_f(p['m'])} × {_f(p['L'])} = {_f(q1)} J"),
             (f"0 °C থেকে {_f(p['T'])} °C গরম করতে: Q₂ = mcΔT = {_f(p['m'])} × {_f(p['c'])} × {_f(p['T'])} = {_f(q2)} J",
              f"Warming 0 °C to {_f(p['T'])} °C: Q₂ = mcΔT = {_f(p['m'])} × {_f(p['c'])} × {_f(p['T'])} = {_f(q2)} J"),
             (f"মোট Q = {_f(q1)} + {_f(q2)} = {_f(v)} J", f"Total Q = {_f(q1)} + {_f(q2)} = {_f(v)} J")],
            "আগে গলানো (mL), তারপর গরম করা (mcΔT); দুটো যোগ করো।", "First melt (mL), then warm (mcΔT); add both.", v)
    if p["kind"] == "Q":
        v = p["m"] * p["L"]
        return _res("phy_latent_heat", f"heat needed Q = {_f(v)} J", f"প্রয়োজনীয় তাপ Q = {_f(v)} J",
            [(f"Q = mL = {_f(p['m'])} × {_f(p['L'])} = {_f(v)} J", f"Q = mL = {_f(p['m'])} × {_f(p['L'])} = {_f(v)} J")],
            "অবস্থা বদলালে তাপমাত্রা বদলায় না, Q = mL।", "State change: Q = mL, temperature stays fixed.", v)
    v = p["Q"] / p["m"]
    return _res("phy_latent_heat", f"latent heat L = {_f(v)} J/kg", f"সুপ্ত তাপ L = {_f(v)} J/kg",
        [(f"L = Q ÷ m = {_f(p['Q'])} ÷ {_f(p['m'])} = {_f(v)} J/kg", f"L = Q ÷ m = {_f(p['Q'])} ÷ {_f(p['m'])} = {_f(v)} J/kg")],
        "L = Q/m।", "L = Q/m.", v)

register(Solver("phy_latent_heat", 6, "সুপ্ত তাপ (Q বা L নির্ণয়)", "Latent heat: find Q or L",
    {"m": "kg", "L": "J/kg", "Q": "J"}, _rec_latent, _solve_latent,
    ["0.5 kg বরফ গলাতে কত তাপ লাগবে? বরফ গলনের সুপ্ত তাপ 336000 J/kg", "How much heat melts 2 kg of ice? Latent heat 334 kJ/kg"], PHY))

def _rec_ice_mixing(text):
    t = _low(text)
    if not (has(t, "বরফ", "ice", "borof") and has(t, "পানি", "water", "pani")):
        return None
    if not has(t, "মিশ", "mix", "দেওয়া হলো", "put", "added", "into", "final", "শেষ তাপমাত্রা", "sesh"):
        return None
    masses = _mass_kg(text)
    temps = [q.value for q in quantities(text) if q.dim == "temp"]
    if len(temps) < 2:
        temps = [float(m.group(1)) for m in re.finditer(r"([-+]?\d+(?:\.\d+)?)\s*(?:°\s*c|ডিগ্রি|degree)", t)]
    if not temps:
        temps = [float(m.group(1)) for m in re.finditer(r"([-+]?\d+(?:\.\d+)?)\s*(?:°\s*)?c\b", t)]
    if len(masses) < 2 or not temps:
        return None
    # ice mass is the one near ice word
    t2 = t
    ice_m, best_d = None, None
    for q in masses:
        for w in ("বরফ", "ice", "borof"):
            for m in re.finditer(re.escape(w), t2):
                d = abs(q.pos - m.start()) + (0 if q.pos <= m.start() else 1000)
                if best_d is None or d < best_d:
                    best_d, ice_m = d, q.value
    if ice_m is None: ice_m = masses[0].value
    water_m = [q.value for q in masses if q.value != ice_m]
    water_m = water_m[0] if water_m else masses[-1].value
    L = _near_num(text, ["সুপ্ত তাপ", "latent heat"]) or 334000.0
    if L < 1000: L *= 1000
    return {"ice": ice_m, "water": water_m, "T": max(temps), "L": L}

def _solve_ice_mixing(p):
    c = 4200.0
    melt_need = p["ice"] * p["L"]
    avail = p["water"] * c * p["T"]
    if avail < melt_need:
        melted = avail / p["L"]
        return _res("phy_ice_mixing", f"final temperature 0 °C; only {_f(melted)} kg of ice melts",
            f"শেষ তাপমাত্রা 0 °C; মাত্র {_f(melted)} kg বরফ গলবে",
            [(f"সব বরফ গলাতে লাগবে {_f(melt_need)} J, পানি দিতে পারে {_f(avail)} J", f"Melting all ice needs {_f(melt_need)} J, water can give {_f(avail)} J"),
             (f"গলবে {_f(avail)} ÷ {_f(p['L'])} = {_f(melted)} kg, তাপমাত্রা 0 °C থাকবে", f"Melted = {_f(avail)} ÷ {_f(p['L'])} = {_f(melted)} kg, stays at 0 °C")],
            "আগে দেখো সব বরফ গলে কিনা।", "First check whether all the ice melts.", 0.0)
    v = (avail - melt_need) / ((p["water"] + p["ice"]) * c)
    return _res("phy_ice_mixing", f"final temperature = {_f(v)} °C", f"শেষ তাপমাত্রা = {_f(v)} °C",
        [(f"বরফ গলাতে তাপ = {_f(p['ice'])} × {_f(p['L'])} = {_f(melt_need)} J", f"Melting heat = {_f(p['ice'])} × {_f(p['L'])} = {_f(melt_need)} J"),
         (f"পানির হারানো তাপ = গলনের তাপ + গলা পানির গৃহীত তাপ", "Heat lost by water = melting heat + heat gained by melted ice"),
         (f"শেষ তাপমাত্রা = ({_f(avail)} − {_f(melt_need)}) ÷ ({_f(p['water']+p['ice'])} × 4200) = {_f(v)} °C",
          f"Final T = ({_f(avail)} − {_f(melt_need)}) ÷ ({_f(p['water']+p['ice'])} × 4200) = {_f(v)} °C")],
        "আগে গলন, তারপর মেশানো।", "Melt first, then mix.", v)

register(Solver("phy_ice_mixing", 6, "বরফ ও পানি মেশানো", "Mixing ice into water",
    {"ice": "kg", "water": "kg", "T": "water temp C", "L": "J/kg"}, _rec_ice_mixing, _solve_ice_mixing,
    ["100 g বরফ 1 kg পানিতে (30 °C) মেশালে শেষ তাপমাত্রা কত? সুপ্ত তাপ 334000 J/kg",
     "200 g ice is mixed into 2 kg water at 40 C. Find the final temperature. Latent heat 334 kJ/kg"], PHY))

# ---- 10.1 Coulomb routing (H atom / electron-proton, sci notation)
_K_CLAUSE = re.compile(r"\(?\s*(?<![a-z])k\s*=\s*9\s*(?:×|x|\*)\s*10\s*\^?\s*(?:⁹|9)[^)\n]*\)?", re.I)

def _strip_k(text):
    """Drop a stated Coulomb constant '(k = 9 × 10⁹ N m² C⁻²)': its 'N' must not be read as a force."""
    return _K_CLAUSE.sub(" ", text)

def _rec_coulomb_force(text):
    text = _strip_k(text)
    t = _low(text)
    q_units = [abs(q.value) for q in quantities(text) if q.dim == "charge"]
    between = has(t, "force between", "between them", "মধ্যকার বল", "মধ্যে বল", "মধ্যবর্তী বল") and q_units
    if not has(t, "coulomb", "কুলম্ব", "kulomb") and not between \
            and not (has(t, "electron", "ইলেকট্রন", "proton", "প্রোটন") and has(t, "force", "বল", "bol")):
        return None
    if has(t, "সাম্য", "equilibrium", "শূন্য হবে", "zero force", "be zero", "শূন্য হয়"):
        return None
    if between and has(t, "gravitational", "মহাকর্ষ", "kg"):
        return None
    if between:
        dists = [q.value for q in quantities(text) if q.dim == "len"]
        qs = q_units * 2 if len(q_units) == 1 and has(t, "each", "প্রতিটি", "সমান") else q_units
        if len(qs) >= 2 and dists:
            return {"q1": qs[0], "q2": qs[1], "r": dists[0]}
        return None
    _t = normalize(text)
    charges = [abs(v) for v, s, e in _nums(text) if 0 < abs(v) < 1e-3 and re.match(r"\s*(?:c\b|কুলম্ব)", _t[e:e+8].lower())]
    dists = [q.value for q in quantities(text) if q.dim == "len"]
    plain_small = [v for v, s, e in _nums(text) if 0 < v < 1e-6 and abs(v) not in charges]
    r = dists[0] if dists else (plain_small[-1] if len(plain_small) > len(charges) else None)
    if has(t, "hydrogen", "হাইড্রোজেন", "electron", "ইলেকট্রন") and not charges:
        charges = [1.6e-19, 1.6e-19]
    if len(charges) == 1:
        charges = charges * 2
    if len(charges) >= 2 and r:
        return {"q1": charges[0], "q2": charges[1], "r": r}
    return None

def _solve_coulomb_force(p):
    v = 9e9 * p["q1"] * p["q2"] / p["r"] ** 2
    return _res("phy_coulomb_force", f"Coulomb force F = {_f(v)} N (like charges repel, unlike charges attract)",
        f"কুলম্ব বল F = {_f(v)} N (সমধর্মী আধানে বিকর্ষণ, বিপরীতধর্মী আধানে আকর্ষণ)",
        [(f"F = kq₁q₂/r² = 9×10⁹ × {_f(p['q1'])} × {_f(p['q2'])} ÷ ({_f(p['r'])})² = {_f(v)} N",
          f"F = kq₁q₂/r² = 9×10⁹ × {_f(p['q1'])} × {_f(p['q2'])} ÷ ({_f(p['r'])})² = {_f(v)} N")],
        "দূরত্ব মিটারে, আধান কুলম্বে নাও।", "Distance in metres, charge in coulombs.", v)

register(Solver("phy_coulomb_force", 10, "কুলম্ব বল (ইলেকট্রন-প্রোটনসহ)", "Coulomb force incl. electron-proton",
    {"q1": "C", "q2": "C", "r": "m"}, _rec_coulomb_force, _solve_coulomb_force,
    ["Hydrogen atom e electron-proton Coulomb force koto? charge 1.6e-19 C, distance 5.3e-11 m",
     "দুটি আধান 2e-6 C ও 3e-6 C, দূরত্ব 0.3 m হলে কুলম্ব বল কত?"], PHY))

# ---- 6.1/6.2 temperature scales
def _rec_temp_scale(text):
    t = _low(text)
    scales = []
    for name, words in (("C", ["celsius", "সেলসিয়াস", "°c", "degree c"]), ("F", ["fahrenheit", "ফারেনহাইট", "°f", "degree f"]), ("K", ["kelvin", "কেলভিন"])):
        if has(t, *words): scales.append(name)
    if len(scales) < 2:
        return None
    if has(t, "সমান", "equal", "soman", "একই মান", "same reading"):
        return {"kind": "equal", "a": scales[0], "b": scales[1]}
    # value attached to a scale
    m = re.search(r"([-+]?\d+(?:\.\d+)?)\s*(?:°\s*)?(?:degree\s*|ডিগ্রি\s*)?(celsius|fahrenheit|kelvin|সেলসিয়াস|ফারেনহাইট|কেলভিন|°c|°f|c\b|f\b|k\b)", t)
    if not m:
        return None
    src_word = m.group(2)
    src = "C" if src_word in ("celsius", "সেলসিয়াস", "°c", "c") else "F" if src_word in ("fahrenheit", "ফারেনহাইট", "°f", "f") else "K"
    dst = [s for s in scales if s != src]
    if not dst:
        return None
    return {"kind": "convert", "value": float(m.group(1)), "src": src, "dst": dst[0]}

def _to_c(v, src):
    return v if src == "C" else (v - 32) * 5 / 9 if src == "F" else v - 273.15
def _from_c(c, dst):
    return c if dst == "C" else c * 9 / 5 + 32 if dst == "F" else c + 273.15

def _solve_temp_scale(p):
    names = {"C": ("°C", "সেলসিয়াস"), "F": ("°F", "ফারেনহাইট"), "K": ("K", "কেলভিন")}
    if p["kind"] == "equal":
        pair = {p["a"], p["b"]}
        if pair == {"C", "F"}:
            v, note = -40.0, "−40 °C = −40 °F"
        elif pair == {"F", "K"}:
            v, note = 574.5875, "574.59 K = 574.59 °F"
        else:
            return _res("phy_temp_scale", "Celsius and Kelvin readings are never equal (they differ by 273.15)",
                "সেলসিয়াস ও কেলভিনের মান কখনো সমান হয় না (পার্থক্য 273.15)",
                [("K = °C + 273.15, তাই সমান হতে পারে না।", "K = °C + 273.15, so they can never match.")],
                "দুই স্কেলের সম্পর্ক লিখে সমান ধরো।", "Write both scales in one variable and equate.", None)
        return _res("phy_temp_scale", f"equal at {note}", f"সমান হবে {note} তাপমাত্রায়",
            [(f"দুই স্কেলের মান সমান ধরলে পাই {note}", f"Equating the two scale readings gives {note}")],
            "°F = 9/5 °C + 32, K = °C + 273.15।", "°F = 9/5 °C + 32, K = °C + 273.15.", v)
    c = _to_c(p["value"], p["src"]); v = _from_c(c, p["dst"])
    return _res("phy_temp_scale", f"{_f(p['value'])} {names[p['src']][0]} = {_f(v)} {names[p['dst']][0]}",
        f"{_f(p['value'])} {names[p['src']][1]} = {_f(v)} {names[p['dst']][1]}",
        [(f"আগে সেলসিয়াসে: {_f(c)} °C", f"First in Celsius: {_f(c)} °C"),
         (f"তারপর {names[p['dst']][1]}: {_f(v)} {names[p['dst']][0]}", f"Then in {names[p['dst']][0]}: {_f(v)} {names[p['dst']][0]}")],
        "°F = 9/5 °C + 32, K = °C + 273.15।", "°F = 9/5 °C + 32, K = °C + 273.15.", v)

register(Solver("phy_temp_scale", 6, "তাপমাত্রার স্কেল রূপান্তর", "Temperature scale conversion and equal scales",
    {"value": "number", "src": "C|F|K", "dst": "C|F|K"}, _rec_temp_scale, _solve_temp_scale,
    ["98.4 degree Fahrenheit Celsius e koto?", "কোন তাপমাত্রায় সেলসিয়াস ও ফারেনহাইট স্কেলের মান সমান হবে?",
     "Convert 300 Kelvin to Celsius"], PHY))

# ---- 11.1 cells EMF
def _rec_cells(text):
    t = _low(text)
    if not has(t, "cell", "কোষ", "ব্যাটারি", "battery", "emf", "তড়িচ্চালক"):
        return None
    if not has(t, "শ্রেণি", "সমান্তরাল", "series", "parallel", "sreni", "somantaral", "মোট বিভব", "total emf", "total voltage"):
        return None
    # a circuit with resistors is an Ohm's-law problem; 'দুটি রোধ' counts resistors, not cells
    if has(t, "রোধ", "resist", "ohm", "ω", "Ω", "current", "প্রবাহ", "তড়িৎ প্রবাহ"):
        return None
    if not has(t, "cell", "কোষ", "সেল"):
        return None
    volts = [q.value for q in quantities(text) if q.dim == "volt"]
    count = None  # how many cells: a whole number or number word placed BEFORE the word 'cell'
    m = re.search(r"(?<![\d.])(\d+)\s*(?:টি|ta)?\s*(?:\d+(?:\.\d+)?\s*v(?:olt)?\s*(?:এর|er)?\s*)?(?:কোষ|সেল|cells?|batter(?:y|ies)|ব্যাটারি)", t)
    if m: count = float(m.group(1))
    if count is None:
        for word, n in (("দুটি",2),("দুইটি",2),("তিনটি",3),("চারটি",4),("পাঁচটি",5),("ছয়টি",6),("two",2),("three",3),
                        ("four",4),("five",5),("six",6),("duti",2),("tinti",3),("charti",4)):
            if re.search(r"(?<![a-z])" + word + r"(?![a-z])", t): count = n; break
    if not volts:
        return None
    if len(volts) == 1 and count and count > 1:
        volts = volts * int(count)
    rev = 1 if has(t, "বিপরীত", "reversed", "উল্টো") else 0
    return {"volts": volts, "series": has(t, "শ্রেণি", "series", "sreni"), "rev": rev}

def _solve_cells(p):
    vs = p["volts"]
    if p["series"]:
        v = sum(vs) - (2 * vs[-1] if p["rev"] and len(vs) > 1 else 0)
        ans_en, ans_bn = f"total EMF = {_f(v)} V (series: EMFs add)", f"মোট তড়িচ্চালক বল = {_f(v)} V (শ্রেণিতে যোগ হয়)"
        step = (" + ".join(_f(x) for x in vs) + f" = {_f(v)} V")
    else:
        v = vs[0]
        ans_en, ans_bn = f"total EMF = {_f(v)} V (parallel: same as one cell)", f"মোট তড়িচ্চালক বল = {_f(v)} V (সমান্তরালে একটি কোষের সমান)"
        step = f"সমান্তরালে বিভব বাড়ে না, প্রবাহ দেওয়ার ক্ষমতা বাড়ে: {_f(v)} V"
    return _res("phy_cells", ans_en, ans_bn, [(step, step)],
        "শ্রেণিতে EMF যোগ, সমান্তরালে EMF একই।", "Series adds EMF; parallel keeps EMF.", v)

register(Solver("phy_cells", 11, "কোষের শ্রেণি ও সমান্তরাল সমবায়", "Cells in series and parallel: total EMF",
    {"volts": "list of cell V", "series": "bool"}, _rec_cells, _solve_cells,
    ["দুটি 1.5 V কোষ শ্রেণিতে যুক্ত করলে মোট বিভব কত?", "Three 2 V cells in parallel, total EMF koto?"], PHY))

# ---- 8.1 plane mirror
def _rec_plane_mirror(text):
    t = _low(text)
    if has(t, "পূর্ণদৈর্ঘ্য", "full-length", "full length", "পুরো শরীর", "full body"):
        h = [q.value for q in quantities(text) if q.dim == "len"]
        if h: return {"kind": "full", "h": h[0]}
    if has(t, "ফোকাস", "focal", "অবতল", "উত্তল", "concave", "convex", "বিবর্ধন", "magnification", "বক্রতা", "curvature"):
        return None  # curved mirrors belong to phy_mirror
    if has(t, "প্রতিবিম্ব", "images", "protibimbo") and has(t, "আয়না", "দর্পণ", "mirror", "ayna", "darpan") \
            and has(t, "কোণ", "angle", "inclined", "kon", "°"):
        ang = [v for v, s, e in _nums(text) if 0 < v < 360]
        if ang: return {"kind": "images", "theta": ang[0]}
    return None

def _solve_plane_mirror(p):
    if p["kind"] == "full":
        v = p["h"] / 2
        return _res("phy_plane_mirror", f"minimum mirror length = {_f(v)} m (half the height)",
            f"আয়নার ন্যূনতম দৈর্ঘ্য = {_f(v)} m (উচ্চতার অর্ধেক)",
            [(f"পূর্ণদৈর্ঘ্য আয়না = উচ্চতা ÷ 2 = {_f(p['h'])} ÷ 2 = {_f(v)} m", f"Full-length mirror = height ÷ 2 = {_f(p['h'])} ÷ 2 = {_f(v)} m")],
            "আয়না উচ্চতার অর্ধেক হলেই পুরো শরীর দেখা যায়।", "Half the height is enough to see the whole body.", v)
    raw = 360 / p["theta"] - 1
    v = int(raw) if abs(raw - round(raw)) < 1e-9 else math.floor(raw)
    note = "" if abs(raw - round(raw)) < 1e-9 else " (360/θ পূর্ণসংখ্যা নয়, তাই পূর্ণসংখ্যা অংশ)"
    return _res("phy_plane_mirror", f"number of images = {v}", f"প্রতিবিম্বের সংখ্যা = {v}",
        [(f"n = 360/θ − 1 = 360/{_f(p['theta'])} − 1 = {_f(raw)}{note}", f"n = 360/θ − 1 = 360/{_f(p['theta'])} − 1 = {_f(raw)}")],
        "দুই আয়নার মধ্যবর্তী কোণ θ হলে n = 360/θ − 1।", "For mirrors at angle θ, n = 360/θ − 1.", float(v))

register(Solver("phy_plane_mirror", 8, "সমতল দর্পণে প্রতিবিম্ব ও পূর্ণদৈর্ঘ্য আয়না", "Plane mirror images and full-length mirror",
    {"theta": "deg", "h": "m"}, _rec_plane_mirror, _solve_plane_mirror,
    ["দুটি সমতল আয়না 60° কোণে থাকলে কয়টি প্রতিবিম্ব হবে?", "A person 1.7 m tall needs a full-length mirror. Minimum length koto?"], PHY))

# ---- 3.6 gravitation
def _rec_gravitation(text):
    t = _low(text)
    if has(t, "মহাকর্ষ বল", "gravitational force", "mohakorsho bol", "force of gravitation", "মহাকর্ষীয় বল") :
        masses = [q.value for q in quantities(text) if q.dim == "mass"]
        dists = [q.value for q in quantities(text) if q.dim == "len"]
        if len(masses) == 1 and has(t, "each", "প্রতিটি", "প্রত্যেকটি", "সমান ভর"):
            masses = masses * 2
        if len(masses) >= 2 and dists:
            return {"kind": "force", "m1": masses[0], "m2": masses[1], "r": dists[0]}
    # g at a height ABOVE THE EARTH only. Lifting, potential energy, free fall and power problems also say
    # 'উচ্চতা' and 'g = 9.8', so they must never land here (they belong to the energy/motion solvers).
    if has(t, "বিভব শক্তি", "potential energy", "গতিশক্তি", "kinetic", "বেগ", "velocity", "speed", "ক্ষমতা", "power",
           "কাজ", "work", "মোটর", "motor", "lift", "তোলা", "তুল", "ছেড়ে", "dropped", "falls", "পড়ে", "সময়", "time"):
        return None
    earth = has(t, "পৃথিবী", "ভূপৃষ্ঠ", "earth", "prithibi", "পৃষ্ঠ থেকে", "above the surface")
    asks_g = bool(re.search(r"(?<![a-z])g\s+(?:at|on)\b", t)) or has(t, "উচ্চতায় g", "gravity at", "মহাকর্ষীয় ত্বরণ", "অভিকর্ষজ ত্বরণ", "value of g", "g এর মান",
                 "g-এর মান", "g koto", "upore g", "acceleration due to gravity")
    if earth and asks_g:
        lens = [(q.value, q) for q in quantities(text) if q.dim == "len"]
        R = 6400.0
        rad = _near_num(text, ["radius", "ব্যাসার্ধ"])
        heights = [v for v, q in lens]
        if rad is not None:
            R = rad if rad < 100000 else rad / 1000
            heights = [v for v in heights if abs(v / 1000 - R) > 1e-9 and abs(v - R) > 1e-9]
        if heights:
            return {"kind": "g_height", "h_km": heights[0] / 1000, "R": R}
    if has(t, "গভীরতায় g", "depth") and (re.search(r"(?<![a-z])g(?![a-z])", t) or "অভিকর্ষ" in t):
        d = _near_num(text, ["গভীরতা", "depth"])
        if d: return {"kind": "g_depth", "d_km": d}
    return None

def _solve_gravitation(p):
    R = 6400.0
    if p["kind"] == "force":
        v = 6.67e-11 * p["m1"] * p["m2"] / p["r"] ** 2
        return _res("phy_gravitation", f"gravitational force F = {_f(v)} N", f"মহাকর্ষ বল F = {_f(v)} N",
            [(f"F = Gm₁m₂/r² = 6.67×10⁻¹¹ × {_f(p['m1'])} × {_f(p['m2'])} ÷ ({_f(p['r'])})² = {_f(v)} N",
              f"F = Gm₁m₂/r² = 6.67×10⁻¹¹ × {_f(p['m1'])} × {_f(p['m2'])} ÷ ({_f(p['r'])})² = {_f(v)} N")],
            "G = 6.67×10⁻¹¹ N m²/kg²।", "G = 6.67×10⁻¹¹ N m²/kg².", v)
    if p["kind"] == "g_depth":
        v = 9.8 * (1 - p["d_km"] / R)
        return _res("phy_gravitation", f"g at depth = {_f(v)} m/s²", f"গভীরতায় g = {_f(v)} m/s²",
            [(f"g′ = g(1 − d/R) = 9.8 × (1 − {_f(p['d_km'])}/6400) = {_f(v)} m/s²", f"g′ = g(1 − d/R) = 9.8 × (1 − {_f(p['d_km'])}/6400) = {_f(v)} m/s²")],
            "গভীরে গেলে g কমে।", "g decreases with depth.", v)
    R = p.get("R", R)
    v = 9.8 * (R / (R + p["h_km"])) ** 2
    return _res("phy_gravitation", f"g at {_f(p['h_km'])} km height = {_f(v)} m/s²", f"{_f(p['h_km'])} km উচ্চতায় g = {_f(v)} m/s²",
        [(f"g′ = g(R/(R+h))² = 9.8 × ({_f(R)}/({_f(R)}+{_f(p['h_km'])}))² = {_f(v)} m/s²",
          f"g′ = g(R/(R+h))² = 9.8 × ({_f(R)}/({_f(R)}+{_f(p['h_km'])}))² = {_f(v)} m/s²")],
        "কেন্দ্র থেকে দূরত্ব বাড়লে g বর্গের ব্যস্তানুপাতে কমে।", "g falls with the square of distance from Earth's centre.", v)

register(Solver("phy_gravitation", 3, "মহাকর্ষ: উচ্চতায় g ও মহাকর্ষ বল", "Gravitation: g at height and gravitational force",
    {"h_km": "km", "m1": "kg", "m2": "kg", "r": "m"}, _rec_gravitation, _solve_gravitation,
    ["পৃথিবীর পৃষ্ঠ থেকে 400 km উচ্চতায় g এর মান কত?", "Gravity at height 6400 km above Earth, g koto?"], PHY))

# ---- 4.4/4.5 spring + KE=PE height
def _rec_spring_energy(text):
    t = _low(text)
    if has(t, "স্প্রিং", "spring"):
        k = _near_num(text, ["স্প্রিং ধ্রুবক", "spring constant", "k =", "ধ্রুবক"])
        masses = [q.value for q in quantities(text) if q.dim == "mass"]
        vels = [q.value for q in quantities(text) if q.dim == "vel"]
        lens = [q.value for q in quantities(text) if q.dim == "len"]
        if k and masses and vels:
            return {"kind": "compress", "k": k, "m": masses[0], "v": vels[0]}
        if k and lens:
            return {"kind": "pe", "k": k, "x": lens[0]}
    if has(t, "গতিশক্তি", "kinetic") and has(t, "বিভব", "potential") and has(t, "সমান", "equal", "soman", "অর্ধেক", "half"):
        vels = [q.value for q in quantities(text) if q.dim == "vel"]
        if vels:
            return {"kind": "ke_pe", "u": vels[0]}
    return None

def _solve_spring_energy(p):
    if p["kind"] == "compress":
        x = p["v"] * math.sqrt(p["m"] / p["k"])
        return _res("phy_spring_energy", f"spring compression x = {_f(x)} m", f"স্প্রিংয়ের সংকোচন x = {_f(x)} m",
            [(f"½mv² = ½kx²", "½mv² = ½kx²"),
             (f"x = v√(m/k) = {_f(p['v'])} × √({_f(p['m'])}/{_f(p['k'])}) = {_f(x)} m", f"x = v√(m/k) = {_f(p['v'])} × √({_f(p['m'])}/{_f(p['k'])}) = {_f(x)} m")],
            "গতিশক্তি স্প্রিংয়ের বিভবশক্তিতে রূপ নেয়।", "Kinetic energy becomes spring potential energy.", x)
    if p["kind"] == "pe":
        v = 0.5 * p["k"] * p["x"] ** 2
        return _res("phy_spring_energy", f"spring potential energy = {_f(v)} J", f"স্প্রিংয়ের বিভবশক্তি = {_f(v)} J",
            [(f"U = ½kx² = ½ × {_f(p['k'])} × ({_f(p['x'])})² = {_f(v)} J", f"U = ½kx² = ½ × {_f(p['k'])} × ({_f(p['x'])})² = {_f(v)} J")],
            "U = ½kx²।", "U = ½kx².", v)
    h = p["u"] ** 2 / (4 * G)
    return _res("phy_spring_energy", f"height where KE = PE is h = {_f(h)} m", f"যে উচ্চতায় গতিশক্তি = বিভবশক্তি, h = {_f(h)} m",
        [(f"মোট শক্তি = ½mu²; সমান হলে mgh = ¼mu²", "Total energy = ½mu²; at equality mgh = ¼mu²"),
         (f"h = u²/(4g) = ({_f(p['u'])})² ÷ (4 × 9.8) = {_f(h)} m", f"h = u²/(4g) = ({_f(p['u'])})² ÷ (4 × 9.8) = {_f(h)} m")],
        "সমান মানে প্রতিটি মোট শক্তির অর্ধেক।", "Equal means each is half the total energy.", h)

register(Solver("phy_spring_energy", 4, "স্প্রিংয়ের শক্তি ও KE = PE উচ্চতা", "Spring energy and KE = PE height",
    {"k": "N/m", "m": "kg", "v": "m/s", "u": "m/s"}, _rec_spring_energy, _solve_spring_energy,
    ["স্প্রিং ধ্রুবক 100000 N/m, 5 kg বস্তু 10 m/s বেগে স্প্রিংয়ে আঘাত করলে সংকোচন কত?",
     "50 m/s বেগে ছোড়া বস্তুর কোন উচ্চতায় গতিশক্তি ও বিভবশক্তি সমান হবে?"], PHY))

# ---- 10.2 charge equilibrium + 10.4 potential
def _rec_charge_eq(text):
    t = _low(text)
    if has(t, "বিভব", "potential", "voltage") and has(t, "কাজ", "work", "kaj"):
        W = [q.value for q in quantities(text) if q.dim == "energy"]
        qs_ = [abs(v) for v, s, e in _nums(text) if 0 < abs(v) < 100]
        charges = [q.value for q in quantities(text) if q.dim == "charge"]
        if W and (charges or qs_):
            return {"kind": "potential", "W": W[0], "q": charges[0] if charges else qs_[-1]}
    if has(t, "সাম্য", "equilibrium", "বল শূন্য", "zero force", "কোথায় রাখলে", "be zero", "net force is zero", "লব্ধি বল শূন্য"):
        # charges like +9C +16C or 9 μC
        vals = [v for v, s, e in _nums(text)]
        dists = [q.value for q in quantities(text) if q.dim == "len"]
        if len(vals) >= 2 and dists:
            return {"kind": "equilibrium", "q1": abs(vals[0]), "q2": abs(vals[1]), "d": dists[0],
                    "opposite": has(t, "বিপরীত", "opposite", "+9c and -", "ধনাত্মক ও ঋণাত্মক")}
    return None

def _solve_charge_eq(p):
    if p["kind"] == "potential":
        v = p["W"] / p["q"]
        return _res("phy_charge_equilibrium", f"potential difference V = {_f(v)} V", f"বিভব পার্থক্য V = {_f(v)} V",
            [(f"V = W/q = {_f(p['W'])} ÷ {_f(p['q'])} = {_f(v)} V", f"V = W/q = {_f(p['W'])} ÷ {_f(p['q'])} = {_f(v)} V")],
            "প্রতি কুলম্বে কাজই বিভব।", "Potential is work per coulomb.", v)
    a, b = math.sqrt(p["q1"]), math.sqrt(p["q2"])
    if p.get("opposite"):
        # outside, nearer smaller charge
        x = p["d"] * a / abs(b - a) if a != b else None
        if x is None:
            return _res("phy_charge_equilibrium", "no finite equilibrium point for equal opposite charges",
                "সমান বিপরীত আধানের জন্য সসীম সাম্য বিন্দু নেই", [("দুই বল কখনো সমান হয় না।", "The two forces never balance.")],
                "ছোট আধানের বাইরের দিকে খুঁজো।", "Look outside, nearer the smaller charge.", None)
        return _res("phy_charge_equilibrium", f"equilibrium {_f(x)} m from the smaller charge, outside the pair",
            f"সাম্য বিন্দু ছোট আধান থেকে {_f(x)} m দূরে, জোড়ার বাইরে",
            [(f"x = d√q₁/|√q₂−√q₁| = {_f(x)} m", f"x = d√q₁/|√q₂−√q₁| = {_f(x)} m")],
            "বিপরীত আধানে সাম্য বাইরে, ছোটটির কাছে।", "Opposite charges: equilibrium outside, nearer the smaller.", x)
    x = p["d"] * a / (a + b)
    cm = f" = {_f(x * 100)} cm" if x < 1 else ""
    return _res("phy_charge_equilibrium", f"equilibrium x = {_f(x)} m{cm} from the first charge",
        f"সাম্য বিন্দু প্রথম আধান থেকে x = {_f(x)} m{cm} দূরে",
        [(f"দুই বল সমান: q₁/x² = q₂/(d−x)²", "Forces equal: q₁/x² = q₂/(d−x)²"),
         (f"x = d√q₁/(√q₁+√q₂) = {_f(p['d'])} × {_f(a)} ÷ ({_f(a)}+{_f(b)}) = {_f(x)} m",
          f"x = d√q₁/(√q₁+√q₂) = {_f(p['d'])} × {_f(a)} ÷ ({_f(a)}+{_f(b)}) = {_f(x)} m")],
        "সাম্য বিন্দু ছোট আধানের কাছে থাকে।", "The balance point is nearer the smaller charge.", x)

register(Solver("phy_charge_equilibrium", 10, "আধানের সাম্য বিন্দু ও বিভব", "Charge equilibrium point and potential V = W/q",
    {"q1": "charge", "q2": "charge", "d": "m", "W": "J", "q": "C"}, _rec_charge_eq, _solve_charge_eq,
    ["+9C ও +16C আধান 1 m দূরে থাকলে কোথায় তৃতীয় আধান রাখলে বল শূন্য হবে?",
     "5 C আধান সরাতে 100 J কাজ হলে বিভব পার্থক্য কত?"], PHY))

# ---- 1.5 error propagation
def _rec_error_prop(text):
    t = _low(text)
    if not has(t, "ত্রুটি", "error", "truti"):
        return None
    if not has(t, "ক্ষেত্রফল", "আয়তন", "area", "volume", "khetrofol", "ayoton"):
        return None
    pct = _near_num(text, ["%", "শতাংশ", "percent"])
    if pct is None:
        m = re.search(r"(\d+(?:\.\d+)?)\s*%", t)
        pct = float(m.group(1)) if m else None
    sides = [q.value for q in quantities(text) if q.dim == "len"]
    if pct is not None:
        power = 3 if has(t, "আয়তন", "volume", "ayoton", "ঘনক", "cube") else 2
        return {"kind": "pct", "pct": pct, "power": power}
    if len(sides) >= 3:
        least = _near_num(text, ["ক্ষুদ্রতম", "least count", "ruler", "স্কেল"]) or 0.01
        return {"kind": "box", "sides": sides[:3], "least": least}
    return None

def _solve_error_prop(p):
    if p["kind"] == "box":
        rel = sum(p["least"] / s for s in p["sides"]) * 100
        return _res("phy_error_propagation", f"percentage error in volume ≈ {_f(rel)}%",
            f"আয়তনে শতকরা ত্রুটি ≈ {_f(rel)}%",
            [(f"প্রতিটি বাহুর আপেক্ষিক ত্রুটি যোগ হয়: " + " + ".join(f"{_f(p['least']/s*100)}%" for s in p["sides"]) + f" = {_f(rel)}%",
              "Relative errors of the sides add: " + " + ".join(f"{_f(p['least']/s*100)}%" for s in p["sides"]) + f" = {_f(rel)}%")],
            "গুণফলের আপেক্ষিক ত্রুটি যোগ হয়।", "Relative errors add for products.", rel)
    approx = p["power"] * p["pct"]
    exact = ((1 + p["pct"] / 100) ** p["power"] - 1) * 100
    name = "area" if p["power"] == 2 else "volume"
    name_bn = "ক্ষেত্রফলে" if p["power"] == 2 else "আয়তনে"
    return _res("phy_error_propagation", f"error in {name} ≈ {_f(approx)}% (exact {_f(exact)}%)",
        f"{name_bn} ত্রুটি ≈ {_f(approx)}% (নির্ভুল {_f(exact)}%)",
        [(f"দৈর্ঘ্যে {_f(p['pct'])}% ত্রুটি হলে {name_bn} প্রায় {p['power']} × {_f(p['pct'])}% = {_f(approx)}%",
          f"A {_f(p['pct'])}% length error gives about {p['power']} × {_f(p['pct'])}% = {_f(approx)}% in {name}")],
        "ঘাত যত, ত্রুটি তত গুণ।", "Multiply the relative error by the power.", approx)

register(Solver("phy_error_propagation", 1, "ক্ষেত্রফল ও আয়তনে ত্রুটির বিস্তার", "Error propagation in area and volume",
    {"pct": "% length error", "power": "2 or 3"}, _rec_error_prop, _solve_error_prop,
    ["বর্গাকার বইয়ের দৈর্ঘ্য মাপতে 10% ত্রুটি হলে ক্ষেত্রফলে ত্রুটি কত শতাংশ?",
     "Length error 2% hole volume e error koto %?"], PHY))

# ---- 7.4 sound speed vs temperature
def _rec_sound_temp(text):
    t = _low(text)
    if not has(t, "শব্দের বেগ", "sound speed", "speed of sound", "shobder beg"):
        return None
    if not has(t, "তাপমাত্রা", "temperature", "tapmatra", "°c"):
        return None
    vels = [q.value for q in quantities(text) if q.dim == "vel"]
    temps = [q.value for q in quantities(text) if q.dim == "temp"]
    if len(temps) < 2:
        temps = [float(m.group(1)) for m in re.finditer(r"([-+]?\d+(?:\.\d+)?)\s*(?:°?\s*c\b|ডিগ্রি|degree)", t)]
    if vels and len(temps) >= 2:
        return {"v1": vels[0], "t1": temps[0], "t2": temps[1]}
    if len(temps) >= 1 and has(t, "0 °c", "0°c", "শূন্য"):
        return {"v1": 332.0, "t1": 0.0, "t2": temps[-1]}
    return None

def _solve_sound_temp(p):
    v = p["v1"] + 0.6 * (p["t2"] - p["t1"])
    return _res("phy_sound_temp", f"speed of sound at {_f(p['t2'])} °C = {_f(v)} m/s",
        f"{_f(p['t2'])} °C তাপমাত্রায় শব্দের বেগ = {_f(v)} m/s",
        [(f"প্রতি °C তাপমাত্রা বাড়লে বেগ বাড়ে প্রায় 0.6 m/s", "Speed rises about 0.6 m/s per °C"),
         (f"v₂ = {_f(p['v1'])} + 0.6 × ({_f(p['t2'])} − {_f(p['t1'])}) = {_f(v)} m/s",
          f"v₂ = {_f(p['v1'])} + 0.6 × ({_f(p['t2'])} − {_f(p['t1'])}) = {_f(v)} m/s")],
        "Δv ≈ 0.6 × ΔT।", "Δv ≈ 0.6 × ΔT.", v)

register(Solver("phy_sound_temp", 7, "তাপমাত্রায় শব্দের বেগের পরিবর্তন", "Speed of sound versus temperature",
    {"v1": "m/s", "t1": "C", "t2": "C"}, _rec_sound_temp, _solve_sound_temp,
    ["10 °C তাপমাত্রায় শব্দের বেগ 338 m/s হলে 30 °C তাপমাত্রায় কত?",
     "Sound speed 332 m/s at 0 C, temperature 25 C hole beg koto?"], PHY))

# ---- 5.8 Young's modulus, 5.6 crown, 6.5 density heating
def _rec_youngs(text):
    t = _low(text)
    if not has(t, "ইয়াং", "young", "পীড়ন", "বিকৃতি", "stress", "strain"):
        return None
    F = [q.value for q in quantities(text) if q.dim == "force"]
    A = [q.value for q in quantities(text) if q.dim == "area"]
    lens = [q.value for q in quantities(text) if q.dim == "len"]
    if F and A and len(lens) >= 2:
        L, dL = max(lens), min(lens)
        return {"F": F[0], "A": A[0], "L": L, "dL": dL}
    return None

def _solve_youngs(p):
    stress = p["F"] / p["A"]; strain = p["dL"] / p["L"]; Y = stress / strain
    return _res("phy_youngs_modulus", f"Young's modulus Y = {_f(Y)} Pa (stress {_f(stress)} Pa, strain {_f(strain)})",
        f"ইয়াংস মডুলাস Y = {_f(Y)} Pa (পীড়ন {_f(stress)} Pa, বিকৃতি {_f(strain)})",
        [(f"পীড়ন = F/A = {_f(p['F'])} ÷ {_f(p['A'])} = {_f(stress)} Pa", f"Stress = F/A = {_f(p['F'])} ÷ {_f(p['A'])} = {_f(stress)} Pa"),
         (f"বিকৃতি = ΔL/L = {_f(p['dL'])} ÷ {_f(p['L'])} = {_f(strain)}", f"Strain = ΔL/L = {_f(p['dL'])} ÷ {_f(p['L'])} = {_f(strain)}"),
         (f"Y = পীড়ন ÷ বিকৃতি = {_f(Y)} Pa", f"Y = stress ÷ strain = {_f(Y)} Pa")],
        "Y = (F/A) ÷ (ΔL/L)।", "Y = (F/A) ÷ (ΔL/L).", Y)

register(Solver("phy_youngs_modulus", 5, "পীড়ন, বিকৃতি ও ইয়াংস মডুলাস", "Stress, strain and Young's modulus",
    {"F": "N", "A": "m2", "L": "m", "dL": "m"}, _rec_youngs, _solve_youngs,
    ["একটি তারে 1000 N বল, প্রস্থচ্ছেদ 1 mm2, দৈর্ঘ্য 2 m, প্রসারণ 1 mm হলে ইয়াংস মডুলাস কত?"], PHY))

def _rec_crown(text):
    t = _low(text)
    in_air_water = has(t, "in air", "বাতাসে", "বায়ুতে") and has(t, "in water", "পানিতে") and has(t, "ঘনত্ব", "density")
    if not (has(t, "মুকুট", "crown", "আপাত ভর", "apparent mass", "apparent weight") or in_air_water):
        return None
    masses = [q.value for q in quantities(text) if q.dim == "mass"]
    if len(masses) < 2:  # weights in newtons
        ws = [q.value for q in quantities(text) if q.dim == "force"]
        if len(ws) >= 2 and max(ws) > min(ws):
            return {"air": max(ws), "water": min(ws), "newton": True}
    if len(masses) >= 2:
        return {"air": max(masses), "water": min(masses)}
    return None

def _solve_crown(p):
    if p.get("newton"):
        loss = p["air"] - p["water"]; vol = loss / (1000.0 * 9.8); rho = p["air"] / loss * 1000.0
        return _res("phy_crown_density", f"density = {_f(rho)} kg/m³", f"ঘনত্ব = {_f(rho)} kg/m³",
            [(f"ওজন হ্রাস = {_f(p['air'])} − {_f(p['water'])} = {_f(loss)} N = অপসারিত পানির ওজন (প্লবতা)",
              f"Loss of weight = {_f(p['air'])} − {_f(p['water'])} = {_f(loss)} N = weight of water displaced (buoyancy)"),
             (f"আয়তন V = {_f(loss)} ÷ (1000 × 9.8) = {_f(vol)} m³", f"Volume V = {_f(loss)} ÷ (1000 × 9.8) = {_f(vol)} m³"),
             (f"ঘনত্ব = (বাতাসে ওজন ÷ ওজন হ্রাস) × 1000 = {_f(p['air'])} ÷ {_f(loss)} × 1000 = {_f(rho)} kg/m³",
              f"Density = (weight in air ÷ loss) × 1000 = {_f(p['air'])} ÷ {_f(loss)} × 1000 = {_f(rho)} kg/m³")],
            "ওজন হ্রাস থেকেই আয়তন পাওয়া যায়।", "The loss of weight gives the volume.", rho)
    vol = (p["air"] - p["water"]) / 1000.0
    rho = p["air"] / vol
    return _res("phy_crown_density", f"density = {_f(rho)} kg/m³ (volume {_f(vol)} m³)",
        f"ঘনত্ব = {_f(rho)} kg/m³ (আয়তন {_f(vol)} m³)",
        [(f"আপাত ভর হ্রাস = {_f(p['air'])} − {_f(p['water'])} = {_f(p['air']-p['water'])} kg = অপসারিত পানির ভর",
          f"Apparent loss = {_f(p['air'])} − {_f(p['water'])} = {_f(p['air']-p['water'])} kg = mass of water displaced"),
         (f"আয়তন = {_f(p['air']-p['water'])} ÷ 1000 = {_f(vol)} m³; ঘনত্ব = {_f(p['air'])} ÷ {_f(vol)} = {_f(rho)} kg/m³",
          f"Volume = {_f(vol)} m³; density = {_f(p['air'])} ÷ {_f(vol)} = {_f(rho)} kg/m³")],
        "ভর হ্রাস থেকেই আয়তন পাওয়া যায়।", "The apparent loss gives the volume.", rho)

register(Solver("phy_crown_density", 5, "আপাত ভর থেকে ঘনত্ব (মুকুট)", "Density from apparent mass (crown)",
    {"air": "kg", "water": "kg"}, _rec_crown, _solve_crown,
    ["একটি মুকুটের বাতাসে ভর 10 kg, পানিতে আপাত ভর 9.4 kg হলে ঘনত্ব কত?"], PHY))

def _rec_density_heating(text):
    t = _low(text)
    if not has(t, "ঘনত্ব", "density", "ghonotto"):
        return None
    if not has(t, "তাপমাত্রা", "heated", "heating", "গরম", "temperature rise", "বাড়ালে", "উত্তপ্ত"):
        return None
    dens = [q.value for q in quantities(text) if q.dim == "den"]
    alpha = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:×|x)\s*10\s*\^?\s*-(\d+)", normalize(text))
    if m: alpha = float(m.group(1)) * 10 ** -int(m.group(2))
    temps = [q.value for q in quantities(text) if q.dim == "temp"]
    if dens and alpha and temps:
        return {"rho": dens[0], "alpha": alpha, "dT": temps[-1]}
    return None

def _solve_density_heating(p):
    v = p["rho"] / (1 + 3 * p["alpha"] * p["dT"])
    return _res("phy_density_heating", f"new density = {_f(v)} kg/m³", f"নতুন ঘনত্ব = {_f(v)} kg/m³",
        [(f"আয়তন প্রসারণ সহগ γ = 3α = {_f(3*p['alpha'])} /°C", f"Volume coefficient γ = 3α = {_f(3*p['alpha'])} /°C"),
         (f"ρ₂ = ρ₁/(1+γΔθ) = {_f(p['rho'])} ÷ (1 + {_f(3*p['alpha'])} × {_f(p['dT'])}) = {_f(v)} kg/m³",
          f"ρ₂ = ρ₁/(1+γΔθ) = {_f(p['rho'])} ÷ (1 + {_f(3*p['alpha'])} × {_f(p['dT'])}) = {_f(v)} kg/m³")],
        "গরম হলে আয়তন বাড়ে, ঘনত্ব কমে।", "Heating expands volume, so density falls.", v)

register(Solver("phy_density_heating", 6, "তাপে ঘনত্বের পরিবর্তন", "Density change on heating",
    {"rho": "kg/m3", "alpha": "/C", "dT": "C"}, _rec_density_heating, _solve_density_heating,
    ["সোনার ঘনত্ব 19300 kg/m3, দৈর্ঘ্য প্রসারণ সহগ 14 × 10^-6 /°C, তাপমাত্রা 100 °C বাড়ালে নতুন ঘনত্ব কত?"], PHY))

# ---- 12.3 transformer DC; 13.2 decay daughter
def _rec_transformer_dc(text):
    t = _low(text)
    if has(t, "transformer", "ট্রান্সফরমার", "ট্রান্সফর্মার") and has(t, "dc", "ডিসি", "direct current", "একমুখী"):
        volts = [q.value for q in quantities(text) if q.dim == "volt"]
        return {"V": volts[0] if volts else None}
    return None

def _solve_transformer_dc(p):
    return _res("phy_transformer_dc", "secondary voltage = 0 V: a transformer does not work on DC",
        "গৌণ বিভব = 0 V: ট্রান্সফরমার DC তে কাজ করে না",
        [("DC তে চৌম্বক ফ্লাক্সের পরিবর্তন হয় না, তাই গৌণ কুণ্ডলীতে আবেশিত বিভব শূন্য।",
          "DC gives no changing magnetic flux, so the induced secondary voltage is zero.")],
        "ট্রান্সফরমারের জন্য পরিবর্তী ফ্লাক্স লাগে, অর্থাৎ AC।", "A transformer needs changing flux, i.e. AC.", 0.0)

register(Solver("phy_transformer_dc", 12, "ট্রান্সফরমারে DC দিলে", "Transformer fed with DC",
    {"V": "input V"}, _rec_transformer_dc, _solve_transformer_dc,
    ["ট্রান্সফরমারের মুখ্য কুণ্ডলীতে 12 V DC দিলে গৌণ বিভব কত?"], PHY))

_Z_OF = {"H": 1, "He": 2, "C": 6, "N": 7, "O": 8, "Na": 11, "P": 15, "K": 19, "Co": 27, "Sr": 38, "I": 53, "Cs": 55,
         "Pb": 82, "Bi": 83, "Po": 84, "Rn": 86, "Ra": 88, "Ac": 89, "Th": 90, "Pa": 91, "U": 92, "Np": 93, "Pu": 94, "Am": 95}
_SYM_OF = {"uranium": "U", "ইউরেনিয়াম": "U", "thorium": "Th", "থোরিয়াম": "Th", "radium": "Ra", "রেডিয়াম": "Ra",
           "radon": "Rn", "রেডন": "Rn", "polonium": "Po", "পোলোনিয়াম": "Po", "lead": "Pb", "সীসা": "Pb", "carbon": "C",
           "কার্বন": "C", "cobalt": "Co", "কোবাল্ট": "Co", "strontium": "Sr", "iodine": "I", "আয়োডিন": "I", "cesium": "Cs",
           "caesium": "Cs", "phosphorus": "P", "ফসফরাস": "P", "potassium": "K", "পটাসিয়াম": "K", "plutonium": "Pu",
           "প্লুটোনিয়াম": "Pu", "bismuth": "Bi", "actinium": "Ac", "protactinium": "Pa", "nitrogen": "N", "sodium": "Na"}
_SUP, _SUB = "⁰¹²³⁴⁵⁶⁷⁸⁹", "₀₁₂₃₄₅₆₇₈₉"

def decay_parse(text):
    """Parent nucleus from '²³⁸₉₂U', 'U-238', 'Uranium-238', '238U', 'Z = 92, A = 238'. Returns (Z, A, symbol) or None.
    Read from the raw text: normalising first would glue the superscript A and subscript Z into one number."""
    m = re.search("([" + _SUP + "]{1,3})\\s*([" + _SUB + "]{1,3})?\\s*([A-Z][a-z]?)", text)
    if m:
        A = int(m.group(1).translate(str.maketrans(_SUP, "0123456789")))
        sym = m.group(3)
        Z = int(m.group(2).translate(str.maketrans(_SUB, "0123456789"))) if m.group(2) else _Z_OF.get(sym)
        if Z: return Z, A, sym
    low = text.lower()
    for name, sym in _SYM_OF.items():
        m = re.search(re.escape(name) + r"\s*[-–]?\s*(\d{1,3})(?!\d)", low)
        if m: return _Z_OF[sym], int(m.group(1)), sym
    m = re.search(r"(?<![A-Za-z])([A-Z][a-z]?)\s*[-–]\s*(\d{1,3})(?!\d)", text) or \
        re.search(r"(?<![\d.])(\d{1,3})\s*([A-Z][a-z]?)(?![a-z])", text)
    if m:
        sym, A = (m.group(1), int(m.group(2))) if m.group(1)[0].isalpha() else (m.group(2), int(m.group(1)))
        if sym in _Z_OF: return _Z_OF[sym], A, sym
    z = _near_num(text, ["পারমাণবিক সংখ্যা", "atomic number", "z =", "z="])
    a = _near_num(text, ["ভরসংখ্যা", "ভর সংখ্যা", "mass number", "a =", "a="])
    if z is not None and a is not None and z == int(z) and a == int(a):
        return int(z), int(a), None
    return None

def _rec_decay(text):
    t = _low(text)
    if not has(t, "আলফা", "alpha", "বিটা", "beta", "গামা", "gamma", "ক্ষয়", "decay", "কন্যা"):
        return None
    if has(t, "অর্ধায়ু", "half-life", "half life"):
        return None
    got = decay_parse(text)
    if not got:
        return None
    z, a = got[0], got[1]
    kind = "alpha" if has(t, "আলফা", "alpha") else "beta+" if has(t, "beta+", "বিটা+") else "beta" if has(t, "বিটা", "beta") else "gamma"
    return {"Z": int(z), "A": int(a), "kind": kind}

def _solve_decay(p):
    if p["kind"] == "alpha": dz, da, particle = -2, -4, "⁴₂He (α)"
    elif p["kind"] == "beta": dz, da, particle = 1, 0, "⁰₋₁e (β⁻)"
    elif p["kind"] == "beta+": dz, da, particle = -1, 0, "⁰₊₁e (β⁺)"
    else: dz, da, particle = 0, 0, "γ"
    Z, A = p["Z"] + dz, p["A"] + da
    dsym = next((k for k, v in _Z_OF.items() if v == Z), None)
    name = f" ({dsym}-{A})" if dsym else ""
    return _res("phy_decay_daughter", f"daughter nucleus: Z = {Z}, A = {A}{name} (emits {particle})",
        f"কন্যা নিউক্লিয়াস: Z = {Z}, A = {A}{name} (নির্গত {particle})",
        [(f"মাতৃ নিউক্লিয়াস Z={p['Z']}, A={p['A']}; {p['kind']} ক্ষয়ে Z {dz:+d}, A {da:+d}",
          f"Parent Z={p['Z']}, A={p['A']}; {p['kind']} decay changes Z by {dz:+d}, A by {da:+d}"),
         (f"কন্যা: Z = {Z}, A = {A}", f"Daughter: Z = {Z}, A = {A}")],
        "α: Z−2, A−4; β⁻: Z+1; γ: অপরিবর্তিত।", "α: Z−2, A−4; β⁻: Z+1; γ: unchanged.", float(Z))

register(Solver("phy_decay_daughter", 13, "আলফা/বিটা/গামা ক্ষয়ে কন্যা নিউক্লিয়াস", "Alpha/beta/gamma decay daughter nucleus",
    {"Z": "atomic number", "A": "mass number", "kind": "alpha|beta|gamma"}, _rec_decay, _solve_decay,
    ["একটি নিউক্লিয়াসের পারমাণবিক সংখ্যা 92, ভরসংখ্যা 238, আলফা ক্ষয়ের পর কন্যা মৌলের Z ও A কত?",
     "Z = 6, A = 14 nucleus beta decay hole daughter Z A koto?"], PHY))

# ================================================================ Gap batch 2 (2026-12-17 taxonomy, remaining partials)
# 1.1 standalone units, 3.2 force-over-time, 4.7 staged efficiency, 4.8 E=mc² (SSC wording),
# 5.2 mixture density, 7.1 pendulum, 9.4 TIR/fibre, 10.3 electric field. Every recognizer is
# cue-gated so it cannot steal a neighbouring type; insufficient data declines (None).

def _qtys(text, dim):
    return [q.value for q in quantities(text) if q.dim == dim]

def _pcts(text):
    return [float(m.group(1)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(?:%|শতাংশ|percent)", _low(text))]

_WORD_NUM = {"এক": 1, "দুই": 2, "দুটি": 2, "তিন": 3, "তিনটি": 3, "চার": 4, "চারটি": 4, "পাঁচ": 5, "পাঁচটি": 5,
             "ছয়": 6, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
             "ek": 1, "dui": 2, "tin": 3, "char": 4, "panch": 5, "choy": 6}

# ---- 1.1 standalone unit conversion (common SSC/HSC units)
# alias -> (dimension, factor to base unit, display)
_CONV_UNITS = {}
def _cu(dim, factor, disp, *aliases):
    for a in aliases:
        _CONV_UNITS[a] = (dim, factor, disp)
_cu("len", 1e-9, "nm", "nm", "nanometre", "nanometer")
_cu("len", 1e-6, "µm", "µm", "um", "micrometre", "micrometer")
_cu("len", 1e-3, "mm", "mm", "millimetre", "millimeter", "মিমি", "মিলিমিটার")
_cu("len", 0.01, "cm", "cm", "centimetre", "centimeter", "সেমি", "সেন্টিমিটার")
_cu("len", 0.0254, "inch", "inch", "inches", "ইঞ্চি")
_cu("len", 0.3048, "ft", "ft", "foot", "feet", "ফুট")
_cu("len", 0.9144, "yard", "yard", "yards", "গজ")
_cu("len", 1, "m", "metre", "metres", "meter", "meters", "মিটার", "m")
_cu("len", 1000, "km", "km", "kilometre", "kilometres", "kilometer", "kilometers", "কিমি", "কিলোমিটার")
_cu("len", 1609.344, "mile", "mile", "miles", "মাইল")
_cu("mass", 1e-6, "mg", "mg", "milligram", "মিলিগ্রাম")
_cu("mass", 1e-3, "g", "gram", "grams", "গ্রাম", "g")
_cu("mass", 1, "kg", "kg", "kilogram", "kilograms", "কেজি", "কিলোগ্রাম")
_cu("mass", 100, "quintal", "quintal", "কুইন্টাল")
_cu("mass", 1000, "tonne", "tonne", "tonnes", "ton", "tons", "টন")
_cu("time", 1e-3, "ms", "ms", "millisecond", "milliseconds")
_cu("time", 1, "s", "second", "seconds", "sec", "secs", "সেকেন্ড", "s")
_cu("time", 60, "min", "minute", "minutes", "min", "mins", "মিনিট")
_cu("time", 3600, "h", "hour", "hours", "hr", "hrs", "ঘণ্টা", "ঘন্টা", "h")
_cu("time", 86400, "day", "day", "days", "দিন")
_cu("time", 31536000, "year", "year", "years", "বছর")
_cu("vol", 1e-6, "ml", "ml", "millilitre", "milliliter", "মিলিলিটার")
_cu("vol", 1e-6, "cc", "cc", "cm3", "cm^3", "ঘনসেমি", "ঘন সেমি")
_cu("vol", 1e-3, "litre", "litre", "litres", "liter", "liters", "লিটার", "dm3", "dm^3", "l")
_cu("vol", 1, "m³", "m3", "m^3", "ঘনমিটার", "ঘন মিটার", "cubic metre", "cubic meter")
_cu("area", 1e-6, "mm²", "mm2", "mm^2")
_cu("area", 1e-4, "cm²", "cm2", "cm^2", "বর্গসেমি", "বর্গ সেমি")
_cu("area", 1, "m²", "m2", "m^2", "বর্গমিটার", "বর্গ মিটার", "square metre", "square meter")
_cu("area", 1e4, "hectare", "hectare", "hectares", "হেক্টর")
_cu("area", 1e6, "km²", "km2", "km^2", "বর্গকিমি")
_cu("vel", 0.01, "cm/s", "cm/s")
_cu("vel", 1, "m/s", "m/s", "ms-1", "metre per second", "meter per second", "মি/সে", "মিটার/সেকেন্ড")
_cu("vel", 1 / 3.6, "km/h", "km/h", "km/hr", "kmh-1", "kilometre per hour", "kilometer per hour", "কিমি/ঘণ্টা", "কিলোমিটার/ঘণ্টা")
_cu("vel", 0.44704, "mph", "mph", "mile per hour", "miles per hour")
_cu("acc", 0.01, "cm/s²", "cm/s2", "cm/s^2")
_cu("acc", 1, "m/s²", "m/s2", "m/s^2", "ms-2", "মি/সে2", "মি/সে^2")
_cu("energy", 1.602e-19, "eV", "ev", "electronvolt", "electron volt")
_cu("energy", 4.186, "cal", "cal", "calorie", "calories", "ক্যালরি")
_cu("energy", 1, "J", "joule", "joules", "জুল", "j")
_cu("energy", 1000, "kJ", "kj", "kilojoule", "কিলোজুল")
_cu("energy", 4186, "kcal", "kcal", "kilocalorie")
_cu("energy", 1e6, "MJ", "mj", "megajoule")
_cu("energy", 3.6e6, "kWh", "kwh", "kilowatt-hour", "kilowatt hour", "কিলোওয়াট-ঘণ্টা", "unit", "units", "ইউনিট")
_cu("power", 1, "W", "watt", "watts", "ওয়াট", "w")
_cu("power", 746, "hp", "hp", "horsepower", "অশ্বক্ষমতা")
_cu("power", 1000, "kW", "kw", "kilowatt", "কিলোওয়াট")
_cu("power", 1e6, "MW", "mw", "megawatt")
_cu("pres", 1, "Pa", "pa", "pascal", "প্যাসকেল", "n/m2", "n/m^2")
_cu("pres", 133.322, "mmHg", "mmhg", "torr")
_cu("pres", 1000, "kPa", "kpa", "kilopascal")
_cu("pres", 1e5, "bar", "bar")
_cu("pres", 101325, "atm", "atm", "atmosphere", "বায়ুমণ্ডলীয় চাপ")
_cu("force", 1e-5, "dyne", "dyne", "dynes", "ডাইন")
_cu("force", 1, "N", "newton", "newtons", "নিউটন", "n")
_cu("force", 1000, "kN", "kn", "kilonewton")
_cu("charge", 1e-9, "nC", "nc", "nanocoulomb")
_cu("charge", 1e-6, "µC", "µc", "μc", "uc", "microcoulomb", "মাইক্রোকুলম্ব")
_cu("charge", 1e-3, "mC", "millicoulomb")
_cu("charge", 1, "C", "coulomb", "coulombs", "কুলম্ব", "c")
_cu("current", 1e-3, "mA", "ma", "milliampere")
_cu("current", 1, "A", "ampere", "amperes", "amp", "amps", "অ্যাম্পিয়ার", "এম্পিয়ার", "a")
_cu("volt", 1e-3, "mV", "millivolt")
_cu("volt", 1, "V", "volt", "volts", "ভোল্ট", "v")
_cu("volt", 1000, "kV", "kv", "kilovolt", "কিলোভোল্ট")
_cu("res", 1, "Ω", "ohm", "ohms", "ওহম", "ω")
_cu("res", 1000, "kΩ", "kohm", "kω")
_cu("cap", 1e-12, "pF", "pf", "picofarad")
_cu("cap", 1e-6, "µF", "µf", "μf", "uf", "microfarad", "মাইক্রোফ্যারাড")
_cu("cap", 1, "F", "farad", "farads", "ফ্যারাড", "f")
_cu("den", 1, "kg/m³", "kg/m3", "kg/m^3", "g/l", "g/litre", "কেজি/মি3", "কেজি/মি^3")
_cu("den", 1000, "g/cc", "g/cc", "g/cm3", "g/cm^3", "kg/l", "kg/litre", "গ্রাম/ঘনসেমি", "গ্রাম/ঘন সেমি")
_cu("freq", 1, "Hz", "hz", "hertz", "হার্জ")
_cu("freq", 1000, "kHz", "khz", "kilohertz")
_cu("freq", 1e6, "MHz", "mhz", "megahertz")
_cu("angle", 1, "degree", "degree", "degrees", "ডিগ্রি", "°")
_cu("angle", 57.29578, "radian", "radian", "radians", "রেডিয়ান", "rad")
_CONV_ALIASES = sorted(_CONV_UNITS, key=len, reverse=True)
_CONV_NUM = re.compile(r"([-+]?\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*[-+]?\d+|e[-+]?\d+)?)\s*")

def _conv_mentions(t):
    out, i = [], 0
    while i < len(t):
        hit = None
        for a in _CONV_ALIASES:
            if t.startswith(a, i):
                before = t[i - 1] if i else " "
                after = t[i + len(a)] if i + len(a) < len(t) else " "
                if a[0].isascii() and (before.isalnum() or before == "."):
                    continue
                if a[-1].isascii() and a[-1].isalpha() and after.isalpha():
                    continue
                hit = a
                break
        if hit:
            out.append((i, i + len(hit), hit))
            i += len(hit)
        else:
            i += 1
    return out

def _rec_unit_conversion(text):
    t = _low(text)
    if has(t, "celsius", "fahrenheit", "kelvin", "সেলসিয়াস", "ফারেনহাইট", "কেলভিন"):
        return None  # phy_temp_scale owns temperature scales
    if re.search(r"→|->|⟶|=>|বিক্রিয়া|reaction|উৎপন্ন|produced|মোল|mole|molar", t):
        return None  # a reaction or mole problem is chemistry, not a unit conversion
    if not has(t, "convert", "রূপান্তর", "rupantor", "কত", "koto", "=", "how many", "how much",
               "প্রকাশ কর", "express in", "in terms of", " te ", " e ", "তে কত", "এ কত"):
        return None
    # a calculation ask is not a standalone conversion
    if has(t, "efficiency", "কর্মদক্ষতা", "pendulum", "দোলক", "collision", "সংঘর্ষ", "friction", "ঘর্ষণ",
           "critical angle", "সংকট কোণ", "electric field", "প্রাবল্য", "mixture", "মিশ্রণ", "bill", "বিল",
           "travell", "travels", "যাত্রা", "lift", "তুলতে", "তোলে", "bulb runs", "প্রতিদিন", "per day"):
        return None
    mentions = _conv_mentions(t)
    if len(mentions) < 2:
        return None
    # source = the (single) numbered unit
    src = None
    for s, e, a in mentions:
        head = t[:s].rstrip()
        m = _CONV_NUM.search(head)
        if m and m.end() == len(head) and not head[:m.start()].rstrip().endswith("/"):
            if src is not None:
                return None  # two numbered quantities: a problem, not a conversion
            raw = m.group(1).replace(" ", "")
            if "×10" in raw or "x10" in raw or "*10" in raw:
                x, y = re.split(r"(?:×|x|\*)10\^?", raw)
                val = float(x) * 10 ** int(y)
            else:
                val = float(raw)
            src = (m.start(), e, a, val)
    if src is None:
        return None
    dim, sf, sdisp = _CONV_UNITS[src[2]]
    targets = [(s, e, a) for s, e, a in mentions
               if not (s >= src[0] and e <= src[1]) and _CONV_UNITS[a][0] == dim and a != src[2]]
    if len(targets) != 1:
        return None
    ts, te, ta = targets[0]
    _, tf, tdisp = _CONV_UNITS[ta]
    # no other numbers anywhere (unit exponents inside mentions are already consumed)
    rest = list(t)
    for s, e in ((src[0], src[1]), (ts, te)):
        for i in range(s, e):
            rest[i] = " "
    if re.search(r"\d", "".join(rest)):
        return None
    return {"value": src[3], "src": sdisp, "dst": tdisp, "factor": sf / tf}

def _solve_unit_conversion(p):
    v = p["value"] * p["factor"]
    return _res("phy_unit_conversion", f"{_f(p['value'])} {p['src']} = {_f(v)} {p['dst']}",
        f"{_f(p['value'])} {p['src']} = {_f(v)} {p['dst']}",
        [(f"1 {p['src']} = {_f(p['factor'])} {p['dst']}", f"1 {p['src']} = {_f(p['factor'])} {p['dst']}"),
         (f"{_f(p['value'])} {p['src']} = {_f(p['value'])} × {_f(p['factor'])} {p['dst']} = {_f(v)} {p['dst']}",
          f"{_f(p['value'])} {p['src']} = {_f(p['value'])} × {_f(p['factor'])} {p['dst']} = {_f(v)} {p['dst']}")],
        "আগে দুই এককের সম্পর্ক (1 একক = কত অন্য একক) লেখো, তারপর গুণ করো।",
        "Write how one source unit relates to the target unit, then multiply.", v)

register(Solver("phy_unit_conversion", 1, "একক রূপান্তর", "Standalone unit conversion",
    {"value": "number", "src": "from unit", "dst": "to unit", "factor": "multiply by"},
    _rec_unit_conversion, _solve_unit_conversion,
    ["Convert 2.5 hours to seconds", "৩.৫ কিলোমিটার = কত মিটার?", "72 km/h = koto m/s?", "10 inch e koto cm?"], PHY))

# ---- 3.2 force over time: impulse-momentum compose (a, Δp, v, s together)
def _rec_force_time(text):
    t = _low(text)
    if has(t, "collision", "সংঘর্ষ", "collide", "rebound", "ফিরে আস", "stick together", "একসাথে চল",
           "work done", "কাজের পরিমাণ", "power", "ক্ষমতা", "খমতা"):
        return None
    if not has(t, "force", "বল", "bol", "impulse", "ঘাত", "ghat"):
        return None
    forces = _qtys(text, "force")
    times = _qtys(text, "time")
    masses = _qtys(text, "mass")
    vels = _qtys(text, "vel")
    lens = _qtys(text, "len")
    friction = 0.0
    if len(forces) >= 2 and has(t, "friction", "ঘর্ষণ", "gharshan"):
        # friction is the force nearest the friction word; applied is the other
        qs = [q for q in quantities(text) if q.dim == "force"]
        spans = [(m.start(), m.end()) for w in ("friction", "ঘর্ষণ", "gharshan")
                 for m in re.finditer(re.escape(w), t)]
        def _fric_score(q):
            best = 999
            for a, b in spans:
                if b <= q.pos:
                    best = min(best, q.pos - b)          # "friction 10 N"
                elif a >= q.pos + len(q.raw):
                    best = min(best, a - (q.pos + len(q.raw)) + 5)  # "10 N friction"
            return best
        fric_q = min(qs, key=_fric_score)
        friction = fric_q.value
        forces = [q.value for q in qs if q is not fric_q]
    target = has(t, "velocity", "speed", "বেগ", "beg", "দ্রুতি", "distance", "দূরত্ব", "durotto", "সরণ",
                 "acceleration", "ত্বরণ", "tworon", "momentum", "ভরবেগ", "vorbeg", "bhorbeg",
                 "impulse", "ঘাত", "acts for", "ধরে", "dhore", "কতদূর", "mass koto", "ভর কত")
    if not target:
        return None
    if forces and times and masses:
        u = vels[0] if vels else 0.0
        return {"kind": "compose", "F": forces[0], "f": friction, "m": masses[0], "t": times[0], "u": u}
    if forces and times and lens and has(t, "mass", "ভর", "bhor"):
        return {"kind": "mass_from_s", "F": forces[0], "f": friction, "t": times[0], "s": lens[0],
                "u": vels[0] if vels else 0.0}
    if forces and times and has(t, "impulse", "ঘাত", "momentum", "ভরবেগ"):
        return {"kind": "impulse_only", "F": forces[0], "f": friction, "t": times[0]}
    return None

def _solve_force_time(p):
    net = p["F"] - p.get("f", 0.0)
    imp = net * p["t"]
    if p["kind"] == "impulse_only":
        return _res("phy_force_time", f"impulse = change in momentum Δp = {_f(imp)} kg·m/s",
            f"বলের ঘাত = ভরবেগের পরিবর্তন Δp = {_f(imp)} kg·m/s",
            [(f"ঘাত = Ft = {_f(net)} × {_f(p['t'])} = {_f(imp)} N·s", f"Impulse = Ft = {_f(net)} × {_f(p['t'])} = {_f(imp)} N·s")],
            "ঘাত Ft = ভরবেগের পরিবর্তন।", "Impulse Ft = change in momentum.", imp)
    if p["kind"] == "mass_from_s":
        a = 2 * (p["s"] - p["u"] * p["t"]) / p["t"] ** 2
        if a <= 0:
            raise ValueError("non-positive acceleration")
        m = net / a
        v = p["u"] + a * p["t"]
        return _res("phy_force_time", f"mass m = {_f(m)} kg (a = {_f(a)} m/s², final velocity v = {_f(v)} m/s)",
            f"ভর m = {_f(m)} kg (ত্বরণ a = {_f(a)} m/s², শেষ বেগ v = {_f(v)} m/s)",
            [(f"s = ut + ½at² থেকে a = 2(s − ut)/t² = {_f(a)} m/s²", f"From s = ut + ½at², a = 2(s − ut)/t² = {_f(a)} m/s²"),
             (f"m = F/a = {_f(net)} ÷ {_f(a)} = {_f(m)} kg", f"m = F/a = {_f(net)} ÷ {_f(a)} = {_f(m)} kg")],
            "আগে সরণ-সময় থেকে ত্বরণ, তারপর F = ma।", "Acceleration from distance-time first, then F = ma.", m)
    a = net / p["m"]
    v = p["u"] + a * p["t"]
    s = p["u"] * p["t"] + 0.5 * a * p["t"] ** 2
    steps = [(f"ত্বরণ a = F/m = {_f(net)} ÷ {_f(p['m'])} = {_f(a)} m/s²", f"Acceleration a = F/m = {_f(net)} ÷ {_f(p['m'])} = {_f(a)} m/s²"),
             (f"ঘাত = Ft = {_f(net)} × {_f(p['t'])} = {_f(imp)} N·s = ভরবেগের পরিবর্তন Δp",
              f"Impulse = Ft = {_f(net)} × {_f(p['t'])} = {_f(imp)} N·s = change in momentum Δp"),
             (f"শেষ বেগ v = u + at = {_f(p['u'])} + {_f(a)} × {_f(p['t'])} = {_f(v)} m/s",
              f"Final velocity v = u + at = {_f(p['u'])} + {_f(a)} × {_f(p['t'])} = {_f(v)} m/s"),
             (f"দূরত্ব s = ut + ½at² = {_f(s)} m", f"Distance s = ut + ½at² = {_f(s)} m")]
    if p.get("f"):
        steps.insert(0, (f"লব্ধি বল = {_f(p['F'])} − ঘর্ষণ {_f(p['f'])} = {_f(net)} N",
                         f"Net force = {_f(p['F'])} − friction {_f(p['f'])} = {_f(net)} N"))
    return _res("phy_force_time",
        f"a = {_f(a)} m/s², impulse Δp = {_f(imp)} kg·m/s, final velocity v = {_f(v)} m/s, distance s = {_f(s)} m",
        f"ত্বরণ a = {_f(a)} m/s², ঘাত Δp = {_f(imp)} kg·m/s, শেষ বেগ v = {_f(v)} m/s, দূরত্ব s = {_f(s)} m",
        steps, "আগে a = F/m, তারপর ঘাত Ft আর গতির সমীকরণ।",
        "First a = F/m, then impulse Ft and the motion equations.", v)

register(Solver("phy_force_time", 3, "সময় ধরে বল: ঘাত ও গতি একসাথে", "Force over time: impulse, velocity and distance together",
    {"F": "N", "m": "kg", "t": "s", "u": "m/s"}, _rec_force_time, _solve_force_time,
    ["5 kg বস্তুর উপর 100 N বল 10 s ধরে কাজ করলে শেষ বেগ ও দূরত্ব কত?",
     "A 4 kg body, force 20 N acts for 3 s from rest. Find final velocity and distance."], PHY))

# ---- 4.7 staged / multi-step efficiency
def _rec_efficiency_stages(text):
    t = _low(text)
    if has(t, "carnot", "কার্নো", "ত্রুটি", "error", "heat engine", "তাপ ইঞ্জিন"):
        return None
    eff_cue = has(t, "efficiency", "কর্মদক্ষতা", "kormodokkhota", "kormodokkota")
    loss_cue = has(t, "loss", "অপচয়", "opochoy", "opochoy", "lost")
    stage_cue = has(t, "stage", "ধাপ", "dhap", "step", "পর্যায়ে", "porjaye")
    if not (eff_cue or (loss_cue and stage_cue)):
        return None
    pcts = _pcts(text)
    # stage count: number/word near stage word
    n = None
    m = re.search(r"(\d+)\s*(?:stages?|steps?|ধাপ|dhap)", t) or re.search(r"(?:stages?|ধাপ)\s*(?:of\s*)?(\d+)", t)
    if m:
        n = int(m.group(1))
    else:
        for w, v in _WORD_NUM.items():
            if re.search(re.escape(w) + r"\s*(?:টি\s*)?(?:stages?|steps?|ধাপ|dhap)", t):
                n = v
                break
    energies = _qtys(text, "energy")
    powers = _qtys(text, "power")
    inp = energies[0] if energies else (powers[0] if powers else None)
    inp_unit = "J" if energies else ("W" if powers else None)
    # lifting-motor single efficiency stays with phy_power
    if not stage_cue and len(pcts) < 2:
        return None
    if n and n >= 2 and len(pcts) == 1:
        kind = "loss_each" if loss_cue and not has(t, "efficiency each", "প্রতি ধাপে কর্মদক্ষতা") else "eff_each"
        if loss_cue and has(t, "each", "প্রতি", "proti", "per stage", "ধাপে"):
            kind = "loss_each"
        return {"kind": kind, "n": n, "pct": pcts[0], "input": inp, "unit": inp_unit}
    if len(pcts) >= 2:
        # percentages are efficiencies unless clearly losses
        if loss_cue and not eff_cue:
            fracs = [1 - x / 100 for x in pcts]
        else:
            fracs = [x / 100 for x in pcts]
        return {"kind": "list", "fracs": fracs, "input": inp, "unit": inp_unit}
    return None

def _solve_efficiency_stages(p):
    if p["kind"] == "list":
        fracs = p["fracs"]
        overall = 1.0
        for f in fracs:
            overall *= f
        step_bn = "মোট কর্মদক্ষতা = " + " × ".join(_f(f * 100) + "%" for f in fracs) + f" = {_f(overall * 100)}%"
        step_en = "Overall efficiency = " + " × ".join(_f(f * 100) + "%" for f in fracs) + f" = {_f(overall * 100)}%"
    else:
        f = (1 - p["pct"] / 100) if p["kind"] == "loss_each" else p["pct"] / 100
        overall = f ** p["n"]
        step_bn = f"প্রতি ধাপে থাকে {_f(f * 100)}%; {p['n']} ধাপে মোট = ({_f(f)})^{p['n']} = {_f(overall * 100)}%"
        step_en = f"Each stage keeps {_f(f * 100)}%; over {p['n']} stages overall = ({_f(f)})^{p['n']} = {_f(overall * 100)}%"
    steps = [(step_bn, step_en)]
    ans_en = f"overall efficiency = {_f(overall * 100)}%"
    ans_bn = f"মোট কর্মদক্ষতা = {_f(overall * 100)}%"
    if p.get("input"):
        out = p["input"] * overall
        steps.append((f"কার্যকর আউটপুট = {_f(p['input'])} × {_f(overall)} = {_f(out)} {p['unit']}",
                      f"Useful output = {_f(p['input'])} × {_f(overall)} = {_f(out)} {p['unit']}"))
        ans_en += f", useful output = {_f(out)} {p['unit']}"
        ans_bn += f", কার্যকর আউটপুট = {_f(out)} {p['unit']}"
        return _res("phy_efficiency_stages", ans_en, ans_bn, steps,
                    "ধাপগুলোর কর্মদক্ষতা যোগ নয়, গুণ হয়।", "Stage efficiencies multiply, they do not add.", out)
    return _res("phy_efficiency_stages", ans_en, ans_bn, steps,
                "ধাপগুলোর কর্মদক্ষতা যোগ নয়, গুণ হয়।", "Stage efficiencies multiply, they do not add.", overall * 100)

register(Solver("phy_efficiency_stages", 4, "ধাপে ধাপে কর্মদক্ষতা ও অপচয়", "Staged efficiency and multi-stage loss",
    {"fracs": "stage efficiencies as fractions", "input": "J or W"},
    _rec_efficiency_stages, _solve_efficiency_stages,
    ["4 stages each 10% loss, overall efficiency koto?",
     "একটি যন্ত্রের প্রথম ধাপে কর্মদক্ষতা 80%, দ্বিতীয় ধাপে 90% হলে মোট কর্মদক্ষতা কত?"], PHY))

# ---- 4.8 E = mc² in SSC wording (both directions)
def _rec_mass_energy(text):
    t = _low(text)
    if has(t, "time dilation", "dilated", "কাল দীর্ঘায়ন", "kinetic", "গতিশক্তি", "0.6c", "0.8c"):
        return None
    cue = has(t, "e = mc", "e=mc", "mc2", "mc^2", "mc²", "mass-energy", "mass energy", "ভর-শক্তি",
              "সমতুল্য শক্তি", "সমতুল্য ভর", "somotullo", "সম্পূর্ণ শক্তিতে", "শক্তিতে রূপান্তর",
              "converted into energy", "convert into energy", "equivalent energy", "equivalent mass",
              "mass is equivalent", "energy is equivalent", "equivalent to", "energy equivalent",
              "einstein", "আইনস্টাইন", "ভর শক্তিতে", "bhor shoktite")
    if not cue:
        return None
    if "equivalent to" in t and not has(t, "mass", "energy", "ভর", "শক্তি", "bhor", "shokti", "mc"):
        return None
    masses = _qtys(text, "mass")
    energies = _qtys(text, "energy")
    m_plain = re.search(r"(?<![a-z])m\s*=\s*(\d+(?:\.\d+)?(?:e[-+]?\d+)?)", t)
    ask_mass = has(t, "সমতুল্য ভর", "equivalent mass", "mass is equivalent", "ভর কত", "bhor koto", "mass koto")
    if energies and (ask_mass or not masses):
        return {"kind": "mass", "E": energies[0]}
    if masses:
        return {"kind": "energy", "m": masses[0]}
    if m_plain:
        return {"kind": "energy", "m": float(m_plain.group(1))}
    return None

def _solve_mass_energy(p):
    c = 3e8
    if p["kind"] == "energy":
        v = p["m"] * c ** 2
        return _res("phy_mass_energy", f"equivalent energy E = {_f(v)} J",
            f"সমতুল্য শক্তি E = {_f(v)} J",
            [(f"E = mc², c = 3×10⁸ m/s", "E = mc², c = 3×10⁸ m/s"),
             (f"E = {_f(p['m'])} × (3×10⁸)² = {_f(v)} J", f"E = {_f(p['m'])} × (3×10⁸)² = {_f(v)} J")],
            "ভর কেজিতে নিয়ে E = mc² বসাও।", "Mass in kg, then E = mc².", v)
    v = p["E"] / c ** 2
    return _res("phy_mass_energy", f"equivalent mass m = {_f(v)} kg",
        f"সমতুল্য ভর m = {_f(v)} kg",
        [(f"E = mc² থেকে m = E/c²", "From E = mc², m = E/c²"),
         (f"m = {_f(p['E'])} ÷ (3×10⁸)² = {_f(v)} kg", f"m = {_f(p['E'])} ÷ (3×10⁸)² = {_f(v)} kg")],
        "m = E/c², c = 3×10⁸ m/s।", "m = E/c² with c = 3×10⁸ m/s.", v)

register(Solver("phy_mass_energy", 4, "ভর-শক্তি সমতুল্যতা (E = mc²)", "Mass-energy equivalence E = mc²",
    {"m": "kg", "E": "J"}, _rec_mass_energy, _solve_mass_energy,
    ["1 g ভরের সমতুল্য শক্তি কত? E = mc²", "How much mass is equivalent to 9e16 J of energy?"], PHY))

# ---- 5.2 mixture / solution density
def _rec_mixture_density(text):
    t = _low(text)
    if has(t, "ভাস", "submerged", "floating", "মুকুট", "crown", "আপাত", "molarity", "মোলারিটি",
           "বরফ", "ice", "শেষ তাপমাত্রা", "final temperature"):
        return None
    mix_cue = has(t, "মিশ্রণ", "mixture", "mishron", "মিশিয়ে", "মেশালে", "মেশানো", "মিশালে", "mixed", "mix ",
                  "mishiye", "meshale", "mishale", "mishano", "দ্রবণ", "solution", "drabon")
    den_cue = has(t, "ঘনত্ব", "density", "ghonotto")
    if not (mix_cue and den_cue):
        return None
    masses = _qtys(text, "mass")
    vols = _qtys(text, "vol")
    dens = _qtys(text, "den")
    if len(dens) >= 2 and len(vols) >= 2:
        return {"kind": "two_liquids", "dens": dens[:2], "vols": vols[:2]}
    if len(dens) == 1 and len(vols) == 2 and has(t, "পানি", "water", "pani"):
        return {"kind": "two_liquids", "dens": [dens[0], 1000.0], "vols": vols[:2]}
    if len(masses) >= 2 and len(vols) >= 2:
        return {"kind": "masses_vols", "masses": masses, "vols": vols}
    if len(masses) >= 2 and vols:
        return {"kind": "masses_vol", "masses": masses, "vol": vols[0]}
    if len(masses) == 1 and vols and has(t, "পানি", "water", "pani"):
        return {"kind": "solute_water", "m": masses[0], "vol": vols[0]}
    return None

def _solve_mixture_density(p):
    if p["kind"] == "two_liquids":
        mtot = sum(d * v for d, v in zip(p["dens"], p["vols"]))
        vtot = sum(p["vols"])
        steps = [(f"মোট ভর = " + " + ".join(f"{_f(d)}×{_f(v)}" for d, v in zip(p["dens"], p["vols"])) + f" = {_f(mtot)} kg",
                  f"Total mass = " + " + ".join(f"{_f(d)}×{_f(v)}" for d, v in zip(p["dens"], p["vols"])) + f" = {_f(mtot)} kg")]
    elif p["kind"] == "masses_vols":
        mtot, vtot = sum(p["masses"]), sum(p["vols"])
        steps = [(f"মোট ভর = {_f(mtot)} kg, মোট আয়তন = {_f(vtot)} m³",
                  f"Total mass = {_f(mtot)} kg, total volume = {_f(vtot)} m³")]
    elif p["kind"] == "masses_vol":
        mtot, vtot = sum(p["masses"]), p["vol"]
        steps = [(f"মোট ভর = " + " + ".join(_f(m) for m in p["masses"]) + f" = {_f(mtot)} kg",
                  f"Total mass = " + " + ".join(_f(m) for m in p["masses"]) + f" = {_f(mtot)} kg")]
    else:
        m_water = p["vol"] * 1000.0
        mtot, vtot = p["m"] + m_water, p["vol"]
        steps = [(f"পানির ভর = {_f(p['vol'])} m³ × 1000 kg/m³ = {_f(m_water)} kg (আয়তন প্রায় একই ধরা হলো)",
                  f"Water mass = {_f(p['vol'])} m³ × 1000 kg/m³ = {_f(m_water)} kg (volume taken as unchanged)"),
                 (f"মোট ভর = {_f(p['m'])} + {_f(m_water)} = {_f(mtot)} kg",
                  f"Total mass = {_f(p['m'])} + {_f(m_water)} = {_f(mtot)} kg")]
    rho = mtot / vtot
    steps.append((f"মিশ্রণের ঘনত্ব ρ = মোট ভর ÷ মোট আয়তন = {_f(mtot)} ÷ {_f(vtot)} = {_f(rho)} kg/m³",
                  f"Mixture density ρ = total mass ÷ total volume = {_f(mtot)} ÷ {_f(vtot)} = {_f(rho)} kg/m³"))
    return _res("phy_mixture_density", f"mixture density = {_f(rho)} kg/m³ (= {_f(rho / 1000)} g/cc)",
        f"মিশ্রণের ঘনত্ব = {_f(rho)} kg/m³ (= {_f(rho / 1000)} g/cc)", steps,
        "মিশ্রণের ঘনত্বে সব উপাদানের ভর যোগ হয়, শুধু একটার নয়।",
        "Add every component's mass; mixture density is total mass over total volume.", rho)

register(Solver("phy_mixture_density", 5, "মিশ্রণ ও দ্রবণের ঘনত্ব", "Density of a mixture or solution",
    {"masses": "kg list", "vol": "m3"}, _rec_mixture_density, _solve_mixture_density,
    ["1 kg পানি ও 0.25 kg লবণ মিশিয়ে আয়তন 1200 cc হলে মিশ্রণের ঘনত্ব কত?",
     "500 ml পানিতে 100 g চিনি মেশালে দ্রবণের ঘনত্ব কত?"], PHY))

# ---- 7.1 simple pendulum: period / length / g / frequency
def _rec_pendulum(text):
    t = _low(text)
    if not has(t, "pendulum", "দোলক", "dolok", "সরল দোলন"):
        return None
    if has(t, "spring", "স্প্রিং", "wave", "তরঙ্গ", "angular frequency", "কৌণিক কম্পাঙ্ক"):
        return None
    lens = _qtys(text, "len")
    times = _qtys(text, "time")
    freqs = _qtys(text, "freq")
    accs = _qtys(text, "acc")
    g = accs[0] if accs else 9.8
    gm = re.search(r"(?<![a-z])g\s*=\s*(\d+(?:\.\d+)?)", t)
    if gm and not accs:
        g = float(gm.group(1))
    T = times[0] if times else (1 / freqs[0] if freqs else None)
    if T is None and has(t, "seconds pendulum", "second's pendulum", "সেকেন্ড দোলক", "second pendulum"):
        T = 2.0  # a seconds pendulum beats once a second: period 2 s
    ask_g = has(t, "g koto", "g এর মান", "g-এর মান", "value of g", "g নির্ণয়", "অভিকর্ষজ ত্বরণ কত")
    ask_len = has(t, "দৈর্ঘ্য কত", "length koto", "length?", "find the length", "doirgho koto", "দৈর্ঘ্য নির্ণয়",
                  "length of a seconds pendulum", "length of the seconds pendulum", "length of seconds pendulum")
    # plain formal-English period-only asks stay with the existing HSC SHM solver
    if lens and not (ask_g or ask_len) and not has(t, "frequency", "কম্পাঙ্ক", "kompanko", "koto", "কত",
                                                   "দোলক", "dolok", "moon", "চাঁদ", "cm", "সেমি") \
            and not accs and not gm:
        return None
    if ask_g and lens and T:
        return {"kind": "g", "L": lens[0], "T": T}
    if ask_len and T and not lens:
        return {"kind": "length", "T": T, "g": g}
    if lens:
        return {"kind": "period", "L": lens[0], "g": g}
    if T and ask_len:
        return {"kind": "length", "T": T, "g": g}
    return None

def _solve_pendulum(p):
    if p["kind"] == "period":
        T = 2 * math.pi * math.sqrt(p["L"] / p["g"])
        f = 1 / T
        return _res("phy_pendulum", f"period T = {_f(T)} s, frequency f = {_f(f)} Hz",
            f"পর্যায়কাল T = {_f(T)} s, কম্পাঙ্ক f = {_f(f)} Hz",
            [(f"T = 2π√(L/g) = 2π√({_f(p['L'])}/{_f(p['g'])}) = {_f(T)} s",
              f"T = 2π√(L/g) = 2π√({_f(p['L'])}/{_f(p['g'])}) = {_f(T)} s"),
             (f"কম্পাঙ্ক f = 1/T = 1/{_f(T)} = {_f(f)} Hz (ববের ভরের উপর নির্ভর করে না)",
              f"Frequency f = 1/T = 1/{_f(T)} = {_f(f)} Hz (independent of the bob's mass)")],
            "T = 2π√(L/g); দৈর্ঘ্য মিটারে।", "T = 2π√(L/g) with L in metres.", T)
    if p["kind"] == "length":
        L = p["g"] * (p["T"] / (2 * math.pi)) ** 2
        return _res("phy_pendulum", f"length L = {_f(L)} m",
            f"দৈর্ঘ্য L = {_f(L)} m",
            [(f"T = 2π√(L/g) থেকে L = g(T/2π)²", "From T = 2π√(L/g), L = g(T/2π)²"),
             (f"L = {_f(p['g'])} × ({_f(p['T'])}/2π)² = {_f(L)} m", f"L = {_f(p['g'])} × ({_f(p['T'])}/2π)² = {_f(L)} m")],
            "সূত্র উল্টে L বের করো।", "Rearrange T = 2π√(L/g) for L.", L)
    g = 4 * math.pi ** 2 * p["L"] / p["T"] ** 2
    return _res("phy_pendulum", f"g = {_f(g)} m/s²",
        f"g = {_f(g)} m/s²",
        [(f"T = 2π√(L/g) থেকে g = 4π²L/T²", "From T = 2π√(L/g), g = 4π²L/T²"),
         (f"g = 4π² × {_f(p['L'])} ÷ ({_f(p['T'])})² = {_f(g)} m/s²",
          f"g = 4π² × {_f(p['L'])} ÷ ({_f(p['T'])})² = {_f(g)} m/s²")],
        "সূত্র উল্টে g বের করো।", "Rearrange T = 2π√(L/g) for g.", g)

register(Solver("phy_pendulum", 7, "সরল দোলক: পর্যায়কাল, দৈর্ঘ্য, g ও কম্পাঙ্ক",
    "Simple pendulum: period, length, g and frequency",
    {"L": "m", "T": "s", "g": "m/s2"}, _rec_pendulum, _solve_pendulum,
    ["সরল দোলকের দৈর্ঘ্য 1 m হলে পর্যায়কাল ও কম্পাঙ্ক কত?",
     "Pendulum period 2 s hole length koto?", "দোলকের দৈর্ঘ্য 0.56 m, পর্যায়কাল 1.5 s হলে g কত?"], PHY))

# ---- 9.4 critical angle / TIR, incl. optical fibre core-cladding
def _rec_tir(text):
    t = _low(text)
    cue = has(t, "critical angle", "সংকট কোণ", "songkot kon", "total internal", "পূর্ণ অভ্যন্তরীণ",
              "optical fibre", "optical fiber", "অপটিক্যাল ফাইবার", "fibre", "fiber", "ফাইবার",
              "cladding", "ক্ল্যাডিং", "tir")
    if not cue:
        return None
    if has(t, "refraction angle", "প্রতিসরণ কোণ") and not has(t, "critical", "সংকট", "total internal",
                                                              "পূর্ণ অভ্যন্তরীণ", "fibre", "fiber", "ফাইবার", "tir"):
        return None
    def lab(pats):
        for pat in pats:
            m = re.search(pat + r"\s*=\s*(\d+(?:\.\d+)?)", t)
            if m:
                return float(m.group(1))
    n1 = lab([r"n1", r"n₁", r"core[^0-9]{0,25}", r"কোর[^0-9]{0,15}"])
    n2 = lab([r"n2", r"n₂", r"clad\w*[^0-9]{0,25}", r"ক্ল্যাডিং[^0-9]{0,15}"])
    ns = [v for v, s, e in _nums(text) if 1 < v <= 3 and "." in normalize(text)[s:e]]
    if n1 is None and ns:
        n1 = ns[0]
    if n2 is None:
        rest = [v for v in ns if v != n1]
        n2 = rest[0] if rest else 1.0
    angles = [v for v, s, e in _nums(text)
              if 0 < v < 90 and ("°" in normalize(text)[e:e + 3] or "degree" in t[e:e + 12] or "ডিগ্রি" in t[e:e + 12])]
    inc = lab([r"incidence angle", r"angle of incidence", r"আপতন কোণ", r"apoton kon"])
    if inc is None and angles and has(t, "incidence", "আপতন", "apoton", "hobe ki", "হবে কি", "will tir", "tir hobe"):
        inc = angles[0]
    # find n from a given critical angle
    if has(t, "প্রতিসরণাঙ্ক কত", "refractive index koto", "find n", "n koto") and angles and not ns:
        return {"kind": "find_n", "theta_c": angles[0], "n2": n2}
    if n1 is None:
        return None
    # plain single-medium critical-angle asks stay with phy_refraction; this solver
    # takes the fibre / two-medium / TIR-verdict / BN-Banglish variants it was built for
    two_media = len(ns) >= 2 or lab([r"n1", r"n2"]) is not None
    if not (two_media or inc is not None or has(t, "fibre", "fiber", "ফাইবার", "clad", "ক্ল্যাডিং",
                                                "total internal", "পূর্ণ অভ্যন্তরীণ", "সংকট", "songkot",
                                                "koto", "tir", "core", "কোর")):
        return None
    return {"kind": "critical", "n1": n1, "n2": n2, "inc": inc}

def _solve_tir(p):
    if p["kind"] == "find_n":
        n = p["n2"] / math.sin(math.radians(p["theta_c"]))
        return _res("phy_tir_critical", f"refractive index n = {_f(n)}",
            f"প্রতিসরণাঙ্ক n = {_f(n)}",
            [(f"sinθc = n₂/n₁ থেকে n₁ = n₂/sinθc = {_f(p['n2'])}/sin{_f(p['theta_c'])}° = {_f(n)}",
              f"From sinθc = n₂/n₁, n₁ = n₂/sinθc = {_f(p['n2'])}/sin{_f(p['theta_c'])}° = {_f(n)}")],
            "সংকট কোণ থেকে sinθc = 1/n (বায়ুর সাপেক্ষে)।", "sinθc = 1/n against air.", n)
    if p["n2"] >= p["n1"]:
        return _res("phy_tir_critical",
            "no critical angle: total internal reflection is impossible going to a denser medium",
            "সংকট কোণ নেই: ঘন মাধ্যমে যাওয়ার সময় পূর্ণ অভ্যন্তরীণ প্রতিফলন সম্ভব নয়",
            [(f"n₂ = {_f(p['n2'])} ≥ n₁ = {_f(p['n1'])}, তাই sinθc = n₂/n₁ > 1 হতে পারে না",
              f"n₂ = {_f(p['n2'])} ≥ n₁ = {_f(p['n1'])}, so sinθc = n₂/n₁ would exceed 1")],
            "TIR শুধু ঘন থেকে লঘু মাধ্যমে যাওয়ার সময় হয়।",
            "TIR only happens going from denser to rarer medium.", None)
    theta_c = math.degrees(math.asin(p["n2"] / p["n1"]))
    steps = [(f"sinθc = n₂/n₁ = {_f(p['n2'])} ÷ {_f(p['n1'])} = {_f(p['n2'] / p['n1'])}",
              f"sinθc = n₂/n₁ = {_f(p['n2'])} ÷ {_f(p['n1'])} = {_f(p['n2'] / p['n1'])}"),
             (f"θc = {_f(theta_c)}°", f"θc = {_f(theta_c)}°")]
    ans_en = f"critical angle θc = {_f(theta_c)}°"
    ans_bn = f"সংকট কোণ θc = {_f(theta_c)}°"
    if p.get("inc") is not None:
        if p["inc"] > theta_c:
            verdict_en, verdict_bn = "total internal reflection will occur", "পূর্ণ অভ্যন্তরীণ প্রতিফলন হবে"
        elif p["inc"] < theta_c:
            verdict_en, verdict_bn = "no total internal reflection; the ray refracts out", "পূর্ণ অভ্যন্তরীণ প্রতিফলন হবে না; রশ্মি প্রতিসরিত হয়ে বেরিয়ে যাবে"
        else:
            verdict_en, verdict_bn = "the refracted ray grazes the surface (90°)", "প্রতিসরিত রশ্মি পৃষ্ঠ ঘেঁষে যাবে (90°)"
        steps.append((f"আপতন কোণ {_f(p['inc'])}° ও সংকট কোণ {_f(theta_c)}° তুলনা করলে: {verdict_bn}",
                      f"Comparing incidence {_f(p['inc'])}° with θc {_f(theta_c)}°: {verdict_en}"))
        ans_en += f"; incidence {_f(p['inc'])}° → {verdict_en}"
        ans_bn += f"; আপতন কোণ {_f(p['inc'])}° → {verdict_bn}"
    return _res("phy_tir_critical", ans_en, ans_bn, steps,
                "sinθc = লঘু মাধ্যমের n ÷ ঘন মাধ্যমের n; আপতন কোণ θc-এর বেশি হলেই TIR।",
                "sinθc = n(rarer) ÷ n(denser); TIR when incidence exceeds θc.", theta_c)

register(Solver("phy_tir_critical", 9, "সংকট কোণ ও পূর্ণ অভ্যন্তরীণ প্রতিফলন (অপটিক্যাল ফাইবারসহ)",
    "Critical angle and total internal reflection, incl. optical fibre",
    {"n1": "denser/core index", "n2": "rarer/cladding index", "inc": "incidence angle deg"},
    _rec_tir, _solve_tir,
    ["Optical fibre core refractive index 1.50, cladding 1.45, critical angle koto?",
     "কাচের প্রতিসরণাঙ্ক 1.5, বায়ুতে সংকট কোণ কত? আপতন কোণ 50° হলে পূর্ণ অভ্যন্তরীণ প্রতিফলন হবে কি?"], PHY))

# ---- 10.3 electric field strength wording variants
def _rec_electric_field(text):
    text = _strip_k(text)
    t = _low(text)
    cue = has(t, "electric field", "field strength", "তড়িৎ প্রাবল্য", "তড়িৎক্ষেত্র", "তড়িৎ ক্ষেত্র",
              "প্রাবল্য", "probollo", "proboll", "e = f/q", "e=f/q", "e = kq", "potential gradient",
              "বিভব নতি", "বিভবের নতি", "field intensity")
    if not cue:
        return None
    if has(t, "capacitor", "ধারক", "সাম্য", "equilibrium", "কোথায় রাখলে"):
        return None
    forces = _qtys(text, "force")
    charges = [abs(q) for q in _qtys(text, "charge")]
    lens = _qtys(text, "len")
    volts = _qtys(text, "volt")
    # labelled values: E =, F =, q =, Q =, r =, V =, d =
    def lab(name):
        m = re.search(r"(?<![a-z])" + name + r"\s*=\s*([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)", t)
        return float(m.group(1)) if m else None
    E_lab, F_lab, q_lab = lab("e"), lab("f"), lab("q")
    r_lab, V_lab, d_lab = lab("r"), lab("v"), lab("d")
    if F_lab is not None and not forces:
        forces = [F_lab]
    if q_lab is not None and not charges:
        charges = [abs(q_lab)]
    if r_lab is not None and not lens:
        lens = [r_lab]
    if V_lab is not None and not volts:
        volts = [V_lab]
    if d_lab is not None and not lens:
        lens = [d_lab]
    ask_force = has(t, "force koto", "বল কত", "bol koto", "find the force", "force on")
    if E_lab is not None and charges and ask_force:
        return {"kind": "force_from_E", "E": E_lab, "q": charges[0]}
    if volts and lens and has(t, "বিভব", "potential", "voltage", "gradient", "নতি"):
        return {"kind": "gradient", "V": volts[0], "d": lens[0]}
    if forces and charges:
        return {"kind": "F_over_q", "F": forces[0], "q": charges[0]}
    if charges and lens:
        return {"kind": "kQ_r2", "Q": charges[0], "r": lens[0]}
    return None

def _solve_electric_field(p):
    if p["kind"] == "F_over_q":
        v = p["F"] / p["q"]
        return _res("phy_electric_field", f"electric field strength E = {_f(v)} N/C",
            f"তড়িৎ প্রাবল্য E = {_f(v)} N/C",
            [(f"E = F/q = {_f(p['F'])} ÷ {_f(p['q'])} = {_f(v)} N/C",
              f"E = F/q = {_f(p['F'])} ÷ {_f(p['q'])} = {_f(v)} N/C")],
            "প্রতি কুলম্বে বলই প্রাবল্য: E = F/q।", "Field strength is force per coulomb: E = F/q.", v)
    if p["kind"] == "kQ_r2":
        v = 9e9 * p["Q"] / p["r"] ** 2
        return _res("phy_electric_field", f"electric field strength E = {_f(v)} N/C",
            f"তড়িৎ প্রাবল্য E = {_f(v)} N/C",
            [(f"E = kQ/r² = 9×10⁹ × {_f(p['Q'])} ÷ ({_f(p['r'])})² = {_f(v)} N/C",
              f"E = kQ/r² = 9×10⁹ × {_f(p['Q'])} ÷ ({_f(p['r'])})² = {_f(v)} N/C"),
             ("ধনাত্মক আধান থেকে দূরের দিকে, ঋণাত্মক আধানের দিকে।",
              "Direction: away from a positive charge, towards a negative one.")],
            "বিন্দু আধানের ক্ষেত্র E = kQ/r², r মিটারে।", "Point-charge field E = kQ/r², r in metres.", v)
    if p["kind"] == "gradient":
        v = p["V"] / p["d"]
        return _res("phy_electric_field", f"electric field strength E = {_f(v)} V/m (= N/C)",
            f"তড়িৎ প্রাবল্য E = {_f(v)} V/m (= N/C)",
            [(f"E = বিভব পার্থক্য ÷ দূরত্ব = {_f(p['V'])} ÷ {_f(p['d'])} = {_f(v)} V/m",
              f"E = potential difference ÷ distance = {_f(p['V'])} ÷ {_f(p['d'])} = {_f(v)} V/m")],
            "সুষম ক্ষেত্রে E = V/d (বিভব নতি)।", "In a uniform field E = V/d (potential gradient).", v)
    v = p["E"] * p["q"]
    return _res("phy_electric_field", f"force F = {_f(v)} N",
        f"বল F = {_f(v)} N",
        [(f"F = Eq = {_f(p['E'])} × {_f(p['q'])} = {_f(v)} N",
          f"F = Eq = {_f(p['E'])} × {_f(p['q'])} = {_f(v)} N")],
        "E = F/q উল্টে F = Eq।", "Rearrange E = F/q to F = Eq.", v)

register(Solver("phy_electric_field", 10, "তড়িৎ প্রাবল্য (E = F/q, E = kQ/r², বিভব নতি)",
    "Electric field strength: E = F/q, E = kQ/r², potential gradient",
    {"F": "N", "q": "C", "Q": "C", "r": "m", "V": "V", "d": "m"},
    _rec_electric_field, _solve_electric_field,
    ["3 C আধান 10 N বল অনুভব করলে তড়িৎ প্রাবল্য কত?",
     "Electric field at 2 m from a charge of 4e-6 C koto?",
     "বিভব পার্থক্য 100 V, পাতদ্বয়ের দূরত্ব 0.5 m হলে তড়িৎ প্রাবল্য কত?"], PHY))

# ================================================================ Gap batch 3 (2026-12-17)
# Remaining partials probed live: friction work ignored, rebound Δp sign, displacement,
# reflection angle chase, throw height, motor efficiency stolen by lens power,
# pendulum ratio, wavelength in two media. Cue-gated, declines on insufficient data.

def _rec_work_friction(text):
    t = _low(text)
    if not has(t, "ঘর্ষণ", "friction", "gharshan"):
        return None
    if not has(t, "কাজ", "work", "kaj"):
        return None
    forces = _qtys(text, "force"); lens = _qtys(text, "len")
    if len(forces) < 2 or not lens:
        return None
    # friction force is the one near the friction word; applied is the other/larger
    applied = max(forces)
    fric = min(forces) if min(forces) != applied else forces[-1]
    return {"F": applied, "f": fric, "s": lens[0]}

def _solve_work_friction(p):
    wa, wf = p["F"] * p["s"], -p["f"] * p["s"]
    net = wa + wf
    return _res("phy_work_friction",
        f"net work = {_f(net)} J (applied {_f(wa)} J, friction {_f(wf)} J)",
        f"নিট কৃতকাজ = {_f(net)} J (প্রযুক্ত বলের কাজ {_f(wa)} J, ঘর্ষণের কাজ {_f(wf)} J)",
        [(f"প্রযুক্ত বলের কাজ = {_f(p['F'])} × {_f(p['s'])} = {_f(wa)} J", f"Work by applied force = {_f(p['F'])} × {_f(p['s'])} = {_f(wa)} J"),
         (f"ঘর্ষণ সরণের বিপরীতে, তাই কাজ ঋণাত্মক: −{_f(p['f'])} × {_f(p['s'])} = {_f(wf)} J", f"Friction opposes motion, so its work is negative: −{_f(p['f'])} × {_f(p['s'])} = {_f(wf)} J"),
         (f"নিট কাজ = {_f(wa)} − {_f(-wf)} = {_f(net)} J", f"Net work = {_f(wa)} − {_f(-wf)} = {_f(net)} J")],
        "ঘর্ষণের কাজ সবসময় ঋণাত্মক।", "Friction's work is always negative.", net)

register(Solver("phy_work_friction", 4, "ঘর্ষণসহ কৃতকাজ (নিট কাজ)", "Work with friction: net, applied and friction work",
    {"F": "N", "f": "N", "s": "m"}, _rec_work_friction, _solve_work_friction,
    ["100 N বল দিয়ে 10 m সরানো হলো, ঘর্ষণ বল 10 N হলে নিট কৃতকাজ কত?",
     "A 50 N force moves a box 4 m against 10 N friction. Net work koto?"], PHY))

def _rec_momentum_rebound(text):
    t = _low(text)
    if not has(t, "ফিরে", "rebound", "bounce", "প্রতিক্ষেপ", "fire elo", "আঘাত করে"):
        return None
    if not has(t, "ভরবেগ", "momentum", "ঘাত", "impulse", "bharbeg"):
        return None
    masses = _qtys(text, "mass"); vels = _qtys(text, "vel")
    if not masses or not vels:
        return None
    u = vels[0]; v = vels[1] if len(vels) > 1 else u
    return {"m": masses[0], "u": u, "v": v}

def _solve_momentum_rebound(p):
    dp = p["m"] * (p["u"] + p["v"])  # rebound reverses sign: Δp = m(v-(-u)) magnitude
    return _res("phy_momentum_rebound",
        f"change in momentum Δp = {_f(dp)} kg·m/s (magnitude)",
        f"ভরবেগের পরিবর্তন Δp = {_f(dp)} kg·m/s (মান)",
        [(f"আঘাতের আগে ভরবেগ = +{_f(p['m'])} × {_f(p['u'])} = {_f(p['m']*p['u'])}", f"Before: p = +{_f(p['m'])} × {_f(p['u'])} = {_f(p['m']*p['u'])}"),
         (f"ফিরে আসায় দিক উল্টে যায়: ভরবেগ = −{_f(p['m'])} × {_f(p['v'])} = {_f(-p['m']*p['v'])}", f"Rebound reverses direction: p = −{_f(p['m'])} × {_f(p['v'])} = {_f(-p['m']*p['v'])}"),
         (f"Δp = {_f(p['m']*p['u'])} − ({_f(-p['m']*p['v'])}) = {_f(dp)} kg·m/s", f"Δp = {_f(p['m']*p['u'])} − ({_f(-p['m']*p['v'])}) = {_f(dp)} kg·m/s")],
        "ফিরে এলে বেগের চিহ্ন উল্টে যায় — Δp শূন্য নয়, দ্বিগুণ।", "Rebound flips the sign — Δp is not zero.", dp)

register(Solver("phy_momentum_rebound", 3, "প্রতিক্ষেপে ভরবেগের পরিবর্তন", "Momentum change on rebound (sign flip)",
    {"m": "kg", "u": "m/s", "v": "m/s"}, _rec_momentum_rebound, _solve_momentum_rebound,
    ["100 g ভরের বল 10 m/s বেগে দেয়ালে আঘাত করে একই বেগে ফিরে এলো, ভরবেগের পরিবর্তন কত?",
     "A 0.5 kg ball hits a wall at 8 m/s and rebounds at 6 m/s. Change in momentum koto?"], PHY))

def _rec_displacement(text):
    t = _low(text)
    if not has(t, "সরণ", "displacement", "saran"):
        return None
    lens = _qtys(text, "len")
    dirs = [w for w in ("পূর্ব", "পশ্চিম", "উত্তর", "দক্ষিণ", "east", "west", "north", "south") if w in t]
    if len(lens) >= 2 and len(dirs) >= 2:
        return {"kind": "legs", "a": lens[0], "b": lens[1]}
    if lens and has(t, "ফিরে", "return", "back to", "আগের জায়গা", "শুরুর বিন্দু"):
        return {"kind": "return", "a": lens[0]}
    return None

def _solve_displacement(p):
    if p["kind"] == "return":
        return _res("phy_displacement", "displacement = 0 m (back at the start), distance travelled = "
            f"{_f(2*p['a'])} m", f"সরণ = 0 m (শুরুর জায়গায় ফিরে এসেছে), মোট দূরত্ব = {_f(2*p['a'])} m",
            [("সরণ = শেষ অবস্থান − শুরুর অবস্থান = 0", "Displacement = final − initial position = 0")],
            "দূরত্ব আর সরণ এক নয়।", "Distance and displacement differ.", 0.0)
    d = math.hypot(p["a"], p["b"])
    ang = math.degrees(math.atan2(p["b"], p["a"]))
    return _res("phy_displacement", f"displacement = {_f(d)} m (at {_f(ang)}° from the first leg)",
        f"সরণ = {_f(d)} m (প্রথম বাহুর সাথে {_f(ang)}° কোণে)",
        [(f"দুই লম্ব বাহু {_f(p['a'])} m ও {_f(p['b'])} m; সরণ = √({_f(p['a'])}² + {_f(p['b'])}²) = {_f(d)} m",
          f"Perpendicular legs {_f(p['a'])} m and {_f(p['b'])} m; displacement = √({_f(p['a'])}² + {_f(p['b'])}²) = {_f(d)} m")],
        "লম্ব দিকে গেলে পিথাগোরাস।", "Perpendicular legs: Pythagoras.", d)

register(Solver("phy_displacement", 2, "সরণ (লম্ব বাহু ও ফিরে আসা)", "Displacement from perpendicular legs or return trip",
    {"a": "m", "b": "m"}, _rec_displacement, _solve_displacement,
    ["একটি বস্তু 3 m পূর্বে ও 4 m উত্তরে গেল, সরণ কত?",
     "A man walks 60 m east then 80 m north. Displacement koto?"], PHY))

def _rec_reflection_angle(text):
    t = _low(text)
    if not has(t, "প্রতিফলন কোণ", "reflection angle", "angle of reflection", "protifolon kon"):
        return None
    if has(t, "প্রতিসরণ", "refraction", "প্রতিবিম্বের সংখ্যা", "কয়টি প্রতিবিম্ব"):
        return None
    angs = [v for v, s, e in _nums(text) if 0 < v <= 180]
    if not angs:
        return None
    two = has(t, "দুটি দর্পণ", "দুটি আয়না", "two mirrors", "দ্বিতীয় দর্পণ", "second mirror")
    if two and len(angs) >= 2:
        return {"kind": "two", "mirror": angs[0], "inc": angs[1]}
    # 'angle between the incident ray and the mirror (surface)' is measured from the surface, not the normal
    with_surface = re.search(r"(?:ray\s+and\s+the\s+(?:mirror|surface)|with\s+the\s+(?:mirror|surface)|"
                             r"দর্পণের?\s*(?:তলের|পৃষ্ঠের)?\s*সাথে|আয়নার?\s*(?:তলের)?\s*সাথে)", t)
    if with_surface and not has(t, "normal", "অভিলম্ব") and angs[0] < 90:
        return {"kind": "one", "inc": 90 - angs[0], "surface": angs[0]}
    return {"kind": "one", "inc": angs[0]}

def _solve_reflection_angle(p):
    if p["kind"] == "two":
        # mirrors at angle M; ray hits first at incidence i, second incidence = M - (90-i)... book chase:
        # angle with first mirror surface = 90-i; triangle gives incidence at second = M - (90-i) if positive
        inc2 = abs(p["mirror"] - (90 - p["inc"]))
        return _res("phy_reflection_angle",
            f"angle of reflection from the second mirror = {_f(inc2)}°",
            f"দ্বিতীয় দর্পণ থেকে প্রতিফলন কোণ = {_f(inc2)}°",
            [(f"প্রথম দর্পণের তলের সাথে রশ্মির কোণ = 90° − {_f(p['inc'])}° = {_f(90-p['inc'])}°",
              f"Ray makes 90° − {_f(p['inc'])}° = {_f(90-p['inc'])}° with the first mirror surface"),
             (f"দর্পণদ্বয়ের কোণ {_f(p['mirror'])}° থেকে দ্বিতীয় দর্পণে আপতন কোণ = |{_f(p['mirror'])} − {_f(90-p['inc'])}| = {_f(inc2)}°, প্রতিফলন কোণও তাই",
              f"With mirrors at {_f(p['mirror'])}°, incidence at the second = |{_f(p['mirror'])} − {_f(90-p['inc'])}| = {_f(inc2)}°, and reflection equals it")],
            "প্রতিফলন কোণ = আপতন কোণ, প্রতিবার।", "Reflection angle equals incidence, each time.", inc2)
    pre = [(f"দর্পণের তলের সাথে কোণ {_f(p['surface'])}°, তাই অভিলম্বের সাথে আপতন কোণ = 90° − {_f(p['surface'])}° = {_f(p['inc'])}°",
             f"The ray makes {_f(p['surface'])}° with the mirror, so the incidence angle from the normal = 90° − {_f(p['surface'])}° = {_f(p['inc'])}°")] \
        if "surface" in p else []
    return _res("phy_reflection_angle", f"angle of reflection = {_f(p['inc'])}°",
        f"প্রতিফলন কোণ = {_f(p['inc'])}°",
        pre + [(f"প্রতিফলনের সূত্র: প্রতিফলন কোণ = আপতন কোণ = {_f(p['inc'])}° (অভিলম্বের সাথে মাপা)",
          f"Law of reflection: reflection angle = incidence angle = {_f(p['inc'])}° (from the normal)")],
        "কোণ মাপা হয় অভিলম্ব থেকে, তল থেকে নয়।", "Angles are measured from the normal.", p["inc"])

register(Solver("phy_reflection_angle", 8, "প্রতিফলন কোণ (এক ও দুই দর্পণ)", "Reflection angle, one and two mirrors",
    {"inc": "deg", "mirror": "deg"}, _rec_reflection_angle, _solve_reflection_angle,
    ["আপতন কোণ 30 ডিগ্রি হলে প্রতিফলন কোণ কত?",
     "দুটি দর্পণ পরস্পর 90 ডিগ্রিতে আছে, প্রথম দর্পণে আপতন কোণ 30 ডিগ্রি হলে দ্বিতীয় দর্পণ থেকে প্রতিফলন কোণ কত?"], PHY))

def _rec_throw_height(text):
    t = _low(text)
    if has(t, "খাড়া", "vertical", "পাথর"):
        return None  # free-fall solver owns vertical-throw wording
    if not has(t, "ছোড়া", "ছুঁড়", "throw", "thrown", "উপরে নিক্ষেপ", "chora", "নিক্ষেপ"):
        return None
    if not has(t, "সর্বোচ্চ উচ্চতা", "maximum height", "কত উঁচু", "উচ্চতা কত", "how high", "sorbochcho"):
        return None
    vels = _qtys(text, "vel")
    if not vels:
        return None
    return {"u": vels[0]}

def _solve_throw_height(p):
    h = p["u"] ** 2 / (2 * G); tup = p["u"] / G
    return _res("phy_throw_height",
        f"maximum height = {_f(h)} m (time to top {_f(tup)} s, total flight {_f(2*tup)} s)",
        f"সর্বোচ্চ উচ্চতা = {_f(h)} m (উপরে উঠতে {_f(tup)} s, মোট সময় {_f(2*tup)} s)",
        [(f"শক্তির সংরক্ষণ: ½mu² = mgh, ভর বাদ যায়", "Energy conservation: ½mu² = mgh, mass cancels"),
         (f"h = u²/(2g) = {_f(p['u'])}² ÷ (2 × 9.8) = {_f(h)} m", f"h = u²/(2g) = {_f(p['u'])}² ÷ (2 × 9.8) = {_f(h)} m")],
        "ভর যাই হোক, উচ্চতা শুধু বেগের উপর।", "Height depends on speed only, not mass.", h)

register(Solver("phy_throw_height", 4, "নিক্ষেপের সর্বোচ্চ উচ্চতা (শক্তির সংরক্ষণ)", "Maximum throw height from energy conservation",
    {"u": "m/s"}, _rec_throw_height, _solve_throw_height,
    ["10 kg ভরের বস্তু 100 m/s বেগে উপরে ছোড়া হলো, সর্বোচ্চ উচ্চতা কত?",
     "A ball thrown up at 20 m/s, maximum height koto?"], PHY))

def _rec_motor_efficiency(text):
    t = _low(text)
    if not has(t, "কর্মদক্ষতা", "efficiency", "kormodokkhota"):
        return None
    if has(t, "ধাপ", "stage", "অপচয়", "loss"):
        return None  # staged solver owns those
    powers = _qtys(text, "power"); masses = _qtys(text, "mass")
    lens = _qtys(text, "len"); times = _qtys(text, "time")
    if powers and masses and lens and times:
        return {"P": powers[0], "m": masses[0], "h": lens[0], "t": times[0]}
    energies = _qtys(text, "energy")
    if len(energies) == 2 and not masses and has(t, "motor", "মোটর", "machine", "যন্ত্র", "engine", "ইঞ্জিন") \
            and has(t, "useful", "work", "কাজ", "কার্যকর", "output", "gives"):
        return {"kind": "energy", "Ein": max(energies), "Eout": min(energies)}
    return None

def _solve_motor_efficiency(p):
    if p.get("kind") == "energy":
        eta = p["Eout"] / p["Ein"] * 100
        return _res("phy_motor_efficiency", f"efficiency = {_f(eta)}%", f"কর্মদক্ষতা = {_f(eta)}%",
            [(f"কর্মদক্ষতা = কার্যকর কাজ ÷ মোট দেওয়া শক্তি × 100% = {_f(p['Eout'])} ÷ {_f(p['Ein'])} × 100% = {_f(eta)}%",
              f"Efficiency = useful work ÷ energy input × 100% = {_f(p['Eout'])} ÷ {_f(p['Ein'])} × 100% = {_f(eta)}%")],
            "কর্মদক্ষতা = কার্যকর ÷ মোট।", "Efficiency = useful ÷ total.", eta)
    useful = p["m"] * G * p["h"]; total = p["P"] * p["t"]; eta = useful / total * 100
    return _res("phy_motor_efficiency", f"efficiency = {_f(eta)}%",
        f"কর্মদক্ষতা = {_f(eta)}%",
        [(f"কার্যকর কাজ = mgh = {_f(p['m'])} × 9.8 × {_f(p['h'])} = {_f(useful)} J",
          f"Useful work = mgh = {_f(p['m'])} × 9.8 × {_f(p['h'])} = {_f(useful)} J"),
         (f"মোট দেওয়া শক্তি = Pt = {_f(p['P'])} × {_f(p['t'])} = {_f(total)} J",
          f"Total input = Pt = {_f(p['P'])} × {_f(p['t'])} = {_f(total)} J"),
         (f"কর্মদক্ষতা = {_f(useful)} ÷ {_f(total)} × 100% = {_f(eta)}%",
          f"Efficiency = {_f(useful)} ÷ {_f(total)} × 100% = {_f(eta)}%")],
        "কর্মদক্ষতা = কার্যকর ÷ মোট।", "Efficiency = useful ÷ total.", eta)

register(Solver("phy_motor_efficiency", 4, "মোটরের কর্মদক্ষতা (ভর তোলা)", "Motor efficiency lifting a mass",
    {"P": "W", "m": "kg", "h": "m", "t": "s"}, _rec_motor_efficiency, _solve_motor_efficiency,
    ["মোটর 1000 W ক্ষমতায় 15 s এ 100 kg ভর 10 m তুলল, কর্মদক্ষতা কত?",
     "A 500 W motor lifts 50 kg by 6 m in 10 s. Efficiency koto?"], PHY))

def _rec_pendulum_ratio(text):
    t = _low(text)
    if not has(t, "দোলক", "pendulum", "dolok"):
        return None
    nums = [v for v, s, e in _nums(text) if v > 0]
    if has(t, "দৈর্ঘ্য", "length", "doirgho") and has(t, "period", "পর্যায়কাল", "time period", "poryaykal"):
        if has(t, "halved", "half", "অর্ধেক"): return {"kind": "length", "factor": 0.5}
        if has(t, "doubled", "দ্বিগুণ"): return {"kind": "length", "factor": 2.0}
        if has(t, "tripled", "তিনগুণ"): return {"kind": "length", "factor": 3.0}
        if has(t, "quadrupled", "চারগুণ"): return {"kind": "length", "factor": 4.0}
    if not has(t, "গুণ", "times", "ratio", "অনুপাত", "koto gun"):
        return None
    if has(t, "চাঁদে", "moon"):
        return {"kind": "moon"}
    if nums and has(t, "দৈর্ঘ্য", "length", "doirgho"):
        return {"kind": "length", "factor": nums[0]}
    return None

def _solve_pendulum_ratio(p):
    if p["kind"] == "moon":
        r = math.sqrt(9.8 / 1.6)
        return _res("phy_pendulum_ratio", f"period on the Moon is about {_f(r)} times the Earth period (g_moon ≈ 1.6 m/s²)",
            f"চাঁদে পর্যায়কাল পৃথিবীর প্রায় {_f(r)} গুণ (g_চাঁদ ≈ 1.6 m/s²)",
            [(f"T ∝ 1/√g, তাই অনুপাত = √(9.8/1.6) = {_f(r)}", f"T ∝ 1/√g, so ratio = √(9.8/1.6) = {_f(r)}")],
            "g কমলে দোলক ধীরে দোলে।", "Lower g, slower pendulum.", r)
    r = math.sqrt(p["factor"])
    inv = 1 / p["factor"]
    exact = f"1/√{_f(inv)} ≈ " if p["factor"] < 1 and abs(inv - round(inv)) < 1e-9 else ""
    return _res("phy_pendulum_ratio", f"period becomes {exact}{_f(r)} times (T ∝ √L)",
        f"পর্যায়কাল {exact}{_f(r)} গুণ হবে (T ∝ √L)",
        [(f"T = 2π√(L/g); দৈর্ঘ্য {_f(p['factor'])} গুণ হলে T বাড়ে √{_f(p['factor'])} = {_f(r)} গুণ",
          f"T = 2π√(L/g); length ×{_f(p['factor'])} makes T ×√{_f(p['factor'])} = {_f(r)}")],
        "দৈর্ঘ্য 4 গুণ, পর্যায়কাল 2 গুণ।", "Length ×4, period ×2.", r)

register(Solver("phy_pendulum_ratio", 7, "দোলকের পর্যায়কালের অনুপাত", "Pendulum period ratio: length change and Moon",
    {"factor": "length factor"}, _rec_pendulum_ratio, _solve_pendulum_ratio,
    ["দোলকের দৈর্ঘ্য 4 গুণ করলে পর্যায়কাল কত গুণ হবে?",
     "Pendulum length 9 times korle period koto gun?"], PHY))

def _rec_wave_media(text):
    t = _low(text)
    if not has(t, "তরঙ্গদৈর্ঘ্য", "wavelength", "tarangadoirgho"):
        return None
    if not has(t, "মাধ্যম", "media", "medium", "পানিতে", "বাতাসে", "in air", "in water", "in glass", "in steel", "in each"):
        return None
    vels = _qtys(text, "vel")
    freqs = [v for v, s, e in _nums(text) if v >= 20]
    # frequency usually the Hz number; velocities carry m/s units
    f = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:hz|হার্জ|khz)", t)
    if m:
        f = float(m.group(1)) * (1000 if "khz" in t[m.start():m.end()+2] else 1)
    if f and len(vels) >= 2:
        return {"f": f, "v1": vels[0], "v2": vels[1]}
    return None

def _solve_wave_media(p):
    l1, l2 = p["v1"] / p["f"], p["v2"] / p["f"]
    return _res("phy_wave_media",
        f"wavelength in first medium = {_f(l1)} m, in second = {_f(l2)} m (frequency stays {_f(p['f'])} Hz)",
        f"প্রথম মাধ্যমে তরঙ্গদৈর্ঘ্য = {_f(l1)} m, দ্বিতীয় মাধ্যমে = {_f(l2)} m (কম্পাঙ্ক একই {_f(p['f'])} Hz)",
        [(f"λ = v/f; λ₁ = {_f(p['v1'])} ÷ {_f(p['f'])} = {_f(l1)} m", f"λ = v/f; λ₁ = {_f(p['v1'])} ÷ {_f(p['f'])} = {_f(l1)} m"),
         (f"λ₂ = {_f(p['v2'])} ÷ {_f(p['f'])} = {_f(l2)} m — মাধ্যম বদলালে বেগ ও তরঙ্গদৈর্ঘ্য বদলায়, কম্পাঙ্ক নয়",
          f"λ₂ = {_f(p['v2'])} ÷ {_f(p['f'])} = {_f(l2)} m — medium changes speed and wavelength, not frequency")],
        "কম্পাঙ্ক উৎসের, বেগ মাধ্যমের।", "Frequency belongs to the source, speed to the medium.", l2)

register(Solver("phy_wave_media", 7, "দুই মাধ্যমে তরঙ্গদৈর্ঘ্য", "Wavelength in two media at fixed frequency",
    {"f": "Hz", "v1": "m/s", "v2": "m/s"}, _rec_wave_media, _solve_wave_media,
    ["টিউনিং ফর্কের কম্পাঙ্ক 1000 Hz, বাতাসে শব্দের বেগ 340 m/s ও পানিতে 1480 m/s হলে তরঙ্গদৈর্ঘ্য দুই মাধ্যমে কত?",
     "Frequency 500 Hz, speed in air 340 m/s and in water 1500 m/s. Wavelength in both media koto?"], PHY))
