"""More problem types found in the NCTB Math 9-10 exercises (Bangla and English versions)."""
import itertools
import math
import re
from fractions import Fraction

import sympy as sp

from .. import llm
from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, bn, clean, has, math_spans, num, numbers, parse, register, show

X = sp.Symbol("x")


def _f(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".")


# ================================================================ generic: prove / show an identity

def _split_conditions(text: str):
    spans = math_spans(text, variables="abcdxyzkmnpqrst")
    eqs = [s for s in spans if s.count("=") == 1 and not s.endswith("=")]
    return eqs


def _rec_prove(text: str):
    if not has(text, "prove", "show that", "প্রমাণ", "দেখাও", "prman", "proman", "dekhao", "verify", "যাচাই"):
        return None
    t = clean(text).lower()
    if "log" in t:
        return None
    trig = bool(re.search(r"sin|cos|tan|cot|sec|cosec", t))
    eqs = [e for e in _split_conditions(text.replace("θ", "a").replace("A", "a") if trig else text)]
    if not eqs:
        return None
    goal = eqs[-1]
    conds = eqs[:-1]
    return {"identity": goal, "given": conds, "trig": trig}


def _trig_parse(e: str):
    e = re.sub(r"(sin|cos|tan|cot|sec|cosec)\s*\^\s*(\d)\s*([a-z])", r"(\1(\3))^\2", e)
    e = re.sub(r"(sin|cos|tan|cot|sec|cosec)\s*([a-z])\b", r"\1(\2)", e)
    return parse(e, "abcdxyz")


def _solve_prove(p: dict) -> Result:
    L, R = p["identity"].split("=", 1)
    P = _trig_parse if p.get("trig") else (lambda e: parse(e, "abcdxyzkmnpqrst"))
    lhs, rhs = P(L), P(R)
    pretty = lambda e: re.sub(r"\s+", " ", e.strip()).replace("^2", "²").replace("^3", "³").replace("*", "")
    steps = [Step(bn(f"প্রমাণ করতে হবে: {pretty(L)} = {pretty(R)}"), f"To prove: {pretty(L)} = {pretty(R)}")]
    subs = {}
    for g in p.get("given") or []:
        gl, gr = g.split("=", 1)
        G = sp.Eq(P(gl), P(gr))
        steps.append(Step(bn(f"দেওয়া আছে: {show(G.lhs)} = {show(G.rhs)}"), f"Given: {show(G.lhs)} = {show(G.rhs)}"))
        free = sorted(G.free_symbols, key=str)
        if free:
            sol = sp.solve(G, free[-1], dict=True)
            if sol:
                subs.update(sol[0])
    if p.get("trig"):
        diff = sp.simplify(sp.trigsimp((lhs - rhs).subs(subs)))
        if diff != 0:
            a = list((lhs - rhs).free_symbols)
            ok = a and all(abs(complex((lhs - rhs).subs(subs).subs(a[0], v).evalf())) < 1e-9 for v in (0.3, 0.7, 1.1))
        else:
            ok = True
        steps += [Step("sin²A + cos²A = 1, sec²A = 1 + tan²A, cosec²A = 1 + cot²A ব্যবহার করি।",
                       "Use sin²A + cos²A = 1, sec²A = 1 + tan²A, cosec²A = 1 + cot²A."),
                  Step(bn(f"বামপক্ষ সরল করে: {show(sp.trigsimp(lhs.subs(subs)))}"), f"Simplifying the left side: {show(sp.trigsimp(lhs.subs(subs)))}"),
                  Step(bn(f"ডানপক্ষ সরল করে: {show(sp.trigsimp(rhs.subs(subs)))}"), f"Simplifying the right side: {show(sp.trigsimp(rhs.subs(subs)))}")]
    else:
        diff = sp.simplify(sp.expand((lhs - rhs).subs(subs)))
        ok = diff == 0
        if not ok and subs == {} and p.get("given"):
            ok = False
        steps += [Step(bn(f"বামপক্ষ = {show(sp.factor(sp.simplify(lhs.subs(subs))))}"), f"Left side = {show(sp.factor(sp.simplify(lhs.subs(subs))))}"),
                  Step(bn(f"ডানপক্ষ = {show(sp.factor(sp.simplify(rhs.subs(subs))))}"), f"Right side = {show(sp.factor(sp.simplify(rhs.subs(subs))))}")]
    if not ok:
        raise ValueError("identity not true as read")
    steps.append(Step("∴ বামপক্ষ = ডানপক্ষ (প্রমাণিত)", "∴ Left side = right side (proved)"))
    return Result("prove_identity", "Proved", "প্রমাণিত", steps, "এক পক্ষকে সূত্র দিয়ে সরল করে অন্য পক্ষে পৌঁছাও।",
                  "Simplify one side with identities until it matches the other.", True)


register(Solver("prove_identity", 3, "অভেদ প্রমাণ (বীজগণিত ও ত্রিকোণমিতি)", "Prove an identity (algebra or trigonometry)",
                {"identity": "the equation to prove", "given": "list of given conditions", "trig": "true if it has sin/cos/..."},
                _rec_prove, _solve_prove, ["Prove that (a+b)^2 - (a-b)^2 = 4ab", "প্রমাণ কর: (1 - sin^2 A) sec^2 A = 1"]))


# ================================================================ arithmetic expression

def _rec_arith(text: str):
    if "|" in text or "∣" in text:
        return None
    if has(text, "বর্গমিটার", "বর্গ সেমি", "বর্গসেমি", "বর্গ মিটার", "বর্গ একক", "ক্ষেত্রফল", "ত্রিভুজ", "চতুর্ভুজ",
           "সামান্তরিক", "আয়তক্ষেত্র", "বর্গক্ষেত্র", "বাক্স", "বৃত্ত", "আপেক্ষিক পারমাণবিক", "পারমাণবিক ভর",
           "আণবিক ভর", "পরমাণু", "অণু", "মোল", "মোলার", "ধারা", "অনুপাত", "সমীকরণ", "অমূলদ", "irrational",
           "simultaneous", "fraction", "velocity", "acceleration", "mass", "force", "pressure", "temperature",
           "triangle", "area", "perimeter", "volume", "surface", "quantity", "symbol", "unit", "atomic"):
        return None
    spans = math_spans(text, variables="")
    if not spans:
        return None
    s = max(spans, key=len)
    if len(text) > 90 and len(s) < len(text) * 0.25:
        return None
    if re.search(r"[a-z]", s.replace("sqrt", "")) or not re.search(r"[*/^+\-]", s) or "=" in s:
        return None
    if len(re.findall(r"\d+(?:\.\d+)?", s)) < 2:
        return None
    return {"expression": s}


def _solve_arith(p: dict) -> Result:
    e = parse(p["expression"], "")
    v = sp.nsimplify(e, rational=True)
    if v.is_Rational and v.q > 10000:
        v = sp.Float(e, 8)
    steps = [Step(bn(f"রাশি: {p['expression']}"), f"Expression: {p['expression']}")]
    pat = re.fullmatch(r"\s*([\d.]+)\s*\*\s*\1\s*\+\s*2\s*\*\s*\1\s*\*\s*([\d.]+)\s*\+\s*\2\s*\*\s*\2\s*", clean(p["expression"]))
    if pat:
        a, b = pat.groups()
        steps.append(Step(bn(f"a = {a}, b = {b} ধরলে রাশিটি a² + 2ab + b² = (a + b)²"), f"With a = {a}, b = {b} this is a² + 2ab + b² = (a + b)²"))
        steps.append(Step(bn(f"= ({a} + {b})² = {show(sp.nsimplify(float(a) + float(b)))}²"), f"= ({a} + {b})² = {show(sp.nsimplify(float(a) + float(b)))}²"))
    steps.append(Step(bn(f"= {num(v)}"), f"= {num(v)}"))
    return Result("arithmetic", num(v), bn(num(v)), steps, "গুণ-ভাগ আগে, যোগ-বিয়োগ পরে। কোনো সূত্রে ফেলা যায় কি না দেখো।",
                  "Multiply and divide before adding. See if a formula fits.", v)


register(Solver("arithmetic", 1, "সংখ্যার হিসাব", "Arithmetic", {"expression": "a numeric expression"}, _rec_arith, _solve_arith,
                ["6.35 × 6.35 + 2 × 6.35 × 3.65 + 3.65 × 3.65"]))


# ================================================================ Ch 1: prove a root is irrational

def _rec_irrational(text: str):
    if not has(text, "irrational", "অমূলদ", "omuldo"):
        return None
    if not has(text, "prove", "show", "প্রমাণ", "দেখাও"):
        return None
    m = re.search(r"(?:√|sqrt|v)\s*\(?(\d+)\)?", to_ascii_digits(text), re.I)
    return {"n": int(m.group(1))} if m else None


def _solve_irrational(p: dict) -> Result:
    n = p["n"]
    r = math.isqrt(n)
    if r * r == n:
        return Result("prove_irrational", f"√{n} = {r} is rational", bn(f"√{n} = {r}, এটি মূলদ"), [Step(bn(f"√{n} = {r}, যা একটি পূর্ণসংখ্যা, তাই মূলদ।"), f"√{n} = {r}, a whole number, so it is rational.")], "", "", False)
    f = sp.factorint(n)
    q = next(pr for pr, e in f.items() if e % 2 == 1)
    steps = [
        Step(bn(f"ধরি √{n} মূলদ। তাহলে √{n} = p/q, যেখানে p, q সহমৌলিক পূর্ণসংখ্যা এবং q ≠ 0।"), f"Suppose √{n} is rational: √{n} = p/q with p, q coprime integers, q ≠ 0."),
        Step(bn(f"বর্গ করে: {n} = p²/q², অর্থাৎ p² = {n}q²।"), f"Squaring: {n} = p²/q², so p² = {n}q²."),
        Step(bn(f"{n} এর মৌলিক উৎপাদক {q} বিজোড় ঘাতে আছে। p² এ প্রতিটি মৌলিক উৎপাদক জোড় ঘাতে থাকে, তাই {q} দ্বারা p বিভাজ্য।"),
             f"The prime {q} divides {n} an odd number of times. In p² every prime appears an even number of times, so {q} divides p."),
        Step(bn(f"ধরি p = {q}k। তাহলে {q*q}k² = {n}q², ফলে {q} দ্বারা q ও বিভাজ্য।"), f"Let p = {q}k. Then {q*q}k² = {n}q², so {q} also divides q."),
        Step(bn(f"তাহলে p ও q দুটোই {q} দ্বারা বিভাজ্য, যা p, q সহমৌলিক হওয়ার বিরোধী।"), f"So {q} divides both p and q, contradicting that they are coprime."),
        Step(bn(f"∴ √{n} একটি অমূলদ সংখ্যা।"), f"∴ √{n} is irrational."),
    ]
    return Result("prove_irrational", f"√{n} is irrational", bn(f"√{n} অমূলদ"), steps, "বিপরীত ধরে নাও: √n = p/q, তারপর বর্গ করো।",
                  "Assume the opposite, √n = p/q, then square both sides.", True)


register(Solver("prove_irrational", 1, "অমূলদ সংখ্যা প্রমাণ", "Prove a square root is irrational", {"n": "the number under the root"},
                _rec_irrational, _solve_irrational, ["Prove that √5 is irrational", "প্রমাণ কর যে √১০ একটি অমূলদ সংখ্যা"]))


# ================================================================ Ch 1: square root to decimal places

def _rec_sqrt_approx(text: str):
    if not has(text, "decimal place", "দশমিক", "approximate", "আসন্ন", "square root", "বর্গমূল"):
        return None
    if re.search(r"\d\s*[+-]\s*\d*\s*i(?![a-z])|\b\d*\s*i(?![a-z])", to_ascii_digits(text).lower()):
        return None
    t = to_ascii_digits(text)
    m = re.search(r"(?:√|sqrt|square root of|বর্গমূল)\s*\(?(\d+(?:\.\d+)?)\)?", t) or re.search(r"(\d+(?:\.\d+)?)\s*(?:এর|er)\s*বর্গমূল", t)
    if not m:
        return None
    d = re.search(r"(\d)\s*(?:decimal|দশমিক|ঘর)", t)
    return {"n": float(m.group(1)), "places": int(d.group(1)) if d else 3}


def _solve_sqrt_approx(p: dict) -> Result:
    n, k = p["n"], p["places"]
    v = math.sqrt(n)
    steps = [Step(bn(f"√{_f(n)} = {v:.{k + 2}f}..."), f"√{_f(n)} = {v:.{k + 2}f}..."),
             Step(bn(f"{k} দশমিক স্থান পর্যন্ত আসন্ন মান (পরের অঙ্ক ৫ বা বেশি হলে আগেরটি ১ বাড়ে): {v:.{k}f}"),
                  f"Rounded to {k} decimal places (round up if the next digit is 5 or more): {v:.{k}f}")]
    return Result("sqrt_approx", f"{v:.{k}f}", bn(f"{v:.{k}f}"), steps, "যত ঘর চাই তার এক ঘর বেশি বের করে আসন্ন করো।",
                  "Work out one digit more than needed, then round.", round(v, k))


register(Solver("sqrt_approx", 1, "বর্গমূলের আসন্ন মান", "Approximate square roots", {"n": "number", "places": "decimal places"},
                _rec_sqrt_approx, _solve_sqrt_approx, ["Find √12 correct to 3 decimal places"]))


# ================================================================ Ch 1: arithmetic with recurring decimals

RECUR = re.compile(r"(\d+)\.(\d*?)\((\d+)\)|(\d+)\.(\d*?)((?:\ḋ)+)")


def _recur_to_frac(m) -> Fraction:
    if m.group(1) is not None:
        i, a, r = m.group(1), m.group(2), m.group(3)
    else:
        i, a, r = m.group(4), m.group(5), m.group(6).replace("̇", "")
    return Fraction(int(i + a + r) - int(i + a or "0"), int("9" * len(r) + "0" * len(a)))


