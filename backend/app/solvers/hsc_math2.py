"""Additional HSC Higher Math (1st & 2nd Paper) & Chemistry solvers — 100% deterministic SymPy/Python:
- hsc_math_lp            : 2-variable Linear Programming (HM 2nd Ch 2)
- hsc_math_binomial_term : Binomial middle / general term (HM 2nd Ch 5)
- hsc_math_circle        : Circle equation center & radius (HM 1st Ch 4)
- hsc_math_conics        : Parabola, Ellipse & Hyperbola properties (HM 2nd Ch 6)
- hsc_math_inv_trig      : Inverse trig principal values & sums (HM 2nd Ch 7)
- hsc_math_resultant     : Force & Velocity parallelogram law (HM 2nd Ch 8 & 9)
- hsc_math_calculus      : General d/dx, limits, definite integrals (HM 1st Ch 9 & 10)
- hsc_chem_decomp        : Thermal decomposition stoichiometry (CaCO3 -> CaO + CO2, etc.)
"""
import math
import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from ..hsc_books import source_info
from ..textutil import normalize_pdf_math, to_ascii_digits, to_bn_digits
from .base import Result, Solver, Step, has, register

bn = to_bn_digits
MATH = "math"
CHEM = "chemistry"
TRANS = standard_transformations + (implicit_multiplication_application, convert_xor)


def _fmt(v: float) -> str:
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return f"{v:.4f}".rstrip("0").rstrip(".")


def _s(expr: sp.Expr) -> str:
    txt = str(sp.simplify(expr)).replace("**2", "²").replace("**3", "³").replace("**", "^").replace("sqrt", "√").replace("pi", "π").replace("*", "")
    txt = re.sub(r"√\((\d+)\)", r"√\1", txt)
    return txt


