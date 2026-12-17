"""Small, dependency-free SVG charts for graphs and statistics, sized for a phone screen.
Every chart comes with the table it was drawn from, so the frontend can show either."""
import math
from html import escape

W, H, PAD = 480, 360, 44
COLORS = ["#2563eb", "#dc2626", "#16a34a", "#9333ea", "#ea580c", "#0891b2", "#ca8a04", "#db2777"]


def _nice(lo, hi, n=8):
    if hi - lo < 1e-9:
        hi = lo + 1
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=raw)
    a = math.floor(lo / step) * step
    b = math.ceil(hi / step) * step
    return a, b, step


def _lab(v):
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else f"{v:.2f}".rstrip("0").rstrip(".")


class Plot:
    def __init__(self, xr, yr, title="", xlabel="x", ylabel="y", through_origin=False):
        self.x0, self.x1, self.xs = _nice(*xr)
        self.y0, self.y1, self.ys = _nice(*yr)
        self.parts, self.title, self.xlabel, self.ylabel = [], title, xlabel, ylabel
        self.origin = through_origin

    def X(self, x):
        return PAD + (x - self.x0) / (self.x1 - self.x0) * (W - 2 * PAD)

    def Y(self, y):
        return H - PAD - (y - self.y0) / (self.y1 - self.y0) * (H - 2 * PAD)

    def grid(self):
        g = []
        v = self.x0
        while v <= self.x1 + 1e-9:
            x = self.X(v)
            g.append(f'<line x1="{x:.1f}" y1="{PAD}" x2="{x:.1f}" y2="{H - PAD}" stroke="#e5e7eb"/>')
            g.append(f'<text x="{x:.1f}" y="{H - PAD + 16}" font-size="11" text-anchor="middle" fill="#374151">{_lab(v)}</text>')
            v += self.xs
        v = self.y0
        while v <= self.y1 + 1e-9:
            y = self.Y(v)
            g.append(f'<line x1="{PAD}" y1="{y:.1f}" x2="{W - PAD}" y2="{y:.1f}" stroke="#e5e7eb"/>')
            g.append(f'<text x="{PAD - 6}" y="{y + 4:.1f}" font-size="11" text-anchor="end" fill="#374151">{_lab(v)}</text>')
            v += self.ys
        ax = self.X(0) if self.x0 <= 0 <= self.x1 else PAD
        ay = self.Y(0) if self.y0 <= 0 <= self.y1 else H - PAD
        g.append(f'<line x1="{PAD}" y1="{ay:.1f}" x2="{W - PAD}" y2="{ay:.1f}" stroke="#111827" stroke-width="1.5"/>')
        g.append(f'<line x1="{ax:.1f}" y1="{PAD}" x2="{ax:.1f}" y2="{H - PAD}" stroke="#111827" stroke-width="1.5"/>')
        g.append(f'<text x="{W - 6}" y="{ay - 6:.1f}" font-size="12" text-anchor="end" fill="#111827">{escape(self.xlabel)}</text>')
        g.append(f'<text x="{ax + 4:.1f}" y="{PAD - 8}" font-size="12" fill="#111827">{escape(self.ylabel)}</text>')
        self.parts = g + self.parts

    def line(self, pts, color, width=2, dash=None):
        d = " ".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in pts)
        self.parts.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def dots(self, pts, color, label=False):
        for x, y in pts:
            self.parts.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="3.5" fill="{color}"/>')
            if label:
                self.parts.append(f'<text x="{self.X(x) + 5:.1f}" y="{self.Y(y) - 6:.1f}" font-size="10" fill="{color}">({_lab(x)}, {_lab(y)})</text>')

    def rect(self, x0, x1, y, color):
        self.parts.append(f'<rect x="{self.X(x0):.1f}" y="{self.Y(y):.1f}" width="{self.X(x1) - self.X(x0):.1f}" height="{self.Y(self.y0) - self.Y(y):.1f}" '
                          f'fill="{color}" fill-opacity="0.35" stroke="{color}"/>')

    def text(self, x, y, s, color="#111827"):
        self.parts.append(f'<text x="{self.X(x):.1f}" y="{self.Y(y):.1f}" font-size="11" fill="{color}">{escape(s)}</text>')

    def legend(self, items):
        for i, (name, color) in enumerate(items):
            y = PAD + 4 + i * 16
            self.parts.append(f'<rect x="{W - PAD - 150}" y="{y}" width="10" height="10" fill="{color}"/>'
                              f'<text x="{W - PAD - 135}" y="{y + 9}" font-size="11" fill="#111827">{escape(name)}</text>')

    def svg(self):
        self.grid()
        t = f'<text x="{W / 2}" y="20" font-size="14" font-weight="600" text-anchor="middle" fill="#111827">{escape(self.title)}</text>' if self.title else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(self.title)}">'
                f'<rect width="{W}" height="{H}" fill="white"/>{t}{"".join(self.parts)}</svg>')


