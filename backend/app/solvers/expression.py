"""Tolerant reading of the math a student types, and a catch-all for bare expressions.

* tolerant(text): the second reading of a message that no solver understood the first time.
  x*x, x×x, x.x, x গুণ x, x ক্রস x, x into x, x X x -> x*x (the parser makes that x²);
  x**2, x2, x², x স্কয়ার, x বর্গ, (a+b) whole square -> powers; 'plus', 'যোগ' and the like -> operators.
* "expression": a bare expression with no instruction (x*x + y*y, x^2-5x+6, (a+b)^3, 2x+3y-x),
  or one with 'simplify / factorise / expand' that no other solver took. SymPy simplifies, expands
  and factorises, and the steps name the textbook identity when one fits.
* "equation_letter": one equation in a single letter other than x (2y + 3 = 11, 3a - 4 = 8).
"""
import re

import sympy as sp

from .base import FUNCS, Result, Solver, Step, bn, clean, parse, register, show

SUP = str.maketrans({"⁰": "^0", "¹": "^1", "⁴": "^4", "⁵": "^5", "⁶": "^6", "⁷": "^7", "⁸": "^8", "⁹": "^9"})
OPERAND = r"[a-z0-9)\]]"
NEXT = r"[a-z0-9(\[]"

# Spoken or typed words for operators and powers. Longest first, so 'whole square' wins over 'square'.
POWER_WORDS = [
    (r"\s*(?:whole\s*squared?|whole\s*sq|er\s*borgo|এর\s*বর্গ|স্কয়ার|স্কোয়ার|স্কয়ার|squared|square|sq|borgo|বর্গ)(?![a-z])", "^2"),
    (r"\s*(?:whole\s*cubed?|er\s*ghon|এর\s*ঘন|কিউব|cubed|cube|ghon|ঘন)(?![a-z])", "^3"),
]
OP_WORDS = [
    (r"(?:গুণ|গুন|ক্রস|into|times|cross|multiplied\s*by|star|গুণন)", "*"),
    (r"(?:ভাগ|divided\s*by|over)", "/"),
    (r"(?:যোগ|plus|added\s*to)", "+"),
    (r"(?:বিয়োগ|বিয়োগ|minus)", "-"),
    (r"(?:is\s+)?(?:equal\s+to|equals)", "="),
]
# '1 by x', 'x plus 1 by x' as spoken: 'by' is a fraction bar only between a number or a lone letter and the next one,
# so 'increase by 5' or 'multiply by' stay words
BY_WORD = re.compile(r"(?<![A-Za-z])(\d+(?:\.\d+)?|[A-Za-z](?:\^\d)?|\))\s+by\s+(?=(?:\d|\(|[A-Za-z](?![A-Za-z])))", re.I)


def tolerant(text: str) -> str:
    """Rewrite the loose ways students type math into plain a^2 / a*b form. Words that are not math stay."""
    t = clean(text).translate(SUP)
    t = t.replace("**", "^").replace("·", "*").replace("⋅", "*").replace("✕", "*").replace("✖", "*")
    for pat, rep in OP_WORDS:
        t = re.sub(rf"(?<={OPERAND})\s*{pat}\s*(?={NEXT})", rep, t, flags=re.I)
    t = BY_WORD.sub(r"\1/", t)
    # x X x or x x y as a cross sign: an x standing alone between two operands
    t = re.sub(rf"(?<={OPERAND})\s+[xX]\s+(?={NEXT})", "*", t)
    # 'a+b whole square' with no brackets: the whole run before the word is the base
    t = re.sub(r"([0-9a-zA-Z+\-*/^ ]*[+\-][0-9a-zA-Z+\-*/^ ]*?)\s+whole\s*(square|squared|cube|cubed)\b",
               lambda m: f"({m.group(1).strip()}) whole {m.group(2)}", t)
    for pat, rep in POWER_WORDS:
        t = re.sub(r"(?<=[a-zA-Z0-9)])" + pat, rep, t)
    t = re.sub(r"(?<=[a-zA-Z])\.(?=[a-zA-Z])", "*", t)               # x.x
    t = re.sub(r"(?<![a-zA-Z0-9_])([a-zA-Z])(\d)(?![\d.])", r"\1^\2", t)  # x2 -> x^2 (log2, sin30 untouched)
    return t


# ---------------------------------------------------------------- bare expressions

