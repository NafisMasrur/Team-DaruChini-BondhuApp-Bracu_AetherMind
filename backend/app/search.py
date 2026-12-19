"""Find the NCTB / HSC textbook passage that answers a question (100% offline BM25 + optional embeddings).

Two scores are combined:
  * keyword overlap (BM25) with inverted postings, Bangla stem matching, Banglish transliteration,
    and bidirectional English <-> Bangla <-> Banglish scientific synonym expansion (works 100% offline)
  * embedding cosine similarity, when an AI provider is set and passages have embeddings

The keyword index is built once in memory and rebuilt when passages change. With inverted postings,
12,000+ SSC & HSC passages search in a few milliseconds.
"""
import itertools
import math
import re
from collections import Counter
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import llm
from .models import NctbChunk
from .textutil import tokens

STOP = {"what", "is", "the", "a", "an", "of", "in", "and", "to", "how", "why", "does", "do", "ki", "keno",
        "kivabe", "koto", "er", "ar", "কী", "কি", "কেন", "কীভাবে", "কিভাবে", "হয়", "হয়", "এর", "ও", "এবং",
        "বলো", "বুঝিয়ে", "explain", "tell", "me", "about", "please", "plz", "bolo", "bujhao", "যে", "করে",
        "হলে", "বলা", "কাকে", "বলে", "for", "are", "this", "that", "with", "by", "be", "it", "দাও", "কর", "করো",
        "state", "define", "write", "give", "describe", "mean", "meaning", "বলতে", "বোঝায়", "লিখ", "লেখ", "লেখো"}

