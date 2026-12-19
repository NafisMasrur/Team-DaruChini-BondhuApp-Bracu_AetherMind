"""Small helpers for Bangla, Banglish and English text."""
import re

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
EN_TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
BANGLA_RE = re.compile(r"[ঀ-৿]")

# PDF Symbol / MathType Private-Use-Area glyphs (common in Bangladeshi HSC/SSC textbook PDFs)
PDF_SYMBOL_MAP = str.maketrans({
    "\uf0ce": "∈", "\uf0cf": "∉", "\uf0a3": "≤", "\uf0b3": "≥", "\uf0b9": "≠",
    "\uf02d": "-", "\uf02b": "+", "\uf03d": "=", "\uf03c": "<", "\uf03e": ">",
    "\uf0b1": "±", "\uf0b4": "×", "\uf0b8": "÷", "\uf0a5": "∞", "\uf0d6": "√",
    "\uf0c8": "∪", "\uf0c7": "∩", "\uf0cc": "⊂", "\uf0cd": "⊆", "\uf0c6": "∅",
    "\uf0b0": "°", "\uf0de": "⇒", "\uf0db": "⇔", "\uf022": "∀", "\uf024": "∃",
    "\uf028": "(", "\uf029": ")", "\uf05b": "[", "\uf05d": "]", "\uf07b": "{", "\uf07d": "}",
    "\u2013": "-", "\u2014": "-", "\u2212": "-",
})


def normalize_pdf_math(text: str) -> str:
    """Repair Private-Use-Area Symbol/MathType glyphs pasted from Bangladeshi textbook PDFs."""
    if not text:
        return text
    t = text.translate(PDF_SYMBOL_MAP)
    # Collapse spaced unary minus inside intervals/inequalities: "(– 1, 2]" -> "(-1, 2]"
    t = re.sub(r"([(\[{,:<>=≤≥∈])\s*-\s+(\d)", r"\1 -\2", t)
    t = re.sub(r"^\s*-\s+(\d)", r"-\1", t)
    return t

# Common Banglish words students type. Enough to tell Banglish from English.
BANGLISH_WORDS = {
    "ki", "koto", "kivabe", "keno", "ami", "amar", "tumi", "bujhi", "bujhina", "bujhte", "parchi", "parina",
    "korbo", "kore", "koro", "hobe", "hoy", "ache", "nai", "na", "ar", "theke", "er", "jonno", "chaya",
    "uchchota", "uchota", "kon", "dao", "bolo", "bujhao", "eta", "ota", "kemne", "shomadhan", "onko",
    "ongko", "proshno", "salok", "bhai", "apu", "plz", "dekhao", "moi", "durotto", "vumi", "bhumi",
}


def to_ascii_digits(text: str) -> str:
    return text.translate(BN_DIGITS)


def to_bn_digits(text: str) -> str:
    return str(text).translate(EN_TO_BN)


def detect_language(text: str) -> str:
    """Return 'bn', 'banglish' or 'en'."""
    if BANGLA_RE.search(text):
        return "bn"
    words = set(re.findall(r"[a-z]+", text.lower()))
    if len(words & BANGLISH_WORDS) >= 1 and len(words & BANGLISH_WORDS) / max(len(words), 1) >= 0.15:
        return "banglish"
    return "en"


def tokens(text: str) -> list[str]:
    text = to_ascii_digits(text.lower())
    return [t for t in re.findall(r"[ঀ-৿]+|[a-z]+|\d+(?:\.\d+)?", text) if len(t) > 1 or t.isdigit()]


def reply_lang(lang: str) -> str:
    """Banglish questions get Bangla-script answers, which students read more easily, unless the app is set to English."""
    return "en" if lang == "en" else "bn"