FACTOR_W = ("factor", "উৎপাদক", "উত্পাদক", "utpadok", "বিশ্লেষণ")
EXPAND_W = ("expand", "বিস্তার", "বিস্তৃত", "gun koro", "গুণ কর", "multiply out")
SIMPLIFY_W = ("simplify", "simplyfy", "simplfy", "সরল", "shorol", "sorol")
# Words that only frame the question. Removed before checking that what is left is pure math.
FILLER_BN = ["উৎপাদকে বিশ্লেষণ", "উত্পাদকে বিশ্লেষণ", "এর মান কত", "মান নির্ণয়", "মান নির্ণয়", "নির্ণয়", "নির্ণয়",
             "উৎপাদকে", "বিশ্লেষণ", "বিস্তার", "বিস্তৃত", "সরল", "করো", "কর", "এর", "মান", "কত", "কী", "কি", "হবে", "দেখাও", "বের"]
FILLER_EN = r"\b(?:please|pls|plz|factori[sz]e|factor|expand|simpl[a-z]*fy|simplify|shorol|sorol|utpadoke|utpadok|bisleshon|" \
            r"koro|kor|korun|er|man|koto|ki|hobe|find|the|value|of|what|whats|is|evaluate|calculate|calc|answer|ans|now|" \
            r"this|expression|kindly|bro|vai|bhai|give|me|do|it)\b"


def _mode(text: str) -> str | None:
    low = text.lower()
    if any(w in low for w in FACTOR_W):
        return "factor"
    if any(w in low for w in EXPAND_W):
        return "expand"
    if any(w in low for w in SIMPLIFY_W):
        return "simplify"
    return None


def _strip_frame(t: str) -> str:
    for w in FILLER_BN:
        t = t.replace(w, " ")
    t = re.sub(FILLER_EN, " ", t.lower())
    t = re.sub(r"=\s*\?|[?:।!;'\"]", " ", t)
    return re.sub(r"\s+", " ", t).strip(" .,")


def _pure_math(s: str) -> bool:
    """Only digits, operators, brackets and short letter runs (x, xy, abc) or known functions."""
    if not s or len(s) > 160 or not re.fullmatch(r"[0-9a-z+\-*/^(). ]+", s):
        return False
    if re.search(r"[a-z0-9)]\s+[a-z]{2,}(?![a-z(])|(?<![a-z])[a-z]{2,}\s+[a-z0-9(]", re.sub(r"sqrt|sin|cos|tan|cot|sec|log", "", s)):
        return False  # 'x+1 ar', 'y*y ta': a word sitting next to the math, not a product
    return all(w in FUNCS or len(w) <= 3 for w in re.findall(r"[a-z]+", s))


def is_pure_math(text: str) -> bool:
    """Nothing but math once the framing words (simplify, koro, কত ...) are gone; '=' allowed."""
    return _pure_math(_strip_frame(text).replace("=", " ").replace(",", " "))


def _rec_expression(text: str):
    if "=" in text or re.search(r"[A-Z]\s*=\s*\{", text):
        return None
    t = tolerant(text)
    if "=" in t:
        return None
    rest = _strip_frame(t)
    if not _pure_math(rest):
        return None
    letters = re.sub(r"sqrt|sin|cos|tan|cot|sec|cosec|csc|log|pi", "", rest)
    if not re.search(r"[a-z]", letters) or not re.search(r"[+\-*/^(]|\d[a-z]|[a-z]\d", rest):
        return None
    try:
        e = parse(rest)
    except Exception:
        return None
    if not e.free_symbols:
        return None
    return {"expression": rest, "mode": _mode(text) or "auto"}


def _sign_split(term):
    c, rest = term.as_coeff_Mul()
    return (-term, -1) if c < 0 else (term, 1)


def _root(term, k: int):
    """k-th root of a monomial term as a clean polynomial monomial (4x² -> 2x), or None."""
    if term.is_number:
        r = sp.nsimplify(sp.root(term, k)) if term > 0 else None
        return r if r is not None and r.is_Rational else None
    r = sp.powdenest(sp.root(term, k), force=True)
    r = sp.expand_power_base(r, force=True)
    r = sp.powdenest(r, force=True)
    try:
        if r.is_polynomial() and all(c.is_Rational for c in sp.Poly(r, *sorted(r.free_symbols, key=str)).coeffs()):
            return r
    except Exception:
        return None
    return None


