""""তোমার প্রশ্নটি আমি এভাবে বুঝেছি": what Bondhu understood from a question read off a photo, before solving it.

Pure Python, no AI. It reuses the solvers' own reading: the recognizer picks the problem type, and for physics and
chemistry formula topics the topic engine (solvers/science.py) gives each number with a unit to a named quantity,
finds what is asked and which formulas lead to it. This module only lays that out for the student to check:

    subject, chapter, topic        from the matched solver (or detect_subject when nothing matched)
    given                          each value as written in the text (with its place, so the app can edit it)
    find                           what is to be found
    formula                        the formulas the topic engine would use
    confidence                     per field: "high" or "low", with a short reason for low ones

A value is low confidence when the OCR readings of the photo did not agree on it, when it looks garbled
(a digit glued to O, l, I or S), when it has no unit, or when no quantity of the question took it.
Nothing here changes how a question is solved: the student's (possibly edited) text still goes to POST /ask.
"""
import re

from . import solvers
from .solvers import science
from .textutil import to_ascii_digits

SUBJECTS = {"math": ("গণিত", "Math"), "physics": ("পদার্থবিজ্ঞান", "Physics"), "chemistry": ("রসায়ন", "Chemistry"),
            "biology": ("জীববিজ্ঞান", "Biology")}

# a name for a value no topic variable took, by its dimension
DIM_NAMES = {"acc": ("ত্বরণ", "acceleration"), "vel": ("বেগ", "velocity"), "den": ("ঘনত্ব", "density"),
             "shc": ("আপেক্ষিক তাপ", "specific heat"), "lat": ("সুপ্ত তাপ", "latent heat"), "pres": ("চাপ", "pressure"),
             "energy": ("শক্তি", "energy"), "power": ("ক্ষমতা", "power"), "force": ("বল", "force"), "area": ("ক্ষেত্রফল", "area"),
             "vol": ("আয়তন", "volume"), "temp": ("তাপমাত্রা", "temperature"), "volt": ("বিভব পার্থক্য", "voltage"),
             "current": ("তড়িৎ প্রবাহ", "current"), "res": ("রোধ", "resistance"), "charge": ("আধান", "charge"),
             "cap": ("ধারকত্ব", "capacitance"), "freq": ("কম্পাঙ্ক", "frequency"), "mass": ("ভর", "mass"), "len": ("দূরত্ব", "length"),
             "time": ("সময়", "time"), "angle": ("কোণ", "angle"), "pct": ("শতকরা", "percent"), "kwh": ("বিদ্যুৎ শক্তি", "electrical energy"),
             "money": ("টাকা", "money"), "count": ("সংখ্যা", "count"), "num": ("সংখ্যা", "number"), "mol": ("মোল সংখ্যা", "moles"),
             "n": ("অণুর সংখ্যা", "number of molecules")}

# units as a student reads them, for the token the unit reader matched
PRETTY = {"m/s^2": "m/s²", "m/s2": "m/s²", "ms^-2": "m/s²", "ms-2": "m/s²", "m s-2": "m/s²", "cm/s^2": "cm/s²", "মি/সে^2": "মি/সে²",
          "মি/সে2": "মি/সে²", "মিটার/সেকেন্ড^2": "মিটার/সেকেন্ড²", "ms-1": "m/s", "m s-1": "m/s", "ms^-1": "m/s", "kmh-1": "km/h",
          "km h-1": "km/h", "kg/m^3": "kg/m³", "kg/m3": "kg/m³", "g/cm^3": "g/cm³", "g/cm3": "g/cm³", "m^2": "m²", "m2": "m²",
          "cm^2": "cm²", "cm2": "cm²", "m^3": "m³", "m3": "m³", "cm^3": "cm³", "cm3": "cm³", "ω": "Ω", "kω": "kΩ", "ωm": "Ω·m",
          "n/m^2": "N/m²", "n/m2": "N/m²", "n": "N", "kn": "kN", "j": "J", "kj": "kJ", "mj": "MJ", "w": "W", "kw": "kW", "v": "V",
          "kv": "kV", "a": "A", "ma": "mA", "c": "C", "hz": "Hz", "khz": "kHz", "pa": "Pa", "kpa": "kPa", "kwh": "kWh", "°c": "°C",
          "l": "L", "ml": "mL"}

