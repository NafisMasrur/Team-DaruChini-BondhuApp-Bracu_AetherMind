"""Small helpers for Bangla, Banglish and English text."""
import re

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
EN_TO_BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
BANGLA_RE = re.compile(r"[ঀ-৿]")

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