def _p_xy(expr: str) -> sp.Expr:
    x, y = sp.symbols("x y")
    e = normalize_pdf_math(to_ascii_digits(expr)).replace("²", "^2").replace("³", "^3").replace("×", "*").replace("÷", "/")
    return parse_expr(e, local_dict={"x": x, "y": y, "sqrt": sp.sqrt, "pi": sp.pi},
                      global_dict={"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational},
                      transformations=TRANS)


def _p_gen(expr: str, extra_syms: str = "x") -> sp.Expr:
    e = normalize_pdf_math(to_ascii_digits(expr)).replace("²", "^2").replace("³", "^3").replace("×", "*").replace("÷", "/")
    e = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", e).replace("√", "sqrt")
    loc = {c: sp.Symbol(c) for c in extra_syms}
    loc.update(sin=sp.sin, cos=sp.cos, tan=sp.tan, cot=sp.cot, sec=sp.sec, csc=sp.csc, cosec=sp.csc,
               asin=sp.asin, acos=sp.acos, atan=sp.atan, log=sp.log, ln=sp.log, exp=sp.exp, sqrt=sp.sqrt, pi=sp.pi, e=sp.E)
    return parse_expr(e, local_dict=loc,
                      global_dict={"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational},
                      transformations=TRANS)


# ================================================================ 1. HM 2nd Ch 2: 2D Linear Programming

def _rec_lp(text: str):
    t = normalize_pdf_math(to_ascii_digits(text)).replace("<=", "≤").replace(">=", "≥")
    if not has(text, "maximize", "minimize", "সর্বোচ্চ মান", "সর্বনিম্ন মান", "লঘিষ্ঠ", "গরিষ্ঠ", "subject to", "linear programming", "যোগাশ্রয়ী"):
        return None
    mz = re.search(r"z\s*=\s*([0-9xy+\-*/. ]+)", t, re.I)
    if not mz:
        return None
    cons = re.findall(r"([0-9xy+\-*/. ]+)\s*([≤≥])\s*(-?\d+(?:\.\d+)?)", t, re.I)
    if len(cons) < 2:
        return None
    want = "min" if has(text, "minimize", "সর্বনিম্ন", "লঘিষ্ঠ", "minimum") else "max"
    return {"z": mz.group(1).strip(), "cons": [(a.strip(), op, b.strip()) for a, op, b in cons], "want": want}


def _solve_lp(p: dict) -> Result:
    x, y = sp.symbols("x y")
    z_expr = sp.expand(_p_xy(p["z"].lower()))
    parsed_cons = []
    lines = []
    for lhs_s, op, rhs_s in p["cons"]:
        le = sp.expand(_p_xy(lhs_s.lower()) - sp.Rational(rhs_s))
        parsed_cons.append((le, op))
        lines.append(le)
    # Candidate corner points: all pairwise intersections of constraint boundaries
    pts = set()
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            sol = sp.solve([sp.Eq(lines[i], 0), sp.Eq(lines[j], 0)], (x, y), dict=True)
            for s in sol:
                if x in s and y in s and s[x].is_real and s[y].is_real:
                    pts.add((sp.nsimplify(s[x], rational=True), sp.nsimplify(s[y], rational=True)))
    # Filter feasible vertices
    feasible = []
    for px, py in pts:
        ok = True
        for le, op in parsed_cons:
            val = le.subs({x: px, y: py})
            if op == "≤" and val > 0:
                ok = False; break
            if op == "≥" and val < 0:
                ok = False; break
        if ok:
            zv = sp.nsimplify(z_expr.subs({x: px, y: py}), rational=True)
            feasible.append((px, py, zv))
    if not feasible:
        raise ValueError("no feasible corner points")
    feasible.sort(key=lambda item: float(item[2]))
    best = feasible[-1] if p["want"] == "max" else feasible[0]
    src = source_info("higher_math", 2, 2, "যোগাশ্রয়ী প্রোগ্রাম", "Linear Programming")
    verts_s = ", ".join(f"({px}, {py}) → Z = {zv}" for px, py, zv in feasible)
    lbl_bn = "সর্বোচ্চ মান" if p["want"] == "max" else "সর্বনিম্ন মান"
    lbl_en = "Maximum" if p["want"] == "max" else "Minimum"
    steps = [
        Step(bn(f"অভীষ্ট ফাংশন Z = {p['z']} এবং শর্তসমূহ: " + ", ".join(f"{a} {op} {b}" for a, op, b in p["cons"])),
             f"Objective Z = {p['z']} subject to: " + ", ".join(f"{a} {op} {b}" for a, op, b in p["cons"])),
        Step(bn(f"সম্ভাব্য ক্ষেত্রের কৌণিক বিন্দু ও Z এর মান: {verts_s}"),
             f"Feasible corner points & Z values: {verts_s}"),
        Step(bn(f"∴ Z এর {lbl_bn} = {best[2]}, বিন্দু ({best[0]}, {best[1]})-এ"),
             f"Therefore {lbl_en} Z = {best[2]} at ({best[0]}, {best[1]})"),
    ]
    return Result("hsc_math_lp", f"Z_{p['want']} = {best[2]} at ({best[0]}, {best[1]})",
                  bn(f"Z এর {lbl_bn} = {best[2]} (বিন্দু ({best[0]}, {best[1]}))"), steps,
                  "শর্তগুলোর সীমারেখার ছেদবিন্দু (কৌণিক বিন্দু) বের করে প্রতিটি বিন্দুতে Z এর মান যাচাই করো।",
                  "Find all feasible corner points from boundary intersections and evaluate Z at each.",
                  float(best[2]), {"subject": MATH, "source_override": src})


register(Solver("hsc_math_lp", 2, "যোগাশ্রয়ী প্রোগ্রাম (HSC)", "Linear programming (HSC)",
                {"z": "objective", "cons": "constraints", "want": "max|min"}, _rec_lp, _solve_lp,
                ["Maximize Z = 3x + 4y subject to x + y ≤ 4, x ≥ 0, y ≥ 0"], MATH))


# ================================================================ 2. HM 2nd Ch 5: Binomial Middle / General Term

def _rec_binomial_term(text: str):
    if not has(text, "middle term", "মধ্যপদ", "মধ্য পদ", "binomial", "দ্বিপদী", "general term", "সাধারণ পদ"):
        return None
    t = normalize_pdf_math(to_ascii_digits(text))
    m = re.search(r"\(([^()]+)\)\s*\^\s*(\d+)", t)
    if not m:
        return None
    inside, n = m.group(1).strip(), int(m.group(2))
    if n < 1 or n > 30:
        return None
    # Split inside into two additive terms at top-level + or - (skip leading sign)
    parts = re.split(r"(?<!^)(?=[+-])", inside.replace(" ", ""))
    if len(parts) != 2:
        return None
    return {"a": parts[0], "b": parts[1], "n": n, "raw": m.group(0)}


def _solve_binomial_term(p: dict) -> Result:
    n = p["n"]
    a_e = _p_gen(p["a"], "abxy")
    b_e = _p_gen(p["b"], "abxy")
    src = source_info("higher_math", 2, 5, "দ্বিপদী বিস্তৃতি", "Binomial Expansion")
    rs = [n // 2] if n % 2 == 0 else [n // 2, n // 2 + 1]
    terms_out = []
    steps = [Step(bn(f"বিস্তৃতি {p['raw']} এ মোট পদসংখ্যা = {n} + 1 = {n + 1}"),
                  f"Expansion {p['raw']} has n + 1 = {n + 1} terms")]
    for r in rs:
        coeff = math.comb(n, r)
        term = sp.simplify(coeff * (a_e ** (n - r)) * (b_e ** r))
        t_str = _s(term)
        steps.append(Step(bn(f"({r + 1})-তম মধ্যপদ = {n}C{r} · ({p['a']})^{n - r} · ({p['b']})^{r} = {coeff} · ({p['a']})^{n - r} · ({p['b']})^{r} = {t_str}"),
                          f"Term T_{r + 1} = {n}C{r} ({p['a']})^{n - r} ({p['b']})^{r} = {t_str}"))
        terms_out.append(t_str)
    ans = ", ".join(terms_out)
    return Result("hsc_math_binomial_term", ans, bn(f"মধ্যপদ = {ans}"), steps,
                  "n জোড় হলে মধ্যপদ ১টি: (n/2 + 1)-তম পদ; n বিজোড় হলে মধ্যপদ ২টি। সাধারণ পদ T_{r+1} = nCr · a^(n−r) · b^r।",
                  "If n is even, middle term is T_(n/2 + 1); if odd, two middle terms. Use T_(r+1) = nCr a^(n-r) b^r.",
                  ans, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_binomial_term", 5, "দ্বিপদী বিস্তৃতির মধ্যপদ (HSC)", "Binomial expansion middle term (HSC)",
                {"a": "first term", "b": "second term", "n": "power"}, _rec_binomial_term, _solve_binomial_term,
                ["Find the middle term of (a/x - b*x^2)^8"], MATH))


# ================================================================ 3. HM 1st Ch 4: Analytic Circle Equation

def _rec_circle(text: str):
    t = normalize_pdf_math(to_ascii_digits(text)).replace("²", "^2")
    if has(text, "পরাবৃত্ত", "উপবৃত্ত", "অধিবৃত্ত", "parabola", "ellipse", "hyperbola"):
        return None
    m = re.search(r"([0-9xy+\-*/^(). ]+)\s*=\s*([0-9xy+\-*/^(). ]+)", t.lower())
    if not m:
        return None
    eq_s = m.group(0)
    if "x^2" not in eq_s.replace(" ", "") or "y^2" not in eq_s.replace(" ", ""):
        return None
    if not has(text, "circle", "বৃত্ত", "কেন্দ্র", "ব্যাসার্ধ", "center", "centre", "radius"):
        return None
    return {"lhs": m.group(1).strip(), "rhs": m.group(2).strip()}


def _solve_circle(p: dict) -> Result:
    x, y = sp.symbols("x y")
    expr = sp.expand(_p_xy(p["lhs"]) - _p_xy(p["rhs"]))
    a_x = sp.simplify(expr.coeff(x, 2))
    a_y = sp.simplify(expr.coeff(y, 2))
    if a_x == 0 or a_x != a_y or expr.coeff(x * y) != 0:
        raise ValueError("not a circle")
    norm = sp.expand(expr / a_x)
    D = sp.simplify(norm.coeff(x, 1))
    E = sp.simplify(norm.coeff(y, 1))
    F = sp.simplify(norm.subs({x: 0, y: 0}))
    g, f = D / 2, E / 2
    cx, cy = -g, -f
    r2 = sp.simplify(g**2 + f**2 - F)
    if r2 < 0:
        raise ValueError("imaginary radius")
    r = sp.simplify(sp.sqrt(r2))
    src = source_info("higher_math", 1, 4, "বৃত্ত", "Circles")
    steps = [
        Step(bn(f"আদর্শ সমীকরণ x² + y² + 2gx + 2fy + c = 0 এর সাথে তুলনা করে পাই: g = {_s(g)}, f = {_s(f)}, c = {_s(F)}"),
             f"Comparing with x² + y² + 2gx + 2fy + c = 0: g = {_s(g)}, f = {_s(f)}, c = {_s(F)}"),
        Step(bn(f"কেন্দ্র (−g, −f) = ({_s(cx)}, {_s(cy)})"), f"Center (−g, −f) = ({_s(cx)}, {_s(cy)})"),
        Step(bn(f"ব্যাসার্ধ r = √(g² + f² − c) = √({_s(r2)}) = {_s(r)}"), f"Radius r = √(g² + f² − c) = √({_s(r2)}) = {_s(r)}"),
    ]
    ans_en = f"Center ({_s(cx)}, {_s(cy)}), radius r = {_s(r)}"
    ans_bn = f"কেন্দ্র ({_s(cx)}, {_s(cy)}), ব্যাসার্ধ r = {_s(r)}"
    return Result("hsc_math_circle", ans_en, bn(ans_bn), steps,
                  "x² + y² + 2gx + 2fy + c = 0 বৃত্তের কেন্দ্র (−g, −f) এবং ব্যাসার্ধ √(g² + f² − c)।",
                  "For x² + y² + 2gx + 2fy + c = 0, center is (−g, −f) and radius is √(g² + f² − c).",
                  float(r.evalf()), {"subject": MATH, "source_override": src})


register(Solver("hsc_math_circle", 4, "বৃত্তের সমীকরণ, কেন্দ্র ও ব্যাসার্ধ (HSC)", "Circle equation: center & radius (HSC)",
                {"lhs": "lhs", "rhs": "rhs"}, _rec_circle, _solve_circle,
                ["x^2 + y^2 - 6x + 4y - 12 = 0 বৃত্তের কেন্দ্র ও ব্যাসার্ধ কত?"], MATH))


# ================================================================ 4. HM 2nd Ch 6: Conics (Parabola, Ellipse, Hyperbola)

def _rec_conics(text: str):
    if not has(text, "পরাবৃত্ত", "উপবৃত্ত", "অধিবৃত্ত", "parabola", "ellipse", "hyperbola",
               "উপকেন্দ্র", "উৎকেন্দ্রিকতা", "নিয়ামক", "eccentricity", "directrix", "latus rectum"):
        return None
    t = normalize_pdf_math(to_ascii_digits(text)).replace("²", "^2")
    m = re.search(r"([0-9xy+\-*/^(). ]+)\s*=\s*([0-9xy+\-*/^(). ]+)", t.lower())
    if not m:
        return None
    eq_s = m.group(0)
    if "x^2" not in eq_s.replace(" ", "") and "y^2" not in eq_s.replace(" ", ""):
        return None
    return {"lhs": m.group(1).strip(), "rhs": m.group(2).strip()}


def _solve_conics(p: dict) -> Result:
    x, y = sp.symbols("x y")
    expr = sp.expand(_p_xy(p["lhs"]) - _p_xy(p["rhs"]))
    A = sp.simplify(expr.coeff(x, 2))
    C = sp.simplify(expr.coeff(y, 2))
    D = sp.simplify(expr.coeff(x, 1))
    E = sp.simplify(expr.coeff(y, 1))
    F = sp.simplify(expr.subs({x: 0, y: 0}))
    src = source_info("higher_math", 2, 6, "কনিক", "Conics")

    # Case 1: Parabola (exactly one of A, C is nonzero)
    if (A == 0) != (C == 0):
        if C != 0:  # (y - k)^2 = 4a(x - h)
            norm = sp.expand(expr / C)
            d1, e1, f1 = norm.coeff(x, 1), norm.coeff(y, 1), norm.subs({x: 0, y: 0})
            if d1 == 0:
                raise ValueError("degenerate parabola")
            k = -e1 / 2
            a4 = -d1
            a = sp.simplify(a4 / 4)
            h = sp.simplify((f1 - k**2) / (-d1))
            vx, vy = h, k
            fx, fy = sp.simplify(h + a), k
            lr = sp.simplify(sp.Abs(4 * a))
            dir_c = sp.simplify(h - a)
            dir_eq = f"x = {_s(dir_c)}" + (f" (অর্থাৎ x - {_s(dir_c)} = 0)" if dir_c > 0 else (f" (অর্থাৎ x + {_s(-dir_c)} = 0)" if dir_c < 0 else ""))
            dir_eq_en = f"x = {_s(dir_c)}" + (f" (x + {_s(-dir_c)} = 0)" if dir_c < 0 else (f" (x - {_s(dir_c)} = 0)" if dir_c > 0 else ""))
            form_s = f"(y - {_s(k)})² = 4({_s(a)})(x - {_s(h)})" if (h != 0 or k != 0) else f"y² = 4({_s(a)})x"
        else:  # (x - h)^2 = 4a(y - k)
            norm = sp.expand(expr / A)
            d1, e1, f1 = norm.coeff(x, 1), norm.coeff(y, 1), norm.subs({x: 0, y: 0})
            if e1 == 0:
                raise ValueError("degenerate parabola")
            h = -d1 / 2
            a4 = -e1
            a = sp.simplify(a4 / 4)
            k = sp.simplify((f1 - h**2) / (-e1))
            vx, vy = h, k
            fx, fy = h, sp.simplify(k + a)
            lr = sp.simplify(sp.Abs(4 * a))
            dir_c = sp.simplify(k - a)
            dir_eq = f"y = {_s(dir_c)}" + (f" (অর্থাৎ y - {_s(dir_c)} = 0)" if dir_c > 0 else (f" (অর্থাৎ y + {_s(-dir_c)} = 0)" if dir_c < 0 else ""))
            dir_eq_en = f"y = {_s(dir_c)}" + (f" (y - {_s(dir_c)} = 0)" if dir_c > 0 else (f" (y + {_s(-dir_c)} = 0)" if dir_c < 0 else ""))
            form_s = f"(x - {_s(h)})² = 4({_s(a)})(y - {_s(k)})" if (h != 0 or k != 0) else f"x² = 4({_s(a)})y"

        steps = [
            Step(bn(f"আদর্শ পরাবৃত্ত রূপ: {form_s} ⇒ a = {_s(a)}"), f"Standard parabola form: {form_s} ⇒ a = {_s(a)}"),
            Step(bn(f"শীর্ষবিন্দু (Vertex) = ({_s(vx)}, {_s(vy)}) · উপকেন্দ্র (Focus) = ({_s(fx)}, {_s(fy)})"),
                 f"Vertex = ({_s(vx)}, {_s(vy)}) · Focus = ({_s(fx)}, {_s(fy)})"),
            Step(bn(f"উপকেন্দ্রিক লম্বের দৈর্ঘ্য |4a| = {_s(lr)} · নিয়ামকের সমীকরণ: {dir_eq}"),
                 f"Latus rectum |4a| = {_s(lr)} · Directrix: {dir_eq_en}"),
        ]
        ans_en = f"Parabola: Vertex ({_s(vx)}, {_s(vy)}), Focus ({_s(fx)}, {_s(fy)}), LR = {_s(lr)}, Directrix {dir_eq_en}"
        ans_bn = f"পরাবৃত্ত: শীর্ষবিন্দু ({_s(vx)}, {_s(vy)}), উপকেন্দ্র ({_s(fx)}, {_s(fy)}), উপকেন্দ্রিক লম্ব = {_s(lr)}, নিয়ামক {dir_eq}"
        return Result("hsc_math_conics", ans_en, bn(ans_bn), steps,
                      "পরাবৃত্তকে (y−k)² = 4a(x−h) বা (x−h)² = 4a(y−k) আকারে এনে শীর্ষবিন্দু, উপকেন্দ্র ও নিয়ামক বের করো।",
                      "Complete the square to (y−k)² = 4a(x−h) or (x−h)² = 4a(y−k).",
                      float(lr.evalf()), {"subject": MATH, "source_override": src})

    # Case 2: Ellipse or Hyperbola (both A and C nonzero)
    h = sp.simplify(-D / (2 * A))
    k = sp.simplify(-E / (2 * C))
    rhs_val = sp.simplify(A * h**2 + C * k**2 - F)
    if rhs_val == 0:
        raise ValueError("degenerate conic")
    # Standard form: (x - h)^2 / p + (y - k)^2 / q = 1 where p = rhs/A, q = rhs/C
    pv = sp.simplify(rhs_val / A)
    qv = sp.simplify(rhs_val / C)
    if pv > 0 and qv > 0:  # Ellipse
        if pv >= qv:
            a2, b2, horiz = pv, qv, True
        else:
            a2, b2, horiz = qv, pv, False
        a_v, b_v = sp.simplify(sp.sqrt(a2)), sp.simplify(sp.sqrt(b2))
        e_v = sp.simplify(sp.sqrt(1 - b2 / a2))
        ae = sp.simplify(a_v * e_v)
        foci_s = f"({_s(h)} ± {_s(ae)}, {_s(k)})" if horiz else f"({_s(h)}, {_s(k)} ± {_s(ae)})"
        if h == 0 and k == 0:
            foci_s = f"(±{_s(ae)}, 0)" if horiz else f"(0, ±{_s(ae)})"
        lr = sp.simplify(2 * b2 / a_v)
        steps = [
            Step(bn(f"উপবৃত্তের আদর্শ রূপ: a² = {_s(a2)} (a = {_s(a_v)}), b² = {_s(b2)} (b = {_s(b_v)}), কেন্দ্র = ({_s(h)}, {_s(k)})"),
                 f"Standard ellipse: a² = {_s(a2)} (a = {_s(a_v)}), b² = {_s(b2)} (b = {_s(b_v)}), center = ({_s(h)}, {_s(k)})"),
            Step(bn(f"উৎকেন্দ্রিকতা e = √(1 − b²/a²) = {_s(e_v)} (≈ {_fmt(float(e_v.evalf()))})"),
                 f"Eccentricity e = √(1 − b²/a²) = {_s(e_v)} (≈ {_fmt(float(e_v.evalf()))})"),
            Step(bn(f"উপকেন্দ্র (Foci) = {foci_s} · উপকেন্দ্রিক লম্ব = 2b²/a = {_s(lr)}"),
                 f"Foci = {foci_s} · Latus rectum = 2b²/a = {_s(lr)}"),
        ]
        ans_en = f"Ellipse: e = {_s(e_v)} ({_fmt(float(e_v.evalf()))}), Foci {foci_s}, LR = {_s(lr)}"
        ans_bn = f"উপবৃত্ত: উৎকেন্দ্রিকতা e = {_s(e_v)} ({_fmt(float(e_v.evalf()))}), উপকেন্দ্র {foci_s}, উপকেন্দ্রিক লম্ব = {_s(lr)}"
        return Result("hsc_math_conics", ans_en, bn(ans_bn), steps,
                      "উপবৃত্তে বৃহৎ অক্ষের জন্য a > b ধরে e = √(1 − b²/a²) এবং উপকেন্দ্র (±ae, 0) বের করো।",
                      "For an ellipse with a > b, e = √(1 − b²/a²) and foci are at (±ae, 0).",
                      float(e_v.evalf()), {"subject": MATH, "source_override": src})

    if pv * qv < 0:  # Hyperbola
        if pv > 0:
            a2, b2, horiz = pv, -qv, True
        else:
            a2, b2, horiz = qv, -pv, False
        a_v, b_v = sp.simplify(sp.sqrt(a2)), sp.simplify(sp.sqrt(b2))
        e_v = sp.simplify(sp.sqrt(1 + b2 / a2))
        ae = sp.simplify(a_v * e_v)
        foci_s = f"(±{_s(ae)}, 0)" if (horiz and h == 0 and k == 0) else (f"(0, ±{_s(ae)})" if (h == 0 and k == 0) else f"({_s(h)} ± {_s(ae)}, {_s(k)})")
        lr = sp.simplify(2 * b2 / a_v)
        steps = [
            Step(bn(f"অধিবৃত্তের আদর্শ রূপ: a² = {_s(a2)} (a = {_s(a_v)}), b² = {_s(b2)} (b = {_s(b_v)}), কেন্দ্র = ({_s(h)}, {_s(k)})"),
                 f"Standard hyperbola: a² = {_s(a2)} (a = {_s(a_v)}), b² = {_s(b2)} (b = {_s(b_v)}), center = ({_s(h)}, {_s(k)})"),
            Step(bn(f"উৎকেন্দ্রিকতা e = √(1 + b²/a²) = {_s(e_v)} (≈ {_fmt(float(e_v.evalf()))})"),
                 f"Eccentricity e = √(1 + b²/a²) = {_s(e_v)} (≈ {_fmt(float(e_v.evalf()))})"),
            Step(bn(f"উপকেন্দ্র (Foci) = {foci_s} · উপকেন্দ্রিক লম্ব = 2b²/a = {_s(lr)}"),
                 f"Foci = {foci_s} · Latus rectum = 2b²/a = {_s(lr)}"),
        ]
        ans_en = f"Hyperbola: e = {_s(e_v)} ({_fmt(float(e_v.evalf()))}), Foci {foci_s}, LR = {_s(lr)}"
        ans_bn = f"অধিবৃত্ত: উৎকেন্দ্রিকতা e = {_s(e_v)} ({_fmt(float(e_v.evalf()))}), উপকেন্দ্র {foci_s}, উপকেন্দ্রিক লম্ব = {_s(lr)}"
        return Result("hsc_math_conics", ans_en, bn(ans_bn), steps,
                      "অধিবৃত্তের উৎকেন্দ্রিকতা e = √(1 + b²/a²) > 1 এবং উপকেন্দ্র (±ae, 0)।",
                      "For a hyperbola, e = √(1 + b²/a²) > 1 and foci are at (±ae, 0).",
                      float(e_v.evalf()), {"subject": MATH, "source_override": src})
    raise ValueError("not a supported conic")


register(Solver("hsc_math_conics", 6, "কনিক: পরাবৃত্ত, উপবৃত্ত ও অধিবৃত্ত (HSC)", "Conics: parabola, ellipse & hyperbola (HSC)",
                {"lhs": "lhs", "rhs": "rhs"}, _rec_conics, _solve_conics,
                ["y^2 = 4x পরাবৃত্তের শীর্ষবিন্দু ও উপকেন্দ্র নির্ণয় কর", "x^2/25 + y^2/9 = 1 উপবৃত্তের উৎকেন্দ্রিকতা কত?"], MATH))


# ================================================================ 5. HM 2nd Ch 7: Inverse Trigonometric Functions

def _rec_inv_trig(text: str):
    t = normalize_pdf_math(to_ascii_digits(text)).replace("⁻¹", "^-1")
    if not re.search(r"(?:sin|cos|tan|cot|sec|cosec|csc)\s*\^\s*-1|a(?:sin|cos|tan)\s*\(", t, re.I):
        return None
    if "=" in t or re.search(r"(?<![a-z])x(?![a-z])", t.lower()):
        return None
    # Extract the inverse-trig expression
    expr = re.sub(r"[ঀ-৿]+", " ", t)
    expr = re.sub(r"\b(?:find|value|of|principal|the|evaluate|calculate|is|what|what's)\b", " ", expr, flags=re.I)
    expr = expr.strip(" ?.।,")
    if not expr:
        return None
    return {"expr": expr}


def _solve_inv_trig(p: dict) -> Result:
    raw = p["expr"]
    e_s = raw
    for fn, sp_fn in (("cosec", "acsc"), ("csc", "acsc"), ("sec", "asec"), ("cot", "acot"),
                      ("sin", "asin"), ("cos", "acos"), ("tan", "atan")):
        e_s = re.sub(rf"{fn}\s*\^\s*-1", sp_fn, e_s, flags=re.I)
    e_s = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", e_s).replace("√", "sqrt")
    loc = {"asin": sp.asin, "acos": sp.acos, "atan": sp.atan, "acot": sp.acot,
           "asec": sp.asec, "acsc": sp.acsc, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
           "sqrt": sp.sqrt, "pi": sp.pi}
    val = parse_expr(e_s, local_dict=loc,
                     global_dict={"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational},
                     transformations=TRANS)
    # Handle atan(a) + atan(b) exact simplification (including xy > 1 -> pi + atan((x+y)/(1-xy)))
    exact = sp.simplify(val)
    ev = complex(exact.evalf())
    if abs(ev.imag) > 1e-7:
        raise ValueError("complex inverse trig result")
    rad_f = float(ev.real)
    # Check if exact simplifies to a clean rational multiple of pi (e.g. atan(2)+atan(3) = 3*pi/4!)
    pi_ratio = sp.nsimplify(rad_f / math.pi, rational=True, tolerance=1e-9)
    if abs(float(pi_ratio) * math.pi - rad_f) < 1e-9 and pi_ratio.q <= 24:
        exact = pi_ratio * sp.pi
    deg = math.degrees(rad_f)
    exact_s = _s(exact)
    src = source_info("higher_math", 2, 7, "বিপরীত ত্রিকোণমিতিক ফাংশন ও ত্রিকোণমিতিক সমীকরণ", "Inverse Trig & Trig Equations")
    steps = [
        Step(bn(f"প্রদত্ত রাশি: {raw}"), f"Given expression: {raw}"),
        Step(bn(f"মুখ্য মানের শাখা অনুযায়ী সরল করে পাই: {exact_s} রেডিয়ান = {_fmt(deg)}°"),
             f"Using principal value branches: {exact_s} rad = {_fmt(deg)}°"),
    ]
    ans_en = f"{exact_s} ({_fmt(deg)}°)"
    ans_bn = f"{exact_s} ({_fmt(deg)}°)"
    return Result("hsc_math_inv_trig", ans_en, bn(ans_bn), steps,
                  "মুখ্য মানের সীমা: sin⁻¹x, tan⁻¹x ∈ [−π/2, π/2] এবং cos⁻¹x ∈ [0, π]; xy > 1 হলে tan⁻¹x + tan⁻¹y = π + tan⁻¹((x+y)/(1−xy))।",
                  "Use principal branches; for xy > 1 use tan⁻¹x + tan⁻¹y = π + tan⁻¹((x+y)/(1−xy)).",
                  rad_f, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_inv_trig", 7, "বিপরীত ত্রিকোণমিতিক ফাংশন (HSC)", "Inverse trigonometric functions (HSC)",
                {"expr": "inverse trig expression"}, _rec_inv_trig, _solve_inv_trig,
                ["sin^-1(1/2) এর মান কত?", "tan^-1(2) + tan^-1(3) এর মান কত?"], MATH))


# ================================================================ 6. HM 2nd Ch 8 & 9: Force & Velocity Parallelogram Law (Resultant)

def _rec_resultant(text: str):
    if not has(text, "লব্ধি", "resultant", "বৃহত্তম লব্ধি", "ক্ষুদ্রতম লব্ধি"):
        return None
    if not has(text, "বল", "force", "বেগ", "velocity", "নৌকা", "স্রোত", "boat", "stream"):
        return None
    t = normalize_pdf_math(to_ascii_digits(text)).replace("²", "^2")
    is_vel = has(text, "বেগ", "velocity", "নৌকা", "স্রোত", "boat", "stream", "km/h", "m/s")
    unit = "km/h" if "km/h" in t.lower() else ("m/s" if "m/s" in t.lower() else "একক")

    # Pattern A: Greatest resultant (P + Q) & Least resultant (P - Q)
    m_max = re.search(r"(?:বৃহত্তম\s*লব্ধি|greatest\s*resultant)\D{0,15}(\d+(?:\.\d+)?)", t, re.I)
    m_min = re.search(r"(?:ক্ষুদ্রতম\s*লব্ধি|least\s*resultant)\D{0,15}(\d+(?:\.\d+)?)", t, re.I)
    m_deg = re.search(r"(\d+(?:\.\d+)?)\s*(?:°|ডিগ্রি|degree)", t, re.I)
    if m_max and m_min:
        return {"kind": "max_min", "M": float(m_max.group(1)), "m": float(m_min.group(1)), "is_vel": is_vel, "unit": unit}

    # Pattern B: Greatest resultant (P + Q) and 90° resultant R90 -> find least resultant (P - Q) and P, Q
    if m_max and m_deg and abs(float(m_deg.group(1)) - 90) < 1e-6:
        m_r90 = re.search(r"(?:90\s*(?:°|ডিগ্রি|degree)\D{0,25}?লব্ধি|resultant)\D{0,15}(\d+(?:\.\d+)?)", t, re.I)
        if m_r90:
            return {"kind": "max_r90", "M": float(m_max.group(1)), "R90": float(m_r90.group(1)), "is_vel": is_vel, "unit": unit}

    # Pattern C: Equal forces/velocities P = Q with R^2 = k * P^2 -> find angle α
    m_rp = re.search(r"r\s*\^\s*2\s*=\s*(\d+(?:\.\d+)?)\s*p\s*\^\s*2", t.lower())
    if m_rp and has(text, "সমান", "equal"):
        return {"kind": "equal_ratio", "k": float(m_rp.group(1)), "is_vel": is_vel}

    # Pattern D: Equal forces P = Q at angle α with resultant R (supports 3√3) -> find P
    if has(text, "সমান", "equal") and m_deg:
        m_r = re.search(r"(?:লব্ধি|resultant)\D{0,15}(\d+(?:\.\d+)?\s*√\s*\d+|\d+(?:\.\d+)?)", t, re.I)
        if m_r:
            rs = re.sub(r"(\d+)\s*√\s*(\d+)", r"\1*sqrt(\2)", m_r.group(1)).replace("√", "sqrt")
            r_val = float(sp.sympify(rs).evalf())
            return {"kind": "equal_find_p", "alpha": float(m_deg.group(1)), "R": r_val, "R_raw": m_r.group(1), "is_vel": is_vel, "unit": unit}

    # Strip angle from numbers list
    t_no_deg = re.sub(r"\d+(?:\.\d+)?\s*(?:°|ডিগ্রি|degree)", " ", t, flags=re.I)
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t_no_deg)]

    # Pattern E: Given P, Q, and angle α -> find Resultant R and direction θ
    if m_deg and len(nums) >= 2:
        return {"kind": "find_r", "P": nums[0], "Q": nums[1], "alpha": float(m_deg.group(1)), "is_vel": is_vel, "unit": unit}

    # Pattern F: Given P, Q, and Resultant R (no angle) -> find angle α
    if not m_deg and len(nums) >= 3 and has(text, "কোণ", "angle"):
        return {"kind": "find_alpha", "P": nums[0], "Q": nums[1], "R": nums[2], "is_vel": is_vel, "unit": unit}
    return None