# chem_mole: what is asked, and the formula that gets it
CHEM_WANT = {"mol": ("মোল সংখ্যা", "number of moles", "mol", "n = m ÷ M"), "mass": ("ভর", "mass", "g", "m = n × M"),
             "n": ("অণুর সংখ্যা", "number of molecules", "", "N = n × Nₐ"), "atoms": ("পরমাণুর সংখ্যা", "number of atoms", "", "N = n × Nₐ × পরমাণু/অণু"),
             "vol": ("আয়তন (প্রমাণ অবস্থায়)", "volume at STP", "L", "V = n × 22.4 L")}
CHEM_GIVEN = {"mass": ("ভর", "mass", "g"), "mol": ("মোল সংখ্যা", "moles", "mol"), "n": ("অণুর সংখ্যা", "number of molecules", ""),
              "vol": ("আয়তন", "volume", "L")}

NO_UNIT_OK = {"num", "count", "ratio", "pct", "angle"}
GARBLED_NUM = re.compile(r"[OoIlS|]\d|\d[OoIl|](?![a-zA-Z])|\d\.\.|\.\d+\.\d")
ASK_WORDS = ("নির্ণয়", "নির্ণয়", "কত", "বের কর", "find", "calculate", "determine", "what", "how", "?", "হবে", "koto")


def _flat(text: str) -> str:
    """Same length as text, so a place found here is the same place in the student's text: Bangla digits to
    ASCII, superscripts to plain, and the one-character swaps the unit reader makes."""
    t = to_ascii_digits(text).translate(science.SUP)
    for a, b in (("−", "-"), ("–", "-"), ("⋅", "."), ("·", "."), ("Ω", "ω"), ("µ", "μ"), ("ｍ", "m")):
        t = t.replace(a, b)
    return t


def _pretty(tok: str) -> str:
    low = tok.lower()
    return PRETTY.get(low, PRETTY.get(tok, tok.replace("^2", "²").replace("^3", "³")))


def _found(text: str) -> list[dict]:
    """Every number with a unit in the text, with where its number sits (for editing in place)."""
    flat = _flat(text)
    out = []
    for m in science._UNIT_RE.finditer(flat):
        v = float(m.group(1))
        if m.group(2):
            v *= 10 ** int(m.group(2))
        elif m.group(3):
            v *= 10 ** int(m.group(3))
        tok = m.group(4)
        dim, f = science.UNITS.get(tok.lower()) or science.UNITS.get(tok)
        si = (v - 32) * 5 / 9 if dim == "tempf" else v - 273 if dim == "tempk" else v * f
        dim = "temp" if dim in ("tempf", "tempk") else dim
        num_end = m.start(4)  # the number, with "× 10^3" if it has one, runs up to the unit
        while num_end > m.start(1) and flat[num_end - 1].isspace():
            num_end -= 1
        out.append({"si": si, "dim": dim, "value": text[m.start(1):num_end], "unit": _pretty(tok),
                    "start": m.start(1), "end": num_end, "raw": text[m.start():m.end()]})
    return out


def _plain(text: str, taken: list[dict]) -> list[dict]:
    """Numbers with no unit after them."""
    flat = _flat(text)
    spans = [(q["start"], q["end"] + len(q["raw"])) for q in taken]
    out = []
    for m in re.finditer(r"(?<![A-Za-z\d.])-?\d+(?:\.\d+)?", flat):
        if any(a <= m.start() < b for a, b in spans):
            continue
        out.append({"si": float(m.group()), "dim": "num", "value": text[m.start():m.end()], "unit": "",
                    "start": m.start(), "end": m.end(), "raw": text[m.start():m.end()]})
    return out


