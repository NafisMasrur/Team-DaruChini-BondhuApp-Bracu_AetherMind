"""Shared pieces for physics and chemistry numericals: reading quantities with units, and a small formula engine.

A *topic* is a set of formulas over named variables (each with a dimension and the words that name it in
Bangla, Banglish and English). The engine reads the numbers and units in the problem, gives each one to a
variable, finds what is asked, and chains formulas until the asked variable is known. SymPy does the algebra;
every formula used becomes a step: formula, values put in, result with its unit.
"""
import math
import re
from dataclasses import dataclass, field

import sympy as sp

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, bn, register

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")

# unit token -> (dimension, factor to SI). Longest tokens are tried first.
UNITS = {
    # acceleration
    "m/s^2": ("acc", 1), "m/s2": ("acc", 1), "ms^-2": ("acc", 1), "ms-2": ("acc", 1), "m s-2": ("acc", 1), "মি/সে^2": ("acc", 1), "মিটার/সেকেন্ড^2": ("acc", 1),
    "cm/s^2": ("acc", 0.01), "মি/সে2": ("acc", 1),
    # velocity
    "km/h": ("vel", 1 / 3.6), "km/hr": ("vel", 1 / 3.6), "kmh-1": ("vel", 1 / 3.6), "km h-1": ("vel", 1 / 3.6), "kilometre per hour": ("vel", 1 / 3.6),
    "কিমি/ঘণ্টা": ("vel", 1 / 3.6), "কিলোমিটার/ঘণ্টা": ("vel", 1 / 3.6), "m/s": ("vel", 1), "ms-1": ("vel", 1), "m s-1": ("vel", 1), "ms^-1": ("vel", 1),
    "metre per second": ("vel", 1), "meter per second": ("vel", 1), "মি/সে": ("vel", 1), "মিটার/সেকেন্ড": ("vel", 1), "cm/s": ("vel", 0.01),
    # density
    "kg/m^3": ("den", 1), "kg/m3": ("den", 1), "kgm-3": ("den", 1), "kg m-3": ("den", 1), "g/cm^3": ("den", 1000), "g/cm3": ("den", 1000), "gcm-3": ("den", 1000),
    "g cm-3": ("den", 1000), "g/cc": ("den", 1000), "কেজি/মি^3": ("den", 1), "কেজি/মি3": ("den", 1), "কেজি/ঘন মিটার": ("den", 1), "গ্রাম/সেমি3": ("den", 1000), "গ্রাম/সেমি^3": ("den", 1000), "গ্রাম/ঘনসেমি": ("den", 1000), "কেজি/ঘনমিটার": ("den", 1), "গ্রাম/ঘন সেমি": ("den", 1000),
    # specific heat / latent heat
    "j/kg/k": ("shc", 1), "jkg-1k-1": ("shc", 1), "j kg-1 k-1": ("shc", 1), "j/kgk": ("shc", 1), "j/(kg k)": ("shc", 1), "j/kg°c": ("shc", 1), "j/kg/°c": ("shc", 1),
    "jkg-1°c-1": ("shc", 1), "j kg-1 °c-1": ("shc", 1), "জুল/কেজি/কেলভিন": ("shc", 1), "জুল/কেজি-কেলভিন": ("shc", 1),
    "j/kg": ("lat", 1), "jkg-1": ("lat", 1), "j kg-1": ("lat", 1), "জুল/কেজি": ("lat", 1),
    "/°c": ("alpha", 1), "°c-1": ("alpha", 1), "k-1": ("alpha", 1), "/k": ("alpha", 1),
    # pressure, energy, power, force
    "n/m^2": ("pres", 1), "n/m2": ("pres", 1), "nm-2": ("pres", 1), "kpa": ("pres", 1000), "pa": ("pres", 1), "প্যাসকেল": ("pres", 1),
    "kwh": ("kwh", 1), "kilowatt-hour": ("kwh", 1), "kilowatt hour": ("kwh", 1), "কিলোওয়াট-ঘণ্টা": ("kwh", 1), "ইউনিট": ("kwh", 1),
    "mj": ("energy", 1e6), "kj": ("energy", 1e3), "joule": ("energy", 1), "j": ("energy", 1), "জুল": ("energy", 1),
    "kw": ("power", 1e3), "hp": ("power", 746), "horsepower": ("power", 746), "watt": ("power", 1), "w": ("power", 1), "ওয়াট": ("power", 1), "ওয়াট": ("power", 1), "কিলোওয়াট": ("power", 1e3),
    "newton": ("force", 1), "kn": ("force", 1e3), "n": ("force", 1), "নিউটন": ("force", 1),
    # area / volume
    "cm^2": ("area", 1e-4), "cm2": ("area", 1e-4), "mm^2": ("area", 1e-6), "mm2": ("area", 1e-6), "m^2": ("area", 1), "m2": ("area", 1), "বর্গমিটার": ("area", 1),
    "বর্গ মিটার": ("area", 1), "বর্গসেমি": ("area", 1e-4), "বর্গ সেমি": ("area", 1e-4), "বর্গ সেন্টিমিটার": ("area", 1e-4),
    "cm^3": ("vol", 1e-6), "cm3": ("vol", 1e-6), "cc": ("vol", 1e-6), "m^3": ("vol", 1), "m3": ("vol", 1), "ml": ("vol", 1e-6), "litre": ("vol", 1e-3), "liter": ("vol", 1e-3),
    "l": ("vol", 1e-3), "লিটার": ("vol", 1e-3), "মিলিলিটার": ("vol", 1e-6), "ঘনমিটার": ("vol", 1), "ঘন মিটার": ("vol", 1), "ঘনসেমি": ("vol", 1e-6), "ঘন সেমি": ("vol", 1e-6),
    "dm3": ("vol", 1e-3), "dm^3": ("vol", 1e-3),
    # temperature
    "°c": ("temp", 1), "℃": ("temp", 1), "degree celsius": ("temp", 1), "ডিগ্রি সেলসিয়াস": ("temp", 1), "ডিগ্রি সেলসিয়াস": ("temp", 1), "°f": ("tempf", 1), "kelvin": ("tempk", 1),
    # electricity
    "kv": ("volt", 1e3), "mv": ("volt", 1e-3), "volt": ("volt", 1), "v": ("volt", 1), "ভোল্ট": ("volt", 1),
    "ma": ("current", 1e-3), "ampere": ("current", 1), "amp": ("current", 1), "a": ("current", 1), "অ্যাম্পিয়ার": ("current", 1), "অ্যাম্পিয়ার": ("current", 1), "এম্পিয়ার": ("current", 1),
    "kω": ("res", 1e3), "kohm": ("res", 1e3), "ω": ("res", 1), "ohm": ("res", 1), "ওহম": ("res", 1), "ওহম": ("res", 1),
    "μc": ("charge", 1e-6), "uc": ("charge", 1e-6), "mc": ("charge", 1e-3), "nc": ("charge", 1e-9), "coulomb": ("charge", 1), "c": ("charge", 1), "কুলম্ব": ("charge", 1),
    "μf": ("cap", 1e-6), "uf": ("cap", 1e-6), "pf": ("cap", 1e-12), "farad": ("cap", 1), "f": ("cap", 1), "ফ্যারাড": ("cap", 1),
    "ωm": ("resistivity", 1), "ohm-m": ("resistivity", 1), "ohm m": ("resistivity", 1), "ওহম-মিটার": ("resistivity", 1),
    "khz": ("freq", 1e3), "hz": ("freq", 1), "হার্জ": ("freq", 1),
    "dioptre": ("powerlens", 1), "diopter": ("powerlens", 1), "d": ("powerlens", 1), "ডায়অপ্টার": ("powerlens", 1), "ডায়অপটার": ("powerlens", 1),
    "turns": ("count", 1), "turn": ("count", 1), "পাক": ("count", 1), "টাকা": ("money", 1), "taka": ("money", 1), "tk": ("money", 1),
    # mass, length, time
    "kg": ("mass", 1), "কেজি": ("mass", 1), "কিলোগ্রাম": ("mass", 1), "mg": ("mass", 1e-6), "gram": ("mass", 1e-3), "g": ("mass", 1e-3), "গ্রাম": ("mass", 1e-3),
    "ton": ("mass", 1000), "টন": ("mass", 1000), "quintal": ("mass", 100),
    "km": ("len", 1e3), "কিমি": ("len", 1e3), "কিলোমিটার": ("len", 1e3), "cm": ("len", 0.01), "সেমি": ("len", 0.01), "সেন্টিমিটার": ("len", 0.01),
    "mm": ("len", 1e-3), "মিমি": ("len", 1e-3), "nm": ("len", 1e-9), "metre": ("len", 1), "meter": ("len", 1), "m": ("len", 1), "মিটার": ("len", 1), "মি": ("len", 1),
    "ft": ("len", 0.3048),
    "hours": ("time", 3600), "hour": ("time", 3600), "hrs": ("time", 3600), "hr": ("time", 3600), "h": ("time", 3600), "ঘণ্টা": ("time", 3600), "ঘন্টা": ("time", 3600),
    "minutes": ("time", 60), "minute": ("time", 60), "mins": ("time", 60), "min": ("time", 60), "মিনিট": ("time", 60),
    "seconds": ("time", 1), "second": ("time", 1), "secs": ("time", 1), "sec": ("time", 1), "s": ("time", 1), "সেকেন্ড": ("time", 1), "সে": ("time", 1),
    "years": ("time", 3.156e7), "year": ("time", 3.156e7), "বছর": ("time", 3.156e7), "days": ("time", 86400), "day": ("time", 86400), "দিন": ("time", 86400),
    "°": ("angle", 1), "degree": ("angle", 1), "ডিগ্রি": ("angle", 1), "%": ("pct", 1),
}
_LENGTH_SCALE = {"km": 1000, "m": 1, "cm": 0.01, "mm": 0.001}
_TIME_SCALE = {"h": 3600, "min": 60, "s": 1}
for length, metres in _LENGTH_SCALE.items():
    for time_unit, seconds in _TIME_SCALE.items():
        UNITS[f"{length}/{time_unit}"] = ("vel", metres / seconds)
        UNITS[f"{length}/{time_unit}2"] = ("acc", metres / seconds**2)
        UNITS[f"{length}/{time_unit}^2"] = ("acc", metres / seconds**2)
