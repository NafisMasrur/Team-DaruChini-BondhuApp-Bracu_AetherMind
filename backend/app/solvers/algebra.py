"""Chapters 1-5, 11-13: numbers, sets, algebra, exponents and logs, equations, ratio, series."""
import re
from fractions import Fraction

import sympy as sp

from .base import Result, Solver, Step, bn, clean, has, math_spans, num, numbers, parse, register, show

x, y = sp.symbols("x y")


# ================================================================ Ch 5: equations in one variable

def _rec_equation(text: str):
    if re.search(r"[<≤>≥|]", text):
        return None
    t = clean(text)
    eqs = re.findall(r"[0-9a-z+\-*/^(). ]+=[0-9a-z+\-*/^(). ]+", t.lower())
    words = r"(?!(?:sqrt|sin|cos|tan|log)\b)[a-z]{2,}"
    eqs = [re.sub(rf"^\s*(?:{words}\s+)+", "", re.sub(rf"(?:\s+{words})+\s*$", "", e)) for e in eqs]
    eqs = [e for e in eqs if "x" in e and "y" not in e]
    if len(eqs) == 1 and not has(text, "log"):
        want_disc = has(text, "discriminant", "নিশ্চায়ক", "নিরূপক")
        return {"equation": eqs[0].strip(), "want_disc": want_disc}
    return None


def _solve_equation(p: dict) -> Result:
    left, right = p["equation"].split("=", 1)
    L, R = parse(left, "x"), parse(right, "x")
    if any(isinstance(a, sp.Pow) and a.exp.has(x) for a in sp.preorder_traversal(L - R)):
        return _solve_exponential(L, R)
    if any(isinstance(a, sp.Pow) and a.base.has(x) and not a.exp.is_Integer for a in sp.preorder_traversal(L - R)):
        return _solve_surd_eq(L, R)
    expr = sp.together(L - R)
    numer, denom = sp.fraction(expr)
    numer = sp.expand(numer)
    steps = [Step(bn(f"দেওয়া আছে: {show(L)} = {show(R)}"), f"Given: {show(L)} = {show(R)}")]
    if denom != 1:
        steps.append(Step(bn(f"হর দিয়ে দুই পক্ষকে গুণ করি (হর ≠ ০): {show(numer)} = 0"),
                          f"Multiply both sides by the denominator (it can't be 0): {show(numer)} = 0"))
    else:
        steps.append(Step(bn(f"সব পদ বাম পক্ষে আনি: {show(numer)} = 0"), f"Bring every term to the left: {show(numer)} = 0"))
    deg = sp.degree(numer, x) if numer.has(x) else 0
    if deg == 1:
        a, b = sp.Poly(numer, x).all_coeffs()
        steps.append(Step(bn(f"{show(a)}x = {show(-b)}"), f"{show(a)}x = {show(-b)}"))
        hint = ("x আছে এমন পদ এক পক্ষে, ধ্রুবক অন্য পক্ষে নাও।", "Put the x terms on one side and the numbers on the other.")
    elif deg == 2:
        a, b, c = sp.Poly(numer, x).all_coeffs()
        f = sp.factor(numer)
        if f != numer and len(sp.Add.make_args(f)) == 1:
            steps.append(Step(bn(f"উৎপাদকে বিশ্লেষণ: {show(f)} = 0"), f"Factorise: {show(f)} = 0"))
            steps.append(Step("প্রতিটি উৎপাদক = ০ ধরি।", "Set each factor equal to 0."))
        else:
            disc = b**2 - 4*a*c
            steps.append(Step(bn(f"a = {show(a)}, b = {show(b)}, c = {show(c)}; নিরূপক b² − 4ac = {show(disc)}"),
                              f"a = {show(a)}, b = {show(b)}, c = {show(c)}; discriminant b² − 4ac = {show(disc)}"))
            steps.append(Step("x = (−b ± √(b² − 4ac)) / 2a সূত্র ব্যবহার করি।", "Use x = (−b ± √(b² − 4ac)) / 2a."))
        hint = ("সব পদ এক পক্ষে এনে উৎপাদকে ভাঙা যায় কি না দেখো।", "Bring everything to one side and try to factorise.")
    else:
        hint = ("সমীকরণটা সরল করে x বের করো।", "Simplify, then solve for x.")
    if deg == 2 and p.get("want_disc"):
        a, b, c = sp.Poly(numer, x).all_coeffs()
        disc = sp.simplify(b**2 - 4*a*c)
        nature_bn = "মূলদ্বয় বাস্তব ও অসমান" if disc > 0 else ("মূলদ্বয় বাস্তব ও সমান" if disc == 0 else "মূলদ্বয় জটিল (অবাস্তব ও অনুবন্ধী)")
        nature_en = "two distinct real roots" if disc > 0 else ("two equal real roots" if disc == 0 else "two complex conjugate roots")
        steps.append(Step(bn(f"a = {show(a)}, b = {show(b)}, c = {show(c)}"), f"a = {show(a)}, b = {show(b)}, c = {show(c)}"))
        steps.append(Step(bn(f"নিশ্চায়ক (Discriminant) D = b² − 4ac = ({show(b)})² − 4({show(a)})({show(c)}) = {show(disc)} ({nature_bn})"),
                          f"Discriminant D = b² − 4ac = {show(disc)} ({nature_en})"))
        return Result("equation_one_var", f"D = {show(disc)} ({nature_en})", bn(f"নিশ্চায়ক D = {show(disc)} ({nature_bn})"),
                      steps, "দ্বিঘাত সমীকরণ ax² + bx + c = 0 এর নিশ্চায়ক D = b² − 4ac।",
                      "For ax² + bx + c = 0, the discriminant is D = b² − 4ac.", disc)
    sols = [s for s in sp.solve(sp.Eq(numer, 0), x) if denom == 1 or sp.simplify(denom.subs(x, s)) != 0]
    real = [s for s in sols if s.is_real]
    if not real:
        if sols:
            c_en = ", ".join(f"x = {show(s).replace('I', 'i')}" for s in sols)
            ans_en = f"No real solution (complex roots: {c_en})"
            ans_bn = f"বাস্তব সমাধান নেই (জটিল মূল: {bn(c_en)})"
        else:
            ans_en, ans_bn = "No real solution", "বাস্তব সমাধান নেই"
    else:
        ans_en = ", ".join(f"x = {num(s)}" for s in real)
        ans_bn = bn(ans_en)
    steps.append(Step(bn(f"সমাধান: {ans_en}"), f"Solution: {ans_en}"))
    if real and denom == 1:
        s0 = real[0]
        steps.append(Step(bn(f"যাচাই: x = {show(s0)} বসালে বাম পক্ষ = {show(sp.simplify(L.subs(x, s0)))}, ডান পক্ষ = {show(sp.simplify(R.subs(x, s0)))}"),
                          f"Check: with x = {show(s0)}, left = {show(sp.simplify(L.subs(x, s0)))}, right = {show(sp.simplify(R.subs(x, s0)))}"))
    return Result("equation_one_var", ans_en, ans_bn, steps, hint[0], hint[1], real)


