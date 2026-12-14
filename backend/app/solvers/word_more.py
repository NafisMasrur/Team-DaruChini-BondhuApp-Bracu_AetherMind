"""Common SSC word problems solved without the AI: boat and stream, work and time (including pipes and
'men × days'), simple and compound interest, and mixtures (mixing two kinds at different prices).
Each recognizer reads only what it is sure of; anything else falls through to the other types."""
import re
from fractions import Fraction

import sympy as sp

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, bn, has, register


def _f(v) -> str:
    v = float(v)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _frac(v) -> str:
    fr = Fraction(v).limit_denominator(1000)
    if fr.denominator == 1:
        return str(fr.numerator)
    whole = fr.numerator // fr.denominator
    if whole and fr.denominator <= 12:
        return f"{whole} {fr.numerator - whole * fr.denominator}/{fr.denominator} (≈ {_f(float(fr))})"
    return f"{fr.numerator}/{fr.denominator} (≈ {_f(float(fr))})"


def _t(text: str) -> str:
    t = to_ascii_digits(text).lower()
    return t.replace("−", "-").replace("৳", " tk ")


def _nearest(pos: int, t: str, words, window: int = 45):
    best = None
    for w in words:
        for m in re.finditer(re.escape(w), t):
            d = min(abs(pos - m.start()), abs(pos - m.end()))
            if d <= window and (best is None or d < best):
                best = d
    return best


# ================================================================ boat and stream

SPEED = r"(\d+(?:\.\d+)?)\s*(?:km/h|km/hr|kmph|km per hour|kilomet(?:re|er)s? per hour|কিমি/ঘণ্টা|কিমি/ঘন্টা|কি\.মি\./ঘণ্টা|কিলোমিটার/ঘণ্টা|কিমি প্রতি ঘণ্টা|কিলোমিটার প্রতি ঘণ্টায়?|মাইল/ঘণ্টা|miles? per hour|mph|m/s)"
SPEED_BN = r"(?:ঘণ্টায়|ঘন্টায়|ঘণ্টায়|ঘন্টায়|প্রতি ঘণ্টায়|per hour)\s*(\d+(?:\.\d+)?)\s*(?:কিমি|কিলোমিটার|km|মাইল|miles?)"
DIST = r"(\d+(?:\.\d+)?)\s*(?:km|kilomet(?:re|er)s?|কিমি|কিলোমিটার|miles?|মাইল)(?!\s*/|\s*per|\s*প্রতি|/)"
HOURS = r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|ঘণ্টা|ঘন্টা)(?!\s*/)"
STILL = ["still water", "স্থির পানি", "স্থির জল", "নিশ্চল", "স্রোতহীন", "শান্ত পানি", "boat's speed", "speed of the boat", "নৌকার বেগ", "নৌকার গতি", "rowing speed"]
STREAM = ["stream", "current", "স্রোতের বেগ", "স্রোতের গতি", "স্রোত", "river flows", "নদীর বেগ"]
DOWN = ["downstream", "down stream", "with the stream", "with the current", "স্রোতের অনুকূলে", "স্রোতের অনুকূল", "ভাটিতে", "ভাটির"]
UP = ["upstream", "up stream", "against the stream", "against the current", "স্রোতের প্রতিকূলে", "স্রোতের প্রতিকূল", "উজানে", "উজানের"]


def _classify(pos, t, groups):
    best = None
    for name, words in groups:
        d = _nearest(pos, t, words, 50)
        if d is not None and (best is None or d < best[0]):
            best = (d, name)
    return best[1] if best else None