def _identity(e, ex, f) -> tuple[str, str, str, str] | None:
    """(name_bn, name_en, formula, a/b line) for the textbook identity this expression shows, if any."""
    # (a ± b)², (a ± b)³, (a + b + c)² written out as a power
    if isinstance(e, sp.Pow) and e.exp in (2, 3) and isinstance(e.base, sp.Add):
        terms = sp.Add.make_args(e.base)
        if len(terms) == 2:
            a, (b, s) = terms[0], _sign_split(terms[1])
            if a.as_coeff_Mul()[0] < 0 and s > 0:
                a, (b, s) = terms[1], _sign_split(terms[0])
            op = "+" if s > 0 else "−"
            formula = {(2, 1): "(a + b)² = a² + 2ab + b²", (2, -1): "(a − b)² = a² − 2ab + b²",
                       (3, 1): "(a + b)³ = a³ + 3a²b + 3ab² + b³", (3, -1): "(a − b)³ = a³ − 3a²b + 3ab² − b³"}[(int(e.exp), s)]
            word = ("বর্গ", "square") if e.exp == 2 else ("ঘন", "cube")
            return (f"(a {op} b) এর {word[0]}", f"the {word[1]} of (a {op} b)", formula, f"a = {show(a)}, b = {show(b)}")
        if len(terms) == 3 and e.exp == 2:
            return ("তিন পদের বর্গ", "the square of three terms", "(a + b + c)² = a² + b² + c² + 2ab + 2bc + 2ca",
                    ", ".join(f"{'abc'[i]} = {show(t)}" for i, t in enumerate(terms)))
    terms = sp.Add.make_args(ex)
    # perfect square / cube written out: a² ± 2ab + b² = (a ± b)²
    if isinstance(f, sp.Pow) and f.exp in (2, 3) and isinstance(f.base, sp.Add) and len(sp.Add.make_args(f.base)) == 2:
        bt = sp.Add.make_args(f.base)
        a, (b, s) = bt[0], _sign_split(bt[1])
        op = "+" if s > 0 else "−"
        if f.exp == 2:
            formula = f"a² {op} 2ab + b² = (a {op} b)²"
            return ("পূর্ণবর্গ", "a perfect square", formula, f"a = {show(a)}, b = {show(b)}")
        formula = "a³ + 3a²b + 3ab² + b³ = (a + b)³" if s > 0 else "a³ − 3a²b + 3ab² − b³ = (a − b)³"
        return ("পূর্ণ ঘন", "a perfect cube", formula, f"a = {show(a)}, b = {show(b)}")
    if len(terms) == 2:
        (p, sp_), (q, sq) = _sign_split(terms[0]), _sign_split(terms[1])
        if sp_ < 0 and sq > 0:
            (p, sp_), (q, sq) = (q, sq), (p, sp_)
        if sp_ > 0:
            a2, b2 = _root(p, 2), _root(q, 2)
            if a2 is not None and b2 is not None and not (a2.is_number and b2.is_number):
                if sq > 0:
                    return ("দুইটি বর্গের যোগফল", "a sum of two squares", "a² + b² = (a + b)² − 2ab = (a − b)² + 2ab",
                            f"a = {show(a2)}, b = {show(b2)}")
                return ("দুইটি বর্গের অন্তর", "a difference of two squares", "a² − b² = (a + b)(a − b)", f"a = {show(a2)}, b = {show(b2)}")
            a3, b3 = _root(p, 3), _root(q, 3)
            if a3 is not None and b3 is not None and not (a3.is_number and b3.is_number):
                if sq > 0:
                    return ("দুইটি ঘনের যোগফল", "a sum of two cubes", "a³ + b³ = (a + b)(a² − ab + b²)", f"a = {show(a3)}, b = {show(b3)}")
                return ("দুইটি ঘনের অন্তর", "a difference of two cubes", "a³ − b³ = (a − b)(a² + ab + b²)", f"a = {show(a3)}, b = {show(b3)}")
    # (x + a)(x + b) = x² + (a + b)x + ab
    syms = sorted(ex.free_symbols, key=str)
    if len(syms) == 1 and ex.is_polynomial() and sp.degree(ex, syms[0]) == 2 and f != ex and isinstance(f, sp.Mul):
        return ("মধ্যপদ বিভাজন", "splitting the middle term", "(x + a)(x + b) = x² + (a + b)x + ab", "")
    return None


