"""Word problems solved by rules (no AI key needed): boat and stream, work and time, pipes, simple and compound
interest, mixtures, profit and loss, rectangle area/perimeter, two numbers, trains. Each reads its numbers by the
words next to them (Bangla, Banglish, English) and writes the equations it uses as steps."""
import re

import sympy as sp

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, bn, register

x, y = sp.symbols("x y")


def T(text):
    t = to_ascii_digits(text).lower()
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    return t


def has(t, *w):
    return any(a in t for a in w)


def near(t, words, span=40, after=True, before=True):
    """The number closest to any of the words."""
    best = None
    nums = [(m.start(), m.end(), float(m.group())) for m in re.finditer(r"\d+(?:\.\d+)?", t)]
    for w in words:
        for m in re.finditer(re.escape(w), t):
            for a, b, v in nums:
                d = m.start() - b if b <= m.start() else a - m.end() if a >= m.end() else 0
                if d < 0 or d > span or (not after and a > m.start()) or (not before and b < m.start()):
                    continue
                if best is None or d < best[0]:
                    best = (d, v)
    return best[1] if best else None


def f(v):
    v = float(v)
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else f"{v:.2f}".rstrip("0").rstrip(".")


def R(tid, en, bn_, steps, hint_bn, hint_en, val):
    return Result(tid, en, bn(bn_), steps, hint_bn, hint_en, val)


# ================================================================ boat and stream

def _rec_boat(text):
    t = T(text)
    if not has(t, "stream", "current", "স্রোত", "srot", "downstream", "upstream", "অনুকূলে", "প্রতিকূলে", "ভাটিতে", "উজানে"):
        return None
    if not has(t, "boat", "নৌকা", "nouka", "steamer", "স্টিমার", "swim", "সাঁতার", "launch", "লঞ্চ", "man rows", "মাঝি", "rows"):
        return None
    sp_ = r"(\d+(?:\.\d+)?)\s*(?:km|কিমি|কি\.মি\.|কিলোমিটার)"
    hr = r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|h\b|ঘণ্টা|ঘন্টা)"
    dists = [float(m) for m in re.findall(sp_ + r"(?!\s*/|\s*per|\s*প্রতি)", t)]
    times = [float(m) for m in re.findall(hr, t)]
    speeds = [float(m) for m in re.findall(r"(\d+(?:\.\d+)?)\s*(?:km/h|km/hr|kmph|km per hour|কিমি/ঘণ্টা|কিমি/ঘন্টা|কিলোমিটার/ঘণ্টা|কি\.মি\./ঘণ্টা)", t)]
    p = {}
    still = near(t, ["still water", "স্থির পানিতে", "স্থির জলে", "শান্ত পানিতে", "boat's speed", "নৌকার বেগ"], 30)
    stream = near(t, ["stream", "current", "স্রোতের বেগ", "স্রোত"], 30)
    if speeds:
        if still in speeds: p["b"] = still
        if stream in speeds and stream != still: p["s"] = stream
    if len(dists) >= 1 and len(times) >= 2 and "b" not in p:
        dd = dists if len(dists) >= 2 else dists * 2
        down_first = t.find("down") < t.find("up") if "down" in t and "up" in t else t.find("অনুকূল") < t.find("প্রতিকূল") if "অনুকূল" in t else True
        p.update(d_down=dd[0], t_down=times[0], d_up=dd[1], t_up=times[1]) if down_first else p.update(d_up=dd[0], t_up=times[0], d_down=dd[1], t_down=times[1])
        return p
    if "b" in p and "s" in p:
        if dists:
            p["d"] = dists[0]
        return p
    return None


