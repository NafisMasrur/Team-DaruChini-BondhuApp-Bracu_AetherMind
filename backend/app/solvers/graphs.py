"""Drawing: graphs of equations (and solving two equations by graph), histogram, frequency polygon, ogive, pie chart,
and building a frequency table from raw data. The figure is an SVG in Result.extra["figure"], with its table."""
import math
import re

import sympy as sp

from .. import figures
from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, bn, clean, has, math_spans, parse, register

x, y = sp.symbols("x y")
DRAW = ["graph", "লেখচিত্র", "লেখ", "plot", "draw", "আঁক", "অঙ্কন", "lekhochitro", "ako"]


def _f(v):
    v = float(v)
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else f"{v:.2f}".rstrip("0").rstrip(".")


# ================================================================ graphs of equations

def _rec_graph(text):
    if not has(text, *DRAW):
        return None
    if has(text, "histogram", "আয়তলেখ", "আয়তলেখ", "ogive", "অজিভ", "polygon", "বহুভুজ", "pie", "পাই"):
        return None
    eqs = [e for e in math_spans(text, variables="xy") if "=" in e and "x" in e]
    eqs = [re.sub(r"(\s+[a-z]{2,})+\s*$", "", e).strip() for e in eqs]
    if not eqs:
        return None
    xr = re.search(r"(-?\d+)\s*(?:≤|<=|<)\s*x\s*(?:≤|<=|<)\s*(-?\d+)", to_ascii_digits(text))
    return {"equations": eqs[:2], "x_range": [int(xr.group(1)), int(xr.group(2))] if xr else None}


def _as_y(eq: str):
    L, R = eq.split("=", 1)
    e = parse(L, "xy") - parse(R, "xy")
    if e.has(y):
        sol = sp.solve(e, y)
        if len(sol) != 1:
            raise ValueError("can't write as y = f(x)")
        return sp.simplify(sol[0]), e
    return None, e   # x = c, a vertical line


def _solve_graph(p):
    funcs, steps, exprs = [], [], []
    for eq in p["equations"]:
        fy, e = _as_y(eq)
        if fy is None:
            raise ValueError("vertical lines not drawn yet")
        exprs.append((eq, fy, e))
        steps.append(Step(bn(f"{eq} থেকে y = {sp.sstr(fy).replace('**', '^').replace('*', '')}"), f"From {eq}: y = {sp.sstr(fy).replace('**', '^').replace('*', '')}"))
    marks, ans_en, ans_bn = [], "", ""
    if len(exprs) == 2:
        sol = sp.solve([exprs[0][2], exprs[1][2]], [x, y], dict=True)
        if sol and all(v.is_real for v in sol[0].values()):
            xs, ys = float(sol[0][x]), float(sol[0][y])
            marks.append((xs, ys, "P"))
            ans_en, ans_bn = f"The lines meet at ({_f(xs)}, {_f(ys)}), so x = {_f(xs)}, y = {_f(ys)}", f"রেখা দুটি ({_f(xs)}, {_f(ys)}) বিন্দুতে ছেদ করে, তাই x = {_f(xs)}, y = {_f(ys)}"
        else:
            ans_en, ans_bn = "The lines are parallel: no solution", "রেখা দুটি সমান্তরাল: কোনো সমাধান নেই"
    if p.get("x_range"):
        xr = tuple(p["x_range"])
    else:
        c = marks[0][0] if marks else 0
        quad = any(sp.degree(fy, x) >= 2 for _, fy, _ in exprs if fy.is_polynomial(x))
        if quad:
            v = [float(r) for _, fy, _ in exprs for r in sp.solve(sp.diff(fy, x), x) if r.is_real] or [0]
            c = v[0]
        xr = (math.floor(c) - 3, math.floor(c) + 3)
    for eq, fy, _ in exprs:
        fn = sp.lambdify(x, fy, "math")
        funcs.append((f"y = {sp.sstr(fy).replace('**', '^').replace('*', '')}", fn))
    fig = figures.function_graph(funcs, xr, "লেখচিত্র / Graph", points_per=(xr[1] - xr[0]) + 1, marks=marks)
    for t in fig["tables"]:
        row = ", ".join(f"({a}, {b})" for a, b in t["points"])
        steps.append(Step(bn(f"{t['label']} এর জন্য কয়েকটি বিন্দু: {row}"), f"Points for {t['label']}: {row}"))
    steps.append(Step("বিন্দুগুলো ছক কাগজে বসিয়ে যোগ করলে লেখচিত্র পাওয়া যায় (নিচের ছবি)।", "Plot the points on graph paper and join them to get the graph (figure below)."))
    if ans_en:
        steps.append(Step(bn(ans_bn), ans_en))
    else:
        ans_en, ans_bn = "Graph drawn (see figure)", "লেখচিত্র আঁকা হলো (ছবি দেখো)"
    return Result("graph_equation", ans_en, bn(ans_bn), steps, "x এর কয়েকটি মান নিয়ে y বের করো, তারপর বিন্দুগুলো বসাও।",
                  "Take a few x values, work out y, then plot the points.", marks[0][:2] if marks else None, {"figure": fig})