def _rec_boat(text: str):
    t = _t(text)
    if not (has(t, *STREAM) and has(t, *(DOWN + UP + STILL))):
        return None
    if not has(t, "boat", "নৌকা", "row", "দাঁড়", "স্টিমার", "steamer", "launch", "লঞ্চ", "swim", "সাঁতার", "man", "মাঝি"):
        return None
    groups = [("down", DOWN), ("up", UP), ("still", STILL), ("stream", STREAM)]
    speeds = {}
    taken = []
    for m in list(re.finditer(SPEED, t)) + list(re.finditer(SPEED_BN, t)):
        k = _classify(m.start(), t, groups)
        taken.append((m.start(), m.end()))
        if k and k not in speeds:
            speeds[k] = float(m.group(1))
    dists = [(float(m.group(1)), m.start()) for m in re.finditer(DIST, t) if not any(a <= m.start() < b for a, b in taken)]
    hours = [(float(m.group(1)), m.start()) for m in re.finditer(HOURS, t)]
    trips = {}
    for v, pos in dists:
        k = _classify(pos, t, [("down", DOWN), ("up", UP)])
        if k and k not in trips:
            trips[k] = {"d": v, "pos": pos}
    for v, pos in hours:
        cands = sorted((abs(pos - tr["pos"]), k) for k, tr in trips.items() if "h" not in tr)
        if cands:
            trips[cands[0][1]]["h"] = v
    return_trip = has(t, "come back", "return", "back to", "ফিরে", "যাতায়াত", "and back", "go and come")
    if return_trip and len(dists) == 1:
        trips = {"both": {"d": dists[0][0]}}
    trips = {k: {kk: vv for kk, vv in tr.items() if kk != "pos"} for k, tr in trips.items()}
    if ("still" in speeds and "stream" in speeds) or ("down" in speeds and "up" in speeds) or \
       ("down" in trips and "up" in trips and "h" in trips["down"] and "h" in trips["up"]) or \
       ({"still", "stream"} & set(speeds) and ({"down", "up"} & set(speeds) or any("h" in tr for tr in trips.values()))):
        return {"speeds": speeds, "trips": trips, "return": return_trip}
    return None


def _solve_boat(p: dict) -> Result:
    sp_ = dict(p["speeds"])
    trips = p.get("trips") or {}
    b, s = sp.symbols("b s", positive=True)
    steps = [Step("ধরি স্থির পানিতে নৌকার বেগ b, স্রোতের বেগ s। স্রোতের অনুকূলে বেগ = b + s, প্রতিকূলে বেগ = b − s।",
                  "Let the boat's speed in still water be b and the stream's speed s. Downstream speed = b + s, upstream speed = b − s.")]
    eqs = []
    if "still" in sp_:
        eqs.append(sp.Eq(b, sp_["still"]))
    if "stream" in sp_:
        eqs.append(sp.Eq(s, sp_["stream"]))
    if "down" in sp_:
        eqs.append(sp.Eq(b + s, sp_["down"]))
    if "up" in sp_:
        eqs.append(sp.Eq(b - s, sp_["up"]))
    for k, tr in trips.items():
        if k in ("down", "up") and "h" in tr and k not in sp_:
            v = tr["d"] / tr["h"]
            steps.append(Step(bn(f"{'অনুকূলে' if k == 'down' else 'প্রতিকূলে'} বেগ = {_f(tr['d'])} ÷ {_f(tr['h'])} = {_f(v)} কিমি/ঘণ্টা"),
                              f"{'Downstream' if k == 'down' else 'Upstream'} speed = {_f(tr['d'])} ÷ {_f(tr['h'])} = {_f(v)} km/h"))
            eqs.append(sp.Eq(b + s if k == "down" else b - s, v))
    sol = sp.solve(eqs, [b, s], dict=True)
    if not sol or b not in sol[0] or s not in sol[0]:
        raise ValueError("not enough data")
    B, Sv = sol[0][b], sol[0][s]
    if B <= Sv or Sv < 0:
        raise ValueError("the boat could not go upstream")
    down, up = B + Sv, B - Sv
    if "still" not in sp_ or "stream" not in sp_:
        steps.append(Step(bn(f"b + s = {_f(down)} এবং b − s = {_f(up)}; যোগ করে 2b = {_f(down + up)} → b = {_f(B)}; বিয়োগ করে 2s = {_f(down - up)} → s = {_f(Sv)}"),
                          f"b + s = {_f(down)} and b − s = {_f(up)}; adding, 2b = {_f(down + up)} → b = {_f(B)}; subtracting, 2s = {_f(down - up)} → s = {_f(Sv)}"))
    else:
        steps.append(Step(bn(f"অনুকূলে বেগ = {_f(B)} + {_f(Sv)} = {_f(down)}, প্রতিকূলে বেগ = {_f(B)} − {_f(Sv)} = {_f(up)} কিমি/ঘণ্টা"),
                          f"Downstream speed = {_f(B)} + {_f(Sv)} = {_f(down)}, upstream speed = {_f(B)} − {_f(Sv)} = {_f(up)} km/h"))
    en = f"Speed in still water = {_f(B)} km/h, speed of the stream = {_f(Sv)} km/h"
    bn_ = f"স্থির পানিতে নৌকার বেগ = {_f(B)} কিমি/ঘণ্টা, স্রোতের বেগ = {_f(Sv)} কিমি/ঘণ্টা"
    value = (float(B), float(Sv))
    timed = [(k, tr) for k, tr in trips.items() if "h" not in tr]
    if timed:
        total = 0.0
        parts_en, parts_bn = [], []
        for k, tr in timed:
            legs = ["down", "up"] if k == "both" else [k]
            for leg in legs:
                v = down if leg == "down" else up
                h = tr["d"] / float(v)
                total += h
                steps.append(Step(bn(f"{'অনুকূলে' if leg == 'down' else 'প্রতিকূলে'} {_f(tr['d'])} কিমি যেতে সময় = {_f(tr['d'])} ÷ {_f(v)} = {_frac(h)} ঘণ্টা"),
                                  f"Time {'downstream' if leg == 'down' else 'upstream'} for {_f(tr['d'])} km = {_f(tr['d'])} ÷ {_f(v)} = {_frac(h)} h"))
                parts_en.append(f"{'downstream' if leg == 'down' else 'upstream'} {_frac(h)} h")
                parts_bn.append(f"{'অনুকূলে' if leg == 'down' else 'প্রতিকূলে'} {_frac(h)} ঘণ্টা")
        if len(parts_en) > 1:
            steps.append(Step(bn(f"মোট সময় = {_frac(total)} ঘণ্টা"), f"Total time = {_frac(total)} h"))
        en = "Time: " + ", ".join(parts_en) + (f"; total {_frac(total)} h" if len(parts_en) > 1 else "")
        bn_ = "সময়: " + ", ".join(parts_bn) + (f"; মোট {_frac(total)} ঘণ্টা" if len(parts_bn) > 1 else "")
        value = total
    return Result("word_boat", en, bn(bn_), steps, "অনুকূলে b + s, প্রতিকূলে b − s; সময় = দূরত্ব ÷ বেগ।", "Downstream b + s, upstream b − s; time = distance ÷ speed.", value)