def _solve_resultant(p: dict) -> Result:
    ch = 9 if p.get("is_vel") else 8
    ch_bn, ch_en = ("সমতলে বস্তুকণার গতি", "Motion in a Plane") if ch == 9 else ("স্থিতিবিদ্যা", "Statics")
    src = source_info("higher_math", 2, ch, ch_bn, ch_en)
    kind = p["kind"]
    unit = p.get("unit", "একক")

    if kind == "find_r":
        P, Q, a = p["P"], p["Q"], p["alpha"]
        rad = math.radians(a)
        R2 = P**2 + Q**2 + 2 * P * Q * math.cos(rad)
        R = math.sqrt(max(0.0, R2))
        theta = math.degrees(math.atan2(Q * math.sin(rad), P + Q * math.cos(rad)))
        r_round = round(R, 2)
        steps = [
            Step(bn(f"P = {_fmt(P)}, Q = {_fmt(Q)}, মধ্যবর্তী কোণ α = {_fmt(a)}°"), f"P = {_fmt(P)}, Q = {_fmt(Q)}, α = {_fmt(a)}°"),
            Step(bn(f"লব্ধি R = √(P² + Q² + 2PQ cos α) = √({_fmt(P)}² + {_fmt(Q)}² + 2·{_fmt(P)}·{_fmt(Q)}·cos {_fmt(a)}°) = √{_fmt(R2)} ≈ {_fmt(r_round)} {unit}"),
                 f"R = √(P² + Q² + 2PQ cos α) = √{_fmt(R2)} ≈ {_fmt(r_round)} {unit}"),
            Step(bn(f"দিক θ = tan⁻¹(Q sin α / (P + Q cos α)) = {_fmt(round(theta, 2))}°"),
                 f"Direction θ = tan⁻¹(Q sin α / (P + Q cos α)) = {_fmt(round(theta, 2))}°"),
        ]
        ans_en = f"R = {_fmt(r_round)} {unit} (√{_fmt(R2)}), θ = {_fmt(round(theta, 2))}°"
        ans_bn = f"লব্ধি R = {_fmt(r_round)} {unit} (√{_fmt(R2)}), কোণ θ = {_fmt(round(theta, 2))}°"
        return Result("hsc_math_resultant", ans_en, bn(ans_bn), steps,
                      "সামান্তরিক সূত্র: R = √(P² + Q² + 2PQ cos α) এবং tan θ = Q sin α / (P + Q cos α)।",
                      "Parallelogram law: R = √(P² + Q² + 2PQ cos α).", R, {"subject": MATH, "source_override": src})

    if kind == "find_alpha":
        P, Q, R = p["P"], p["Q"], p["R"]
        cos_a = max(-1.0, min(1.0, (R**2 - P**2 - Q**2) / (2 * P * Q)))
        a = math.degrees(math.acos(cos_a))
        steps = [
            Step(bn(f"R² = P² + Q² + 2PQ cos α ⇒ {_fmt(R)}² = {_fmt(P)}² + {_fmt(Q)}² + 2·{_fmt(P)}·{_fmt(Q)}·cos α"),
                 f"R² = P² + Q² + 2PQ cos α"),
            Step(bn(f"cos α = ({_fmt(R**2)} − {_fmt(P**2 + Q**2)}) / {_fmt(2 * P * Q)} = {_fmt(cos_a)} ⇒ α = {_fmt(a)}°"),
                 f"cos α = {_fmt(cos_a)} ⇒ α = {_fmt(a)}°"),
        ]
        return Result("hsc_math_resultant", f"α = {_fmt(a)}°", bn(f"মধ্যবর্তী কোণ α = {_fmt(a)}°"), steps,
                      "cos α = (R² − P² − Q²) / (2PQ) ব্যবহার করো।", "Use cos α = (R² − P² − Q²) / (2PQ).",
                      a, {"subject": MATH, "source_override": src})

    if kind == "equal_find_p":
        a, R = p["alpha"], p["R"]
        denom = 2 * math.cos(math.radians(a / 2))
        P = R / denom
        steps = [
            Step(bn(f"সমান বলদ্বয় P হলে লব্ধি R = 2P cos(α/2) ⇒ {p['R_raw']} = 2P cos({_fmt(a/2)}°)"),
                 f"For equal forces P, R = 2P cos(α/2) ⇒ {p['R_raw']} = 2P cos({_fmt(a/2)}°)"),
            Step(bn(f"∴ P = {_fmt(P)} {unit}"), f"Therefore P = {_fmt(P)} {unit}"),
        ]
        return Result("hsc_math_resultant", f"P = {_fmt(P)} {unit}", bn(f"P = {_fmt(P)} {unit}"), steps,
                      "দুটি সমান বল P এর লব্ধি R = 2P cos(α/2)।", "For equal forces P, R = 2P cos(α/2).",
                      P, {"subject": MATH, "source_override": src})

    if kind == "equal_ratio":
        k = p["k"]
        cos_a = max(-1.0, min(1.0, (k - 2) / 2))
        a = math.degrees(math.acos(cos_a))
        steps = [
            Step(bn(f"সমান বল P হলে R² = P² + P² + 2P² cos α = 2P²(1 + cos α)"), "R² = 2P²(1 + cos α)"),
            Step(bn(f"শর্তমতে {_fmt(k)}P² = 2P²(1 + cos α) ⇒ cos α = {_fmt(cos_a)} ⇒ α = {_fmt(a)}°"),
                 f"{_fmt(k)}P² = 2P²(1 + cos α) ⇒ cos α = {_fmt(cos_a)} ⇒ α = {_fmt(a)}°"),
        ]
        return Result("hsc_math_resultant", f"α = {_fmt(a)}°", bn(f"মধ্যবর্তী কোণ α = {_fmt(a)}°"), steps,
                      "R² = 2P²(1 + cos α) বসিয়ে cos α বের করো।", "Substitute into R² = 2P²(1 + cos α).",
                      a, {"subject": MATH, "source_override": src})

    if kind == "max_r90":
        M, R90 = p["M"], p["R90"]
        # (P+Q)^2 = M^2, P^2+Q^2 = R90^2 -> 2PQ = M^2 - R90^2 -> (P-Q)^2 = 2*R90^2 - M^2
        diff2 = 2 * R90**2 - M**2
        diff = math.sqrt(max(0.0, diff2))
        P, Q = (M + diff) / 2, (M - diff) / 2
        steps = [
            Step(bn(f"বৃহত্তম লব্ধি P + Q = {_fmt(M)} এবং 90° কোণে P² + Q² = {_fmt(R90)}² = {_fmt(R90**2)}"),
                 f"P + Q = {_fmt(M)} and P² + Q² = {_fmt(R90**2)}"),
            Step(bn(f"2PQ = (P + Q)² − (P² + Q²) = {_fmt(M**2 - R90**2)} ⇒ (P − Q)² = 2(P² + Q²) − (P + Q)² = {_fmt(diff2)}"),
                 f"(P − Q)² = 2(P² + Q²) − (P + Q)² = {_fmt(diff2)}"),
            Step(bn(f"∴ ক্ষুদ্রতম লব্ধি P − Q = {_fmt(diff)} {unit} (বল দুটি P = {_fmt(P)}, Q = {_fmt(Q)})"),
                 f"Least resultant P − Q = {_fmt(diff)} {unit} (P = {_fmt(P)}, Q = {_fmt(Q)})"),
        ]
        return Result("hsc_math_resultant", f"P − Q = {_fmt(diff)} (P = {_fmt(P)}, Q = {_fmt(Q)})",
                      bn(f"ক্ষুদ্রতম লব্ধি P − Q = {_fmt(diff)} {unit} (P = {_fmt(P)}, Q = {_fmt(Q)})"), steps,
                      "(P + Q)² + (P − Q)² = 2(P² + Q²) সম্পর্কটি ব্যবহার করো।",
                      "Use (P + Q)² + (P − Q)² = 2(P² + Q²).", diff, {"subject": MATH, "source_override": src})

    # max_min
    M, m = p["M"], p["m"]
    P, Q = (M + m) / 2, (M - m) / 2
    steps = [
        Step(bn(f"বৃহত্তম লব্ধি P + Q = {_fmt(M)} এবং ক্ষুদ্রতম লব্ধি P − Q = {_fmt(m)}"),
             f"Greatest P + Q = {_fmt(M)}, least P − Q = {_fmt(m)}"),
        Step(bn(f"যোগ করে 2P = {_fmt(M + m)} ⇒ P = {_fmt(P)} এবং বিয়োগ করে 2Q = {_fmt(M - m)} ⇒ Q = {_fmt(Q)}"),
             f"Adding gives P = {_fmt(P)} and subtracting gives Q = {_fmt(Q)}"),
    ]
    return Result("hsc_math_resultant", f"P = {_fmt(P)}, Q = {_fmt(Q)}", bn(f"{_fmt(P)} {unit} ও {_fmt(Q)} {unit}"), steps,
                  "বৃহত্তম লব্ধি P + Q ও ক্ষুদ্রতম লব্ধি P − Q যোগ-বিয়োগ করো।", "Add and subtract P + Q and P − Q.",
                  (P, Q), {"subject": MATH, "source_override": src})