register(Solver("graph_equation", 12, "লেখচিত্র অঙ্কন ও লেখচিত্রের সাহায্যে সমাধান", "Graphs of equations and solving by graph",
                {"equations": "one or two equations in x and y", "x_range": "[from, to] optional"}, _rec_graph, _solve_graph,
                ["Solve by graph: x + y = 5, x - y = 1", "y = x^2 - 4 এর লেখচিত্র আঁক"]))


# ================================================================ statistics charts

def _classes(text):
    t = to_ascii_digits(text).replace("—", "-").replace("−", "-").replace("_", "-").replace("|", " ")
    classes = re.findall(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)", t)
    toks = re.findall(r"\d+(?:\.\d+)?\s*[-–]\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?", t)
    if len(classes) >= 3:
        cls = [(float(a), float(b)) for a, b in classes]
        if len(toks) >= 2 * len(cls) and all("-" in a or "–" in a for a in toks[::2][:len(cls)]) and toks[0] == toks[::2][0]:
            inter = [a for a in toks if "-" not in a and "–" not in a]
            if len(inter) >= len(cls) and all(("-" in a) != ("-" in b) for a, b in zip(toks[::2], toks[1::2])):
                return cls, [float(v) for v in toks[1::2][:len(cls)]]
        after = t[t.rfind(classes[-1][1]) + len(classes[-1][1]):]
        fr = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", after)][:len(cls)]
        if len(fr) == len(cls):
            return cls, fr
    return None, None


# "20 students", "২০ জন শিক্ষার্থী": a head count, not a data value
_HEADCOUNT = re.compile(r"\d+\s*(?:জন|টি|students?|pupils?|persons?|people|boys|girls|learners|ছাত্র|ছাত্রী|শিক্ষার্থী|পরীক্ষার্থী)", re.I)
_BAR_WORDS = ["bar chart", "bar graph", "bar diagram", "bar-chart", "bar-graph", "স্তম্ভলেখ", "স্তম্ভচিত্র", "স্তম্ভ লেখ",
              "দণ্ডচিত্র", "দন্ডচিত্র", "দণ্ড লেখ", "rekhachitro bar", "stombholekh", "stombho lekh"]
_NOT_LABEL = r"(?:pie|chart|bar|graph|diagram|draw|of|the|and|for|in|a|an|ও|এবং|tk|taka|টাকা|জন|%|আঁক|আঁকো|অঙ্কন|কর|করো)"


def _label_pairs(t):
    pairs = re.findall(r"([A-Za-zঀ-৿]+)\s*[:=\-]?\s*(\d+(?:\.\d+)?)", t)
    return [(a, float(b)) for a, b in pairs if not re.fullmatch(_NOT_LABEL, a.lower())]