def _agree(value: str, readings: list[str] | None) -> bool | None:
    """Did the photo's readings agree on this number? None when there is nothing to compare."""
    rs = [to_ascii_digits(r) for r in (readings or []) if r]
    if len(rs) < 2:
        return None
    v = re.escape(to_ascii_digits(value))
    have = sum(1 for r in rs if re.search(rf"(?<![\d.]){v}(?![\d])", r))
    return have >= max(2, round(len(rs) * 0.6))


def _conf(item: dict, text: str, sure: bool, readings: list[str] | None) -> tuple[str, str | None]:
    around = _flat(text)[max(0, item["start"] - 1):item["end"] + 1]
    if GARBLED_NUM.search(around):
        return "low", "garbled"
    agree = _agree(item["value"], readings)
    if agree is False or (agree is None and not sure):
        return "low", "ocr_disagree"
    if not item["unit"] and item.get("dim") not in NO_UNIT_OK:
        return "low", "no_unit"
    return "high", None


def _given(sym, name_bn, name_en, item, text, sure, readings, unit=None, editable=True):
    conf, why = _conf(item, text, sure, readings) if item.get("start") is not None else ("high", None)
    return {"symbol": sym, "name_bn": name_bn, "name_en": name_en, "value": item["value"], "unit": item["unit"] if unit is None else unit,
            "start": item.get("start"), "end": item.get("end"), "editable": editable, "confidence": conf, "why": why}


def _topic_given(topic, params: dict, text: str, sure: bool, readings) -> tuple[list[dict], list[dict]]:
    """The topic engine's values, each matched back to where it is written; then numbers it did not use."""
    known = params.get("known") or {}
    V = {v.name: v for v in topic.vars}
    found = _found(text)
    plain = _plain(text, found)
    low = _flat(text).lower()
    used: set[int] = set()
    given = []
    preset_vars = {}
    for words, preset in topic.presets:
        w = next((w for w in words if w.lower() in low), None)
        if w:
            for k, v in preset.items():
                preset_vars.setdefault(k, (w, v))
    for name, si in known.items():
        var = V.get(name)
        if var is None:
            continue
        pool = found + plain
        hit = next((i for i, q in enumerate(pool) if i not in used and (q["dim"] == var.dim or q["dim"] == "num")
                    and abs(q["si"] - si) <= 1e-9 * max(1.0, abs(si))), None)
        if hit is None and name in preset_vars:
            w, v = preset_vars[name]
            pos = low.find(w.lower())
            phrase = text[pos:pos + len(w)] if pos >= 0 else w
            given.append({"symbol": name, "name_bn": var.name_bn, "name_en": var.name_en, "value": science.fmt(v),
                          "unit": science.SI.get(var.dim, ""), "start": None, "end": None, "editable": False,
                          "confidence": "high", "why": None, "from_words": phrase})
            continue
        if hit is None:  # read some other way (a word next to it); show the value without a place to edit
            given.append({"symbol": name, "name_bn": var.name_bn, "name_en": var.name_en, "value": science.fmt(si),
                          "unit": science.SI.get(var.dim, ""), "start": None, "end": None, "editable": False,
                          "confidence": "high", "why": None})
            continue
        used.add(hit)
        given.append(_given(name, var.name_bn, var.name_en, pool[hit], text, sure, readings))
    extra = [q for i, q in enumerate(found) if i not in used]
    return given, extra


def _unused(extra: list[dict], text: str, sure: bool, readings) -> list[dict]:
    out = []
    for q in extra:
        bn_, en_ = DIM_NAMES.get(q["dim"], ("মান", "value"))
        g = _given(None, bn_, en_, q, text, sure, readings)
        g.update(confidence="low", why=g["why"] or "not_used")
        out.append(g)
    return out


def _asks(text: str) -> bool:
    low = text.lower()
    return any(w in low for w in ASK_WORDS)