def _same_base(n):
    n = sp.nsimplify(n)
    if not (n.is_Rational and n > 0):
        return None
    for b in (2, 3, 5, 6, 7, 10, 11, 13):
        for target in (n, 1 / n):
            if target.is_Integer and target > 1:
                k = sp.log(target, b)
                if sp.nsimplify(k).is_Integer:
                    return b, (k if target == n else -k)
    return None


def _solve_exponential(L, R) -> Result:
    steps = [Step(bn(f"দেওয়া আছে: {show(L)} = {show(R)}"), f"Given: {show(L)} = {show(R)}")]
    pw = next(a for a in sp.preorder_traversal(L - R) if isinstance(a, sp.Pow) and a.exp.has(x))
    b0 = pw.base
    other = R if pw in sp.preorder_traversal(L) else L
    sb = _same_base(other) if not other.has(x) else None
    if sb and _same_base(b0):
        base = sb[0]
        bb = _same_base(b0)
        if bb[0] == base:
            steps.append(Step(bn(f"দুই পক্ষকে {base} এর ঘাত হিসেবে লিখি: {show(other)} = {base}^{show(sb[1])}, {show(b0)} = {base}^{show(bb[1])}"),
                              f"Write both sides as powers of {base}: {show(other)} = {base}^{show(sb[1])}, {show(b0)} = {base}^{show(bb[1])}"))
            steps.append(Step("ভিত্তি সমান হলে ঘাতও সমান: aᵐ = aⁿ ⇒ m = n", "Equal bases mean equal powers: aᵐ = aⁿ ⇒ m = n"))
    sols = [s_ for s_ in sp.solve(sp.Eq(L, R), x) if s_.is_real]
    if not sols:
        raise ValueError("no real solution")
    ans = ", ".join(f"x = {num(s_)}" for s_ in sols)
    steps.append(Step(bn(f"সমাধান: {ans}"), f"Solution: {ans}"))
    steps.append(Step(bn(f"যাচাই: x = {show(sols[0])} বসালে বাম পক্ষ = {show(sp.simplify(L.subs(x, sols[0])))}"),
                      f"Check: with x = {show(sols[0])}, left side = {show(sp.simplify(L.subs(x, sols[0])))}"))
    return Result("equation_one_var", ans, bn(ans), steps, "দুই পক্ষকে একই ভিত্তির ঘাত হিসেবে লেখো, তারপর ঘাত সমান ধরো।",
                  "Write both sides as powers of the same base, then set the powers equal.", sols)


def _solve_surd_eq(L, R) -> Result:
    steps = [Step(bn(f"দেওয়া আছে: {show(L)} = {show(R)}"), f"Given: {show(L)} = {show(R)}"),
             Step(bn(f"বর্গ করে: {show(sp.expand(L ** 2))} = {show(sp.expand(R ** 2))}"), f"Square both sides: {show(sp.expand(L ** 2))} = {show(sp.expand(R ** 2))}")]
    cands = [c for c in sp.solve(sp.Eq(L ** 2, R ** 2), x) if c.is_real]
    good = [c for c in cands if abs(complex((L - R).subs(x, c).evalf())) < 1e-9]
    bad_ = [c for c in cands if c not in good]
    if bad_:
        steps.append(Step(bn(f"যাচাই করে দেখি: x = {', '.join(show(c) for c in bad_)} মূল সমীকরণ মানে না, বাদ।"),
                          f"Check in the original: x = {', '.join(show(c) for c in bad_)} does not satisfy it, so drop it."))
    if not good:
        return Result("equation_one_var", "No solution", "সমাধান নেই", steps, "", "", [])
    ans = ", ".join(f"x = {num(c)}" for c in good)
    steps.append(Step(bn(f"সমাধান: {ans}"), f"Solution: {ans}"))
    return Result("equation_one_var", ans, bn(ans), steps, "বর্গমূল সরাতে বর্গ করো, পরে অবশ্যই মূল সমীকরণে যাচাই করো।",
                  "Square to remove the root, then always check in the original equation.", good)


register(Solver("equation_one_var", 5, "এক চলকবিশিষ্ট সমীকরণ", "Equations in one variable",
                {"equation": "the equation in x, e.g. '3x - 5 = 2x + 7' or 'x^2 - 5x + 6 = 0'"},
                _rec_equation, _solve_equation, ["3x - 5 = 2x + 7", "x^2 - 5x + 6 = 0", "1/(x-1) + 1/(x+1) = 1"]))


# ================================================================ Ch 12: simultaneous equations

def _rec_simul(text: str):
    t = clean(text).lower()
    # 'x+y=5 x-y=1': a missing comma between two equations
    t = re.sub(r"(=\s*-?\d+(?:\.\d+)?)\s+(?=[-+(]?\s*\d*\s*[xy][^=]*=)", r"\1, ", t)
    eqs = [e.strip() for e in re.findall(r"[0-9xy+\-*/^(). ]+=[0-9xy+\-*/^(). ]+", t)]
    eqs = [e for e in eqs if "x" in e or "y" in e]
    if len(eqs) == 2 and any("y" in e for e in eqs):
        return {"equations": eqs}
    return None