def _repeat_note(raw: str) -> Step | None:
    """'x*x' -> a step saying x × x = x²."""
    sup = {2: "²", 3: "³", 4: "⁴", 5: "⁵"}
    seen = []
    for m in re.finditer(r"(?<![a-z0-9^])([a-z])((?:\s*\*\s*\1)+)(?![a-z0-9(^])", raw):
        k = m.group(0).count(m.group(1))
        if 2 <= k <= 5:
            seen.append(f"{' × '.join([m.group(1)] * k)} = {m.group(1)}{sup[k]}")
    for m in re.finditer(r"(?<![a-z0-9^])([a-z])\1{1,4}(?![a-z0-9(^])", raw):
        k = len(m.group(0))
        seen.append(f"{m.group(0)} = {' × '.join(m.group(1) * k)} = {m.group(1)}{sup[k]}")
    if not seen:
        return None
    s = ", ".join(dict.fromkeys(seen))
    return Step(bn(f"একই রাশি বারবার গুণ মানে ঘাত: {s}"), f"Multiplying the same letter again and again is a power: {s}")


def _solve_expression(p: dict) -> Result:
    raw, mode = p["expression"], p.get("mode", "auto")
    e = parse(raw)
    ex = sp.expand(e)
    num_, den = sp.fraction(sp.together(e))
    rational = den.free_symbols != set()
    f = sp.factor(sp.cancel(e)) if rational else sp.factor(ex)
    steps = [Step(bn(f"রাশি: {show(e)}"), f"Expression: {show(e)}")]
    rep = _repeat_note(raw)
    if rep:
        steps.insert(0, rep)
    if rational:
        fn, fd = sp.factor(num_), sp.factor(den)
        steps.append(Step(bn(f"লব ও হরকে উৎপাদকে ভাঙি: ({show(fn)}) / ({show(fd)})"),
                          f"Factorise the top and the bottom: ({show(fn)}) / ({show(fd)})"))
        res = sp.cancel(e)
        g = sp.gcd(num_, den)
        if g != 1 and not g.is_number:
            steps.append(Step(bn(f"সাধারণ উৎপাদক {show(g)} কেটে দিই (ধরে নিই {show(g)} ≠ 0)।"),
                              f"Cancel the common factor {show(g)} (assuming {show(g)} ≠ 0)."))
        ans = show(sp.factor(res))
        steps.append(Step(bn(f"উত্তর: {ans}"), f"Answer: {ans}"))
        return Result("algebraic_simplify", ans, bn(ans), steps, "লব ও হরকে আগে উৎপাদকে ভাঙো, তারপর মিল থাকা উৎপাদক কাটো।",
                      "Factorise the top and the bottom first, then cancel what matches.", res,
                      extra={"forms": {"simplified": ans}})
    ident = _identity(e, ex, f)
    if ident:
        nb, ne, formula, ab = ident
        steps.append(Step(f"এটি {nb}। সূত্র: {formula}", f"This is {ne}. Formula: {formula}"))
        if ab:
            steps.append(Step(bn(f"এখানে {ab}"), f"Here {ab}"))
    compact = lambda z: re.sub(r"\s+", "", z)
    typed = compact(raw).replace("^2", "²").replace("^3", "³").replace("*", "")
    changed = show(ex) != show(e) or compact(show(ex)) != typed
    if show(ex) != show(e):
        steps.append(Step(bn(f"গুণ করে ও সদৃশ পদ মিলিয়ে বিস্তার: {show(ex)}"), f"Multiply out and collect like terms: {show(ex)}"))
    elif changed and not rep:
        steps.append(Step(bn(f"সদৃশ পদ মিলিয়ে: {show(ex)}"), f"Collect like terms: {show(ex)}"))
    factored = f != ex and show(f) != show(ex)
    syms = sorted(ex.free_symbols, key=str)
    note_bn = note_en = ""
    if factored:
        steps.append(Step(bn(f"উৎপাদকে বিশ্লেষণ: {show(f)}"), f"Factorised: {show(f)}"))
        steps.append(Step(bn(f"যাচাই: গুণ করলে আবার {show(sp.expand(f))} ✓"), f"Check: multiplying back gives {show(sp.expand(f))} ✓"))
    elif ex.is_polynomial() and sp.Poly(ex, *syms).total_degree() >= 2 and len(sp.Add.make_args(ex)) >= 2:
        real_no = False
        if len(syms) == 1 and sp.degree(ex, syms[0]) == 2:
            a, b, c = sp.Poly(ex, syms[0]).all_coeffs()
            real_no = b ** 2 - 4 * a * c < 0
        if ident and ident[1] == "a sum of two squares" or real_no:
            note_bn, note_en = "বাস্তব সংখ্যায় এটাকে আর উৎপাদকে ভাঙা যায় না", "it can't be factorised over the real numbers"
        else:
            note_bn, note_en = "পূর্ণসংখ্যা সহগে এটাকে আর উৎপাদকে ভাঙা যায় না", "it can't be factorised further with whole-number coefficients"
        steps.append(Step(bn(f"উৎপাদক: {note_bn}।"), f"Factors: {note_en}."))
    # the answer the student most likely wants
    if mode == "factor":
        ans_en = show(f) if factored else f"{show(ex)} ({note_en or 'no further factors'})"
        ans_bn = show(f) if factored else f"{show(ex)} ({note_bn or 'আর উৎপাদক নেই'})"
    elif mode == "expand":
        ans_en = ans_bn = show(ex)
    elif factored and show(f) != show(e):
        ans_en = ans_bn = f"{show(ex)} = {show(f)}"
    elif note_en and not (isinstance(e, sp.Pow) or isinstance(e, sp.Mul) and show(ex) != show(e)):
        ans_en, ans_bn = f"{show(ex)} ({note_en})", f"{show(ex)} ({note_bn})"
    elif changed or len(sp.Add.make_args(ex)) == 1:
        ans_en = ans_bn = show(ex)
    else:
        ans_en, ans_bn = f"{show(ex)} (already in simplest form)", f"{show(ex)} (এটাই সরলতম রূপ)"
    steps.append(Step(bn(f"উত্তর: {ans_bn}"), f"Answer: {ans_en}"))
    if len(syms) == 1 and ex.is_polynomial() and sp.degree(ex, syms[0]) >= 1:
        steps.append(Step(bn(f"সমীকরণ হিসেবে সমাধান চাইলে লেখো: {raw} = 0"), f"To solve it as an equation, type: {raw} = 0"))
    hint = ("আগে সদৃশ পদ মেলাও, তারপর দেখো কোনো সূত্রের (যেমন (a ± b)², a² − b²) আকারে আছে কি না।",
            "Collect like terms first, then see whether it fits a formula such as (a ± b)² or a² − b².")
    return Result("expression", ans_en, bn(ans_bn), steps, hint[0], hint[1], ex,
                  extra={"forms": {"expanded": show(ex), "factored": show(f)}})