def _solve_boat(p):
    steps = [Step("ধরি নৌকার বেগ (স্থির পানিতে) b, স্রোতের বেগ s। অনুকূলে বেগ = b + s, প্রতিকূলে বেগ = b − s।",
                  "Let the boat's speed in still water be b and the stream's speed s. Downstream speed = b + s, upstream = b − s.")]
    if "d_down" in p:
        dn, up = p["d_down"] / p["t_down"], p["d_up"] / p["t_up"]
        b, s = (dn + up) / 2, (dn - up) / 2
        steps += [Step(bn(f"অনুকূলে বেগ = {f(p['d_down'])} ÷ {f(p['t_down'])} = {f(dn)} কিমি/ঘণ্টা, প্রতিকূলে = {f(p['d_up'])} ÷ {f(p['t_up'])} = {f(up)} কিমি/ঘণ্টা"),
                       f"Downstream speed = {f(p['d_down'])} ÷ {f(p['t_down'])} = {f(dn)} km/h, upstream = {f(p['d_up'])} ÷ {f(p['t_up'])} = {f(up)} km/h"),
                  Step(bn(f"b + s = {f(dn)}, b − s = {f(up)}"), f"b + s = {f(dn)}, b − s = {f(up)}"),
                  Step(bn(f"যোগ করে 2b = {f(dn + up)} → b = {f(b)}; বিয়োগ করে 2s = {f(dn - up)} → s = {f(s)}"), f"Add: 2b = {f(dn + up)} → b = {f(b)}; subtract: 2s = {f(dn - up)} → s = {f(s)}")]
        return R("word_boat", f"boat {f(b)} km/h, stream {f(s)} km/h", f"নৌকার বেগ {f(b)} কিমি/ঘণ্টা, স্রোতের বেগ {f(s)} কিমি/ঘণ্টা", steps,
                 "অনুকূলে b + s, প্রতিকূলে b − s।", "Downstream b + s, upstream b − s.", (b, s))
    b, s = p["b"], p["s"]
    dn, up = b + s, b - s
    steps.append(Step(bn(f"অনুকূলে বেগ = {f(b)} + {f(s)} = {f(dn)}, প্রতিকূলে বেগ = {f(b)} − {f(s)} = {f(up)} কিমি/ঘণ্টা"), f"Downstream = {f(b)} + {f(s)} = {f(dn)}, upstream = {f(b)} − {f(s)} = {f(up)} km/h"))
    if p.get("d"):
        d = p["d"]; t1, t2 = d / dn, d / up
        steps.append(Step(bn(f"যেতে সময় = {f(d)} ÷ {f(dn)} = {f(t1)} ঘণ্টা, আসতে = {f(d)} ÷ {f(up)} = {f(t2)} ঘণ্টা, মোট {f(t1 + t2)} ঘণ্টা"),
                          f"Time downstream = {f(d)} ÷ {f(dn)} = {f(t1)} h, upstream = {f(d)} ÷ {f(up)} = {f(t2)} h, total {f(t1 + t2)} h"))
        return R("word_boat", f"downstream {f(t1)} h, upstream {f(t2)} h, total {f(t1 + t2)} h", f"অনুকূলে {f(t1)} ঘণ্টা, প্রতিকূলে {f(t2)} ঘণ্টা, মোট {f(t1 + t2)} ঘণ্টা",
                 steps, "সময় = দূরত্ব ÷ বেগ", "Time = distance ÷ speed", t1 + t2)
    return R("word_boat", f"downstream {f(dn)} km/h, upstream {f(up)} km/h", f"অনুকূলে {f(dn)}, প্রতিকূলে {f(up)} কিমি/ঘণ্টা", steps, "", "", (dn, up))


register(Solver("word_boat", 5, "নৌকা ও স্রোত", "Boat and stream", {"b": "speed in still water", "s": "stream speed", "d": "distance", "d_down": "", "t_down": "", "d_up": "", "t_up": ""},
                _rec_boat, _solve_boat, ["A boat goes 24 km downstream in 2 hours and comes back in 3 hours. Find the speed of the boat and the stream."]))


# ================================================================ work and time, pipes

def _rec_work(text):
    t = T(text)
    if not has(t, "work", "কাজ", "kaj", "job", "tank", "চৌবাচ্চা", "ট্যাংক", "pipe", "নল", "complete", "শেষ কর", "fill", "পূর্ণ"):
        return None
    if not has(t, "day", "দিন", "hour", "ঘণ্টা", "ঘন্টা", "min", "মিনিট"):
        return None
    unit = "days" if has(t, "day", "দিন") else "hours" if has(t, "hour", "ঘণ্টা", "ঘন্টা") else "minutes"
    nums = [float(v) for v in re.findall(r"(\d+(?:\.\d+)?)\s*(?:days?|দিনে|দিন|hours?|ঘণ্টায়|ঘণ্টায়|ঘণ্টা|ঘন্টায়|ঘন্টা|minutes?|মিনিটে|মিনিট)", t)]
    if not nums:
        return None
    together = re.search(r"(?:together|একত্রে|একসাথে|মিলে|both)\D{0,25}?(\d+(?:\.\d+)?)", t) or re.search(r"(\d+(?:\.\d+)?)\s*(?:days?|দিনে|ঘণ্টায়|ঘণ্টায়|hours?)\s*(?:together|একত্রে|একসাথে)", t)
    empt = has(t, "empt", "খালি")
    p = {"unit": unit, "empty_last": empt}
    if together and len(nums) >= 2:
        tg = float(together.group(1))
        alone = [v for v in nums if v != tg]
        if alone:
            p.update(together=tg, alone=alone[0])
            return p
    # people: "10 men can do it in 12 days; how many days for 15 men"
    men = re.findall(r"(\d+)\s*(?:men|জন|workers|লোক|শ্রমিক)", t)
    if len(men) == 2 and len(nums) == 1:
        p.update(men=[float(men[0]), float(men[1])], days=nums[0])
        return p
    if len(nums) >= 2 and has(t, "together", "একত্রে", "একসাথে", "মিলে", "both", "উভয়", "উভয়", "how long", "কত দিনে", "কত ঘণ্টায়", "কত ঘণ্টায়", "কত সময়ে", "কত সময়ে"):
        p["alone_all"] = nums[:3]
        return p
    return None