def function_graph(funcs, xr=(-4, 4), title="", points_per=9, marks=()):
    """funcs: list of (label, callable). Returns svg and the table of points (as printed in an exercise book)."""
    xs = [xr[0] + i * (xr[1] - xr[0]) / (points_per - 1) for i in range(points_per)]
    fine = [xr[0] + i * (xr[1] - xr[0]) / 120 for i in range(121)]
    tables, ys_all = [], []
    curves = []
    for label, f in funcs:
        pts = []
        for x in fine:
            try:
                y = float(f(x))
                if math.isfinite(y):
                    pts.append((x, y))
            except (ZeroDivisionError, ValueError, OverflowError):
                pass
        table = []
        for x in xs:
            try:
                table.append((x, float(f(x))))
            except (ZeroDivisionError, ValueError):
                pass
        tables.append({"label": label, "points": [[_lab(a), _lab(b)] for a, b in table]})
        curves.append((label, pts, table))
        ys_all += [y for _, y in table]
    lo, hi = min(ys_all + [0]), max(ys_all + [0])
    p = Plot(xr, (lo, hi), title)
    for i, (label, pts, table) in enumerate(curves):
        c = COLORS[i % len(COLORS)]
        clip = [(x, y) for x, y in pts if p.y0 - 1e-9 <= y <= p.y1 + 1e-9]
        p.line(clip, c)
        p.dots(table, c)
    for (x, y, s) in marks:
        p.dots([(x, y)], "#111827", label=True)
    p.legend([(lab, COLORS[i % len(COLORS)]) for i, (lab, _, _) in enumerate(curves)])
    return {"type": "svg", "svg": p.svg(), "tables": tables}


def histogram(classes, freqs, title="Histogram", polygon=False, ylabel="f", xlabel="class"):
    lo, hi = classes[0][0], classes[-1][1]
    width = classes[0][1] - classes[0][0]
    p = Plot((lo - (width if polygon else 0), hi + (width if polygon else 0)), (0, max(freqs)), title, xlabel, ylabel)
    for (a, b), f in zip(classes, freqs):
        p.rect(a, b, f, COLORS[0])
    if polygon:
        mids = [((a + b) / 2, f) for (a, b), f in zip(classes, freqs)]
        pts = [(lo - width / 2, 0)] + mids + [(hi + width / 2, 0)]
        p.line(pts, COLORS[1])
        p.dots(mids, COLORS[1])
    return {"type": "svg", "svg": p.svg(), "tables": [{"label": "class, f", "points": [[f"{_lab(a)}-{_lab(b)}", _lab(f)] for (a, b), f in zip(classes, freqs)]}]}