register(Solver("word_boat", 5, "নৌকা ও স্রোত", "Boat and stream", {"speeds": "{still, stream, down, up} in km/h", "trips": "{down|up|both: {d km, h hours}}"},
                _rec_boat, _solve_boat, ["A boat goes 24 km downstream in 2 hours and 16 km upstream in 2 hours. Find the speed of the boat in still water and the speed of the stream.",
                                         "স্থির পানিতে একটি নৌকার বেগ ঘণ্টায় ১০ কিমি এবং স্রোতের বেগ ঘণ্টায় ২ কিমি। নৌকাটি স্রোতের অনুকূলে ২৪ কিমি গিয়ে আবার ফিরে আসতে কত সময় লাগবে?"]))


# ================================================================ work and time, pipes, men × days

TIME_UNIT = r"(\d+(?:\.\d+)?)\s*(days?|দিনে|দিন|hours?|hrs?|ঘণ্টায়|ঘণ্টায়|ঘণ্টা|ঘন্টায়|ঘন্টা|minutes?|মিনিটে|মিনিট)"
TOGETHER = ["together", "একসাথে", "একত্রে", "মিলে", "both", "উভয়ে", "উভয়ে", "দুজনে", "দুইজনে", "দুটি নল", "both pipes", "both taps"]
EMPTY = ["empt", "খালি", "drain", "নিষ্কাশন", "বের করে", "outlet"]
MEN = r"(\d+)\s*(?:men|man|workers?|labou?rers?|persons?|people|জন|লোক|শ্রমিক|কর্মী)"


def _rec_work(text: str):
    t = _t(text)
    if not has(t, "work", "কাজ", "job", "pipe", "নল", "tap", "tank", "চৌবাচ্চা", "ট্যাংক", "cistern", "field", "মাঠ", "wall", "দেয়াল", "দেয়াল"):
        return None
    if re.search(r"\d\s*(?:n|newton|নিউটন|j\b|জুল|kg|কেজি|m\b|মিটার)", t):
        return None
    times = [(float(m.group(1)), m.group(2), m.start()) for m in re.finditer(TIME_UNIT, t)]
    unit = None
    if times:
        u = times[0][1]
        unit = "days" if u.startswith(("day", "দিন")) else "minutes" if u.startswith(("min", "মিনি")) else "hours"
    men = [(int(m.group(1)), m.start()) for m in re.finditer(MEN, t)]
    if len(men) >= 2 and len(times) == 1:
        (n1, _), (n2, _) = men[0], men[1]
        return {"mode": "men", "n1": n1, "d1": times[0][0], "n2": n2, "unit": unit}
    if len(men) >= 2 and len(times) == 2 and has(t, "how many men", "how many workers", "কতজন", "কত জন"):
        return {"mode": "men_find", "n1": men[0][0], "d1": times[0][0], "d2": times[1][0], "unit": unit}
    if len(times) < 2 or men:
        return None
    agents, together = [], None
    for v, _, pos in times:
        before = t[max(0, pos - 60):pos]
        if together is None and any(w in before[-45:] for w in TOGETHER):
            together = v
            continue
        sign = -1 if _nearest(pos, t, EMPTY, 35) is not None else 1
        agents.append((v, sign))
    asks_together = has(t, "together", "একসাথে", "একত্রে", "মিলে", "both", "উভয়", "দুজনে", "if both", "all three", "তিনজনে")
    if together is None and asks_together and len(agents) >= 2:
        return {"mode": "together", "agents": agents, "unit": unit}
    if together is not None and len(agents) >= 1:
        return {"mode": "alone", "agents": agents, "together": together, "unit": unit}
    return None


