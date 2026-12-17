"""Hybridization, molecular shape and bond angle (sp, sp², sp³, sp³d, sp³d²) for common molecules.

Everything comes from fixed, checked data (backend/data/hybridization.json): no AI, works offline.
Hybridization is not in the NCTB class 9-10 Chemistry book; it is HSC Chemistry 1st paper, chapter 3. Every answer
says so, and names the SSC chapters it builds on (ch 3 orbitals, ch 5 covalent bonds). A molecule that is not in the
data gets a plain "not covered" answer, never a guess.

The answer carries a picture (3D-style ball-and-stick drawing with the bond angle marked, plus the centre atom's
orbital boxes before and after mixing) and the frontend sim 'hybrid' (hybrid-lab.js) shows it rotating and mixing.
"""
import json
import math
import re
from html import escape
from pathlib import Path

from .base import Result, Solver, Step, register
from .chemistry import CHEM, ELEMENTS, SUB, bn
from .science import normalize
from .hybrid_gen import generate as _generate_molecule

DATA = json.loads((Path(__file__).resolve().parents[2] / "data" / "hybridization.json").read_text(encoding="utf-8"))
MOLS = {m["id"]: m for m in DATA["molecules"]}
BOOK = DATA["book"]
HYB_SUP = {"sp": "sp", "sp2": "sp²", "sp3": "sp³", "sp3d": "sp³d", "sp3d2": "sp³d²"}

# words that make a question about hybridization or shape (alone: 'সংকর ধাতু' is an alloy, so 'সংকর' alone is not enough)
STRONG = ("hybridi", "hybrid orbital", "সংকরণ", "সংকরায়ণ", "সংকরায়ন", "সংকরিত", "সংকর অরবিটাল", "সঙ্করণ", "bond angle", "বন্ধন কোণ",
          "বন্ধনকোণ", "vsepr", "molecular geometry", "আণবিক জ্যামিতি", "molecular shape", "আণবিক আকৃতি", "shape of the molecule", "অণুর আকৃতি")
WEAK = ("shape", "আকৃতি", "আকার", "geometry", "জ্যামিতি", "structure in space", "ত্রিমাত্রিক", "3d")
EVERYDAY = {"water", "পানি"}   # 'water' in a physics question is not the H2O molecule unless it says molecule
MOLECULE_WORDS = ("molecule", "অণু", "অনু")
SP_RE = re.compile(r"(?<![a-z])sp\s*(?:[23²³](?:\s*d\s*[2²]?)?)?(?![a-z])", re.I)

# formula as students type it -> molecule id
FORMULA_KEYS = {"becl2": "BeCl2", "co2": "CO2", "c2h2": "C2H2", "hcn": "HCN", "bf3": "BF3", "c2h4": "C2H4", "ch4": "CH4", "ccl4": "CCl4",
                "c2h6": "C2H6", "nh3": "NH3", "nh4+": "NH4+", "nh4": "NH4+", "h2o": "H2O", "pcl5": "PCl5", "sf6": "SF6"}