def _rec_chart(text):
    if has(text, *_BAR_WORDS):
        pairs = _label_pairs(to_ascii_digits(text))
        if len(pairs) >= 2 and len({a for a, _ in pairs}) == len(pairs):
            return {"kind": ["bar"], "labels": [a for a, _ in pairs], "values": [b for _, b in pairs]}
        return None
    kinds = [k for k, words in (("histogram", ["histogram", "আয়তলেখ", "আয়তলেখ", "ayotlekh"]), ("polygon", ["frequency polygon", "গণসংখ্যা বহুভুজ", "polygon", "বহুভুজ"]),
                                ("ogive", ["ogive", "অজিভ", "cumulative frequency curve", "ক্রমযোজিত"]),
                                ("table", ["frequency table", "গণসংখ্যা নিবেশন", "গণসংখ্যা সারণি", "frequency distribution"])) if has(text, *words)]
    if re.search(r"\bpie\b", text, re.I) or has(text, "পাই চিত্র", "পাইচিত্র"):
        kinds.append("pie")
    if not kinds or kinds == ["table"]:
        return None  # a table on its own (tally, frequency, cumulative) is the statistics solver's job
    t = to_ascii_digits(text)
    if "pie" in kinds:
        pairs = _label_pairs(t)
        return {"kind": ["pie"], "labels": [a for a, _ in pairs], "values": [b for _, b in pairs]} if len(pairs) >= 2 else None
    cls, fr = _classes(text)
    if cls:
        return {"kind": kinds, "classes": [list(c) for c in cls], "frequencies": fr}
    w = re.search(r"(?:class interval|শ্রেণি ব্যবধান|শ্রেণিব্যবধান|class width|শ্রেণি ব্যাপ্তি)\D{0,15}(\d+)", t, re.I)
    body = re.sub(r"(?:class interval|শ্রেণি ব্যবধান|শ্রেণিব্যবধান|class width|শ্রেণি ব্যাপ্তি)\D{0,15}\d+", "", t, flags=re.I)
    body = _HEADCOUNT.sub(" ", body)
    data = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", body)]
    if w and len(data) >= 8:
        return {"kind": kinds, "raw": data, "width": int(w.group(1))}
    return None