def _solve_work(p: dict) -> Result:
    unit = p.get("unit") or "days"
    ub = {"days": "দিন", "hours": "ঘণ্টা", "minutes": "মিনিট"}[unit]
    if p["mode"] in ("men", "men_find"):
        steps = [Step("লোক বেশি হলে সময় কম লাগে: লোকসংখ্যা × সময় = মোট কাজ (স্থির)।", "More people take less time: people × time = total work (fixed).")]
        if p["mode"] == "men":
            work = p["n1"] * p["d1"]
            d2 = work / p["n2"]
            steps.append(Step(bn(f"মোট কাজ = {p['n1']} × {_f(p['d1'])} = {_f(work)} জন-{ub}"), f"Total work = {p['n1']} × {_f(p['d1'])} = {_f(work)} person-{unit}"))
            steps.append(Step(bn(f"{p['n2']} জনের লাগবে = {_f(work)} ÷ {p['n2']} = {_frac(d2)} {ub}"), f"{p['n2']} people need {_f(work)} ÷ {p['n2']} = {_frac(d2)} {unit}"))
            return Result("word_work", f"{_frac(d2)} {unit}", bn(f"{_frac(d2)} {ub}"), steps, "লোক × সময় = স্থির", "people × time = constant", d2)
        work = p["n1"] * p["d1"]
        n2 = work / p["d2"]
        steps.append(Step(bn(f"মোট কাজ = {p['n1']} × {_f(p['d1'])} = {_f(work)}; {_f(p['d2'])} {ub}ে শেষ করতে লোক = {_f(work)} ÷ {_f(p['d2'])} = {_f(n2)} জন"),
                          f"Total work = {p['n1']} × {_f(p['d1'])} = {_f(work)}; to finish in {_f(p['d2'])} {unit}: {_f(work)} ÷ {_f(p['d2'])} = {_f(n2)} people"))
        extra = n2 - p["n1"]
        if extra > 0:
            steps.append(Step(bn(f"অতিরিক্ত লোক লাগবে {_f(extra)} জন"), f"Extra people needed: {_f(extra)}"))
        return Result("word_work", f"{_f(n2)} people" + (f" ({_f(extra)} more)" if extra > 0 else ""), bn(f"{_f(n2)} জন" + (f" (আরও {_f(extra)} জন)" if extra > 0 else "")),
                      steps, "লোক × সময় = স্থির", "people × time = constant", n2)
    names = "ABCD"
    steps = [Step(bn(f"কেউ একটি কাজ x {ub}ে করলে ১ {ub}ে করে কাজের 1/x অংশ।"), f"If someone does a job in x {unit}, in 1 {unit[:-1]} they do 1/x of it.")]
    rates = []
    for i, (v, sign) in enumerate(p["agents"]):
        r = Fraction(sign) / Fraction(v).limit_denominator(1000)
        rates.append(r)
        what = "খালি করে" if sign < 0 else "করে"
        steps.append(Step(bn(f"{names[i]} ১ {ub}ে {what}: {'−' if sign < 0 else ''}1/{_f(v)} অংশ"), f"{names[i]} in 1 {unit[:-1]}: {'−' if sign < 0 else ''}1/{_f(v)} of the work" + (" (emptying)" if sign < 0 else "")))
    if p["mode"] == "together":
        total = sum(rates)
        if total <= 0:
            raise ValueError("never finishes")
        T = 1 / total
        steps.append(Step(bn(f"একসাথে ১ {ub}ে = {' + '.join(str(r) for r in rates).replace('+ -', '− ')} = {total} অংশ"), f"Together in 1 {unit[:-1]}: {' + '.join(str(r) for r in rates).replace('+ -', '− ')} = {total}"))
        steps.append(Step(bn(f"পুরো কাজ শেষ হবে 1 ÷ {total} = {_frac(T)} {ub}ে"), f"The whole job takes 1 ÷ {total} = {_frac(T)} {unit}"))
        return Result("word_work", f"{_frac(T)} {unit}", bn(f"{_frac(T)} {ub}"), steps, "১ দিনের কাজগুলো যোগ করো, তারপর ১ কে সেই যোগফল দিয়ে ভাগ করো।",
                      "Add the work done in one day, then divide 1 by the sum.", float(T))
    tog = Fraction(1) / Fraction(p["together"]).limit_denominator(1000)
    other = tog - sum(rates)
    steps.append(Step(bn(f"একসাথে ১ {ub}ে করে 1/{_f(p['together'])} অংশ"), f"Together in 1 {unit[:-1]}: 1/{_f(p['together'])}"))
    steps.append(Step(bn(f"বাকিজন ১ {ub}ে করে = 1/{_f(p['together'])} − {' − '.join(str(r) for r in rates)} = {other}"), f"The other one in 1 {unit[:-1]}: 1/{_f(p['together'])} − {' − '.join(str(r) for r in rates)} = {other}"))
    if other == 0:
        raise ValueError("no work left")
    T = 1 / abs(other)
    who = names[len(rates)]
    if other < 0:
        steps.append(Step(bn(f"ঋণাত্মক, তাই এটি খালি করে: পূর্ণ খালি করতে {_frac(T)} {ub}"), f"Negative, so it empties: it would empty a full tank in {_frac(T)} {unit}"))
        return Result("word_work", f"{who} empties it in {_frac(T)} {unit}", bn(f"{who} খালি করে {_frac(T)} {ub}ে"), steps, "একসাথের হার − জানা হার = বাকিজনের হার",
                      "Joint rate − known rate = the other's rate", float(T))
    steps.append(Step(bn(f"{who} একা করবে 1 ÷ {other} = {_frac(T)} {ub}ে"), f"{who} alone takes 1 ÷ {other} = {_frac(T)} {unit}"))
    return Result("word_work", f"{who} alone: {_frac(T)} {unit}", bn(f"{who} একা: {_frac(T)} {ub}"), steps, "একসাথের হার − জানা হার = বাকিজনের হার", "Joint rate − known rate = the other's rate", float(T))