def _solve_work(p):
    u = p["unit"]; ub = {"days": "দিন", "hours": "ঘণ্টা", "minutes": "মিনিট"}[u]
    if "men" in p:
        m1, m2 = p["men"]; d = p["days"]; v = m1 * d / m2
        steps = [Step(bn(f"{f(m1)} জন কাজটি করে {f(d)} {ub}ে, তাই ১ জন করে {f(m1)} × {f(d)} = {f(m1 * d)} {ub}ে"), f"{f(m1)} people take {f(d)} {u}, so 1 person takes {f(m1)} × {f(d)} = {f(m1 * d)} {u}"),
                 Step(bn(f"{f(m2)} জন করবে {f(m1 * d)} ÷ {f(m2)} = {f(v)} {ub}ে"), f"{f(m2)} people take {f(m1 * d)} ÷ {f(m2)} = {f(v)} {u}")]
        return R("word_work", f"{f(v)} {u}", f"{f(v)} {ub}", steps, "লোক বেশি হলে সময় কম লাগে (ব্যস্ত অনুপাত)।", "More people, less time (inverse proportion).", v)
    steps = [Step("পুরো কাজ = ১ ধরি। কেউ কাজটি n দিনে করলে ১ দিনে করে 1/n অংশ।", "Take the whole job as 1. Someone who takes n days does 1/n of it per day.")]
    if "together" in p:
        tg, a = p["together"], p["alone"]
        rate = sp.Rational(1, 1) / sp.nsimplify(tg) - sp.Rational(1, 1) / sp.nsimplify(a)
        v = 1 / rate
        steps += [Step(bn(f"একসাথে ১ {ub}ে করে 1/{f(tg)}, একজন একা 1/{f(a)}"), f"Together per {u[:-1]}: 1/{f(tg)}; one alone: 1/{f(a)}"),
                  Step(bn(f"অন্যজন ১ {ub}ে করে 1/{f(tg)} − 1/{f(a)} = {rate}"), f"The other does 1/{f(tg)} − 1/{f(a)} = {rate} per {u[:-1]}"),
                  Step(bn(f"একা করতে লাগবে 1 ÷ {rate} = {f(v)} {ub}"), f"Alone: 1 ÷ {rate} = {f(v)} {u}")]
        return R("word_work", f"{f(v)} {u}", f"{f(v)} {ub}", steps, "একসাথের হার − একজনের হার = অন্যজনের হার।", "Joint rate − one person's rate = the other's rate.", float(v))
    ts = p["alone_all"]
    signs = [1] * len(ts)
    if p.get("empty_last") and len(ts) >= 2:
        signs[-1] = -1
    rate = sum(sg * sp.Rational(1, 1) / sp.nsimplify(v) for sg, v in zip(signs, ts))
    if rate <= 0:
        raise ValueError("never finishes")
    v = 1 / rate
    terms = " + ".join(("−" if sg < 0 else "") + f"1/{f(tv)}" for sg, tv in zip(signs, ts)).replace("+ −", "− ")
    steps += [Step(bn(f"একসাথে ১ {ub}ে করে {terms} = {rate} অংশ" + (" (খালি করার নল বিয়োগ)" if p.get("empty_last") else "")), f"Together per {u[:-1]}: {terms} = {rate}" + (" (the emptying pipe is subtracted)" if p.get("empty_last") else "")),
              Step(bn(f"পুরো কাজ শেষ করতে লাগবে 1 ÷ {rate} = {f(v)} {ub}"), f"Whole job: 1 ÷ {rate} = {f(v)} {u}")]
    return R("word_work", f"{f(v)} {u}", f"{f(v)} {ub}", steps, "প্রত্যেকের এক দিনের কাজ যোগ করো।", "Add what each does in one day.", float(v))


register(Solver("word_work", 5, "কাজ ও সময় (নল ও চৌবাচ্চা)", "Work and time (pipes and tanks)", {"alone_all": "times each alone", "together": "time together", "alone": "one person's time", "unit": "days|hours|minutes"},
                _rec_work, _solve_work, ["A can do a work in 10 days and B in 15 days. In how many days can they do it together?"]))


# ================================================================ simple and compound interest

def _rec_interest(text):
    t = T(text)
    if not has(t, "interest", "মুনাফা", "সুদ", "munafa", "shud", "amount", "মুনাফা-আসল", "সবৃদ্ধিমূল", "চক্রবৃদ্ধি", "compound"):
        return None
    rate = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent|শতাংশ|টাকা হার)", t)
    yrs = re.search(r"(\d+(?:\.\d+)?)\s*(?:years?|বছর|yrs?)", t)
    money = [float(v) for v in re.findall(r"(?:tk\.?|taka|টাকা|৳|rs\.?)\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:tk|taka|টাকা)", t) for v in v if v]
    if not money:
        return None
    comp = has(t, "compound", "চক্রবৃদ্ধি")
    p = {"compound": comp, "r": float(rate.group(1)) if rate else None, "n": float(yrs.group(1)) if yrs else None}
    P = near(t, ["principal", "আসল", "deposit", "জমা", "loan", "ঋণ", "invest", "বিনিয়োগ", "lent", "ধার"], 40)
    A = near(t, ["amount", "মুনাফা-আসল", "মুনাফাসহ", "সবৃদ্ধিমূল", "becomes", "হয়", "হয়"], 40)
    I = near(t, ["interest is", "interest of", "মুনাফা হয়", "মুনাফা পায়", "মুনাফা পায়", "সুদ হয়", "সুদ পায়", "সুদ পায়", "interest"], 25)
    for k, v in (("P", P), ("A", A), ("I", I)):
        if v is not None and v in money and v not in p.values():
            p[k] = v
    if "P" not in p and money and money[0] not in (p.get("A"), p.get("I")):
        p["P"] = money[0]
    asks = re.split(r"[.।?]", t)
    q = " ".join(s for s in asks if has(s, "find", "how", "what", "কত", "নির্ণয়", "বের")) or t
    p["want"] = "r" if has(q, "rate", "হার") and p["r"] is None else "n" if has(q, "year", "বছর", "time", "সময়", "সময়") and p["n"] is None else \
        "P" if has(q, "principal", "আসল") and "P" not in p else "A" if has(q, "amount", "মুনাফা-আসল", "সবৃদ্ধিমূল") else "I"
    return p