def frequency_polygon(classes, freqs, title="Frequency polygon"):
    width = classes[0][1] - classes[0][0]
    mids = [((a + b) / 2, f) for (a, b), f in zip(classes, freqs)]
    pts = [(classes[0][0] - width / 2, 0)] + mids + [(classes[-1][1] + width / 2, 0)]
    p = Plot((pts[0][0], pts[-1][0]), (0, max(freqs)), title, "midpoint", "f")
    p.line(pts, COLORS[1]); p.dots(pts, COLORS[1])
    return {"type": "svg", "svg": p.svg(), "tables": [{"label": "midpoint, f", "points": [[_lab(x), _lab(y)] for x, y in pts]}]}


def ogive(classes, freqs, title="Ogive (cumulative frequency)"):
    cum, s = [], 0
    for f in freqs:
        s += f; cum.append(s)
    pts = [(classes[0][0], 0)] + [(b, c) for (_, b), c in zip(classes, cum)]
    p = Plot((classes[0][0], classes[-1][1]), (0, cum[-1]), title, "upper class limit", "cf")
    p.line(pts, COLORS[2]); p.dots(pts, COLORS[2])
    return {"type": "svg", "svg": p.svg(), "tables": [{"label": "upper limit, cumulative f", "points": [[_lab(x), _lab(y)] for x, y in pts]}]}


def bar(labels, values, title="Bar chart", ylabel="value"):
    """Vertical bar chart: one bar per category, value written on top, category under it."""
    n = len(values)
    y0, y1, ys = _nice(0, max(values) if max(values) > 0 else 1, 6)
    left, right, top, bottom = PAD + 8, W - 16, PAD, H - PAD - 8
    slot = (right - left) / n
    def Y(v):
        return bottom - (v - y0) / (y1 - y0) * (bottom - top)
    parts = []
    v = y0
    while v <= y1 + 1e-9:
        parts.append(f'<line x1="{left}" y1="{Y(v):.1f}" x2="{right}" y2="{Y(v):.1f}" stroke="#e5e7eb"/>'
                     f'<text x="{left - 6}" y="{Y(v) + 4:.1f}" font-size="11" text-anchor="end" fill="#374151">{_lab(v)}</text>')
        v += ys
    rows = []
    for i, (lab, val) in enumerate(zip(labels, values)):
        x = left + i * slot + slot * 0.18
        w = slot * 0.64
        c = COLORS[i % len(COLORS)]
        parts.append(f'<rect x="{x:.1f}" y="{Y(val):.1f}" width="{w:.1f}" height="{bottom - Y(val):.1f}" fill="{c}" fill-opacity="0.8"/>'
                     f'<text x="{x + w / 2:.1f}" y="{Y(val) - 5:.1f}" font-size="11" text-anchor="middle" fill="#111827">{_lab(val)}</text>'
                     f'<text x="{x + w / 2:.1f}" y="{bottom + 16}" font-size="11" text-anchor="middle" fill="#111827">{escape(str(lab))}</text>')
        rows.append([str(lab), _lab(val)])
    parts.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#111827" stroke-width="1.5"/>'
                 f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#111827" stroke-width="1.5"/>'
                 f'<text x="{left + 4}" y="{top - 8}" font-size="12" fill="#111827">{escape(ylabel)}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(title)}"><rect width="{W}" height="{H}" fill="white"/>'
           f'<text x="{W / 2}" y="20" font-size="14" font-weight="600" text-anchor="middle">{escape(title)}</text>{"".join(parts)}</svg>')
    return {"type": "svg", "svg": svg, "tables": [{"label": "item, value", "points": rows}]}


