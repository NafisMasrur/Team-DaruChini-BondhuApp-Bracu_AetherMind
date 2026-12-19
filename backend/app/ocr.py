"""Read a photographed question into text, on this computer where possible.

Order (OCR_ENGINE=auto): Tesseract with Bangla + English if it is installed, then the OCR built into
Windows (English, no download), then Gemini vision only if an AI key is set. OCR_ENGINE=none turns it off.

Local OCR is shaky on printed math: the same photo at a slightly different size can come back with x read
as "m." or "a:", a "+" read as "-l-", or a bracket dropped. So each photo is cleaned up in several ways and
read several times, every reading is repaired, and the reading that makes a solvable question (and that most
readings agree on) wins. The student always sees the text and can correct it before Bondhu solves it; when
the readings disagree the app asks them to check it.
"""
import logging
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from . import llm

log = logging.getLogger("bondhu.ocr")

HERE = Path(__file__).resolve().parent
TESSERACT_PATHS = [r"C:\Program Files\Tesseract-OCR\tesseract.exe", r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                   str(Path(os.getenv("LOCALAPPDATA", "")) / "Programs" / "Tesseract-OCR" / "tesseract.exe")]
SUFFIX = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp", "image/bmp": ".bmp", "image/gif": ".gif"}
NEXT = "=====BONDHU-NEXT====="


class OcrUnavailable(Exception):
    pass


def _tessdata() -> list[str]:
    """Language files kept next to the app (backend/tessdata: eng + ben), so Bangla works without admin rights
    to the Tesseract install folder. TESSDATA_PREFIX, if set, wins."""
    local = HERE.parent / "tessdata"
    if os.getenv("TESSDATA_PREFIX") or not (local / "eng.traineddata").exists():
        return []
    return ["--tessdata-dir", str(local)]


def _tesseract() -> str | None:
    exe = os.getenv("TESSERACT_CMD") or shutil.which("tesseract")
    if exe:
        return exe
    return next((p for p in TESSERACT_PATHS if Path(p).exists()), None)


def _tesseract_langs(exe: str) -> set[str]:
    try:
        out = subprocess.run([exe, *_tessdata(), "--list-langs"], capture_output=True, text=True, timeout=20).stdout
        return {x.strip() for x in out.splitlines()[1:] if x.strip()}
    except Exception:
        return set()


def engines() -> dict:
    """What can read photos on this computer, for /ask/photo/status and the app's hint."""
    from .ai_config import ai_config
    mode = os.getenv("OCR_ENGINE", "auto").lower()
    exe = _tesseract() if mode in ("auto", "tesseract") else None
    langs = _tesseract_langs(exe) if exe else set()
    return {"tesseract": bool(exe), "tesseract_bangla": "ben" in langs,
            "windows": os.name == "nt" and mode in ("auto", "windows"),
            "gemini": (llm.enabled() or ai_config.enabled) and mode in ("auto", "gemini"), "mode": mode}


# ------------------------------------------------------------------ text clean-up

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
SUPERS = {"²": "^2", "³": "^3", "⁴": "^4", "¹": "^1", "⁰": "^0"}
# what a printed italic x comes back as, right after a number or "(": 7x -> "7a;", "7a:", "6r.", "7m.", "6$", "5t"
X_ALWAYS = r"a;|a:|a,•?|\$"          # never a real letter in math; no space allowed before it
X_MAYBE = "TXtrmKc"                   # real letters too: changed only when the question clearly uses x
END = r"(?=[\s+\-)(*^]|$)"


def _fix_x(text: str) -> str:
    """Put back an x that OCR misread, without touching letters the question really uses.
    A letter right after a number (5c, 6t, 7m.) becomes x only if
      - the question clearly has x somewhere else (7x, (x),
      - it is not an equation (no "="), so "x = 5t" keeps its t,
      - and the letter never appears on its own anywhere in the question (t = 2, t^2, (t + 1), 3 t),
        so a question that really uses t, r, m or c keeps it."""
    text = re.sub(rf"(?<=[0-9(])(?:{X_ALWAYS})", "x", text)
    has_x = re.search(r"\dx(?![A-Za-z])|\(x", text)

    def used_alone(letter):  # the letter somewhere not glued to a number before it
        return re.search(rf"(?<![0-9A-Za-z]){letter}(?![A-Za-z])", text) is not None

    def fix(m):
        letter = m.group(1)
        if letter in "TX" and not used_alone(letter):  # capitals after a number are not used in these books
            return "x"
        if has_x and "=" not in text and not used_alone(letter):
            return "x"
        return letter  # keep it; a stray dot after it ("7m.") is dropped
    return re.sub(rf"(?<=\d)([{X_MAYBE}])\.?{END}", fix, text)