def _solve_interest(p):
    P, r, n, I, A = p.get("P"), p.get("r"), p.get("n"), p.get("I"), p.get("A")
    want = p["want"]
    if p.get("compound"):
        steps = [Step("চক্রবৃদ্ধি মূলধন A = P(1 + r/100)ⁿ, চক্রবৃদ্ধি মুনাফা = A − P", "Compound amount A = P(1 + r/100)ⁿ, compound interest = A − P")]
        if P is not None and r is not None and n is not None:
            A = P * (1 + r / 100) ** n
            steps.append(Step(bn(f"A = {f(P)} × (1 + {f(r)}/100)^{f(n)} = {f(A)} টাকা"), f"A = {f(P)} × (1 + {f(r)}/100)^{f(n)} = {f(A)} Tk"))
            steps.append(Step(bn(f"চক্রবৃদ্ধি মুনাফা = {f(A)} − {f(P)} = {f(A - P)} টাকা"), f"Compound interest = {f(A)} − {f(P)} = {f(A - P)} Tk"))
            return R("word_interest", f"amount {f(A)} Tk, compound interest {f(A - P)} Tk", f"চক্রবৃদ্ধি মূলধন {f(A)} টাকা, মুনাফা {f(A - P)} টাকা", steps,
                     "প্রতি বছর মুনাফা আসলের সাথে যোগ হয়।", "Each year's interest is added to the principal.", A)
        if P is not None and A is not None and n is not None:
            r = ((A / P) ** (1 / n) - 1) * 100
            steps.append(Step(bn(f"(1 + r/100)^{f(n)} = {f(A)} ÷ {f(P)} → r = {f(r)}%"), f"(1 + r/100)^{f(n)} = {f(A)} ÷ {f(P)} → r = {f(r)}%"))
            return R("word_interest", f"rate {f(r)}%", f"হার {f(r)}%", steps, "", "", r)
        raise ValueError("need P, r, n")
    steps = [Step("সরল মুনাফা I = Prn/100, মুনাফা-আসল A = P + I", "Simple interest I = Prn/100, amount A = P + I")]
    if I is None and A is not None and P is not None:
        I = A - P
        steps.append(Step(bn(f"মুনাফা = {f(A)} − {f(P)} = {f(I)} টাকা"), f"Interest = {f(A)} − {f(P)} = {f(I)} Tk"))
    Ps, rs, ns, Is = sp.symbols("P r n I")
    vals = {k: v for k, v in ((Ps, P), (rs, r), (ns, n), (Is, I)) if v is not None}
    target = {"P": Ps, "r": rs, "n": ns, "I": Is, "A": Is}[want]
    if want == "P" and A is not None and P is None and r is not None and n is not None:
        Pv = A / (1 + r * n / 100)
        steps.append(Step(bn(f"A = P(1 + rn/100) → P = {f(A)} ÷ (1 + {f(r)}×{f(n)}/100) = {f(Pv)} টাকা"), f"A = P(1 + rn/100) → P = {f(A)} ÷ (1 + {f(r)}×{f(n)}/100) = {f(Pv)} Tk"))
        return R("word_interest", f"principal {f(Pv)} Tk", f"আসল {f(Pv)} টাকা", steps, "", "", Pv)
    unknown = [s for s in (Ps, rs, ns, Is) if s not in vals]
    if len(unknown) != 1:
        raise ValueError("need three of P, r, n, I")
    u = unknown[0]
    v = float(sp.solve(sp.Eq(Is, Ps * rs * ns / 100).subs(vals), u)[0])
    names = {Ps: ("আসল", "principal", "টাকা", "Tk"), rs: ("হার", "rate", "%", "%"), ns: ("সময়", "time", "বছর", "years"), Is: ("মুনাফা", "interest", "টাকা", "Tk")}[u]
    steps.append(Step(bn(f"{sp.sstr(Is)} = {sp.sstr(Ps)} × {sp.sstr(rs)} × {sp.sstr(ns)} / 100 এ মান বসিয়ে {u} = {f(v)}"), f"Put the values in I = Prn/100: {u} = {f(v)}"))
    en, bb = f"{names[1]} {f(v)} {names[3]}", f"{names[0]} {f(v)} {names[2]}"
    if want == "A" and u == Is:
        steps.append(Step(bn(f"মুনাফা-আসল = {f(P)} + {f(v)} = {f(P + v)} টাকা"), f"Amount = {f(P)} + {f(v)} = {f(P + v)} Tk"))
        en, bb = f"interest {f(v)} Tk, amount {f(P + v)} Tk", f"মুনাফা {f(v)} টাকা, মুনাফা-আসল {f(P + v)} টাকা"
    return R("word_interest", en, bb, steps, "I = Prn/100: চারটির যেকোনো তিনটি জানলে বাকিটা পাওয়া যায়।", "I = Prn/100: know any three, find the fourth.", v)