# Bidirectional bilingual scientific & math synonym groups (English <-> Bangla <-> OCR variants <-> Banglish).
# Kept tight (no overly generic words mixed into specific terms) so IDF stays sharp.
SYNONYM_GROUPS: list[tuple[str, ...]] = [
    # Thermodynamics & Physics 2nd Paper
    ("planck", "প্ল্যাঙ্ক", "প্ল্যাংক", "প্লাঙ্ক", "প্লাংক", "প্ল্যাঙ্কের", "প্লাঙ্কের", "প্ল্যাড্ক", "প্লাঙ্কের"),
    ("statement", "বিবৃতি", "বিবৃতিটি", "বিবৃতিসমূহ", "bibriti"),
    ("clausius", "ক্লসিয়াস", "ক্লসিয়াসের", "ক্লসিয়াস"),
    ("kelvin", "কেলভিন", "কেলভিনের"),
    ("carnot", "কার্নো", "কার্নোর"),
    ("thermodynamics", "তাপগতিবিদ্যা", "তাপগতিবিদ্যার", "tapgotibidya"),
    ("entropy", "এনট্রপি", "এন্ট্রপি", "এনট্রপির"),
    ("isothermal", "সমোষ্ণ"),
    ("adiabatic", "রুদ্ধতাপীয়", "রুদ্ধতাপীয়"),
    ("reversible", "প্রত্যাবর্তী", "প্রত্যাগামী"),
    ("irreversible", "অপ্রত্যাবর্তী", "অপ্রত্যাগামী"),
    ("gauss", "গাউস", "গাউসের", "গস", "গসের"),
    ("coulomb", "কুলম্ব", "কুলম্বের"),
    ("capacitor", "capacitance", "ধারক", "ধারকত্ব"),
    ("kirchhoff", "কার্শফ", "কির্শফ", "কার্শফের", "কির্শফের"),
    ("wheatstone", "হুইটস্টোন"),
    ("ohm", "ওহম", "ওহমের", "ওমের"),
    ("faraday", "ফ্যারাডে", "ফ্যারাডের"),
    ("lenz", "লেঞ্জ", "লেন্জ", "লেঞ্জের", "লেন্জের"),
    ("ampere", "অ্যাম্পিয়ার", "আযাম্পিয়ার"),
    ("lorentz", "লরেঞ্জ", "লরেন্জ"),
    ("biot", "বায়ো", "বায়োট"),
    ("savart", "স্যাভার্ট", "সাভার্ট"),
    ("fermat", "ফার্মা", "ফার্মাট"),
    ("huygens", "হাইগেনস", "হাইগেনসের"),
    ("interference", "ব্যতিচার"),
    ("diffraction", "অপবর্তন"),
    ("polarization", "সমবর্তন"),
    ("relativity", "আপেক্ষিকতা", "আপেক্ষিক"),
    ("photoelectric", "ফটোতড়িৎ", "আলোকতড়িৎ", "ফটোইলেকট্রিক"),
    ("compton", "কম্পটন"),
    ("heisenberg", "হাইজেনবার্গ", "হাইসেনবার্গ"),
    ("uncertainty", "অনিশ্চয়তা"),
    ("broglie", "ব্রগলি", "ব্রগলী", "ব্রগলির"),
    ("radioactivity", "radioactive", "তেজস্ক্রিয়তা", "তেজস্ক্রিয়"),
    ("fission", "ফিশন"),
    ("fusion", "ফিউশন"),
    ("semiconductor", "সেমিকন্ডাক্টর", "অর্ধপরিবাহী"),
    ("diode", "ডায়োড"),
    ("transistor", "ট্রানজিস্টর"),
    ("rectifier", "একমুখীকরণ", "রেকটিফায়ার"),
    # Physics 1st Paper & SSC Physics
    ("newton", "নিউটন", "নিউটনের", "নিউটনীয়"),
    ("vector", "ভেক্টর"),
    ("scalar", "স্কেলার"),
    ("projectile", "প্রাস", "প্রাসের"),
    ("momentum", "ভরবেগ", "ভরবেগের", "bhorbeg", "vorbeg"),
    ("torque", "টর্ক"),
    ("inertia", "জড়তা", "জড়তা", "জড়তার"),
    ("gravitation", "gravity", "মহাকর্ষ", "অভিকর্ষ"),
    ("hooke", "হুক", "হুকের"),
    ("elasticity", "স্থিতিস্থাপকতা", "স্থিতিস্থাপক"),
    ("viscosity", "সান্দ্রতা"),
    ("pendulum", "দোলক", "দোলকের"),
    ("harmonic", "ছন্দিত", "পর্যাবৃত্ত"),
    ("doppler", "ডপলার"),
    ("acceleration", "ত্বরণ", "toron", "tworon"),
    ("velocity", "বেগ", "beg"),
    ("force", "বল", "bol"),
    ("energy", "শক্তি", "shokti"),
    ("pressure", "চাপ", "chap"),
    ("heat", "তাপ", "tap"),
    ("wave", "তরঙ্গ", "torongo"),
    ("sound", "শব্দ", "shobdo"),
    ("light", "আলো", "alo"),
    ("reflection", "প্রতিফলন", "protifolon"),
    ("refraction", "প্রতিসরণ", "protisoron"),
    ("resistance", "রোধ", "rodh"),
    ("current", "তড়িৎপ্রবাহ", "প্রবাহ", "probaho"),
    # Chemistry 1st & 2nd Paper + SSC Chemistry
    ("bohr", "বোর", "বোরের"),
    ("rutherford", "রাদারফোর্ড"),
    ("pauli", "পাউলি", "পাউলির"),
    ("exclusion", "বর্জন"),
    ("hund", "হুন্ড", "হুন্ডের"),
    ("aufbau", "আউফবাউ"),
    ("quantum", "কোয়ান্টাম"),
    ("orbital", "অরবিটাল"),
    ("hybridization", "সংকরায়ণ", "সংকরণ", "হাইব্রিডাইজেশন"),
    ("electronegativity", "তড়িৎঋণাত্মকতা"),
    ("ionization", "আয়নীকরণ"),
    ("equilibrium", "সাম্যাবস্থা"),
    ("chatelier", "শাতেলিয়ের", "শাতেলিয়ার", "শাতেলিয়ে"),
    ("hess", "হেস", "হেসের"),
    ("enthalpy", "এনথালপি"),
    ("buffer", "বাফার"),
    ("catalyst", "প্রভাবক"),
    ("boyle", "বয়েল", "বয়েলের"),
    ("charles", "চার্লস", "চার্লসের"),
    ("avogadro", "অ্যাভোগেড্রো", "অ্যাভোগ্যাড্রো", "এভোগেড্রো"),
    ("dalton", "ডাল্টন", "ডাল্টনের"),
    ("graham", "গ্রাহাম", "গ্রাহামের"),
    ("raoult", "রাউল্ট", "রাউল্টের"),
    ("markovnikov", "মার্কনিকভ", "মার্কনিকভের", "মারকনিকভ"),
    ("isomer", "isomerism", "সমানু", "সমানুতা"),
    ("benzene", "বেনজিন"),
    ("alkane", "অ্যালকেন"),
    ("alkene", "অ্যালকিন"),
    ("alkyne", "অ্যালকাইন"),
    ("alcohol", "অ্যালকোহল"),
    ("aldehyde", "অ্যালডিহাইড"),
    ("ketone", "কিটোন"),
    ("ester", "এস্টার"),
    ("titration", "টাইট্রেশন"),
    ("electrolysis", "তড়িৎবিশ্লেষণ"),
    ("oxidation", "জারণ", "jaron"),
    ("reduction", "বিজারণ", "bijaron"),
    ("solubility", "দ্রাব্যতা"),
    ("isotope", "আইসোটোপ"),
    ("acid", "এসিড", "অ্যাসিড", "esid"),
    ("base", "ক্ষার", "ক্ষারক", "khar"),
    ("atom", "পরমাণু", "poromanu"),
    ("molecule", "অণু", "onu"),
    ("mole", "মোল", "mol"),
    ("bond", "বন্ধন", "bondhon"),
    ("periodic", "পর্যায়", "porjay"),
    # Higher Math & SSC Math
    ("matrix", "matrices", "ম্যাট্রিক্স"),
    ("determinant", "নির্ণায়ক", "নির্ণায়ক"),
    ("parabola", "পরাবৃত্ত", "পরাবৃত্তের"),
    ("ellipse", "উপবৃত্ত", "উপবৃত্তের"),
    ("hyperbola", "অধিবৃত্ত", "অধিবৃত্তের"),
    ("conic", "conics", "কনিক", "কণিক"),
    ("permutation", "বিন্যাস"),
    ("combination", "সমাবেশ"),
    ("derivative", "differentiation", "অন্তরীকরণ", "অন্তরজ"),
    ("integral", "integration", "যোগজীকরণ", "সমাকলন"),
    ("complex", "জটিল"),
    ("polynomial", "বহুপদী"),
    ("binomial", "দ্বিপদী"),
    ("inequality", "অসমতা"),
    ("modulus", "পরমমান", "মডুলাস"),
    ("statics", "স্থিতিবিদ্যা"),
    ("lami", "লামি", "লামির"),
    ("probability", "সম্ভাবনা"),
    ("variance", "ভেদাঙ্ক"),
    ("circle", "বৃত্ত", "britto"),
    ("triangle", "ত্রিভুজ", "tribhuj"),
    ("logarithm", "লগারিদম", "lagarithm"),
    # Structural academic words
    ("law", "laws", "সূত্র", "সূত্রটি", "সূত্রাবলি", "sutro", "sutra"),
    ("principle", "নীতি", "নীতিটি", "niti"),
    ("theorem", "উপপাদ্য", "upopaddo"),
    ("cycle", "চক্র", "চক্রটি"),
    ("engine", "ইঞ্জিন", "ইঞ্জিনের"),
    ("efficiency", "দক্ষতা", "কর্মদক্ষতা"),
    ("effect", "ক্রিয়া", "ক্রিয়া", "প্রভাব"),
    ("rule", "নিয়ম", "নিয়ম", "নীতি"),
    ("first", "প্রথম", "prothom"),
    ("second", "দ্বিতীয়", "দ্বিতীয়", "ditiyo", "dwitiyo"),
    ("third", "তৃতীয়", "তৃতীয়", "tritiyo"),
]