def understand(text: str, sure: bool = True, readings: list[str] | None = None) -> dict:
    """What the question says, laid out for the student to check. Always returns a dict; "structured" is False
    when nothing could be laid out (a theory question), and the app then shows the plain text box instead."""
    text = (text or "").strip()
    from .routers.ask import detect_subject  # here, not at the top: the router imports this module
    out = {"structured": False, "text": text, "subject": None, "subject_bn": None, "subject_en": None, "chapter": None,
           "topic": None, "given": [], "find": None, "formula": None, "expression": None,
           "confidence": {"subject": "low", "topic": "low", "find": "low", "overall": "low"}}
    if not text:
        return out
    try:
        hit = solvers.recognize(text)
    except Exception:
        hit = None
    subj = detect_subject(text)
    if hit is None:
        if subj:
            out.update(subject=subj, subject_bn=SUBJECTS[subj][0], subject_en=SUBJECTS[subj][1])
        return out
    type_id, params = hit
    sv = solvers.REGISTRY[type_id]
    subj = sv.subject
    out.update(structured=True, subject=subj, subject_bn=SUBJECTS[subj][0], subject_en=SUBJECTS[subj][1],
               chapter={"no": sv.chapter, "bn": solvers.chapter_name(subj, sv.chapter, "bn"),
                        "en": solvers.chapter_name(subj, sv.chapter, "en") if subj != "math" else None},
               topic={"id": type_id, "bn": sv.name_bn, "en": sv.name_en})
    conf = {"subject": "high", "topic": "high", "find": "high"}
    topic = science.TOPICS.get(type_id)
    if topic is not None and "known" in params:
        given, extra = _topic_given(topic, params, text, sure, readings)
        out["given"] = given + _unused(extra, text, sure, readings)
        target = params.get("target")
        var = next((v for v in topic.vars if v.name == target), None)
        if var:
            out["find"] = {"symbol": target, "name_bn": var.name_bn, "name_en": var.name_en, "unit": science.SI.get(var.dim, "")}
        try:
            got = science.chain(topic, {k: float(v) for k, v in params["known"].items()}, target)
            if got:
                out["formula"] = "; ".join(f.label for f, _, _ in got[1])
        except Exception:
            pass
        if not out["formula"] and topic.formulas:
            out["formula"] = topic.formulas[0].label
    elif type_id == "chem_mole":
        found = _found(text)
        given = []
        if params.get("formula"):
            f = params["formula"]
            pos = _flat(text).find(f)
            # a formula the readings did not agree on (small subscripts are often lost: H₂SO₄ -> "HOSOH")
            agree = _agree(f, readings) if pos >= 0 else None
            low = agree is False or (agree is None and not sure)
            given.append({"symbol": None, "name_bn": "পদার্থ", "name_en": "substance", "value": f, "unit": "",
                          "start": pos if pos >= 0 else None, "end": pos + len(f) if pos >= 0 else None, "editable": pos >= 0,
                          "confidence": "low" if low else "high", "why": "ocr_disagree" if low else None})
        am = params.get("given") or {}
        for key, (bn_, en_, unit) in CHEM_GIVEN.items():
            if key not in am:
                continue
            q = next((q for q in found if (key == "mass" and q["dim"] == "mass") or (key == "vol" and q["dim"] == "vol")), None)
            if q is None:
                m = re.search(rf"(?<![\d.])({re.escape(science.fmt(am[key]))})(?![\d])", _flat(text))
                q = {"value": text[m.start(1):m.end(1)], "unit": unit, "start": m.start(1), "end": m.end(1), "dim": "num"} if m else \
                    {"value": science.fmt(am[key]), "unit": unit, "start": None, "end": None}
            g = _given(None, bn_, en_, q, text, sure, readings, unit=q["unit"] or unit, editable=q.get("start") is not None)
            if g["why"] == "no_unit" and key in ("n", "mol"):
                g.update(confidence="high", why=None)
            given.append(g)
        out["given"] = given
        want = CHEM_WANT.get(params.get("want"))
        if want:
            out["find"] = {"symbol": None, "name_bn": want[0], "name_en": want[1], "unit": want[2]}
            out["formula"] = want[3]
    else:
        # math and the other types: the expression the solver works on, plus any numbers with units
        expr = next((v for k, v in params.items() if isinstance(v, str) and k != "text" and re.search(r"[0-9a-z]", v)), None)
        out["expression"] = expr
        if subj != "math":
            out["given"] = _unused(_found(text), text, sure, readings)
            for g in out["given"]:
                if g["why"] == "not_used":
                    g.update(confidence="high", why=None)
        out["find"] = {"symbol": None, "name_bn": sv.name_bn, "name_en": sv.name_en, "unit": ""}
        conf["find"] = "high" if _asks(text) or subj == "math" else "low"
    if out["find"] is None:
        conf["find"] = "low"
    lows = [g for g in out["given"] if g["confidence"] == "low"]
    conf["overall"] = "low" if lows or conf["find"] == "low" or not sure else "high"
    out["confidence"] = conf
    return out