_FORMULA_RE = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(sorted((re.escape(k) for k in FORMULA_KEYS), key=len, reverse=True)) + r")(?![A-Za-z0-9])", re.I)
_ANY_FORMULA = re.compile(r"(?<![A-Za-z])((?:[A-Z][a-z]?\d*){2,}[+-]?)(?![a-z])")
SYMBOLS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh
Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Pt Au Hg Tl Pb Bi Po At Rn U""".split())
SUPS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def _names():
    out = []
    for m in DATA["molecules"]:
        for n in m["names"]:
            out.append((n.lower(), m["id"]))
    return sorted(out, key=lambda x: -len(x[0]))


NAMES = _names()


def find_molecule(text: str):
    """(molecule id or None, unknown formula or None)"""
    t = normalize(text).translate(SUB).replace("⁺", "+")
    low = t.lower()
    m = _FORMULA_RE.search(t)
    if m:
        return FORMULA_KEYS[m.group(1).lower()], None
    for name, mid in NAMES:
        pat = (r"(?<![a-z])" + re.escape(name) + r"(?![a-z])") if name.isascii() else re.escape(name)
        if re.search(pat, low):
            return mid, None
    for f in _ANY_FORMULA.findall(t):
        els = re.findall(r"[A-Z][a-z]?", f)
        if all(e in SYMBOLS for e in els) and (re.search(r"\d", f) or len(set(els)) > 1):
            gen = _generate_molecule(f)  # any single-centre molecule: VSEPR-generated, same sim flow
            if gen:
                # never replace a hand-drawn textbook molecule with a generated one
                MOLS.setdefault(gen["id"], gen)
                return gen["id"], None
            return None, f
    return None, None


def _rec_hybrid(text: str):
    t = normalize(text)
    strong = any(w in t.lower() for w in STRONG) or bool(SP_RE.search(t))
    mid, unknown = find_molecule(text)
    if strong:
        return {"molecule": mid or "", "unknown": "" if mid else unknown or ""}
    # 'CH4 এর আকৃতি কেমন?', 'shape of NH3', 'H2O এর কোণ কত'
    if mid and any(w in t.lower() for w in WEAK):
        low = t.lower()
        if mid == "H2O" and not _FORMULA_RE.search(t.translate(SUB)) and any(w in low for w in EVERYDAY) and not any(w in low for w in MOLECULE_WORDS):
            return None
        return {"molecule": mid, "unknown": ""}
    return None


# ---------------------------------------------------------------- 3D picture

COLORS = {"H": "#f8fafc", "C": "#3f3f46", "N": "#2563eb", "O": "#dc2626", "F": "#65a30d", "Cl": "#16a34a", "B": "#db2777", "Be": "#ca8a04",
          "P": "#ea580c", "S": "#eab308"}
RADII = {"H": 10}


def project(p, yaw=35.0, pitch=18.0):
    x, y, z = p
    cy_, sy_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    x1, z1 = x * cy_ + z * sy_, -x * sy_ + z * cy_
    cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    y2, z2 = y * cp - z1 * sp_, y * sp_ + z1 * cp
    k = 4.5 / (4.5 - z2)
    return x1 * k, y2 * k, z2, k


def _norm(v):
    n = math.sqrt(sum(a * a for a in v)) or 1
    return [a / n for a in v]


def bond_angle(m, at=None) -> float:
    a, c, b = at or m["angle_at"]
    P = [x[1:] for x in m["atoms"]]
    u = _norm([P[a][i] - P[c][i] for i in range(3)])
    v = _norm([P[b][i] - P[c][i] for i in range(3)])
    return math.degrees(math.acos(max(-1, min(1, sum(u[i] * v[i] for i in range(3))))))


def svg_molecule(m) -> str:
    W, H = 440, 405
    pts = [project(a[1:]) for a in m["atoms"]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    S = min(92, 170 / max(max(xs) - min(xs), 0.5), 175 / max(max(ys) - min(ys), 0.5))   # fit between the title and the boxes
    cx, cy = 220 - S * (max(xs) + min(xs)) / 2, 160 + S * (max(ys) + min(ys)) / 2
    scr = [(cx + p[0] * S, cy - p[1] * S, p[2], p[3]) for p in pts]
    defs = "".join(f'<radialGradient id="hb-{el}" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff" stop-opacity=".85"/>'
                   f'<stop offset=".35" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity=".95"/></radialGradient>'
                   for el, c in COLORS.items())
    items = []
    for i, j, order in m["bonds"]:
        (x1, y1, z1, _), (x2, y2, z2, _) = scr[i], scr[j]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        px, py = -dy / L, dx / L
        lines = []
        for k in range(order):
            off = (k - (order - 1) / 2) * 6
            lines.append(f'<line x1="{x1 + px * off:.1f}" y1="{y1 + py * off:.1f}" x2="{x2 + px * off:.1f}" y2="{y2 + py * off:.1f}" '
                         f'stroke="#64748b" stroke-width="{4 if order == 1 else 3}" stroke-linecap="round"/>')
        items.append(((z1 + z2) / 2 - 0.01, "".join(lines)))
    for c, dx_, dy_, dz_ in m["lone"]:
        tip = project([m["atoms"][c][1] + dx_ * 0.75, m["atoms"][c][2] + dy_ * 0.75, m["atoms"][c][3] + dz_ * 0.75])
        x0, y0 = scr[c][0], scr[c][1]
        tx, ty = cx + tip[0] * S, cy - tip[1] * S
        mx, my = (x0 + tx) / 2, (y0 + ty) / 2
        L = math.hypot(tx - x0, ty - y0)
        ang = math.degrees(math.atan2(ty - y0, tx - x0))
        rx = max(L / 2 + 6, 15)
        g = (f'<g transform="translate({mx:.1f} {my:.1f}) rotate({ang:.1f})"><ellipse rx="{rx:.1f}" ry="15" fill="#c4b5fd" fill-opacity=".55" stroke="#7c3aed" stroke-width="1.2"/>'
             f'<circle cx="{rx * 0.35:.1f}" cy="-5" r="3" fill="#5b21b6"/><circle cx="{rx * 0.35:.1f}" cy="5" r="3" fill="#5b21b6"/></g>')
        items.append((tip[2], g))
    for i, a in enumerate(m["atoms"]):
        x, y, z, k = scr[i]
        r = RADII.get(a[0], 17 if i not in m["centers"] else 19) * k
        fg = "#111827" if a[0] in ("H", "S", "Be", "F") else "#fff"
        items.append((z, f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#hb-{a[0]})" stroke="#1f2937" stroke-opacity=".35"/>'
                         f'<text x="{x:.1f}" y="{y + 4.5:.1f}" font-size="{12 if len(a[0]) == 1 else 11}" font-weight="700" text-anchor="middle" fill="{fg}">{escape(a[0])}</text>'))
    items.sort(key=lambda t: t[0])
    arcs = [_arc(m, m["angle_at"], f'{_fmt(m["angle"])}°', scr, cx, cy, S, "#b45309")]
    if m.get("angle2"):
        arcs.append(_arc(m, m["angle2_at"], f'{_fmt(m["angle2"])}°', scr, cx, cy, S, "#0f766e"))
    head = f'{m["formula"]} · {HYB_SUP[m["hybrid"]]} · {_fmt(m["angle"])}°' + (f' ও {_fmt(m["angle2"])}°' if m.get("angle2") else "")
    sub = f'{m["shape_bn"].split(" (")[0]} / {m["shape_en"].split(" (")[0]}'
    parts = [f'<rect width="{W}" height="{H}" fill="#fffbf0"/><defs>{defs}</defs>',
             f'<text x="{W / 2}" y="24" font-size="16" font-weight="700" text-anchor="middle" fill="#0f3a3b">{escape(head)}</text>',
             f'<text x="{W / 2}" y="43" font-size="13" text-anchor="middle" fill="#174f50">{escape(sub)}</text>',
             "".join(s for _, s in items), "".join(arcs)]
    if m["lone"]:
        parts.append(f'<text x="14" y="276" font-size="11.5" fill="#6d28d9">● ● মুক্তজোড় ইলেকট্রন / lone pair</text>')
    parts.append(_boxes(m, 300))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" '
            f'aria-label="{escape(m["formula"])} {escape(m["shape_en"])}, bond angle {escape(_fmt(m["angle"]))} degrees">{"".join(parts)}</svg>')


def _fmt(a):
    return f"{a:g}"


def _arc(m, at, label, scr, cx, cy, S, color):
    a, c, b = at
    P = [x[1:] for x in m["atoms"]]
    u = _norm([P[a][i] - P[c][i] for i in range(3)])
    v = _norm([P[b][i] - P[c][i] for i in range(3)])
    r = 0.42
    pts = []
    for k in range(21):
        t = k / 20
        w = _norm([u[i] * (1 - t) + v[i] * t for i in range(3)]) if abs(sum(u[i] * v[i] for i in range(3)) + 1) > 1e-6 else \
            _norm([u[0] * math.cos(math.pi * t), math.sin(math.pi * t), u[2] * math.cos(math.pi * t)])
        p = project([P[c][i] + w[i] * r for i in range(3)])
        pts.append((cx + p[0] * S, cy - p[1] * S))
    mid = pts[10]
    lx, ly = scr[c][0] + (mid[0] - scr[c][0]) * 2.1, scr[c][1] + (mid[1] - scr[c][1]) * 2.1
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2" stroke-dasharray="4 3"/>'
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" font-size="13" font-weight="700" text-anchor="middle" fill="{color}" '
            f'paint-order="stroke" stroke="#fffbf0" stroke-width="4">{escape(label)}</text>')


def _boxes(m, y0):
    rows = [("মূল / ground", m["boxes"]["ground"]), ("উত্তেজিত / excited", m["boxes"]["excited"]), ("সংকরিত / hybrid", m["boxes"]["hybrid"])]
    rows = [r for r in rows if r[1]]
    out = [f'<text x="14" y="{y0 - 4}" font-size="12" font-weight="700" fill="#0f3a3b">{escape(m["center"])} এর যোজ্যতা অরবিটাল / valence orbitals of {escape(m["center"])}</text>']
    for k, (lab, boxes) in enumerate(rows):
        y = y0 + 6 + k * 33
        out.append(f'<text x="14" y="{y + 17}" font-size="11.5" fill="#334155">{escape(lab)}</text>')
        x = 150
        for name, n in boxes:
            hyb = name.startswith("sp")
            fill = "#fef3c7" if hyb else "#ffffff"
            out.append(f'<rect x="{x}" y="{y}" width="34" height="22" rx="3" fill="{fill}" stroke="{"#b45309" if hyb else "#64748b"}"/>')
            arrows = "↑↓" if n == 2 else "↑" if n == 1 else ""
            out.append(f'<text x="{x + 17}" y="{y + 16}" font-size="13" font-weight="700" text-anchor="middle" fill="#1d4ed8">{arrows}</text>')
            out.append(f'<text x="{x + 17}" y="{y + 31}" font-size="8.5" text-anchor="middle" fill="#475569">{escape(name)}</text>')
            x += 38
    return "".join(out)


# ---------------------------------------------------------------- solve

def _covered_list() -> str:
    return ", ".join(m["formula"] for m in DATA["molecules"])


def _general() -> Result:
    H = DATA["hybrids"]
    steps = [Step(BOOK["ssc_note_bn"], BOOK["ssc_note_en"]),
             Step("সংকরণ: একটি পরমাণুর কাছাকাছি শক্তির ভিন্ন অরবিটাল (s, p, d) মিশে সমান শক্তি ও আকারের নতুন অরবিটাল তৈরি হওয়া। যতগুলো অরবিটাল মেশে, ততগুলো সংকর অরবিটাল হয়।",
                  "Hybridization: orbitals of nearly equal energy on one atom (s, p, d) mix into the same number of new, equal orbitals.")]
    for k, h in H.items():
        mix_bn = f"{h['s']}টি s + {h['p']}টি p" + (f" + {h['d']}টি d" if h["d"] else "")
        mix_en = f"{h['s']} s + {h['p']} p" + (f" + {h['d']} d" if h["d"] else "")
        steps.append(Step(bn(f"{HYB_SUP[k]}: {mix_bn} → {h['n']}টি অরবিটাল; আকৃতি {h['shape_bn']}; কোণ {h['angle']}"),
                          f"{HYB_SUP[k]}: {mix_en} → {h['n']} orbitals; {h['shape_en']}; {h['angle'].replace('ও', 'and')}"))
    steps.append(Step("নিচের সিমুলেশনে অণু বেছে নাও: অরবিটাল মেশা, আকৃতি আর বন্ধন কোণ ঘুরিয়ে দেখো।",
                      "Pick a molecule in the simulation below to see the orbitals mix, and turn the shape to see the bond angle."))
    return Result("chem_hybrid", "sp: linear 180° · sp²: trigonal planar 120° · sp³: tetrahedral 109.5° (see the steps)",
                  bn("sp: সরলরৈখিক 180° · sp²: ত্রিকোণীয় সমতলীয় 120° · sp³: চতুস্তলকীয় 109.5° (ধাপগুলো দেখো)"), steps,
                  "কতগুলো অরবিটাল মিশছে গুনে দেখো: 2টি হলে sp, 3টি হলে sp², 4টি হলে sp³।",
                  "Count the orbitals that mix: 2 gives sp, 3 gives sp², 4 gives sp³.", None,
                  {"subject": CHEM, "hybrid": {"molecule": "CH4"}, "source_override": _hsc_source()})


def _hsc_source() -> dict:
    return {"id": None, "book": BOOK["hsc_book_bn"], "book_en": BOOK["hsc_book_en"], "class": "11-12", "chapter_no": BOOK["hsc_chapter_no"], "chapter": BOOK["hsc_chapter_bn"],
            "chapter_en": BOOK["hsc_chapter_en"], "page": None, "verified": False, "excerpt": None,
            "note": BOOK["ssc_note_bn"], "note_en": BOOK["ssc_note_en"]}


def _not_covered(f: str) -> Result:
    en = (f"{f}: its hybridization is not in Bondhu's checked list yet, so I won't guess. Covered: {_covered_list()}.")
    bn_ = (f"{f} এর সংকরণ এখনো বন্ধুর যাচাই করা তালিকায় নেই, তাই আন্দাজে বলছি না। যেগুলো আছে: {_covered_list()}।")
    steps = [Step(BOOK["ssc_note_bn"], BOOK["ssc_note_en"]),
             Step("নিজে বের করার নিয়ম: কেন্দ্রীয় পরমাণুর σ বন্ধন + মুক্তজোড় গোনো। 2 হলে sp, 3 হলে sp², 4 হলে sp³, 5 হলে sp³d, 6 হলে sp³d²।",
                  "To work it out: count σ bonds + lone pairs on the central atom. 2 → sp, 3 → sp², 4 → sp³, 5 → sp³d, 6 → sp³d².")]
    return Result("chem_hybrid", en, bn(bn_), steps, "শিক্ষককে বা HSC বইয়ের অধ্যায় ৩ মিলিয়ে দেখো।",
                  "Check with your teacher or HSC Chemistry 1st paper, chapter 3.", None,
                  {"subject": CHEM, "covered": False, "source_override": _hsc_source()})


def _solve_hybrid(p: dict) -> Result:
    mid = p.get("molecule") or ""
    if not mid:
        return _not_covered(p["unknown"]) if p.get("unknown") else _general()
    m = MOLS[mid]
    h = DATA["hybrids"][m["hybrid"]]
    hy = HYB_SUP[m["hybrid"]]
    z = ELEMENTS.get(m["center"], (0,))[0]
    many = len(m["centers"]) > 1
    who_bn = "প্রতিটি C" if many else m["center"]
    who_en = "each C" if many else m["center"]
    steps = [Step(BOOK["ssc_note_bn"], BOOK["ssc_note_en"])]
    g = " ".join(f"{b[0]}{str(b[1]).translate(SUPS)}" for b in _merge(m["boxes"]["ground"]))
    line_bn = f"{m['center']} (পারমাণবিক সংখ্যা {z}): যোজ্যতা স্তর {g}"
    line_en = f"{m['center']} (atomic number {z}): valence shell {g}"
    if m["boxes"]["excited"]:
        e = " ".join(f"{b[0]}{str(b[1]).translate(SUPS)}" for b in _merge(m["boxes"]["excited"]))
        line_bn += f" → উত্তেজিত অবস্থা {e} (একটি ইলেকট্রন উপরের অরবিটালে যায়)"
        line_en += f" → excited state {e} (one electron moves up)"
    steps.append(Step(bn(line_bn), line_en))
    steps.append(Step(bn(m["mix_bn"]), m["mix_en"]))
    sb = f"σ বন্ধন {m['sigma']}টি" + (f", π বন্ধন {m['pi']}টি" if m["pi"] else "") + (f"; {m['center']} এ মুক্তজোড় {m['lone_pairs']}টি" if m["lone_pairs"] else "; মুক্তজোড় নেই")
    se = f"{m['sigma']} σ bond(s)" + (f", {m['pi']} π bond(s)" if m["pi"] else "") + (f"; {m['lone_pairs']} lone pair(s) on {m['center']}" if m["lone_pairs"] else "; no lone pair")
    steps.append(Step(bn(sb), se))
    steps.append(Step(bn(m["why_bn"]), m["why_en"]))
    steps.append(Step(bn(f"সংকরণ {hy} → s চরিত্র {h['pct_s']:g}%। আদর্শ {hy} কোণ {h['angle']}।"),
                      f"{hy} has {h['pct_s']:g}% s character; the ideal {hy} angle is {h['angle'].replace('ও', 'and')}."))
    if m.get("in_ssc"):
        steps.append(Step(f"এই অণুর ডট-ক্রস চিত্র SSC রসায়ন অধ্যায় ৫ এ আছে: '{m['formula']} এর ডট ক্রস চিত্র' লিখে দেখো।",
                          f"The dot-and-cross diagram of this molecule is in SSC Chemistry chapter 5: ask 'dot and cross diagram of {m['formula']}'."))
    steps.append(Step("ছবিতে বন্ধন কোণ দাগ দেওয়া আছে; নিচের সিমুলেশনে টেনে অণুটি ঘোরাও আর 'চালাও' চাপলে অরবিটাল মেশা দেখবে।",
                      "The picture marks the bond angle; in the simulation below, drag to turn the molecule and press Play to watch the orbitals mix."))
    shape_bn, shape_en = m["shape_bn"], m["shape_en"]
    en = f"{m['formula']}, {m['name_en']}: {who_en} is {hy} hybridized; shape {shape_en}; {m['angle_label']} bond angle {m['angle_text'].split(' / ')[-1]}"
    bn_ = f"{m['formula']}, {m['name_bn']}: {who_bn} এর সংকরণ {hy}; আকৃতি {shape_bn}; {m['angle_label']} বন্ধন কোণ {m['angle_text'].split(' / ')[0]}"
    fig = {"type": "svg", "svg": svg_molecule(m), "tables": []}
    hint_bn = f"{who_bn} এর σ বন্ধন + মুক্তজোড় গোনো: {h['n']}টি হলে {hy}।"
    hint_en = "Count σ bonds + lone pairs on the central atom: 2 → sp, 3 → sp², 4 → sp³."
    return Result("chem_hybrid", en, bn(bn_), steps, bn(hint_bn), hint_en,
                  {"hybrid": m["hybrid"], "shape": m["shape_en"], "angle": m["angle"]},
                  {"subject": CHEM, "figure": fig, "hybrid": {"molecule": mid}, "source_override": _hsc_source()})


def _merge(boxes):
    """['2p',1],['2p',1],['2p',0] -> [('2p', 2)] style totals for the configuration line"""
    out = {}
    for name, n in boxes:
        out[name] = out.get(name, 0) + n
    return [(k, v) for k, v in out.items()]


register(Solver("chem_hybrid", 5, "সংকরণ, আণবিক আকৃতি ও বন্ধন কোণ (HSC, SSC বইয়ের বাইরে)", "Hybridization, molecular shape and bond angle (HSC, beyond the SSC book)",
                {"molecule": "formula such as CH4, NH3, H2O, C2H4"}, _rec_hybrid, _solve_hybrid,
                ["CH4 এর সংকরণ ও আকৃতি কী?", "What is the bond angle in NH3?", "C2H4 এ কার্বনের সংকরণ কী?"], CHEM))