register(Solver("word_interest", 5, "সরল ও চক্রবৃদ্ধি মুনাফা", "Simple and compound interest", {"P": "principal", "r": "rate %", "n": "years", "I": "interest", "A": "amount", "compound": "true for compound", "want": "P|r|n|I|A"},
                _rec_interest, _solve_interest, ["Find the simple interest on 5000 Tk at 8% for 3 years.", "৫০০০ টাকার ১০% হারে ২ বছরের চক্রবৃদ্ধি মুনাফা কত?"]))


# ================================================================ profit and loss

def _rec_profit(text):
    t = T(text)
    if not has(t, "profit", "loss", "লাভ", "ক্ষতি", "lav", "khoti", "gain"):
        return None
    if re.search(r"ratio|অনুপাত", t) and not re.search(r"\d+\s*(?:tk|taka|টাকা)", t):
        return None
    pct = re.search(r"(\d+(?:\.\d+)?)\s*(?:%|percent|শতাংশ)", t)
    cost = near(t, ["cost price", "ক্রয়মূল্য", "ক্রয়মূল্য", "bought", "কিনে", "কেনা", "purchased", "buys"], 30)
    sell = near(t, ["selling price", "বিক্রয়মূল্য", "বিক্রয়মূল্য", "sold", "বিক্রি", "বিক্রয়", "বিক্রয়", "sells"], 30)
    loss = has(t, "loss", "ক্ষতি", "khoti")
    money = [float(a or b) for a, b in re.findall(r"(?:tk\.?|taka|টাকা|৳)\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:tk|taka|টাকা)", t)]
    if cost not in money: cost = None
    if sell not in money or sell == cost: sell = None
    if cost is None and sell is None and money and pct:
        if has(t, "sold", "বিক্রি", "বিক্রয়", "বিক্রয়"):
            sell = money[0]
        else:
            cost = money[0]
    return {"cost": cost, "sell": sell, "pct": float(pct.group(1)) if pct else None, "loss": loss} if (cost or sell) else None


def _solve_profit(p):
    c, s, r, loss = p.get("cost"), p.get("sell"), p.get("pct"), p.get("loss")
    sign = -1 if loss else 1
    word = ("ক্ষতি", "loss") if loss else ("লাভ", "profit")
    if c is not None and s is not None:
        d = s - c; r = abs(d) / c * 100; word = ("ক্ষতি", "loss") if d < 0 else ("লাভ", "profit")
        steps = [Step(bn(f"{word[0]} = {f(abs(d))} টাকা"), f"{word[1]} = {f(abs(d))} Tk"), Step(bn(f"শতকরা {word[0]} = {f(abs(d))} ÷ {f(c)} × 100 = {f(r)}%"), f"{word[1]} % = {f(abs(d))} ÷ {f(c)} × 100 = {f(r)}%")]
        return R("word_profit", f"{word[1]} {f(r)}%", f"{word[0]} {f(r)}%", steps, "শতকরা লাভ-ক্ষতি সবসময় ক্রয়মূল্যের উপর।", "Profit or loss % is always on the cost price.", r)
    if r is None:
        raise ValueError("need percent")
    k = 1 + sign * r / 100
    steps = [Step(bn(f"ক্রয়মূল্য ১০০ টাকা ধরলে বিক্রয়মূল্য = 100 {'−' if loss else '+'} {f(r)} = {f(100 * k)} টাকা"), f"If cost is 100, selling price = 100 {'−' if loss else '+'} {f(r)} = {f(100 * k)}")]
    if c is not None:
        s = c * k
        steps.append(Step(bn(f"বিক্রয়মূল্য = {f(c)} × {f(100 * k)}/100 = {f(s)} টাকা"), f"Selling price = {f(c)} × {f(100 * k)}/100 = {f(s)} Tk"))
        return R("word_profit", f"selling price {f(s)} Tk", f"বিক্রয়মূল্য {f(s)} টাকা", steps, "", "", s)
    c = s / k
    steps.append(Step(bn(f"ক্রয়মূল্য = {f(s)} × 100/{f(100 * k)} = {f(c)} টাকা"), f"Cost price = {f(s)} × 100/{f(100 * k)} = {f(c)} Tk"))
    return R("word_profit", f"cost price {f(c)} Tk", f"ক্রয়মূল্য {f(c)} টাকা", steps, "ক্রয়মূল্য ১০০ ধরে নাও।", "Take the cost price as 100.", c)