_TOKENS = sorted(UNITS, key=len, reverse=True)
_NUM = r"(-?\d+(?:\.\d+)?)(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?(-?\d+)\)?|e(-?\d+))?"
_UNIT_RE = re.compile(r"(?<![A-Za-z\d.])" + _NUM + r"\s*(" + "|".join(re.escape(t) for t in _TOKENS) + r")(?![a-z0-9])", re.I)

SI = {"acc": "m/s²", "vel": "m/s", "den": "kg/m³", "shc": "J/(kg·K)", "lat": "J/kg", "alpha": "/°C", "pres": "Pa", "kwh": "kWh", "energy": "J",
      "power": "W", "force": "N", "area": "m²", "vol": "m³", "temp": "°C", "volt": "V", "current": "A", "res": "Ω", "charge": "C", "cap": "F",
      "resistivity": "Ω·m", "freq": "Hz", "powerlens": "D", "count": "", "money": "Tk", "mass": "kg", "len": "m", "time": "s", "angle": "°",
      "pct": "%", "num": "", "ratio": ""}
SI_BN = {"m/s²": "মি/সে²", "m/s": "মি/সে", "kg/m³": "কেজি/মি³", "J/(kg·K)": "জুল/(কেজি·কেলভিন)", "J/kg": "জুল/কেজি", "Pa": "প্যাসকেল", "J": "জুল",
         "W": "ওয়াট", "N": "নিউটন", "m²": "মি²", "m³": "মি³", "V": "ভোল্ট", "A": "অ্যাম্পিয়ার", "Ω": "ওহম", "C": "কুলম্ব", "F": "ফ্যারাড",
         "Hz": "হার্জ", "D": "ডায়অপ্টার", "kg": "কেজি", "m": "মিটার", "s": "সেকেন্ড", "Tk": "টাকা", "kWh": "কিলোওয়াট-ঘণ্টা", "Ω·m": "ওহম-মিটার"}