def _solve_simul(p: dict) -> Result:
    E = [sp.Eq(parse(e.split("=")[0], "xy"), parse(e.split("=")[1], "xy")) for e in p["equations"]]
    std = [sp.expand(e.lhs - e.rhs) for e in E]
    steps = [Step(bn(f"({i+1}) {show(e.lhs)} = {show(e.rhs)}"), f"({i+1}) {show(e.lhs)} = {show(e.rhs)}") for i, e in enumerate(E)]
    linear = all(sp.Poly(s, x, y).total_degree() <= 1 for s in std)
    if linear:
        (a1, b1), (a2, b2) = [(s.coeff(x), s.coeff(y)) for s in std]
        steps.append(Step(bn(f"x এর সহগ সমান করতে (১) কে {show(a2)} এবং (২) কে {show(a1)} দিয়ে গুণ করে বিয়োগ করি (অপনয়ন পদ্ধতি)।"),
                          f"Multiply (1) by {show(a2)} and (2) by {show(a1)} so the x terms match, then subtract (elimination)."))
        elim = sp.expand(a2 * std[0] - a1 * std[1])
        steps.append(Step(bn(f"পাই: {show(elim)} = 0"), f"We get: {show(elim)} = 0"))
    sol = sp.solve(E, [x, y], dict=True)
    if not sol:
        return Result("simultaneous", "No solution (the lines are parallel)", "সমাধান নেই (রেখা দুটি সমান্তরাল)", steps,
                      "", "", None)
    s = sol[0]
    if linear:
        steps.append(Step(bn(f"y = {show(s[y])}"), f"y = {show(s[y])}"))
        steps.append(Step(bn(f"y এর মান (১) এ বসিয়ে x = {show(s[x])}"), f"Put y into (1): x = {show(s[x])}"))
    ans = "; ".join(f"x = {num(d[x])}, y = {num(d[y])}" for d in sol if d[x].is_real)
    steps.append(Step(bn(f"সমাধান: {ans}"), f"Solution: {ans}"))
    steps.append(Step(bn(f"যাচাই: (২) এ বসালে {show(E[1].lhs.subs(s))} = {show(E[1].rhs.subs(s))} ✓"),
                      f"Check in (2): {show(E[1].lhs.subs(s))} = {show(E[1].rhs.subs(s))} ✓"))
    return Result("simultaneous", ans, bn(ans), steps, "একটা চলকের সহগ সমান করে বিয়োগ করো, অথবা একটা থেকে মান বের করে অন্যটায় বসাও।",
                  "Make one variable's coefficients equal and subtract, or substitute one equation into the other.", sol)


register(Solver("simultaneous", 12, "দুই চলকবিশিষ্ট সরল সহসমীকরণ", "Simultaneous equations in two variables",
                {"equations": "list of two equations in x and y"}, _rec_simul, _solve_simul,
                ["x + y = 10, x - y = 2", "2x + 3y = 13, 3x - y = 3"]))


# ================================================================ Ch 3: factorisation

def _rec_factor(text: str):
    if not has(text, "factor", "উৎপাদক", "utpadok"):
        return None
    spans = [sp_ for sp_ in math_spans(text) if re.search(r"[a-z]", sp_) and re.search(r"[+\-]", sp_) and "=" not in sp_]
    return {"expression": max(spans, key=len)} if spans else None


