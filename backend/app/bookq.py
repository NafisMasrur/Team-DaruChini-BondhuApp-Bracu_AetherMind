"""'Give me a question from the book': spot the request and pick a real, hand-checked NCTB exercise question.

The list is data/book_questions.json (see tools/build_book_questions.py). Requests may be in English, Bangla
or Banglish, and may name a subject, a chapter number or a topic, e.g. "solve me a question from NCTB textbook",
"ত্রিকোণমিতির একটা অংক দাও", "chapter 13 er ekta onko dao", "give me a physics problem".
"""
import json
import random
import re
from functools import lru_cache
from pathlib import Path

from . import solvers

DATA = Path(__file__).resolve().parent.parent / "data" / "book_questions.json"
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

ITEM = r"(questions?|problems?|exercises?|sums?|maths?|numericals?|প্রশ্ন|অংক|অঙ্ক|সমস্যা|গাণিতিক|proshno|prosno|onko|ongko|somossa)"
ASKING = (r"(give|solve|show|pick|ask|send|any|random|another|one more|practice|try|test|dao|daw|den|din|dite|koro|korao|chai|"
          r"দাও|দিন|দেন|দাও|করো|কর|করাও|চাই|দেখাও|আরেকটা|একটা|একটি)")
BOOK = r"(book|textbook|nctb|boi|বই|বোর্ড|পাঠ্য)"

SUBJECTS = {
    "math": r"(math|গণিত|অংক|অঙ্ক|gonit|onko)",
    "physics": r"(physics|পদার্থ|podartho)",
    "chemistry": r"(chemistry|chem\b|রসায়ন|রসায়ন|rosayon)",
}
TOPICS = {  # topic word -> problem types it covers
    r"(trig|height|elevation|depression|ত্রিকোণ|উচ্চতা|উন্নতি|অবনতি|uchchota|ucchota)": ["height_distance", "angle_depression"],
    r"(series|progression|sequence|ধারা|dhara)": ["series_more", "series"],
    r"(area|mensuration|hexagon|arc|circle|ক্ষেত্রফল|পরিমিতি|ষড়ভুজ|ষড়ভুজ|বৃত্ত|khetrofol)": ["mensuration", "mensuration_more"],
    r"(ratio|proportion|অনুপাত|সমানুপাত|onupat)": ["ratio_numbers", "profit_loss_ratio", "similar_triangles"],
    r"(triangle|ত্রিভুজ|tribhuj)": ["triangle_inequality", "mensuration", "mensuration_more", "similar_triangles"],
    r"(set|venn|সেট|ভেন)": ["venn_count"],
    r"(root|বর্গমূল)": ["sqrt_approx"],
    r"(pressure|চাপ)": ["phy_pressure"],
    r"(current|resistance|ohm|রোধ|প্রবাহ|capacitor|electric|charge|তড়িৎ|তড়িৎ)": ["phy_ohm", "phy_capacitor", "phy_coulomb"],
    r"(energy|kinetic|শক্তি)": ["phy_energy", "phy_capacitor"],
    r"(mole|মোল|gas|গ্যাস|stp)": ["chem_mole"],
}


@lru_cache(maxsize=1)
def bank() -> list[dict]:
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []


def _chapter(low: str) -> int | None:
    m = re.search(r"(chapter|ch\.?|adhyay|odhyay|অধ্যায়|অধ্যায়)\s*(\d{1,2})", low) or re.search(r"(\d{1,2})\s*(no\.?|নং|নম্বর)?\s*(chapter|অধ্যায়|অধ্যায়)", low)
    if not m:
        return None
    return int(next(g for g in m.groups() if g and g.isdigit()))


def is_request(text: str) -> bool:
    """A request for a question, not a question itself (a question has its own numbers to solve)."""
    low = text.lower().translate(BN_DIGITS)
    rest = re.sub(r"(chapter|ch\.?|adhyay|odhyay|অধ্যায়|অধ্যায়)\s*\d{1,2}|\d{1,2}\s*(no\.?|নং|নম্বর)?\s*(chapter|অধ্যায়|অধ্যায়)", " ", low)
    if re.search(r"\d", rest) or len(low) > 160:
        return False
    if not re.search(ITEM, low):
        return False
    return bool(re.search(BOOK, low) or re.search(ASKING, low))


def pick(text: str, lang: str, exclude: set[str] | None = None) -> dict | None:
    """The best-fitting question for the request; random among equals. None if the list is empty."""
    items = bank()
    if not items:
        return None
    low = text.lower().translate(BN_DIGITS)
    pool = items
    subj = [s for s, rx in SUBJECTS.items() if re.search(rx, low)]
    if subj:
        pool = [q for q in pool if q["subject"] in subj] or pool
    ch = _chapter(low)
    if ch:
        pool = [q for q in pool if q["chapter_no"] == ch] or pool
    types = [t for rx, ts in TOPICS.items() if re.search(rx, low) for t in ts]
    if types:
        pool = [q for q in pool if q["type"] in types] or pool
    # Every question has a Bangla and an English text, so the reply language doesn't narrow the choice.
    # The same question can appear as a Bangla entry and an English entry, so a
    # recent pick must exclude both wordings, not just the entry's own text.
    seen = exclude or set()
    fresh = [q for q in pool if not ({q.get("text"), q.get("text_bn"), q.get("text_en")} & seen)]
    return random.choice(fresh or pool)


def find(text: str) -> dict | None:
    """The bank entry whose checked text this is (an earlier pick), if any."""
    return next((q for q in bank() if q["text"] == text), None)


TO_BN = re.compile(r"^(please |pls |plz )?((in|into|to) (bangla|bengali|bangali)|translate( it)?( (in|into|to) (bangla|bengali))?|"
                   r"(bangla|bengali)( te| y| e| a)?( bolo| lekho| dao| please| plz| koro)*|banglay( bolo| lekho| dao)*|"
                   r"বাংলায়|বাংলাতে|বাংলা ভাষায়|বাংলায়)( (বলো|বলুন|লেখো|লিখে দাও|দাও|বুঝাও|বোঝাও|please|pls))*[.!?।]*$", re.I)
TO_EN = re.compile(r"^(please |pls |plz )?((in|into|to) english|english( e| a)?( bolo| lekho| dao| please| plz)*|"
                   r"ইংরেজিতে|ইংরেজিতে|ইংলিশে)( (বলো|বলুন|লেখো|দাও|please|pls))*[.!?।]*$", re.I)


def language_switch(text: str) -> str | None:
    """'in bangla', 'বাংলায় বলো', 'bangla te bolo', 'in English' -> 'bn' / 'en'. Only short messages that ask for nothing else."""
    t = re.sub(r"\s+", " ", text.strip().lower())
    if len(t) > 40:
        return None
    t = re.sub(r"^(can you |could you |pls |please )?(say|tell|explain|answer|write|show)( (it|this|that|me))? ", "", t)
    t = re.sub(r"^(eta|ota|ei ta|এটা|এটি|ওটা) ", "", t)
    if TO_BN.match(t):
        return "bn"
    if TO_EN.match(t):
        return "en"
    return None


def topic_name(q: dict, lang: str) -> str:
    sv = solvers.REGISTRY.get(q["type"])
    return (sv.name_bn if lang == "bn" else sv.name_en) if sv else q["type"]