@dataclass
class Qty:
    value: float     # in SI
    dim: str
    pos: int
    raw: str
    combined: bool = False


def _rate_unit(match: re.Match) -> str:
    length, duration = match.groups()
    length = length.lower().replace("kilometre", "km").replace("kilometer", "km")
    if length.startswith("km"):
        length = "km"
    elif length.startswith("met"):
        length = "m"
    return length + "/" + {"s": "s", "m": "min", "h": "h"}[duration[0].lower()]


def normalize(text: str) -> str:
    t = to_ascii_digits(text).translate(SUP)
    for a, b in (("−", "-"), ("–", "-"), ("⋅", "."), ("·", "."), ("Ω", "ω"), ("µ", "μ"), ("ｍ", "m")):
        t = t.replace(a, b)
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    t = re.sub(r"(m|s|cm|kg)\s*\^?\s*-\s*(\d)", r"\1-\2", t)
    # Canonicalize compound units before the tokenizer can accept just "km".
    t = re.sub(r"(?<![a-z])km?ph\b", "km/h", t, flags=re.I)
    t = re.sub(r"(?<![a-z])(km|cm|mm|m|(?:kilo)?met(?:er|re)s?)\s*(?:/\s*|per\s+)"
               r"(hours?|hrs?|h|minutes?|mins?|seconds?|secs?|s)(?![a-z])", _rate_unit, t, flags=re.I)
    t = re.sub(r"(?<![a-z])(km|cm|mm|m)\s*\.?\s*(h|min|s)\s*\^?\s*-\s*1\b", _rate_unit, t, flags=re.I)
    t = re.sub(r"(?:কি\.?\s*মি\.?|কিলোমিটার)\s*/\s*(?:ঘন্টা|ঘণ্টা)", "কিমি/ঘণ্টা", t)
    t = re.sub(r"\bhalf (?:a |an )?(minute|hour|second)\b", r"0.5 \1", t, flags=re.I)
    return t