register(Solver("hsc_math_resultant", 8, "বল ও বেগের সামান্তরিক সূত্র / লব্ধি (HSC)", "Force & velocity parallelogram law (HSC)",
                {"kind": "find_r|find_alpha|equal_find_p|equal_ratio|max_r90|max_min"}, _rec_resultant, _solve_resultant,
                ["নৌকার বেগ 14 km/h, স্রোতের বেগ 9 km/h এবং মধ্যবর্তী কোণ 60° হলে লব্ধি বেগ কত?"], MATH))


# ================================================================ 7. HM 1st Ch 9–10: General Calculus (d/dx, Limits, Definite Integrals)

def _rec_hsc_calculus(text: str):
    t = normalize_pdf_math(to_ascii_digits(text)).strip().rstrip("?।")
    # 1. Limit: "lim (x->2) (x^2 - 4)/(x - 2)" or "limit x->0 sin(x)/x"
    m_lim = re.search(r"lim(?:it)?\s*\(?\s*x\s*(?:->|→)\s*([^\s)]+)\s*\)?\s*([0-9a-zA-Z+\-*/^(). ]+)", t, re.I)
    if m_lim:
        expr_s = re.sub(r"\b(?:এর|মান|কত|নির্ণয়|কর|find|value|of)\b.*$", "", m_lim.group(2), flags=re.I).strip()
        return {"kind": "limit", "to": m_lim.group(1).strip(), "expr": expr_s}

    # 2. Definite integral: "integrate x^2 dx from 0 to 3"
    m_def = re.search(r"(?:integrate|∫)\s+(.+?)\s*(?:dx)?\s+from\s+(-?\d+(?:/\d+|\.\d+)?|pi|π|-pi)\s+to\s+(-?\d+(?:/\d+|\.\d+)?|pi|π|-pi)", t, re.I)
    if m_def:
        return {"kind": "def_int", "expr": m_def.group(1).strip(), "a": m_def.group(2).strip(), "b": m_def.group(3).strip()}

    # 3. Derivative: "d/dx (3x^3 - 5x^2 + 4x - 7)" or "differentiate sin(2x) + x^2"
    m_ddx = re.search(r"d\s*/\s*dx\s*\(([^()]+(?:\([^()]*\)[^()]*)*)\)|d\s*/\s*dx\s+([0-9a-zA-Z+\-*/^(). ]+)", t, re.I)
    if m_ddx:
        raw = (m_ddx.group(1) or m_ddx.group(2)).strip()
        raw = re.sub(r"\s+(?:নির্ণয়|কর|কত|find).*$", "", raw, flags=re.I).strip()
        return {"kind": "diff", "expr": raw}
    m_diff = re.match(r"^(?:differentiate|find\s+(?:the\s+)?derivative\s+of)\s+(.+?)(?:\s+with\s+respect\s+to\s+x)?$", t, re.I)
    if m_diff:
        return {"kind": "diff", "expr": m_diff.group(1).strip()}
    return None