_SYNONYM_MAP: dict[str, set[str]] = {}
for _grp in SYNONYM_GROUPS:
    _norm_grp = {w.lower() for w in _grp}
    for _w in _norm_grp:
        _SYNONYM_MAP.setdefault(_w, set()).update(_norm_grp)


def _synonym_forms(term: str) -> set[str]:
    """Return the term plus any cross-language/spelling synonyms."""
    t = term.lower()
    forms = {t}
    if t in _SYNONYM_MAP:
        forms.update(_SYNONYM_MAP[t])
    # Also match Bangla inflected forms whose root is in _SYNONYM_MAP (e.g. প্ল্যাঙ্কের -> প্ল্যাঙ্ক -> planck)
    if len(t) >= 4:
        for k, grp in _SYNONYM_MAP.items():
            if len(k) >= 3 and (t.startswith(k) or (len(t) >= 5 and k.startswith(t))):
                forms.update(grp)
    return forms


def expand_terms_for_highlight(query: str) -> list[str]:
    """Return query tokens plus cross-language synonyms, ordered longest-first, for excerpt/sentence extraction."""
    out: set[str] = set()
    for t in _terms(_translit(query)):
        out.update(_synonym_forms(t))
    return sorted(out, key=len, reverse=True)


def _terms(text: str) -> list[str]:
    return [t for t in tokens(text) if t not in STOP and not t.isdigit()]