def quantities(text: str) -> list[Qty]:
    t = normalize(text)
    out = []
    last_time_scale = 0
    for m in _UNIT_RE.finditer(t):
        v = float(m.group(1))
        if m.group(2):
            v *= 10 ** int(m.group(2))
        elif m.group(3):
            v *= 10 ** int(m.group(3))
        tok = m.group(4).lower()
        dim, f = UNITS.get(tok) or UNITS.get(m.group(4))
        if dim == "len" and re.match(r"\s*(?:/\s*[a-z]|per\s+[a-z])", t[m.end():], re.I):
            continue  # Never treat an unrecognized compound unit as a distance.
        if dim == "tempf":
            v, dim = (v - 32) * 5 / 9, "temp"
        elif dim == "tempk":
            v, dim = v - 273, "temp"
        else:
            v *= f
        # Combine adjacent descending time units, never separate stages of motion.
        if dim == "time" and out and out[-1].dim == "time":
            prev = out[-1]
            gap = t[prev.pos + len(prev.raw):m.start()]
            if not gap.strip() and last_time_scale > f:
                prev.value += v
                prev.raw = t[prev.pos:m.end()]
                prev.combined = True
                last_time_scale = f
                continue
        if dim == "time":
            last_time_scale = f
        out.append(Qty(v, dim, m.start(), m.group(0)))
    return out


def plain_numbers(text: str, skip: list[Qty]) -> list[tuple[float, int]]:
    """Numbers with no unit after them."""
    t = normalize(text)
    taken = [(q.pos, q.pos + len(q.raw)) for q in skip]
    out = []
    for m in re.finditer(_NUM, t):
        if any(a <= m.start() < b for a, b in taken):
            continue
        v = float(m.group(1)) * (10 ** int(m.group(2)) if m.group(2) else 10 ** int(m.group(3)) if m.group(3) else 1)
        out.append((v, m.start()))
    return out


