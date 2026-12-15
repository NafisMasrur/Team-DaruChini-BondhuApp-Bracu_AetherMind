"""Curated figure bank (Layer 2): common NCTB figure questions with the
figure's data tagged by hand in data/figure_bank.json.

Matching is deliberately strict: an entry only matches on its distinctive
keywords (or an explicit request for a figure-bank question), so a generic
"পাশের চিত্রে ∠ECD = কত?" never silently becomes a different figure.
"""
import json
import re
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / "data" / "figure_bank.json").read_text(encoding="utf-8"))
FIGURES = DATA["figures"]

BANK_ASK = re.compile(r"figure bank|চিত্রের অংক দাও|চিত্রের গণিত দাও|figure math|figure question দাও", re.I)


def match(text: str):
    """The bank entry this question is about, or None."""
    low = text.lower()
    best, best_len = None, 0
    for entry in FIGURES:
        for kw in entry["keywords"]:
            if kw.lower() in low and len(kw) > best_len:
                best, best_len = entry, len(kw)
    return best


def pick(text: str, recent_ids=()):
    """A bank entry to practise: chapter/type words in the ask narrow it down."""
    pool = FIGURES
    m = re.search(r"(?:chapter|অধ্যায়)\s*(\d{1,2})", text.lower())
    if m:
        pool = [e for e in pool if e["chapter"] == int(m.group(1))] or pool
    for e in pool:
        if e["id"] not in recent_ids:
            return e
    return pool[0] if pool else None
