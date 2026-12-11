"""Find the NCTB passage that answers a question.

Two scores are combined:
  * keyword overlap (BM25), which works offline and handles Bangla word endings and Banglish keywords
  * embedding cosine similarity, when an AI provider is set and passages have embeddings

The keyword index is built once in memory and rebuilt when passages change. About 2,000 passages search in a few
milliseconds. With many more, move embeddings to pgvector (see README).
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
        "kivabe", "koto", "er", "ar", "কী", "কি", "কেন", "কীভাবে", "কিভাবে", "হয়", "হয়", "এর", "ও", "এবং",
        "বলো", "বুঝিয়ে", "explain", "tell", "me", "about", "please", "plz", "bolo", "bujhao", "যে", "করে",
        "হলে", "বলা", "কাকে", "বলে", "for", "are", "this", "that", "with", "by", "be", "it", "দাও", "কর", "করো"}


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
    vocab_prefix: dict          # 4-char prefix -> words, for Bangla suffix matching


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
    df = Counter(t for d in docs for t in d)
    prefix: dict[str, set] = {}
    for w in df:
        if len(w) >= 4:
            prefix.setdefault(w[:4], set()).add(w)
    _index = _Index(key, [r.id for r in rows], [(r.subject, r.language, r.chapter_no) for r in rows], docs, lengths,
                    (sum(lengths) / len(lengths)) if lengths else 1.0, df, prefix)
    return _index


def _expand(term: str, idx: _Index) -> list[str]:
    """A query word also matches longer/shorter forms that share its stem (সমীকরণের ~ সমীকরণ)."""
    if term in idx.df:
        return [term]
    if len(term) < 4:
        return []
    return [w for w in idx.vocab_prefix.get(term[:4], ()) if w.startswith(term) or term.startswith(w)]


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
            "dhara": "ধারা", "lagarithm": "লগারিদম", "logarithm": "লগারিদম", "britto": "বৃত্ত", "tribhuj": "ত্রিভুজ"}


def _translit(query: str) -> str:
    words = re.findall(r"[A-Za-z]+|[^A-Za-z]+", query)
    hits = sum(w.lower() in BANGLISH for w in words)
    latin = sum(bool(re.match(r"[A-Za-z]", w)) for w in words)
    if hits < 2 or hits < latin / 2:      # an English question stays English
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
    scores: list[tuple] = []
    for i, (d, meta) in enumerate(zip(idx.docs, idx.meta)):
        if subject and meta[0] != subject:
            continue
        if language and meta[1] != language:
            continue
        if chapter_no is not None and meta[2] != chapter_no:
            continue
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
    top = [(x[0], x[1]) for x in scores[: max(k * 5, 10)]]
    if DEBUG:
        print([(round(x[1], 3), round(x[2], 2), round(x[3], 2)) for x in scores[:3]])
    chunks = {c.id: c for c in db.scalars(select(NctbChunk).where(NctbChunk.id.in_([idx.ids[i] for i, _ in top])))}
    # A passage that opens with the asked term is usually its definition ("মূলদ সংখ্যা (Rational Number): ...").
    head_terms = [t for t in q_terms if q_idf[t] > 1.0]
    def _defn_bonus(c: NctbChunk) -> float:
        head = " ".join(_terms(c.text[:90]))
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
        return 1.0 if best <= 80 else 0.6 if best <= 200 else 0.25
    DEF_AFTER = re.compile(r"^.{0,70}?(বলে|বলা হয়|বলা হয়|হলো|হল |হচ্ছে|is called|are called|is defined|is known as|means|refers to)", re.S)
    def _kind(c: NctbChunk) -> float:
        """Prefer a definition; push down 'by the end of this chapter' lists and exercise pages."""
        low = c.text.lower()
        if re.search(r"অধ্যায় শেষে|অধ্যায় শেষে|by the end of|we will be able to|করতে পারব", low):
            return 0.55
        if len(re.findall(r"(?:^|\s)\(?[কখগঘ]\)|(?:^|\s)\(?[abcd]\)\s", low)) >= 3 or re.search(r"সৃজনশীল প্রশ্ন|বহুনির্বাচনি|creative question|multiple choice", low):
            return 0.6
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