SUBS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
RESIST_WORDS = ("resist", "রোধ", "ohm", "ওহম", "ওহ্ম", "rodh")
# a 0 read where a formula has the letter O: "H20", "H202" (the 0 follows a digit, so the rule below cannot see it)
FORMULA_ZERO = {"H20": "H2O", "H202": "H2O2", "D20": "D2O"}


def _is_formula(tok: str) -> bool:
    try:
        from .solvers.chemistry import parse_formula
        parse_formula(tok)
        return True
    except Exception:
        return False


def _fix_formula(m: re.Match) -> str:
    """A chemical formula with a 0 read for O ("C02", "S04", "CaC03", "KMn04"): a subscript never starts with 0,
    so a 0 right after a letter is the letter O. Changed only when the result is a real formula."""
    tok = m.group(0)
    if tok in FORMULA_ZERO:
        return FORMULA_ZERO[tok]
    fixed = re.sub(r"(?<=[A-Za-z])0", "O", tok)
    return fixed if fixed != tok and _is_formula(fixed) else tok


def _fix_science(text: str) -> str:
    """Physics units and chemistry notation that OCR breaks. Only touches a unit right after a number, a token
    that turns into a real chemical formula, and an arrow between the two sides of a reaction."""
    num = r"(?<=\d)\s*"
    # acceleration: m/s2, m/s^2, m/sec2, ms-2, ms^-2, m s^-2, m.s-2  ->  m/s²   (also cm/s², মি/সে²)
    text = re.sub(num + r"(c?m)\s*/\s*s(?:ec)?\s*\^?\s*2(?![\d.])", r" \1/s²", text)
    text = re.sub(num + r"(c?m)\s*[.·]?\s*s(?:ec)?\s*\^?\s*-\s*2(?![\d.])", r" \1/s²", text)
    text = re.sub(num + r"মি\s*/\s*সে(?:কেন্ড)?\s*\^?\s*2(?![\d.])", " মি/সে²", text)
    # a small raised ² is often read as "?", "'" or "*": "5 m/s? for 8 s". Only when the sentence goes on after it,
    # so a real question mark at the end ("... 5 m/s?") is left alone.
    text = re.sub(num + r"(c?m|মি)\s*/\s*(s|সে)\s*[?'’*](?=\s+[A-Za-z\u0980-\u09FF])", r" \1/\2²", text)
    # velocity: ms-1, m s^-1  ->  m/s ;  kmh-1, km h^-1  ->  km/h
    text = re.sub(num + r"(c?m)\s*[.·]?\s*s(?:ec)?\s*\^?\s*-\s*1(?![\d.])", r" \1/s", text)
    text = re.sub(num + r"km\s*[.·]?\s*h\s*\^?\s*-\s*1(?![\d.])", " km/h", text)
    # degree Celsius: "25oC", "25 º C", "25^0C" (a raised 0), "25 ° C"  ->  25°C
    text = re.sub(r"(?<=\d)\s*(?:[oº˚°]|\^0)\s*C\b", "°C", text)
    # ohm read as O, Q or 0 after a number, only in a question about resistance: "10 O" -> "10 Ω", "2 kQ" -> "2 kΩ"
    if any(w in text.lower() for w in RESIST_WORDS):
        text = re.sub(r"(?<=\d)(\s*k?)(?:O|Q|Ω|ohms?\b)(?![A-Za-z0-9])", r"\1Ω", text)
    # chemical formulas: subscripts as plain digits (H₂SO₄ -> H2SO4), a 0 read for O (C02 -> CO2)
    text = text.translate(SUBS)
    text = re.sub(r"(?<![A-Za-z0-9])[A-Z][A-Za-z0-9]*0[A-Za-z0-9]*(?![A-Za-z0-9])", _fix_formula, text)
    # reaction arrows: "->", "-->", "—>", "=>", "⟶"  ->  "→" (only between formulas, so math keeps its signs)
    text = re.sub(r"(?<=[A-Za-z0-9)])\s*(?:-{1,2}>|=>|⟶|->)\s*(?=\d*[A-Z(])", " → ", text)
    return text