register(Solver("word_profit", 5, "লাভ-ক্ষতি", "Profit and loss", {"cost": "cost price", "sell": "selling price", "pct": "percent", "loss": "true for loss"},
                _rec_profit, _solve_profit, ["A watch is sold for 450 Tk at a loss of 10%. Find its cost price."]))


# ================================================================ mixtures

def _rec_mixture(text):
    t = T(text)
    if not has(t, "mixture", "মিশ্রণ", "milk", "দুধ", "water", "পানি", "alcohol", "অ্যালকোহল", "acid", "এসিড"):
        return None
    rs = re.findall(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)", t)
    tot = re.search(r"(\d+(?:\.\d+)?)\s*(?:litres?|liters?|l\b|লিটার|kg|কেজি)", t)
    if len(rs) != 2 or not tot:
        return None
    second_added = not has(t, "milk be added", "দুধ মেশাতে", "দুধ মিশাতে", "first")
    return {"total": float(tot.group(1)), "ratio": [float(v) for v in rs[0]], "new_ratio": [float(v) for v in rs[1]], "add_second": second_added}


def _solve_mixture(p):
    T_, (a, b), (c, d) = p["total"], p["ratio"], p["new_ratio"]
    A, B = T_ * a / (a + b), T_ * b / (a + b)
    steps = [Step(bn(f"মিশ্রণে প্রথমটি = {f(T_)} × {f(a)}/{f(a + b)} = {f(A)}, দ্বিতীয়টি = {f(T_)} × {f(b)}/{f(a + b)} = {f(B)}"),
                  f"First = {f(T_)} × {f(a)}/{f(a + b)} = {f(A)}, second = {f(T_)} × {f(b)}/{f(a + b)} = {f(B)}")]
    if p.get("add_second", True):
        v = float(sp.solve(sp.Eq(A * d, c * (B + x)), x)[0])
        steps.append(Step(bn(f"দ্বিতীয়টি x যোগ করলে {f(A)} : ({f(B)} + x) = {f(c)} : {f(d)} → x = {f(v)}"), f"Add x of the second: {f(A)} : ({f(B)} + x) = {f(c)} : {f(d)} → x = {f(v)}"))
    else:
        v = float(sp.solve(sp.Eq((A + x) * d, c * B), x)[0])
        steps.append(Step(bn(f"প্রথমটি x যোগ করলে ({f(A)} + x) : {f(B)} = {f(c)} : {f(d)} → x = {f(v)}"), f"Add x of the first: ({f(A)} + x) : {f(B)} = {f(c)} : {f(d)} → x = {f(v)}"))
    if v < 0:
        raise ValueError("would need removing")
    return R("word_mixture", f"add {f(v)}", f"{f(v)} মেশাতে হবে", steps, "যেটা যোগ হচ্ছে না তার পরিমাণ একই থাকে।", "The part you don't add stays the same.", v)


register(Solver("word_mixture", 11, "মিশ্রণ", "Mixtures", {"total": "total amount", "ratio": "[a, b]", "new_ratio": "[c, d]", "add_second": "true if the second part is added"},
                _rec_mixture, _solve_mixture, ["A 40 litre mixture has milk and water in the ratio 3:1. How much water must be added to make the ratio 3:2?"]))


# ================================================================ rectangle: length, breadth, area, perimeter

def _rec_rect(text):
    t = T(text)
    if not has(t, "length", "দৈর্ঘ্য", "breadth", "width", "প্রস্থ"):
        return None
    if not has(t, "rectang", "আয়তাকার", "আয়তাকার", "field", "জমি", "বাগান", "garden", "room", "ঘর", "মাঠ"):
        return None
    if has(t, "path", "রাস্তা"):
        return None
    more = re.search(r"(?:length|দৈর্ঘ্য)\D{0,30}?(\d+(?:\.\d+)?)\s*(?:m|মিটার|cm|সেমি)?\s*(?:more|greater|বেশি|longer|অধিক)", t) or re.search(r"(\d+(?:\.\d+)?)\s*(?:m|মিটার|cm|সেমি)?\s*(?:more|বেশি)\s*(?:than|অপেক্ষা)?", t)
    times = re.search(r"(?:twice|double|দ্বিগুণ)", t) and 2 or (re.search(r"(\d+(?:\.\d+)?)\s*(?:times|গুণ)", t) and float(re.search(r"(\d+(?:\.\d+)?)\s*(?:times|গুণ)", t).group(1)))
    per = near(t, ["perimeter", "পরিসীমা"], 30)
    area = near(t, ["area", "ক্ষেত্রফল"], 30)
    rel = None
    if more:
        rel = ("more", float(more.group(1)))
    elif times:
        rel = ("times", float(times))
    if not rel or (per is None and area is None):
        return None
    if per is not None and area is not None:
        q = re.split(r"[.।]", t)[-1] or t
        if has(q, "area", "ক্ষেত্রফল"): area = None
        else: per = None
    return {"rel": rel, "perimeter": per, "area": area}


