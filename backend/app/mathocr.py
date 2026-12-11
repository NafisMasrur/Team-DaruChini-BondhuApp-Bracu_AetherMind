"""Read printed textbook math with pix2tex (a local math-OCR model), and the Bangla words around it with Tesseract.

pix2tex reads a picture of math into LaTeX and copes with stacked fractions, powers and roots, but it turns
Bangla words into nonsense. So each text line is cut into pieces first: Tesseract finds the words and says
which are Bangla (or plain English words), and every run of other words, the math, is cut out with whatever
sits just above and below it (a fraction's top and bottom), read by pix2tex, and turned into plain text such
as m + 1/m = a. The pieces are put back in order, so the line reads like a typed question.

A page with several numbered problems ("১২.", "১৩.") and parts ("ক)", "খ)") is split into separate questions.
Everything runs on this computer. Optional: if pix2tex is not installed, available() is False.
"""
import logging
import re
import subprocess
import tempfile
import threading
from io import BytesIO
from pathlib import Path

log = logging.getLogger("bondhu.mathocr")

_model = None
_lock = threading.Lock()
BN_LETTER = re.compile(r"[অ-হ়-ৗড়-ৣ]")   # Bangla letters and vowel signs, not digits
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
NUMBER = re.compile(r"^\(?([০-৯0-9]{1,2})\s*[.,।)]$")
PART = re.compile(r"^\(?([কখগঘঙ])\)$")


def available() -> bool:
    try:
        import pix2tex  # noqa: F401
        return True
    except Exception:
        return False


def model():
    """The pix2tex model, loaded once (about 10 s; the first time it also downloads its weights)."""
    global _model
    with _lock:
        if _model is None:
            from pix2tex.cli import LatexOCR
            _model = LatexOCR()
            _model.args.temperature = 1e-4   # near-greedy: the same picture always gives the same reading
        return _model


def warm_up():
    """Load the model in the background when the server starts, so the first photo is not slow."""
    if available():
        threading.Thread(target=lambda: _safe(model), daemon=True).start()


def _safe(f):
    try:
        f()
    except Exception as e:  # the app still works without it
        log.warning("pix2tex not ready: %s", e)


# ------------------------------------------------------------------ LaTeX -> the plain text the solvers read