def _clean(text: str) -> str:
    """Join lines and undo the usual OCR slips in printed math."""
    lines = [ln.strip() for ln in text.replace("\r", "").split("\n")]
    text = " ".join(ln for ln in lines if ln)
    text = re.sub(r"\s+", " ", text).replace("^A", "^").replace("A2)", "^2)")
    text = text.translate(BN_DIGITS)
    for k, v in SUPERS.items():
        text = text.replace(k, v)
    text = re.sub(r"[—–−]", "-", text)
    # a "+" is read as "-F", "-l-", "-|-", "-I-" or "4-"; "_" between terms is a minus
    text = re.sub(r"(?<=\s)-\s?[FlIJ|f]-?(?=\s)", "+", text)
    text = re.sub(r"\+\s*-[lIJ|]-", "+", text)
    text = re.sub(r"(?<=[\dxyab])\s4-\s", " + ", text)
    text = re.sub(r"(?<=\s)_(?=\s)", "-", text)
    text = re.sub(r"\+(\s*\+)+", "+", text)
    text = re.sub(r"(?<=\s)--(?=\s)", "-", text)
    text = re.sub(r"(?<=[a-z])\.(?=\))", "", text)  # "3b.)" -> "3b)"
    text = _fix_science(text)
    text = _fix_x(text)
    # a raised power right after a closing bracket is read as a plain digit or a quote: (7x+3b)3 -> (7x+3b)^3
    # but a group in a chemical formula keeps its subscript: Ca(OH)2, Al2(SO4)3
    text = re.sub(r"(\([^()]*\))\s?([23])(?=\s*[-+=)→]|\s*$|\s+\S)",
                  lambda m: m.group(0) if re.fullmatch(r"\([A-Z][A-Za-z0-9]*\)", m.group(1)) else f"{m.group(1)}^{m.group(2)}", text)
    # two brackets side by side are multiplied: "(7x + 3b) (5x + 3b)" -> "(7x + 3b)(5x + 3b)"
    text = re.sub(r"\)\s+\(", ")(", text)
    # drop question numbers and part labels at the start: "2. ", "২. ", "ক) ", "(a) "
    text = re.sub(r"^\s*\d{1,2}\s*[.)]\s+", "", text)
    text = re.sub(r"(^|:\s*)\(?[কখগঘ]\)\s*", r"\1", text)
    text = re.sub(r"(^|:\s*)\([a-d]\)\s*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def _quality(text: str) -> float:
    """Rough score: more letters, digits and math signs, fewer stray symbols."""
    if not text:
        return 0
    good = len(re.findall(r"[\w\u0980-\u09FF+\-=^()/.]", text))
    junk = len(re.findall(r"[;|~`{}\[\]<>@#$%&_\\']", text))
    return good - 3 * junk


def _balanced(text: str) -> bool:
    depth = 0
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if depth < 0:
            return False
    return depth == 0


def _solves(text: str) -> bool:
    try:
        from . import solvers
        return solvers.solve(text, strict=True) is not None
    except Exception:
        return False


def _complete_cube_identity(text: str) -> str | None:
    """(P)^3 ∓ (Q)^3 followed by a garbled last term: the book's question is the cube identity, whose last
    term must be ∓3(P ∓ Q)(P)(Q). Rebuild it when the numbers that were read fit; the student is asked to check."""
    m = re.match(r"^(.*?)\(([^()]+)\)\^3\s*([-+])\s*\(([^()]+)\)\^3\s*([-+])?(.*)$", text)
    if not m:
        return None
    lead, p, sign, q, _, tail = m.groups()
    try:
        import sympy as sp
        from .solvers.base import parse, show
        P, Q = parse(p), parse(q)
        s = -1 if sign == "-" else 1
        k = sp.expand(3 * (P + s * Q))
    except Exception:
        return None
    if not k.free_symbols or len(sp.Add.make_args(k)) != 1:
        return None
    rebuilt = f"{lead}({p})^3 {sign} ({q})^3 {sign} {show(k).replace(' ', '')}({p})({q})"
    want = Counter(re.findall(r"\d", rebuilt[len(lead):]))
    have = Counter(re.findall(r"\d", text[len(lead):]))
    if have - want or not _solves(rebuilt):  # a digit we read that the identity does not have: not this question
        return None
    return rebuilt


MISREAD_POWER = re.compile(r"\)\s*[?*®©'\"°]|\(S[a-z]")
# signs that a reading of printed math is broken even if it happens to solve: a misread power after a bracket,
# a power read as a plain digit glued to ")" ("(7a + 38)1"), a stray "~" or "?", braces, or brackets that do not match
GARBLED = re.compile(r"\)\s*[?*®©'\"°]|\(S[a-z]|\)\d|(?:^|\s)[~?](?:\s|$)|[~{}@#]")


def garbled(text: str) -> bool:
    """True if the text read from a photo looks broken, so the student must check it before Bondhu solves it."""
    return bool(text) and (GARBLED.search(text) is not None or not _balanced(text))


def _choose(readings: list[str]) -> tuple[str, bool]:
    """Pick the best of several readings of one photo. Returns (text, sure).
    Each reading votes for what it says if that is a solvable question, else for its rebuilt form if it can be
    rebuilt. Most votes wins; ties go to a reading with the usual x. Sure only if two readings said it as is."""
    readings = [r for r in readings if r]
    if not readings:
        return "", False
    direct, rebuilt = Counter(), Counter()
    for r in readings:
        if MISREAD_POWER.search(r):
            continue  # "(5x + 3b)*" or ")?": a power that was misread; solving that would answer a different question
        if _solves(r):
            direct[r] += 1
        else:
            fixed = _complete_cube_identity(r)
            if fixed:
                rebuilt[fixed] += 1
    votes = direct + rebuilt
    if votes:
        best = max(votes, key=lambda t: (votes[t], direct[t], bool(re.search(r"\dx\b", t)), _quality(t)))
        return best, direct[best] >= 2
    return max(readings, key=lambda t: (40 if _balanced(t) else 0) + _quality(t)), False


def _result(text: str, engine: str, note: str | None, sure: bool = True) -> dict:
    """Flag text that is too short or mostly noise, so the app says so instead of solving rubbish."""
    letters = len(re.findall(r"[A-Za-z0-9\u0980-\u09FF]", text))
    words = re.findall(r"[A-Za-z\u0980-\u09FF]", text)
    if letters < 4 or not words or _quality(text) < len(text) * 0.4:
        return {"text": text, "engine": engine, "note": "unreadable", "check": True}
    return {"text": text, "engine": engine, "note": note, "check": not sure}


# ------------------------------------------------------------------ pictures

def _variants(image: bytes, folder: Path) -> list[Path]:
    """The photo as sent, plus cleaned-up copies at several sizes. Without Pillow: just the photo."""
    raw = folder / "photo.png"
    try:
        from io import BytesIO
        from PIL import Image, ImageChops, ImageFilter, ImageOps
        img = ImageOps.exif_transpose(Image.open(BytesIO(image))).convert("L")
    except Exception:
        raw.write_bytes(image)
        return [raw]
    img.save(raw)
    out = [raw]

    def save(name, im):
        p = folder / f"{name}.png"
        im.save(p)
        out.append(p)

    def width(im, w):
        return im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)

    flat = ImageOps.autocontrast(img, cutoff=1)
    bg = flat.filter(ImageFilter.GaussianBlur(max(8, img.width // 40)))   # shadows and uneven phone light
    flat = ImageOps.autocontrast(ImageChops.subtract(flat, bg, 1, 255), cutoff=1)
    flat = _deskew(flat)
    for w in (1500, 2100, 2800):
        save(f"gray{w}", width(img, w))
        save(f"clean{w}", width(flat, w).filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=3)))
    bw = width(flat, 2400).point(lambda p: 255 if p > 170 else 0)
    save("bw2400", bw)
    hw = handwriting_clean(width(flat, 2100))
    if hw is not None:
        save("hw2100", hw)
    pad = Image.new("L", (img.width + img.height * 2, img.height * 3), 255)
    pad.paste(img, (img.height, img.height))
    save("padded", pad)
    return out


def handwriting_clean(img_gray):
    """Offline OpenCV preprocessing for handwritten notebook photos:
    adaptive thresholding + horizontal ruled-line removal + gentle stroke connection."""
    try:
        import cv2
        import numpy as np
        from PIL import Image
    except Exception:
        return None
    arr = np.array(img_gray.convert("L"))
    if arr.size == 0:
        return None
    # Invert binary so ink is white (255) on black (0)
    inv = cv2.adaptiveThreshold(
        arr, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 25, 11
    )
    # Detect and subtract long horizontal ruled notebook lines
    line_w = max(40, arr.shape[1] // 12)
    horiz_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (line_w, 1))
    detected_lines = cv2.morphologyEx(inv, cv2.MORPH_OPEN, horiz_kernel, iterations=1)
    cleaned = cv2.subtract(inv, detected_lines)
    # Slightly close/thicken pen strokes for cleaner OCR recognition
    stroke_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, stroke_kernel, iterations=1)
    # Invert back to dark ink on white background
    out = 255 - cleaned
    return Image.fromarray(out, mode="L")