def _solve_hsc_calculus(p: dict) -> Result:
    x = sp.Symbol("x")
    kind = p["kind"]
    if kind == "limit":
        e = _p_gen(p["expr"], "x")
        pt = sp.oo if p["to"] in ("oo", "inf", "∞") else (-sp.oo if p["to"] in ("-oo", "-inf", "-∞") else _p_gen(p["to"], ""))
        val = sp.simplify(sp.limit(e, x, pt))
        src = source_info("higher_math", 1, 9, "অন্তরীকরণ", "Differentiation")
        steps = [
            Step(bn(f"প্রদত্ত সীমা: lim (x → {p['to']}) {_s(e)}"), f"Given limit: lim (x → {p['to']}) {_s(e)}"),
            Step(bn(f"সরলীকরণ/উৎপাদকে বিশ্লেষণ করে সীমার মান = {_s(val)}"), f"Evaluating limit gives {_s(val)}"),
        ]
        return Result("hsc_math_calculus", _s(val), bn(_s(val)), steps,
                      "0/0 আকার হলে লব ও হর উৎপাদকে বিশ্লেষণ করো অথবা L'Hôpital-এর নিয়ম প্রয়োগ করো।",
                      "Factor numerator/denominator to cancel 0/0 factors, or apply L'Hôpital's rule.",
                      float(val.evalf()) if val.is_number else _s(val), {"subject": MATH, "source_override": src})

    if kind == "def_int":
        e = _p_gen(p["expr"], "x")
        a = _p_gen(p["a"], "")
        b = _p_gen(p["b"], "")
        anti = sp.integrate(e, x)
        val = sp.simplify(sp.integrate(e, (x, a, b)))
        src = source_info("higher_math", 1, 10, "যোগজীকরণ", "Integration")
        steps = [
            Step(bn(f"অনির্দিষ্ট যোগজ F(x) = ∫ ({_s(e)}) dx = {_s(anti)}"), f"Antiderivative F(x) = {_s(anti)}"),
            Step(bn(f"নির্দিষ্ট যোগজ = F({_s(b)}) − F({_s(a)}) = {_s(val)}"), f"Definite integral = F({_s(b)}) − F({_s(a)}) = {_s(val)}"),
        ]
        return Result("hsc_math_calculus", _s(val), bn(_s(val)), steps,
                      "আগে F(x) বের করো, তারপর ঊর্ধ্বসীমা থেকে নিম্নসীমা বিয়োগ করো: F(b) − F(a)।",
                      "Find antiderivative F(x), then compute F(b) − F(a).",
                      float(val.evalf()) if val.is_number else _s(val), {"subject": MATH, "source_override": src})

    # diff
    e = _p_gen(p["expr"], "x")
    d = sp.simplify(sp.diff(e, x))
    src = source_info("higher_math", 1, 9, "অন্তরীকরণ", "Differentiation")
    ans_plain = str(d).replace("**", "^").replace("*", "")
    steps = [
        Step(bn(f"প্রদত্ত ফাংশন: f(x) = {_s(e)}"), f"Given function: f(x) = {_s(e)}"),
        Step(bn(f"অন্তরক সহগ d/dx ({_s(e)}) = {_s(d)} ({ans_plain})"), f"Derivative d/dx ({_s(e)}) = {_s(d)} ({ans_plain})"),
    ]
    return Result("hsc_math_calculus", ans_plain, bn(_s(d)), steps,
                  "d/dx(xⁿ) = n·xⁿ⁻¹, d/dx(sin ax) = a cos ax, d/dx(cos ax) = −a sin ax সূত্র ব্যবহার করো।",
                  "Apply power rule, trig rules, and chain rule.", ans_plain, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_calculus", 9, "অন্তরীকরণ, সীমা ও নির্দিষ্ট যোগজ (HSC)", "Differentiation, limits & definite integrals (HSC)",
                {"kind": "diff|limit|def_int", "expr": "expression"}, _rec_hsc_calculus, _solve_hsc_calculus,
                ["d/dx (3x^3 - 5x^2 + 4x - 7)", "lim (x->2) (x^2 - 4)/(x - 2)", "integrate x^2 dx from 0 to 3"], MATH))