def _solve_factor(p: dict) -> Result:
    e = sp.expand(parse(p["expression"]))
    f = sp.factor(e)
    steps = [Step(bn(f"রাশি: {show(e)}"), f"Expression: {show(e)}")]
    syms = sorted(e.free_symbols, key=str)
    if len(syms) == 1 and sp.degree(e, syms[0]) == 2:
        v = syms[0]
        a, b, c = sp.Poly(e, v).all_coeffs()
        pair = next(((m, a*c // m) for m in range(-abs(a*c) - 1, abs(a*c) + 2) if m and a*c % m == 0 and m + a*c // m == b), None) if (a*c).is_Integer and a*c != 0 else None
        if pair:
            m1, m2 = pair
            steps.append(Step(bn(f"এমন দুটি সংখ্যা খুঁজি যাদের গুণফল {show(a*c)} এবং যোগফল {show(b)}: {m1} ও {m2}"),
                              f"Find two numbers with product {show(a*c)} and sum {show(b)}: {m1} and {m2}"))
            steps.append(Step(bn(f"মধ্যপদ ভাঙি: {show(a*v**2)} {'+' if m1 >= 0 else '-'} {abs(m1)}{v} {'+' if m2 >= 0 else '-'} {abs(m2)}{v} {'+' if c >= 0 else '-'} {abs(c)}"),
                              f"Split the middle term: {show(a*v**2)} {'+' if m1 >= 0 else '-'} {abs(m1)}{v} {'+' if m2 >= 0 else '-'} {abs(m2)}{v} {'+' if c >= 0 else '-'} {abs(c)}"))
    else:
        g = sp.gcd_terms(e)
        if g != e:
            steps.append(Step(bn(f"সাধারণ উৎপাদক বের করি: {show(g)}"), f"Take out the common factor: {show(g)}"))
        if sp.degree(e, syms[0]) == 3 if syms else False:
            steps.append(Step("উৎপাদক উপপাদ্য: f(a) = ০ হলে (x − a) একটি উৎপাদক। ছোট পূর্ণসংখ্যা বসিয়ে দেখি।",
                              "Factor theorem: if f(a) = 0 then (x − a) is a factor. Try small whole numbers."))
            roots = [r for r in range(-6, 7) if e.subs(syms[0], r) == 0]
            if roots:
                steps.append(Step(bn(f"f({roots[0]}) = 0, তাই ({syms[0]} − {roots[0]}) একটি উৎপাদক।"),
                                  f"f({roots[0]}) = 0, so ({syms[0]} − {roots[0]}) is a factor."))
        steps.append(Step("প্রয়োজনীয় সূত্র: a² − b² = (a + b)(a − b), a³ ± b³ = (a ± b)(a² ∓ ab + b²)",
                          "Useful identities: a² − b² = (a + b)(a − b), a³ ± b³ = (a ± b)(a² ∓ ab + b²)"))
    steps.append(Step(bn(f"উত্তর: {show(f)}"), f"Answer: {show(f)}"))
    steps.append(Step(bn(f"যাচাই: গুণ করলে আবার {show(sp.expand(f))} পাই ✓"), f"Check: multiplying back gives {show(sp.expand(f))} ✓"))
    return Result("factorise", show(f), bn(show(f)), steps, "সাধারণ উৎপাদক, সূত্র, নাকি মধ্যপদ বিভাজন? আগে দেখো কোনটা খাটে।",
                  "Common factor, an identity, or splitting the middle term? See which one fits first.", f)


register(Solver("factorise", 3, "উৎপাদকে বিশ্লেষণ", "Factorisation", {"expression": "the polynomial to factorise"},
                _rec_factor, _solve_factor, ["Factorise: x^2 + 5x + 6", "উৎপাদকে বিশ্লেষণ কর: a^3 - 8"]))


# ================================================================ Ch 3: value from given conditions

# (target, identity, needed given expressions, how to combine them)
IDENTITIES = [
    ("a^2+b^2", "a² + b² = (a + b)² − 2ab", ("a+b", "ab"), lambda s, p: (f"({s})² − 2 × {p}", s**2 - 2*p)),
    ("a^2+b^2", "a² + b² = (a − b)² + 2ab", ("a-b", "ab"), lambda d, p: (f"({d})² + 2 × {p}", d**2 + 2*p)),
    ("(a-b)^2", "(a − b)² = (a + b)² − 4ab", ("a+b", "ab"), lambda s, p: (f"({s})² − 4 × {p}", s**2 - 4*p)),
    ("a^3+b^3", "a³ + b³ = (a + b)³ − 3ab(a + b)", ("a+b", "ab"), lambda s, p: (f"({s})³ − 3 × {p} × {s}", s**3 - 3*p*s)),
    ("a^3-b^3", "a³ − b³ = (a − b)³ + 3ab(a − b)", ("a-b", "ab"), lambda d, p: (f"({d})³ + 3 × {p} × {d}", d**3 + 3*p*d)),
    ("x^2+1/x^2", "x² + 1/x² = (x + 1/x)² − 2", ("x+1/x",), lambda s: (f"({s})² − 2", s**2 - 2)),
    ("x^3+1/x^3", "x³ + 1/x³ = (x + 1/x)³ − 3(x + 1/x)", ("x+1/x",), lambda s: (f"({s})³ − 3 × {s}", s**3 - 3*s)),
    ("x^2+1/x^2", "x² + 1/x² = (x − 1/x)² + 2", ("x-1/x",), lambda d: (f"({d})² + 2", d**2 + 2)),
]


def _identity_steps(given: dict, target: str) -> list[Step] | None:
    for key, ident, needs, combine in IDENTITIES:
        if key != target or not all(n in given for n in needs):
            continue
        shown, val = combine(*[given[n] for n in needs])
        return [Step(f"সূত্র: {ident}", f"Identity: {ident}"), Step(bn(f"= {shown}"), f"= {shown}"),
                Step(bn(f"= {show(sp.nsimplify(val))}"), f"= {show(sp.nsimplify(val))}")]
    return None


def _pretty(s: str) -> str:
    """The expression as the book writes it: m^3 + 1/m^3 -> m³ + 1/m³ (SymPy would print m^(-3))."""
    sup = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    s = re.sub(r"\^(\d+)", lambda m: m.group(1).translate(sup), s.replace("*", ""))
    return re.sub(r"\s*([+\-=])\s*", r" \1 ", s).replace("-", "−").strip()


def _tidy(e):
    """The shortest exact form: 46√5 rather than 46(115 + 21√30)/(23√5 + 21√6)."""
    tries = []
    for f in (sp.simplify, sp.radsimp, lambda v: sp.nsimplify(sp.simplify(v)), lambda v: sp.factor(sp.radsimp(sp.expand(v))),
              lambda v: sp.expand(sp.simplify(v))):
        try:
            tries.append(f(e))
        except Exception:
            pass
    if not e.free_symbols:
        try:  # a surd answer: recognise it from its decimal (checked exactly below)
            guess = sp.nsimplify(sp.N(e, 50), [sp.sqrt(n) for n in (2, 3, 5, 6, 7)])
            if sp.simplify(sp.radsimp(guess - e)) == 0:
                tries.append(guess)
        except Exception:
            pass
    return min(tries or [e], key=lambda v: len(str(v)))


def _rec_value(text: str):
    if not has(text, "find", "value", "মান", "নির্ণয়", "নির্ণয়", "koto", "কত", "man"):
        return None
    spans = math_spans(text)
    given = [x for x in spans if "=" in x and not x.endswith("=")]
    targets = [x for x in spans if "=" not in x and re.search(r"[a-z]", x)]
    if not given or not targets:
        return None
    return {"given": given, "target": targets[-1]}


def _solve_value(p: dict) -> Result:
    given = [sp.Eq(parse(g.split("=")[0]), parse(g.split("=")[1])) for g in p["given"]]
    target = parse(p["target"])
    syms = sorted(set().union(*[g.free_symbols for g in given]) | target.free_symbols, key=str)
    steps = [Step(bn("দেওয়া আছে: " + ", ".join(f"{show(g.lhs)} = {show(g.rhs)}" for g in given)),
                  "Given: " + ", ".join(f"{show(g.lhs)} = {show(g.rhs)}" for g in given)),
             Step(bn(f"নির্ণয় করতে হবে: {_pretty(p['target'])}"), f"Find: {_pretty(p['target'])}")]
    norm = lambda e: e.replace(" ", "").replace("*", "")
    gmap = {norm(g.split("=")[0]): sp.nsimplify(parse(g.split("=")[1])) for g in p["given"]}
    gmap.update({k.replace("ba", "ab"): v for k, v in gmap.items()})
    ident = _identity_steps(gmap, norm(p["target"]))
    letters = [str(s) for s in target.free_symbols]
    if not ident and len(letters) == 1 and letters[0] != "x":  # m + 1/m: the same identities as x + 1/x
        v = letters[0]
        swap = lambda s: s.replace(v, "x")
        ident = _identity_steps({swap(k): val for k, val in gmap.items()}, swap(norm(p["target"])))
        if ident:
            ident = [Step(st.bn.replace("x", v), st.en.replace("x", v)) for st in ident]
    if ident:
        steps += ident
    # letters that appear only on the right of a given ("m + 1/m = a") are known values, not unknowns
    params = set().union(*[g.rhs.free_symbols for g in given]) - set().union(*[g.lhs.free_symbols for g in given]) - target.free_symbols
    unknowns = [s for s in syms if s not in params]
    sols = sp.solve(given, unknowns, dict=True)
    values = {_tidy(target.subs(s)) for s in sols} if sols else set()
    values = {v for v in values if v.free_symbols <= params}
    if len(values) == 1:
        v = values.pop()
        if not ident:
            steps.append(Step(bn(f"মান বসিয়ে সরল করি: {show(target)} = {num(v)}"), f"Substitute and simplify: {show(target)} = {num(v)}"))
        return Result("conditional_value", num(v), bn(num(v)), steps, "কোন বীজগণিতীয় সূত্রে দেওয়া রাশিগুলো আসে, সেটা খোঁজো।",
                      "Look for an identity that uses exactly the given expressions.", v)
    if values:
        vs = ", ".join(num(v) for v in values)
        steps.append(Step(bn(f"সম্ভাব্য মান: {vs}"), f"Possible values: {vs}"))
        return Result("conditional_value", vs, bn(vs), steps, "", "", list(values))
    raise ValueError("could not find a single value")


register(Solver("conditional_value", 3, "শর্তসাপেক্ষে রাশির মান", "Value of an expression from given conditions",
                {"given": "list of given equations", "target": "the expression whose value is asked"},
                _rec_value, _solve_value, ["a + b = 5, ab = 6 hole a^2 + b^2 er man koto?", "x + 1/x = 3, find x^3 + 1/x^3"]))


# ================================================================ Ch 4: logarithms

def _rec_log(text: str):
    t = clean(text).lower()
    m = re.search(r"log\s*_?\s*\(?([0-9a-z.sqrt()]+?)\)?\s*\(?([0-9a-z./^sqrt()]+)\)?\s*=\s*([0-9a-z./^-]+)", t)
    if m:
        return {"base": m.group(1), "number": m.group(2), "value": m.group(3)}
    m = re.search(r"log\s*_?\s*([0-9.]+|sqrt\s*\(?\d+\)?)\s*\(?\s*([0-9./^]+(?:sqrt\(?\d+\)?)?)\)?", t)
    if m:
        return {"base": m.group(1), "number": m.group(2)}
    return None


def _solve_log(p: dict) -> Result:
    b_expr, n_expr = p["base"], p["number"]
    steps = [Step("সংজ্ঞা: logₐ N = x হলে aˣ = N", "Definition: logₐ N = x means aˣ = N")]
    if "value" in p:  # one unknown among base, number, value
        X = sp.Symbol("x")
        B = parse(b_expr, "x"); N = parse(n_expr, "x"); V = parse(p["value"], "x")
        eq = sp.Eq(B ** V, N)
        steps.append(Step(bn(f"তাই {show(B)}^{show(V)} = {show(N)}"), f"So {show(B)}^{show(V)} = {show(N)}"))
        sols = [s for s in sp.solve(eq, X) if s.is_real and s > 0 and (not B.has(X) or s != 1)]
        if not sols:
            raise ValueError("no valid solution")
        ans = f"x = {num(sols[0])}"
        steps.append(Step(bn(f"উত্তর: {ans}"), f"Answer: {ans}"))
        return Result("logarithm", ans, bn(ans), steps, "লগকে সূচকের আকারে লেখো।", "Rewrite the log as a power.", sols[0])
    B, N = parse(b_expr, ""), parse(n_expr, "")
    v = sp.nsimplify(sp.simplify(sp.log(N) / sp.log(B)))
    steps.append(Step(bn(f"ধরি log_{show(B)} {show(N)} = x, তাহলে {show(B)}ˣ = {show(N)}"),
                      f"Let log_{show(B)} {show(N)} = x, so {show(B)}ˣ = {show(N)}"))
    if v.is_Rational:
        base_root = sp.perfect_power(int(N)) if N.is_Integer and N > 1 else None
        steps.append(Step(bn(f"{show(N)} কে {show(B)} এর ঘাত হিসেবে লিখি: {show(N)} = ({show(B)})^{show(v)}"),
                          f"Write {show(N)} as a power of {show(B)}: {show(N)} = ({show(B)})^{show(v)}"))
        del base_root
    steps.append(Step(bn(f"উত্তর: {num(v)}"), f"Answer: {num(v)}"))
    return Result("logarithm", num(v), bn(num(v)), steps, "সংখ্যাটাকে ভিত্তির ঘাত হিসেবে লেখা যায় কি?",
                  "Can you write the number as a power of the base?", v)


register(Solver("logarithm", 4, "লগারিদম", "Logarithms", {"base": "log base", "number": "the number", "value": "optional: the value if it's an equation"},
                _rec_log, _solve_log, ["log_2 32", "log_sqrt3 81", "log_x 81 = 4"]))


# ================================================================ Ch 4: exponents / simplify

def _rec_simplify(text: str):
    if not has(text, "simplify", "সরল", "shorol", "sorol"):
        return None
    cands = [c.strip() for c in re.findall(r"[0-9a-z+\-*/^(). ]{3,}", clean(text).lower()) if re.search(r"[\d^]", c)]
    return {"expression": max(cands, key=len)} if cands else None


def _solve_simplify(p: dict) -> Result:
    e = parse(p["expression"])
    s = sp.nsimplify(sp.simplify(sp.powsimp(sp.expand_power_base(e, force=True), force=True)))
    steps = [Step(bn(f"রাশি: {show(e)}"), f"Expression: {show(e)}"),
             Step("সূচকের নিয়ম: aᵐ·aⁿ = aᵐ⁺ⁿ, aᵐ/aⁿ = aᵐ⁻ⁿ, (aᵐ)ⁿ = aᵐⁿ, a⁰ = 1", "Index laws: aᵐ·aⁿ = aᵐ⁺ⁿ, aᵐ/aⁿ = aᵐ⁻ⁿ, (aᵐ)ⁿ = aᵐⁿ, a⁰ = 1")]
    base_form = sp.factor(sp.powsimp(e, force=True))
    if base_form != e and base_form != s:
        steps.append(Step(bn(f"একই ভিত্তিতে এনে: {show(base_form)}"), f"Using the same base: {show(base_form)}"))
    steps.append(Step(bn(f"সরল মান: {show(s)}"), f"Simplified: {show(s)}"))
    if s.free_symbols and s.is_polynomial():  # x² + 2xy + y²: also say which identity it is
        from .expression import _identity
        f = sp.factor(s)
        ident = _identity(s, sp.expand(s), f)
        if ident:
            steps.append(Step(f"এটি {ident[0]}। সূত্র: {ident[2]}", f"This is {ident[1]}. Formula: {ident[2]}"))
        if show(f) != show(s):
            steps.append(Step(bn(f"উৎপাদকে লিখলে: {show(f)}"), f"In factors: {show(f)}"))
    return Result("simplify", show(s), bn(show(s)), steps, "সব সংখ্যাকে মৌলিক ভিত্তির ঘাতে লেখো (যেমন ৮ = ২³)।",
                  "Write every number as a power of a prime base (e.g. 8 = 2³).", s)


register(Solver("simplify", 4, "সূচক ও সরলীকরণ", "Exponents and simplification", {"expression": "the expression to simplify"},
                _rec_simplify, _solve_simplify, ["Simplify: (2^5 * 2^3) / 2^6", "সরল কর: 8^(2/3)"]))


# ================================================================ Ch 3: cube identities, e.g.
# (7x+3b)³ − (5x+3b)³ − 6x(7x+3b)(5x+3b): with a = 7x+3b, b = 5x+3b it is a³ − b³ − 3ab(a − b) = (a − b)³ = 8x³.

def _rec_cube_identity(text: str):
    t = clean(text).replace("−", "-").replace("—", "-").replace("–", "-")
    cubes = re.findall(r"\(([^()]+)\)\s*(?:\^\s*3|\*\*\s*3)", t)
    if len(cubes) < 2:
        return None
    m = re.search(r"[0-9a-z+\-*/^(). ]*\([^()]+\)\s*\^\s*3[0-9a-z+\-*/^(). ]*", t.lower())
    if not m:
        return None
    expr = re.sub(r"^[^(0-9a-z]*", "", m.group(0)).strip(" .")
    try:
        e, a, b = parse(expr), parse(cubes[0]), parse(cubes[1])
    except Exception:
        return None
    for s in (-1, 1):  # a³ − b³ − 3ab(a − b) = (a − b)³ ; a³ + b³ + 3ab(a + b) = (a + b)³
        if sp.expand(e - (a + s * b) ** 3) == 0 and sp.expand(e - (a ** 3 + s * b ** 3)) != 0:
            return {"expression": expr, "a": cubes[0], "b": cubes[1], "sign": s}
    return None


def _as_written(s: str) -> str:
    """The bracket as the book prints it: 7x + 3b, not SymPy's 3b + 7x."""
    s = re.sub(r"\s+", "", s.replace("−", "-"))
    return re.sub(r"(?<=[^\s(])([+-])", r" \1 ", s).replace("-", "−")


def _solve_cube_identity(p: dict) -> Result:
    a, b, s = parse(p["a"]), parse(p["b"]), p["sign"]
    e = parse(p["expression"])
    d = sp.expand(a + s * b)
    op = "−" if s < 0 else "+"
    used = {str(v) for v in e.free_symbols}
    m, n = next(pair for pair in (("a", "b"), ("p", "q"), ("m", "n"), ("u", "v")) if not used & set(pair))
    A, B = _as_written(p["a"]), _as_written(p["b"])
    three_d = show(sp.expand(3 * d))
    rest = f"{op}{three_d}({A})({B})"  # the product term as printed, e.g. −6x(7x + 3b)(5x + 3b)
    ans = sp.expand(d ** 3)
    form = f"{m}³ {op} {n}³ {op} 3{m}{n}({m} {op} {n})"
    steps = [
        Step(bn(f"ধরি, {m} = {A} এবং {n} = {B}"), f"Let {m} = {A} and {n} = {B}"),
        Step(bn(f"তাহলে {m} {op} {n} = ({A}) {op} ({B}) = {show(d)}"), f"Then {m} {op} {n} = ({A}) {op} ({B}) = {show(d)}"),
        Step(bn(f"যেহেতু 3({m} {op} {n}) = 3 × {show(d)} = {three_d}, শেষ পদ {rest} = {op}3{m}{n}({m} {op} {n})"),
             f"Since 3({m} {op} {n}) = 3 × {show(d)} = {three_d}, the last term {rest} = {op}3{m}{n}({m} {op} {n})"),
        Step(bn(f"সুতরাং প্রদত্ত রাশি = {form}"), f"So the expression = {form}"),
        Step(bn(f"সূত্র: ({m} {op} {n})³ = {form}"), f"Formula: ({m} {op} {n})³ = {form}"),
        Step(bn(f"∴ প্রদত্ত রাশি = ({m} {op} {n})³ = ({show(d)})³ = {show(ans)}"), f"∴ expression = ({m} {op} {n})³ = ({show(d)})³ = {show(ans)}"),
    ]
    hint_bn = f"দুই বন্ধনীকে {m} আর {n} ধরো, তারপর {m} {op} {n} কত দেখো। শেষ পদটা কি 3{m}{n}({m} {op} {n})?"
    hint_en = f"Call the two brackets {m} and {n} and work out {m} {op} {n}. Is the last term 3{m}{n}({m} {op} {n})?"
    return Result("cube_identity", show(ans), bn(show(ans)), steps, hint_bn, hint_en, ans)


register(Solver("cube_identity", 3, "ঘনের সূত্র দিয়ে সরলীকরণ", "Simplifying with cube formulas",
                {"expression": "the whole expression", "a": "first cubed bracket", "b": "second cubed bracket", "sign": "-1 or 1"},
                _rec_cube_identity, _solve_cube_identity,
                ["সরল করো: (7x+3b)^3 − (5x+3b)^3 − 6x(7x+3b)(5x+3b)", "Simplify: (a+b)^3 + (a-b)^3 + 6a(a^2-b^2)"]))


# ================================================================ Ch 1: recurring decimals

def _rec_recurring(text: str):
    t = to_ascii(text)
    m = re.search(r"(\d+)\.(\d*?)((?:\ḋ)+)", t)  # dot above recurring digits: 0.2̇3̇
    if m:
        rec = m.group(3).replace("̇", "")
        return {"integer": m.group(1), "non_recurring": m.group(2), "recurring": rec}
    m = re.search(r"(\d+)\.(\d*)\((\d+)\)", t)  # 0.1(23)
    if m and has(text, "recurring", "আবৃত্ত", "fraction", "ভগ্নাংশ", "abritto", "মূলদ", "rational"):
        return {"integer": m.group(1), "non_recurring": m.group(2), "recurring": m.group(3)}
    # Ellipsis recurring notation: 0.66666..., 0.56666..., 9.727272...
    m = re.search(r"(\d+)\.(\d{3,})\s*(?:\.\.\.|…)", t)
    if m:
        dec = m.group(2)
        for period in range(1, min(5, len(dec) // 2 + 1)):
            rep = dec[-period:]
            if dec.endswith(rep * 2):
                # Strip all trailing copies of rep to find non-recurring prefix
                pos = len(dec)
                while pos >= period and dec[pos - period:pos] == rep:
                    pos -= period
                return {"integer": m.group(1), "non_recurring": dec[:pos], "recurring": rep}
    return None


def to_ascii(text):
    from ..textutil import to_ascii_digits
    return to_ascii_digits(text)


def _solve_recurring(p: dict) -> Result:
    i, a, r = p["integer"], p.get("non_recurring", ""), p["recurring"]
    whole = int(i + a + r) - int(i + a or "0")
    denom = int("9" * len(r) + "0" * len(a))
    frac = Fraction(whole, denom)
    shown = f"{i}.{a}({r})"
    steps = [Step(bn(f"সংখ্যা: {shown}, আবৃত্ত অংশ: {r}"), f"Number: {shown}, recurring part: {r}"),
             Step(bn(f"লব = সম্পূর্ণ অঙ্ক ({i}{a}{r}) − অনাবৃত্ত অংশ ({i}{a or ''}) = {whole}"),
                  f"Numerator = all digits ({i}{a}{r}) − non-recurring digits ({i}{a or ''}) = {whole}"),
             Step(bn(f"হর = আবৃত্ত অঙ্কের সংখ্যার সমান ৯ ({'9'*len(r)}) এবং অনাবৃত্ত অঙ্কের সংখ্যার সমান ০ = {denom}"),
                  f"Denominator = one 9 per recurring digit and one 0 per non-recurring digit = {denom}"),
             Step(bn(f"{whole}/{denom} = {frac.numerator}/{frac.denominator} (লঘিষ্ঠ আকারে)"),
                  f"{whole}/{denom} = {frac.numerator}/{frac.denominator} (lowest terms)")]
    ans = f"{frac.numerator}/{frac.denominator}"
    return Result("recurring_decimal", ans, bn(ans), steps, "আবৃত্ত অংশে যতগুলো অঙ্ক, হরে ততগুলো ৯।",
                  "One 9 in the denominator for each recurring digit.", frac)


register(Solver("recurring_decimal", 1, "আবৃত্ত দশমিক থেকে ভগ্নাংশ", "Recurring decimal to fraction",
                {"integer": "digits before the point", "non_recurring": "digits after the point that don't repeat",
                 "recurring": "digits that repeat"}, _rec_recurring, _solve_recurring, ["0.2(3) recurring to fraction", "৫.১২̇৩̇"]))


# ================================================================ Ch 2: sets

def _parse_sets(text: str) -> dict:
    out = {}
    for name, body in re.findall(r"\b([A-Z]|U)\s*=\s*\{([^}]*)\}", to_ascii(text)):
        out[name] = [s.strip() for s in body.split(",") if s.strip()]
    return out


def _rec_sets(text: str):
    sets = _parse_sets(text)
    if not sets:
        return None
    t = to_ascii(text)
    ops = re.findall(r"([A-Z])\s*(∪|∩|\\|-|union|intersection)\s*([A-Z])|([A-Z])['ᶜ]|P\(([A-Z])\)", t)
    if not ops:
        return None
    exprs = []
    for a, op, b, comp, power in ops:
        if power:
            exprs.append(f"P({power})")
        elif comp:
            exprs.append(f"{comp}'")
        else:
            exprs.append(f"{a}{ {'union': '∪', 'intersection': '∩', '-': '\\', '\\': '\\'}.get(op, op) }{b}")
    return {"sets": sets, "operations": exprs}


def _solve_sets(p: dict) -> Result:
    def norm(v):
        try:
            return int(v)
        except ValueError:
            return v
    S = {k: {norm(v) for v in vals} for k, vals in p["sets"].items()}
    fmt = lambda s: "{" + ", ".join(str(v) for v in sorted(s, key=lambda v: (isinstance(v, str), v))) + "}" if s else "∅"
    steps = [Step(bn(", ".join(f"{k} = {fmt(v)}" for k, v in S.items())), ", ".join(f"{k} = {fmt(v)}" for k, v in S.items()))]
    answers = []
    for op in p["operations"]:
        if op.startswith("P("):
            k = op[2]
            n = len(S[k])
            steps.append(Step(bn(f"{k} এর উপাদান {n}টি, তাই P({k}) এর উপাদান 2^{n} = {2**n}টি"),
                              f"{k} has {n} elements, so P({k}) has 2^{n} = {2**n} elements"))
            answers.append(f"|P({k})| = {2**n}")
            continue
        if op.endswith("'"):
            k = op[0]
            if "U" not in S:
                raise ValueError("complement needs U")
            r = S["U"] - S[k]
            steps.append(Step(bn(f"{k}' = U থেকে {k} এর উপাদান বাদ = {fmt(r)}"), f"{k}' = elements of U not in {k} = {fmt(r)}"))
        else:
            a, sym, b = op[0], op[1], op[2]
            r = {"∪": S[a] | S[b], "∩": S[a] & S[b], "\\": S[a] - S[b]}[sym]
            what = {"∪": ("দুই সেটের সব উপাদান (একবার করে)", "every element in either set (once)"),
                    "∩": ("দুই সেটেই আছে এমন উপাদান", "elements in both sets"),
                    "\\": (f"{a} তে আছে কিন্তু {b} তে নেই", f"in {a} but not in {b}")}[sym]
            steps.append(Step(bn(f"{op} = {what[0]} = {fmt(r)}"), f"{op} = {what[1]} = {fmt(r)}"))
        answers.append(f"{op} = {fmt(r)}")
    ans = "; ".join(answers)
    return Result("sets", ans, bn(ans), steps, "∪ মানে যেকোনো একটিতে, ∩ মানে দুটিতেই।", "∪ means in either, ∩ means in both.", answers)


register(Solver("sets", 2, "সেট", "Sets", {"sets": "dict of set name -> list of elements", "operations": "list like 'A∪B', 'A∩B', 'A\\B', \"A'\", 'P(A)'"},
                _rec_sets, _solve_sets, ["U = {1,2,3,4,5,6}, A = {1,2,3}, B = {2,4,6}; find A∪B, A∩B, A'"]))


# ================================================================ Ch 11: ratio and proportion

def _rec_ratio(text: str):
    t = to_ascii(text).lower()
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:taka|tk|টাকা|৳)?.*?(?:ratio|অনুপাতে|onupate)\s*(\d+(?:\s*:\s*\d+)+)", t) or \
        re.search(r"(\d+(?:\s*:\s*\d+)+)\s*(?:ratio|অনুপাতে|onupate).*?(\d+(?:\.\d+)?)", t)
    if m and has(text, "divide", "ভাগ", "vag", "bhag", "share", "বণ্টন", "বন্টন"):
        a, b = m.group(1), m.group(2)
        total, ratio = (a, b) if ":" not in a else (b, a)
        return {"total": float(total), "ratio": [float(v) for v in ratio.split(":")]}
    m1 = re.search(r"a\s*:\s*b\s*=\s*(\d+)\s*:\s*(\d+)", t)
    m2 = re.search(r"b\s*:\s*c\s*=\s*(\d+)\s*:\s*(\d+)", t)
    if m1 and m2:
        return {"a_b": [int(m1.group(1)), int(m1.group(2))], "b_c": [int(m2.group(1)), int(m2.group(2))]}
    return None


def _solve_ratio(p: dict) -> Result:
    if "total" in p:
        total, ratio = p["total"], p["ratio"]
        s = sum(ratio)
        parts = [total * r / s for r in ratio]
        fmt = lambda v: f"{v:g}" if abs(v - round(v)) > 1e-9 else str(int(round(v)))
        steps = [Step(bn(f"অনুপাতের রাশিগুলোর যোগফল = {' + '.join(fmt(r) for r in ratio)} = {fmt(s)}"),
                      f"Sum of the ratio terms = {' + '.join(fmt(r) for r in ratio)} = {fmt(s)}")]
        for r, part in zip(ratio, parts):
            steps.append(Step(bn(f"{fmt(total)} × {fmt(r)}/{fmt(s)} = {fmt(part)}"), f"{fmt(total)} × {fmt(r)}/{fmt(s)} = {fmt(part)}"))
        ans = " : ".join(fmt(v) for v in parts)
        steps.append(Step(bn(f"যাচাই: {' + '.join(fmt(v) for v in parts)} = {fmt(sum(parts))} ✓"), f"Check: {' + '.join(fmt(v) for v in parts)} = {fmt(sum(parts))} ✓"))
        return Result("ratio", ans, bn(ans), steps, "মোট অংশ কয়টি? প্রতিটি অংশের মান বের করো।", "How many parts in total? Find the value of one part.", parts)
    (a, b1), (b2, c) = p["a_b"], p["b_c"]
    l = sp.ilcm(b1, b2)
    A, B, C = a * l // b1, l, c * l // b2
    g = sp.igcd(sp.igcd(A, B), C)
    A, B, C = A // g, B // g, C // g
    steps = [Step(bn(f"b এর দুই মান {b1} ও {b2} এর ল.সা.গু = {l}"), f"LCM of the two b values {b1} and {b2} = {l}"),
             Step(bn(f"a : b = {a*l//b1} : {l}, b : c = {l} : {c*l//b2}"), f"a : b = {a*l//b1} : {l}, b : c = {l} : {c*l//b2}"),
             Step(bn(f"a : b : c = {A} : {B} : {C}"), f"a : b : c = {A} : {B} : {C}")]
    ans = f"{A} : {B} : {C}"
    return Result("ratio", ans, bn(ans), steps, "দুই অনুপাতে b কে সমান করো।", "Make b the same in both ratios.", (A, B, C))


register(Solver("ratio", 11, "অনুপাত ও সমানুপাত", "Ratio and proportion", {"total": "amount to divide (optional)", "ratio": "list of ratio terms",
                "a_b": "optional [a, b]", "b_c": "optional [b, c]"}, _rec_ratio, _solve_ratio,
                ["Divide 600 taka in the ratio 2:3:5", "a:b = 2:3, b:c = 4:5, find a:b:c"]))


# ================================================================ Ch 13: series (AP and GP)

def _rec_series(text: str):
    t = to_ascii(text).lower()
    m = re.search(r"((?:-?\d+(?:\.\d+)?\s*[,+]\s*){2,}-?\d+(?:\.\d+)?)\s*[,+]?\s*(?:\.\.\.|…|\.{2,})", t)
    if not m:
        return None
    terms = [float(v) for v in re.split(r"[,+]", m.group(1)) if v.strip()]
    rest = t[m.end():]
    other = t[:m.start()] + " " + rest
    nm = re.search(r"(\d+)\s*(?:th|tm|তম|টি|ti|terms?|পদ)", rest) or re.search(r"(?:n\s*=\s*)(\d+)", rest) or \
        re.search(r"(\d+)\s*(?:th|st|nd|rd|tm|তম)\s*(?:term|পদ)", other) or \
        re.search(r"(?:first|প্রথম)\s*(\d+)\s*(?:terms?|টি|পদ)", other)
    n = int(nm.group(1)) if nm else None
    nth_asked = bool(re.search(r"\d+\s*(?:th|st|nd|rd|tm|তম)\s*(?:term|পদ)", t))
    want_sum = has(text, "sum", "সমষ্টি", "যোগফল", "somosti", "jogfol") or ("+" in m.group(1) and not nth_asked)
    if n is None:
        return None
    return {"terms": terms, "n": n, "find": "sum" if want_sum else "nth"}


def _solve_series(p: dict) -> Result:
    t, n = [sp.nsimplify(v) for v in p["terms"]], int(p["n"])
    d = t[1] - t[0]
    is_ap = all(t[i + 1] - t[i] == d for i in range(len(t) - 1))
    r = t[1] / t[0] if t[0] != 0 else None
    is_gp = r is not None and all(t[i] != 0 and t[i + 1] / t[i] == r for i in range(len(t) - 1))
    a = t[0]
    steps = []
    if is_ap:
        steps.append(Step(bn(f"পরপর পদের অন্তর সমান ({show(d)}), তাই এটি সমান্তর ধারা। a = {show(a)}, d = {show(d)}"),
                          f"The difference between terms is constant ({show(d)}), so it's an arithmetic series. a = {show(a)}, d = {show(d)}"))
        if p["find"] == "nth":
            v = a + (n - 1) * d
            steps += [Step("n-তম পদ = a + (n − 1)d", "nth term = a + (n − 1)d"),
                      Step(bn(f"= {show(a)} + ({n} − 1) × {show(d)} = {show(v)}"), f"= {show(a)} + ({n} − 1) × {show(d)} = {show(v)}")]
        else:
            v = sp.Rational(n, 2) * (2 * a + (n - 1) * d)
            steps += [Step("প্রথম n পদের সমষ্টি Sₙ = n/2 × {2a + (n − 1)d}", "Sum of n terms Sₙ = n/2 × (2a + (n − 1)d)"),
                      Step(bn(f"= {n}/2 × (2 × {show(a)} + {n - 1} × {show(d)}) = {show(v)}"), f"= {n}/2 × (2 × {show(a)} + {n - 1} × {show(d)}) = {show(v)}")]
    elif is_gp:
        steps.append(Step(bn(f"পরপর পদের অনুপাত সমান ({show(r)}), তাই এটি গুণোত্তর ধারা। a = {show(a)}, r = {show(r)}"),
                          f"The ratio between terms is constant ({show(r)}), so it's a geometric series. a = {show(a)}, r = {show(r)}"))
        if p["find"] == "nth":
            v = a * r ** (n - 1)
            steps += [Step("n-তম পদ = arⁿ⁻¹", "nth term = arⁿ⁻¹"), Step(bn(f"= {show(a)} × {show(r)}^{n - 1} = {show(v)}"), f"= {show(a)} × {show(r)}^{n - 1} = {show(v)}")]
        else:
            v = a * (r ** n - 1) / (r - 1) if r != 1 else a * n
            steps += [Step("Sₙ = a(rⁿ − 1)/(r − 1), যখন r ≠ 1", "Sₙ = a(rⁿ − 1)/(r − 1), when r ≠ 1"),
                      Step(bn(f"= {show(a)}({show(r)}^{n} − 1)/({show(r)} − 1) = {show(sp.nsimplify(v))}"), f"= {show(a)}({show(r)}^{n} − 1)/({show(r)} − 1) = {show(sp.nsimplify(v))}")]
    else:
        raise ValueError("neither arithmetic nor geometric")
    v = sp.nsimplify(v)
    return Result("series", num(v), bn(num(v)), steps, "পরপর দুই পদের অন্তর সমান, নাকি অনুপাত সমান? আগে সেটা দেখো।",
                  "Is the difference between terms constant, or the ratio? Check that first.", v)


register(Solver("series", 13, "সমান্তর ও গুণোত্তর ধারা", "Arithmetic and geometric series", {"terms": "first few terms", "n": "which term / how many terms", "find": "'nth' or 'sum'"},
                _rec_series, _solve_series, ["2 + 5 + 8 + ... এর প্রথম ২০টি পদের সমষ্টি", "3, 6, 12, ... এর 8th term"]))
