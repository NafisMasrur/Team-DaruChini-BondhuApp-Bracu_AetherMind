"""Math gap batch 2 (2026-12-17): word-problem formers (Ch5/Ch12),
clock hands, inverse mensuration (Ch16), characteristic+mantissa (Ch4),
fuller proof guides (Ch6/8/11/13/14), Ch7 triangle construction variants.

Custom-type solvers: parameters come from the question as typed (changed
numbers, Bangla / English / Banglish wording), never from a fitted book
question. Recognizers are narrow so existing solvers keep their routes;
impossible data gets an honest decline instead of a wrong number.
"""
import math
import re
from decimal import Decimal, getcontext

import sympy as sp

from .base import Result, Solver, Step, bn, register, show

getcontext().prec = 30


def _t(text):
    return str(text).translate(str.maketrans("০১২৩৪৫৬৭৮৯−", "0123456789-")).lower()


def _fmt(v):
    v = sp.nsimplify(v)
    if v.is_Integer:
        return str(v)
    if v.is_Rational:
        return f"{v} ≈ {float(v):.2f}".rstrip("0").rstrip(".") if v.q != 1 else str(v)
    s = show(v)
    try:
        d = float(v)
    except (TypeError, ValueError):
        return s
    return f"{s} ≈ {d:.2f}" if s != f"{d:g}" else f"{d:g}"


def _res(tid, ans_en, ans_bn, steps, hint_bn, hint_en, value=None):
    return Result(tid, ans_en, bn(ans_bn), [Step(bn(b), e) for b, e in steps],
                  hint_bn, hint_en, value)


def _decline(tid, en, bnx, steps, hint_bn, hint_en):
    return _res(tid, en, bnx, steps, hint_bn, hint_en)


def _num_after(t, pat):
    m = re.search(r"(?:" + pat + r")\D{0,45}?(-?\d+(?:\.\d+)?)", t)
    return float(m.group(1)) if m and m.group(1) else None


def _num_before(t, pat):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:মিটার|সে\.?মি\.?|cm|m|একক)?\s*(?:" + pat + r")", t)
    return float(m.group(1)) if m else None


def _labelled(t, pat):
    v = _num_after(t, pat)
    return v if v is not None else _num_before(t, pat)


def _quad_roots(a, b, c):
    """Real roots of a x^2 + b x + c = 0 as sympy values, or None."""
    a, b, c = sp.nsimplify(a), sp.nsimplify(b), sp.nsimplify(c)
    disc = sp.simplify(b ** 2 - 4 * a * c)
    if disc < 0:
        return None
    r = sp.sqrt(disc)
    return [sp.simplify((-b + r) / (2 * a)), sp.simplify((-b - r) / (2 * a))]


# ================================================================ 1. Ch5 quadratic word problems

_RECT = r"আয়তক্ষেত্র|আয়তাকার|rectangle|rectangular|ayotokhetro"
_AREA = r"ক্ষেত্রফল|area|khetrofol"
_PERIM = r"পরিসীমা|perimeter|porisima"
_PROD = r"গুণফল|product|gunfol"
_SUM = r"যোগফল|সমষ্টি|sum|jogfol|somosti"


def _rec_word_quadratic(text):
    t = _t(text)
    if re.search(r"বয়স|age|boyosh|অঙ্ক|digit|ongko|ট্রেন|train|নৌকা|boat|স্পর্শক|tangent|আঁকো|construct|draw\b|প্রমাণ|prove", t):
        return None
    # consecutive integers / odd / even, product or sum of squares
    if re.search(r"ক্রমিক|consecutive|kromik|পরপর", t):
        prod = _labelled(t, _PROD)
        sq = _labelled(t, r"বর্গের (?:যোগফল|সমষ্টি)|sum of (?:the )?squares|borger jogfol")
        count = 3 if re.search(r"তিনটি|তিন|three|3\s*(?:টি|ti)", t) else 2
        step = 2 if re.search(r"বিজোড়|জোড়|odd|even|bijor|jor", t) else 1
        if prod is not None and count == 2:
            return dict(kind="consecutive_product", prod=prod, step=step)
        if sq is not None:
            return dict(kind="consecutive_squares", total=sq, step=step, count=count)
        return None
    # rectangle: length differs from / is a multiple of width, area or perimeter+area
    if re.search(_RECT, t):
        area = _labelled(t, _AREA)
        perim = _labelled(t, _PERIM)
        diff = None
        m = (re.search(r"(?:দৈর্ঘ্য|length|doirgho)\D{0,40}?(\d+(?:\.\d+)?)\s*(?:মিটার|সে\.?মি\.?|cm|m)?\s*(?:বেশি|কম|more|less|beshi|kom)", t)
             or re.search(r"(\d+(?:\.\d+)?)\s*(?:মিটার|সে\.?মি\.?|cm|m)?\s*(?:বেশি|কম|more|less|beshi|kom)\D{0,25}?(?:দৈর্ঘ্য|length|doirgho)", t)
             or re.search(r"length is (\d+(?:\.\d+)?)\s*(?:cm|m)?\s*(more|less) than", t))
        if m:
            diff = float(m.group(1))
            if re.search(r"কম|less|kom", m.group(0)):
                diff = -diff
        times = None
        m = re.search(r"(?:দৈর্ঘ্য|length|doirgho)\D{0,30}?(\d+(?:\.\d+)?)\s*(?:গুণ|times|gun)", t)
        if m:
            times = float(m.group(1))
        if area is not None and diff is not None:
            return dict(kind="rect_diff_area", diff=diff, area=area)
        if area is not None and times is not None:
            return dict(kind="rect_times_area", times=times, area=area)
        if area is not None and perim is not None:
            return dict(kind="rect_perim_area", perim=perim, area=area)
        return None
    # two numbers: sum + product, or difference + product
    if re.search(r"সংখ্যা|number|songkha|sankhya", t):
        prod = _labelled(t, _PROD)
        if prod is None:
            return None
        total = _labelled(t, _SUM)
        if total is not None:
            return dict(kind="numbers_sum_product", total=total, prod=prod)
        m = (re.search(r"(?:চেয়ে|cheye|than)\s*(\d+(?:\.\d+)?)\s*(?:বেশি|কম|more|less|beshi|kom)", t)
             or re.search(r"(\d+(?:\.\d+)?)\s*(?:বেশি|কম|more|less|beshi|kom)", t)
             or re.search(r"(?:পার্থক্য|অন্তর|difference|parthokko|ontor|differ by|differs by)\D{0,20}?(\d+(?:\.\d+)?)", t))
        if m:
            return dict(kind="numbers_diff_product", diff=abs(float(m.group(1))), prod=prod)
    return None