register(Solver("word_work", 5, "কাজ ও সময় (নল-চৌবাচ্চা সহ)", "Work and time (including pipes and tanks)",
                {"mode": "together|alone|men|men_find", "agents": "list of [time, +1 fills/−1 empties]", "together": "joint time", "unit": "days|hours|minutes"},
                _rec_work, _solve_work, ["A can do a piece of work in 10 days and B can do it in 15 days. In how many days can they do it together?",
                                         "একটি নল চৌবাচ্চা ৬ ঘণ্টায় পূর্ণ করে, অন্য একটি নল ৯ ঘণ্টায় খালি করে। দুটি নল একসাথে খুলে দিলে কত ঘণ্টায় চৌবাচ্চা পূর্ণ হবে?"]))


# ================================================================ simple and compound interest

MONEY = r"(?:tk\.?\s*|taka\s*)(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:tk\b|taka|টাকা)"


def _rec_interest(text: str):
    t = _t(text).replace(",", "")
    if not has(t, "interest", "মুনাফা", "সুদ", "সবৃদ্ধিমূল", "সবৃদ্ধি মূল", "চক্রবৃদ্ধি", "amount"):
        return None
    compound = has(t, "compound", "চক্রবৃদ্ধি")
    rate = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", t) or re.search(r"(?:শতকরা|প্রতি শতে|শতকরা বার্ষিক|percent)\D{0,12}?(\d+(?:\.\d+)?)", t) \
        or re.search(r"rate\D{0,20}?(\d+(?:\.\d+)?)\s*(?:percent|%)", t)
    rate_span = None
    if m:
        rate = float(m.group(1))
        rate_span = (m.start(), m.end() + 8)
    yrs = re.search(r"(\d+(?:\.\d+)?)\s*(?:years?|yrs?|বছর)", t)
    n = float(yrs.group(1)) if yrs else None
    monies = []
    for mm in re.finditer(MONEY, t):
        if rate_span and rate_span[0] <= mm.start() <= rate_span[1]:
            continue
        monies.append((float(mm.group(1) or mm.group(2)), mm.start()))
    t = re.sub(r"(?:simple|compound)\s+interest|(?:সরল|চক্রবৃদ্ধি)\s*মুনাফা", lambda m: "_" * len(m.group()), t)
    P = I = A = None
    PW = ["principal", "আসল", "deposit", "জমা", "loan", "ঋণ", "invest", "বিনিয়োগ", "বিনিয়োগ", "lent", "borrow", "ধার"]
    IW = ["interest", "মুনাফা", "সুদ"]
    AW = ["amount", "সবৃদ্ধিমূল", "সবৃদ্ধি মূল", "মুনাফা-আসল", "মুনাফাসহ", "মুনাফা আসলে", "becomes", "হয়ে", "total", "with interest"]
    for v, pos in monies:
        before = t[max(0, pos - 30):pos]
        after = t[pos:pos + 25]
        if re.search(r"(?:\bon|\bof)\s*(?:tk\.?|taka)?\s*$", before) and not re.search(r"interest of\s*(?:tk\.?|taka)?\s*$", before) or re.match(r"\d+(?:\.\d+)?\s*টাকার", after):
            k = "P"
        else:
            hits = [(max(before.rfind(w) for w in ws), name) for name, ws in (("P", PW), ("I", IW), ("A", AW))]
            hits = [h for h in hits if h[0] >= 0]
            k = max(hits)[1] if hits else None
            if k == "I" and any(w in before[max(before.rfind("মুনাফা") - 1, 0):] for w in ("মুনাফা-আসল", "মুনাফাসহ", "মুনাফা আসলে")):
                k = "A"
        if k is None:
            k = "P" if P is None else "A"
        if k == "P" and P is None:
            P = v
        elif k == "I" and I is None:
            I = v
        elif k == "A" and A is None:
            A = v
        elif P is None:
            P = v
    known = sum(x is not None for x in (P, rate, n)) + (1 if (I is not None or A is not None) else 0)
    if known != 3:
        return None
    want_i = has(text, "interest", "মুনাফা", "সুদ") and not has(text, "amount", "সবৃদ্ধিমূল", "সবৃদ্ধি মূল", "মুনাফা-আসল", "মুনাফাসহ")
    return {"P": P, "r": rate, "n": n, "I": I, "A": A, "compound": compound, "want_interest": want_i}