def _solve_chart(p):
    steps, figs = [], []
    if p["kind"] == ["bar"]:
        labs, vals = p["labels"], p["values"]
        hi = max(range(len(vals)), key=lambda i: vals[i])
        lo = min(range(len(vals)), key=lambda i: vals[i])
        steps = [Step("x-অক্ষে প্রতিটি বিষয়/শ্রেণি, y-অক্ষে তার মান নিই; সব স্তম্ভ সমান চওড়া, মাঝে সমান ফাঁক।",
                      "Put each item on the x-axis and its value on the y-axis; all bars the same width with equal gaps."),
                 Step(bn("স্তম্ভের উচ্চতা: " + ", ".join(f"{a} = {_f(v)}" for a, v in zip(labs, vals))),
                      "Bar heights: " + ", ".join(f"{a} = {_f(v)}" for a, v in zip(labs, vals))),
                 Step(bn(f"সবচেয়ে উঁচু স্তম্ভ {labs[hi]} ({_f(vals[hi])}), সবচেয়ে নিচু {labs[lo]} ({_f(vals[lo])}); মোট = {_f(sum(vals))}"),
                      f"Tallest bar: {labs[hi]} ({_f(vals[hi])}); shortest: {labs[lo]} ({_f(vals[lo])}); total = {_f(sum(vals))}")]
        fig = figures.bar(labs, vals, "স্তম্ভলেখ / Bar chart")
        en = f"Bar chart ready: highest {labs[hi]} ({_f(vals[hi])}), lowest {labs[lo]} ({_f(vals[lo])}), total {_f(sum(vals))} (see figure)"
        return Result("stats_chart", en, bn(f"স্তম্ভলেখ তৈরি: সর্বোচ্চ {labs[hi]} ({_f(vals[hi])}), সর্বনিম্ন {labs[lo]} ({_f(vals[lo])}), মোট {_f(sum(vals))} (ছবি দেখো)"),
                      steps, "স্কেল ঠিক করো যাতে সবচেয়ে বড় মানটি কাগজে ধরে।", "Choose a scale so the largest value fits on the page.",
                      vals, {"figure": fig, "table": [[a, _f(v)] for a, v in zip(labs, vals)]})
    if p["kind"] == ["pie"]:
        tot = sum(p["values"])
        for lab, v in zip(p["labels"], p["values"]):
            steps.append(Step(bn(f"{lab}: {_f(v)}/{_f(tot)} × 360° = {_f(360 * v / tot)}°"), f"{lab}: {_f(v)}/{_f(tot)} × 360° = {_f(360 * v / tot)}°"))
        fig = figures.pie(p["labels"], p["values"])
        angles = ", ".join(f"{lab} {_f(360 * v / tot)}°" for lab, v in zip(p["labels"], p["values"]))
        return Result("stats_chart", f"Pie chart angles: {angles} (see figure)", bn(f"পাই চিত্রের কোণ: {angles} (ছবি দেখো)"), [Step("প্রতিটি অংশের কোণ = (মান ÷ মোট) × 360°", "Angle of each part = (value ÷ total) × 360°")] + steps,
                      "কোণগুলোর যোগফল ৩৬০° হবে।", "The angles add up to 360°.", None, {"figure": fig})
    if "raw" in p:
        data, w = sorted(p["raw"]), p["width"]
        lo, hi = data[0], data[-1]
        rng = hi - lo
        k = math.ceil((rng + 1) / w) if rng % w == 0 else math.ceil(rng / w)
        start = int(lo)
        cls = [(start + i * w, start + (i + 1) * w - 1) for i in range(k)]
        if cls[-1][1] < hi:
            cls.append((cls[-1][1] + 1, cls[-1][1] + w)); k += 1
        fr = [sum(a <= v <= b for v in data) for a, b in cls]
        steps += [Step(bn(f"পরিসর = সর্বোচ্চ − সর্বনিম্ন + 1 = {_f(hi)} − {_f(lo)} + 1 = {_f(rng + 1)}"), f"Range = highest − lowest + 1 = {_f(hi)} − {_f(lo)} + 1 = {_f(rng + 1)}"),
                  Step(bn(f"শ্রেণিসংখ্যা = পরিসর ÷ শ্রেণি ব্যবধান = {_f(rng + 1)} ÷ {w} ≈ {k}"), f"Number of classes = range ÷ class interval = {_f(rng + 1)} ÷ {w} ≈ {k}"),
                  Step(bn("গণসংখ্যা সারণি: " + "; ".join(f"{_f(a)}-{_f(b)}: {f}" for (a, b), f in zip(cls, fr))), "Frequency table: " + "; ".join(f"{_f(a)}-{_f(b)}: {f}" for (a, b), f in zip(cls, fr)))]
        draw_cls = [(a - 0.5, b + 0.5) for a, b in cls]    # class boundaries for drawing
        steps.append(Step("আঁকার জন্য শ্রেণিসীমা ০.৫ করে বাড়িয়ে-কমিয়ে নিরবচ্ছিন্ন করি।", "For drawing, widen each class by 0.5 on both sides so the bars touch."))
    else:
        draw_cls, fr = [tuple(c) for c in p["classes"]], p["frequencies"]
        cls = draw_cls
        steps.append(Step(bn("সারণি: " + "; ".join(f"{_f(a)}-{_f(b)}: {_f(f)}" for (a, b), f in zip(cls, fr))), "Table: " + "; ".join(f"{_f(a)}-{_f(b)}: {_f(f)}" for (a, b), f in zip(cls, fr))))
    kinds = p["kind"]
    gap = cls[1][0] - cls[0][1] if len(cls) > 1 else 0
    if gap > 0 and "raw" not in p:  # 46-50, 51-55: the book first makes the classes continuous (45.5-50.5, ...)
        steps.append(Step(bn("অবিচ্ছিন্ন শ্রেণিসীমা: " + "; ".join(f"{_f(a - gap / 2)}-{_f(b + gap / 2)}" for a, b in cls)),
                          "Continuous class boundaries: " + "; ".join(f"{_f(a - gap / 2)}-{_f(b + gap / 2)}" for a, b in cls)))
    if "polygon" in kinds:
        mids = [(a + b) / 2 for a, b in cls]
        w = cls[1][0] - cls[0][0] if len(cls) > 1 else 0
        pts = [(mids[0] - w, 0)] + list(zip(mids, fr)) + [(mids[-1] + w, 0)]
        steps.append(Step(bn("বহুভুজের বিন্দু (মধ্যমান, গণসংখ্যা), দুই প্রান্তে আগের ও পরের শ্রেণির মধ্যমানে ০: " + ", ".join(f"({_f(x)}, {_f(y)})" for x, y in pts)),
                          "Polygon points (midpoint, frequency), with 0 at the midpoints before the first and after the last class: " + ", ".join(f"({_f(x)}, {_f(y)})" for x, y in pts)))
    if "histogram" in kinds:
        steps.append(Step("x-অক্ষে শ্রেণিসীমা, y-অক্ষে গণসংখ্যা নিয়ে প্রতিটি শ্রেণির জন্য আয়তক্ষেত্র আঁকি।", "Class limits on the x-axis, frequency on the y-axis; draw a rectangle for each class."))
        figs.append(figures.histogram(draw_cls, fr, "আয়তলেখ / Histogram", polygon="polygon" in kinds))
    elif "polygon" in kinds:
        steps.append(Step("প্রতিটি শ্রেণির মধ্যবিন্দু ও গণসংখ্যা নিয়ে বিন্দু বসাই; দুই প্রান্তে গণসংখ্যা ০ ধরে যোগ করি।", "Plot (midpoint, frequency) for each class, add a zero point at each end, and join them."))
        figs.append(figures.frequency_polygon(draw_cls, fr, "গণসংখ্যা বহুভুজ / Frequency polygon"))
    if "ogive" in kinds:
        cum, s = [], 0
        for f in fr:
            s += f; cum.append(s)
        steps.append(Step(bn("ক্রমযোজিত গণসংখ্যা: " + ", ".join(f"{_f(b)} পর্যন্ত {_f(c)}" for (_, b), c in zip(draw_cls, cum))), "Cumulative frequency: " + ", ".join(f"up to {_f(b)}: {_f(c)}" for (_, b), c in zip(draw_cls, cum))))
        steps.append(Step("শ্রেণির উচ্চসীমা ও ক্রমযোজিত গণসংখ্যা নিয়ে বিন্দু বসিয়ে মসৃণভাবে যোগ করলে অজিভ রেখা।", "Plot (upper limit, cumulative frequency) and join smoothly to get the ogive."))
        figs.append(figures.ogive(draw_cls, fr, "অজিভ রেখা / Ogive"))
    extra = {"table": [[f"{_f(a)}-{_f(b)}", _f(f)] for (a, b), f in zip(cls, fr)]}
    if figs:
        extra["figure"] = figs[0]
        if len(figs) > 1:
            extra["figures"] = figs
    what = [w for w in ("histogram", "polygon", "ogive") if w in kinds] or ["table"]
    names = {"histogram": ("আয়তলেখ", "histogram"), "polygon": ("গণসংখ্যা বহুভুজ", "frequency polygon"), "ogive": ("অজিভ", "ogive"), "table": ("গণসংখ্যা সারণি", "frequency table")}
    return Result("stats_chart", " and ".join(names[w][1] for w in what) + " ready (see table and figure)", bn(" ও ".join(names[w][0] for w in what) + " তৈরি (সারণি ও ছবি দেখো)"),
                  steps, "আগে সারণি বানাও, তারপর অক্ষে স্কেল ঠিক করো।", "Make the table first, then choose a scale for the axes.", fr, extra)


register(Solver("stats_chart", 17, "আয়তলেখ, গণসংখ্যা বহুভুজ, অজিভ, পাই চিত্র ও গণসংখ্যা সারণি", "Histogram, frequency polygon, ogive, pie chart and frequency table",
                {"kind": "list of histogram|polygon|ogive|pie|table", "classes": "[[lo, hi], ...]", "frequencies": "list", "raw": "raw data", "width": "class interval",
                 "labels": "for pie", "values": "for pie"}, _rec_chart, _solve_chart,
                ["Draw a histogram: 10-20: 5, 20-30: 8, 30-40: 12, 40-50: 6", "নিচের উপাত্তের অজিভ রেখা আঁক: শ্রেণি 0-10, 10-20, 20-30, 30-40; গণসংখ্যা 4, 7, 10, 5"]))