def _solve_rect(p):
    kind, k = p["rel"]
    L = x + k if kind == "more" else k * x
    steps = [Step(bn(f"ধরি প্রস্থ x, তাহলে দৈর্ঘ্য = {sp.sstr(L)}"), f"Let breadth = x, then length = {sp.sstr(L)}")]
    if p.get("perimeter") is not None:
        eq = sp.Eq(2 * (L + x), p["perimeter"]); steps.append(Step(bn(f"পরিসীমা: 2({sp.sstr(L)} + x) = {f(p['perimeter'])}"), f"Perimeter: 2({sp.sstr(L)} + x) = {f(p['perimeter'])}"))
    else:
        eq = sp.Eq(L * x, p["area"]); steps.append(Step(bn(f"ক্ষেত্রফল: x({sp.sstr(L)}) = {f(p['area'])}"), f"Area: x({sp.sstr(L)}) = {f(p['area'])}"))
    sols = [s for s in sp.solve(eq, x) if s.is_real and s > 0]
    if not sols:
        raise ValueError("no positive solution")
    b = float(sols[0]); l = float(L.subs(x, sols[0]))
    steps.append(Step(bn(f"সমাধান করে প্রস্থ = {f(b)}, দৈর্ঘ্য = {f(l)}"), f"Solving: breadth = {f(b)}, length = {f(l)}"))
    extra_en = f", area {f(l * b)}" if p.get("perimeter") is not None else f", perimeter {f(2 * (l + b))}"
    extra_bn = f", ক্ষেত্রফল {f(l * b)}" if p.get("perimeter") is not None else f", পরিসীমা {f(2 * (l + b))}"
    steps.append(Step(bn(extra_bn.strip(", ") + " (একক অনুযায়ী)"), extra_en.strip(", ")))
    return R("word_rectangle", f"length {f(l)}, breadth {f(b)}{extra_en}", f"দৈর্ঘ্য {f(l)}, প্রস্থ {f(b)}{extra_bn}", steps, "প্রস্থ x ধরে দৈর্ঘ্য x দিয়ে লেখো।", "Call the breadth x and write the length in x.", (l, b))


register(Solver("word_rectangle", 5, "আয়তক্ষেত্রের দৈর্ঘ্য-প্রস্থ", "Rectangle length and breadth", {"rel": "['more', k] or ['times', k]", "perimeter": "", "area": ""},
                _rec_rect, _solve_rect, ["The length of a rectangular field is 4 m more than its breadth and its perimeter is 48 m. Find its area."]))


# ================================================================ two numbers

def _rec_numbers(text):
    t = T(text)
    if not has(t, "two numbers", "দুইটি সংখ্যা", "দুটি সংখ্যা", "two positive numbers", "consecutive", "ক্রমিক", "a number", "একটি সংখ্যা"):
        return None
    s = near(t, ["sum", "যোগফল", "jogfol", "total"], 25)
    d = near(t, ["difference", "অন্তর", "বিয়োগফল", "ontor"], 25)
    pr = near(t, ["product", "গুণফল", "gunfol"], 25)
    if has(t, "consecutive", "ক্রমিক") and s is not None:
        n = 3 if has(t, "three", "তিনটি", "৩টি") else 2
        step_ = 2 if has(t, "even", "odd", "জোড়", "জোড়", "বিজোড়", "বিজোড়") else 1
        return {"consecutive": n, "sum": s, "step": step_}
    if s is not None and (d is not None or pr is not None):
        return {"sum": s, "difference": d, "product": pr}
    return None


def _solve_numbers(p):
    if "consecutive" in p:
        n, s, st = p["consecutive"], p["sum"], p["step"]
        terms = [x + i * st for i in range(n)]
        a = float(sp.solve(sp.Eq(sum(terms), s), x)[0])
        nums = [a + i * st for i in range(n)]
        steps = [Step(bn(f"সংখ্যাগুলো {', '.join(sp.sstr(t_) for t_ in terms)}"), f"Let the numbers be {', '.join(sp.sstr(t_) for t_ in terms)}"),
                 Step(bn(f"{sp.sstr(sum(terms))} = {f(s)} → x = {f(a)}"), f"{sp.sstr(sum(terms))} = {f(s)} → x = {f(a)}")]
        ans = ", ".join(f(v) for v in nums)
        return R("word_numbers", ans, ans, steps, "প্রথমটি x ধরো।", "Call the first one x.", nums)
    s, d, pr = p["sum"], p.get("difference"), p.get("product")
    steps = [Step(bn(f"ধরি সংখ্যা দুটি x ও y; x + y = {f(s)}"), f"Let the numbers be x and y; x + y = {f(s)}")]
    if d is not None:
        a, b = (s + d) / 2, (s - d) / 2
        steps += [Step(bn(f"x − y = {f(d)}"), f"x − y = {f(d)}"), Step(bn(f"যোগ করে 2x = {f(s + d)} → x = {f(a)}, y = {f(b)}"), f"Add: 2x = {f(s + d)} → x = {f(a)}, y = {f(b)}")]
    else:
        sols = sp.solve(sp.Eq(x * (s - x), pr), x)
        a = float(max(sols)); b = s - a
        steps += [Step(bn(f"xy = {f(pr)} → x({f(s)} − x) = {f(pr)} → x² − {f(s)}x + {f(pr)} = 0"), f"xy = {f(pr)} → x({f(s)} − x) = {f(pr)} → x² − {f(s)}x + {f(pr)} = 0"),
                  Step(bn(f"x = {f(a)}, y = {f(b)}"), f"x = {f(a)}, y = {f(b)}")]
    return R("word_numbers", f"{f(a)} and {f(b)}", f"{f(a)} ও {f(b)}", steps, "শর্তগুলো দুইটি সমীকরণে লেখো।", "Write each condition as an equation.", (a, b))