def _solve_interest(p: dict) -> Result:
    P, r, n, I, A = (p.get(k) for k in ("P", "r", "n", "I", "A"))
    if p["compound"]:
        steps = [Step("চক্রবৃদ্ধিতে সবৃদ্ধিমূল A = P(1 + r/100)ⁿ, চক্রবৃদ্ধি মুনাফা = A − P", "Compound interest: amount A = P(1 + r/100)ⁿ, interest = A − P")]
        if I is not None and A is None and P is not None:
            A = P + I
        if A is None:
            A = P * (1 + r / 100) ** n
            steps.append(Step(bn(f"A = {_f(P)}(1 + {_f(r)}/100)^{_f(n)} = {_f(P)} × {(1 + r / 100):.4g}^{_f(n)} = {A:.2f} টাকা"), f"A = {_f(P)}(1 + {_f(r)}/100)^{_f(n)} = {_f(P)} × {(1 + r / 100):.4g}^{_f(n)} = Tk {A:.2f}"))
            ci = A - P
            steps.append(Step(bn(f"চক্রবৃদ্ধি মুনাফা = {A:.2f} − {_f(P)} = {ci:.2f} টাকা"), f"Compound interest = {A:.2f} − {_f(P)} = Tk {ci:.2f}"))
            en, bn_, val = f"Amount = Tk {A:.2f}, compound interest = Tk {ci:.2f}", f"সবৃদ্ধিমূল = {A:.2f} টাকা, চক্রবৃদ্ধি মুনাফা = {ci:.2f} টাকা", round(ci if p["want_interest"] else A, 2)
        elif P is None:
            P = A / (1 + r / 100) ** n
            steps.append(Step(bn(f"P = A ÷ (1 + r/100)ⁿ = {_f(A)} ÷ {(1 + r / 100):.4g}^{_f(n)} = {P:.2f} টাকা"), f"P = A ÷ (1 + r/100)ⁿ = {_f(A)} ÷ {(1 + r / 100):.4g}^{_f(n)} = Tk {P:.2f}"))
            en, bn_, val = f"Principal = Tk {P:.2f}", f"আসল = {P:.2f} টাকা", round(P, 2)
        elif r is None:
            r = ((A / P) ** (1 / n) - 1) * 100
            steps.append(Step(bn(f"(1 + r/100)^{_f(n)} = {_f(A)}/{_f(P)} → r = {r:.2f}%"), f"(1 + r/100)^{_f(n)} = {_f(A)}/{_f(P)} → r = {r:.2f}%"))
            en, bn_, val = f"Rate = {r:.2f}%", f"মুনাফার হার = {r:.2f}%", round(r, 2)
        else:
            import math
            n = math.log(A / P) / math.log(1 + r / 100)
            steps.append(Step(bn(f"(1 + {_f(r)}/100)ⁿ = {_f(A)}/{_f(P)} → n = {n:.2f} বছর"), f"(1 + {_f(r)}/100)ⁿ = {_f(A)}/{_f(P)} → n = {n:.2f} years"))
            en, bn_, val = f"Time = {n:.2f} years", f"সময় = {n:.2f} বছর", round(n, 2)
        return Result("word_interest", en, bn(bn_), steps, "প্রতি বছর আগের সবৃদ্ধিমূলের উপর মুনাফা হয়: A = P(1 + r/100)ⁿ", "Each year's interest is on the previous amount: A = P(1 + r/100)ⁿ", val)
    steps = [Step("সরল মুনাফা I = Pnr/100, সবৃদ্ধিমূল A = P + I", "Simple interest I = Pnr/100, amount A = P + I")]
    if I is None and A is not None and P is not None:
        I = A - P
        steps.append(Step(bn(f"মুনাফা I = A − P = {_f(A)} − {_f(P)} = {_f(I)} টাকা"), f"Interest I = A − P = {_f(A)} − {_f(P)} = Tk {_f(I)}"))
    if P is None:
        if I is None:
            # A = P(1 + nr/100)
            P = A / (1 + n * r / 100)
            steps.append(Step(bn(f"A = P(1 + nr/100) → P = {_f(A)} ÷ (1 + {_f(n)}×{_f(r)}/100) = {_f(P)} টাকা"), f"A = P(1 + nr/100) → P = {_f(A)} ÷ (1 + {_f(n)}×{_f(r)}/100) = Tk {_f(P)}"))
        else:
            P = 100 * I / (n * r)
            steps.append(Step(bn(f"P = 100I/(nr) = 100 × {_f(I)} ÷ ({_f(n)} × {_f(r)}) = {_f(P)} টাকা"), f"P = 100I/(nr) = 100 × {_f(I)} ÷ ({_f(n)} × {_f(r)}) = Tk {_f(P)}"))
        return Result("word_interest", f"Principal = Tk {_f(P)}", bn(f"আসল = {_f(P)} টাকা"), steps, "I = Pnr/100", "I = Pnr/100", round(P, 2))
    if r is None:
        r = 100 * I / (P * n)
        steps.append(Step(bn(f"r = 100I/(Pn) = 100 × {_f(I)} ÷ ({_f(P)} × {_f(n)}) = {_f(r)}%"), f"r = 100I/(Pn) = 100 × {_f(I)} ÷ ({_f(P)} × {_f(n)}) = {_f(r)}%"))
        return Result("word_interest", f"Rate = {_f(r)}%", bn(f"মুনাফার হার = {_f(r)}%"), steps, "I = Pnr/100", "I = Pnr/100", round(r, 2))
    if n is None:
        n = 100 * I / (P * r)
        steps.append(Step(bn(f"n = 100I/(Pr) = 100 × {_f(I)} ÷ ({_f(P)} × {_f(r)}) = {_f(n)} বছর"), f"n = 100I/(Pr) = 100 × {_f(I)} ÷ ({_f(P)} × {_f(r)}) = {_f(n)} years"))
        return Result("word_interest", f"Time = {_f(n)} years", bn(f"সময় = {_f(n)} বছর"), steps, "I = Pnr/100", "I = Pnr/100", round(n, 2))
    I = P * n * r / 100
    A = P + I
    steps.append(Step(bn(f"I = {_f(P)} × {_f(n)} × {_f(r)} ÷ 100 = {_f(I)} টাকা"), f"I = {_f(P)} × {_f(n)} × {_f(r)} ÷ 100 = Tk {_f(I)}"))
    steps.append(Step(bn(f"সবৃদ্ধিমূল A = {_f(P)} + {_f(I)} = {_f(A)} টাকা"), f"Amount A = {_f(P)} + {_f(I)} = Tk {_f(A)}"))
    return Result("word_interest", f"Interest = Tk {_f(I)}, amount = Tk {_f(A)}", bn(f"মুনাফা = {_f(I)} টাকা, সবৃদ্ধিমূল = {_f(A)} টাকা"), steps, "I = Pnr/100", "I = Pnr/100",
                  round(I if p["want_interest"] else A, 2))