def _frac_to_recurring(fr: Fraction) -> str:
    n, d = fr.numerator, fr.denominator
    sign = "-" if n < 0 else ""
    n = abs(n)
    i, rem = divmod(n, d)
    digits, seen = "", {}
    while rem and rem not in seen:
        seen[rem] = len(digits)
        rem *= 10
        digits += str(rem // d)
        rem %= d
    if not rem:
        return f"{sign}{i}" + (f".{digits}" if digits else "")
    s = seen[rem]
    return f"{sign}{i}.{digits[:s]}({digits[s:]})"


def _rec_recur_arith(text: str):
    t = to_ascii_digits(text)
    ms = list(RECUR.finditer(t))
    if len(ms) < 2 and not (ms and re.search(r"[+\-×*÷/]", t)):
        return None
    expr = t
    for m in reversed(ms):
        expr = expr[:m.start()] + f"({_recur_to_frac(m)})" + expr[m.end():]
    spans = [s for s in math_spans(expr, variables="") if re.search(r"[+\-*/]", s)]
    return {"expression": max(spans, key=len).rstrip("= ?"), "original": text} if spans else None


def _solve_recur_arith(p: dict) -> Result:
    e = parse(p["expression"], "")
    v = sp.nsimplify(e)
    fr = Fraction(int(v.p), int(v.q))
    steps = [Step("প্রতিটি আবৃত্ত দশমিককে সাধারণ ভগ্নাংশে রূপান্তর করি।", "Convert each recurring decimal to a fraction."),
             Step(bn(f"রাশি: {show(parse(p['expression'], ''))} → {p['expression']}"), f"Expression in fractions: {p['expression']}"),
             Step(bn(f"হিসাব করে: {fr.numerator}/{fr.denominator}"), f"Work it out: {fr.numerator}/{fr.denominator}"),
             Step(bn(f"আবার দশমিকে: {_frac_to_recurring(fr)} (বন্ধনীর অঙ্কগুলো আবৃত্ত)"), f"Back to a decimal: {_frac_to_recurring(fr)} (digits in brackets repeat)")]
    ans = _frac_to_recurring(fr)
    return Result("recurring_arithmetic", ans, bn(ans), steps, "আগে আবৃত্ত দশমিকগুলো ভগ্নাংশে নাও।", "Turn the recurring decimals into fractions first.", fr)


register(Solver("recurring_arithmetic", 1, "আবৃত্ত দশমিকের যোগ-বিয়োগ-গুণ-ভাগ", "Operations with recurring decimals",
                {"expression": "expression with fractions"}, _rec_recur_arith, _solve_recur_arith, ["0.(3) + 0.1(6)", "2.(4) × 0.(5)"]))


# ================================================================ Ch 2: Venn diagram counts

def _rec_venn(text: str):
    low = to_ascii_digits(text).lower()
    if not (has(text, "both", "উভয়", "উভয়", "duitai", "ubhoy") or has(text, "neither", "কোনোটিই", "konotai na")):
        return None
    nums = [int(n) for n in re.findall(r"\d+", low)]
    if len(nums) < 3:
        return None
    total = None
    m = re.search(r"(\d+)\s*(?:জন\s*)?(?:শিক্ষার্থী|ছাত্র|লোক|ব্যক্তি|মানুষ|students|people|persons|pupils|boys|girls)", low)
    if m:
        total = int(m.group(1))
    failed = re.search(r"(\d+)\s*(?:%\s*)?(?:জন\s*)?(?:students?\s+)?(?:failed|fail)\s+in\s+both|(\d+)\s*(?:%\s*)?জন\s*উভয়\s*(?:বিষয়ে)?\s*(?:ফেল|অকৃতকার্য)", low)
    if failed:
        low = low[:failed.start()] + f" {failed.group(1) or failed.group(2)} neither " + low[failed.end():]
    both = re.search(r"(\d+)\s*(?:%\s*)?(?:জন\s*)?(?:[a-z]+\s+){0,3}(?:both|উভয়|উভয়)|(?:both|উভয়|উভয়)\D{0,25}?(\d+)", low)
    neither = re.search(r"(\d+)\s*(?:%\s*)?(?:জন\s*)?(?:[a-z]+\s+){0,3}(?:neither|কোনোটিই)|(?:neither|কোনোটিই)\D{0,25}?(\d+)", low)
    used = set()
    out = {"total": total, "both": None, "neither": None}
    if both:
        out["both"] = int(both.group(1) or both.group(2)); used.add(out["both"])
    if neither:
        out["neither"] = int(neither.group(1) or neither.group(2)); used.add(out["neither"])
    rest = [n for n in nums if n != total and n not in used]
    if len(rest) < 2:
        return None
    out["a"], out["b"] = rest[0], rest[1]
    out["percent"] = "%" in low
    return out


def _solve_venn(p: dict) -> Result:
    a, b, both, neither, total = p["a"], p["b"], p.get("both"), p.get("neither"), p.get("total")
    if p.get("percent") and total is None:
        total = 100
    steps = [Step("n(A ∪ B) = n(A) + n(B) − n(A ∩ B)", "n(A ∪ B) = n(A) + n(B) − n(A ∩ B)")]
    ans = {}
    if both is None:
        union = total - (neither or 0)
        both = a + b - union
        steps.append(Step(bn(f"অন্তত একটি পছন্দ/পাস = {total} − {neither or 0} = {union}"), f"At least one = {total} − {neither or 0} = {union}"))
        steps.append(Step(bn(f"উভয় = {a} + {b} − {union} = {both}"), f"Both = {a} + {b} − {union} = {both}"))
        ans["both"] = both
    else:
        union = a + b - both
        steps.append(Step(bn(f"অন্তত একটি = {a} + {b} − {both} = {union}"), f"At least one = {a} + {b} − {both} = {union}"))
        ans["at_least_one"] = union
        if total is not None:
            neither = total - union
            steps.append(Step(bn(f"কোনোটিই নয় = {total} − {union} = {neither}"), f"Neither = {total} − {union} = {neither}"))
            ans["neither"] = neither
    only_a, only_b = a - both, b - both
    steps.append(Step(bn(f"শুধু প্রথমটি = {a} − {both} = {only_a}, শুধু দ্বিতীয়টি = {b} − {both} = {only_b}"),
                      f"Only the first = {a} − {both} = {only_a}, only the second = {b} − {both} = {only_b}"))
    ans.update(only_first=only_a, only_second=only_b)
    if any(v < 0 for v in ans.values()) or both < 0:
        raise ValueError("numbers read wrongly")
    BN = {"both": "উভয়", "at_least_one": "অন্তত একটি", "neither": "কোনোটিই নয়", "only_first": "শুধু প্রথমটি", "only_second": "শুধু দ্বিতীয়টি"}
    txt = ", ".join(f"{k.replace('_', ' ')} = {v}" for k, v in ans.items())
    txt_bn = ", ".join(f"{BN[k]} = {v}" for k, v in ans.items())
    from .. import figures
    fig = figures.venn_diagram(only_a, both, only_b, neither=neither, total=total, a_total=a, b_total=b)
    return Result("venn_count", txt, bn(txt_bn), steps, "ভেনচিত্র আঁকো: উভয়ের সংখ্যা মাঝখানে বসাও।", "Draw a Venn diagram and put 'both' in the middle first.", ans, {"figure": fig})


register(Solver("venn_count", 2, "ভেনচিত্রে গণনা", "Counting with Venn diagrams", {"total": "total (optional)", "a": "first set size", "b": "second set size",
                "both": "in both (optional)", "neither": "in neither (optional)"}, _rec_venn, _solve_venn,
                ["Of 30 students, 20 like football and 15 like cricket. 10 like both. How many like neither?"]))


# ================================================================ Ch 2: functions, Cartesian product, relations

def _rec_function(text: str):
    if re.search(r"[<≤>≥|]", text):
        return None
    t = clean(text)
    m = re.search(r"f\s*\(\s*x\s*\)\s*=\s*([0-9x+\-*/^(). ]+?)(?:,|;|হলে|hole|then|find|$|\n|\s{2})", t)
    if not m:
        return None
    asks = re.findall(r"f\s*\(\s*(-?[0-9./]+|[a-z])\s*\)", t[m.end():])
    zero = bool(re.search(r"f\s*\(\s*x\s*\)\s*=\s*0", t[m.end():])) or has(text, "f(x) = 0", "f(x)=0")
    return {"f": m.group(1).strip(), "at": asks, "zero": zero}


def _solve_function(p: dict) -> Result:
    f = parse(p["f"], "x")
    steps = [Step(bn(f"f(x) = {show(f)}"), f"f(x) = {show(f)}")]
    ans = []
    for a in p.get("at") or []:
        if re.fullmatch(r"[a-z]", a):
            continue
        v = sp.nsimplify(f.subs(X, sp.nsimplify(a)))
        steps.append(Step(bn(f"f({a}) = {show(f.subs(X, sp.Symbol(a)))} এ x = {a} বসিয়ে = {num(v)}"), f"f({a}): put x = {a} → {num(v)}"))
        ans.append(f"f({a}) = {num(v)}")
    if p.get("zero") or not ans:
        roots = [r for r in sp.solve(sp.Eq(f, 0), X) if r.is_real]
        if roots:
            steps.append(Step(bn(f"f(x) = 0 সমাধান করে x = {', '.join(show(r) for r in roots)}"), f"Solve f(x) = 0: x = {', '.join(show(r) for r in roots)}"))
            ans.append("x = " + ", ".join(show(r) for r in roots))
    if not ans:
        raise ValueError("nothing asked")
    txt = "; ".join(ans)
    return Result("function_value", txt, bn(txt), steps, "x এর জায়গায় সংখ্যাটা বসাও।", "Replace x with the number.", ans)


register(Solver("function_value", 2, "ফাংশনের মান", "Value of a function", {"f": "f(x) expression", "at": "list of x values", "zero": "true to solve f(x)=0"},
                _rec_function, _solve_function, ["f(x) = x^3 - 6x^2 + 11x - 6 hole f(2) ar f(x) = 0 er man", "If f(x) = 2x + 3, find f(-1)"]))


def _rec_cartesian(text: str):
    if not re.search(r"[A-Z]\s*[×xX]\s*[A-Z]", to_ascii_digits(text)) or "{" not in text:
        return None
    sets = dict(re.findall(r"\b([A-Z])\s*=\s*\{([^}]*)\}", to_ascii_digits(text)))
    m = re.search(r"([A-Z])\s*[×xX]\s*([A-Z])", to_ascii_digits(text).replace("{", " "))
    pairs = re.findall(r"([A-Z])\s*[×xX]\s*([A-Z])", to_ascii_digits(text))
    pairs = [(a, b) for a, b in pairs if a in sets and b in sets]
    if not pairs:
        return None
    return {"sets": {k: [s.strip() for s in v.split(",") if s.strip()] for k, v in sets.items()}, "products": pairs}


def _solve_cartesian(p: dict) -> Result:
    steps, ans = [], []
    for a, b in p["products"]:
        A, B = p["sets"][a], p["sets"][b]
        prod = [f"({x}, {y})" for x in A for y in B]
        steps.append(Step(bn(f"{a} × {b} = {{{', '.join(prod)}}}"), f"{a} × {b} = {{{', '.join(prod)}}}"))
        steps.append(Step(bn(f"উপাদান সংখ্যা = {len(A)} × {len(B)} = {len(prod)}"), f"Number of elements = {len(A)} × {len(B)} = {len(prod)}"))
        ans.append(f"{a}×{b} has {len(prod)} pairs")
    txt = "; ".join(ans)
    return Result("cartesian_product", txt, bn(txt), steps, "প্রথম সেটের প্রতিটি উপাদানের সাথে দ্বিতীয় সেটের প্রতিটি উপাদান জোড়া বানাও।",
                  "Pair every element of the first set with every element of the second.", ans)


register(Solver("cartesian_product", 2, "কার্তেসীয় গুণজ", "Cartesian product", {"sets": "dict name->elements", "products": "list of [A, B]"},
                _rec_cartesian, _solve_cartesian, ["A = {2,3,4}, B = {1,2}; find A × B"]))


def _rec_relation(text: str):
    t = to_ascii_digits(text)
    m = re.search(r"\{\s*\(\s*x\s*,\s*y\s*\)\s*:([^}]*)\}", t)
    base = re.search(r"\b([A-Z])\s*=\s*\{([^}(]*)\}", t)
    if m and base:
        cond = m.group(1)
        rel = re.search(r"([0-9xy+\-*/^ ]+=[0-9xy+\-*/^ ]+)", cond.split("and")[-1] if "and" in cond else cond)
        if rel:
            return {"rule": rel.group(1).strip(), "set": [s.strip() for s in base.group(2).split(",") if s.strip()]}
    pairs = re.findall(r"\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", t)
    if len(pairs) >= 2 and has(text, "domain", "range", "ডোমেন", "রেঞ্জ"):
        return {"pairs": [[int(a), int(b)] for a, b in pairs]}
    return None


def _solve_relation(p: dict) -> Result:
    steps = []
    if "rule" in p:
        A = [sp.nsimplify(v) for v in p["set"]]
        L, R = p["rule"].split("=")
        x, y = sp.symbols("x y")
        eq = parse(L, "xy") - parse(R, "xy")
        pairs = [(a, b) for a in A for b in A if sp.simplify(eq.subs({x: a, y: b})) == 0]
        steps.append(Step(bn(f"A এর প্রতিটি x, y নিয়ে {p['rule']} শর্ত মেলাই।"), f"Check every x, y in A against {p['rule']}."))
    else:
        pairs = [tuple(pp) for pp in p["pairs"]]
    rel = "{" + ", ".join(f"({show(a)}, {show(b)})" for a, b in pairs) + "}"
    dom = "{" + ", ".join(show(v) for v in sorted({a for a, _ in pairs})) + "}"
    rng = "{" + ", ".join(show(v) for v in sorted({b for _, b in pairs})) + "}"
    steps += [Step(bn(f"অন্বয় (তালিকা পদ্ধতিতে) = {rel}"), f"Relation (tabular) = {rel}"),
              Step(bn(f"ডোমেন = প্রথম উপাদানগুলো = {dom}"), f"Domain = first elements = {dom}"),
              Step(bn(f"রেঞ্জ = দ্বিতীয় উপাদানগুলো = {rng}"), f"Range = second elements = {rng}")]
    txt = f"relation {rel}; domain {dom}; range {rng}"
    return Result("relation_domain_range", txt, bn(f"অন্বয় {rel}; ডোমেন {dom}; রেঞ্জ {rng}"), steps, "ডোমেন হলো জোড়ের প্রথম উপাদান, রেঞ্জ দ্বিতীয়।",
                  "Domain = first elements of the pairs, range = second elements.", pairs)


register(Solver("relation_domain_range", 2, "অন্বয়, ডোমেন ও রেঞ্জ", "Relations, domain and range", {"rule": "e.g. 'y - x = 1'", "set": "elements of A", "pairs": "or a list of pairs"},
                _rec_relation, _solve_relation, ["S = {(x, y): x, y ∈ A and y - x = 1}, A = {-3, -2, -1, 0}"]))


def _rec_set_builder(text: str):
    t = to_ascii_digits(text).replace("∈", " in ")
    m = re.search(r"\{\s*x\s*in\s*([NZ])\s*:\s*([^}]*)\}", t)
    return {"universe": m.group(1), "condition": m.group(2)} if m else None


def _solve_set_builder(p: dict) -> Result:
    cond = clean(p["condition"]).lower()
    for w, o in (("is less than or equal to", "<="), ("is greater than or equal to", ">="), ("is less than", "<"), ("is greater than", ">"),
                 ("less than", "<"), ("greater than", ">"), ("≤", "<="), ("≥", ">=")):
        cond = cond.replace(w, o)
    cond = cond.replace("and", "&").replace(" ", "")
    parts = [c for c in re.split(r"&|,", cond) if c]
    rng = range(1, 200) if p["universe"] == "N" else range(-200, 200)
    x = sp.Symbol("x")
    keep = []
    for v in rng:
        ok = True
        for c in parts:
            m = re.match(r"(.+?)(<=|>=|<|>|=)(.+)", c)
            if not m:
                raise ValueError("condition not understood")
            lv = parse(m.group(1), "x").subs(x, v); rv = parse(m.group(3), "x").subs(x, v)
            ok = {"<": lv < rv, ">": lv > rv, "<=": lv <= rv, ">=": lv >= rv, "=": lv == rv}[m.group(2)]
            if not ok:
                break
        if ok:
            keep.append(v)
    if len(keep) > 60:
        raise ValueError("set too large to list")
    s = "{" + ", ".join(map(str, keep)) + "}"
    steps = [Step(bn(f"{'স্বাভাবিক সংখ্যা' if p['universe'] == 'N' else 'পূর্ণসংখ্যা'} থেকে শর্ত মেলে এমন x খুঁজি: {p['condition']}"),
                  f"Find the {'natural numbers' if p['universe'] == 'N' else 'integers'} x with {p['condition']}"),
             Step(bn(f"তালিকা পদ্ধতিতে: {s}"), f"Tabular form: {s}")]
    return Result("set_builder", s, bn(s), steps, "ছোট সংখ্যা থেকে একটা একটা করে শর্ত মিলিয়ে দেখো।", "Try numbers one by one against the condition.", keep)


register(Solver("set_builder", 2, "সেট গঠন পদ্ধতি থেকে তালিকা", "Set-builder to tabular form", {"universe": "N or Z", "condition": "e.g. 'x^2 > 9 and x^3 < 130'"},
                _rec_set_builder, _solve_set_builder, ["{x ∈ N : x^2 > 9 and x^3 < 130} কে তালিকা পদ্ধতিতে প্রকাশ কর"]))


def _alg_spans(text: str):
    """Algebraic fragments with a letter, minus trailing English words and units."""
    out = []
    for sp_ in math_spans(text):
        sp_ = re.sub(r"(\s+[a-z]{2,})+\s*$", "", sp_.strip())
        if re.search(r"[a-z]", re.sub(r"\b(cm|m|km|mm)\b", "", sp_)) and "=" not in sp_:
            out.append(sp_)
    return out


# ================================================================ Ch 3: expand with formulae, simplify, difference of squares, remainder

def _rec_expand(text: str):
    if not has(text, "square of", "cube of", "বর্গ নির্ণয়", "ঘন নির্ণয়", "expand", "বিস্তার", "সূত্রের সাহায্যে", "with the help of the formula"):
        return None
    if has(text, "diagonal", "কর্ণ", "side", "বাহু", "volume", "আয়তন", "area", "ক্ষেত্রফল"):
        return None
    spans = _alg_spans(text)
    if not spans:
        return None
    power = 3 if has(text, "cube", "ঘন") else 2
    e = max(spans, key=len)
    if not re.search(r"\^\s*\d", e):
        e = f"({e})^{power}"
    return {"expression": e}


def _solve_expand(p: dict) -> Result:
    e = parse(p["expression"])
    ex = sp.expand(e)
    steps = [Step(bn(f"রাশি: {show(e)}"), f"Expression: {show(e)}")]
    if isinstance(e, sp.Pow) and e.exp in (2, 3):
        terms = sp.Add.make_args(e.base)
        if len(terms) == 2:
            f = {2: "(a + b)² = a² + 2ab + b²", 3: "(a + b)³ = a³ + 3a²b + 3ab² + b³"}[int(e.exp)]
        elif len(terms) == 3 and e.exp == 2:
            f = "(a + b + c)² = a² + b² + c² + 2ab + 2bc + 2ca"
        else:
            f = None
        if f:
            steps.append(Step(f"সূত্র: {f}", f"Formula: {f}"))
            steps.append(Step(bn("এখানে " + ", ".join(f"{'abc'[i]} = {show(t)}" for i, t in enumerate(terms))),
                              "Here " + ", ".join(f"{'abc'[i]} = {show(t)}" for i, t in enumerate(terms))))
    steps.append(Step(bn(f"= {show(ex)}"), f"= {show(ex)}"))
    return Result("expand", show(ex), bn(show(ex)), steps, "কোন সূত্রটা খাটে, আর a, b কী, সেটা আগে লেখো।", "Write which formula fits and what a and b are.", ex)


register(Solver("expand", 3, "সূত্রের সাহায্যে বর্গ ও ঘন", "Squares and cubes with formulae", {"expression": "e.g. '(2a + 3b)^2'"},
                _rec_expand, _solve_expand, ["Find the square of 2a + 3b with the help of the formula", "সূত্রের সাহায্যে ঘন নির্ণয় কর: 2x - 3y"]))


def _rec_alg_simplify(text: str):
    if not has(text, "simplify", "সরল", "shorol"):
        return None
    spans = _alg_spans(text)
    return {"expression": max(spans, key=len)} if spans else None


def _solve_alg_simplify(p: dict) -> Result:
    e = parse(p["expression"])
    cands = [sp.expand(e), sp.factor(e), sp.simplify(e)]
    best = min(cands, key=lambda c: (sp.count_ops(c), len(str(c))))
    steps = [Step(bn(f"রাশি: {show(e)}"), f"Expression: {show(e)}")]
    s = p["expression"].replace(" ", "")
    m = re.fullmatch(r"\((.+)\)\^2\+2\((.+)\)\((.+)\)\+\((.+)\)\^2", s)
    if m and m.group(1) == m.group(2) and m.group(3) == m.group(4):
        steps.append(Step(bn(f"a = {m.group(1)}, b = {m.group(3)} ধরলে রাশিটি a² + 2ab + b² = (a + b)²"), f"With a = {m.group(1)}, b = {m.group(3)}: a² + 2ab + b² = (a + b)²"))
    m = re.fullmatch(r"\((.+)\)\^2-2\((.+)\)\((.+)\)\+\((.+)\)\^2", s)
    if m and m.group(1) == m.group(2) and m.group(3) == m.group(4):
        steps.append(Step(bn(f"a = {m.group(1)}, b = {m.group(3)} ধরলে রাশিটি a² − 2ab + b² = (a − b)²"), f"With a = {m.group(1)}, b = {m.group(3)}: a² − 2ab + b² = (a − b)²"))
    steps.append(Step(bn(f"সরল করে: {show(best)}"), f"Simplified: {show(best)}"))
    return Result("algebraic_simplify", show(best), bn(show(best)), steps, "রাশিটা কোনো সূত্রের আকারে আছে কি না দেখো: a² ± 2ab + b²?",
                  "Check whether it has the shape of a formula, like a² ± 2ab + b².", best)


register(Solver("algebraic_simplify", 3, "বীজগাণিতিক রাশি সরলীকরণ", "Simplify algebraic expressions", {"expression": "the expression"},
                _rec_alg_simplify, _solve_alg_simplify, ["Simplify: (4x + 3y)^2 + 2(4x + 3y)(4x - 3y) + (4x - 3y)^2"]))


def _rec_diff_squares(text: str):
    if not has(text, "difference of two squares", "দুইটি বর্গের অন্তর", "দুইটি বর্গের বিয়োগফল", "বর্গের অন্তররূপে"):
        return None
    spans = _alg_spans(text)
    return {"expression": max(spans, key=len)} if spans else None


def _solve_diff_squares(p: dict) -> Result:
    raw = p["expression"].replace(" ", "")
    m = re.fullmatch(r"\((.+)\)\((.+)\)", raw)
    if m:
        A, B = parse(m.group(1)), parse(m.group(2))
        s, d = sp.expand((A + B) / 2), sp.expand((A - B) / 2)
        steps = [Step("সূত্র: ab = ((a + b)/2)² − ((a − b)/2)²", "Formula: ab = ((a + b)/2)² − ((a − b)/2)²"),
                 Step(bn(f"a = {show(A)}, b = {show(B)}"), f"a = {show(A)}, b = {show(B)}")]
    else:
        e = sp.expand(parse(p["expression"]))
        v = sorted(e.free_symbols, key=str)[0]
        a, b, c = sp.Poly(e, v).all_coeffs()
        if a != 1:
            raise ValueError("leading coefficient must be 1")
        s, d = v + b / 2, sp.sqrt(sp.nsimplify((b / 2) ** 2 - c))
        steps = [Step(bn(f"পূর্ণবর্গ বানাই: {show(e)} = ({show(s)})² − {show(sp.nsimplify((b / 2) ** 2 - c))}"),
                      f"Complete the square: {show(e)} = ({show(s)})² − {show(sp.nsimplify((b / 2) ** 2 - c))}")]
    ans = f"({show(s)})² − ({show(d)})²"
    steps.append(Step(bn(f"= {ans}"), f"= {ans}"))
    return Result("difference_of_squares", ans, bn(ans), steps, "পূর্ণবর্গ বানাও, অথবা ab = ((a+b)/2)² − ((a−b)/2)² ব্যবহার করো।",
                  "Complete the square, or use ab = ((a+b)/2)² − ((a−b)/2)².", ans)


register(Solver("difference_of_squares", 3, "দুইটি বর্গের অন্তররূপে প্রকাশ", "Write as a difference of two squares", {"expression": "e.g. 'x^2 + 10x + 24' or '(a + 2b)(3a + 2c)'"},
                _rec_diff_squares, _solve_diff_squares, ["Express x^2 + 10x + 24 as the difference of two squares"]))


def _rec_remainder(text: str):
    if not has(text, "remainder", "ভাগশেষ", "vagshesh", "factor of", "এর উৎপাদক হয়", "এর একটি উৎপাদক"):
        return None
    t = clean(text).lower()
    div = re.search(r"\(\s*x\s*([+\-])\s*(\d+(?:\.\d+)?)\s*\)", t)
    polys = [s for s in math_spans(text, variables="xk") if "x" in s and "^" in s]
    if not div or not polys:
        return None
    a = float(div.group(2)) * (1 if div.group(1) == "-" else -1)
    return {"polynomial": max(polys, key=len).split("=")[-1], "a": a}


def _solve_remainder(p: dict) -> Result:
    f = parse(p["polynomial"], "xk")
    a = sp.nsimplify(p["a"])
    k = sp.Symbol("k")
    val = sp.expand(f.subs(X, a))
    steps = [Step("ভাগশেষ উপপাদ্য: f(x) কে (x − a) দিয়ে ভাগ করলে ভাগশেষ = f(a)", "Remainder theorem: dividing f(x) by (x − a) leaves remainder f(a)"),
             Step(bn(f"a = {show(a)}; f({show(a)}) = {show(val)}"), f"a = {show(a)}; f({show(a)}) = {show(val)}")]
    if val.has(k):
        sol = sp.solve(sp.Eq(val, 0), k)
        steps.append(Step(bn(f"(x − {show(a)}) উৎপাদক হলে f({show(a)}) = 0, তাই k = {', '.join(show(s) for s in sol)}"),
                          f"For (x − {show(a)}) to be a factor, f({show(a)}) = 0, so k = {', '.join(show(s) for s in sol)}"))
        ans = "k = " + ", ".join(show(s) for s in sol)
    else:
        ans = f"remainder {show(val)}" + (" (so it is a factor)" if val == 0 else "")
    return Result("remainder_theorem", ans, bn(ans.replace("remainder", "ভাগশেষ").replace("(so it is a factor)", "(অর্থাৎ এটি একটি উৎপাদক)")), steps,
                  "ভাজক x − a হলে f(a) বের করো।", "If the divisor is x − a, work out f(a).", val)


register(Solver("remainder_theorem", 3, "ভাগশেষ ও উৎপাদক উপপাদ্য", "Remainder and factor theorem", {"polynomial": "f(x)", "a": "the a in (x - a)"},
                _rec_remainder, _solve_remainder, ["Find the remainder when x^3 - 3x^2 + 4x - 4 is divided by (x - 2)",
                                                  "x^3 + kx^2 - 4x - 8 এর একটি উৎপাদক (x + 2) হলে k এর মান কত?"]))


# ================================================================ Ch 4: log expressions, scientific form, given logs

def _log_to_sympy(e: str) -> str:
    e = clean(e).lower()
    e = re.sub(r"log\s*_\s*\(?(sqrt\s*\(?\d+\)?|[\d.]+|[a-z])\)?\s*\(?([0-9a-z.^/()*sqrt ]+?)\)?(?=\s*(?:[+\-=]|$|log))", r"log(\2, \1)", e)
    e = re.sub(r"log(\d+(?:\.\d+)?)\s+\(?([0-9a-z.^/()*sqrt]+)\)?", r"log(\2, \1)", e)
    # "2log3 + log4": no space and no separate argument, so the digits are the
    # argument of a common (base-10) log, not a base. Without this, sympy
    # reads log3/log4 as unknown symbols and the whole rule fails.
    e = re.sub(r"log(\d+(?:\.\d+)?)(?![\d.])", r"log(\1, 10)", e)
    e = re.sub(r"log\s+(\d+(?:\.\d+)?)", r"log(\1, 10)", e)
    e = re.sub(r"(\d|\))\s*log", r"\1*log", e)
    return e


def _rec_log_expr(text: str):
    t = clean(text).lower()
    if t.count("log") < 2:
        return None
    # Strip trailing Bangla/English question words after the log expression
    t_expr = re.sub(r"\([^)]*ভিত্তি[^)]*\)", "", t)
    t_expr = re.split(r"(?:\bwhat\b|\bfind\b|\bvalue\b|এর মান|মান কত|কত\?|\?)", t_expr)[0].strip()
    m = re.search(r"((?:[\d. ]*log[^=]+?))(=([^,]+))?$", t_expr.split(":")[-1].strip())
    if not m:
        return None
    return {"expression": m.group(1).strip(), "equals": (m.group(3) or "").strip() or None}


def _solve_log_expr(p: dict) -> Result:
    L = sp.sympify(_log_to_sympy(p["expression"]), locals={"log": sp.log, "sqrt": sp.sqrt})
    v = sp.nsimplify(sp.simplify(sp.expand_log(L, force=True)), rational=True)
    fv = float(L.evalf())
    if abs(fv - round(fv)) < 1e-9:
        v = sp.Integer(round(fv))
    steps = [Step("সূত্র: log(MN) = logM + logN, log(M/N) = logM − logN, log(Mʳ) = r·logM, logₐa = 1", "Rules: log(MN) = log M + log N, log(M/N) = log M − log N, log(Mʳ) = r log M, logₐ a = 1"),
             Step(bn(f"একসাথে করে: {show(sp.logcombine(L, force=True))}"), f"Combine: {show(sp.logcombine(L, force=True))}"),
             Step(bn(f"= {num(v)}"), f"= {num(v)}")]
    ans = num(v)
    if p.get("equals"):
        R = sp.sympify(_log_to_sympy(p["equals"]), locals={"log": sp.log})
        if abs(float(R.evalf()) - fv) > 1e-9:
            raise ValueError("not equal as read")
        steps.append(Step(bn(f"ডানপক্ষ = {num(sp.nsimplify(float(R.evalf())))}, তাই বামপক্ষ = ডানপক্ষ (প্রমাণিত)"), f"Right side = {num(sp.nsimplify(float(R.evalf())))}, so left = right (proved)"))
        ans = "Proved"
    return Result("log_expression", ans, bn(ans.replace("Proved", "প্রমাণিত")), steps, "সব log একই ভিত্তিতে নিয়ে নিয়মগুলো দিয়ে একটায় আনো।",
                  "Use the log rules to combine everything into one log.", v)


register(Solver("log_expression", 4, "লগারিদমের রাশি সরল ও প্রমাণ", "Simplify or prove log expressions", {"expression": "log expression", "equals": "optional right side to prove"},
                _rec_log_expr, _solve_log_expr, ["Show that 5log5 - log25 = log125", "সরল কর: log 2 + 2 log 3 + log 5"]))


def _rec_scientific(text: str):
    if not has(text, "scientific", "বৈজ্ঞানিক", "standard form", "characteristic", "পূর্ণক", "ordinary decimal", "সাধারণ দশমিক"):
        return None
    t = to_ascii_digits(text)
    sci = re.search(r"(\d+(?:\.\d+)?)\s*[×xX*]\s*10\s*\^?\s*\(?(-?\d+)\)?", t)
    if sci and has(text, "ordinary", "সাধারণ"):
        return {"mode": "to_decimal", "a": float(sci.group(1)), "n": int(sci.group(2))}
    nums = re.findall(r"\d+(?:\.\d+)?", t)
    if not nums:
        return None
    mode = "characteristic" if has(text, "characteristic", "পূর্ণক") else "to_scientific"
    return {"mode": mode, "numbers": nums}


def _solve_scientific(p: dict) -> Result:
    steps, ans = [], []
    if p["mode"] == "to_decimal":
        v = sp.Float(p["a"]) * sp.Integer(10) ** p["n"]
        s = f"{float(v):.12f}".rstrip("0").rstrip(".") if p["n"] < 0 else f"{float(v):.0f}" if float(v).is_integer() else str(float(v))
        steps.append(Step(bn(f"{_f(p['a'])} × 10^{p['n']}: দশমিক বিন্দু {abs(p['n'])} ঘর {'ডানে' if p['n'] > 0 else 'বামে'} সরাই = {s}"),
                          f"{_f(p['a'])} × 10^{p['n']}: move the point {abs(p['n'])} places {'right' if p['n'] > 0 else 'left'} = {s}"))
        return Result("scientific_form", s, bn(s), steps, "ঘাত ধনাত্মক হলে ডানে, ঋণাত্মক হলে বামে।", "Positive power: move right; negative: move left.", s)
    for raw in p["numbers"]:
        d = sp.Float(raw)
        n = math.floor(math.log10(float(d)))
        a = float(d) / 10 ** n
        a_s = f"{a:.10f}".rstrip("0").rstrip(".")
        if p["mode"] == "characteristic":
            c = f"{n}" if n >= 0 else f"{-n}̅ (−{-n})"
            steps.append(Step(bn(f"{raw} = {a_s} × 10^{n}, তাই পূর্ণক = {c}"), f"{raw} = {a_s} × 10^{n}, so the characteristic is {c}"))
            ans.append(f"{raw}: {c}")
        else:
            steps.append(Step(bn(f"{raw} = {a_s} × 10^{n} (1 ≤ a < 10)"), f"{raw} = {a_s} × 10^{n} (1 ≤ a < 10)"))
            ans.append(f"{a_s} × 10^{n}")
    txt = "; ".join(ans)
    return Result("scientific_form", txt, bn(txt), steps, "দশমিক বিন্দু সরিয়ে ১ থেকে ১০ এর মধ্যে একটা সংখ্যা বানাও; যত ঘর সরালে সেটাই ঘাত।",
                  "Move the decimal point to get a number from 1 to 10; the places moved give the power.", ans)


register(Solver("scientific_form", 4, "বৈজ্ঞানিক রূপ ও লগের পূর্ণক", "Scientific form and characteristic of log", {"mode": "to_scientific|to_decimal|characteristic", "numbers": "list"},
                _rec_scientific, _solve_scientific, ["Express in scientific form: 0.000245", "0.0035 এর সাধারণ লগের পূর্ণক কত?"]))


def _rec_given_logs(text: str):
    t = to_ascii_digits(text).lower()
    given = re.findall(r"log\s*(\d+)\s*=\s*(\d*\.\d+)", t)
    if len(given) < 1:
        return None
    rest = re.sub(r"log\s*\d+\s*=\s*\d*\.\d+", "", t)
    asks = [int(n) for n in re.findall(r"log\s*\(?(\d+)\)?", rest)]
    if not asks:
        return None
    return {"given": {int(a): float(b) for a, b in given}, "find": asks}


def _solve_given_logs(p: dict) -> Result:
    g = dict(p["given"]); g.setdefault(10, 1.0)
    if 2 in g and 5 not in g:
        g[5] = round(1 - g[2], 5)
    steps, ans = [], []
    for n in p["find"]:
        f = sp.factorint(n)
        parts, total = [], 0.0
        ok = True
        for pr, e in f.items():
            if pr not in g:
                ok = False; break
            parts.append(f"{e}×log{pr}" if e > 1 else f"log{pr}")
            total += e * g[pr]
        if not ok:
            raise ValueError(f"need log of {n}'s prime factors")
        fac = " × ".join(f"{pr}^{e}" if e > 1 else str(pr) for pr, e in f.items())
        steps.append(Step(bn(f"log{n} = log({fac}) = {' + '.join(parts)} = {_f(round(total, 5))}"), f"log {n} = log({fac}) = {' + '.join(parts)} = {_f(round(total, 5))}"))
        ans.append(f"log{n} = {_f(round(total, 5))}")
    txt = "; ".join(ans)
    return Result("log_from_given", txt, bn(txt), steps, "সংখ্যাটাকে মৌলিক উৎপাদকে ভাঙো, তারপর log(ab) = loga + logb।",
                  "Break the number into prime factors, then use log(ab) = log a + log b.", ans)


register(Solver("log_from_given", 4, "দেওয়া লগ থেকে মান", "Logs from given values", {"given": "dict number->log value", "find": "list of numbers"},
                _rec_given_logs, _solve_given_logs, ["If log2 = 0.30103, log3 = 0.47712 and log7 = 0.84510, find log 9, log 28, log 42"]))


# ================================================================ Ch 6: angles and triangles (numbers)

def _deg_numbers(text):
    return [float(v) for v in re.findall(r"(\d+(?:\.\d+)?)\s*(?:°|degree|ডিগ্রি|deg)", to_ascii_digits(text))]


def _rec_triangle_angles(text: str):
    if not has(text, "triangle", "ত্রিভুজ", "tribhuj", "trivuj"):
        return None
    plain = text.replace("সমদ্বিবাহু", "").replace("সমবাহু", "").replace("বিষমবাহু", "")
    if has(plain, "side", "বাহু", "cm", "সেমি", "area", "ক্ষেত্রফল", "elevation", "উন্নতি"):
        return None
    d = _deg_numbers(text)
    if has(text, "isosceles", "সমদ্বিবাহু") and len(d) == 1:
        vertex = has(text, "vertex", "শীর্ষ", "∠a", "bac", "between the equal", "সমান বাহুদ্বয়ের অন্তর্ভুক্ত")
        return {"isosceles": d[0], "vertex": vertex}
    if has(text, "exterior", "বহিঃস্থ", "বহিঃকোণ") and len(d) == 2:
        return {"exterior_from": d}
    m = re.search(r"(\d+)\s*:\s*(\d+)\s*:\s*(\d+)", to_ascii_digits(text))
    if m and has(text, "angle", "কোণ"):
        return {"ratio": [int(m.group(i)) for i in (1, 2, 3)]}
    if len(d) == 2:
        return {"two": d}
    return None


def _solve_triangle_angles(p: dict) -> Result:
    steps = [Step("ত্রিভুজের তিন কোণের সমষ্টি = 180°", "The three angles of a triangle add up to 180°")]
    if "two" in p:
        a, b = p["two"]
        c = 180 - a - b
        steps.append(Step(bn(f"তৃতীয় কোণ = 180° − {_f(a)}° − {_f(b)}° = {_f(c)}°"), f"Third angle = 180° − {_f(a)}° − {_f(b)}° = {_f(c)}°"))
        ans = f"{_f(c)}°"
    elif "ratio" in p:
        r = p["ratio"]; s = sum(r)
        angs = [180 * x / s for x in r]
        steps.append(Step(bn(f"অনুপাতের যোগফল {s}; কোণগুলো = " + ", ".join(f"180° × {x}/{s} = {_f(v)}°" for x, v in zip(r, angs))),
                          f"Ratio total {s}; angles = " + ", ".join(f"180° × {x}/{s} = {_f(v)}°" for x, v in zip(r, angs))))
        ans = ", ".join(f"{_f(v)}°" for v in angs)
    elif "exterior_from" in p:
        a, b = p["exterior_from"]
        steps = [Step("বহিঃস্থ কোণ = বিপরীত অন্তঃস্থ কোণ দুটির সমষ্টি", "An exterior angle = sum of the two opposite interior angles"),
                 Step(bn(f"= {_f(a)}° + {_f(b)}° = {_f(a + b)}°"), f"= {_f(a)}° + {_f(b)}° = {_f(a + b)}°")]
        ans = f"{_f(a + b)}°"
    else:
        v = p["isosceles"]
        steps.append(Step("সমদ্বিবাহু ত্রিভুজের ভূমি-সংলগ্ন কোণ দুটি সমান।", "The two base angles of an isosceles triangle are equal."))
        if p["vertex"]:
            base = (180 - v) / 2
            steps.append(Step(bn(f"প্রতিটি ভূমি কোণ = (180° − {_f(v)}°) ÷ 2 = {_f(base)}°"), f"Each base angle = (180° − {_f(v)}°) ÷ 2 = {_f(base)}°"))
            ans = f"base angles {_f(base)}° each"
        else:
            top = 180 - 2 * v
            steps.append(Step(bn(f"শীর্ষ কোণ = 180° − 2 × {_f(v)}° = {_f(top)}°"), f"Vertex angle = 180° − 2 × {_f(v)}° = {_f(top)}°"))
            ans = f"vertex angle {_f(top)}°"
    return Result("triangle_angles", ans, bn(ans.replace("base angles", "ভূমি কোণ").replace("each", "করে").replace("vertex angle", "শীর্ষ কোণ")), steps,
                  "তিন কোণের যোগফল ১৮০°।", "The angles add up to 180°.", ans)


register(Solver("triangle_angles", 6, "ত্রিভুজের কোণ", "Angles of a triangle", {"two": "two known angles", "ratio": "angle ratio", "isosceles": "one angle of an isosceles triangle",
                "vertex": "true if that angle is the vertex angle", "exterior_from": "two opposite interior angles"}, _rec_triangle_angles, _solve_triangle_angles,
                ["In a triangle two angles are 50° and 60°. Find the third angle.", "সমদ্বিবাহু ত্রিভুজের শীর্ষ কোণ ৮০° হলে ভূমি কোণ কত?"]))


def _rec_angle_pair(text: str):
    kind = "supplementary" if has(text, "supplementary", "supplement", "সম্পূরক") else "complementary" if has(text, "complementary", "complement", "পূরক") else None
    if not kind:
        return None
    t = to_ascii_digits(text)
    diff = re.search(r"(?:difference|−|-|অন্তর)\D{0,20}?(\d+(?:\.\d+)?)\s*°?", t)
    ratio = re.search(r"(\d+)\s*:\s*(\d+)", t)
    one = _deg_numbers(text)
    if ratio:
        return {"kind": kind, "ratio": [int(ratio.group(1)), int(ratio.group(2))]}
    if diff and ("difference" in t or "অন্তর" in t or re.search(r"[A-Z∠]\s*[-−]\s*[∠A-Z]", t)):
        return {"kind": kind, "difference": float(diff.group(1))}
    if one:
        return {"kind": kind, "angle": one[0]}
    return None


def _solve_angle_pair(p: dict) -> Result:
    total = 180 if p["kind"] == "supplementary" else 90
    name = ("সম্পূরক", "supplementary") if total == 180 else ("পূরক", "complementary")
    steps = [Step(bn(f"{name[0]} কোণ দুটির যোগফল = {total}°"), f"Two {name[1]} angles add up to {total}°")]
    if "ratio" in p:
        a, b = p["ratio"]
        x, y = total * a / (a + b), total * b / (a + b)
        steps.append(Step(bn(f"{total}° × {a}/{a + b} = {_f(x)}°, {total}° × {b}/{a + b} = {_f(y)}°"), f"{total}° × {a}/{a + b} = {_f(x)}°, {total}° × {b}/{a + b} = {_f(y)}°"))
    elif "difference" in p:
        d = p["difference"]
        x, y = (total + d) / 2, (total - d) / 2
        steps += [Step(bn(f"x + y = {total}, x − y = {_f(d)}"), f"x + y = {total}, x − y = {_f(d)}"),
                  Step(bn(f"যোগ করে 2x = {_f(total + d)}, x = {_f(x)}°, y = {_f(y)}°"), f"Adding: 2x = {_f(total + d)}, x = {_f(x)}°, y = {_f(y)}°")]
    else:
        x, y = p["angle"], total - p["angle"]
        steps.append(Step(bn(f"অন্য কোণ = {total}° − {_f(x)}° = {_f(y)}°"), f"Other angle = {total}° − {_f(x)}° = {_f(y)}°"))
    ans = f"{_f(x)}° and {_f(y)}°"
    return Result("angle_pair", ans, bn(f"{_f(x)}° ও {_f(y)}°"), steps, f"যোগফল {total}° ধরে সমীকরণ লেখো।", f"Write an equation using the total of {total}°.", (x, y))


register(Solver("angle_pair", 6, "পূরক ও সম্পূরক কোণ", "Complementary and supplementary angles", {"kind": "complementary|supplementary", "ratio": "optional", "difference": "optional", "angle": "optional"},
                _rec_angle_pair, _solve_angle_pair, ["If ∠C and ∠D are supplementary and ∠C − ∠D = 60°, find the angles"]))


def _rec_tri_ineq(text: str):
    if not has(text, "form a triangle", "ত্রিভুজ গঠন", "ত্রিভুজ আঁকা সম্ভব", "possible", "third side", "তৃতীয় বাহু"):
        return None
    ns = numbers(text)
    if has(text, "third side", "তৃতীয় বাহু") and len(ns) >= 2:
        return {"two": ns[:2]}
    return {"sides": ns[:3]} if len(ns) >= 3 else None


def _solve_tri_ineq(p: dict) -> Result:
    steps = [Step("ত্রিভুজের যেকোনো দুই বাহুর যোগফল তৃতীয় বাহু অপেক্ষা বড়।", "Any two sides of a triangle add up to more than the third.")]
    if "two" in p:
        a, b = p["two"]
        steps.append(Step(bn(f"{_f(abs(a - b))} < তৃতীয় বাহু < {_f(a + b)}"), f"{_f(abs(a - b))} < third side < {_f(a + b)}"))
        ans = f"between {_f(abs(a - b))} and {_f(a + b)}"
        return Result("triangle_inequality", ans, bn(f"{_f(abs(a - b))} থেকে {_f(a + b)} এর মধ্যে"), steps, "", "", (abs(a - b), a + b))
    a, b, c = sorted(p["sides"])
    ok = a + b > c
    steps.append(Step(bn(f"ছোট দুই বাহুর যোগফল {_f(a)} + {_f(b)} = {_f(a + b)} {'>' if ok else '≤'} {_f(c)}"), f"The two shorter sides: {_f(a)} + {_f(b)} = {_f(a + b)} {'>' if ok else '≤'} {_f(c)}"))
    ans = "Yes, a triangle is possible" if ok else "No, a triangle is not possible"
    return Result("triangle_inequality", ans, "হ্যাঁ, ত্রিভুজ সম্ভব" if ok else "না, ত্রিভুজ সম্ভব নয়", steps, "ছোট দুই বাহু যোগ করে বড়টার সাথে তুলনা করো।",
                  "Add the two shorter sides and compare with the longest.", ok)


register(Solver("triangle_inequality", 6, "ত্রিভুজের বাহুর শর্ত", "Triangle inequality", {"sides": "three sides", "two": "or two sides to bound the third"},
                _rec_tri_ineq, _solve_tri_ineq, ["Can 5, 7 and 14 cm form a triangle?"]))


# ================================================================ Ch 8: circle numbers

def _rec_circle(text: str):
    if not has(text, "circle", "বৃত্ত", "chord", "জ্যা", "tangent", "স্পর্শক", "cyclic", "বৃত্তস্থ"):
        return None
    t = to_ascii_digits(text).lower()
    d = _deg_numbers(text)
    if has(text, "cyclic", "বৃত্তস্থ চতুর্ভুজ") and d:
        return {"cyclic": d[0]}
    if has(text, "central", "কেন্দ্রস্থ", "centre", "কেন্দ্রে") and has(text, "inscribed", "বৃত্তস্থ কোণ", "circumference", "পরিধিস্থ", "angle at") and d:
        to_inscribed = bool(re.search(r"(central|কেন্দ্রস্থ)[^.?]*" + str(int(d[0])), t)) or has(text, "find the inscribed", "পরিধিস্থ কোণ কত", "বৃত্তস্থ কোণ কত")
        return {"angle": d[0], "to_inscribed": to_inscribed}
    if has(text, "tangent", "স্পর্শক"):
        ns = numbers(text)
        if len(ns) >= 2:
            return {"tangent": ns[:2]}
    if has(text, "chord", "জ্যা"):
        lab = {}
        r = re.search(r"(?:radius|ব্যাসার্ধ)\D{0,15}?(\d+(?:\.\d+)?)", t) or re.search(r"(\d+(?:\.\d+)?)\s*(?:cm|সেমি|m|মিটার)?\s*(?:radius|ব্যাসার্ধ)", t)
        dist = re.search(r"(?:distance|দূরত্ব|perpendicular|লম্ব)\D{0,25}?(\d+(?:\.\d+)?)", t) or \
            re.search(r"(\d+(?:\.\d+)?)\s*(?:cm|m|সেমি|মিটার)?\s*(?:দূরে|দূরত্বে|away|from the cent)", t) or \
            re.search(r"কেন্দ্র\s*থেকে\D{0,10}?(\d+(?:\.\d+)?)", t)
        ch = re.search(r"(?:chord|জ্যা)\D{0,15}?(\d+(?:\.\d+)?)", t) or re.search(r"(\d+(?:\.\d+)?)\s*(?:cm|সেমি)?\s*(?:দৈর্ঘ্যের|long)?\s*(?:chord|জ্যা)", t)
        if r: lab["r"] = float(r.group(1))
        if dist: lab["d"] = float(dist.group(1))
        if ch and float(ch.group(1)) not in lab.values() and not re.match(r"\s*(?:cm|m|সেমি)?\s*(?:from|দূরে)", t[ch.end():]):
            lab["chord"] = float(ch.group(1))
        if len(lab) >= 2:
            return {"chord": lab}
    return None


def _solve_circle(p: dict) -> Result:
    if "cyclic" in p:
        v = 180 - p["cyclic"]
        steps = [Step("বৃত্তস্থ চতুর্ভুজের বিপরীত কোণ দুটির সমষ্টি 180°", "Opposite angles of a cyclic quadrilateral add up to 180°"),
                 Step(bn(f"বিপরীত কোণ = 180° − {_f(p['cyclic'])}° = {_f(v)}°"), f"Opposite angle = 180° − {_f(p['cyclic'])}° = {_f(v)}°")]
        return Result("circle_numbers", f"{_f(v)}°", bn(f"{_f(v)}°"), steps, "বিপরীত কোণের যোগফল ১৮০°।", "Opposite angles add to 180°.", v)
    if "angle" in p:
        a = p["angle"]
        v = a / 2 if p["to_inscribed"] else a * 2
        steps = [Step("একই চাপের উপর কেন্দ্রস্থ কোণ বৃত্তস্থ কোণের দ্বিগুণ।", "The angle at the centre is twice the angle at the circumference on the same arc."),
                 Step(bn(f"= {_f(a)}° {'÷' if p['to_inscribed'] else '×'} 2 = {_f(v)}°"), f"= {_f(a)}° {'÷' if p['to_inscribed'] else '×'} 2 = {_f(v)}°")]
        return Result("circle_numbers", f"{_f(v)}°", bn(f"{_f(v)}°"), steps, "কেন্দ্রস্থ কোণ = ২ × বৃত্তস্থ কোণ।", "Centre angle = 2 × circumference angle.", v)
    if "tangent" in p:
        r, d = sorted(p["tangent"])
        L = sp.sqrt(sp.nsimplify(d) ** 2 - sp.nsimplify(r) ** 2)
        steps = [Step("স্পর্শবিন্দুতে ব্যাসার্ধ স্পর্শকের উপর লম্ব, তাই পিথাগোরাস খাটে।", "The radius is perpendicular to the tangent at the point of contact, so use Pythagoras."),
                 Step(bn(f"স্পর্শকের দৈর্ঘ্য = √({_f(d)}² − {_f(r)}²) = {num(L)}"), f"Tangent length = √({_f(d)}² − {_f(r)}²) = {num(L)}")]
        return Result("circle_numbers", num(L), bn(num(L)), steps, "কেন্দ্র, স্পর্শবিন্দু আর বাইরের বিন্দু একটা সমকোণী ত্রিভুজ বানায়।", "Centre, contact point and outside point make a right triangle.", float(L))
    c = {k: sp.nsimplify(v) for k, v in p["chord"].items()}
    steps = [Step("কেন্দ্র থেকে জ্যা-এর উপর লম্ব জ্যাকে সমদ্বিখণ্ডিত করে: r² = d² + (জ্যা/2)²", "The perpendicular from the centre bisects the chord: r² = d² + (chord/2)²")]
    if "chord" not in c:
        v = 2 * sp.sqrt(c["r"] ** 2 - c["d"] ** 2); what = ("জ্যা", "chord")
    elif "d" not in c:
        v = sp.sqrt(c["r"] ** 2 - (c["chord"] / 2) ** 2); what = ("দূরত্ব", "distance")
    else:
        v = sp.sqrt(c["d"] ** 2 + (c["chord"] / 2) ** 2); what = ("ব্যাসার্ধ", "radius")
    steps.append(Step(bn(f"{what[0]} = {num(v)}"), f"{what[1]} = {num(v)}"))
    return Result("circle_numbers", num(v), bn(num(v)), steps, "কেন্দ্র থেকে জ্যা-এর উপর লম্ব আঁকো, একটা সমকোণী ত্রিভুজ পাবে।",
                  "Draw the perpendicular from the centre to the chord to get a right triangle.", float(v))


register(Solver("circle_numbers", 8, "বৃত্তের জ্যা, কোণ ও স্পর্শক", "Circle: chords, angles, tangents", {"chord": "dict with two of r, d, chord", "cyclic": "one angle of a cyclic quadrilateral",
                "angle": "an angle", "to_inscribed": "true if central→inscribed", "tangent": "[radius, distance from centre]"}, _rec_circle, _solve_circle,
                ["A circle has radius 10 cm. A chord is 6 cm from the centre. Find the chord length.", "বৃত্তস্থ চতুর্ভুজের একটি কোণ ১১০° হলে বিপরীত কোণ কত?"]))


# ================================================================ Ch 10: broken tree / pole

def _rec_broken(text: str):
    if not has(text, "break", "broken", "ভেঙে", "ভেঙ্গে", "bhenge", "vhenge"):
        return None
    d = _deg_numbers(text)
    ns = [n for n in numbers(re.sub(r"\d+(?:\.\d+)?\s*(?:°|degree|ডিগ্রি)", "", to_ascii_digits(text)))]
    if not d or not ns:
        return None
    if has(text, "foot", "গোড়া", "gora", "distance", "দূরে"):
        if len(ns) >= 2 or has(text, "total", "মোট", "long", "উচ্চতা কত", "height of the tree", "total height"):
            pass
    out = {"angle": d[0]}
    low = to_ascii_digits(text).lower()
    if re.search(r"(\d+(?:\.\d+)?)\s*(?:m|metre|meter|মিটার)?\s*(?:long|lomba|লম্বা|উঁচু|high|tall)", low) or has(text, "length of the pole", "দণ্ডের দৈর্ঘ্য"):
        out["total"] = ns[0]
    elif has(text, "foot", "গোড়া", "gora"):
        out["foot_distance"] = ns[0]
    else:
        out["total"] = ns[0]
    return out


def _solve_broken(p: dict) -> Result:
    a = sp.nsimplify(p["angle"]) * sp.pi / 180
    steps = [Step("ভাঙা অংশ (অতিভুজ), দাঁড়ানো অংশ (লম্ব) আর মাটি (ভূমি) একটা সমকোণী ত্রিভুজ বানায়। কোণটা ভাঙা অংশ ও মাটির মধ্যে।",
                  "The broken part (hypotenuse), the standing part (height) and the ground make a right triangle; the angle is between the broken part and the ground.")]
    if "total" in p:
        H = sp.nsimplify(p["total"])
        # standing h = l·sin(a), h + l = H
        l = sp.nsimplify(sp.simplify(H / (1 + sp.sin(a))))
        h = sp.nsimplify(sp.simplify(H - l))
        steps += [Step(bn(f"ধরি ভাঙা অংশ l, তাহলে দাঁড়ানো অংশ = l·sin{_f(p['angle'])}°"), f"Let the broken part be l; the standing part = l·sin{_f(p['angle'])}°"),
                  Step(bn(f"l + l·sin{_f(p['angle'])}° = {show(H)} → l = {num(l)}"), f"l + l·sin{_f(p['angle'])}° = {show(H)} → l = {num(l)}"),
                  Step(bn(f"দাঁড়ানো অংশ = {num(h)}"), f"Standing part = {num(h)}")]
        ans = f"broken part {num(l)} m, standing part {num(h)} m"
        return Result("broken_tree", ans, bn(f"ভাঙা অংশ {num(l)} মিটার, দাঁড়ানো অংশ {num(h)} মিটার"), steps, "ভাঙা অংশ + দাঁড়ানো অংশ = পুরো দৈর্ঘ্য।",
                      "Broken part + standing part = full length.", (float(l), float(h)))
    d = sp.nsimplify(p["foot_distance"])
    h = sp.nsimplify(sp.simplify(d * sp.tan(a))); l = sp.nsimplify(sp.simplify(d / sp.cos(a)))
    steps += [Step(bn(f"দাঁড়ানো অংশ = {show(d)} × tan{_f(p['angle'])}° = {num(h)}"), f"Standing part = {show(d)} × tan{_f(p['angle'])}° = {num(h)}"),
              Step(bn(f"ভাঙা অংশ = {show(d)} ÷ cos{_f(p['angle'])}° = {num(l)}"), f"Broken part = {show(d)} ÷ cos{_f(p['angle'])}° = {num(l)}"),
              Step(bn(f"মোট উচ্চতা = {num(sp.nsimplify(h + l))}"), f"Total height = {num(sp.nsimplify(h + l))}")]
    ans = f"total height {num(sp.nsimplify(h + l))} m"
    return Result("broken_tree", ans, bn(f"মোট উচ্চতা {num(sp.nsimplify(h + l))} মিটার"), steps, "দাঁড়ানো অংশ tan দিয়ে, ভাঙা অংশ cos দিয়ে বের করো।",
                  "Find the standing part with tan and the broken part with cos.", float(h + l))


register(Solver("broken_tree", 10, "ভাঙা গাছ/খুঁটি", "Broken tree or pole", {"angle": "angle with the ground", "total": "full length (optional)", "foot_distance": "distance of the tip from the foot (optional)"},
                _rec_broken, _solve_broken, ["A pole of 64 m breaks and its top touches the ground making 30° with it. Find the lengths of the parts.",
                                            "ঝড়ে একটি গাছ ভেঙে গোড়া থেকে ১০ মিটার দূরে মাটিতে ৩০° কোণে পড়ল। গাছের মোট উচ্চতা কত?"]))


# ================================================================ Ch 11: proportion

def _rec_proportional(text: str):
    t = to_ascii_digits(text).replace("∶", ":")
    m = re.search(r"([\d.]+|x)\s*:\s*([\d.]+|x)\s*(?:=|::)\s*([\d.]+|x)\s*:\s*([\d.]+|x)", t)
    if m and [g for g in m.groups()].count("x") == 1:
        return {"kind": "solve", "terms": list(m.groups())}
    kind = None
    if has(text, "mean proportional", "মধ্য সমানুপাতী", "moddho"):
        kind = "mean"
    elif has(text, "third proportional", "তৃতীয় সমানুপাতী"):
        kind = "third"
    elif has(text, "fourth proportional", "চতুর্থ সমানুপাতী"):
        kind = "fourth"
    if not kind:
        return None
    ns = numbers(text)
    need = 3 if kind == "fourth" else 2
    return {"kind": kind, "numbers": ns[:need]} if len(ns) >= need else None


def _solve_proportional(p: dict) -> Result:
    if p["kind"] == "solve":
        a, b, c, d = p["terms"]
        T = [X if v == "x" else sp.nsimplify(v) for v in (a, b, c, d)]
        v = sp.solve(sp.Eq(T[0] * T[3], T[1] * T[2]), X)[0]
        steps = [Step(bn(f"{a} : {b} = {c} : {d} হলে বাইরের দুই রাশির গুণফল = ভেতরের দুই রাশির গুণফল"), f"In {a} : {b} = {c} : {d}, outer product = inner product"),
                 Step(bn(f"{show(T[0])} × {show(T[3])} = {show(T[1])} × {show(T[2])}"), f"{show(T[0])} × {show(T[3])} = {show(T[1])} × {show(T[2])}"),
                 Step(bn(f"x = {num(v)}"), f"x = {num(v)}")]
        return Result("proportional", f"x = {num(v)}", bn(f"x = {num(v)}"), steps, "বাইরের দুই রাশির গুণফল = ভেতরের দুই রাশির গুণফল।",
                      "Outer product = inner product.", v)
    n = [sp.nsimplify(v) for v in p["numbers"]]
    if p["kind"] == "mean":
        v = sp.sqrt(n[0] * n[1]); f = ("a : x = x : b, তাই x² = ab", "a : x = x : b, so x² = ab")
    elif p["kind"] == "third":
        v = n[1] ** 2 / n[0]; f = ("a : b = b : x, তাই x = b²/a", "a : b = b : x, so x = b²/a")
    else:
        v = n[1] * n[2] / n[0]; f = ("a : b = c : x, তাই x = bc/a", "a : b = c : x, so x = bc/a")
    steps = [Step(*f), Step(bn(f"x = {num(v)}"), f"x = {num(v)}")]
    return Result("proportional", num(v), bn(num(v)), steps, "সমানুপাতে বাইরের দুই রাশির গুণফল = ভেতরের দুই রাশির গুণফল।",
                  "In a proportion, product of the outer terms = product of the inner terms.", v)


register(Solver("proportional", 11, "মধ্য, তৃতীয় ও চতুর্থ সমানুপাতী", "Mean, third and fourth proportional", {"kind": "mean|third|fourth", "numbers": "the given numbers"},
                _rec_proportional, _solve_proportional, ["Find the mean proportional of 4 and 9", "৩, ৬ ও ৯ এর চতুর্থ সমানুপাতী নির্ণয় কর"]))


def _rec_ratio_lcm(text: str):
    t = to_ascii_digits(text).lower()
    m = re.search(r"(\d+)\s*:\s*(\d+)", t)
    if not m:
        return None
    if has(text, "l.c.m", "lcm", "ল.সা.গু", "লসাগু"):
        k = "lcm"
    elif has(text, "h.c.f", "hcf", "গ.সা.গু", "গসাগু"):
        k = "hcf"
    elif has(text, "sum", "যোগফল", "jogfol") and has(text, "two numbers", "দুইটি সংখ্যা", "দুটি সংখ্যা"):
        k = "sum"
    else:
        return None
    rest = [int(x) for x in re.findall(r"\d+", t[:m.start()] + " " + t[m.end():])]
    if not rest:
        return None
    want_lcm = k == "hcf" and has(text, "l.c.m", "lcm", "ল.সা.গু")
    return {"ratio": [int(m.group(1)), int(m.group(2))], k: rest[0], "want_lcm": want_lcm}


def _solve_ratio_lcm(p: dict) -> Result:
    a, b = p["ratio"]
    g = math.gcd(a, b); a, b = a // g, b // g
    steps = [Step(bn(f"সংখ্যা দুটি {a}k ও {b}k ধরি।"), f"Let the numbers be {a}k and {b}k.")]
    if "lcm" in p:
        k = sp.Rational(p["lcm"], a * b)
        steps.append(Step(bn(f"ল.সা.গু = {a * b}k = {p['lcm']} → k = {show(k)}"), f"LCM = {a * b}k = {p['lcm']} → k = {show(k)}"))
    elif "hcf" in p:
        k = sp.Integer(p["hcf"])
        steps.append(Step(bn(f"গ.সা.গু = k = {k}"), f"HCF = k = {k}"))
    else:
        k = sp.Rational(p["sum"], a + b)
        steps.append(Step(bn(f"{a}k + {b}k = {p['sum']} → k = {show(k)}"), f"{a}k + {b}k = {p['sum']} → k = {show(k)}"))
    x, y = a * k, b * k
    ans = f"{show(x)} and {show(y)}"
    if p.get("want_lcm"):
        steps.append(Step(bn(f"সংখ্যা {show(x)} ও {show(y)}; ল.সা.গু = {a * b}k = {show(a * b * k)}"), f"Numbers {show(x)} and {show(y)}; LCM = {a * b}k = {show(a * b * k)}"))
        ans = f"LCM = {show(a * b * k)}"
    else:
        steps.append(Step(bn(f"সংখ্যা দুটি {show(x)} ও {show(y)}"), f"The numbers are {show(x)} and {show(y)}"))
    return Result("ratio_numbers", ans, bn(ans.replace(" and ", " ও ")), steps, "সংখ্যা দুটিকে অনুপাত × k লেখো।", "Write the numbers as ratio × k.", (x, y))


register(Solver("ratio_numbers", 11, "অনুপাত ও ল.সা.গু/গ.সা.গু", "Numbers from a ratio and their LCM/HCF/sum", {"ratio": "[a, b]", "lcm": "optional", "hcf": "optional", "sum": "optional"},
                _rec_ratio_lcm, _solve_ratio_lcm, ["If the ratio of two numbers is 3:4 and their LCM is 180, find the numbers"]))


def _rec_profit_ratio(text: str):
    if not has(text, "ratio", "অনুপাত", "anupat"):
        return None
    if not has(text, "loss", "profit", "লাভ", "ক্ষতি", "lab", "khoti"):
        return None
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", to_ascii_digits(text))
    if not m:
        return None
    low = text.lower()
    sp_first = bool(re.search(
        r"(?:বিক্রয়মূল্য|বিক্রয়|selling\s*(?:price|cost)?)\s*(?:ও|এবং|and|to|:)\s*(?:ক্রয়মূল্য|ক্রয়|buying|cost)",
        low,
    ))
    return {"percent": float(m.group(1)), "loss": has(text, "loss", "ক্ষতি", "khoti"), "sp_first": sp_first}


def _solve_profit_ratio(p: dict) -> Result:
    r = p["percent"]
    sp_ = 100 - r if p["loss"] else 100 + r
    g = math.gcd(int(round(100 * 10)), int(round(sp_ * 10)))
    a, b = int(round(100 * 10)) // g, int(round(sp_ * 10)) // g
    if p.get("sp_first"):
        steps = [Step(bn(f"ক্রয়মূল্য ১০০ টাকা ধরি। {'ক্ষতি' if p['loss'] else 'লাভ'} {_f(r)}%, তাই বিক্রয়মূল্য {_f(sp_)} টাকা।"),
                      f"Take cost price as 100. With {_f(r)}% {'loss' if p['loss'] else 'profit'}, selling price = {_f(sp_)}."),
                 Step(bn(f"বিক্রয়মূল্য : ক্রয়মূল্য = {_f(sp_)} : 100 = {b} : {a}"), f"Selling price : cost price = {_f(sp_)} : 100 = {b} : {a}")]
        ans = f"{b} : {a}"
        return Result("profit_loss_ratio", ans, bn(ans), steps, "ক্রয়মূল্য ১০০ ধরে নাও।", "Take the cost price as 100.", (b, a))
    steps = [Step(bn(f"ক্রয়মূল্য ১০০ টাকা ধরি। {'ক্ষতি' if p['loss'] else 'লাভ'} {_f(r)}%, তাই বিক্রয়মূল্য {_f(sp_)} টাকা।"),
                  f"Take cost price as 100. With {_f(r)}% {'loss' if p['loss'] else 'profit'}, selling price = {_f(sp_)}."),
             Step(bn(f"ক্রয়মূল্য : বিক্রয়মূল্য = 100 : {_f(sp_)} = {a} : {b}"), f"Cost price : selling price = 100 : {_f(sp_)} = {a} : {b}")]
    ans = f"{a} : {b}"
    return Result("profit_loss_ratio", ans, bn(ans), steps, "ক্রয়মূল্য ১০০ ধরে নাও।", "Take the cost price as 100.", (a, b))


register(Solver("profit_loss_ratio", 11, "লাভ-ক্ষতির অনুপাত", "Cost and selling price ratio", {"percent": "profit or loss percent", "loss": "true for loss"},
                _rec_profit_ratio, _solve_profit_ratio, ["A thing is bought and sold at 28% loss. Find the ratio of buying and selling price."]))


# ================================================================ Ch 12: consistency of a linear system

def _rec_consistency(text: str):
    if not has(text, "consistent", "সমঞ্জস", "dependent", "নির্ভরশীল", "how many solutions", "কয়টি সমাধান", "সমাধান আছে কি"):
        return None
    eqs = [e for e in math_spans(text, variables="xy") if "=" in e and ("x" in e or "y" in e)]
    return {"equations": eqs[:2]} if len(eqs) >= 2 else None


def _solve_consistency(p: dict) -> Result:
    x, y = sp.symbols("x y")
    rows = []
    for e in p["equations"]:
        L, R = e.split("=")
        ex = sp.expand(parse(L, "xy") - parse(R, "xy"))
        rows.append((ex.coeff(x), ex.coeff(y), -ex.subs({x: 0, y: 0})))
    (a1, b1, c1), (a2, b2, c2) = rows
    steps = [Step(bn(f"a₁/a₂ = {show(a1)}/{show(a2)}, b₁/b₂ = {show(b1)}/{show(b2)}, c₁/c₂ = {show(c1)}/{show(c2)}"),
                  f"a₁/a₂ = {show(a1)}/{show(a2)}, b₁/b₂ = {show(b1)}/{show(b2)}, c₁/c₂ = {show(c1)}/{show(c2)}")]
    if a1 * b2 != a2 * b1:
        ans = ("consistent and independent: exactly one solution", "সমঞ্জস ও পরস্পর অনির্ভরশীল: একটিমাত্র সমাধান")
        steps.append(Step("a₁/a₂ ≠ b₁/b₂, তাই রেখা দুটি ছেদ করে।", "a₁/a₂ ≠ b₁/b₂, so the lines cross."))
    elif a1 * c2 == a2 * c1 and b1 * c2 == b2 * c1:
        ans = ("consistent and dependent: infinitely many solutions", "সমঞ্জস ও পরস্পর নির্ভরশীল: অসংখ্য সমাধান")
        steps.append(Step("a₁/a₂ = b₁/b₂ = c₁/c₂, রেখা দুটি একই।", "a₁/a₂ = b₁/b₂ = c₁/c₂, the lines are the same."))
    else:
        ans = ("inconsistent: no solution", "অসমঞ্জস: কোনো সমাধান নেই")
        steps.append(Step("a₁/a₂ = b₁/b₂ ≠ c₁/c₂, রেখা দুটি সমান্তরাল।", "a₁/a₂ = b₁/b₂ ≠ c₁/c₂, the lines are parallel."))
    return Result("system_consistency", ans[0], ans[1], steps, "x ও y এর সহগের অনুপাত তুলনা করো।", "Compare the ratios of the x and y coefficients.", ans[0])


register(Solver("system_consistency", 12, "সমীকরণজোটের সমঞ্জসতা", "Consistency of a system of equations", {"equations": "two linear equations"},
                _rec_consistency, _solve_consistency, ["Is the system x - y - 4 = 0, 3x - 3y - 10 = 0 consistent?"]))


# ================================================================ Ch 13: more series

def _rec_series_more(text: str):
    t = to_ascii_digits(text).lower()
    m = re.search(r"((?:-?\d+(?:\.\d+)?\s*[+,]\s*){2,})\s*(?:\.\.\.|…|·{2,}|-{3}|\.{2,}|---)\s*[+,]?\s*(-?\d+(?:\.\d+)?)", t)
    if m:
        terms = [float(v) for v in re.split(r"[+,]", m.group(1)) if v.strip()]
        last = float(m.group(2))
        want = "sum" if has(text, "sum", "সমষ্টি", "যোগফল", "= what", "কত") and not has(text, "number of terms", "পদসংখ্যা", "পদ সংখ্যা", "কয়টি পদ") else "count"
        if has(text, "number of terms", "পদসংখ্যা", "পদ সংখ্যা", "কয়টি পদ", "how many terms"):
            want = "count"
        return {"terms": terms, "last": last, "want": want}
    m = re.search(r"(\d+)\s*(?:th|tm|তম)\s*(?:term|পদ)\D{0,30}?(-?\d+)", t)
    m2 = re.search(r"(?:sum|সমষ্টি)\D{0,20}?(?:first|প্রথম)\s*(\d+)", t) or re.search(r"(?:first|প্রথম)\s*(\d+)\D{0,20}?(?:sum|সমষ্টি)", t)
    if m and m2:
        return {"kth": int(m.group(1)), "kth_value": float(m.group(2)), "sum_n": int(m2.group(1))}
    if has(text, "natural numbers", "স্বাভাবিক সংখ্যা"):
        n = re.search(r"(?:first|প্রথম)\s*(\d+)", t)
        if n:
            kind = "cubes" if has(text, "cube", "ঘন") else "squares" if has(text, "square", "বর্গ") else "plain"
            return {"natural": int(n.group(1)), "kind": kind}
    return None


def _solve_series_more(p: dict) -> Result:
    if "natural" in p:
        n = p["natural"]
        f = {"plain": ("n(n + 1)/2", n * (n + 1) // 2), "squares": ("n(n + 1)(2n + 1)/6", n * (n + 1) * (2 * n + 1) // 6),
             "cubes": ("{n(n + 1)/2}²", (n * (n + 1) // 2) ** 2)}[p["kind"]]
        steps = [Step(f"সূত্র: {f[0]}", f"Formula: {f[0]}"), Step(bn(f"n = {n} বসিয়ে = {f[1]}"), f"With n = {n}: {f[1]}")]
        return Result("series_more", str(f[1]), bn(str(f[1])), steps, "সূত্রটা মনে করো।", "Recall the formula.", f[1])
    if "kth" in p:
        # Only S_{2k-1} is determined by one term: S = (2k-1) × t_k
        k, tk, n = p["kth"], sp.nsimplify(p["kth_value"]), p["sum_n"]
        if n != 2 * k - 1:
            raise ValueError("needs more information")
        s = n * tk
        steps = [Step(bn(f"S_{n} = {n}/2 × (2a + {n - 1}d) = {n} × (a + {k - 1}d) = {n} × t_{k}"), f"S_{n} = {n}/2 × (2a + {n - 1}d) = {n} × (a + {k - 1}d) = {n} × t_{k}"),
                 Step(bn(f"= {n} × {show(tk)} = {show(s)}"), f"= {n} × {show(tk)} = {show(s)}")]
        return Result("series_more", show(s), bn(show(s)), steps, "Sₙ কে a + (k−1)d আকারে লেখা যায় কি না দেখো।", "See if Sₙ can be written using a + (k−1)d.", s)
    t = [sp.nsimplify(v) for v in p["terms"]]
    last = sp.nsimplify(p["last"])
    d = t[1] - t[0]
    if any(t[i + 1] - t[i] != d for i in range(len(t) - 1)):
        r = t[1] / t[0]
        n = sp.log(last / t[0]) / sp.log(r) + 1
        n = sp.nsimplify(n)
        if not n.is_Integer:
            raise ValueError("last term not in series")
        s = t[0] * (r ** n - 1) / (r - 1)
        steps = [Step(bn(f"গুণোত্তর ধারা: a = {show(t[0])}, r = {show(r)}"), f"Geometric: a = {show(t[0])}, r = {show(r)}"),
                 Step(bn(f"arⁿ⁻¹ = {show(last)} → n = {show(n)}"), f"arⁿ⁻¹ = {show(last)} → n = {show(n)}")]
    else:
        n = (last - t[0]) / d + 1
        if not n.is_Integer or n < 1:
            raise ValueError("last term not in series")
        s = n * (t[0] + last) / 2
        steps = [Step(bn(f"সমান্তর ধারা: a = {show(t[0])}, d = {show(d)}, শেষ পদ = {show(last)}"), f"Arithmetic: a = {show(t[0])}, d = {show(d)}, last term = {show(last)}"),
                 Step(bn(f"a + (n − 1)d = {show(last)} → n = ({show(last)} − {show(t[0])})/{show(d)} + 1 = {show(n)}"), f"a + (n − 1)d = {show(last)} → n = ({show(last)} − {show(t[0])})/{show(d)} + 1 = {show(n)}")]
    if p["want"] == "count":
        return Result("series_more", f"{show(n)} terms", bn(f"{show(n)}টি পদ"), steps, "শেষ পদের সূত্র a + (n−1)d ব্যবহার করো।", "Use the last-term formula a + (n−1)d.", n)
    steps.append(Step(bn(f"সমষ্টি = n/2 × (প্রথম পদ + শেষ পদ) = {show(s)}" if d == t[1] - t[0] else f"সমষ্টি = {show(s)}"), f"Sum = {show(s)}"))
    return Result("series_more", show(s), bn(show(s)), steps, "আগে পদসংখ্যা n বের করো।", "Find the number of terms n first.", s)


register(Solver("series_more", 13, "ধারার পদসংখ্যা ও সমষ্টি (শেষ পদ জানা)", "Number of terms and sums (last term known)",
                {"terms": "first terms", "last": "last term", "want": "count|sum", "kth": "k", "kth_value": "value of term k", "sum_n": "sum of first n", "natural": "n", "kind": "plain|squares|cubes"},
                _rec_series_more, _solve_series_more, ["What is the number of terms of the series 13 + 20 + 27 + 34 + ... + 111?", "29 + 25 + 21 + ... - 23 = what?",
                                                     "If the 12th term of an arithmetic series is 77, what is the sum of the first 23 terms?"]))


# ================================================================ Ch 14: similar triangles, symmetry

def _rec_similar(text: str):
    if not has(text, "similar", "সদৃশ"):
        return None
    m = re.search(r"(\d+)\s*:\s*(\d+)", to_ascii_digits(text))
    ns = numbers(text)
    want_area = has(text, "area", "ক্ষেত্রফল")
    if m:
        return {"side_ratio": [int(m.group(1)), int(m.group(2))], "want": "area" if want_area else "side"}
    if want_area and len(ns) == 2:
        # "corresponding sides 4 cm and 6 cm ... ratio of their areas"
        return {"side_ratio": [int(ns[0]), int(ns[1])], "want": "area"}
    if len(ns) >= 3:
        return {"a1": ns[0], "a2": ns[1], "b1": ns[2], "want_area": want_area}
    return None


def _solve_similar(p: dict) -> Result:
    if "side_ratio" in p:
        a, b = p["side_ratio"]
        import math as _math
        _g = _math.gcd(a, b)
        a, b = a // _g, b // _g
        steps = [Step("সদৃশ ত্রিভুজের ক্ষেত্রফলের অনুপাত = অনুরূপ বাহুর অনুপাতের বর্গ", "The ratio of areas of similar triangles = square of the ratio of matching sides"),
                 Step(bn(f"= {a}² : {b}² = {a * a} : {b * b}"), f"= {a}² : {b}² = {a * a} : {b * b}")]
        return Result("similar_triangles", f"{a * a} : {b * b}", bn(f"{a * a} : {b * b}"), steps, "বাহুর অনুপাতকে বর্গ করো।", "Square the side ratio.", (a * a, b * b))
    a1, a2, b1 = [sp.nsimplify(v) for v in (p["a1"], p["a2"], p["b1"])]
    b2 = b1 * a2 / a1
    steps = [Step("সদৃশ ত্রিভুজের অনুরূপ বাহুগুলো সমানুপাতিক।", "Matching sides of similar triangles are proportional."),
             Step(bn(f"{show(a1)}/{show(a2)} = {show(b1)}/x → x = {num(b2)}"), f"{show(a1)}/{show(a2)} = {show(b1)}/x → x = {num(b2)}")]
    return Result("similar_triangles", num(b2), bn(num(b2)), steps, "অনুরূপ বাহুর অনুপাত সমান লেখো।", "Set the ratios of matching sides equal.", b2)


register(Solver("similar_triangles", 14, "সদৃশ ত্রিভুজ", "Similar triangles", {"side_ratio": "[a, b]", "a1": "side in first", "a2": "matching side in second", "b1": "another side in first"},
                _rec_similar, _solve_similar, ["Two similar triangles have sides in the ratio 3:5. Find the ratio of their areas."]))


POLY_NAMES = {"equilateral triangle": 3, "সমবাহু ত্রিভুজ": 3, "square": 4, "বর্গ": 4, "pentagon": 5, "পঞ্চভুজ": 5, "hexagon": 6, "ষড়ভুজ": 6,
              "heptagon": 7, "সপ্তভুজ": 7, "octagon": 8, "অষ্টভুজ": 8}


def _rec_symmetry(text: str):
    if not has(text, "symmetry", "প্রতিসাম্য", "প্রতিসমতা"):
        return None
    low = text.lower()
    n = next((v for k, v in POLY_NAMES.items() if k in low), None)
    m = re.search(r"(\d+)\s*-?\s*(?:sided|বাহুবিশিষ্ট)", to_ascii_digits(low))
    if m:
        n = int(m.group(1))
    if has(text, "scalene", "বিষমবাহু"):
        n = 0
    if has(text, "isosceles", "সমদ্বিবাহু"):
        n = -2
    return {"n": n} if n is not None else None


def _solve_symmetry(p: dict) -> Result:
    n = p["n"]
    if n == 0:
        return Result("symmetry", "0 lines, rotational order 1", "০টি রেখা, ঘূর্ণন ক্রম ১", [Step("বিষমবাহু ত্রিভুজের কোনো প্রতিসাম্য রেখা নেই।", "A scalene triangle has no line of symmetry.")], "", "", 0)
    if n == -2:
        return Result("symmetry", "1 line, rotational order 1", "১টি রেখা, ঘূর্ণন ক্রম ১", [Step("সমদ্বিবাহু ত্রিভুজের শীর্ষ থেকে ভূমির মধ্যবিন্দু পর্যন্ত একটি প্রতিসাম্য রেখা।", "An isosceles triangle has one line of symmetry, from the vertex to the middle of the base.")], "", "", 1)
    steps = [Step(bn(f"সুষম {n} বাহুর বহুভুজের প্রতিসাম্য রেখা {n}টি।"), f"A regular {n}-sided polygon has {n} lines of symmetry."),
             Step(bn(f"ঘূর্ণন প্রতিসাম্যের ক্রম {n}, ঘূর্ণন কোণ 360° ÷ {n} = {_f(360 / n)}°"), f"Order of rotational symmetry {n}, angle of rotation 360° ÷ {n} = {_f(360 / n)}°")]
    ans = f"{n} lines, rotational order {n}, angle {_f(360 / n)}°"
    return Result("symmetry", ans, bn(f"{n}টি রেখা, ঘূর্ণন ক্রম {n}, কোণ {_f(360 / n)}°"), steps, "সুষম বহুভুজে বাহু যতটি, প্রতিসাম্য রেখাও ততটি।",
                  "A regular polygon has as many lines of symmetry as sides.", n)


register(Solver("symmetry", 14, "প্রতিসমতা", "Symmetry", {"n": "number of sides of a regular polygon (0 = scalene triangle)"}, _rec_symmetry, _solve_symmetry,
                ["How many lines of symmetry does a regular hexagon have?"]))


# ================================================================ Ch 16: more mensuration

def _rec_mensuration_more(text: str):
    t = to_ascii_digits(text).lower()
    d = _deg_numbers(text)
    ns = numbers(re.sub(r"\d+(?:\.\d+)?\s*(?:°|degree|ডিগ্রি)", "", t))
    if has(text, "arc", "চাপ", "sector", "বৃত্তকলা") and d and ns:
        if has(text, "°c", "তাপমাত্রা", "গ্যাস", "স্থির চাপ", "atm", "ml", "লিটার", "pascal", "প্যাসকেল", "pressure", "kelvin", "কেলভিন", "চার্লস", "বয়েল"):
            return None
        return {"kind": "arc", "r": ns[0], "angle": d[0], "sector": has(text, "sector", "বৃত্তকলা", "area", "ক্ষেত্রফল")}
    if has(text, "hexagon", "ষড়ভুজ") and ns:
        return {"kind": "hexagon", "side": ns[0]}
    if has(text, "path", "রাস্তা", "rasta") and len(ns) >= 3:
        inside = has(text, "inside", "ভিতরে", "ভেতরে", "within")
        return {"kind": "path", "length": ns[0], "width": ns[1], "path": ns[2], "inside": inside}
    if has(text, "diagonal", "কর্ণ") and has(text, "cube", "ঘনক") and ns:
        return {"kind": "cube_diag", "side": ns[0]}
    if has(text, "diagonal", "কর্ণ") and has(text, "cuboid", "rectangular solid", "আয়তাকার ঘনবস্তু", "আয়তাকার ঘনবস্তু", "box") and len(ns) >= 3:
        return {"kind": "cuboid_diag", "dims": ns[:3]}
    if has(text, "curved surface", "বক্রতল") and has(text, "cylinder", "বেলন") and len(ns) >= 2:
        if has(text, "volume", "আয়তন", "আয়তন", "diameter", "total surface") or re.search(r"height.*radius|উচ্চতা.*ব্যাসার্ধ", t):
            return None
        return {"kind": "cyl_curved", "r": ns[0], "h": ns[1]}
    if has(text, "triangle", "ত্রিভুজ") and d and len(ns) >= 2 and has(text, "included", "অন্তর্ভুক্ত", "between"):
        return {"kind": "two_sides_angle", "a": ns[0], "b": ns[1], "angle": d[0]}
    if has(text, "isosceles", "সমদ্বিবাহু") and has(text, "area", "ক্ষেত্রফল") and len(ns) >= 2:
        return {"kind": "isosceles_area", "equal": ns[0], "base": ns[1]}
    if has(text, "circle", "বৃত্ত") and has(text, "radius", "ব্যাসার্ধ") and has(text, "circumference is", "পরিধি", "area is", "ক্ষেত্রফল") and ns:
        if re.search(r"(circumference|পরিধি)\D{0,15}\d", t):
            return {"kind": "radius_from", "circumference": ns[0]}
        if re.search(r"(area|ক্ষেত্রফল)\D{0,15}\d", t):
            return {"kind": "radius_from", "area": ns[0]}
    return None


def _solve_mensuration_more(p: dict) -> Result:
    k = p["kind"]
    pi = sp.pi
    if k == "arc":
        r, a = sp.nsimplify(p["r"]), sp.nsimplify(p["angle"])
        L = 2 * pi * r * a / 360
        steps = [Step("চাপের দৈর্ঘ্য s = (θ/360°) × 2πr", "Arc length s = (θ/360°) × 2πr"), Step(bn(f"= ({show(a)}/360) × 2π × {show(r)} = {num(L)}"), f"= ({show(a)}/360) × 2π × {show(r)} = {num(L)}")]
        ans = f"arc {num(L)}"
        if p.get("sector"):
            A = pi * r ** 2 * a / 360
            steps.append(Step(bn(f"বৃত্তকলার ক্ষেত্রফল = (θ/360°) × πr² = {num(A)}"), f"Sector area = (θ/360°) × πr² = {num(A)}"))
            ans += f", sector area {num(A)}"
        return Result("mensuration_more", ans, bn(ans.replace("arc", "চাপ").replace("sector area", "বৃত্তকলার ক্ষেত্রফল")), steps, "পুরো বৃত্তের কত ভাগ? θ/360।", "What fraction of the circle? θ/360.", float(L))
    if k == "hexagon":
        a = sp.nsimplify(p["side"]); A = 3 * sp.sqrt(3) / 2 * a ** 2
        steps = [Step("সুষম ষড়ভুজ = ৬টি সমবাহু ত্রিভুজ; ক্ষেত্রফল = 6 × (√3/4)a²", "A regular hexagon = 6 equilateral triangles; area = 6 × (√3/4)a²"), Step(bn(f"= (3√3/2) × {show(a)}² = {num(A)}"), f"= (3√3/2) × {show(a)}² = {num(A)}")]
        return Result("mensuration_more", num(A), bn(num(A)), steps, "ষড়ভুজকে ৬টি সমবাহু ত্রিভুজে ভাগ করো।", "Split it into 6 equilateral triangles.", float(A))
    if k == "path":
        L, W, w = [sp.nsimplify(p[x]) for x in ("length", "width", "path")]
        if p["inside"]:
            A = L * W - (L - 2 * w) * (W - 2 * w); how = (f"{show(L)}×{show(W)} − ({show(L)}−2×{show(w)})×({show(W)}−2×{show(w)})", "ভেতরের")
        else:
            A = (L + 2 * w) * (W + 2 * w) - L * W; how = (f"({show(L)}+2×{show(w)})×({show(W)}+2×{show(w)}) − {show(L)}×{show(W)}", "বাইরের")
        steps = [Step(bn(f"রাস্তার ক্ষেত্রফল = {how[0]} = {show(A)}"), f"Path area = {how[0]} = {show(A)}")]
        return Result("mensuration_more", show(A), bn(show(A)), steps, "বড় আয়তক্ষেত্র থেকে ছোটটা বাদ দাও।", "Big rectangle minus small rectangle.", float(A))
    if k == "cube_diag":
        a = sp.nsimplify(p["side"]); d = sp.sqrt(3) * a
        steps = [Step("ঘনকের কর্ণ = √3 a", "Cube diagonal = √3 a"), Step(bn(f"= √3 × {show(a)} = {num(d)}"), f"= √3 × {show(a)} = {num(d)}")]
        return Result("mensuration_more", num(d), bn(num(d)), steps, "", "", float(d))
    if k == "cuboid_diag":
        a, b, c = [sp.nsimplify(v) for v in p["dims"]]; d = sp.sqrt(a * a + b * b + c * c)
        steps = [Step("কর্ণ = √(a² + b² + c²)", "Diagonal = √(a² + b² + c²)"), Step(bn(f"= √({show(a)}² + {show(b)}² + {show(c)}²) = {num(d)}"), f"= √({show(a)}² + {show(b)}² + {show(c)}²) = {num(d)}")]
        return Result("mensuration_more", num(d), bn(num(d)), steps, "", "", float(d))
    if k == "cyl_curved":
        r, h = sp.nsimplify(p["r"]), sp.nsimplify(p["h"]); A = 2 * pi * r * h
        steps = [Step("বক্রতলের ক্ষেত্রফল = 2πrh", "Curved surface = 2πrh"), Step(bn(f"= 2π × {show(r)} × {show(h)} = {num(A)}"), f"= 2π × {show(r)} × {show(h)} = {num(A)}")]
        return Result("mensuration_more", num(A), bn(num(A)), steps, "", "", float(A))
    if k == "two_sides_angle":
        a, b, C = sp.nsimplify(p["a"]), sp.nsimplify(p["b"]), sp.nsimplify(p["angle"])
        A = sp.nsimplify(sp.simplify(a * b * sp.sin(C * pi / 180) / 2))
        steps = [Step("ক্ষেত্রফল = ½ ab sinC", "Area = ½ ab sin C"), Step(bn(f"= ½ × {show(a)} × {show(b)} × sin{show(C)}° = {num(A)}"), f"= ½ × {show(a)} × {show(b)} × sin{show(C)}° = {num(A)}")]
        return Result("mensuration_more", num(A), bn(num(A)), steps, "", "", float(A))
    if k == "isosceles_area":
        a, b = sp.nsimplify(p["equal"]), sp.nsimplify(p["base"])
        A = b / 4 * sp.sqrt(4 * a * a - b * b)
        steps = [Step("সমদ্বিবাহু ত্রিভুজ: ক্ষেত্রফল = (b/4)√(4a² − b²)", "Isosceles triangle: area = (b/4)√(4a² − b²)"), Step(bn(f"a = {show(a)}, b = {show(b)} → {num(A)}"), f"a = {show(a)}, b = {show(b)} → {num(A)}")]
        return Result("mensuration_more", num(A), bn(num(A)), steps, "", "", float(A))
    if k == "radius_from":
        if "circumference" in p:
            r = sp.nsimplify(p["circumference"]) / (2 * pi); f = ("r = পরিধি ÷ 2π", "r = circumference ÷ 2π")
        else:
            r = sp.sqrt(sp.nsimplify(p["area"]) / pi); f = ("r = √(ক্ষেত্রফল ÷ π)", "r = √(area ÷ π)")
        steps = [Step(*f), Step(bn(f"= {num(r)}"), f"= {num(r)}")]
        return Result("mensuration_more", num(r), bn(num(r)), steps, "", "", float(r))
    raise ValueError("unknown kind")


register(Solver("mensuration_more", 16, "পরিমিতি (চাপ, ষড়ভুজ, রাস্তা, কর্ণ ইত্যাদি)", "Mensuration: arcs, hexagons, paths, diagonals and more",
                {"kind": "arc|hexagon|path|cube_diag|cuboid_diag|cyl_curved|two_sides_angle|isosceles_area|radius_from", "...": "measurements"},
                _rec_mensuration_more, _solve_mensuration_more, ["Find the length of an arc of a circle of radius 7 cm subtending 60°",
                                                                "A garden 30 m by 20 m has a path 2 m wide outside it. Find the area of the path.",
                                                                "If each side of a regular hexagon is 5 cm, find its area."]))


# ================================================================ generic: word problems (AI forms the equations, SymPy solves)

def _rec_word(text: str):
    return None  # only reached through the AI extractor


def _solve_word(p: dict) -> Result:
    eqs = p.get("equations") or []
    unknowns = [sp.Symbol(u) for u in p.get("unknowns") or []]
    if not eqs or not unknowns:
        raise ValueError("need equations and unknowns")
    letters = "".join(sorted({str(u) for u in unknowns}))
    E = [sp.Eq(parse(e.split("=")[0], letters), parse(e.split("=")[1], letters)) for e in eqs]
    sols = sp.solve(E, unknowns, dict=True)
    sols = [s for s in sols if all(v.is_real and (not p.get("positive") or v > 0) for v in s.values())]
    if not sols:
        raise ValueError("no valid solution")
    s = sols[0]
    meaning = p.get("meaning") or {}
    steps = [Step(bn(f"ধরি {', '.join(f'{u} = {meaning.get(str(u), str(u))}' for u in unknowns)}"), f"Let {', '.join(f'{u} = {meaning.get(str(u), str(u))}' for u in unknowns)}")]
    for e in E:
        steps.append(Step(bn(f"শর্ত অনুযায়ী: {show(e.lhs)} = {show(e.rhs)}"), f"From the conditions: {show(e.lhs)} = {show(e.rhs)}"))
    ans = ", ".join(f"{u} = {num(s[u])}" for u in unknowns)
    steps.append(Step(bn(f"সমাধান করে: {ans}"), f"Solving: {ans}"))
    if p.get("answer_expression"):
        v = sp.nsimplify(parse(p["answer_expression"], letters).subs(s))
        steps.append(Step(bn(f"নির্ণেয় মান = {num(v)}"), f"Required value = {num(v)}"))
        ans = num(v)
    return Result("word_problem", ans, bn(ans), steps, "অজানা রাশিটাকে x ধরে শর্তগুলো সমীকরণে লেখো।", "Call the unknown x and turn each condition into an equation.", s)


register(Solver("word_problem", 5, "কথায় লেখা সমস্যা (সমীকরণ গঠন)", "Word problems (forming equations)",
                {"unknowns": "list of single letters", "meaning": "dict letter -> what it stands for", "equations": "list of equations in those letters (copy numbers exactly, do not solve)",
                 "positive": "true if the answer must be positive (ages, lengths, counts)", "answer_expression": "optional expression of the unknowns that is asked"},
                _rec_word, _solve_word, ["Sum of the ages of father and son is 70 years. 7 years ago the ratio of their ages was 5:2. Find their present ages."]))


# ================================================================ common word problems without AI: ages, two-digit numbers

def _rec_ages(text: str):
    if not has(text, "age", "বয়স", "বয়স", "boyosh", "boyos"):
        return None
    t = to_ascii_digits(text).lower()
    s = re.search(r"(?:sum|total|যোগফল|সমষ্টি)\D{0,40}?(\d+)", t) or re.search(r"(\d+)\s*(?:years?|বছর)\D{0,10}(?:যোগফল|সমষ্টি)", t)
    r = re.search(r"(\d+)\s*:\s*(\d+)", t)
    when = re.search(r"(\d+)\s*(?:years?|বছর)\s*(ago|before|পূর্বে|আগে|after|later|hence|পরে)", t)
    times = re.search(r"(\d+)\s*(?:times|গুণ)", t)
    if not s or not (r or times):
        return None
    shift = 0
    if when:
        shift = -int(when.group(1)) if when.group(2) in ("ago", "before", "পূর্বে", "আগে") else int(when.group(1))
    return {"sum": int(s.group(1)), "ratio": [int(r.group(1)), int(r.group(2))] if r else [int(times.group(1)), 1], "shift": shift}


def _solve_ages(p: dict) -> Result:
    S, (a, b), k = p["sum"], p["ratio"], p["shift"]
    x = sp.Symbol("x")
    eq = sp.Eq(b * (x + k), a * (S - x + k))
    big = sp.solve(eq, x)[0]
    small = S - big
    when_bn = "এখন" if k == 0 else (f"{-k} বছর আগে" if k < 0 else f"{k} বছর পরে")
    when_en = "now" if k == 0 else (f"{-k} years ago" if k < 0 else f"{k} years later")
    sign = "−" if k < 0 else "+"
    steps = [Step(bn(f"ধরি বড়জনের বর্তমান বয়স x বছর, তাহলে ছোটজনের {S} − x বছর।"), f"Let the older one's present age be x; the younger one's is {S} − x."),
             Step(bn(f"{when_bn} বয়স: x {sign} {abs(k)} এবং {S} − x {sign} {abs(k)}") if k else bn(f"x : ({S} − x) = {a} : {b}"),
                  f"Ages {when_en}: x {sign} {abs(k)} and {S} − x {sign} {abs(k)}" if k else f"x : ({S} − x) = {a} : {b}"),
             Step(bn(f"শর্ত: {b}(x {sign} {abs(k)}) = {a}({S} − x {sign} {abs(k)})" if k else f"{b}x = {a}({S} − x)"),
                  f"Condition: {b}(x {sign} {abs(k)}) = {a}({S} − x {sign} {abs(k)})" if k else f"{b}x = {a}({S} − x)"),
             Step(bn(f"সমাধান করে x = {show(big)}, অন্যজন = {show(small)}"), f"Solving: x = {show(big)}, the other = {show(small)}")]
    if big <= 0 or small <= 0 or not big.is_integer:
        raise ValueError("ages do not come out sensibly")
    ans = f"{show(big)} years and {show(small)} years"
    return Result("word_ages", ans, bn(f"{show(big)} বছর ও {show(small)} বছর"), steps, "বর্তমান বয়স x ধরো; কত বছর আগে/পরে হলে দুজনের বয়সেই সেটা যোগ/বিয়োগ করো।",
                  "Let the present age be x; add or subtract the years for both people.", (big, small))


register(Solver("word_ages", 5, "বয়স বিষয়ক সমস্যা", "Age problems", {"sum": "sum of present ages", "ratio": "[older, younger] ratio", "shift": "years (+ later, − ago)"},
                _rec_ages, _solve_ages, ["Sum of the ages of father and son is 70 years. 7 years ago the ratio of their ages was 5:2. Find their present ages."]))


def _rec_digits(text: str):
    if not has(text, "digit", "অঙ্ক", "ongko"):
        return None
    t = to_ascii_digits(text).lower()
    s = re.search(r"(?:sum of (?:the )?(?:its )?(?:two )?digits|অঙ্কদ্বয়ের যোগফল|অঙ্ক দুইটির যোগফল)\D{0,40}?(\d+)", t)
    d = re.search(r"(?:increase|decrease|more|less|বৃদ্ধি|বাড়ে|কমে|হ্রাস|বড়|ছোট)\D{0,20}?(\d+)|(\d+)\s*(?:more|less|বেশি|কম|বৃদ্ধি|হ্রাস)", t)
    if not s or not d or not has(text, "interchang", "revers", "স্থান বিনিময়", "উল্টে", "বিপরীত"):
        return None
    grows = has(text, "increase", "more", "বৃদ্ধি", "বাড়ে", "বেশি", "বড়")
    return {"digit_sum": int(s.group(1)), "change": int(d.group(1) or d.group(2)), "grows": grows}


def _solve_digits(p: dict) -> Result:
    S, D = p["digit_sum"], p["change"]
    # number 10a + b, reversed 10b + a; reversed − original = 9(b − a)
    diff = D if p["grows"] else -D
    if diff % 9:
        raise ValueError("difference must be a multiple of 9")
    ba = diff // 9
    b = sp.Rational(S + ba, 2); a = S - b
    if not (a.is_integer and b.is_integer and 1 <= a <= 9 and 0 <= b <= 9):
        raise ValueError("no such number")
    n = 10 * a + b
    steps = [Step("ধরি দশকের অঙ্ক x, এককের অঙ্ক y; সংখ্যাটি 10x + y, অঙ্ক উল্টালে 10y + x।", "Let the tens digit be x and units y; the number is 10x + y, reversed it is 10y + x."),
             Step(bn(f"x + y = {S}"), f"x + y = {S}"),
             Step(bn(f"(10y + x) − (10x + y) = {diff} → 9(y − x) = {diff} → y − x = {ba}"), f"(10y + x) − (10x + y) = {diff} → 9(y − x) = {diff} → y − x = {ba}"),
             Step(bn(f"সমাধান করে x = {a}, y = {b}; সংখ্যাটি {n}"), f"Solving: x = {a}, y = {b}; the number is {n}")]
    return Result("word_digits", str(n), bn(str(n)), steps, "সংখ্যাটাকে 10x + y লেখো।", "Write the number as 10x + y.", n)


register(Solver("word_digits", 5, "অঙ্ক বিষয়ক সমস্যা", "Two-digit number problems", {"digit_sum": "sum of digits", "change": "change when digits swap", "grows": "true if it increases"},
                _rec_digits, _solve_digits, ["The sum of the digits of a two-digit number is 9. If the digits are interchanged the number increases by 27. Find the number."]))


# ================================================================ Ch 10: angle of depression

def _rec_depression(text: str):
    if not has(text, "depression", "অবনতি", "obonoti"):
        return None
    d = _deg_numbers(text)
    rest = re.sub(r"\d+(?:\.\d+)?\s*(?:°|degree|ডিগ্রি)", "", to_ascii_digits(text)).lower()
    ns = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", rest)]
    if not d or not ns:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:m|metre|meter|মিটার)?\s*(?:away|from the foot|দূরে|দূরত্বে)", rest) or \
        re.search(r"(?:distance|দূরত্ব)\D{0,20}?(\d+(?:\.\d+)?)", rest)
    if m and not re.search(r"(?:high|tall|উঁচু|উচ্চতা)\D{0,8}" + re.escape(m.group(1)), rest):
        return {"angle": d[0], "distance": float(m.group(1))}
    return {"angle": d[0], "height": ns[0]}


def _solve_depression(p: dict) -> Result:
    a = sp.nsimplify(p["angle"])
    t = sp.tan(a * sp.pi / 180)
    steps = [Step(bn(f"উপরের বিন্দু থেকে অবনতি কোণ = নিচের বিন্দু থেকে উন্নতি কোণ = {show(a)}° (একান্তর কোণ)"),
                  f"The angle of depression from the top equals the angle of elevation from the bottom = {show(a)}° (alternate angles)")]
    if "height" in p:
        h = sp.nsimplify(p["height"]); v = sp.nsimplify(sp.simplify(h / t))
        steps += [Step(bn(f"tan{show(a)}° = উচ্চতা/দূরত্ব = {show(h)}/x"), f"tan{show(a)}° = height/distance = {show(h)}/x"),
                  Step(bn(f"x = {show(h)} ÷ tan{show(a)}° = {num(v)}"), f"x = {show(h)} ÷ tan{show(a)}° = {num(v)}")]
        ans = f"distance {num(v)} m"; ans_bn = f"দূরত্ব {num(v)} মিটার"
    else:
        dd = sp.nsimplify(p["distance"]); v = sp.nsimplify(sp.simplify(dd * t))
        steps += [Step(bn(f"tan{show(a)}° = h/{show(dd)}"), f"tan{show(a)}° = h/{show(dd)}"),
                  Step(bn(f"h = {show(dd)} × tan{show(a)}° = {num(v)}"), f"h = {show(dd)} × tan{show(a)}° = {num(v)}")]
        ans = f"height {num(v)} m"; ans_bn = f"উচ্চতা {num(v)} মিটার"
    return Result("angle_depression", ans, bn(ans_bn), steps, "অবনতি কোণকে নিচ থেকে উন্নতি কোণ হিসেবে ভাবো।",
                  "Think of the depression angle as the elevation angle from the ground.", float(v))


register(Solver("angle_depression", 10, "অবনতি কোণ", "Angle of depression", {"angle": "angle of depression", "height": "height of the top (or)", "distance": "horizontal distance"},
                _rec_depression, _solve_depression, ["From the top of a 50 m tower the angle of depression of a boat is 30°. How far is the boat?"]))
