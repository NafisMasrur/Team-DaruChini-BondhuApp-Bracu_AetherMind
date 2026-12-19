"""Ingest all 6 full Bangladeshi HSC textbooks into backend/data/hsc_*_bn.json (100% offline, zero external APIs).

- Math 1st & 2nd Papers (text-layer Panjeree/Saroda ANSI + Times New Roman/Symbol): direct Unicode conversion (~12s).
- Physics 1st & 2nd Papers, Chemistry 1st & 2nd Papers (scanned images): parallel local Tesseract OCR via stdin (no temp files).

Usage:
    python tools/ingest_hsc_books.py --pdf-dir <path> --books math1 math2 phy2 chem1 chem2 phy1
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.textutil import normalize_pdf_math  # noqa: E402

TESS = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSDATA = str(ROOT / "tessdata")
DATA_DIR = ROOT / "data"

# ---------------------------------------------------------------------------
# Panjeree / Saroda / Bijoy ANSI -> Unicode Bangla converter
# ---------------------------------------------------------------------------
_PANJ_MULTI = [
    ("Av", "আ"),
    ("A", "অ"),
    ("B", "ই"),
    ("C", "ঈ"),
    ("D", "উ"),
    ("E", "ঊ"),
    ("F", "ঋ"),
    ("‰", "এ"),
    ("I", "ও"),
    ("J", "ঔ"),
    # Pre-composed conjuncts & special glyphs in Panjeree/Bijoy
    ("Õ©", "স্থ"), ("Õ¦", "স্ত"), ("Õ·", "স্প"), ("Õ•", "স্ক"), ("Õ", "স্"),
    ("Á²", "ম্ন"), ("Á¼", "ম্ব"), ("Á¿", "ম্ভ"), ("Á·", "ম্প"), ("Á", "ম্"),
    ("®²", "ন্ন"), ("®¼", "ন্ব"), ("®", "ন্"),
    ("¯¦", "ন্ত"), ("¯§", "ন্তু"), ("¯", "ন্"),
    ("±`", "ন্দ"), ("±", "ন্"),
    ("´£", "ণ্ড"), ("´Ö", "ন্স"), ("´Ÿ", "ন্ট"), ("´", "ন্"),
    ("«¼", "দ্ব"), ("«¬", "দ্ধ"), ("«¿", "দ্ভ"), ("«", "দ্"),
    ("Ó¤", "ষ্ঠ"), ("Ó¡", "ষ্ট"), ("Ó", "ষ্"),
    ("Í¸", "ল্প"), ("ÍÏ", "ল্ল"), ("Í", "ল্"),
    ("µ¦", "প্ত"), ("µÏ", "প্ল"), ("µ", "প্"),
    ("¥Ÿ", "ণ্ট"), ("¥", "ণ্"),
    ("º¬", "ব্ধ"), ("º", "ব্"),
    ("œQ", "চ্ছ"), ("œP", "চ্চ"), ("œ", "চ্"),
    ("Þ", "ক্ষ"), ("ò", "ত্র"), ("î", "ত্ত"), ("Ý", "ক্স"), ("Ú", "ক্ত"), ("æ", "জ্ঞ"),
    ("Ù", "ক্ট"), ("â", "ঙ্ক"), ("ñ", "ত্ম"), ("ó", "দ্দ"), ("ç", "ঞ্চ"),
    ("í", "ণ্ড"), ("à", "গু"), ("÷", "শু"), ("ü", "হু"), ("×", "্ন"),
    ("©", "্থ"), ("¦", "্ত"), ("§", "্তু"), ("¡", "্ট"), ("¤", "্ঠ"),
    ("¬", "্ধ"), ("·", "্প"), ("¿", "্ভ"), ("•", "্ক"), ("¸", "গু"),
    ("½", "্ব"), ("»", "্ব"), ("¼", "্ব"), ("²", "্ন"), ("£", "্ড"),
    ("Ö", "্র"), ("É", "্র"), ("Ç", "্র"), ("Ë", "্র"), ("Ì", "্র"),
    ("Å", "্য"), ("Æ", "\uE001"),  # placeholder for ref (moves before previous consonant cluster)
    # Vowels / kar signs (pre-base kar G/ˆ/‡/w/Š handled in reordering pass)
    ("v", "া"), ("x", "ী"), ("y", "ু"), ("z", "ু"), ("‚", "ু"),
    ("ƒ", "ূ"), ("…", "ূ"), ("„", "ূ"), ("~", "ূ"), ("†", "ৃ"),
    ("w", "\uE002"),  # i-kar (ি)
    ("G", "\uE003"), ("ˆ", "\uE003"), ("‡", "\uE003"),  # e-kar (ে)
    ("Š", "\uE004"),  # oi-kar (ৈ)
    ("Œ", "\uE005"),  # ou-kar right part (combine with pre-base e-kar -> ৌ)
    # Consonants
    ("K", "ক"), ("L", "খ"), ("M", "গ"), ("N", "ঘ"), ("O", "ঙ"),
    ("P", "চ"), ("Q", "ছ"), ("R", "জ"), ("S", "ঝ"), ("T", "ঞ"),
    ("U", "ট"), ("V", "ঠ"), ("W", "ড"), ("X", "ঢ"), ("Y", "ণ"),
    ("Z", "ত"), ("_", "থ"), ("^", "থ"), ("`", "দ"), ("a", "ধ"), ("b", "ন"),
    ("c", "প"), ("d", "ফ"), ("e", "ব"), ("f", "ভ"), ("g", "ম"),
    ("h", "য"), ("i", "র"), ("j", "ল"), ("k", "শ"), ("l", "ষ"), ("m", "স"), ("n", "হ"),
    ("o", "ড়"), ("p", "ঢ়"), ("q", "য়"), ("r", "ৎ"), ("s", "ং"), ("t", "ঃ"), ("u", "ঁ"),
    ("|", "।"),
    # Bengali digits in Panjeree
    ("0", "০"), ("1", "১"), ("2", "২"), ("3", "৩"), ("4", "৪"),
    ("5", "৫"), ("6", "৬"), ("7", "৭"), ("8", "৮"), ("9", "৯"),
]

# Build regex for single-pass longest-first replacement
_PANJ_MULTI.sort(key=lambda kv: -len(kv[0]))
_PANJ_MAP = dict(_PANJ_MULTI)
_PANJ_RE = re.compile("|".join(re.escape(k) for k, _ in _PANJ_MULTI))

# Consonant cluster: one or more consonants (including nukta forms য়/ড়/ঢ়) joined by hasanta (্)
_CONS = r"(?:[ক-হ\u09dc\u09dd\u09df]\u09bc?)"
_CLUSTER = rf"(?:{_CONS}্)*{_CONS}(?:্[যরব])?"


def panjeree_to_unicode(text: str) -> str:
    """Convert Panjeree / Saroda / Bijoy ANSI Bangla text to standard Unicode Bangla."""
    if not text:
        return ""
    s = _PANJ_RE.sub(lambda m: _PANJ_MAP[m.group(0)], text)
    # Normalize to NFC so য়/ড়/ঢ় are atomic single codepoints before reordering kar signs
    s = unicodedata.normalize("NFC", s)
    # 1. Ref (\uE001) comes AFTER the consonant cluster in Bijoy -> move to "র্" BEFORE cluster
    s = re.sub(rf"({_CLUSTER}(?:[া-ৌঁংঃ])?)\uE001", lambda m: "র্" + m.group(1), s)
    s = s.replace("\uE001", "র্")
    # 2. Pre-base vowel signs (\uE002=ি, \uE003=ে, \uE004=ৈ) precede the consonant cluster -> move AFTER cluster
    #    Also handle o-kar (\uE003 + cluster + া -> cluster + ো) and ou-kar (\uE003 + cluster + \uE005 -> cluster + ৌ)
    s = re.sub(rf"\uE003((?:র্)?{_CLUSTER})া", r"\1ো", s)
    s = re.sub(rf"\uE003((?:র্)?{_CLUSTER})\uE005", r"\1ৌ", s)
    s = re.sub(rf"\uE003((?:র্)?{_CLUSTER})", r"\1ে", s)
    s = re.sub(rf"\uE002((?:র্)?{_CLUSTER})", r"\1ি", s)
    s = re.sub(rf"\uE004((?:র্)?{_CLUSTER})", r"\1ৈ", s)
    # Clean any stray markers
    s = s.replace("\uE002", "ি").replace("\uE003", "ে").replace("\uE004", "ৈ").replace("\uE005", "ৌ")
    # Fix "আ" produced by অ + া and clean double hasantas
    s = s.replace("অা", "আ").replace("্্", "্")
    return unicodedata.normalize("NFC", s)


# Math5 / Symbol special set symbols in Higher Math PDFs
_MATH5_MAP = {"Ñ": "ℝ", "—": "ℚ", "ô": "ℕ", "Ù": "ℤ", "×": "ℂ"}


def extract_math_page_text(page: pymupdf.Page) -> str:
    """Extract clean mixed Bangla + Math text from a Panjeree/Times New Roman PDF page."""
    lines_out = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            parts = []
            for span in line.get("spans", []):
                txt = span.get("text", "")
                if not txt:
                    continue
                font = span.get("font", "")
                if any(k in font for k in ("Panjeree", "Saroda", "Sutonny", "Sulekha")):
                    parts.append(panjeree_to_unicode(txt))
                elif "Math5" in font:
                    parts.append("".join(_MATH5_MAP.get(c, c) for c in txt))
                elif "Math4" in font:
                    # Decorative dotted line before equation numbers
                    if set(txt.strip()) <= {"”", "“", "."}:
                        parts.append(" ")
                    else:
                        parts.append(normalize_pdf_math(txt))
                elif "Wingdings" in font:
                    parts.append(" ")
                else:
                    cleaned = normalize_pdf_math(txt)
                    # Remove matrix bracket PUA glyph fragments that aren't in PDF_SYMBOL_MAP
                    cleaned = re.sub(r"[\uf000-\uf0ff]", " ", cleaned)
                    parts.append(cleaned)
            joined = re.sub(r"[ \t]+", " ", "".join(parts)).strip()
            if joined:
                lines_out.append(joined)
    return "\n".join(lines_out)


# ---------------------------------------------------------------------------
# Book configurations (6 full Bangladeshi HSC textbooks)
# ---------------------------------------------------------------------------
BOOK_CONFIGS = {
    "math1": {
        "pdf": "hsc_math_1.pdf",
        "out": "hsc_higher_math_1_bn.json",
        "mode": "panjeree",
        "subject": "math",
        "paper": 1,
        "book": "HSC উচ্চতর গণিত ১ম পত্র (কেতাব উদ্দীন ও রূপন্তী প্রকাশনী)",
        "offset": 0,
        "first_pdf": 5,
        "chapters": [
            (1, 5, "ম্যাট্রিক্স ও নির্ণায়ক", "Matrices & Determinants", ["ম্যাট্রিক্স", "নির্ণায়ক"]),
            (2, 95, "ভেক্টর", "Vectors", ["ভেক্টর"]),
            (3, 135, "সরলরেখা", "Straight Lines", ["সরলরেখা"]),
            (4, 257, "বৃত্ত", "Circles", ["বৃত্ত"]),
            (5, 341, "বিন্যাস ও সমাবেশ", "Permutations & Combinations", ["বিন্যাস", "সমাবেশ"]),
            (6, 373, "ত্রিকোণমিতিক অনুপাত", "Trigonometric Ratios", ["ত্রিকোণমিতিক অনুপাত"]),
            (7, 411, "সংযুক্ত কোণের ত্রিকোণমিতিক অনুপাত", "Trigonometry of Compound Angles", ["সংযুক্ত কোণ"]),
            (8, 501, "ফাংশন ও ফাংশনের লেখচিত্র", "Functions & Graphs", ["ফাংশন"]),
            (9, 575, "অন্তরীকরণ", "Differentiation", ["অন্তরীকরণ"]),
            (10, 697, "যোগজীকরণ", "Integration", ["যোগজীকরণ"]),
        ],
    },
    "math2": {
        "pdf": "hsc_math_2.pdf",
        "out": "hsc_higher_math_2_bn.json",
        "mode": "panjeree",
        "subject": "math",
        "paper": 2,
        "book": "HSC উচ্চতর গণিত ২য় পত্র (কেতাব উদ্দীন ও রূপন্তী প্রকাশনী)",
        "offset": 0,
        "first_pdf": 5,
        "chapters": [
            (1, 5, "বাস্তব সংখ্যা ও অসমতা", "Real Numbers & Inequalities", ["বাস্তব সংখ্যা", "অসমতা"]),
            (2, 43, "যোগাশ্রয়ী প্রোগ্রাম", "Linear Programming", ["যোগাশ্রয়ী"]),
            (3, 97, "জটিল সংখ্যা", "Complex Numbers", ["জটিল সংখ্যা"]),
            (4, 159, "বহুপদী ও বহুপদী সমীকরণ", "Polynomials & Polynomial Equations", ["বহুপদী"]),
            (5, 245, "দ্বিপদী বিস্তৃতি", "Binomial Expansion", ["দ্বিপদী"]),
            (6, 301, "কনিক", "Conics", ["কনিক", "পরাবৃত্ত", "উপবৃত্ত", "অধিবৃত্ত"]),
            (7, 423, "বিপরীত ত্রিকোণমিতিক ফাংশন ও ত্রিকোণমিতিক সমীকরণ", "Inverse Trig & Trig Equations", ["বিপরীত ত্রিকোণমিতিক"]),
            (8, 511, "স্থিতিবিদ্যা", "Statics", ["স্থিতিবিদ্যা"]),
            (9, 605, "সমতলে বস্তুকণার গতি", "Motion in a Plane", ["সমতলে বস্তুকণার"]),
            (10, 687, "বিস্তার পরিমাপ ও সম্ভাবনা", "Measures of Dispersion & Probability", ["বিস্তার পরিমাপ", "সম্ভাবনা"]),
        ],
    },
    "phy2": {
        "pdf": "hsc_physics_2.pdf",
        "out": "hsc_physics_2_bn.json",
        "mode": "ocr",
        "subject": "physics",
        "paper": 2,
        "book": "HSC পদার্থবিজ্ঞান ২য় পত্র (ড. আমির হোসেন খান ও মো. ইসহাক)",
        "offset": 17,
        "first_pdf": 18,
        "chapters": [
            (1, 1, "তাপগতিবিদ্যা", "Thermodynamics", ["তাপগতিবিদ্যা"]),
            (2, 89, "স্থির তড়িৎ", "Static Electricity", ["স্থির তড়িৎ"]),
            (3, 195, "চল তড়িৎ", "Current Electricity", ["চল তড়িৎ"]),
            (4, 305, "তড়িৎ প্রবাহের চৌম্বক ক্রিয়া ও চুম্বকত্ব", "Magnetic Effects of Current & Magnetism", ["চৌম্বক ক্রিয়া", "চুম্বকত্ব"]),
            (5, 395, "তাড়িতচৌম্বক আবেশ ও পরিবর্তী প্রবাহ", "Electromagnetic Induction & AC", ["তাড়িতচৌম্বক আবেশ", "পরিবর্তী প্রবাহ"]),
            (6, 449, "জ্যামিতিক আলোকবিজ্ঞান", "Geometrical Optics", ["জ্যামিতিক আলোক"]),
            (7, 549, "ভৌত আলোকবিজ্ঞান", "Physical Optics", ["ভৌত আলোক"]),
            (8, 619, "আধুনিক পদার্থবিজ্ঞানের সূচনা", "Introduction to Modern Physics", ["আধুনিক পদার্থ"]),
            (9, 715, "পরমাণুর মডেল ও নিউক্লিয়ার পদার্থবিজ্ঞান", "Atomic Model & Nuclear Physics", ["পরমাণুর মডেল", "নিউক্লিয়ার"]),
            (10, 795, "সেমিকন্ডাক্টর ও ইলেকট্রনিক্স", "Semiconductor & Electronics", ["সেমিকন্ডাক্টর", "ইলেকট্রনিক"]),
            (11, 903, "জ্যোতির্বিজ্ঞান", "Astronomy", ["জ্যোতির্বিজ্ঞান"]),
        ],
    },
    "phy1": {
        "pdf": "hsc_physics_1.pdf",
        "out": "hsc_physics_1_bn.json",
        "mode": "ocr",
        "subject": "physics",
        "paper": 1,
        "book": "HSC পদার্থবিজ্ঞান ১ম পত্র (ড. শাহজাহান তপন)",
        "offset": 13,
        "first_pdf": 14,
        "chapters": [
            (1, 1, "ভৌতজগৎ ও পরিমাপ", "Physical World & Measurement", ["ভৌতজগৎ", "পরিমাপ"]),
            (2, 55, "ভেক্টর", "Vectors", ["ভেক্টর"]),
            (3, 141, "গতিবিদ্যা", "Dynamics", ["গতিবিদ্যা"]),
            (4, 236, "নিউটনীয় বলবিদ্যা", "Newtonian Mechanics", ["নিউটনীয়"]),
            (5, 351, "কাজ, শক্তি ও ক্ষমতা", "Work, Energy & Power", ["কাজ, শক্তি", "শক্তি ও ক্ষমতা"]),
            (6, 418, "মহাকর্ষ ও অভিকর্ষ", "Gravitation & Gravity", ["মহাকর্ষ", "অভিকর্ষ"]),
            (7, 480, "পদার্থের গাঠনিক ধর্ম", "Structural Properties of Matter", ["গাঠনিক ধর্ম"]),
            (8, 562, "পর্যাবৃত্ত গতি", "Periodic Motion", ["পর্যাবৃত্ত গতি"]),
            (9, 633, "তরঙ্গ", "Waves", ["তরঙ্গ"]),
            (10, 720, "আদর্শ গ্যাস ও গ্যাসের গতিতত্ত্ব", "Ideal Gas & Kinetic Theory of Gases", ["আদর্শ গ্যাস", "গতিতত্ত্ব"]),
        ],
    },
    "chem1": {
        "pdf": "hsc_chemistry_1.pdf",
        "out": "hsc_chemistry_1_bn.json",
        "mode": "ocr",
        "subject": "chemistry",
        "paper": 1,
        "book": "HSC রসায়ন ১ম পত্র (প্রফেসর হাজারী ও নাগ)",
        "offset": 0,
        "first_pdf": 1,
        "chapters": [
            (1, 1, "ল্যাবরেটরির নিরাপদ ব্যবহার", "Safe Use of Laboratory", ["ল্যাবরেটরির নিরাপদ"]),
            (2, 42, "গুণগত রসায়ন", "Qualitative Chemistry", ["গুণগত রসায়ন"]),
            (3, 155, "মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন", "Periodic Properties & Chemical Bonding", ["পর্যায়বৃত্ত ধর্ম", "রাসায়নিক বন্ধন"]),
            (4, 300, "রাসায়নিক পরিবর্তন", "Chemical Changes", ["রাসায়নিক পরিবর্তন"]),
            (5, 450, "কর্মমুখী রসায়ন", "Vocational Chemistry", ["কর্মমুখী রসায়ন"]),
        ],
    },
    "chem2": {
        "pdf": "hsc_chemistry_2.pdf",
        "out": "hsc_chemistry_2_bn.json",
        "mode": "ocr",
        "subject": "chemistry",
        "paper": 2,
        "book": "HSC রসায়ন ২য় পত্র (প্রফেসর হাজারী ও নাগ)",
        "offset": 0,
        "first_pdf": 1,
        "chapters": [
            (1, 1, "পরিবেশ রসায়ন", "Environmental Chemistry", ["পরিবেশ রসায়ন"]),
            (2, 118, "জৈব রসায়ন", "Organic Chemistry", ["জৈব রসায়ন"]),
            (3, 355, "পরিমাণগত রসায়ন", "Quantitative Chemistry", ["পরিমাণগত রসায়ন"]),
            (4, 470, "তড়িৎ রসায়ন", "Electrochemistry", ["তড়িৎ রসায়ন"]),
            (5, 575, "অর্থনৈতিক রসায়ন", "Economic Chemistry", ["অর্থনৈতিক রসায়ন"]),
        ],
    },
}


def _ocr_batch(args: tuple[str, list[int], int]) -> list[tuple[int, str]]:
    """Worker: open PDF once, rasterize grayscale PNGs, run Tesseract via stdin."""
    pdf_path, pdf_pages, dpi = args
    env = dict(os.environ, OMP_THREAD_LIMIT="1")
    doc = pymupdf.open(pdf_path)
    out = []
    for p1 in pdf_pages:
        try:
            pix = doc[p1 - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
            png = pix.tobytes("png")
            r = subprocess.run(
                [TESS, "stdin", "stdout", "--tessdata-dir", TESSDATA, "-l", "ben+eng", "--psm", "6"],
                input=png,
                capture_output=True,
                env=env,
                timeout=45,
            )
            txt = r.stdout.decode("utf-8", errors="replace")
        except Exception:
            txt = ""
        out.append((p1, txt))
    doc.close()
    return out


def _detect_chapter(printed_page: int, top_lines: str, chapters: list[tuple], cur_ch: tuple | None) -> tuple:
    """Detect chapter from running header first, falling back to page-start map."""
    for ch in chapters:
        if any(h in top_lines for h in ch[4]):
            return ch
    chosen = chapters[0]
    for ch in chapters:
        if printed_page >= ch[1]:
            chosen = ch
    # Prefer monotonic header state when within +-35 pages of default boundary
    if cur_ch is not None and abs(printed_page - chosen[1]) <= 35:
        return cur_ch
    return chosen


def _clean_and_chunk(raw_text: str, min_chunk: int = 650, max_chunk: int = 1400) -> list[str]:
    """Strip headers/noise and merge paragraphs into ~700-1400 char searchable chunks."""
    lines = []
    for i, ln in enumerate(raw_text.splitlines()):
        s = re.sub(r"[ \t]+", " ", ln).strip()
        if not s:
            lines.append("")
            continue
        # Drop pure running header/footer lines on first 2 lines
        if i < 2 and len(s) < 65 and re.search(
            r"পদার্থবিজ্ঞান|রসায়ন[\s\-–—_]*[প্রথমদ্বিতীয়]+|উচ্চতর গণিত সমাধান", s
        ):
            continue
        # Drop isolated page numbers
        if re.fullmatch(r"[০-৯\d\-–—.\s]{1,8}", s):
            continue
        lines.append(s)

    paras, cur = [], []
    for block in re.split(r"\n\s*\n", "\n".join(lines)):
        b = " ".join(x for x in block.splitlines() if x)
        if not b:
            continue
        cur.append(b)
        if sum(len(c) for c in cur) >= min_chunk:
            paras.append(" ".join(cur))
            cur = []
    if cur:
        tail = " ".join(cur)
        if paras and len(tail) < 250 and len(paras[-1]) + len(tail) <= max_chunk + 200:
            paras[-1] += " " + tail
        else:
            paras.append(tail)

    chunks = []
    for p in paras:
        p = re.sub(r"\s+", " ", p).strip()
        # Split oversized chunks cleanly on sentence boundaries
        while len(p) > max_chunk:
            cut = p.rfind("।", min_chunk, max_chunk)
            if cut == -1:
                cut = p.rfind(". ", min_chunk, max_chunk)
            if cut == -1:
                cut = p.rfind(" ", min_chunk, max_chunk)
            if cut == -1:
                cut = max_chunk
            chunks.append(p[: cut + 1].strip())
            p = p[cut + 1 :].strip()
        if p:
            chunks.append(p)

    # Quality filter
    good = []
    for c in chunks:
        letters = len(re.findall(r"[ঀ-৿A-Za-z]", c))
        if letters < 35 or letters / max(len(c), 1) < 0.35:
            continue
        good.append(c)
    return good


def ingest_book(key: str, pdf_dir: Path, workers: int, dpi: int, force: bool) -> dict:
    cfg = BOOK_CONFIGS[key]
    pdf_path = pdf_dir / cfg["pdf"]
    out_path = DATA_DIR / cfg["out"]
    if out_path.exists() and not force:
        existing = json.loads(out_path.read_text("utf-8"))
        print(f"[SKIP] {key}: {out_path.name} already exists ({len(existing)} chunks)")
        return {"book": key, "chunks": len(existing), "skipped": True}

    t0 = time.time()
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    first_pdf = cfg["first_pdf"]
    pdf_pages = list(range(first_pdf, total_pages + 1))

    page_texts: dict[int, str] = {}
    if cfg["mode"] == "panjeree":
        print(f"[{key}] Extracting {len(pdf_pages)} text pages via Panjeree->Unicode...", flush=True)
        for p1 in pdf_pages:
            page_texts[p1] = extract_math_page_text(doc[p1 - 1])
        doc.close()
    else:
        doc.close()
        batch_size = 20
        batches = [
            (str(pdf_path), pdf_pages[i : i + batch_size], dpi)
            for i in range(0, len(pdf_pages), batch_size)
        ]
        print(
            f"[{key}] OCR {len(pdf_pages)} pages ({len(batches)} batches, {workers} workers, dpi={dpi})...",
            flush=True,
        )
        done = 0
        with ProcessPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_ocr_batch, b) for b in batches]
            for fut in as_completed(futs):
                for p1, txt in fut.result():
                    page_texts[p1] = txt
                    done += 1
                if done % 100 < batch_size or done == len(pdf_pages):
                    rate = done / max(time.time() - t0, 0.1)
                    print(f"  [{key}] {done}/{len(pdf_pages)} pages ({rate:.2f} p/s)", flush=True)

    # Assemble chunks in page order so running chapter detection carries forward smoothly
    rows = []
    cur_ch = None
    paper = cfg["paper"]
    for p1 in pdf_pages:
        txt = page_texts.get(p1, "")
        if not txt.strip():
            continue
        printed = max(1, p1 - cfg["offset"])
        top_lines = " ".join(txt.splitlines()[:3])
        cur_ch = _detect_chapter(printed, top_lines, cfg["chapters"], cur_ch)
        ch_no, _, ch_bn, ch_en, _ = cur_ch
        for chunk_text in _clean_and_chunk(txt):
            rows.append(
                {
                    "subject": cfg["subject"],
                    "language": "bn",
                    "book": cfg["book"],
                    "klass": "11-12",
                    "chapter_no": ch_no,
                    "chapter": f"পত্র {paper} · {ch_bn}",
                    "chapter_en": f"Paper {paper} · {ch_en}",
                    "page": printed,
                    "text": chunk_text,
                    "keywords": "",
                    "verified": False,
                    "source_type": "ocr",
                }
            )

    out_path.write_text(json.dumps(rows, ensure_ascii=False, indent=0), "utf-8")
    dt = time.time() - t0
    print(f"[DONE] {key}: {len(rows)} chunks -> {out_path.name} ({dt:.1f}s)", flush=True)
    return {"book": key, "chunks": len(rows), "seconds": round(dt, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf-dir", required=True)
    ap.add_argument("--books", nargs="+", default=["math1", "math2", "phy2", "chem1", "chem2", "phy1"])
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--dpi", type=int, default=120)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    pdf_dir = Path(args.pdf_dir)
    summary = []
    for key in args.books:
        if key not in BOOK_CONFIGS:
            print(f"Unknown book key: {key}")
            sys.exit(1)
        summary.append(ingest_book(key, pdf_dir, args.workers, args.dpi, args.force))
    print("SUMMARY:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