register(Solver("expression", 3, "বীজগাণিতিক রাশি (সরল, বিস্তার, উৎপাদক)", "Algebraic expression (simplify, expand, factorise)",
                {"expression": "the expression as typed", "mode": "auto|simplify|expand|factor"}, _rec_expression, _solve_expression,
                ["x*x + y*y", "x^2 - 5x + 6", "(a+b)^3", "2x + 3y - x"]))


# ---------------------------------------------------------------- one equation in another letter

def _rec_equation_letter(text: str):
    t = tolerant(text).lower()
    eqs = re.findall(r"[0-9a-z+\-*/^(). ]+=[0-9a-z+\-*/^(). ]+", t)
    if len(eqs) != 1:
        return None
    sides = [_strip_frame(side) for side in eqs[0].split("=")]
    if len(sides) != 2 or not all(_pure_math(side) for side in sides):
        return None
    left, right = sides
    eq = f"{left} = {right}"
    if not left.strip() or not right.strip():
        return None
    try:
        L, R = parse(left), parse(right)
    except Exception:
        return None
    syms = (L - R).free_symbols
    if len(syms) != 1:
        return None
    if re.search(r"sqrt|sin|cos|tan|cot|sec|log", eq):
        return None
    return {"equation": eq, "var": str(next(iter(syms)))}


def _swap(s: str, v: str) -> str:
    return re.sub(r"(?<![a-zA-Z])x(?![a-zA-Z])", v, s)


def _solve_equation_letter(p: dict) -> Result:
    from .algebra import _solve_equation
    v = p["var"]
    eq = p["equation"]
    if v != "x":
        eq = re.sub(rf"(?<![a-z]){v}(?![a-z])", "x", eq)
    r = _solve_equation({"equation": eq})
    if v == "x":
        return r
    steps = [Step(_swap(s.bn, v), _swap(s.en, v)) for s in r.steps]
    return Result(r.type_id, _swap(r.answer_en, v), _swap(r.answer_bn, v), steps, _swap(r.hint_bn, v), _swap(r.hint_en, v), r.value)


register(Solver("equation_letter", 5, "এক চলকবিশিষ্ট সমীকরণ", "Equations in one variable",
                {"equation": "one equation in one letter", "var": "that letter"}, _rec_equation_letter, _solve_equation_letter,
                ["2y + 3 = 11", "3a - 4 = 8"]))
