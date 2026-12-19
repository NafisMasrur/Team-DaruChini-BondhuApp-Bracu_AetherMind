"""Creative questions (সৃজনশীল প্রশ্ন): a stem (উদ্দীপক) followed by parts ক/খ/গ/ঘ (or a/b/c/d).

Pasted all at once, the text is split into the stem and its parts. Each part is answered in order:
  * knowledge/understanding parts with no numbers ("কাকে বলে?", "ব্যাখ্যা কর", "What is …?") go to the book on their own,
    so the stem's numbers can't be mistaken for data;
  * application/higher-order parts are solved with the stem's data: names defined in the stem ("P = x² − 5x + 6",
    "A = {1, 2, 3}") are substituted into the part, and earlier answers are carried forward for later parts.
"""
import re

BN_PARTS = "কখগঘ"
EN_PARTS = "abcd"
MARK = re.compile(r"(?:(?<=\s)|^)[\(\[]?([কখগঘ]|[a-dA-D])\s*[\)\].।:]\s*(?=\S)")
KNOWLEDGE = re.compile(r"(কাকে বলে|কী\s*\??$|কি\s*\??$|কী\?|কি\?|সংজ্ঞা|ব্যাখ্যা|কেন|লিখ|লেখ|উল্লেখ|পার্থক্য|difference between|differentiate between|distinguish|what is|what are|define|explain|why|state|describe|"
                       r"kake bole|ki\?|ki$|bekkha|keno)", re.I)
DEF = re.compile(r"\b([A-Z](?:_?\d)?)\s*=\s*([^,;।\n]+?)(?=(?:\s+(?:এবং|ও|and|hole|হলে|,|;))|[,;।\n]|$)")


def split(text: str):
    """Return (stem, [(label, question), ...]) or None if this isn't a creative question."""
    groups = {BN_PARTS: [], EN_PARTS: []}
    for m in MARK.finditer(text):
        # a:b = 2:3, b:c = 4:5 is a ratio problem, not two question labels.
        if m[0].endswith(":") and re.match(r"[a-zA-Z]\b", text[m.end():]):
            continue
        lab = m.group(1)
        seq = BN_PARTS if lab in BN_PARTS else EN_PARTS
        labels = groups[seq]
        if len(labels) < 4 and lab.lower() == seq[len(labels)]:
            labels.append((m.start(), m.end(), lab.lower()))
    # A variable such as the b in (a + b)² cannot start a new Bangla part.
    found = max(groups.values(), key=len)
    if len(found) < 2:
        return None
    stem = text[:found[0][0]].strip()
    parts = []
    for i, (a, b, lab) in enumerate(found):
        end = found[i + 1][0] if i + 1 < len(found) else len(text)
        parts.append((lab, text[b:end].strip()))
    return stem, parts


def is_creative(text: str) -> bool:
    return split(text) is not None


def definitions(stem: str) -> dict:
    out = {}
    for m in DEF.finditer(stem):
        rhs = m.group(2).strip().rstrip(".")
        if rhs and not re.fullmatch(r"\d+(?:\.\d+)?", rhs) or m.group(1) in ("A", "B", "C", "U", "P", "Q", "R", "S"):
            out[m.group(1)] = rhs
    return out


def substitute(part: str, defs: dict) -> str:
    s = part
    # "P = 0 হলে x এর মান" -> "(x^2 - 7x + 12) = 0"
    for name, rhs in defs.items():
        if not rhs.startswith("{"):
            s = re.sub(r"(?<![A-Za-z0-9])" + re.escape(name) + r"\s*=", f"({rhs}) =", s)
    for name, rhs in sorted(defs.items(), key=lambda x: -len(x[0])):
        if rhs.startswith("{"):
            continue  # sets stay as names; the stem goes along with the part
        s = re.sub(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![A-Za-z0-9=])(?!\s*=)", f"({rhs})", s)
    return s


def knowledge_part(q: str) -> bool:
    return not re.search(r"\d", q) and bool(KNOWLEDGE.search(q.strip()))


def answer(text: str, ask) -> dict:
    """`ask(text) -> dict` answers one question (solver, then book, then honest fallback)."""
    stem, parts = split(text)
    defs = definitions(stem)
    out, carried = [], []
    for lab, q in parts:
        tries = []
        if knowledge_part(q):
            tries.append(q)
        else:
            sub = substitute(q, defs)
            if sub != q:
                tries.append(sub)
                tries.append(stem + "\n" + sub)
            tries.append(stem + "\n" + q)
            if carried:
                tries.append(stem + "\n" + " ".join(carried) + "\n" + q)
            tries.append(q)
        res = None
        for t in tries:
            r = ask(t)
            if r.get("kind") != "fallback":
                res = r
                break
            res = res or r
        if res.get("kind") in ("math", "numerical") and res.get("answer"):
            carried.append(f"{res['answer']}.")
        out.append({"part": lab, "question": q, **{k: v for k, v in res.items() if k != "doubt_id"}})
    return {"kind": "creative", "stem": stem, "definitions": defs, "parts": out}