def _solve_word_quadratic(p):
    kind = p["kind"]
    hint = ("ছোট রাশিটাকে x ধরো, শর্তটা দ্বিঘাত সমীকরণে লেখো, তারপর উৎপাদকে বিশ্লেষণ/সূত্র।",
            "Call the smaller quantity x, turn the condition into a quadratic, then factorise or use the formula.")
    if kind == "consecutive_product":
        s, prod = p["step"], sp.nsimplify(p["prod"])
        roots = _quad_roots(1, s, -prod)
        if roots is None:
            return _decline("word_quadratic", "No such (real) consecutive numbers.",
                            "এমন (বাস্তব) ক্রমিক সংখ্যা নেই।",
                            [(f"x(x + {s}) = {_fmt(prod)} ধরলে বিবেচক ঋণাত্মক হয়।",
                              f"x(x + {s}) = {_fmt(prod)} has a negative discriminant.")], *hint)
        pairs = [(r, r + s) for r in roots]
        # prefer the positive pair when the wording implies natural numbers
        pos = [q for q in pairs if q[0] > 0]
        shown = pos if pos else pairs
        ans = " or ".join(f"{_fmt(a)} and {_fmt(b)}" for a, b in shown)
        steps = [(f"ধরি সংখ্যা দুটি x ও x + {s}। শর্ত: x(x + {s}) = {_fmt(prod)}, অর্থাৎ x² + {s}x − {_fmt(prod)} = 0।",
                  f"Let the numbers be x and x + {s}. Then x(x + {s}) = {_fmt(prod)}, i.e. x² + {s}x − {_fmt(prod)} = 0."),
                 (f"সমাধান করে x = {', '.join(_fmt(r) for r in roots)}। যাচাই: গুণফল {_fmt(prod)}।",
                  f"Solving, x = {', '.join(_fmt(r) for r in roots)}. Check: the product is {_fmt(prod)}.")]
        return _res("word_quadratic", ans, ans.replace("and", "ও").replace("or", "অথবা"),
                    steps, *hint, [(float(a), float(b)) for a, b in shown])
    if kind == "consecutive_squares":
        s, total, count = p["step"], sp.nsimplify(p["total"]), p["count"]
        if count == 3:
            # x^2+(x+s)^2+(x+2s)^2 = total
            roots = _quad_roots(3, 6 * s, 5 * s * s - total)
            form = f"x² + (x + {s})² + (x + {2*s})² = {_fmt(total)}"
        else:
            roots = _quad_roots(2, 2 * s, s * s - total)
            form = f"x² + (x + {s})² = {_fmt(total)}"
        if roots is None:
            return _decline("word_quadratic", "No such (real) consecutive numbers.",
                            "এমন (বাস্তব) ক্রমিক সংখ্যা নেই।",
                            [(f"{form} — বিবেচক ঋণাত্মক।", f"{form} has a negative discriminant.")], *hint)
        groups = [tuple(r + i * s for i in range(count)) for r in roots]
        pos = [g for g in groups if g[0] > 0]
        shown = pos if pos else groups
        ans = " or ".join(", ".join(_fmt(v) for v in g) for g in shown)
        steps = [(f"ধরি প্রথম সংখ্যা x, পরেরগুলো {s} করে বেড়ে যায়। শর্ত: {form}।",
                  f"Let the first number be x, increasing by {s}. Condition: {form}."),
                 (f"সমাধান করে সংখ্যাগুলো {ans}। যাচাই: বর্গের যোগফল {_fmt(total)}।",
                  f"Solving gives {ans}. Check: squares sum to {_fmt(total)}.")]
        return _res("word_quadratic", ans, ans.replace("or", "অথবা"), steps, *hint,
                    [tuple(float(v) for v in g) for g in shown])
    if kind in ("numbers_sum_product", "numbers_diff_product"):
        prod = sp.nsimplify(p["prod"])
        if kind == "numbers_sum_product":
            total = sp.nsimplify(p["total"])
            roots = _quad_roots(1, -total, prod)
            setup = (f"ধরি একটি সংখ্যা x, অপরটি {_fmt(total)} − x। শর্ত: x({_fmt(total)} − x) = {_fmt(prod)}।",
                     f"Let one number be x, the other {_fmt(total)} − x. Then x({_fmt(total)} − x) = {_fmt(prod)}.")
            if roots is None:
                return _decline("word_quadratic", "No such (real) numbers: (sum)² < 4 × product.",
                                "এমন (বাস্তব) সংখ্যা নেই: (যোগফল)² < 4 × গুণফল।",
                                [setup, (f"বিবেচক {_fmt(total)}² − 4×{_fmt(prod)} < 0।",
                                          f"Discriminant {_fmt(total)}² − 4×{_fmt(prod)} < 0.")], *hint)
            a, b = roots
        else:
            diff = sp.nsimplify(p["diff"])
            roots = _quad_roots(1, diff, -prod)
            setup = (f"ধরি ছোট সংখ্যা x, বড়টি x + {_fmt(diff)}। শর্ত: x(x + {_fmt(diff)}) = {_fmt(prod)}।",
                     f"Let the smaller number be x, the larger x + {_fmt(diff)}. Then x(x + {_fmt(diff)}) = {_fmt(prod)}.")
            if roots is None:
                return _decline("word_quadratic", "No such (real) numbers.",
                                "এমন (বাস্তব) সংখ্যা নেই।", [setup], *hint)
            cand = [(r, r + diff) for r in roots]
            pos = [c for c in cand if c[0] > 0]
            a, b = (pos or cand)[0]
        ans = f"{_fmt(a)} and {_fmt(b)}"
        steps = [setup,
                 (f"সমাধান করে সংখ্যা দুটি {ans}। যাচাই করে দেখো শর্ত মিলেছে।",
                  f"Solving, the numbers are {ans}. Check both conditions.")]
        return _res("word_quadratic", ans, ans.replace("and", "ও"), steps, *hint,
                    (float(a), float(b)))
    # rectangle kinds
    if kind == "rect_diff_area":
        diff, area = sp.nsimplify(p["diff"]), sp.nsimplify(p["area"])
        roots = _quad_roots(1, diff, -area)  # width x, length x+diff
        setup = (f"ধরি প্রস্থ x, তাহলে দৈর্ঘ্য x + {_fmt(diff)}। ক্ষেত্রফল: x(x + {_fmt(diff)}) = {_fmt(area)}।",
                 f"Let the width be x, so the length is x + {_fmt(diff)}. Area: x(x + {_fmt(diff)}) = {_fmt(area)}.")
    elif kind == "rect_times_area":
        k, area = sp.nsimplify(p["times"]), sp.nsimplify(p["area"])
        roots = _quad_roots(k, 0, -area)
        setup = (f"ধরি প্রস্থ x, দৈর্ঘ্য {_fmt(k)}x। ক্ষেত্রফল: {_fmt(k)}x² = {_fmt(area)}।",
                 f"Let the width be x, length {_fmt(k)}x. Area: {_fmt(k)}x² = {_fmt(area)}.")
    else:  # rect_perim_area: sides are roots of t^2 - (perim/2)t + area
        perim, area = sp.nsimplify(p["perim"]), sp.nsimplify(p["area"])
        roots = _quad_roots(1, -perim / 2, area)
        setup = (f"দৈর্ঘ্য + প্রস্থ = পরিসীমা/2 = {_fmt(perim/2)}, দৈর্ঘ্য × প্রস্থ = {_fmt(area)}। বাহু দুটি t² − {_fmt(perim/2)}t + {_fmt(area)} = 0 এর মূল।",
                 f"Length + width = perimeter/2 = {_fmt(perim/2)}, length × width = {_fmt(area)}. The sides are roots of t² − {_fmt(perim/2)}t + {_fmt(area)} = 0.")
        if roots is None or any(r <= 0 for r in roots):
            return _decline("word_quadratic",
                            "No such rectangle: (perimeter/2)² < 4 × area.",
                            "এমন আয়তক্ষেত্র নেই: (পরিসীমা/2)² < 4 × ক্ষেত্রফল।",
                            [setup], *hint)
        length, width = max(roots), min(roots)
        ans = f"length {_fmt(length)}, width {_fmt(width)} (unit)"
        steps = [setup,
                 (f"সমাধান করে দৈর্ঘ্য {_fmt(length)} ও প্রস্থ {_fmt(width)}। যাচাই: পরিসীমা {_fmt(perim)}, ক্ষেত্রফল {_fmt(area)}।",
                  f"Solving: length {_fmt(length)}, width {_fmt(width)}. Check: perimeter {_fmt(perim)}, area {_fmt(area)}.")]
        return _res("word_quadratic", ans,
                    f"দৈর্ঘ্য {_fmt(length)}, প্রস্থ {_fmt(width)} (একক)", steps, *hint,
                    (float(length), float(width)))
    if roots is None:
        return _decline("word_quadratic", "No such rectangle (negative discriminant).",
                        "এমন আয়তক্ষেত্র নেই (বিবেচক ঋণাত্মক)।", [setup], *hint)
    width = next((r for r in roots if r > 0), None)
    if width is None:
        return _decline("word_quadratic", "No rectangle with positive sides fits.",
                        "ধনাত্মক বাহুর কোনো আয়তক্ষেত্র মেলে না।", [setup], *hint)
    length = width + sp.nsimplify(p["diff"]) if kind == "rect_diff_area" else sp.nsimplify(p["times"]) * width
    if length <= 0:
        return _decline("word_quadratic", "No rectangle with positive sides fits.",
                        "ধনাত্মক বাহুর কোনো আয়তক্ষেত্র মেলে না।", [setup], *hint)
    ans = f"length {_fmt(length)}, width {_fmt(width)} (unit)"
    steps = [setup,
             (f"ঋণাত্মক মূল বাদ দিয়ে প্রস্থ {_fmt(width)}, দৈর্ঘ্য {_fmt(length)}। যাচাই: ক্ষেত্রফল {_fmt(length*width)}।",
              f"Rejecting the negative root: width {_fmt(width)}, length {_fmt(length)}. Check: area {_fmt(length*width)}.")]
    return _res("word_quadratic", ans, f"দৈর্ঘ্য {_fmt(length)}, প্রস্থ {_fmt(width)} (একক)",
                steps, *hint, (float(length), float(width)))


register(Solver("word_quadratic", 5, "দ্বিঘাত সমীকরণের কথার সমস্যা",
                "Quadratic word problems (numbers, consecutive, rectangle)",
                {"kind": "consecutive_product|consecutive_squares|numbers_sum_product|numbers_diff_product|rect_diff_area|rect_times_area|rect_perim_area",
                 "prod": "product", "total": "sum", "diff": "difference", "area": "rectangle area", "perim": "rectangle perimeter"},
                _rec_word_quadratic, _solve_word_quadratic,
                ["দুটি ক্রমিক বিজোড় সংখ্যার গুণফল 143 হলে সংখ্যা দুটি কত?",
                 "A rectangle's length is 4 m more than its width and its area is 96 m². Find the sides."]))


# ================================================================ 2. Ch12 digit + fraction formers

def _rec_digit_fraction(text):
    t = _t(text)
    # fraction problems
    if re.search(r"ভগ্নাংশ|fraction|vognangsho|লব|numerator|lob\b", t):
        ratio = re.search(r"(\d+)\s*/\s*(\d+)", t)
        if not ratio:
            return None
        a, b = int(ratio.group(1)), int(ratio.group(2))
        add = re.search(r"(?:উভয়ের সঙ্গে|উভয়ের সাথে|both|ubhoyer sathe|each)\D{0,25}?(\d+(?:\.\d+)?)\s*(?:যোগ|add|jog)", t) \
            or re.search(r"(\d+(?:\.\d+)?)\s*(?:যোগ করলে|যোগ করা হলে|is added|added|jog korle)", t)
        if not add:
            add = re.search(r"add(?:ing)?\s+(\d+(?:\.\d+)?)\s+to (?:both|each)", t)
        total = _labelled(t, r"লব ও হরের (?:যোগফল|সমষ্টি)|sum of (?:the )?numerator and denominator|numerator and denominator sum to|lob o horer jogfol")
        diff = _labelled(t, r"লব ও হরের (?:অন্তর|পার্থক্য)|difference (?:of|between) (?:the )?numerator and denominator|lob o horer ontor")
        if add and (total is not None or diff is not None):
            return dict(kind="fraction_add", a=a, b=b, add=float(add.group(1)),
                        total=total, diff=diff)
        m = re.search(r"(?:হর|denominator|hor)\D{0,35}?(\d+(?:\.\d+)?)\s*(?:বেশি|কম|more|less|beshi|kom)", t)
        if m:
            d = float(m.group(1))
            if re.search(r"কম|less|kom", m.group(0)):
                d = -d
            return dict(kind="fraction_diff_value", a=a, b=b, diff=d)
        m = re.search(r"(?:লব|numerator|lob)\D{0,35}?(\d+(?:\.\d+)?)\s*(?:বেশি|কম|more|less|beshi|kom)", t)
        if m:
            d = float(m.group(1))
            if re.search(r"কম|less|kom", m.group(0)):
                d = -d
            return dict(kind="fraction_diff_value", a=a, b=b, diff=-d)
        return None
    # two-digit problems beyond word_digits (sum + digit difference / reversed total)
    if re.search(r"অঙ্ক|digit|ongko|দুই অঙ্ক|two-digit|dui ongko", t):
        if re.search(r"স্থান বিনিময়|interchang|revers|উল্টে|বিপরীত", t) and \
                re.search(r"বৃদ্ধি|কমে|increase|decrease|বেশি হয়|কম হয়", t):
            return None  # classic form belongs to word_digits
        dsum = _labelled(t, r"অঙ্কদ্বয়ের যোগফল|অঙ্ক দুইটির যোগফল|অঙ্কগুলোর যোগফল|sum of (?:the )?(?:two )?digits|ongkodoyer jogfol")
        ddiff = _labelled(t, r"অঙ্কদ্বয়ের অন্তর|অঙ্ক দুইটির অন্তর|অঙ্কের পার্থক্য|difference (?:of|between) (?:the )?(?:two )?digits|ongkodoyer ontor|ও অন্তর|এবং অন্তর|and (?:the )?difference")
        # 'If 27 is added to it, the digits are reversed': 9 × (units − tens) = 27
        shift = re.search(r"(\d+)\s*(?:is |be )?(added|subtracted|যোগ করলে|যোগ করা হলে|বিয়োগ করলে|বিয়োগ করা হলে)", t)
        if dsum is not None and ddiff is None and shift and re.search(r"revers|interchang|উল্টে|বিপরীত|স্থান বিনিময়", t):
            k = float(shift.group(1))
            if k % 9 == 0:
                up = shift.group(2) in ("added", "যোগ করলে", "যোগ করা হলে")
                return dict(kind="digit_sum_diff", dsum=dsum, ddiff=k / 9, tens_big=not up, units_big=up)
        if dsum is not None and ddiff is not None:
            tens_big = bool(re.search(r"দশকের অঙ্ক (?:বড়|বেশি)|tens digit is (?:greater|larger|more)|dosoker ongko boro", t))
            units_big = bool(re.search(r"এককের অঙ্ক (?:বড়|বেশি)|units digit is (?:greater|larger|more)|eker ongko boro", t))
            return dict(kind="digit_sum_diff", dsum=dsum, ddiff=ddiff,
                        tens_big=tens_big, units_big=units_big)
        rev_total = _labelled(t, r"(?:সংখ্যাটি|সংখ্যা) ও (?:বিপরীত|উল্টানো) সংখ্যার যোগফল|sum of the number and (?:its )?revers|number and its reverse")
        if rev_total is not None:
            return dict(kind="digit_reverse_total", total=rev_total, dsum=dsum)
    return None