@dataclass
class _Index:
    key: tuple
    ids: list[int]
    meta: list[tuple]          # (subject, language, chapter_no)
    docs: list[Counter]
    lengths: list[int]
    avg_len: float
    df: Counter
    vocab_prefix: dict         # 4-char prefix -> words, for Bangla/English suffix matching
    vocab_prefix3: dict        # 3-char prefix -> words, for short Bangla stems (হুন্ড, বোর, গস, হেস)
    postings: dict             # word -> list[doc_idx]


_index: _Index | None = None
DEBUG = False


def _get_index(db: Session) -> _Index:
    global _index
    key = tuple(db.execute(select(func.count(NctbChunk.id), func.max(NctbChunk.id))).one())
    if _index is not None and _index.key == key:
        return _index
    rows = db.execute(select(NctbChunk.id, NctbChunk.subject, NctbChunk.language, NctbChunk.chapter_no,
                             NctbChunk.text, NctbChunk.keywords, NctbChunk.chapter)).all()
    docs = [Counter(_terms(f"{r.text} {r.keywords} {r.chapter}")) for r in rows]
    lengths = [sum(d.values()) or 1 for d in docs]
    df = Counter()
    postings: dict[str, list[int]] = {}
    for i, d in enumerate(docs):
        for w in d:
            df[w] += 1
            postings.setdefault(w, []).append(i)
    prefix: dict[str, set] = {}
    prefix3: dict[str, set] = {}
    for w in df:
        if len(w) >= 4:
            prefix.setdefault(w[:4], set()).add(w)
        if len(w) >= 3 and not w.isascii():
            prefix3.setdefault(w[:3], set()).add(w)
    _index = _Index(key, [r.id for r in rows], [(r.subject, r.language, r.chapter_no) for r in rows], docs, lengths,
                    (sum(lengths) / len(lengths)) if lengths else 1.0, df, prefix, prefix3, postings)
    return _index


def _expand_single(term: str, idx: _Index) -> set[str]:
    """Match exact word; fall back to stem forms sharing its prefix only when exact word isn't in vocabulary."""
    if term in idx.df:
        return {term}
    found: set[str] = set()
    if len(term) >= 4:
        for w in idx.vocab_prefix.get(term[:4], ()):
            if w.startswith(term) or term.startswith(w):
                found.add(w)
    elif len(term) == 3 and not term.isascii():
        for w in idx.vocab_prefix3.get(term, ()):
            if w.startswith(term):
                found.add(w)
    return found


def _expand(term: str, idx: _Index) -> list[str]:
    """Expand a query term across exact stem fallback AND bidirectional English <-> Bangla scientific synonyms."""
    forms = _synonym_forms(term)
    found: set[str] = set()
    for f in forms:
        hits = _expand_single(f, idx)
        found.update(hits)
        # For cross-language synonym terms, also include Bangla possessive/inflected suffixes (e.g. প্ল্যাঙ্ক -> প্ল্যাঙ্কের)
        if len(forms) > 1 and not f.isascii() and len(f) >= 3:
            bucket = idx.vocab_prefix.get(f[:4], ()) if len(f) >= 4 else idx.vocab_prefix3.get(f, ())
            for w in bucket:
                if w.startswith(f):
                    found.add(w)
    return list(found)