def fmt(v: float) -> str:
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1e5 or a < 1e-3:
        e = int(math.floor(math.log10(a)))
        mnt = v / 10 ** e
        return f"{mnt:.3g} × 10^{e}"
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.4g}" if a < 1 else f"{v:.2f}".rstrip("0").rstrip(".")


def unit_bn(u: str) -> str:
    return SI_BN.get(u, u)


def has(text: str, *words) -> bool:
    low = text.lower()
    return any(w.lower() in low for w in words)


# ---------------------------------------------------------------- formula engine

@dataclass
class Var:
    name: str
    dim: str
    words: list[str]
    name_bn: str = ""
    name_en: str = ""
    default: float | None = None   # constants such as g = 9.8


@dataclass
class Formula:
    label: str               # as shown to students, e.g. "v = u + at"
    eq: sp.Eq


@dataclass
class Topic:
    id: str
    chapter: int
    subject: str
    name_bn: str
    name_en: str
    triggers: list[str]
    vars: list[Var]
    formulas: list[Formula]
    examples: list[str] = field(default_factory=list)
    hint_bn: str = ""
    hint_en: str = ""
    presets: list = field(default_factory=list)   # (words, {var: value}) e.g. "from rest" -> u = 0
    needs: int = 1     # minimum number of quantities read
    ask_words: dict = field(default_factory=dict)  # extra words that ask for a variable


ASK = ["find", "calculate", "determine", "what", "how", "কত", "নির্ণয়", "নির্ণয়", "বের কর", "koto", "nirnoy", "?", "হবে"]


def _symbols(topic: Topic):
    return {v.name: sp.Symbol(v.name) for v in topic.vars}


_MCQ_SPLIT = re.compile(r"\s+(?:(?:\([aA]\)|[aA]\.)\s+(?=.*(?:\([bB]\)|[bB]\.))|(?:\(ক\)|ক[.)])\s+(?=.*(?:\(খ\)|খ[.)])))")


def _strip_mcq_options(text: str) -> str:
    m = _MCQ_SPLIT.search(text)
    return text[:m.start()].strip() if m and m.start() >= 20 else text


def assign(topic: Topic, text: str) -> tuple[dict, list[str]]:
    text = _strip_mcq_options(text)
    low = normalize(text).lower()
    qs = quantities(text)
    known: dict[str, float] = {}
    notes: list[str] = []
    for words, preset in topic.presets:
        if any(w in low for w in words):
            for k, v in preset.items():
                known.setdefault(k, v)
    mentions = []
    for v in topic.vars:
        for w in v.words:
            for m in re.finditer(re.escape(w.lower()), low):
                mentions.append((m.start(), m.end(), v.name))
    for q in qs:
        cands = [v for v in topic.vars if v.dim == q.dim and v.name not in known]
        if not cands:
            # "30 days" when time is already given: a counting variable named by that word takes the bare number
            raw = re.match(r"\s*(-?[\d.]+)", q.raw)
            free = [v for v in topic.vars if v.dim in ("num", "count") and v.name not in known]
            if raw and free:
                near = [(min(abs(q.pos - a), abs(q.pos - b)), n) for a, b, n in mentions if n in {v.name for v in free}]
                near = [x for x in near if x[0] < 30]
                if near:
                    known[min(near)[1]] = float(raw.group(1))
            continue
        if len(cands) == 1:
            known[cands[0].name] = q.value
            continue
        names = {c.name for c in cands}
        near = [(min(abs(q.pos - a), abs(q.pos - b)), n) for a, b, n in mentions if n in names]
        near = [x for x in near if x[0] < 45]
        pick = min(near)[1] if near else cands[0].name
        known[pick] = q.value
    # plain numbers (no unit) can only go to counting variables, and only when their word is next to them
    numvars = [v for v in topic.vars if v.dim in ("num", "count") and v.name not in known]
    if numvars:
        for val, pos in plain_numbers(text, qs):
            names = {v.name for v in numvars if v.name not in known}
            near = [(min(abs(pos - a), abs(pos - b)), n) for a, b, n in mentions if n in names]
            near = [x for x in near if x[0] < 30]
            if near:
                known[min(near)[1]] = val
    if topic.id == "phy_motion":
        speeds = [q for q in qs if q.dim == "vel"]
        # Explicit "from ... to ..." or "... থেকে ..." overrides proximity
        # to the word বেগ, which by itself is also a final-speed label.
        if len(speeds) == 2:
            first, last = speeds
            between = low[first.pos:last.pos]
            if "থেকে" in between or re.search(r"\b(?:to|theke)\b", between):
                known.update(u=first.value, v=last.value)
        elif len(speeds) == 1 and not speeds[0].combined:
            # In "from 36 to 72 km/h" the shared unit applies to both
            # readings. Keep offsets in the original question unchanged.
            last = speeds[0]
            shared = re.search(r"(?<![\w./])(-?\d+(?:\.\d+)?)\s+(?:to|থেকে|theke)\s*$",
                               low[:last.pos])
            if shared:
                unit = re.sub(r"^[+-]?\d+(?:\.\d+)?", "", last.raw)
                first = quantities(shared[1] + unit)
                if len(first) == 1 and first[0].dim == "vel":
                    known.update(u=first[0].value, v=last.value)
    return known, notes