def _solve_digit_fraction(p):
    kind = p["kind"]
    if kind == "digit_sum_diff":
        S, D = int(p["dsum"]), int(p["ddiff"])
        hint = ("দশকের অঙ্ক x, এককের y ধরো: x + y আর |x − y| দুটো সমীকরণ।",
                "Let tens be x, units y: use x + y and |x − y|.")
        if (S + D) % 2 or S < D or S > 18:
            return _decline("word_digit_fraction", "No such two-digit number.",
                            "এমন দুই অঙ্কের সংখ্যা নেই।",
                            [(f"x + y = {S} ও |x − y| = {D} থেকে অঙ্ক পূর্ণসংখ্যা আসে না।",
                              f"x + y = {S} and |x − y| = {D} give no whole digits.")], *hint)
        big, small = (S + D) // 2, (S - D) // 2
        cands = []
        if p["tens_big"] or not p["units_big"]:
            if big >= 1:
                cands.append(10 * big + small)
        if p["units_big"] or not p["tens_big"]:
            if small >= 1 and 10 * small + big not in cands:
                cands.append(10 * small + big)
        cands = [c for c in cands if 10 <= c <= 99]
        if not cands:
            return _decline("word_digit_fraction", "No such two-digit number.",
                            "এমন দুই অঙ্কের সংখ্যা নেই।",
                            [(f"অঙ্ক দুটি {big} ও {small}, কিন্তু দশকের অঙ্ক 0 হতে পারে না।",
                              f"Digits are {big} and {small}, but the tens digit cannot be 0.")], *hint)
        ans = " or ".join(str(c) for c in cands)
        steps = [(f"ধরি দশকের অঙ্ক x, এককের y। x + y = {S}, |x − y| = {D}।",
                  f"Let tens be x, units y. x + y = {S}, |x − y| = {D}."),
                 (f"সমাধান করে অঙ্ক দুটি {big} ও {small}; সংখ্যাটি {ans}।",
                  f"Solving, the digits are {big} and {small}; the number is {ans}.")]
        return _res("word_digit_fraction", ans, ans.replace("or", "অথবা"), steps, *hint, cands)
    if kind == "digit_reverse_total":
        T = int(p["total"])
        hint = ("সংখ্যা 10x + y, বিপরীত 10y + x; যোগফল 11(x + y)।",
                "Number 10x + y, reversed 10y + x; their sum is 11(x + y).")
        if T % 11:
            return _decline("word_digit_fraction",
                            "No such number: number + reversed is always a multiple of 11.",
                            "এমন সংখ্যা নেই: সংখ্যা + বিপরীত সংখ্যা সবসময় 11 এর গুণিতক।",
                            [(f"(10x + y) + (10y + x) = 11(x + y), কিন্তু {T} 11 দিয়ে বিভাজ্য নয়।",
                              f"(10x + y) + (10y + x) = 11(x + y), but {T} is not divisible by 11.")], *hint)
        dsum = T // 11
        if p.get("dsum") is not None and int(p["dsum"]) != dsum:
            return _decline("word_digit_fraction", "The two conditions disagree.",
                            "শর্ত দুটি মেলে না।",
                            [(f"যোগফল থেকে অঙ্কের যোগফল {dsum}, দেওয়া আছে {int(p['dsum'])}।",
                              f"The total forces digit sum {dsum}, but {int(p['dsum'])} was given.")], *hint)
        cands = [10 * x + (dsum - x) for x in range(1, 10) if 0 <= dsum - x <= 9]
        if not cands:
            return _decline("word_digit_fraction", "No such two-digit number.",
                            "এমন দুই অঙ্কের সংখ্যা নেই।",
                            [(f"অঙ্কের যোগফল {dsum} হতে পারে না।",
                              f"A digit sum of {dsum} is impossible here.")], *hint)
        ans = ", ".join(str(c) for c in cands)
        steps = [(f"ধরি সংখ্যাটি 10x + y, বিপরীতটি 10y + x। যোগফল 11(x + y) = {T}, তাই x + y = {dsum}।",
                  f"Let the number be 10x + y, reversed 10y + x. Sum 11(x + y) = {T}, so x + y = {dsum}."),
                 (f"শুধু এই শর্তে সম্ভাব্য সংখ্যা: {ans}। আরেকটি শর্ত (যেমন অঙ্কের অন্তর) দিলে একটি নির্দিষ্ট সংখ্যা পাওয়া যাবে।",
                  f"With only this condition the possibilities are: {ans}. One more condition (e.g. digit difference) would pin it down.")]
        return _res("word_digit_fraction", ans, ans, steps, *hint, cands)
    # fraction kinds
    a, b = sp.nsimplify(p["a"]), sp.nsimplify(p["b"])
    hint = ("লব x, হর y ধরো; দুটি শর্ত থেকে দুটি সমীকরণ।",
            "Let numerator be x, denominator y; two conditions, two equations.")
    x, y = sp.symbols("x y")
    if kind == "fraction_add":
        k = sp.nsimplify(p["add"])
        eqs = [sp.Eq(b * (x + k), a * (y + k))]
        if p.get("total") is not None:
            eqs.append(sp.Eq(x + y, sp.nsimplify(p["total"])))
            cond = (f"x + y = {_fmt(p['total'])} এবং (x + {_fmt(k)})/(y + {_fmt(k)}) = {a}/{b}।",
                    f"x + y = {_fmt(p['total'])} and (x + {_fmt(k)})/(y + {_fmt(k)}) = {a}/{b}.")
        else:
            eqs.append(sp.Eq(sp.Abs(x - y), sp.nsimplify(p["diff"])))
            cond = (f"|x − y| = {_fmt(p['diff'])} এবং (x + {_fmt(k)})/(y + {_fmt(k)}) = {a}/{b}।",
                    f"|x − y| = {_fmt(p['diff'])} and (x + {_fmt(k)})/(y + {_fmt(k)}) = {a}/{b}.")
        sols = []
        for s in sp.solve(eqs, (x, y), dict=True):
            if s[y] != 0 and s[x].is_integer and s[y].is_integer and s[y] + k != 0:
                sols.append((sp.simplify(s[x]), sp.simplify(s[y])))
        # prefer positive numerator/denominator
        pos = [s for s in sols if s[0] > 0 and s[1] > 0]
        sols = pos or sols
    else:  # fraction_diff_value: y = x + diff, x/y = a/b
        d = sp.nsimplify(p["diff"])
        cond = (f"হর y = x + {_fmt(d)} এবং x/y = {a}/{b}।",
                f"Denominator y = x + {_fmt(d)} and x/y = {a}/{b}.")
        sols = [(sp.simplify(s[x]), sp.simplify(s[y]))
                for s in sp.solve([sp.Eq(y, x + d), sp.Eq(b * x, a * y)], (x, y), dict=True)
                if s[y] != 0]
    if not sols:
        return _decline("word_digit_fraction", "No such fraction fits both conditions.",
                        "দুটি শর্ত মেলে এমন ভগ্নাংশ নেই।",
                        [("ধরি লব x, হর y।", "Let numerator be x, denominator y."), cond], *hint)
    ans = " or ".join(f"{sp.nsimplify(u)}/{sp.nsimplify(v)}" for u, v in sols)
    steps = [("ধরি লব x, হর y।", "Let numerator be x, denominator y."), cond,
             (f"সমাধান করে ভগ্নাংশটি {ans}। যাচাই করে দেখো।",
              f"Solving, the fraction is {ans}. Check both conditions.")]
    return _res("word_digit_fraction", ans, ans.replace("or", "অথবা"), steps, *hint,
                [(float(u), float(v)) for u, v in sols])


register(Solver("word_digit_fraction", 12, "অঙ্ক ও ভগ্নাংশের সমস্যা (সহসমীকরণ)",
                "Digit and fraction problems (forming simultaneous equations)",
                {"kind": "digit_sum_diff|digit_reverse_total|fraction_add|fraction_diff_value"},
                _rec_digit_fraction, _solve_digit_fraction,
                ["দুই অঙ্কের একটি সংখ্যার অঙ্কদ্বয়ের যোগফল 11 ও অন্তর 3, দশকের অঙ্ক বড় হলে সংখ্যাটি কত?",
                 "A fraction's numerator and denominator sum to 13; adding 2 to both gives 2/3. Find it."]))


# ================================================================ 3. Clock hands

def _rec_clock(text):
    t = _t(text)
    if not re.search(r"ঘড়ি|clock|ghori|কাঁটা|kata|hands of", t):
        return None
    if re.search(r"মিলিত|একত্র|coincide|overlap|mile jabe|ekotre", t) or \
            re.search(r"বিপরীত দিকে|opposite|সমকোণ|right angle|somokon", t):
        m = re.search(r"(\d{1,2})\s*(?:টার পর|টা বেজে|o'clock|after)", t) or \
            re.search(r"after\s+(\d{1,2})", t) or re.search(r"(\d{1,2})\s*টার", t)
        if not m:
            return None
        target = 0 if re.search(r"মিলিত|একত্র|coincide|overlap|mile jabe|ekotre", t) else \
            (180 if re.search(r"বিপরীত দিকে|opposite", t) else 90)
        return dict(kind="hands_event", hour=int(m.group(1)) % 12, target=target)
    m = re.search(r"(\d{1,2})\s*[:.]\s*(\d{2})", t) or \
        re.search(r"(\d{1,2})\s*টা\s*(?:বেজে)?\s*(\d{1,2})\s*মিনিট", t) or \
        re.search(r"(\d{1,2})\s*ta\s*(\d{1,2})\s*minute", t)
    if m and re.search(r"কোণ|angle|kon\b|মধ্যবর্তী", t):
        return dict(kind="hands_angle", hour=int(m.group(1)) % 12, minute=int(m.group(2)))
    return None