def _deskew(img):
    """Try small rotations and keep the one where text rows line up best (sharpest row profile)."""
    small = img.resize((max(1, img.width // 4), max(1, img.height // 4))).point(lambda p: 255 if p < 128 else 0)
    def score(angle):
        r = small.rotate(angle, fillcolor=0)
        w, h = r.size
        data = r.tobytes()
        sums = [sum(data[y * w:(y + 1) * w]) for y in range(h)]
        return sum((sums[i] - sums[i - 1]) ** 2 for i in range(1, h))
    best = max((a / 2 for a in range(-10, 11)), key=score)
    return img.rotate(best, expand=True, fillcolor=255) if best else img


def _windows(pictures: list[Path]) -> list[str]:
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "ocr_windows.ps1")]
    try:
        out = subprocess.run(cmd + [str(p) for p in pictures], capture_output=True, timeout=120)
    except Exception:
        return []
    return [_clean(t) for t in out.stdout.decode("utf-8", "replace").split(NEXT)]


def _tesseract_read(pictures: list[Path], lang: str) -> list[str]:
    texts = []
    for p in pictures:
        try:
            out = subprocess.run([_tesseract(), *_tessdata(), str(p), "stdout", "-l", lang, "--psm", "6"], capture_output=True, timeout=60)
            texts.append(_clean(out.stdout.decode("utf-8", "replace")))
        except Exception:
            pass
    return texts


def _mostly_words(text: str) -> bool:
    """A sentence-style question rather than a line of algebra."""
    words = re.findall(r"[A-Za-zঀ-৿]{3,}", text)
    mathy = len(re.findall(r"[()^]", text))
    return len(words) >= 4 and mathy <= len(words)


BANGLA_COMMANDS = ("সরল কর", "উৎপাদকে বিশ্লেষণ কর", "বিস্তৃত কর", "সমাধান কর", "মান নির্ণয় কর", "প্রমাণ কর", "নির্ণয় কর")


def _bangla_lead(text: str) -> str:
    """The Bangla instruction in front of the math ("সরল করো: "), if Tesseract read one we recognise."""
    for cmd in BANGLA_COMMANDS:
        if cmd in text[:40]:
            return cmd + "ো: "
    return ""


def read(image: bytes, mime: str) -> dict:
    """{"text", "engine", "note", "check", "problems"}; raises OcrUnavailable if nothing can read photos here.
    note: bangla_missing (this computer cannot read Bangla), unreadable, garbled (odd marks or brackets that do
    not match: the student must fix it before solving), nothing_read. check: ask the student
    to look the text over, because the readings disagreed or a part had to be rebuilt. readings: every cleaned
    reading of the photo that took part in the vote (the "understood" card marks a number that they do not agree on). problems: a page with
    several numbered problems or ক/খ/গ parts, one ready-to-solve question each (otherwise a list of one)."""
    got = _flag_garbled(_read_plain(image, mime))
    got.setdefault("problems", [got["text"]] if got.get("text") else [])
    if os.getenv("BONDHU_MATH_OCR", "on") == "off" or not engines()["tesseract"]:
        return got
    from . import mathocr
    if not mathocr.available():
        return got
    try:
        problems = mathocr.split_problems(mathocr.read_lines(image))
    except Exception as e:   # the plain reading still stands
        log.warning("math reading failed: %s", e)
        return got
    if not problems:
        return got
    solved = [p for p in problems if _solves(p)]
    if len(problems) > 1:
        # a page: every problem and part on its own, ready to solve
        return {"text": "\n".join(problems), "engine": "tesseract + pix2tex", "note": None,
                "check": len(solved) < len(problems), "problems": problems}
    # one question: the classic reading (many pictures, two engines voting) stays unless it could not be read
    # or does not solve; pix2tex then gets its turn (it reads stacked fractions and powers the others cannot)
    # a garbled reading ("(7a + 38)1 - (5a + 3b)? ~ 62(...)") can still "solve" into a wrong question: it never wins
    old_ok = got.get("text") and got.get("note") != "unreadable" and not garbled(got["text"]) and _solves(got["text"])
    if solved and not old_ok:
        return {"text": problems[0], "engine": "tesseract + pix2tex", "note": None, "check": False, "problems": problems}
    return got


def _flag_garbled(got: dict) -> dict:
    """A reading with broken bits (see garbled) gets note "garbled" and check, so the app asks the student to fix
    the text first instead of solving a misread question and showing a confident wrong answer."""
    if got.get("text") and got.get("note") in (None, "bangla_missing") and garbled(got["text"]):
        got = {**got, "note": "garbled", "check": True}
    return got


def _read_plain(image: bytes, mime: str) -> dict:
    have = engines()
    if have["mode"] == "none" or not any((have["tesseract"], have["windows"], have["gemini"])):
        raise OcrUnavailable("Photo reading is off on this computer. Type the question instead.")
    with tempfile.TemporaryDirectory() as tmp:
        pictures = _variants(image, Path(tmp))
        try:  # stacked fractions laid flat ("1 over m" -> "1/(m)") read much better line by line
            from . import layout
            flat = layout.linearize(image)
        except Exception:
            flat = None
        if flat:
            sub = Path(tmp) / "flat"
            sub.mkdir()
            pictures = _variants(flat, sub)[:5] + pictures[:3]
        tess, lang = [], None
        if have["tesseract"]:
            lang = "ben+eng" if have["tesseract_bangla"] else "eng"
            tess = [t for t in _tesseract_read(pictures[:5], lang) if t]
        win = [t for t in _windows(pictures) if t] if have["windows"] else []
        if tess or win:
            bangla_ok = have["tesseract_bangla"]
            prose = max(tess, key=_quality) if tess else ""
            if prose and _mostly_words(prose) and (bangla_ok or not win):
                # a worded question (Bangla or English): Tesseract reads sentences far better than Windows
                text, sure = _choose(tess)
                return {**_result(text, f"tesseract ({lang})", None if bangla_ok else "bangla_missing", sure), "readings": tess}
            # printed math: every reading from both engines votes
            # vote on the math only: "2, সরল করো: (7x…" and "(7x…" are the same reading
            votes = [re.sub(r"^[^()=]{0,40}?:\s*(?=\()", "", t) for t in tess + win]
            text, sure = _choose(votes)
            if bangla_ok and prose and not re.search(r"[ঀ-৿]", text):
                text = _bangla_lead(prose) + text
            engine = "tesseract + windows" if tess and win else ("windows" if win else f"tesseract ({lang})")
            return {**_result(text, engine, None if bangla_ok else "bangla_missing", sure), "readings": votes}
    if have["gemini"]:
        return {"text": llm.read_photo(image, mime), "engine": "gemini", "note": None, "check": False}
    return {"text": "", "engine": None, "note": "nothing_read", "check": True}