# ================================================================ 8. Thermal Decomposition Stoichiometry (CaCO3 -> CaO + CO2, etc.)

DECOMPS = [
    ("CaCO3", 1, "CaO", 1, "CO2", 1, "CaCO3 → CaO + CO2"),
    ("KClO3", 2, "KCl", 2, "O2", 3, "2KClO3 → 2KCl + 3O2"),
    ("NaHCO3", 2, "Na2CO3", 1, "CO2", 1, "2NaHCO3 → Na2CO3 + H2O + CO2"),
    ("MgCO3", 1, "MgO", 1, "CO2", 1, "MgCO3 → MgO + CO2"),
]


def _rec_decomp(text: str):
    if "→" in text or "->" in text or "=>" in text:
        return None
    if not has(text, "তাপ দিলে", "তাপে", "উত্তপ্ত", "heat", "heated", "decompos", "বিযোজন", "উৎপন্ন", "produced"):
        return None
    t = to_ascii_digits(text)
    mm = re.search(r"(\d+(?:\.\d+)?)\s*(?:g\b|গ্রাম|gm)", t, re.I)
    if not mm:
        return None
    for react, rc, prod1, p1c, prod2, p2c, eq_s in DECOMPS:
        if react in t and (prod1 in t or prod2 in t):
            target, tc = (prod1, p1c) if prod1 in t else (prod2, p2c)
            return {"mass": float(mm.group(1)), "react": react, "rc": rc, "target": target, "tc": tc, "eq": eq_s}
    return None