def _solve_clock(p):
    hint = ("মিনিটের কাঁটা মিনিটে 6°, ঘণ্টার কাঁটা মিনিটে 0.5° ঘোরে।",
            "Minute hand moves 6°/min, hour hand 0.5°/min.")
    if p["kind"] == "hands_angle":
        h, m = p["hour"], p["minute"]
        if m >= 60:
            return _decline("clock_angle", "Minutes must be under 60.",
                            "মিনিট 60 এর কম হতে হবে।",
                            [(f"{m} মিনিট বলে কোনো সময় হয় না।", f"{m} minutes is not a clock time.")], *hint)
        minute_ang = 6 * m
        hour_ang = 30 * h + sp.Rational(m, 2)
        diff = abs(sp.nsimplify(minute_ang - hour_ang)) % 360
        small = min(diff, 360 - diff)
        ans = f"{_fmt(small)}° (reflex {_fmt(360 - small)}°)"
        steps = [(f"মিনিটের কাঁটা: {m} × 6° = {minute_ang}°। ঘণ্টার কাঁটা: {h} × 30° + {m} × 0.5° = {_fmt(hour_ang)}°।",
                  f"Minute hand: {m} × 6° = {minute_ang}°. Hour hand: {h} × 30° + {m} × 0.5° = {_fmt(hour_ang)}°."),
                 (f"পার্থক্য {_fmt(diff)}°, তাই ছোট কোণটি {_fmt(small)}° (বড়টি {_fmt(360-small)}°)।",
                  f"Difference {_fmt(diff)}°, so the smaller angle is {_fmt(small)}° (reflex {_fmt(360-small)}°).")]
        return _res("clock_angle", ans, ans.replace("reflex", "প্রতিবর্তী"), steps, *hint, float(small))
    h, target = p["hour"], p["target"]
    # relative angle (minute - hour) starts at -30h, gains 5.5 deg/min
    sols = []
    for k in range(-2, 4):
        need = target + 360 * k + 30 * h
        tt = sp.Rational(need) / sp.Rational(11, 2)
        if tt > 0:
            sols.append(tt)
    if target == 90:  # right angle also at 270
        for k in range(-2, 4):
            tt = sp.Rational(270 + 360 * k + 30 * h) / sp.Rational(11, 2)
            if tt > 0:
                sols.append(tt)
    tmin = min(sols)
    total_min = h * 60 + tmin
    hh = int(total_min // 60) % 12 or 12
    mm = total_min % 60
    mm_int, sec = int(mm), float((mm - int(mm)) * 60)
    what_en = {0: "coincide", 180: "are opposite", 90: "are at right angles"}[target]
    what_bn = {0: "মিলিত হবে", 180: "বিপরীত দিকে থাকবে", 90: "সমকোণে থাকবে"}[target]
    ans = f"{hh}:{mm_int:02d}:{sec:04.1f} approx (about {_fmt(tmin)} minutes after {h or 12})"
    steps = [(f"{h or 12}টায় ঘণ্টার কাঁটা মিনিটের কাঁটার চেয়ে {30*h}° এগিয়ে। মিনিটের কাঁটা প্রতি মিনিটে 5.5° করে এগিয়ে যায়।",
              f"At {h or 12} o'clock the hour hand is {30*h}° ahead. The minute hand gains 5.5° per minute."),
             (f"কাঁটা দুটি {what_bn} যখন আপেক্ষিক কোণ {target}° — সময় লাগে প্রায় {_fmt(tmin)} মিনিট, অর্থাৎ প্রায় {hh}:{mm_int:02d}:{sec:04.1f}।",
              f"The hands {what_en} when the relative angle is {target}° — after about {_fmt(tmin)} minutes, i.e. about {hh}:{mm_int:02d}:{sec:04.1f}.")]
    return _res("clock_angle", ans, f"প্রায় {hh}:{mm_int:02d}:{sec:04.1f} ({h or 12}টার প্রায় {_fmt(tmin)} মিনিট পর)",
                steps, *hint, float(tmin))


register(Solver("clock_angle", 5, "ঘড়ির কাঁটার কোণ",
                "Clock hands: angle and meeting/opposite/right-angle times",
                {"kind": "hands_angle|hands_event", "hour": "hour", "minute": "minute"},
                _rec_clock, _solve_clock,
                ["ঘড়িতে 4টা 20 মিনিটে কাঁটাদ্বয়ের মধ্যবর্তী কোণ কত?",
                 "At what time after 3 o'clock do the hands of a clock coincide?"]))


# ================================================================ 4. Inverse mensuration (Ch16)

_SHAPES2 = [
    ("equilateral", r"সমবাহু|equilateral|somobahu"),
    ("cuboid", r"আয়তাকার ঘনবস্তু|আয়তাকার ঘনবস্তু|cuboid|ghonobostu"),
    ("rectangle", r"আয়তক্ষেত্র|আয়তাকার|rectangle|rectangular|ayotokhetro"),
    ("square", r"বর্গক্ষেত্র|বর্গাকার|square|borgokhetro"),
    ("circle", r"বৃত্ত|circle|britto"),
    ("sphere", r"গোলক|sphere|golok"),
    ("cylinder", r"বেলন|cylinder|belon"),
    ("cone", r"কোণক|শঙ্কু|cone|konok"),
    ("cube", r"ঘনক|cube|ghonok"),
    ("parallelogram", r"সামান্তরিক|parallelogram|samantorik"),
    ("rhombus", r"রম্বস|rhombus|rombosh"),
    ("trapezium", r"ট্রাপিজিয়াম|ট্র্যাপিজিয়াম|trapezium|trapezoid"),
    ("triangle", r"ত্রিভুজ|triangle|tribhuj"),
]
_QTY = [
    ("surface", r"সমগ্রতলের ক্ষেত্রফল|পৃষ্ঠতলের ক্ষেত্রফল|বক্রতলের ক্ষেত্রফল|total surface area|surface area|curved surface|somogrotal|bakrotal"),
    ("circumference", r"পরিধি|circumference|poridhi"),
    ("perimeter", r"পরিসীমা|perimeter|porisima"),
    ("volume", r"আয়তন|volume|ayoton"),
    ("area", r"ক্ষেত্রফল|area|khetrofol"),
]
_DIM = [
    ("radius", r"ব্যাসার্ধ|radius|bashardho"),
    ("diameter", r"ব্যাস|diameter|bash"),
    ("height", r"উচ্চতা|height|uchchota"),
    ("length", r"দৈর্ঘ্য|length|doirgho"),
    ("width", r"প্রস্থ|width|breadth|prostho"),
    ("base", r"ভূমি|base|vumi"),
    ("diagonal", r"কর্ণ|diagonal|korno"),
    ("side", r"বাহু|side|bahu"),
]


def _dim_value(t, name):
    pat = dict(_DIM)[name]
    if name == "diameter":  # ব্যাসার্ধ contains ব্যাস; hide radius mentions
        t = re.sub(r"ব্যাসার্ধ|bashardho", "RADIUS", t)
    return _labelled(t, pat)


def _rec_mensuration_inverse(text):
    t = _t(text)
    if re.search(r"আঁকো|অঙ্কন|construct|draw\b|প্রমাণ|prove|ছায়াকৃত|shaded|চিত্র|figure", t):
        return None
    shape = next((s for s, pat in _SHAPES2 if re.search(pat, t)), None)
    if shape is None:
        return None
    if shape == "square" and re.search(r"সমবাহু|equilateral", t):
        shape = "equilateral"
    # given quantity with a value (area/perimeter/circumference/volume/surface)
    qty = qty_val = None
    for q, pat in _QTY:
        v = _labelled(t, pat)
        if v is not None:
            qty, qty_val = q, v
            break
    # diagonal given (square/rectangle/rhombus inverse)
    diag_val = _dim_value(t, "diagonal")
    # asked dimension: "find X", "X কত/নির্ণয়", "X বের করো"
    target = None
    for name, pat in _DIM:
        if re.search(r"(?:find|determine|calculate|what is)\s+(?:the\s+|its\s+)?(?:" + pat + r")", t) or \
                re.search(r"(?:" + pat + r")\s*(?:কত|নির্ণয়|বের করো|koto)", t) or \
                re.search(r"(?:" + pat + r")\D{0,12}?(?:কত|নির্ণয় করো)", t):
            # a dimension that also carries the given value is not the target
            if _dim_value(t, name) is not None and not re.search(
                    r"(?:find|determine|calculate)\s+(?:the\s+|its\s+)?(?:" + pat + r")|(?:" + pat + r")\s*(?:কত|koto)", t):
                continue
            target = name
            break
    if target is None:
        return None
    dims = {}
    for name, _ in _DIM:
        v = _dim_value(t, name)
        if v is not None:
            dims[name] = v
    if qty is None:
        if diag_val is not None and target in ("side", "area") and shape in ("square", "rhombus"):
            qty, qty_val = "diagonal", diag_val
            dims.pop("diagonal", None)
        else:
            return None
    if qty_val is None or qty_val <= 0:
        return None
    return dict(shape=shape, qty=qty, qty_val=qty_val, target=target, dims=dims)


def _solve_mensuration_inverse(p):
    shape, qty, target = p["shape"], p["qty"], p["target"]
    Q = sp.nsimplify(p["qty_val"])
    d = {k: sp.nsimplify(v) for k, v in p["dims"].items()}
    pi = sp.pi
    hint = ("সূত্রটা লেখো, তারপর অজানা রাশিটাকে এক পাশে নিয়ে এসো (বিপরীত প্রক্রিয়া)।",
            "Write the formula, then rearrange to isolate the unknown (inverse operation).")
    # (shape, qty, target) -> (formula_bn, formula_en, value or None if needs a dim)
    def need(*names):
        return all(n in d for n in names)
    table = {}
    if shape == "square":
        table = {("area", "side"): ("a² = ক্ষেত্রফল → a = √ক্ষেত্রফল", "a² = area → a = √area", sp.sqrt(Q)),
                 ("perimeter", "side"): ("4a = পরিসীমা → a = পরিসীমা/4", "4a = perimeter → a = perimeter/4", Q / 4),
                 ("perimeter", "diagonal"): ("a = পরিসীমা/4, কর্ণ = a√2", "a = perimeter/4, diagonal = a√2", Q / 4 * sp.sqrt(2)),
                 ("area", "diagonal"): ("a = √ক্ষেত্রফল, কর্ণ = a√2", "a = √area, diagonal = a√2", sp.sqrt(2 * Q)),
                 ("diagonal", "side"): ("কর্ণ = a√2 → a = কর্ণ/√2", "diagonal = a√2 → a = diagonal/√2", Q / sp.sqrt(2))}
    elif shape == "equilateral":
        table = {("area", "side"): ("(√3/4)a² = ক্ষেত্রফল → a = √(4×ক্ষেত্রফল/√3)",
                                     "(√3/4)a² = area → a = √(4×area/√3)", sp.sqrt(4 * Q / sp.sqrt(3))),
                 ("perimeter", "side"): ("3a = পরিসীমা → a = পরিসীমা/3", "3a = perimeter → a = perimeter/3", Q / 3)}
    elif shape == "rectangle":
        if qty == "area" and target == "length" and need("width"):
            table[("area", "length")] = ("দৈর্ঘ্য × প্রস্থ = ক্ষেত্রফল → দৈর্ঘ্য = ক্ষেত্রফল/প্রস্থ",
                                          "length × width = area → length = area/width", Q / d["width"])
        if qty == "area" and target == "width" and need("length"):
            table[("area", "width")] = ("দৈর্ঘ্য × প্রস্থ = ক্ষেত্রফল → প্রস্থ = ক্ষেত্রফল/দৈর্ঘ্য",
                                         "length × width = area → width = area/length", Q / d["length"])
        if qty == "perimeter" and target == "length" and need("width"):
            table[("perimeter", "length")] = ("2(দৈর্ঘ্য + প্রস্থ) = পরিসীমা → দৈর্ঘ্য = পরিসীমা/2 − প্রস্থ",
                                               "2(length + width) = perimeter → length = perimeter/2 − width", Q / 2 - d["width"])
        if qty == "perimeter" and target == "width" and need("length"):
            table[("perimeter", "width")] = ("2(দৈর্ঘ্য + প্রস্থ) = পরিসীমা → প্রস্থ = পরিসীমা/2 − দৈর্ঘ্য",
                                              "2(length + width) = perimeter → width = perimeter/2 − length", Q / 2 - d["length"])
    elif shape == "circle":
        r_area = sp.sqrt(Q / pi)
        r_circ = Q / (2 * pi)
        table = {("area", "radius"): ("πr² = ক্ষেত্রফল → r = √(ক্ষেত্রফল/π)", "πr² = area → r = √(area/π)", r_area),
                 ("area", "diameter"): ("r = √(ক্ষেত্রফল/π), ব্যাস = 2r", "r = √(area/π), diameter = 2r", 2 * r_area),
                 ("circumference", "radius"): ("2πr = পরিধি → r = পরিধি/(2π)", "2πr = circumference → r = circumference/(2π)", r_circ),
                 ("circumference", "diameter"): ("π × ব্যাস = পরিধি → ব্যাস = পরিধি/π", "π × diameter = circumference → diameter = circumference/π", Q / pi),
                 ("perimeter", "radius"): ("2πr = পরিধি → r = পরিধি/(2π)", "2πr = circumference → r = circumference/(2π)", r_circ)}
    elif shape == "triangle":
        if qty == "area" and target == "height" and need("base"):
            table[("area", "height")] = ("½ × ভূমি × উচ্চতা = ক্ষেত্রফল → উচ্চতা = 2×ক্ষেত্রফল/ভূমি",
                                          "½ × base × height = area → height = 2×area/base", 2 * Q / d["base"])
        if qty == "area" and target == "base" and need("height"):
            table[("area", "base")] = ("½ × ভূমি × উচ্চতা = ক্ষেত্রফল → ভূমি = 2×ক্ষেত্রফল/উচ্চতা",
                                        "½ × base × height = area → base = 2×area/height", 2 * Q / d["height"])
    elif shape == "parallelogram":
        if qty == "area" and target == "height" and need("base"):
            table[("area", "height")] = ("ভূমি × উচ্চতা = ক্ষেত্রফল → উচ্চতা = ক্ষেত্রফল/ভূমি",
                                          "base × height = area → height = area/base", Q / d["base"])
        if qty == "area" and target == "base" and need("height"):
            table[("area", "base")] = ("ভূমি × উচ্চতা = ক্ষেত্রফল → ভূমি = ক্ষেত্রফল/উচ্চতা",
                                        "base × height = area → base = area/height", Q / d["height"])
    elif shape == "rhombus":
        if qty == "area" and target == "diagonal" and need("diagonal"):
            table[("area", "diagonal")] = ("½ × কর্ণ১ × কর্ণ২ = ক্ষেত্রফল → অপর কর্ণ = 2×ক্ষেত্রফল/কর্ণ১",
                                            "½ × d1 × d2 = area → other diagonal = 2×area/d1", 2 * Q / d["diagonal"])
        if qty == "perimeter" and target == "side":
            table[("perimeter", "side")] = ("4a = পরিসীমা → a = পরিসীমা/4", "4a = perimeter → a = perimeter/4", Q / 4)
    elif shape == "trapezium":
        if qty == "area" and target == "height" and need("base", "length"):
            table[("area", "height")] = ("½ × (সমান্তরাল বাহু দুটির যোগফল) × উচ্চতা = ক্ষেত্রফল",
                                          "½ × (sum of parallel sides) × height = area", 2 * Q / (d["base"] + d["length"]))
    elif shape == "cube":
        table = {("volume", "side"): ("a³ = আয়তন → a = ∛আয়তন", "a³ = volume → a = ∛volume", Q ** sp.Rational(1, 3)),
                 ("surface", "side"): ("6a² = সমগ্রতল → a = √(সমগ্রতল/6)", "6a² = surface → a = √(surface/6)", sp.sqrt(Q / 6))}
    elif shape == "cuboid":
        others = [n for n in ("length", "width", "height") if n != target]
        if qty == "volume" and target in ("length", "width", "height") and need(*others):
            table[("volume", target)] = ("দৈর্ঘ্য × প্রস্থ × উচ্চতা = আয়তন → অজানা মাপ = আয়তন/(অপর দুটির গুণফল)",
                                          "length × width × height = volume → unknown = volume/(product of the other two)",
                                          Q / (d[others[0]] * d[others[1]]))
    elif shape == "sphere":
        table = {("volume", "radius"): ("(4/3)πr³ = আয়তন → r = ∛(3×আয়তন/(4π))",
                                         "(4/3)πr³ = volume → r = ∛(3×volume/(4π))", (3 * Q / (4 * pi)) ** sp.Rational(1, 3)),
                 ("surface", "radius"): ("4πr² = পৃষ্ঠতল → r = √(পৃষ্ঠতল/(4π))",
                                          "4πr² = surface → r = √(surface/(4π))", sp.sqrt(Q / (4 * pi))),
                 ("area", "radius"): ("4πr² = পৃষ্ঠতল → r = √(পৃষ্ঠতল/(4π))",
                                       "4πr² = surface → r = √(surface/(4π))", sp.sqrt(Q / (4 * pi)))}
    elif shape == "cylinder":
        if qty == "volume" and target == "height" and (need("radius") or need("diameter")):
            r = d.get("radius", d.get("diameter", 0) / 2)
            table[("volume", "height")] = ("πr²h = আয়তন → h = আয়তন/(πr²)", "πr²h = volume → h = volume/(πr²)", Q / (pi * r ** 2))
        if qty == "volume" and target == "radius" and need("height"):
            table[("volume", "radius")] = ("πr²h = আয়তন → r = √(আয়তন/(πh))", "πr²h = volume → r = √(volume/(πh))",
                                            sp.sqrt(Q / (pi * d["height"])))
        if qty == "surface" and target == "height" and need("radius"):
            r = d["radius"]
            table[("surface", "height")] = ("বক্রতল 2πrh (বা সমগ্রতল 2πr(r+h)) থেকে h বের করো",
                                             "From curved surface 2πrh (or total 2πr(r+h)) solve for h",
                                             Q / (2 * pi * r))
    elif shape == "cone":
        if qty == "volume" and target == "height" and need("radius"):
            table[("volume", "height")] = ("(1/3)πr²h = আয়তন → h = 3×আয়তন/(πr²)",
                                            "(1/3)πr²h = volume → h = 3×volume/(πr²)", 3 * Q / (pi * d["radius"] ** 2))
        if qty == "volume" and target == "radius" and need("height"):
            table[("volume", "radius")] = ("(1/3)πr²h = আয়তন → r = √(3×আয়তন/(πh))",
                                            "(1/3)πr²h = volume → r = √(3×volume/(πh))",
                                            sp.sqrt(3 * Q / (pi * d["height"])))
    entry = table.get((qty, target))
    if entry is None:
        raise ValueError(f"inverse {shape}/{qty}->{target} needs another given dimension")
    f_bn, f_en, val = entry
    val = sp.simplify(val)
    if not (val.is_real and val > 0):
        return _decline("mensuration_inverse", "No positive length fits the given data.",
                        "দেওয়া তথ্যে ধনাত্মক দৈর্ঘ্য মেলে না।",
                        [(f_bn, f_en)], *hint)
    names = {"radius": ("ব্যাসার্ধ", "radius"), "diameter": ("ব্যাস", "diameter"),
             "height": ("উচ্চতা", "height"), "length": ("দৈর্ঘ্য", "length"),
             "width": ("প্রস্থ", "width"), "base": ("ভূমি", "base"),
             "diagonal": ("কর্ণ", "diagonal"), "side": ("বাহু", "side")}
    nb, ne = names[target]
    given = ", ".join(f"{k} = {_fmt(v)}" for k, v in d.items())
    steps = [(f"দেওয়া আছে: {qty} = {_fmt(Q)}" + (f", {given}" if given else "") + "।",
              f"Given: {qty} = {_fmt(Q)}" + (f", {given}" if given else "") + "."),
             (f_bn + "।", f_en + "."),
             (f"{nb} = {_fmt(val)} একক" + (" (π ≈ 3.1416)" if val.has(sp.pi) else "") + "। যাচাই: সূত্রে বসালে দেওয়া মান ফিরে আসে।",
              f"{ne} = {_fmt(val)} unit" + (" (π ≈ 3.1416)" if val.has(sp.pi) else "") + ". Check: substituting back gives the given value.")]
    ans = f"{ne} {_fmt(val)} (unit)"
    return _res("mensuration_inverse", ans, f"{nb} {_fmt(val)} (একক)", steps, *hint, float(val))


register(Solver("mensuration_inverse", 16, "পরিমিতি: বিপরীত হিসাব (ক্ষেত্রফল/আয়তন থেকে মাপ)",
                "Inverse mensuration (side/radius/height from area, perimeter, volume)",
                {"shape": "shape name", "qty": "area|perimeter|circumference|volume|surface|diagonal",
                 "qty_val": "given value", "target": "dimension asked", "dims": "other given dimensions"},
                _rec_mensuration_inverse, _solve_mensuration_inverse,
                ["একটি বর্গক্ষেত্রের ক্ষেত্রফল 144 বর্গ সে.মি. হলে বাহু কত?",
                 "A circle has area 154 cm². Find its radius."]))


# ================================================================ 5. Characteristic + mantissa (Ch4)

def _rec_log_char_mantissa(text):
    t = _t(text)
    if not re.search(r"অংশক|mantissa|ongsok|angshok", t):
        return None
    # reverse: characteristic and mantissa given, find the number
    cm = re.search(r"(?:পূর্ণক|characteristic|purnok)\D{0,15}?(-?\d+)\s*̅?", t)
    mm = re.search(r"(?:অংশক|mantissa|ongsok)\D{0,15}?(0?\.\d+)", t)
    if cm and mm and re.search(r"সংখ্যাটি|সংখ্যা কত|find the number|number is|songkhati", t):
        c = int(cm.group(1))
        if "̅" in t or re.search(r"বার|bar", t):
            c = -abs(c)
        return dict(kind="reverse", characteristic=c, mantissa=float(mm.group(1)))
    nums = [n for n in re.findall(r"\d+(?:\.\d+)?", t)]
    # drop the base in log10 / ভিত্তি 10
    nums = [n for n in nums if not (n == "10" and re.search(r"log\s*10|ভিত্তি\s*10|base\s*10", t))]
    if not nums:
        return None
    return dict(kind="forward", number=nums[-1])


def _solve_log_char_mantissa(p):
    hint = ("সংখ্যাটাকে a × 10^n (1 ≤ a < 10) আকারে লেখো: n-ই পূর্ণক, log a-ই অংশক।",
            "Write the number as a × 10^n (1 ≤ a < 10): n is the characteristic, log a the mantissa.")
    if p["kind"] == "reverse":
        c, m = p["characteristic"], p["mantissa"]
        if not (0 <= m < 1):
            return _decline("log_char_mantissa", "Mantissa must lie in [0, 1).",
                            "অংশক 0 থেকে 1 এর মধ্যে হতে হবে।",
                            [(f"দেওয়া অংশক {m} এই সীমার বাইরে।", f"Mantissa {m} is outside [0, 1).")], *hint)
        val = 10 ** (c + m)
        c_s = f"{-c}̅ (−{-c})" if c < 0 else str(c)
        ans = f"{val:.6g}"
        steps = [(f"log₁₀(সংখ্যা) = পূর্ণক + অংশক = {c} + {m} = {c + m}।",
                  f"log₁₀(number) = characteristic + mantissa = {c} + {m} = {c + m}."),
                 (f"সংখ্যাটি = 10^({c + m}) ≈ {ans}। (পূর্ণক {c_s} মানে দশমিক বিন্দু {abs(c)} ঘর {'বামে' if c < 0 else 'ডানে'}।)",
                  f"Number = 10^({c + m}) ≈ {ans}. (Characteristic {c_s} places the decimal point {abs(c)} places {'left' if c < 0 else 'right'}.)")]
        return _res("log_char_mantissa", ans, ans, steps, *hint, val)
    raw = p["number"]
    x = Decimal(raw)
    if x <= 0:
        return _decline("log_char_mantissa", "Log is defined only for positive numbers.",
                        "লগ শুধু ধনাত্মক সংখ্যার হয়।",
                        [(f"{raw} ধনাত্মক নয়।", f"{raw} is not positive.")], *hint)
    lg = float(x.log10())
    c = math.floor(lg + 1e-12)
    mant = lg - c
    a = float(x) / 10 ** c
    c_s = f"{-c}̅ (−{-c})" if c < 0 else str(c)
    mant_s = f"{mant:.4f}"
    ans = f"characteristic {c_s}, mantissa {mant_s}"
    steps = [(f"{raw} = {a:.6g} × 10^{c} (1 ≤ {a:.6g} < 10), তাই পূর্ণক = {c_s}।",
              f"{raw} = {a:.6g} × 10^{c} (1 ≤ {a:.6g} < 10), so the characteristic is {c_s}."),
             (f"অংশক = log₁₀({a:.6g}) ≈ {mant_s} (সবসময় 0 ≤ অংশক < 1)। অর্থাৎ log₁₀({raw}) ≈ {c} + {mant_s}।",
              f"Mantissa = log₁₀({a:.6g}) ≈ {mant_s} (always 0 ≤ mantissa < 1). So log₁₀({raw}) ≈ {c} + {mant_s}.")]
    return _res("log_char_mantissa", ans,
                f"পূর্ণক {c_s}, অংশক {mant_s}", steps, *hint,
                {"characteristic": c, "mantissa": round(mant, 4)})


register(Solver("log_char_mantissa", 4, "লগের পূর্ণক ও অংশক",
                "Characteristic and mantissa of log₁₀ (and reverse)",
                {"kind": "forward|reverse", "number": "the number (forward)",
                 "characteristic": "given characteristic (reverse)", "mantissa": "given mantissa (reverse)"},
                _rec_log_char_mantissa, _solve_log_char_mantissa,
                ["0.00456 এর সাধারণ লগের পূর্ণক ও অংশক নির্ণয় করো",
                 "Find the characteristic and mantissa of log 456"]))


# ================================================================ 6. Fuller proof guides (Ch6/8/11/13/14)

_PROOF2 = [
    # Ch6 lines, angles, triangles
    ("exterior_angle", r"বহিঃস্থ কোণ.*(?:যোগফল|সমান)|exterior angle.*(?:sum|equal)",
     ("ত্রিভুজ ABC-এর BC বাহু D পর্যন্ত বর্ধিত করো; ∠ACD বহিঃস্থ কোণ।",
      "A দিয়ে BC-এর সমান্তরাল রেখা টানো — একান্তর ও অনুরূপ কোণ থেকে ∠ACD-এর দুই অংশ যথাক্রমে ∠BAC ও ∠ABC-এর সমান।",
      "তাই বহিঃস্থ কোণ = অন্তঃস্থ বিপরীত কোণ দুটির যোগফল।"),
     ("Produce BC to D; ∠ACD is the exterior angle.",
      "Line through A parallel to BC: alternate/corresponding angles split ∠ACD into parts equal to ∠BAC and ∠ABC.",
      "Hence exterior angle = sum of the two interior opposite angles.")),
    ("greater_side_angle", r"বড় বাহুর বিপরীত|বৃহত্তর বাহু|greater side|longer side.*angle|larger angle.*side",
     ("বড় বাহু AC-এর উপর AB-এর সমান করে AD কেটে নাও (AC > AB ধরে)।",
      "সমদ্বিবাহু ত্রিভুজ ABD-তে ∠ADB = ∠ABD; আবার ∠ADB বহিঃস্থ কোণ বলে ∠C-এর চেয়ে বড়।",
      "তাই ∠ABC > ∠C — বড় বাহুর বিপরীত কোণ বড়। বিপরীতটাও একই যুক্তিতে (বিরোধ ধরে) প্রমাণ হয়।"),
     ("On the longer side AC cut AD = AB.",
      "Isosceles ABD gives ∠ADB = ∠ABD, and exterior ∠ADB > ∠C.",
      "So ∠ABC > ∠C: the greater side has the greater angle opposite. Converse by contradiction.")),
    ("hypotenuse_midpoint", r"অতিভুজের মধ্যবিন্দু|midpoint of the hypotenuse|মধ্যবিন্দু.*সমান দূর|equidistant.*vertices",
     ("সমকোণী ত্রিভুজ ABC (∠A = 90°), অতিভুজ BC-এর মধ্যবিন্দু M। AM বর্ধিত করে MD = AM নাও।",
      "ABDC সামান্তরিক (কর্ণদ্বয় পরস্পরকে সমদ্বিখণ্ডিত করে) এবং ∠A = 90° বলে এটি আয়তক্ষেত্র।",
      "আয়তক্ষেত্রের কর্ণ সমান: AD = BC, তাই AM = BC/2 — মধ্যবিন্দু তিন শীর্ষ থেকেই সমান দূরে।"),
     ("Right triangle ABC (∠A = 90°), M midpoint of hypotenuse BC. Produce AM to D with MD = AM.",
      "ABDC is a parallelogram (diagonals bisect each other) with a right angle, so a rectangle.",
      "Rectangle diagonals are equal: AD = BC, so AM = BC/2 — M is equidistant from all vertices.")),
    ("triangle_inequality_proof", r"দুই বাহুর যোগফল.*তৃতীয়|sum of (?:any )?two sides.*third|ত্রিভুজ অসমতা.*প্রমাণ",
     ("ত্রিভুজ ABC-তে BA বর্ধিত করে AD = AC নাও।",
      "সমদ্বিবাহু ACD-তে ∠ADC = ∠ACD, তাই ∠BCD > ∠BDC।",
      "বড় কোণের বিপরীত বাহু বড়: BD > BC, অর্থাৎ BA + AC > BC।"),
     ("Produce BA to D with AD = AC.",
      "Isosceles ACD: ∠ADC = ∠ACD, so ∠BCD > ∠BDC.",
      "Greater angle, greater side: BD > BC, i.e. BA + AC > BC.")),
    ("angle_bisector_equidistant", r"কোণ সমদ্বিখণ্ডক.*(?:লম্ব|দূর)|bisector.*equidistant|সমদ্বিখণ্ডকের উপর.*বিন্দু",
     ("∠A-এর সমদ্বিখণ্ডকের উপর P বিন্দু থেকে দুই বাহুর উপর লম্ব PM, PN টানো।",
      "ত্রিভুজ APM ও APN সর্বসম (AAS: সমান কোণ, সমকোণ, সাধারণ বাহু AP)।",
      "তাই PM = PN — সমদ্বিখণ্ডকের যেকোনো বিন্দু বাহু দুটি থেকে সমান দূরে।"),
     ("From P on the bisector of ∠A drop perpendiculars PM, PN to the arms.",
      "Triangles APM and APN are congruent (AAS).",
      "Hence PM = PN: any point on the bisector is equidistant from the arms.")),
    ("perp_shortest", r"লম্বই.*(?:ক্ষুদ্রতম|সবচেয়ে ছোট)|perpendicular.*shortest|ক্ষুদ্রতম দূরত্ব",
     ("বিন্দু P থেকে রেখার উপর লম্ব PM এবং অন্য যেকোনো রেখাংশ PN নাও।",
      "সমকোণী ত্রিভুজ PMN-এ PN অতিভুজ, তাই PN > PM (অতিভুজ সবচেয়ে বড় বাহু)।",
      "অতএব লম্ব দূরত্বই ক্ষুদ্রতম।"),
     ("Perpendicular PM from P to the line, and any other segment PN.",
      "In right triangle PMN, PN is the hypotenuse, so PN > PM.",
      "Hence the perpendicular is the shortest distance.")),
    # Ch8 circle
    ("chord_perp_centre", r"কেন্দ্র থেকে.*লম্ব.*জ্যা|perpendicular from the centre.*chord|জ্যাকে সমদ্বিখণ্ডিত",
     ("কেন্দ্র O থেকে জ্যা AB-এর উপর লম্ব OM টানো; OA, OB যোগ করো।",
      "সমকোণী ত্রিভুজ OAM ও OBM সর্বসম (RHS: OA = OB ব্যাসার্ধ, OM সাধারণ)।",
      "তাই AM = BM — কেন্দ্র থেকে জ্যার উপর লম্ব জ্যাকে সমদ্বিখণ্ডিত করে।"),
     ("Perpendicular OM from centre O to chord AB; join OA, OB.",
      "Right triangles OAM, OBM congruent (RHS: OA = OB radii, OM common).",
      "So AM = BM: the perpendicular from the centre bisects the chord.")),
    ("equal_chords_distance", r"সমান জ্যা.*(?:দূর|কেন্দ্র)|equal chords.*(?:distance|centre|center)|কেন্দ্র থেকে সমান দূরে.*জ্যা",
     ("সমান জ্যা AB, CD-এর উপর কেন্দ্র O থেকে লম্ব OM, ON টানো; OA, OC যোগ করো।",
      "AM = CN (সমান জ্যার অর্ধেক), OA = OC, তাই RHS-এ ত্রিভুজ OAM ≅ OCN।",
      "অতএব OM = ON — সমান জ্যা কেন্দ্র থেকে সমান দূরে (বিপরীতটাও একইভাবে)।"),
     ("Perpendiculars OM, ON from O to equal chords AB, CD; join OA, OC.",
      "AM = CN (halves of equal chords), OA = OC, so triangles OAM ≅ OCN (RHS).",
      "Hence OM = ON: equal chords are equidistant from the centre (and conversely).")),
    ("same_segment", r"একই বৃত্তাংশ|same segment|একই চাপের উপর.*কোণ|angles in the same",
     ("একই চাপ AB-এর উপর দুটি বৃত্তস্থ কোণ ∠ACB ও ∠ADB নাও; কেন্দ্র O যোগ করো।",
      "প্রতিটিই কেন্দ্রস্থ কোণ ∠AOB-এর অর্ধেক (উপপাদ্য: বৃত্তস্থ কোণ কেন্দ্রস্থের অর্ধেক)।",
      "তাই ∠ACB = ∠ADB — একই বৃত্তাংশস্থ কোণ সমান।"),
     ("Two inscribed angles ∠ACB, ∠ADB on the same arc AB; join centre O.",
      "Each is half the central angle ∠AOB.",
      "Hence ∠ACB = ∠ADB: angles in the same segment are equal.")),
    ("alternate_segment", r"একান্তর বৃত্তাংশ|alternate segment",
     ("স্পর্শবিন্দু A-তে স্পর্শক টানো, জ্যা AB নাও; A দিয়ে ব্যাস AD টানো।",
      "∠ABD অর্ধবৃত্তস্থ বলে 90°; স্পর্শক-ব্যাসার্ধ লম্ব বলে স্পর্শক ও AB-এর কোণ = 90° − ∠BAD = ∠ADB।",
      "অর্থাৎ স্পর্শক-জ্যার কোণ একান্তর বৃত্তাংশস্থ কোণের সমান।"),
     ("Tangent at A, chord AB; diameter AD through A.",
      "∠ABD = 90° (semicircle); tangent ⊥ radius, so angle(tangent, AB) = 90° − ∠BAD = ∠ADB.",
      "The angle between tangent and chord equals the angle in the alternate segment.")),
    ("two_tangents", r"দুইটি স্পর্শক|two tangents|বহিঃস্থ বিন্দু থেকে.*স্পর্শক|tangents from an external",
     ("বহিঃস্থ বিন্দু P থেকে স্পর্শক PA, PB; কেন্দ্র O-এর সঙ্গে যোগ করো।",
      "সমকোণী ত্রিভুজ OAP ও OBP সর্বসম (RHS: OA = OB, OP সাধারণ)।",
      "তাই PA = PB এবং OP ∠APB-কে সমদ্বিখণ্ডিত করে।"),
     ("Tangents PA, PB from external point P; join O.",
      "Right triangles OAP, OBP congruent (RHS: OA = OB, OP common).",
      "Hence PA = PB, and OP bisects ∠APB.")),
    # Ch11 proportion
    ("componendo", r"যোজন|বিয়োজন|componendo|dividendo",
     ("a/b = c/d = k ধরো, তাহলে a = bk, c = dk।",
      "(a + b)/(a − b) = (k + 1)/(k − 1) এবং (c + d)/(c − d) = (k + 1)/(k − 1) — দুটোই সমান।",
      "এটাই যোজন-বিয়োজন প্রক্রিয়া; একইভাবে invertendo (b/a = d/c) ও alternendo (a/c = b/d)।"),
     ("Let a/b = c/d = k, so a = bk, c = dk.",
      "(a + b)/(a − b) = (k + 1)/(k − 1) = (c + d)/(c − d).",
      "That is componendo-dividendo; similarly invertendo and alternendo.")),
    ("continued_proportion", r"ক্রমিক সমানুপাত|continued proportion|মধ্য সমানুপাতী|mean proportional",
     ("a : b = b : c হলে a/b = b/c, আড়াআড়ি গুণে b² = ac।",
      "তাই b = √(ac) — b হলো a ও c-এর মধ্য সমানুপাতী।",
      "একইভাবে a : b = b : c = c : d হলে a/d = (a/b)³ ইত্যাদি।"),
     ("a : b = b : c gives a/b = b/c, cross-multiplying b² = ac.",
      "So b = √(ac): b is the mean proportional of a and c.",
      "Similarly a : b = b : c = c : d gives a/d = (a/b)³.")),
    # Ch13 series
    ("ap_sum_proof", r"সমান্তর ধারার.*(?:সমষ্টি|যোগফল).*সূত্র|sum of.*arithmetic|n/2.*2a|sn\s*=\s*n/2",
     ("Sₙ = a + (a + d) + … + {a + (n−1)d} লেখো, তারপর উল্টো ক্রমে আবার লেখো।",
      "দুটি যোগ করলে প্রতিটি জোড়া = 2a + (n−1)d, মোট nটি জোড়া: 2Sₙ = n{2a + (n−1)d}।",
      "তাই Sₙ = n/2 {2a + (n−1)d} = n/2 (প্রথম পদ + শেষ পদ)।"),
     ("Write Sₙ = a + (a + d) + … + {a + (n−1)d}, then again in reverse order.",
      "Adding, each of the n pairs equals 2a + (n−1)d: 2Sₙ = n{2a + (n−1)d}.",
      "Hence Sₙ = n/2 {2a + (n−1)d} = n/2 (first + last term).")),
    ("gp_sum_proof", r"গুণোত্তর ধারার.*(?:সমষ্টি|যোগফল).*সূত্র|sum of.*geometric",
     ("Sₙ = a + ar + ar² + … + arⁿ⁻¹ লেখো; r দিয়ে গুণ করে rSₙ = ar + … + arⁿ পাও।",
      "বিয়োগ করলে মাঝের পদগুলো কাটে: (1 − r)Sₙ = a(1 − rⁿ)।",
      "তাই Sₙ = a(1 − rⁿ)/(1 − r) (r ≠ 1)।"),
     ("Sₙ = a + ar + … + arⁿ⁻¹; multiply by r: rSₙ = ar + … + arⁿ.",
      "Subtracting cancels the middle terms: (1 − r)Sₙ = a(1 − rⁿ).",
      "Hence Sₙ = a(1 − rⁿ)/(1 − r) for r ≠ 1.")),
    ("odd_numbers_sum", r"বিজোড় সংখ্যার.*যোগফল|sum of.*odd numbers|প্রথম n.*বিজোড়",
     ("প্রথম nটি বিজোড় সংখ্যা: 1, 3, 5, …, (2n − 1) — সমান্তর ধারা, a = 1, d = 2।",
      "Sₙ = n/2 {2×1 + (n−1)×2} = n/2 × 2n।",
      "তাই যোগফল = n²।"),
     ("First n odd numbers 1, 3, …, (2n − 1): an AP with a = 1, d = 2.",
      "Sₙ = n/2 {2 + (n−1)×2} = n/2 × 2n.",
      "Hence the sum is n².")),
    ("arithmetic_mean_proof", r"সমান্তর মধ্যক|arithmetic mean.*(?:between|prove)|দুটি সংখ্যার মাঝে.*মধ্যক",
     ("a ও b-এর মাঝে সমান্তর মধ্যক m হলে a, m, b সমান্তর ধারা।",
      "সাধারণ অন্তর সমান: m − a = b − m।",
      "তাই 2m = a + b, অর্থাৎ m = (a + b)/2।"),
     ("If m is the arithmetic mean between a and b, then a, m, b is an AP.",
      "Equal differences: m − a = b − m.",
      "Hence 2m = a + b, i.e. m = (a + b)/2.")),
    # Ch14 similarity
    ("midpoint_theorem", r"মধ্যবিন্দু উপপাদ্য|mid-?point theorem|বাহু দুটির মধ্যবিন্দু.*যোগ|joining the midpoints",
     ("ত্রিভুজ ABC-তে AB, AC-এর মধ্যবিন্দু D, E; DE বর্ধিত করে EF = DE নাও, C, F যোগ করো।",
      "ত্রিভুজ ADE ≅ CFE (SAS) থেকে AD = CF = DB এবং AD ∥ CF, তাই BCFD সামান্তরিক।",
      "অতএব DE ∥ BC এবং DE = BC/2।"),
     ("D, E midpoints of AB, AC in triangle ABC; produce DE to F with EF = DE, join CF.",
      "Triangles ADE ≅ CFE (SAS) give AD = CF = DB with AD ∥ CF, so BCFD is a parallelogram.",
      "Hence DE ∥ BC and DE = BC/2.")),
    ("basic_proportionality", r"মৌলিক সমানুপাত|basic proportionality|থেলিস|thales|সমান্তরাল রেখা.*বাহু.*অনুপাত|line parallel.*divides.*proportionally",
     ("ত্রিভুজ ABC-তে DE ∥ BC (D, E যথাক্রমে AB, AC-তে)। B, E ও C, D যোগ করো।",
      "একই উচ্চতার ত্রিভুজের ক্ষেত্রফলের অনুপাত ভূমির অনুপাতের সমান; DE ∥ BC বলে △BDE = △CDE।",
      "অনুপাতগুলো মিলিয়ে AD/DB = AE/EC পাওয়া যায়।"),
     ("DE ∥ BC in triangle ABC; join B,E and C,D.",
      "Triangles with the same altitude have areas in the ratio of bases; DE ∥ BC gives △BDE = △CDE.",
      "Combining ratios yields AD/DB = AE/EC.")),
    ("similar_area_ratio", r"সদৃশ ত্রিভুজের ক্ষেত্রফল|area.*similar triangles|ক্ষেত্রফলের অনুপাত.*বর্গ",
     ("সদৃশ ত্রিভুজ ABC ~ DEF; উচ্চতা AM, DN টানো।",
      "সদৃশতা থেকে AM/DN = AB/DE (অনুরূপ বাহুর অনুপাত)।",
      "ক্ষেত্রফলের অনুপাত = (BC×AM)/(EF×DN) = (AB/DE)² — অনুরূপ বাহুর বর্গের অনুপাত।"),
     ("Similar triangles ABC ~ DEF; altitudes AM, DN.",
      "Similarity gives AM/DN = AB/DE.",
      "Area ratio = (BC×AM)/(EF×DN) = (AB/DE)², the square of corresponding sides.")),
    ("angle_bisector_theorem", r"কোণ সমদ্বিখণ্ডক.*(?:অনুপাত|ভাগ)|angle bisector.*(?:divides|ratio|proportion)",
     ("∠A-এর সমদ্বিখণ্ডক BC-কে D-তে ছেদ করে; C দিয়ে AB-এর সমান্তরাল রেখা টেনে AD বর্ধিত রেখাকে E-তে ছেদ করো।",
      "সমান্তরালের একান্তর কোণ থেকে △ACE সমদ্বিবাহু: AC = CE।",
      "মৌলিক সমানুপাত থেকে BD/DC = AB/CE = AB/AC।"),
     ("Bisector of ∠A meets BC at D; through C draw a parallel to AB meeting AD produced at E.",
      "Alternate angles make △ACE isosceles: AC = CE.",
      "Basic proportionality: BD/DC = AB/CE = AB/AC.")),
    ("similar_criteria", r"সদৃশ.*(?:শর্ত|প্রমাণ)|similar.*(?:criteria|aa|sas|sss)|aa সদৃশতা",
     ("দুই জোড়া অনুরূপ কোণ সমান হলে তৃতীয় জোড়াও সমান (কোণের যোগফল 180°) — AA শর্ত।",
      "একটি বাহুতে সমান বাহু কেটে সমান্তরাল রেখা টানলে মৌলিক সমানুপাত থেকে বাহুগুলো সমানুপাতিক হয়।",
      "একইভাবে SAS (অন্তর্ভুক্ত কোণ সমান, বাহু সমানুপাতিক) ও SSS শর্ত প্রমাণ হয়।"),
     ("Two pairs of equal angles force the third pair (angle sum 180°) — AA.",
      "Cutting an equal side and drawing a parallel, basic proportionality gives proportional sides.",
      "SAS and SSS similarity criteria follow the same way.")),
]


_PROOF2.insert(0, ("parallelogram_diagonals", r"(?:সামান্তরিকের কর্ণদ্বয়|সামান্তরিকের কর্ণ).*সমদ্বিখণ্ডিত|diagonals of a parallelogram bisect",
     ("ধরি ABCD সামান্তরিক, কর্ণ AC ও BD পরস্পর O বিন্দুতে ছেদ করে। প্রমাণ করতে হবে AO = OC এবং BO = OD।",
      "△AOB ও △COD-এ: AB = CD (সামান্তরিকের বিপরীত বাহু), ∠OAB = ∠OCD ও ∠OBA = ∠ODC (AB ∥ DC, একান্তর কোণ)।",
      "সুতরাং △AOB ≅ △COD (কো-বা-কো), তাই AO = OC এবং BO = OD। অর্থাৎ কর্ণদ্বয় পরস্পরকে সমদ্বিখণ্ডিত করে। (প্রমাণিত)"),
     ("Let ABCD be a parallelogram whose diagonals AC and BD meet at O. To prove AO = OC and BO = OD.",
      "In △AOB and △COD: AB = CD (opposite sides), ∠OAB = ∠OCD and ∠OBA = ∠ODC (alternate angles, AB ∥ DC).",
      "So △AOB ≅ △COD (ASA), hence AO = OC and BO = OD: the diagonals bisect each other. (Proved)")))


def _rec_proof_guide2(text):
    t = _t(text)
    if not re.search(r"প্রমাণ করো|প্রমাণ কর|দেখাও যে|prove|show that|proman koro|dekhao je", t):
        return None
    if re.search(r"অভেদ|identity", t):
        return None
    if re.search(r"\b(sin|cos|tan|sec|cosec|cot)\b", t) and "=" in t:
        return None
    for kind, pat, bn_steps, en_steps in _PROOF2:
        if re.search(pat, t):
            return dict(kind=kind, bn_steps=bn_steps, en_steps=en_steps)
    return None


def _solve_proof_guide2(p):
    steps = [(b, e) for b, e in zip(p["bn_steps"], p["en_steps"])]
    return _res("proof_guide_applied", "Proof outline is given in the steps below.",
                "প্রমাণের ধাপগুলো নিচে দেওয়া হলো।", steps,
                "আগে চিত্র/প্রদত্ত তথ্য লেখো, কোন উপপাদ্য লাগবে ভাবো, তারপর প্রতিটি ধাপে কারণ দাও।",
                "Draw the figure / write the givens, pick the theorem, then give a reason for each step.")


register(Solver("proof_guide_applied", 6, "প্রমাণের ধাপ (অধ্যায় ৬/৮/১১/১৩/১৪)",
                "Proof guides: Ch6/8/11/13/14 applied theorems",
                {"kind": "theorem type"}, _rec_proof_guide2, _solve_proof_guide2,
                ["প্রমাণ করো ত্রিভুজের বাহু দুটির মধ্যবিন্দুর সংযোগ রেখাংশ তৃতীয় বাহুর সমান্তরাল ও অর্ধেক",
                 "Prove that the sum of an arithmetic series is n/2{2a+(n-1)d}"]))


# ================================================================ 7. Ch7 triangle construction variants

def _rec_construction_triangle(text):
    t = _t(text)
    if not re.search(r"আঁকো|আঁকতে|অঙ্কন|সম্পাদ্য|construct|draw\b|ako\b|ankon|sampadya", t):
        return None
    if not re.search(r"ত্রিভুজ|triangle|tribhuj", t):
        return None
    # 'to draw a right triangle ... what is the other side?' asks for a number: that is Pythagoras, not a construction
    if re.search(r"কত|find|how (?:long|much|many)|what is", t) and \
            not re.search(r"আঁকো|অঙ্কন কর|construct (?:a|an|the)|draw (?:a|an|the)\b|ako\b", t):
        return None
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", t)]
    angles = [float(n) for n in re.findall(r"(\d+(?:\.\d+)?)\s*(?:°|ডিগ্রি|degree)", t)]
    lengths = [n for n in nums if n not in angles]
    perim = _labelled(t, r"পরিসীমা|perimeter|porisima")
    sum_sides = _labelled(t, r"(?:দুই বাহুর|অপর দুই বাহুর|two sides|dui bahur)\s*(?:যোগফল|সমষ্টি|sum|jogfol)") \
        or _labelled(t, r"(?:যোগফল|সমষ্টি|sum of (?:the )?(?:other )?two sides|jogfol)")
    diff_sides = _labelled(t, r"(?:দুই বাহুর|অপর দুই বাহুর|two sides|dui bahur)\s*(?:অন্তর|পার্থক্য|difference|ontor)") \
        or _labelled(t, r"(?:অন্তর|পার্থক্য|difference of (?:the )?(?:other )?two sides|ontor)")
    base = _labelled(t, r"ভূমি|base|vumi")
    if perim is not None and len(angles) >= 2:
        return dict(kind="perimeter_base_angles", perim=perim, angles=angles[:2])
    if sum_sides is not None and base is not None:
        return dict(kind="sum_sides_base", total=sum_sides, base=base, angles=angles[:1])
    if diff_sides is not None and base is not None:
        return dict(kind="diff_sides_base", diff=diff_sides, base=base, angles=angles[:1])
    if base is not None and len(angles) >= 2:
        return dict(kind="base_two_angles", base=base, angles=angles[:2])
    if re.search(r"অতিভুজ|hypotenuse|otivuj", t) and len(lengths) >= 2:
        return dict(kind="right_hyp_side", lengths=lengths[:2])
    if re.search(r"মধ্যমা|median|moddhoma", t) and base is not None and lengths:
        return dict(kind="base_median", base=base, median=lengths[-1] if lengths[-1] != base else (lengths[0] if len(lengths) > 1 else None))
    return None


def _solve_construction_triangle(p):
    kind = p["kind"]
    hint = ("আগে দেওয়া মাপগুলো লেখো; যোগফল/অন্তরের ক্ষেত্রে বাহু বর্ধিত করে এক রেখাংশে আনো।",
            "List the given data; for sum/difference, extend a side onto one segment.")
    F = _fmt
    if kind == "perimeter_base_angles":
        perim, (b, c) = p["perim"], p["angles"]
        if b + c >= 180:
            return _decline("construction_triangle",
                            "No such triangle: base angles must sum to less than 180°.",
                            "এমন ত্রিভুজ নেই: ভূমি-কোণ দুটির যোগফল 180°-এর কম হতে হবে।",
                            [(f"{F(b)}° + {F(c)}° ≥ 180°।", f"{F(b)}° + {F(c)}° ≥ 180°.")], *hint)
        steps = [(f"রেখাংশ XY = পরিসীমা {F(perim)} সে.মি. আঁকো। X-এ ∠B = {F(b)}°-এর অর্ধেক ও Y-এ ∠C = {F(c)}°-এর অর্ধেক কোণ বসাও; রশ্মি দুটি A-তে মিলবে।",
                  f"Draw XY = perimeter {F(perim)} cm. At X lay half of ∠B = {F(b)}°, at Y half of ∠C = {F(c)}°; the rays meet at A."),
                 ("A-কে কেন্দ্র করে AX ও AY ব্যাসার্ধে চাপ এঁকে XY-এর উপর B ও C কাটো; A, B ও A, C যোগ করো।",
                  "Arcs centred A with radii AX and AY cut XY at B and C; join AB, AC."),
                 ("AB = XB ও AC = YC (সমদ্বিবাহু ত্রিভুজের ভূমি-কোণ), তাই AB + BC + CA = XY = পরিসীমা, আর ভূমি-কোণ দুটি দেওয়া মাপের।",
                  "AB = XB and AC = YC (isosceles base angles), so AB + BC + CA = XY = perimeter, with the given base angles.")]
    elif kind == "sum_sides_base":
        total, base, ang = p["total"], p["base"], (p["angles"] or [None])[0]
        if total <= base:
            return _decline("construction_triangle",
                            "No such triangle: sum of two sides must exceed the base.",
                            "এমন ত্রিভুজ নেই: দুই বাহুর যোগফল ভূমির চেয়ে বড় হতে হবে।",
                            [(f"{F(total)} ≤ {F(base)} — ত্রিভুজ অসমতা ভাঙে।",
                              f"{F(total)} ≤ {F(base)} violates the triangle inequality.")], *hint)
        ang_txt_bn = f"B-তে ভূমি-কোণ {F(ang)}° বসিয়ে" if ang else "B-তে দেওয়া ভূমি-কোণ বসিয়ে"
        ang_txt_en = f"At B lay the base angle {F(ang)}° and" if ang else "At B lay the given base angle and"
        steps = [(f"ভূমি BC = {F(base)} সে.মি. আঁকো। {ang_txt_bn} রশ্মির উপর BD = দুই বাহুর যোগফল {F(total)} সে.মি. কাটো।",
                  f"Draw base BC = {F(base)} cm. {ang_txt_en} cut BD = sum of the two sides = {F(total)} cm on the ray."),
                 ("D, C যোগ করো এবং DC-এর লম্ব সমদ্বিখণ্ডক আঁকো; তা BD-কে A-তে ছেদ করবে। A, C যোগ করো।",
                  "Join DC and draw its perpendicular bisector, meeting BD at A. Join AC."),
                 ("লম্ব সমদ্বিখণ্ডকের উপর A বলে AD = AC, তাই AB + AC = AB + AD = BD = দেওয়া যোগফল। ABC-ই নির্ণেয় ত্রিভুজ।",
                  "A on the perpendicular bisector gives AD = AC, so AB + AC = BD = the given sum. ABC is the required triangle.")]
    elif kind == "diff_sides_base":
        diff, base, ang = p["diff"], p["base"], (p["angles"] or [None])[0]
        if diff >= base:
            return _decline("construction_triangle",
                            "No such triangle: difference of two sides must be less than the base.",
                            "এমন ত্রিভুজ নেই: দুই বাহুর অন্তর ভূমির চেয়ে ছোট হতে হবে।",
                            [(f"{F(diff)} ≥ {F(base)} — ত্রিভুজ অসমতা ভাঙে।",
                              f"{F(diff)} ≥ {F(base)} violates the triangle inequality.")], *hint)
        steps = [(f"ভূমি BC = {F(base)} সে.মি. আঁকো। B-তে ভূমি-কোণ" + (f" {F(ang)}°" if ang else "") +
                  f" বসিয়ে রশ্মির উপর BD = অন্তর {F(diff)} সে.মি. কাটো (বড় বাহু AB > AC ধরে)।",
                  f"Draw base BC = {F(base)} cm. At B lay the base angle" + (f" {F(ang)}°" if ang else "") +
                  f" and cut BD = difference = {F(diff)} cm (taking AB > AC)."),
                 ("D, C যোগ করো; DC-এর লম্ব সমদ্বিখণ্ডক BD বর্ধিত রেখাকে A-তে ছেদ করবে। A, C যোগ করো।",
                  "Join DC; its perpendicular bisector meets BD produced at A. Join AC."),
                 ("AD = AC বলে AB − AC = BD = দেওয়া অন্তর। ABC-ই নির্ণেয় ত্রিভুজ।",
                  "AD = AC, so AB − AC = BD = the given difference. ABC is the required triangle.")]
    elif kind == "base_two_angles":
        base, (b, c) = p["base"], p["angles"]
        if b + c >= 180:
            return _decline("construction_triangle",
                            "No such triangle: the two angles must sum to less than 180°.",
                            "এমন ত্রিভুজ নেই: কোণ দুটির যোগফল 180°-এর কম হতে হবে।",
                            [(f"{F(b)}° + {F(c)}° ≥ 180°।", f"{F(b)}° + {F(c)}° ≥ 180°.")], *hint)
        steps = [(f"ভূমি BC = {F(base)} সে.মি. আঁকো।",
                  f"Draw base BC = {F(base)} cm."),
                 (f"B-তে {F(b)}° ও C-তে {F(c)}° কোণ কম্পাস দিয়ে বসাও; রশ্মি দুটি A-তে মিলবে।",
                  f"At B lay {F(b)}° and at C lay {F(c)}° with the compass; the rays meet at A."),
                 (f"ABC-ই নির্ণেয় ত্রিভুজ; তৃতীয় কোণ = 180° − {F(b)}° − {F(c)}° = {F(180-b-c)}°।",
                  f"ABC is the required triangle; third angle = 180° − {F(b)}° − {F(c)}° = {F(180-b-c)}°.")]
    elif kind == "right_hyp_side":
        hyp, side = max(p["lengths"]), min(p["lengths"])
        if side >= hyp:
            return _decline("construction_triangle",
                            "No such right triangle: a leg must be shorter than the hypotenuse.",
                            "এমন সমকোণী ত্রিভুজ নেই: লম্ব বাহু অতিভুজের চেয়ে ছোট হতে হবে।",
                            [(f"{F(side)} ≥ {F(hyp)}।", f"{F(side)} ≥ {F(hyp)}.")], *hint)
        other = math.sqrt(hyp ** 2 - side ** 2)
        steps = [(f"অতিভুজ BC = {F(hyp)} সে.মি. আঁকো এবং BC-কে ব্যাস ধরে অর্ধবৃত্ত আঁকো।",
                  f"Draw hypotenuse BC = {F(hyp)} cm and a semicircle on BC as diameter."),
                 (f"B-কে কেন্দ্র করে {F(side)} সে.মি. ব্যাসার্ধে চাপ অর্ধবৃত্তকে A-তে ছেদ করবে; A, B ও A, C যোগ করো।",
                  f"Arc centred B radius {F(side)} cm meets the semicircle at A; join AB, AC."),
                 (f"অর্ধবৃত্তস্থ কোণ ∠BAC = 90°। অপর বাহু = √({F(hyp)}² − {F(side)}²) ≈ {other:.2f} সে.মি.।",
                  f"Angle in a semicircle ∠BAC = 90°. Other leg = √({F(hyp)}² − {F(side)}²) ≈ {other:.2f} cm.")]
    else:  # base_median
        base, median = p["base"], p["median"]
        if not median:
            raise ValueError("median length needed")
        steps = [(f"ভূমি BC = {F(base)} সে.মি. আঁকো, মধ্যবিন্দু M বের করো (লম্ব সমদ্বিখণ্ডক দিয়ে)।",
                  f"Draw base BC = {F(base)} cm and find its midpoint M (perpendicular bisector)."),
                 (f"M-কে কেন্দ্র করে মধ্যমা {F(median)} সে.মি. ব্যাসার্ধে চাপ আঁকো; চাপের উপর যেকোনো বিন্দু A নাও (দেওয়া কোণ/বাহু থাকলে সেই শর্তে A ঠিক করো)।",
                  f"Arc centred M with radius = median {F(median)} cm; take A on the arc (fix A by any other given angle/side)."),
                 ("A, B ও A, C যোগ করো। AM-ই মধ্যমা, কারণ M ভূমির মধ্যবিন্দু।",
                  "Join AB, AC. AM is the median since M is the midpoint of the base.")]
    return _res("construction_triangle", "Construction steps are given below.",
                "অঙ্কনের ধাপগুলো নিচে দেওয়া হলো।", steps, *hint)


register(Solver("construction_triangle", 7, "সম্পাদ্য: ত্রিভুজের বিশেষ অঙ্কন",
                "Triangle constructions: perimeter/sum/difference of sides + base angles",
                {"kind": "perimeter_base_angles|sum_sides_base|diff_sides_base|base_two_angles|right_hyp_side|base_median"},
                _rec_construction_triangle, _solve_construction_triangle,
                ["পরিসীমা 14 সে.মি. ও ভূমি-কোণ 60° ও 45° হলে ত্রিভুজটি আঁকো",
                 "Construct a triangle with base 6 cm, sum of the other two sides 10 cm and a base angle of 50°."]))