# Common Banglish words in science and math questions, so "Newton er tritiyo sutro ki" can match Bangla book text.
BANGLISH = {"sutro": "সূত্র", "sutra": "সূত্র", "sotro": "সূত্র", "prothom": "প্রথম", "ditiyo": "দ্বিতীয়", "dwitiyo": "দ্বিতীয়", "tritiyo": "তৃতীয়",
            "newton": "নিউটন", "newtoner": "নিউটনের", "gati": "গতি", "goti": "গতি", "bol": "বল", "bhorbeg": "ভরবেগ", "vorbeg": "ভরবেগ", "beg": "বেগ",
            "toron": "ত্বরণ", "tworon": "ত্বরণ", "kaj": "কাজ", "shokti": "শক্তি", "khomota": "ক্ষমতা", "chap": "চাপ", "tap": "তাপ", "torongo": "তরঙ্গ",
            "shobdo": "শব্দ", "protidhoni": "প্রতিধ্বনি", "alo": "আলো", "protifolon": "প্রতিফলন", "protisoron": "প্রতিসরণ", "lens": "লেন্স",
            "dorpon": "দর্পণ", "bidyut": "বিদ্যুৎ", "probaho": "প্রবাহ", "rodh": "রোধ", "chumbok": "চুম্বক", "porimap": "পরিমাপ", "ekok": "একক",
            "poromanu": "পরমাণু", "onu": "অণু", "mol": "মোল", "moul": "মৌল", "jougo": "যৌগ", "bondhon": "বন্ধন", "somojoji": "সমযোজী",
            "ayonik": "আয়নিক", "jaron": "জারণ", "bijaron": "বিজারণ", "esid": "এসিড", "acid": "এসিড", "khar": "ক্ষার", "kharok": "ক্ষারক",
            "lobon": "লবণ", "dhatu": "ধাতু", "odhatu": "অধাতু", "porjay": "পর্যায়", "sarni": "সারণি", "isotope": "আইসোটোপ", "electron": "ইলেকট্রন",
            "proton": "প্রোটন", "neutron": "নিউট্রন", "bikriya": "বিক্রিয়া", "salokshongshleshon": "সালোকসংশ্লেষণ", "shosshon": "শ্বসন", "kosh": "কোষ",
            "ki": "কী", "kake": "কাকে", "bole": "বলে", "rashi": "রাশি", "mulod": "মূলদ", "omulod": "অমূলদ", "songkha": "সংখ্যা", "set": "সেট",
            "dhara": "ধারা", "lagarithm": "লগারিদম", "logarithm": "লগারিদম", "britto": "বৃত্ত", "tribhuj": "ত্রিভুজ",
            "bibriti": "বিবৃতি", "niti": "নীতি", "upopaddo": "উপপাদ্য", "tapgotibidya": "তাপগতিবিদ্যা", "porabritto": "পরাবৃত্ত"}


def _translit(query: str) -> str:
    words = re.findall(r"[A-Za-z]+|[^A-Za-z]+", query)
    hits = sum(w.lower() in BANGLISH for w in words)
    latin = sum(bool(re.match(r"[A-Za-z]", w)) for w in words)
    if hits < 2 or hits < latin / 2:      # an English question stays English (synonyms still expand in _expand)
        return query
    return "".join(BANGLISH.get(w.lower(), w) for w in words)