def _solve_decomp(p: dict) -> Result:
    from .chemistry import molar_mass
    mr = molar_mass(p["react"])
    mt = molar_mass(p["target"])
    out_mass = p["mass"] * (p["tc"] * mt) / (p["rc"] * mr)
    steps = [
        Step(f"সমতাকৃত বিক্রিয়া: {p['eq']}", f"Balanced equation: {p['eq']}"),
        Step(bn(f"{p['rc']} মোল {p['react']} ({_fmt(p['rc']*mr)} g) থেকে {p['tc']} মোল {p['target']} ({_fmt(p['tc']*mt)} g) উৎপন্ন হয়।"),
             f"{p['rc']} mol {p['react']} ({_fmt(p['rc']*mr)} g) produces {p['tc']} mol {p['target']} ({_fmt(p['tc']*mt)} g)."),
        Step(bn(f"∴ {_fmt(p['mass'])} g {p['react']} থেকে উৎপন্ন {p['target']} = ({_fmt(p['tc']*mt)} × {_fmt(p['mass'])}) / {_fmt(p['rc']*mr)} = {_fmt(out_mass)} g"),
             f"Mass of {p['target']} = ({_fmt(p['tc']*mt)} × {_fmt(p['mass'])}) / {_fmt(p['rc']*mr)} = {_fmt(out_mass)} g"),
    ]
    return Result("hsc_chem_decomp", f"{_fmt(out_mass)} g {p['target']}", bn(f"{_fmt(out_mass)} গ্রাম {p['target']}"), steps,
                  "সমতাকৃত বিক্রিয়া থেকে মোল-ভর অনুপাত বের করে ঐকিক নিয়ম প্রয়োগ করো।",
                  "Use stoichiometric mass ratio from the balanced decomposition equation.",
                  out_mass, {"subject": CHEM})


register(Solver("hsc_chem_decomp", 6, "তাপীয় বিযোজন স্টয়কিওমেট্রি", "Thermal decomposition stoichiometry",
                {"mass": "g", "react": "reactant", "target": "product"}, _rec_decomp, _solve_decomp,
                ["50 g CaCO3 তাপ দিলে কত গ্রাম CaO উৎপন্ন হবে?"], CHEM))