def asked(topic: Topic, text: str, known: dict) -> str | None:
    text = _strip_mcq_options(text)
    low = normalize(text).lower()
    marks = [m.start() for a in ASK for m in re.finditer(re.escape(a), low)]
    if not marks:
        marks = [len(low)]
    # the question clause: from the last sentence break before the first ask word
    best = None
    for v in topic.vars:
        if v.name in known:
            continue
        words = v.words + topic.ask_words.get(v.name, [])
        for w in words:
            for m in re.finditer(re.escape(w.lower()), low):
                d = min(abs(m.start() - a) for a in marks)
                # prefer words after the ask word ("find the velocity") and in the last sentence
                last = low.rfind(".", 0, max(marks)) if low.rfind(".", 0, max(marks)) > 0 else 0
                score = d + (0 if m.start() >= last else 200)
                if best is None or score < best[0]:
                    best = (score, v.name)
    return best[1] if best else None


def chain(topic: Topic, known: dict, target: str):
    """Use formulas one at a time (each with exactly one unknown) until the target is known."""
    S = _symbols(topic)
    vals = {k: v for k, v in known.items()}
    for v in topic.vars:
        if v.default is not None and v.name not in vals:
            vals[v.name] = v.default
    used = []
    for _ in range(6):
        if target in vals:
            break
        progress = False
        # prefer a formula that gives the target directly
        order = sorted(topic.formulas, key=lambda f: S[target] not in f.eq.free_symbols)
        for f in order:
            unknown = [s for s in f.eq.free_symbols if str(s) not in vals]
            if len(unknown) != 1:
                continue
            u = unknown[0]
            sols = sp.solve(f.eq.subs({S[k]: v for k, v in vals.items() if k in S}), u)
            sols = [complex(s.evalf()) for s in sols]
            sols = [s.real for s in sols if abs(s.imag) < 1e-9]
            if not sols:
                continue
            pos = [s for s in sols if s > 1e-12]
            angle = any(v.name == str(u) and v.dim == "angle" for v in topic.vars)
            val = (min(pos) if pos else sols[0]) if str(u) in ("t",) or angle else (max(pos) if pos else sols[0]) if len(sols) > 1 else sols[0]
            vals[str(u)] = val
            used.append((f, str(u), val))
            progress = True
            break
        if not progress:
            return None
    if target not in vals:
        return None
    # keep only the steps the target depends on
    need, keep = {target}, []
    for f, u, val in reversed(used):
        if u in need:
            keep.append((f, u, val))
            need |= {str(s) for s in f.eq.free_symbols}
    return vals, list(reversed(keep))