# ---- "মান বদলে দেখো": the given values of a solved answer, for the student to change in place ----------------
# Math solvers (heights, areas, equations) give no named quantities, so their numbers are taken straight from the
# text, each with its place. Physics and chemistry use the reading above. The app puts an edited number back in
# its place and POST /ask/recompute solves the new text with the same solver (no AI).
DIM_LIMITS = {"angle": (0, 360), "time": (0, 1e7), "mass": (0, 1e9), "len": (0, 1e9), "area": (0, 1e12), "vol": (0, 1e12),
              "res": (0, 1e12), "den": (0, 1e7)}
MAX_EDITABLE = 6


def editable(text: str) -> list[dict]:
    """The numbers a student may change in this question, each with its place in the text. [] when there are none
    (a theory question, or a math expression with no plain numbers worth changing one by one)."""
    text = (text or "").strip()
    if not text:
        return []
    try:
        u = understand(text)
    except Exception:
        return []
    if not u["structured"]:
        return []
    out = []
    for g in u["given"]:
        if not g.get("editable") or g.get("start") is None or g["symbol"] is None and g["why"] == "not_used":
            continue
        if not re.fullmatch(r"[\d০-৯.,]+(?:\s*[×x]\s*10\^?-?[\d০-৯]+)?", g["value"].strip()):
            continue  # a formula like H2O stays as it is
        out.append({"symbol": g["symbol"], "name_bn": g["name_bn"], "name_en": g["name_en"], "value": g["value"],
                    "unit": g["unit"], "start": g["start"], "end": g["end"], "min": 0, "max": None})
    if not out and u["subject"] == "math":
        found = _found(text)
        flat = _flat(text)
        for q in sorted(found + _plain(text, found), key=lambda q: q["start"]):
            if q["start"] and flat[:q["start"]].rstrip().endswith(("^", "**")):
                continue  # a power (x^2) is part of the problem's shape, not a given value
            bn_, en_ = DIM_NAMES.get(q["dim"], ("মান", "value"))
            lo, hi = DIM_LIMITS.get(q["dim"], (None, None))
            if q["dim"] == "angle":
                hi = 90 if u["topic"] and u["topic"]["id"] == "height_distance" else 360
            out.append({"symbol": None, "name_bn": bn_ if q["dim"] != "num" else "মান", "name_en": en_ if q["dim"] != "num" else "value",
                        "value": q["value"], "unit": "°" if q["dim"] == "angle" else q["unit"], "start": q["start"], "end": q["end"],
                        "min": lo, "max": hi})
    for g in out:
        if g["unit"].lower() in ("ohm", "ohms", "ওহম"):
            g["unit"] = "Ω"
        if g["min"] == 0 and g["symbol"] is not None:
            g["min"] = None if g["symbol"] in ("u", "v", "a", "q", "s") else 0
    return out[:MAX_EDITABLE]