register(Solver("word_interest", 5, "সরল ও চক্রবৃদ্ধি মুনাফা", "Simple and compound interest",
                {"P": "principal Tk", "r": "rate %", "n": "years", "I": "interest Tk", "A": "amount Tk", "compound": "true for compound interest"},
                _rec_interest, _solve_interest, ["Find the simple interest on Tk 5000 at 8% per annum for 3 years.",
                                                 "১০০০০ টাকার ১০% হারে ২ বছরের চক্রবৃদ্ধি মুনাফা কত?"]))


# ================================================================ mixtures (alligation)

PRICE = r"(?:tk\.?\s*|taka\s*)?(\d+(?:\.\d+)?)\s*(?:tk|taka|টাকা)?\s*(?:/|per|প্রতি)\s*(?:kg|কেজি|litre|liter|লিটার|l\b)|(?:kg|কেজি|লিটার|litre)\s*(?:প্রতি|per)?\s*(\d+(?:\.\d+)?)\s*(?:টাকা|tk|taka)"


def _rec_mixture(text: str):
    t = _t(text)
    if not has(t, "mix", "মিশ্র", "মেশা", "মিশা", "blend"):
        return None
    prices = [(float(m.group(1) or m.group(2)), m.start()) for m in re.finditer(PRICE, t)]
    if len(prices) != 3:
        return None
    mean = None
    rest = []
    for v, pos in prices:
        if mean is None and _nearest(pos, t, ["mixture", "মিশ্রণ", "mixed", "মিশ্রিত", "average", "গড়"], 35) is not None and pos == max(q for _, q in prices):
            mean = v
        else:
            rest.append(v)
    if mean is None:
        mean = prices[-1][0]
        rest = [prices[0][0], prices[1][0]]
    a, b = rest
    if not (min(a, b) < mean < max(a, b)):
        return None
    qty = re.search(r"(\d+(?:\.\d+)?)\s*(?:kg|কেজি|litres?|liters?|লিটার)\s*(?:of\s+)?(?:the\s+)?(?:mixture|মিশ্রণ)", t)
    return {"a": a, "b": b, "mean": mean, "total": float(qty.group(1)) if qty else None}