def solve_topic(topic: Topic, text: str, target: str | None = None, known: dict | None = None) -> Result:
    if known is None:
        known, _ = assign(topic, text)
    target = target or asked(topic, text, known)
    V = {v.name: v for v in topic.vars}
    if target is None:
        raise ValueError("could not tell what is asked")
    got = chain(topic, known, target)
    if not got:
        raise ValueError("not enough data")
    vals, used = got
    steps = []
    given = [k for k in known if k in V]
    if topic.id == "phy_motion":
        for q in quantities(text):
            if not any(V[k].dim == q.dim and known[k] == q.value for k in given):
                continue
            if q.dim == "vel" and q.raw.lower().endswith(("km/h", "কিমি/ঘণ্টা", "কিলোমিটার/ঘণ্টা")):
                steps.append(Step(bn(f"বেগ: {q.raw} × ৫/১৮ ≈ {fmt(q.value)} মি/সে"),
                                  f"Speed: {q.raw} × 5/18 ≈ {fmt(q.value)} m/s"))
            elif q.combined:
                steps.append(Step(bn(f"সময়: {q.raw} = {fmt(q.value)} সেকেন্ড"), f"Time: {q.raw} = {fmt(q.value)} s"))
            elif q.dim == "time" and q.raw.lower().endswith(("min", "mins", "minute", "minutes", "মিনিট")):
                steps.append(Step(bn(f"সময়: {q.raw} × ৬০ = {fmt(q.value)} সেকেন্ড"),
                                  f"Time: {q.raw} × 60 = {fmt(q.value)} s"))
    steps.append(Step(bn("দেওয়া আছে: " + ", ".join(f"{V[k].name_bn or k} {k} = {fmt(known[k])} {unit_bn(SI[V[k].dim])}".strip() for k in given)),
                      "Given: " + ", ".join(f"{V[k].name_en or k} {k} = {fmt(known[k])} {SI[V[k].dim]}".strip() for k in given)))
    consts = [v for v in topic.vars if v.default is not None and v.name not in known and any(sp.Symbol(v.name) in f.eq.free_symbols for f, _, _ in used)]
    if consts:
        steps.append(Step(bn("ধ্রুবক: " + ", ".join(f"{c.name} = {fmt(c.default)} {unit_bn(SI[c.dim])}" for c in consts)),
                          "Constant: " + ", ".join(f"{c.name} = {fmt(c.default)} {SI[c.dim]}" for c in consts)))
    steps.append(Step(bn(f"নির্ণেয়: {V[target].name_bn} {target}"), f"To find: {V[target].name_en} {target}"))
    for f, u, val in used:
        S = {str(s): s for s in f.eq.free_symbols}
        sub = f.eq.subs({S[k]: sp.Float(vals[k], 6) for k in S if k != u})
        steps.append(Step(bn(f"সূত্র: {f.label}"), f"Formula: {f.label}"))
        steps.append(Step(bn(f"মান বসিয়ে: {_pretty(sub)}"), f"Put in the values: {_pretty(sub)}"))
        steps.append(Step(bn(f"∴ {u} = {fmt(val)} {unit_bn(SI[V[u].dim])}"), f"∴ {u} = {fmt(val)} {SI[V[u].dim]}"))
    val = vals[target]
    ans_en = f"{V[target].name_en} {target} = {fmt(val)} {SI[V[target].dim]}".strip()
    ans_bn = bn(f"{V[target].name_bn} {target} = {fmt(val)} {unit_bn(SI[V[target].dim])}".strip())
    if topic.id in ("phy_mirror", "phy_lens") and target == "v":
        if val > 0:
            steps.append(Step("v ধনাত্মক, তাই প্রতিবিম্ব বাস্তব ও উল্টো।", "v is positive, so the image is real and inverted."))
        else:
            steps.append(Step("v ঋণাত্মক, তাই প্রতিবিম্ব অবাস্তব ও সোজা।", "v is negative, so the image is virtual and upright."))
        if "u" in vals and vals["u"]:
            mg = abs(val / vals["u"])
            steps.append(Step(bn(f"বিবর্ধন m = |v/u| = {fmt(mg)}" + (" (বড়)" if mg > 1 else " (ছোট)" if mg < 1 else " (সমান)")),
                              f"Magnification m = |v/u| = {fmt(mg)}" + (" (enlarged)" if mg > 1 else " (diminished)" if mg < 1 else " (same size)")))
    elif val < 0 and V[target].dim in ("force", "acc"):
        steps.append(Step("ঋণাত্মক চিহ্ন মানে এটি গতির বিপরীত দিকে কাজ করে (বাধা বা মন্দন)।", "The minus sign means it acts against the motion (a retarding force or deceleration)."))
        if topic.id == "phy_motion" and target == "a" and has(text, "retardation", "deceleration", "মন্দন"):
            ans_en += f"; deceleration magnitude = {fmt(abs(val))} m/s²"
            ans_bn += bn(f", মন্দনের মান = {fmt(abs(val))} মি/সে²")
    # Say it in the unit the question used too (cm, g, minutes ...), when that isn't the SI unit.
    dim = V[target].dim
    used = {re.sub(r"^[-\d.\s×x*^()e]+", "", q.raw).strip().lower() for q in quantities(text) if q.dim == dim}
    if len(used) == 1:
        tok = used.pop()
        conv = UNITS.get(tok)
        if conv and conv[1] not in (1, None) and dim in ("len", "mass", "time", "vol", "energy", "power", "pres", "charge", "cap"):
            alt = val / conv[1]
            ans_en += f" = {fmt(alt)} {tok}"
            ans_bn += bn(f" = {fmt(alt)} {tok}")
            steps.append(Step(bn(f"= {fmt(alt)} {tok}"), f"= {fmt(alt)} {tok}"))
    return Result(topic.id, ans_en, ans_bn, steps, topic.hint_bn, topic.hint_en, val, {"unit": SI[V[target].dim], "subject": topic.subject})