def _group(s: str, i: int) -> tuple[str, int]:
    """The {...} group or single token starting at s[i]; returns (content, index after it)."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        depth, j = 0, i
        while j < len(s):
            depth += (s[j] == "{") - (s[j] == "}")
            if depth == 0:
                return s[i + 1:j], j + 1
            j += 1
        return s[i + 1:], len(s)
    if s[i] == "\\":
        m = re.match(r"\\[A-Za-z]+", s[i:])
        if m:
            return m.group(0), i + len(m.group(0))
    return s[i], i + 1


def _wrap(t: str) -> str:
    t = t.strip()
    return t if re.fullmatch(r"[A-Za-z0-9.√]+|\(.*\)", t) and t.count("(") == t.count(")") else f"({t})"


def latex_to_text(tex: str) -> str:
    """\\frac{1}{m^{3}} -> 1/(m^3), \\sqrt{6} -> √6, \\left( -> (, styling commands dropped."""
    s = tex
    for a, b in [(r"\left", ""), (r"\right", ""), (r"\Big", ""), (r"\big", ""), (r"\displaystyle", ""), (r"\textstyle", ""),
                 (r"\cdot", "*"), (r"\times", "*"), (r"\neq", "≠"), (r"\ne ", "≠ "), (r"\leq", "≤"), (r"\geq", "≥"), (r"\pm", "±"),
                 (r"\theta", "θ"), (r"\alpha", "α"), (r"\beta", "β"), (r"\pi", "π"), (r"\circ", "°"), (r"\%", "%"),
                 (r"\,", " "), (r"\;", " "), (r"\!", ""), (r"\quad", " "), (r"\qquad", " "), ("~", " "), (r"\ ", " ")]:
        s = s.replace(a, b)
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if s.startswith(r"\frac", i) or s.startswith(r"\dfrac", i) or s.startswith(r"\tfrac", i):
            i += len(re.match(r"\\[a-z]+", s[i:]).group(0))
            num, i = _group(s, i)
            den, i = _group(s, i)
            out.append(f"{_wrap(latex_to_text(num))}/{_wrap(latex_to_text(den))}")
        elif s.startswith(r"\sqrt", i):
            i += 5
            if i < len(s) and s[i] == "[":   # \sqrt[3]{x}
                j = s.index("]", i)
                root, i = s[i + 1:j], j + 1
                arg, i = _group(s, i)
                out.append(f"({latex_to_text(arg)})^(1/{root})")
            else:
                arg, i = _group(s, i)
                out.append("√" + _wrap(latex_to_text(arg)))
        elif c in "^_":
            arg, i = _group(s, i + 1)
            t = latex_to_text(arg)
            if c == "^":
                out.append("^" + (t if re.fullmatch(r"-?[A-Za-z0-9]", t) else f"({t})"))
            # subscripts are dropped (rare in these chapters, and they confuse the solvers)
        elif c == "\\":
            m = re.match(r"\\[A-Za-z]+", s[i:])
            name = m.group(0) if m else c
            i += len(name)
            if name in (r"\begin", r"\end"):
                _, i = _group(s, i)      # \begin{array}{l}: layout only
                if name == r"\begin" and i < len(s) and s[i] == "{":
                    _, i = _group(s, i)
                continue
            if name in (r"\mathrm", r"\mathbf", r"\mathit", r"\text", r"\mathsf", r"\boldsymbol", r"\operatorname", r"\textbf"):
                arg, i = _group(s, i)
                out.append(latex_to_text(arg))
            # other commands (\cal, \scriptstyle, ...) are styling: drop them
        elif c in "{}":
            i += 1
        else:
            out.append(c)
            i += 1
    t = "".join(out)
    t = re.sub(r"\^\(\s*\)|\(\s*\)", "", t)       # empty powers and brackets left from dropped styling
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*([+\-=≠])\s*", r" \1 ", t)
    return t.strip()


# ------------------------------------------------------------------ cutting a line into words and math

def _tsv(path: Path, lang: str) -> list[dict]:
    from . import ocr
    cmd = [ocr._tesseract(), *ocr._tessdata(), str(path), "stdout", "-l", lang, "--psm", "6", "tsv"]
    out = subprocess.run(cmd, capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
    words = []
    for ln in out.splitlines()[1:]:
        f = ln.split("\t")
        if len(f) == 12 and f[0] == "5" and f[11].strip():
            words.append({"key": (int(f[2]), int(f[3]), int(f[4])), "x": int(f[6]), "y": int(f[7]),
                          "w": int(f[8]), "h": int(f[9]), "conf": float(f[10]), "text": f[11].strip()})
    return words


BN_WORDS = {"যদি", "হয়", "হয়", "তবে", "দেখাও", "যে", "হলে", "এর", "মান", "নির্ণয়", "নির্ণয়", "করো", "কর", "প্রমাণ",
            "যেখানে", "সরল", "উৎপাদকে", "বিশ্লেষণ", "এবং", "ও", "তাহলে"}


def _kind(word: dict, first: bool) -> str:
    t = word["text"]
    if first and (NUMBER.match(t) or PART.match(t)):
        return "label"
    if PART.match(t):
        return "label"
    core = t.strip(",।|:;")
    if BN_LETTER.search(t) and (core in BN_WORDS or (word["conf"] >= 60 and len(core) >= 2)):
        return "bangla"   # a Bangla word Tesseract is sure of; math misread as Bangla ("ট১", "ন্‌") stays math
    if re.fullmatch(r"[A-Za-z]{3,}[,.:;]?", t) and word["conf"] >= 75:
        return "word"   # an English word such as "Simplify" or "find"
    return "math"


def _lines(words: list[dict]) -> list[list[dict]]:
    """Tesseract's lines, top to bottom, keeping only real text lines: a line that is only the top or bottom of
    a fraction (no Bangla, no label, mostly short) is left out; pix2tex picks it up with the math below or above."""
    by = {}
    for w in words:
        by.setdefault(w["key"], []).append(w)
    lines = sorted(by.values(), key=lambda ws: min(w["y"] for w in ws))
    for ws in lines:
        ws.sort(key=lambda w: w["x"])
    return lines


def _anchored(ws) -> bool:
    """A real text line (it has a word, a Bangla word or a label), not just a fraction's top or bottom."""
    return any(_kind(w, i == 0) in ("bangla", "label", "word") for i, w in enumerate(ws))


def _bangla_blob(img, c, lh) -> bool:
    """A Bangla letter group: wide, tall, with the headline (মাত্রা) running along its top."""
    if c.h < 0.45 * lh or c.w < 0.6 * c.h:
        return False
    band = img.crop((c.x0, c.y0, c.x1 + 1, c.y0 + max(2, c.h // 7))).point(lambda p: 255 if p < 150 else 0)
    full = 0
    for x in range(band.width):  # a column counts if any pixel in the top strip is ink
        if any(band.getpixel((x, y)) for y in range(band.height)):
            full += 1
    return full >= 0.75 * band.width


def _math_box(img, comps, fractions, x0, x1, top, bot, lh, lead_ok=True):
    """The span x0..x1 of a text line, with the tops and bottoms of fractions whose bar is on this line and the
    roots and brackets that stick out of it, but not the lines above or below. Also returns the Bangla letters
    Tesseract glued to the front of the math ("যদি a+b+c" read as one word), cut off as their own box."""
    inside = [c for c in comps if c.x1 >= x0 and c.x0 <= x1 and c.y1 >= top and c.y0 <= bot]
    if inside:  # a full stop "।" at the end is not math (pix2tex reads it as 1 or !)
        last = max(inside, key=lambda c: c.x1)
        if last.w <= 0.22 * last.h and last.h >= 0.4 * lh and len(inside) > 1:
            inside.remove(last)
    lead = None
    inside.sort(key=lambda c: c.x0)
    bn = []
    while lead_ok and inside and _bangla_blob(img, inside[0], lh):
        bn.append(inside.pop(0))
    if bn:
        lead = (min(c.x0 for c in bn), min(c.y0 for c in bn), max(c.x1 for c in bn), max(c.y1 for c in bn))
    if not inside:
        return None, lead
    ids = {id(c) for c in inside}
    for bar, num, den in fractions:
        if top <= bar.cy <= bot and bar.x1 >= min(c.x0 for c in inside) and bar.x0 <= max(c.x1 for c in inside):
            for c in [bar, *num, *den]:
                if id(c) not in ids:
                    inside.append(c)
                    ids.add(id(c))
    xa, xb = min(c.x0 for c in inside), max(c.x1 for c in inside)
    y0, y1 = min(c.y0 for c in inside), max(c.y1 for c in inside)
    pad = max(3, int(lh * 0.25))
    return (max(0, xa - pad), max(0, y0 - pad), min(img.width, xb + pad + 1), min(img.height, y1 + pad + 1)), lead


def read_lines(image: bytes) -> list[str]:
    """Each text line of the picture as plain text: Bangla words from Tesseract, math from pix2tex."""
    from PIL import Image, ImageOps
    from . import layout
    img = ImageOps.exif_transpose(Image.open(BytesIO(image))).convert("L")
    if img.width < 1200:
        k = min(4.0, 1600 / img.width)
        img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    fractions, _, comps = layout.find_fractions(img)
    tmp = tempfile.TemporaryDirectory()
    p = Path(tmp.name) / "page.png"
    img.save(p)
    words = _tsv(p, "ben+eng")
    lines = _lines(words)
    if not lines:
        return []
    heights = sorted(w["h"] for ws in lines for w in ws if _kind(w, False) == "bangla") or sorted(w["h"] for ws in lines for w in ws)
    lh = heights[len(heights) // 2]
    m = model()
    rgb = img.convert("RGB")
    done = []      # math boxes already read, so a fraction's top line is not read again on its own
    out = []       # (y, text)

    def overlap(a, b):
        w = min(a[2], b[2]) - max(a[0], b[0])
        h = min(a[3], b[3]) - max(a[1], b[1])
        return max(0, w) * max(0, h) / max(1, (a[2] - a[0]) * (a[3] - a[1]))

    def read_box(box):
        try:
            tex = m(rgb.crop(box))
            log.debug("pix2tex %s -> %s", box, tex)
            return latex_to_text(tex)
        except Exception as e:
            log.warning("pix2tex failed on a piece: %s", e)
            return ""

    # real text lines first, then leftover lines that hold math nobody has read yet
    any_real = any(_anchored(ws) for ws in lines)
    for ws in sorted(lines, key=lambda ws: not _anchored(ws)):
        top, bot = min(w["y"] for w in ws), max(w["y"] + w["h"] for w in ws)
        anchored = _anchored(ws)
        if any_real and not anchored:
            continue   # only a fraction's top or bottom: read below, with its fraction bar
        kinds = [_kind(w, i == 0) for i, w in enumerate(ws)]
        # math Tesseract saw no word in (a fraction it put on other lines) still has ink in the gap: read it too
        seq = []
        for i, (w, k) in enumerate(zip(ws, kinds)):
            if i and anchored:
                gx0, gx1 = ws[i - 1]["x"] + ws[i - 1]["w"], w["x"]
                if gx1 - gx0 > 0.9 * lh and any(c.x0 >= gx0 and c.x1 <= gx1 and c.y1 >= top and c.y0 <= bot for c in comps):
                    seq.append(({"x": gx0 + 2, "w": gx1 - gx0 - 4, "text": ""}, "math"))
            seq.append((w, k))
        parts, run = [], []

        def flush():
            if not run:
                return
            x0r, x1r = run[0]["x"], run[-1]["x"] + run[-1]["w"]
            box, lead = _math_box(img, comps, fractions, x0r, x1r, top, bot, lh)
            run.clear()
            if lead:  # Bangla letters glued to the math: read them as Bangla
                pad = max(3, int(lh * 0.2))
                q = Path(tmp.name) / f"lead{len(done)}.png"
                img.crop((max(0, lead[0] - pad), max(0, lead[1] - pad), lead[2] + pad, lead[3] + pad)).save(q)
                from . import ocr
                got = subprocess.run([ocr._tesseract(), *ocr._tessdata(), str(q), "stdout", "-l", "ben", "--psm", "7"],
                                     capture_output=True, timeout=30).stdout.decode("utf-8", "replace").strip()
                got = " ".join(t for t in got.split() if BN_LETTER.search(t) and len(t.strip(",।|")) >= 2)
                if got:   # only real Bangla words
                    parts.append(got)
                else:     # it was math after all (a wide "8", an italic letter): keep it in the math box
                    box, _ = _math_box(img, comps, fractions, x0r, x1r, top, bot, lh, lead_ok=False)
            if not box or any(overlap(box, d) > 0.4 for d in done):
                return
            done.append(box)
            text = read_box(box)
            if text:
                parts.append(text)

        for w, k in seq:
            if k == "math":
                run.append(w)
            elif anchored:
                flush()
                parts.append(w["text"].translate(BN_DIGITS) if k == "label" else w["text"])
        flush()
        line = re.sub(r"\s+", " ", " ".join(parts)).strip()
        line = re.sub(r"\s+([,।|:])", r"\1", line)
        if line:
            out.append((top, line, anchored))
    # a line of fractions whose label Tesseract misread ("খ)" as ")") was left out: find fraction bars no box
    # took, read their line as math, and give it the next part letter after the part printed above it
    def covered(c):
        return any(d[0] <= c.cx <= d[2] and d[1] <= c.cy <= d[3] for d in done)
    left = sorted((f for f in fractions if not covered(f[0])), key=lambda f: f[0].cy)
    while left:
        group = [f for f in left if abs(f[0].cy - left[0][0].cy) <= lh]
        left = [f for f in left if f not in group]
        y0 = min(c.y0 for f in group for c in [f[0], *f[1]])
        y1 = max(c.y1 for f in group for c in [f[0], *f[2]])
        xs = min(f[0].x0 for f in group)
        band = [c for c in comps if y0 <= c.cy <= y1 and not covered(c)]
        labels = [c for c in band if c.x1 < xs - 0.3 * lh]
        math = [c for c in band if c not in labels]
        if not math:
            continue
        pad = max(3, int(lh * 0.25))
        box = (max(0, min(c.x0 for c in math) - pad), max(0, min(c.y0 for c in math) - pad),
               min(img.width, max(c.x1 for c in math) + pad + 1), min(img.height, max(c.y1 for c in math) + pad + 1))
        done.append(box)
        text = read_box(box)
        if not text:
            continue
        above = [t for t in out if t[0] < y0 and t[2]]
        prev = re.match(r"^([কখগঘ])\)", above[-1][1]) if above else None
        label = ""
        if prev:
            label = "কখগঘঙ"[min(4, "কখগঘ".index(prev.group(1)) + 1)] + ") "
        out.append((y0, label + text, bool(label)))
    # lines that are only a fraction's top or bottom were read with their real line (or its gaps);
    # keep them only for a picture of pure math with no real text line at all
    tmp.cleanup()
    out.sort(key=lambda t: t[0])
    real = [t for t in out if t[2]]
    texts = [re.sub(r"\s*[!|&]+\s*$", "", t[1]).strip() for t in (real or out[:1])]
    # in a Bangla question, capital-letter junk pix2tex made of glued Bangla letters ("= 0CNScx Gv9 G,") goes
    texts = [re.sub(r"(?<=\d)[A-Z]\w*|(?<![\w^])[A-Z]\w*", "", t) if BN_LETTER.search(t) else t for t in texts]
    texts = [re.sub(r"\s+([,।])", r"\1", re.sub(r"\s{2,}", " ", t)).strip(" ,") for t in texts]
    texts = [re.sub(r",\s*(হয়|হয়|হলে)", r" \1", t) for t in texts]
    return [t for t in texts if t]


# ------------------------------------------------------------------ a page of problems -> separate questions

def _tidy_stem(stem: str) -> str:
    stem = re.sub(r"\s*যেখানে.*$", "", stem.strip())      # "যেখানে x ≠ 0": a side condition
    stem = re.sub(r"[,।|]\s*$", "", stem).strip()
    if stem.endswith(":"):
        return stem
    if stem and not re.search(r"(হলে|হয়|যে|দেখাও যে|if|then)\s*,?$", stem, re.I) and "=" in stem:
        stem += " হলে"
    return stem


def split_problems(lines: list[str]) -> list[str]:
    """["১২. যদি …", "১৩. যদি … তবে দেখাও যে,", "ক) …", "খ) …"] -> one question per problem or part,
    each part with its problem's opening sentence in front."""
    problems = []   # [{"stem": str, "parts": [str]}]
    for ln in lines:
        mnum = re.match(r"^\(?([0-9০-৯]{1,2})\s*[.,।)]\s*(.*)$", ln)
        mpart = re.match(r"^\(?([কখগঘঙ])\)\s*(.*)$", ln)
        if mnum and (not problems or len(ln) > 4):
            problems.append({"stem": mnum.group(2), "parts": []})
        elif mpart and problems:
            problems[-1]["parts"].append(mpart.group(2))
        elif problems and problems[-1]["parts"]:
            problems[-1]["parts"][-1] += " " + ln
        elif problems:
            problems[-1]["stem"] += " " + ln
        else:
            problems.append({"stem": ln, "parts": []})
    out = []
    for p in problems:
        if not p["parts"]:
            out.append(p["stem"].strip())
            continue
        stem = _tidy_stem(p["stem"])
        for part in p["parts"]:
            join = " " if stem.endswith(":") else ", "
            out.append(f"{stem}{join}{part.strip()}" if stem else part.strip())
    return [re.sub(r"\s+", " ", q).strip(" ।|") for q in out if q.strip()]