def _solve_mixture(p: dict) -> Result:
    a, b, m = p["a"], p["b"], p["mean"]
    qa, qb = abs(b - m), abs(a - m)
    fr = Fraction(qa).limit_denominator(1000) / Fraction(qb).limit_denominator(1000)
    steps = [Step("ধরি প্রথম প্রকার x একক ও দ্বিতীয় প্রকার y একক মেশানো হলো; মোট দাম অপরিবর্তিত থাকে।", "Let x units of the first kind and y units of the second be mixed; the total cost stays the same."),
             Step(bn(f"{_f(a)}x + {_f(b)}y = {_f(m)}(x + y) → ({_f(a)} − {_f(m)})x = ({_f(m)} − {_f(b)})y"), f"{_f(a)}x + {_f(b)}y = {_f(m)}(x + y) → ({_f(a)} − {_f(m)})x = ({_f(m)} − {_f(b)})y"),
             Step(bn(f"x : y = {_f(qa)} : {_f(qb)} = {fr.numerator} : {fr.denominator}"), f"x : y = {_f(qa)} : {_f(qb)} = {fr.numerator} : {fr.denominator}")]
    en = f"Ratio = {fr.numerator} : {fr.denominator} (Tk {_f(a)} kind : Tk {_f(b)} kind)"
    bn_ = f"অনুপাত = {fr.numerator} : {fr.denominator} ({_f(a)} টাকার : {_f(b)} টাকার)"
    if p.get("total"):
        T = p["total"]
        x = T * fr.numerator / (fr.numerator + fr.denominator)
        steps.append(Step(bn(f"মোট {_f(T)} এর মধ্যে প্রথম প্রকার = {_f(x)}, দ্বিতীয় প্রকার = {_f(T - x)}"), f"Out of {_f(T)}: first kind = {_f(x)}, second kind = {_f(T - x)}"))
        en += f"; {_f(x)} and {_f(T - x)}"
        bn_ += f"; {_f(x)} ও {_f(T - x)}"
    return Result("word_mixture", en, bn(bn_), steps, "মিশ্রণের মোট দাম = আলাদা দামের যোগফল।", "Cost of the mixture = sum of the separate costs.", (fr.numerator, fr.denominator))


register(Solver("word_mixture", 5, "মিশ্রণ (দুই দামের জিনিস মেশানো)", "Mixtures (mixing two kinds at different prices)",
                {"a": "price of kind 1", "b": "price of kind 2", "mean": "price of the mixture", "total": "optional total quantity"},
                _rec_mixture, _solve_mixture, ["In what ratio must rice at Tk 60 per kg be mixed with rice at Tk 45 per kg so that the mixture costs Tk 50 per kg?"]))