def pie(labels, values, title="Pie chart"):
    total = sum(values)
    cx, cy, r = W / 2 - 60, H / 2 + 10, 120
    parts, a0 = [], -math.pi / 2
    rows = []
    for i, (lab, v) in enumerate(zip(labels, values)):
        ang = 2 * math.pi * v / total
        a1 = a0 + ang
        large = 1 if ang > math.pi else 0
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        c = COLORS[i % len(COLORS)]
        parts.append(f'<path d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{r},{r} 0 {large} 1 {x1:.1f},{y1:.1f} Z" fill="{c}" stroke="white"/>')
        deg = 360 * v / total
        parts.append(f'<rect x="{W - 170}" y="{60 + i * 18}" width="10" height="10" fill="{c}"/><text x="{W - 155}" y="{69 + i * 18}" font-size="11">{escape(str(lab))}: {_lab(deg)}°</text>')
        rows.append([str(lab), _lab(v), _lab(deg)])
        a0 = a1
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{escape(title)}"><rect width="{W}" height="{H}" fill="white"/>'
           f'<text x="{W / 2}" y="20" font-size="14" font-weight="600" text-anchor="middle">{escape(title)}</text>{"".join(parts)}</svg>')
    return {"type": "svg", "svg": svg, "tables": [{"label": "item, value, angle°", "points": rows}]}


def venn_diagram(only_a, both, only_b, neither=None, total=None, a_total=None, b_total=None, title="Venn Diagram (ভেনচিত্র)"):
    """Draw an interactive-ready 2-set SVG Venn diagram with region values and summary table."""
    a_tot = a_total if a_total is not None else only_a + both
    b_tot = b_total if b_total is not None else only_b + both
    union = only_a + both + only_b
    u_lbl = f"U = {_lab(total)}" if total is not None else f"A ∪ B = {_lab(union)}"
    neither_svg = (
        f'<text x="478" y="294" font-size="13" font-weight="600" fill="#475569" text-anchor="end">Neither (কোনোটিই নয়): {_lab(neither)}</text>'
        if neither is not None else ""
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 320" width="100%" role="img" aria-label="{escape(title)}">'
        f'<rect width="520" height="320" rx="12" fill="#ffffff"/>'
        f'<text x="260" y="24" font-size="14" font-weight="700" fill="#0f172a" text-anchor="middle">{escape(title)}</text>'
        f'<rect x="24" y="38" width="472" height="266" rx="10" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.5"/>'
        f'<text x="40" y="60" font-size="13" font-weight="700" fill="#334155">{escape(u_lbl)}</text>'
        f'<circle cx="195" cy="174" r="92" fill="#2563eb" fill-opacity="0.16" stroke="#2563eb" stroke-width="2.2"/>'
        f'<circle cx="325" cy="174" r="92" fill="#0d9488" fill-opacity="0.16" stroke="#0d9488" stroke-width="2.2"/>'
        f'<text x="145" y="96" font-size="13" font-weight="700" fill="#1d4ed8" text-anchor="middle">A ({_lab(a_tot)})</text>'
        f'<text x="375" y="96" font-size="13" font-weight="700" fill="#0f766e" text-anchor="middle">B ({_lab(b_tot)})</text>'
        f'<text x="148" y="168" font-size="22" font-weight="800" fill="#1e3a8a" text-anchor="middle">{_lab(only_a)}</text>'
        f'<text x="148" y="188" font-size="11" fill="#1e40af" text-anchor="middle">Only A</text>'
        f'<text x="260" y="168" font-size="22" font-weight="800" fill="#0f172a" text-anchor="middle">{_lab(both)}</text>'
        f'<text x="260" y="188" font-size="11" fill="#334155" text-anchor="middle">A ∩ B</text>'
        f'<text x="372" y="168" font-size="22" font-weight="800" fill="#115e59" text-anchor="middle">{_lab(only_b)}</text>'
        f'<text x="372" y="188" font-size="11" fill="#0f766e" text-anchor="middle">Only B</text>'
        f'{neither_svg}'
        f'</svg>'
    )
    rows = [
        ["Only A (শুধু প্রথমটি)", _lab(only_a)],
        ["Both A ∩ B (উভয়)", _lab(both)],
        ["Only B (শুধু দ্বিতীয়টি)", _lab(only_b)],
        ["At least one A ∪ B (অন্তত একটি)", _lab(union)],
    ]
    if neither is not None:
        rows.append(["Neither (কোনোটিই নয়)", _lab(neither)])
    return {"type": "svg", "svg": svg, "tables": [{"label": "Region, Count", "points": rows}]}