def _pretty(eq) -> str:
    def f(e):
        s = sp.sstr(sp.nsimplify(e, rational=False) if False else e)
        s = re.sub(r"(\d+\.\d*?)0+\b", r"\1", s)
        s = re.sub(r"\.(?=\D|$)", "", s)
        return s.replace("**", "^").replace("*", " × ")
    return f"{f(eq.lhs)} = {f(eq.rhs)}"


TOPICS: dict[str, Topic] = {}


def register_topic(topic: Topic):
    TOPICS[topic.id] = topic
    def rec(text: str):
        if not has(text, *topic.triggers):
            return None
        if topic.id == "phy_speed" and has(text, "accelerat", "retardation", "from rest", "ত্বরণ", "মন্দন", "স্থির অবস্থা"):
            return None
        known, _ = assign(topic, text)
        n = len([k for k in known])
        if n < topic.needs:
            return None
        target = asked(topic, text, known)
        if not target or not chain(topic, known, target):
            return None
        return {"known": known, "target": target, "text": text}

    def sol(p: dict) -> Result:
        if "known" in p:
            text = p.get("text", "")
            known = {k: float(v) for k, v in p["known"].items()}
            result = solve_topic(topic, text, p["target"], known)
            if topic.id == "phy_motion":
                _motion_pats = [
                    ("v", r"(?:final\s+velocity|শেষ\s*বেগ|বেগ|velocity)"),
                    ("s", r"(?:distance|দূরত্ব|displacement|সরণ)"),
                    ("a", r"(?:acceleration|ত্বরণ|retardation|মন্দন)"),
                    ("t", r"(?:time|সময়)"),
                ]
                for v1, p1 in _motion_pats:
                    for v2, p2 in _motion_pats:
                        if v1 == v2 or p["target"] not in (v1, v2):
                            continue
                        if re.search(rf"{p1}\s+(?:and|ও|এবং)\s+(?:the\s+)?{p2}", text, re.I):
                            other = v2 if p["target"] == v1 else v1
                            if other not in known and chain(topic, known, other):
                                second = solve_topic(topic, text, other, known)
                                result.steps.extend(step for step in second.steps if step not in result.steps)
                                result.answer_en += ", " + second.answer_en
                                result.answer_bn += ", " + second.answer_bn
                                return result
            return result
        raise ValueError("bad params")

    params = {"known": {v.name: f"{v.name_en} in {SI[v.dim]}" for v in topic.vars}, "target": "the variable name asked for"}
    register(Solver(topic.id, topic.chapter, topic.name_bn, topic.name_en, params, rec, sol, topic.examples, topic.subject))
    return topic