def search(db: Session, query: str, subject: str | None = None, k: int = 3, language: str | None = None,
           chapter_no: int | None = None) -> list[tuple[NctbChunk, float]]:
    idx = _get_index(db)
    query = _translit(query)
    q_terms = list(dict.fromkeys(_terms(query)))
    if not idx.ids or not q_terms:
        return []
    n = len(idx.ids)
    expanded = {t: _expand(t, idx) for t in q_terms}

    def _idf(t: str) -> float:
        dft = max((idx.df[w] for w in expanded[t]), default=0)
        return math.log(1 + (n - dft + 0.5) / (dft + 0.5))

    q_idf = {t: _idf(t) for t in q_terms}
    total_idf = sum(q_idf.values()) or 1.0

    # Use inverted postings so scoring touches only matching documents (fast even at 12,000+ chunks)
    cand_ids: set[int] = set()
    for t in q_terms:
        for w in expanded[t]:
            cand_ids.update(idx.postings.get(w, ()))
    if not cand_ids:
        return []

    scores: list[tuple] = []
    for i in cand_ids:
        meta = idx.meta[i]
        if subject and meta[0] != subject:
            continue
        if language and meta[1] != language:
            continue
        if chapter_no is not None and meta[2] != chapter_no:
            continue
        d = idx.docs[i]
        bm25 = covered = 0.0
        for t in q_terms:
            words = [w for w in expanded[t] if w in d]
            if not words:
                continue
            tf = sum(d[w] for w in words)
            idf = q_idf[t]
            covered += idf
            bm25 += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * idx.lengths[i] / idx.avg_len))
        if bm25 > 0:
            # Coverage: how much of the question (weighted by word rarity) this passage contains.
            # A passage that shares one common word with the question scores low, however often it repeats it.
            coverage = covered / total_idf
            # Absolute strength: a question made only of very common words ("পাই চিত্র") can't score high.
            strength = bm25 / 9.0
            # rank by the uncapped value; report a 0..1 confidence where missing words always cost
            scores.append((i, coverage * coverage * strength, bm25, total_idf, coverage * coverage * min(1.0, strength)))
    if not scores:
        return []
    scores.sort(key=lambda x: x[1], reverse=True)
    conf = {x[0]: x[4] for x in scores}
    top = [(x[0], x[1]) for x in scores[: max(k * 6, 15)]]
    if DEBUG:
        print([(round(x[1], 3), round(x[2], 2), round(x[3], 2)) for x in scores[:3]])
    chunks = {c.id: c for c in db.scalars(select(NctbChunk).where(NctbChunk.id.in_([idx.ids[i] for i, _ in top])))}
    # A passage that opens with the asked term is usually its definition ("মূলদ সংখ্যা (Rational Number): ...").
    head_terms = [t for t in q_terms if q_idf[t] > 1.0]

    def _defn_bonus(c: NctbChunk) -> float:
        head = " ".join(_terms(c.text[:110]))
        return 1.25 if head_terms and all(any(w in head for w in expanded[t] or [t]) for t in head_terms) else 1.0

    def _proximity(c: NctbChunk) -> float:
        """Question words that sit far apart on the page are probably unrelated ("capital" … "France")."""
        if len(q_terms) < 2:
            return 1.0
        low = c.text.lower()
        spots = []
        for t in q_terms:
            forms = expanded[t] or [t]
            hits = [m.start() for w in forms for m in re.finditer(re.escape(w), low)]
            if hits:
                spots.append(hits)
        if len(spots) < 2:
            return 1.0
        best = min(max(p) - min(p) for p in itertools.product(*[h[:20] for h in spots[:4]]))
        return 1.35 if best <= 35 else 1.0 if best <= 100 else 0.65 if best <= 240 else 0.28

    DEF_AFTER = re.compile(
        r"^.{0,80}?(বলে|বলা হয়|বলা হয়|হলো|হল |হচ্ছে|নিম্নরূপ\s*[:ঃ]|বিবৃতি\s*[:ঃ\-–]|সূত্র\s*[:ঃ\-–]|নীতি\s*[:ঃ\-–]|নিয়ম\s*[:ঃ\-–]"
        r"|\)?\s*[:ঃ]\s*[“\"‘']|অনুসারে|মতে\s*[,:]|অনুযায়ী"
        r"|is called|are called|is defined|is known as|means|refers to|states that|according to)",
        re.S,
    )

    def _kind(c: NctbChunk) -> float:
        """Prefer real textbook definitions/statements; push down 1-line HSC stubs, chapter-end lists, and exercises."""
        low = c.text.lower()
        # 1-line HSC syllabus summary stubs (from hsc_books.py): yield to full ingested HSC textbook pages!
        if c.klass == "11-12" and c.source_type == "written" and len(c.text) < 180:
            return 0.40
        if re.search(r"অধ্যায় শেষে|অধ্যায় শেষে|by the end of|we will be able to|করতে পারব", low):
            return 0.55
        if (
            len(re.findall(r"(?:^|\s)\(?[কখগঘ]\)|(?:^|\s)\(?[abcd]\)\s", low)) >= 3
            or re.search(r"সৃজনশীল প্রশ্ন|বহুনির্বাচনি|creative question|multiple choice|admission test|অনুশীলনী|শিক্ষার্থী নিজে কর", low)
            or len(re.findall(r"প্রতিষ্ঠা কর|প্রমাণ কর|ব্যাখ্যা কর|আলোচনা কর|উত্তর দাও|নির্ণয় কর|সমস্যা\s*[-–—]", low)) >= 2
        ):
            return 0.55
        for t in head_terms:
            for w in (expanded[t] or [t]):
                for m in re.finditer(re.escape(w), low):
                    if DEF_AFTER.match(low[m.end():m.end() + 90]):
                        return 1.35
        return 1.0

    adj = {i: _defn_bonus(chunks[idx.ids[i]]) * _proximity(chunks[idx.ids[i]]) * _kind(chunks[idx.ids[i]]) for i, _ in top}
    top = sorted(((i, s * adj[i]) for i, s in top), key=lambda x: x[1], reverse=True)
    top = [(i, min(conf[i] * adj[i], 1.0)) for i, _ in top]
    q_vec = llm.embed(query) if any(c.embedding for c in chunks.values()) else None
    out = []
    for i, s in top:
        c = chunks[idx.ids[i]]
        if q_vec and c.embedding:
            dot = sum(a * b for a, b in zip(q_vec, c.embedding))
            na = math.sqrt(sum(a * a for a in q_vec)); nb = math.sqrt(sum(b * b for b in c.embedding))
            s = 0.5 * s + 0.5 * max(dot / (na * nb) if na and nb else 0.0, 0.0)
        out.append((c, round(min(s, 1.0), 4)))
    out.sort(key=lambda x: x[1], reverse=True)
    return out[:k]