register(Solver("word_numbers", 5, "সংখ্যা বিষয়ক সমস্যা", "Number problems", {"sum": "", "difference": "", "product": "", "consecutive": "how many consecutive", "step": "1 or 2"},
                _rec_numbers, _solve_numbers, ["The sum of two numbers is 50 and their difference is 10. Find the numbers."]))


# ================================================================ trains

def _rec_train(text):
    t = T(text)
    if not has(t, "train", "ট্রেন", "রেলগাড়ি"):
        return None
    L = re.search(r"(\d+(?:\.\d+)?)\s*(?:m|metres?|meters?|মিটার)\s*(?:long|লম্বা|দীর্ঘ)", t) or re.search(r"(?:long|লম্বা|দৈর্ঘ্য)\D{0,10}?(\d+(?:\.\d+)?)\s*(?:m\b|মিটার)", t)
    v = re.search(r"(\d+(?:\.\d+)?)\s*(?:km/h|km/hr|kmph|km per hour|কিমি/ঘণ্টা|কিমি/ঘন্টা|কিলোমিটার/ঘণ্টা)", t)
    plat = re.search(r"(\d+(?:\.\d+)?)\s*(?:m|metres?|meters?|মিটার)\s*(?:long\s*)?(?:platform|bridge|প্ল্যাটফর্ম|প্লাটফর্ম|সেতু|ব্রিজ)", t) or \
        re.search(r"(?:platform|bridge|প্ল্যাটফর্ম|প্লাটফর্ম|সেতু|ব্রিজ)\D{0,20}?(\d+(?:\.\d+)?)\s*(?:m\b|মিটার)", t)
    tm = re.search(r"(\d+(?:\.\d+)?)\s*(?:seconds?|secs?|s\b|সেকেন্ডে|সেকেন্ড)", t)
    if not L:
        return None
    p = {"length": float(L.group(1)), "speed": float(v.group(1)) if v else None, "extra": float(plat.group(1)) if plat and plat.group(1) != L.group(1) else 0.0, "time": float(tm.group(1)) if tm else None}
    if (p["speed"] is None) == (p["time"] is None):
        return None
    return p


def _solve_train(p):
    d = p["length"] + p["extra"]
    steps = [Step(bn(f"অতিক্রান্ত দূরত্ব = ট্রেনের দৈর্ঘ্য{' + প্ল্যাটফর্ম/সেতু' if p['extra'] else ''} = {f(d)} মিটার"), f"Distance = train length{' + platform/bridge' if p['extra'] else ''} = {f(d)} m")]
    if p["speed"] is not None:
        v = p["speed"] * 1000 / 3600; t = d / v
        steps += [Step(bn(f"বেগ = {f(p['speed'])} × 1000/3600 = {f(v)} মি/সে"), f"Speed = {f(p['speed'])} × 1000/3600 = {f(v)} m/s"), Step(bn(f"সময় = {f(d)} ÷ {f(v)} = {f(t)} সেকেন্ড"), f"Time = {f(d)} ÷ {f(v)} = {f(t)} s")]
        return R("word_train", f"{f(t)} s", f"{f(t)} সেকেন্ড", steps, "পুরো ট্রেনকে পার হতে হয়, তাই ট্রেনের দৈর্ঘ্যও যোগ হয়।", "The whole train must pass, so add the train's own length.", t)
    v = d / p["time"]
    steps.append(Step(bn(f"বেগ = {f(d)} ÷ {f(p['time'])} = {f(v)} মি/সে = {f(v * 3.6)} কিমি/ঘণ্টা"), f"Speed = {f(d)} ÷ {f(p['time'])} = {f(v)} m/s = {f(v * 3.6)} km/h"))
    return R("word_train", f"{f(v * 3.6)} km/h", f"{f(v * 3.6)} কিমি/ঘণ্টা", steps, "", "", v * 3.6)


register(Solver("word_train", 5, "ট্রেন বিষয়ক সমস্যা", "Train problems", {"length": "train length m", "speed": "km/h", "extra": "platform or bridge m", "time": "seconds"},
                _rec_train, _solve_train, ["A train 200 m long runs at 72 km/h. How long will it take to cross a 300 m long bridge?"]))
