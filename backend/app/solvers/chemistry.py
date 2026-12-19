"""NCTB Chemistry (class 9-10, 2026) numerical problem types: mole concept, formulas, equations, structure of atoms, pH."""
import math
import re
from fractions import Fraction

import sympy as sp

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, register
from .base import bn as _bn


def bn(text: str) -> str:
    """Bangla digits, except inside chemical formulas and equations (H2SO4, 2MgO, 1s^2) which stay as written."""
    out, last = [], 0
    for m in re.finditer(r"\d+(?:\.\d+)?", text):
        a, b = m.start(), m.end()
        before, after = text[a - 1:a], text[b:b + 1]
        keep = bool(re.match(r"[A-Za-z)\]^]", before)) or bool(re.match(r"[A-Z(a-z]", after))
        out.append(_bn(text[last:a]) if not keep else _bn(text[last:a]))
        out.append(m.group() if keep else _bn(m.group()))
        last = b
    out.append(_bn(text[last:]))
    return "".join(out)
from .science import fmt, has, normalize, quantities

CHEM = "chemistry"
NA = 6.023e23          # the value the NCTB book uses
STP = 22.4             # litres per mole of gas at standard conditions

CHAPTERS_CHEM = {1: ("রসায়নের ধারণা", "Concepts of Chemistry"), 2: ("পদার্থের অবস্থা", "States of Matter"), 3: ("পদার্থের গঠন", "Structure of Matter"),
                 4: ("পর্যায় সারণি", "Periodic Table"), 5: ("রাসায়নিক বন্ধন", "Chemical Bond"), 6: ("মোলের ধারণা ও রাসায়নিক গণনা", "Concept of Mole and Chemical Counting"),
                 7: ("রাসায়নিক বিক্রিয়া", "Chemical Reactions"), 8: ("রসায়ন ও শক্তি", "Chemistry and Energy"), 9: ("এসিড-ক্ষারক সমতা", "Acid-Base Balance"),
                 10: ("খনিজ সম্পদ: ধাতু-অধাতু", "Mineral Resources: Metal-Nonmetal"), 11: ("খনিজ সম্পদ: জীবাশ্ম", "Mineral Resources: Fossils"),
                 12: ("আমাদের জীবনে রসায়ন", "Chemistry in Our Lives")}

# symbol: (atomic number, relative atomic mass as used in the NCTB book)
ELEMENTS = {
    "H": (1, 1), "He": (2, 4), "Li": (3, 7), "Be": (4, 9), "B": (5, 11), "C": (6, 12), "N": (7, 14), "O": (8, 16), "F": (9, 19), "Ne": (10, 20),
    "Na": (11, 23), "Mg": (12, 24), "Al": (13, 27), "Si": (14, 28), "P": (15, 31), "S": (16, 32), "Cl": (17, 35.5), "Ar": (18, 40), "K": (19, 39),
    "Ca": (20, 40), "Sc": (21, 45), "Ti": (22, 48), "V": (23, 51), "Cr": (24, 52), "Mn": (25, 55), "Fe": (26, 56), "Co": (27, 59), "Ni": (28, 59),
    "Cu": (29, 63.5), "Zn": (30, 65), "Ga": (31, 70), "Ge": (32, 72.6), "As": (33, 75), "Se": (34, 79), "Br": (35, 80), "Kr": (36, 84),
    "Rb": (37, 85.5), "Sr": (38, 87.6), "Ag": (47, 108), "Sn": (50, 119), "I": (53, 127), "Ba": (56, 137), "Pt": (78, 195), "Au": (79, 197),
    "Hg": (80, 200.5), "Pb": (82, 207), "U": (92, 238),
}
NAME_BN = {"H": "হাইড্রোজেন", "C": "কার্বন", "N": "নাইট্রোজেন", "O": "অক্সিজেন", "Na": "সোডিয়াম", "Mg": "ম্যাগনেসিয়াম", "Al": "অ্যালুমিনিয়াম",
           "S": "সালফার", "Cl": "ক্লোরিন", "K": "পটাশিয়াম", "Ca": "ক্যালসিয়াম", "Fe": "আয়রন", "Cu": "কপার", "Zn": "জিংক", "P": "ফসফরাস", "Mn": "ম্যাঙ্গানিজ", "Cr": "ক্রোমিয়াম"}
NAMES = {"hydrogen": "H", "helium": "He", "lithium": "Li", "carbon": "C", "nitrogen": "N", "oxygen": "O", "fluorine": "F", "neon": "Ne", "sodium": "Na",
         "magnesium": "Mg", "aluminium": "Al", "aluminum": "Al", "silicon": "Si", "phosphorus": "P", "sulphur": "S", "sulfur": "S", "chlorine": "Cl",
         "argon": "Ar", "potassium": "K", "calcium": "Ca", "iron": "Fe", "copper": "Cu", "zinc": "Zn", "bromine": "Br", "silver": "Ag", "iodine": "I",
         "হাইড্রোজেন": "H", "কার্বন": "C", "নাইট্রোজেন": "N", "অক্সিজেন": "O", "সোডিয়াম": "Na", "সোডিয়াম": "Na", "ম্যাগনেসিয়াম": "Mg", "ম্যাগনেসিয়াম": "Mg",
         "অ্যালুমিনিয়াম": "Al", "সালফার": "S", "ক্লোরিন": "Cl", "পটাশিয়াম": "K", "পটাশিয়াম": "K", "ক্যালসিয়াম": "Ca", "ক্যালসিয়াম": "Ca", "আয়রন": "Fe",
         "লোহা": "Fe", "কপার": "Cu", "তামা": "Cu", "জিংক": "Zn", "দস্তা": "Zn", "ফসফরাস": "P", "সিলিকন": "Si", "আর্গন": "Ar", "নিয়ন": "Ne", "নিয়ন": "Ne",
         "ব্রোমিন": "Br", "রুপা": "Ag", "সিলভার": "Ag"}
COMMON = {"water": "H2O", "পানি": "H2O", "carbon dioxide": "CO2", "কার্বন ডাইঅক্সাইড": "CO2", "কার্বন ডাই-অক্সাইড": "CO2", "ammonia": "NH3", "অ্যামোনিয়া": "NH3",
          "অ্যামোনিয়া": "NH3", "methane": "CH4", "মিথেন": "CH4", "glucose": "C6H12O6", "গ্লুকোজ": "C6H12O6", "common salt": "NaCl", "খাদ্য লবণ": "NaCl",
          "sulphuric acid": "H2SO4", "sulfuric acid": "H2SO4", "সালফিউরিক এসিড": "H2SO4", "hydrochloric acid": "HCl", "হাইড্রোক্লোরিক এসিড": "HCl",
          "sodium hydroxide": "NaOH", "সোডিয়াম হাইড্রক্সাইড": "NaOH", "সোডিয়াম হাইড্রক্সাইড": "NaOH", "calcium carbonate": "CaCO3", "ক্যালসিয়াম কার্বনেট": "CaCO3",
          "sodium carbonate": "Na2CO3", "সোডিয়াম কার্বনেট": "Na2CO3", "সোডিয়াম কার্বনেট": "Na2CO3", "hydrogen gas": "H2", "হাইড্রোজেন গ্যাস": "H2",
          "oxygen gas": "O2", "অক্সিজেন গ্যাস": "O2", "nitrogen gas": "N2", "নাইট্রোজেন গ্যাস": "N2",
          "chlorine gas": "Cl2", "ক্লোরিন গ্যাস": "Cl2", "ইথানল": "C2H5OH", "ethanol": "C2H5OH", "nitric acid": "HNO3", "নাইট্রিক এসিড": "HNO3"}
GASES = {"H2", "O2", "N2", "Cl2", "CO2", "CO", "NH3", "CH4", "SO2", "NO", "NO2", "HCl", "He", "Ne", "Ar", "C2H6", "C2H4", "C2H2", "C3H8", "F2", "H2S", "N2O"}

SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
FORMULA_RE = re.compile(r"(?<![A-Za-z])((?:\d*(?:[A-Z][a-z]?\d*|\((?:[A-Z][a-z]?\d*)+\)\d*)+)(?:[.·*]\d*(?:[A-Z][a-z]?\d*)+)?)(?![a-z])")


def parse_formula(f: str) -> dict:
    f = f.translate(SUB).replace("·", ".").replace("*", ".")
    total: dict = {}
    for part in f.split("."):
        m = re.match(r"^(\d+)(.*)$", part)
        k, body = (int(m.group(1)), m.group(2)) if m else (1, part)
        for el, n in _parse_body(body).items():
            total[el] = total.get(el, 0) + n * k
    if not total or any(el not in ELEMENTS for el in total):
        raise ValueError("unknown formula")
    return total


def _parse_body(s: str) -> dict:
    stack, cur, i = [], {}, 0
    while i < len(s):
        c = s[i]
        if c == "(":
            stack.append(cur); cur = {}; i += 1
        elif c == ")":
            m = re.match(r"\)(\d*)", s[i:]); n = int(m.group(1) or 1)
            inner, cur = cur, stack.pop()
            for el, k in inner.items():
                cur[el] = cur.get(el, 0) + k * n
            i += len(m.group(0))
        else:
            m = re.match(r"([A-Z][a-z]?)(\d*)", s[i:])
            if not m:
                raise ValueError("bad formula")
            el, n = m.group(1), int(m.group(2) or 1)
            if el not in ELEMENTS and len(el) == 2 and el[0] in ELEMENTS:   # "Co" vs "CO" typed lower
                raise ValueError("unknown element")
            cur[el] = cur.get(el, 0) + n
            i += len(m.group(0))
    return cur


def molar_mass(f: str) -> float:
    return sum(ELEMENTS[el][1] * n for el, n in parse_formula(f).items())


def mass_steps(f: str):
    comp = parse_formula(f)
    parts = [f"{ELEMENTS[el][1]:g}×{n}" if n > 1 else f"{ELEMENTS[el][1]:g}" for el, n in comp.items()]
    terms = [f"{el}{'' if n == 1 else n}" for el, n in comp.items()]
    M = molar_mass(f)
    return Step(bn(f"{f} এর আণবিক ভর = " + " + ".join(parts) + f" = {M:g}"), f"Molecular mass of {f} = " + " + ".join(parts) + f" = {M:g}"), M


def formulas_in(text: str) -> list[str]:
    t = normalize(text).translate(SUB)
    for pat, repl in ((r"\bnacl\b", "NaCl"), (r"\bhcl\b", "HCl"), (r"\bnaoh\b", "NaOH"),
                      (r"\bna2co3\b", "Na2CO3"), (r"\bcaco3\b", "CaCO3"), (r"\bh2so4\b", "H2SO4"),
                      (r"\bhno3\b", "HNO3"), (r"\bh2o\b", "H2O"), (r"\bco2\b", "CO2"), (r"\bnh3\b", "NH3")):
        t = re.sub(pat, repl, t, flags=re.I)
    low = t.lower()
    found = []
    for name, f in sorted(COMMON.items(), key=lambda x: -len(x[0])):
        if name in low:
            found.append((low.index(name), f))
    for m in FORMULA_RE.finditer(t):
        tok = m.group(1)
        if m.end() + 1 < len(t) and t[m.end()] in ",;" and t[m.end() + 1].isupper():
            continue
        if m.start() >= 2 and t[m.start() - 1] in ",;" and t[m.start() - 2].isalpha():
            continue
        if re.fullmatch(r"\d+", tok) or tok in ("I", "A", "In", "At", "As", "S", "B", "C", "N", "P", "K", "V", "U", "Be", "No", "So", "Co"):
            # single capital letters are units or words; allow them only with a digit or another element
            if not re.search(r"\d", tok):
                continue
        tok = re.sub(r"^\d+(?=[A-Z(])", "", tok)
        try:
            comp = parse_formula(tok)
        except ValueError:
            continue
        if len(comp) == 1 and list(comp.values()) == [1] and len(tok) == 1:
            continue
        found.append((m.start(), tok))
    out, seen = [], set()
    for _, f in sorted(found):
        if f not in seen:
            out.append(f); seen.add(f)
    return out


# ================================================================ molecular mass

def _rec_molar(text):
    if not has(text, "molecular mass", "আণবিক ভর", "molar mass", "মোলার ভর", "formula mass", "relative molecular", "anobik vor"):
        return None
    if has(text, "empirical", "স্থূল"):
        return None
    if quantities(text):
        return None
    fs = formulas_in(text)
    return {"formulas": fs} if fs else None


def _solve_molar(p):
    steps, ans = [], []
    for f in p["formulas"]:
        st, M = mass_steps(f)
        steps.append(st); ans.append(f"{f} = {M:g}")
    a = "; ".join(ans)
    return Result("chem_molar_mass", a, bn(a), steps, "প্রতিটি পরমাণুর পারমাণবিক ভরকে তার সংখ্যা দিয়ে গুণ করে যোগ করো।",
                  "Multiply each atom's atomic mass by how many there are, then add.", ans, {"subject": CHEM})


register(Solver("chem_molar_mass", 6, "আণবিক ভর নির্ণয়", "Molecular mass", {"formulas": "list of formulas"}, _rec_molar, _solve_molar,
                ["Find the molecular mass of H2SO4", "CuSO4.5H2O এর আণবিক ভর কত?"], CHEM))


# ================================================================ mole calculations: mass, moles, particles, gas volume

def _amounts(text, f=None):
    """Read mass (g), moles, particle count, gas volume (L) from the text."""
    t = normalize(text)
    out = {}
    for q in quantities(text):
        if q.dim == "mass" and "mass" not in out:
            out["mass"] = q.value * 1000          # grams
        elif q.dim == "vol" and "vol" not in out:
            out["vol"] = q.value * 1000           # litres
    m = re.search(r"(\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?-?\d+\)?)?)\s*(?:mole|mol|মোল)(?![a-zা-ৌ]*ার)", t, re.I)
    if m:
        out["mol"] = _num(m.group(1))
    m = re.search(r"(\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?-?\d+\)?)?)\s*(?:টি|ti)?\s*(?:molecules?|অণু|atoms?|পরমাণু|ions?|আয়ন)", t, re.I)
    if m and "mol" not in out:
        out["n"] = _num(m.group(1))
    return out


def _num(s):
    m = re.match(r"(\d+(?:\.\d+)?)(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?(-?\d+)\)?)?", s.strip())
    return float(m.group(1)) * (10 ** int(m.group(2)) if m.group(2) else 1)


def _rec_mole(text):
    if has(text, "molar solution", "molarity", "মোলারিটি", "মোলার দ্রবণ", " m solution", "solution", "দ্রবণ", "→", "->", "=", "react", "বিক্রিয়া", "বিক্রিয়া"):
        return None
    fs = formulas_in(text)
    if not fs:
        return None
    am = _amounts(text)
    if not am:
        return None
    low = text.lower()
    want = None
    for key, words in (("volume", ["volume", "আয়তন", "আয়তন", "liter", "litre", "লিটার"]),
                       ("atoms", ["atoms", "পরমাণু"]), ("molecules", ["molecules", "অণু", "how many", "কতটি", "number of", "সংখ্যা"]),
                       ("moles", ["mole", "মোল"]), ("mass", ["mass", "ভর", "gram", "গ্রাম", "how much", "কত গ্রাম"])):
        # what is asked: the words near the question mark / ask words
        pass
    q = re.split(r"।|[.](?!\d)", low)
    asks = [s for s in q if any(w in s for w in ("?", "how", "what", "find", "calculate", "determine", "কত", "নির্ণয়", "বের"))] or [low]
    a = asks[-1]
    if any(w in a for w in ("volume", "আয়তন", "আয়তন", "liter", "litre", "লিটার")) and "vol" not in am:
        want = "vol"
    elif any(w in a for w in ("atom", "পরমাণু")):
        want = "atoms"
    elif any(w in a for w in ("molecule", "অণু")) and "n" not in am:
        want = "n"
    elif any(w in a for w in ("mole", "মোল")) and "mol" not in am:
        want = "mol"
    elif any(w in a for w in ("mass", "ভর", "gram", "গ্রাম", "how much", "weigh")) and "mass" not in am:
        want = "mass"
    if want is None:
        return None
    el = None
    if want == "atoms":
        m = re.search(r"(?:number of|কতটি|how many)\s*([A-Z][a-z]?)\s*(?:atoms|পরমাণু)", normalize(text)) or re.search(r"\b([A-Z][a-z]?)\s*(?:atoms|পরমাণু)", normalize(text))
        if m and m.group(1) in ELEMENTS:
            el = m.group(1)
    one = has(text, "one molecule", "1 molecule", "একটি অণু", "১টি অণু", "1টি অণু") and want == "mass"
    f = fs[-1] if el and len(fs) > 1 and fs[0] == el else fs[0]
    return {"formula": f, "given": am, "want": want, "element": el, "one_molecule": one}


def _solve_mole(p):
    f, g, want = p["formula"], dict(p["given"]), p["want"]
    st, M = mass_steps(f)
    steps = [st]
    gas = f in GASES
    if p.get("one_molecule"):
        v = M / NA
        steps += [Step(bn(f"১ মোল {f} = {M:g} গ্রাম, এতে {NA:g} টি অণু"), f"1 mole of {f} = {M:g} g and contains {NA:g} molecules"),
                  Step(bn(f"১টি অণুর ভর = {M:g} ÷ {NA:g} = {fmt(v)} গ্রাম"), f"Mass of 1 molecule = {M:g} ÷ {NA:g} = {fmt(v)} g")]
        return Result("chem_mole", f"{fmt(v)} g", bn(f"{fmt(v)} গ্রাম"), steps, "১ মোলে 6.023 × 10²³ টি অণু।", "1 mole has 6.023 × 10²³ molecules.", v, {"subject": CHEM})
    # first get moles
    if "mol" in g:
        n = g["mol"]
    elif "mass" in g:
        n = g["mass"] / M
        steps.append(Step(bn(f"মোল সংখ্যা = ভর ÷ আণবিক ভর = {fmt(g['mass'])} ÷ {M:g} = {fmt(n)} মোল"), f"Moles = mass ÷ molar mass = {fmt(g['mass'])} ÷ {M:g} = {fmt(n)} mol"))
    elif "vol" in g:
        n = g["vol"] / STP
        steps.append(Step(bn(f"প্রমাণ অবস্থায় ১ মোল গ্যাস = 22.4 লিটার; মোল = {fmt(g['vol'])} ÷ 22.4 = {fmt(n)} মোল"), f"At STP 1 mole of gas = 22.4 L; moles = {fmt(g['vol'])} ÷ 22.4 = {fmt(n)} mol"))
    else:
        n = g["n"] / NA
        steps.append(Step(bn(f"মোল = অণুর সংখ্যা ÷ {NA:g} = {fmt(n)} মোল"), f"Moles = number of molecules ÷ {NA:g} = {fmt(n)} mol"))
    if want == "mol":
        v, u_en, u_bn = n, "mol", "মোল"
    elif want == "mass":
        v = n * M; u_en, u_bn = "g", "গ্রাম"
        steps.append(Step(bn(f"ভর = মোল × আণবিক ভর = {fmt(n)} × {M:g} = {fmt(v)} গ্রাম"), f"Mass = moles × molar mass = {fmt(n)} × {M:g} = {fmt(v)} g"))
    elif want == "vol":
        if not gas:
            raise ValueError("volume at STP only for gases")
        v = n * STP; u_en, u_bn = "L at STP", "লিটার (প্রমাণ অবস্থায়)"
        steps.append(Step(bn(f"আয়তন = মোল × 22.4 = {fmt(n)} × 22.4 = {fmt(v)} লিটার"), f"Volume = moles × 22.4 = {fmt(n)} × 22.4 = {fmt(v)} L"))
    elif want == "n":
        v = n * NA; u_en, u_bn = "molecules", "টি অণু"
        steps.append(Step(bn(f"অণুর সংখ্যা = মোল × {NA:g} = {fmt(n)} × {NA:g} = {fmt(v)}"), f"Molecules = moles × {NA:g} = {fmt(n)} × {NA:g} = {fmt(v)}"))
    else:  # atoms
        comp = parse_formula(f)
        k = comp.get(p["element"], None) if p.get("element") else sum(comp.values())
        if k is None:
            raise ValueError("element not in formula")
        mol_n = n * NA
        v = mol_n * k; u_en, u_bn = f"{p['element'] or ''} atoms".strip(), f"টি {p['element'] or ''} পরমাণু".replace("  ", " ")
        steps.append(Step(bn(f"অণুর সংখ্যা = {fmt(n)} × {NA:g} = {fmt(mol_n)}"), f"Molecules = {fmt(n)} × {NA:g} = {fmt(mol_n)}"))
        steps.append(Step(bn(f"প্রতি অণুতে {k}টি {'পরমাণু' if not p.get('element') else p['element'] + ' পরমাণু'}; মোট = {fmt(mol_n)} × {k} = {fmt(v)}"),
                          f"Each molecule has {k} {'atoms' if not p.get('element') else p['element'] + ' atoms'}; total = {fmt(mol_n)} × {k} = {fmt(v)}"))
    ans_en = f"{fmt(v)} {u_en}"
    return Result("chem_mole", ans_en, bn(f"{fmt(v)} {u_bn}"), steps, "আগে মোল বের করো: মোল = ভর ÷ আণবিক ভর, বা আয়তন ÷ 22.4, বা অণু ÷ 6.023 × 10²³।",
                  "Find moles first: mass ÷ molar mass, or volume ÷ 22.4, or molecules ÷ 6.023 × 10²³.", v, {"subject": CHEM})


register(Solver("chem_mole", 6, "মোল, ভর, অণুর সংখ্যা ও গ্যাসের আয়তন", "Moles, mass, number of particles and gas volume",
                {"formula": "the substance", "given": "dict with one of mass (g), mol, n (particles), vol (L)", "want": "mass|mol|n|atoms|vol", "element": "for atoms of one element"},
                _rec_mole, _solve_mole, ["How many molecules are there in 10 g of CaCO3?", "What is the volume of 10 g hydrogen gas H2 at STP?", "৫ গ্রাম H2O তে কত মোল পানি আছে?"], CHEM))


# ================================================================ molarity

def _rec_molarity(text):
    if not has(text, "molar", "মোলার", "molarity", "মোলারিটি", "solution", "দ্রবণ") and not re.search(r"\d\s*M\b", normalize(text)):
        return None
    t = normalize(text)
    fs = formulas_in(text)
    am = {}
    for q in quantities(text):
        if q.dim == "mass" and "mass" not in am:
            am["mass"] = q.value * 1000
        elif q.dim == "vol":
            am.setdefault("vol", []).append(q.value * 1000)
    ms = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*(?:M\b|molar\b|মোলার)", t)]
    if ms:
        am["M"] = ms
    if not am or (not fs and "mass" in am):
        return None
    low = text.lower()
    a = re.split(r"[.।]", low)[-1] if re.split(r"[.।]", low)[-1].strip() else low
    if len(ms) == 2 or (len(ms) == 1 and len(am.get("vol", [])) == 2) or has(text, "dilut", "লঘু", "পাতলা"):
        return {"mode": "dilution", "M": ms, "vol": am.get("vol", []), "add": has(text, "water must be added", "water should be added", "how much water", "কত পানি", "কী পরিমাণ পানি", "পানি যোগ")}
    want = "M" if any(w in a for w in ("molarity", "মোলারিটি", "concentration", "ঘনমাত্রা")) or ("M" not in am and "mass" in am and "vol" in am) else \
           "mass" if "mass" not in am else "vol"
    mass_v, vol_v, M_v = am.get("mass"), (am.get("vol") or [None])[0], (ms or [None])[0]
    if want == "M" and (mass_v is None or vol_v is None or vol_v <= 0):
        return None
    if want == "mass" and (M_v is None or vol_v is None):
        return None
    if want == "vol" and (mass_v is None or M_v is None or M_v <= 0):
        return None
    return {"mode": "basic", "formula": fs[0] if fs else None, "mass": mass_v, "vol": vol_v, "M": M_v, "want": want}


def _solve_molarity(p):
    steps = []
    if p["mode"] == "dilution":
        M, V = list(p["M"]), list(p["vol"])
        S1, V1, S2, V2 = sp.symbols("M1 V1 M2 V2")
        vals = {}
        if len(M) >= 1: vals[S1] = M[0]
        if len(M) >= 2: vals[S2] = M[1]
        if len(V) >= 1: vals[V1] = V[0]
        if len(V) >= 2: vals[V2] = V[1]
        unknown = [s for s in (S1, V1, S2, V2) if s not in vals]
        if len(unknown) != 1:
            raise ValueError("need three of M1, V1, M2, V2")
        u = unknown[0]
        v = sp.solve(sp.Eq(S1 * V1, S2 * V2).subs(vals), u)[0]
        steps = [Step("লঘুকরণের সূত্র: M₁V₁ = M₂V₂", "Dilution: M₁V₁ = M₂V₂"),
                 Step(bn(", ".join(f"{k} = {fmt(float(x))}" for k, x in vals.items())), ", ".join(f"{k} = {fmt(float(x))}" for k, x in vals.items())),
                 Step(bn(f"{u} = {fmt(float(v))}"), f"{u} = {fmt(float(v))}")]
        unit = "M" if str(u).startswith("M") else "L"
        ans = f"{u} = {fmt(float(v))} {unit}"
        if p.get("add") and u == V2:
            w = float(v) - vals[V1]
            steps.append(Step(bn(f"যোগ করতে হবে পানি = V₂ − V₁ = {fmt(float(v))} − {fmt(vals[V1])} = {fmt(w)} লিটার = {fmt(w * 1000)} mL"),
                              f"Water to add = V₂ − V₁ = {fmt(float(v))} − {fmt(vals[V1])} = {fmt(w)} L = {fmt(w * 1000)} mL"))
            ans = f"water to add = {fmt(w)} L = {fmt(w * 1000)} mL"
            v = w
        return Result("chem_molarity", ans, bn(ans.replace(" L", " লিটার").replace(" M", " মোলার")), steps, "দ্রবণে দ্রবের মোল সংখ্যা লঘু করলেও একই থাকে।",
                      "Moles of solute stay the same when you dilute.", float(v), {"subject": CHEM})
    f = p["formula"]
    if f is None:
        raise ValueError("need the solute")
    st, Mr = mass_steps(f)
    steps.append(st)
    mass, vol, M, want = p.get("mass"), p.get("vol"), p.get("M"), p["want"]
    steps.append(Step("মোলারিটি M = দ্রবের মোল ÷ দ্রবণের আয়তন (লিটার); দ্রবের ভর = M × V × আণবিক ভর", "Molarity M = moles of solute ÷ volume of solution in litres; mass = M × V × molar mass"))
    if want == "M":
        n = mass / Mr; v = n / vol
        steps += [Step(bn(f"মোল = {fmt(mass)} ÷ {Mr:g} = {fmt(n)}"), f"Moles = {fmt(mass)} ÷ {Mr:g} = {fmt(n)}"),
                  Step(bn(f"M = {fmt(n)} ÷ {fmt(vol)} = {fmt(v)} মোলার"), f"M = {fmt(n)} ÷ {fmt(vol)} = {fmt(v)} M")]
        ans, ans_bn = f"{fmt(v)} M", f"{fmt(v)} মোলার"
    elif want == "mass":
        v = M * vol * Mr
        steps.append(Step(bn(f"ভর = {fmt(M)} × {fmt(vol)} × {Mr:g} = {fmt(v)} গ্রাম"), f"Mass = {fmt(M)} × {fmt(vol)} × {Mr:g} = {fmt(v)} g"))
        ans, ans_bn = f"{fmt(v)} g", f"{fmt(v)} গ্রাম"
    else:
        v = mass / Mr / M
        steps.append(Step(bn(f"আয়তন = (ভর ÷ আণবিক ভর) ÷ M = ({fmt(mass)} ÷ {Mr:g}) ÷ {fmt(M)} = {fmt(v)} লিটার = {fmt(v * 1000)} মিলিলিটার"),
                          f"Volume = (mass ÷ molar mass) ÷ M = ({fmt(mass)} ÷ {Mr:g}) ÷ {fmt(M)} = {fmt(v)} L = {fmt(v * 1000)} mL"))
        ans, ans_bn = f"{fmt(v)} L ({fmt(v * 1000)} mL)", f"{fmt(v)} লিটার ({fmt(v * 1000)} মিলিলিটার)"
    return Result("chem_molarity", ans, bn(ans_bn), steps, "আয়তন লিটারে নাও: 250 mL = 0.25 L।", "Use litres: 250 mL = 0.25 L.", v, {"subject": CHEM})


register(Solver("chem_molarity", 6, "দ্রবণের ঘনমাত্রা (মোলারিটি)", "Molarity of solutions", {"formula": "solute", "mass": "g", "vol": "L", "M": "molarity", "want": "M|mass|vol"},
                _rec_molarity, _solve_molarity, ["How much Na2CO3 is there in a 2 liter 0.1 molar Na2CO3 solution?", "What is the molarity of the solution when there is 20 g Na2CO3 in 250 mL solution?"], CHEM))


# ================================================================ percentage composition

def _rec_percent(text):
    if not has(text, "percent", "শতকরা", "%", "শতাংশ", "percentage"):
        return None
    if has(text, "empirical", "স্থূল", "isotope", "আইসোটোপ", "yield"):
        return None
    if re.search(r"\d+(?:\.\d+)?\s*%", to_ascii_digits(text)):
        return None
    fs = formulas_in(text)
    if not fs:
        return None
    t = normalize(text)
    el = None
    water = has(text, "water of crystal", "কেলাস পানি", "lattice water", "কেলাসন পানি")
    for name, sym in NAMES.items():
        if name in t.lower() and sym in parse_formula(fs[0]):
            el = sym
    return {"formula": max(fs, key=len), "element": el, "water": water}


def _solve_percent(p):
    f = p["formula"]
    st, M = mass_steps(f)
    comp = parse_formula(f)
    steps = [st]
    if p.get("water"):
        n = parse_formula(f.split(".")[1]).get("O", 0) if "." in f else 0
        w = 18 * n
        v = w / M * 100
        steps.append(Step(bn(f"কেলাস পানির ভর = {n} × 18 = {w}; শতকরা = {w} ÷ {M:g} × 100 = {fmt(v)}%"), f"Water of crystallisation = {n} × 18 = {w}; % = {w} ÷ {M:g} × 100 = {fmt(v)}%"))
        return Result("chem_percent", f"water {fmt(v)}%", bn(f"পানি {fmt(v)}%"), steps, "", "", v, {"subject": CHEM})
    ans = []
    for el, n in comp.items():
        if p.get("element") and el != p["element"]:
            continue
        v = ELEMENTS[el][1] * n / M * 100
        steps.append(Step(bn(f"{el} এর শতকরা = ({ELEMENTS[el][1]:g} × {n}) ÷ {M:g} × 100 = {fmt(v)}%"), f"% of {el} = ({ELEMENTS[el][1]:g} × {n}) ÷ {M:g} × 100 = {fmt(v)}%"))
        ans.append(f"{el} {fmt(v)}%")
    a = ", ".join(ans)
    return Result("chem_percent", a, bn(a), steps, "মৌলের মোট ভর ÷ আণবিক ভর × 100", "Mass of the element in one formula ÷ molar mass × 100", ans, {"subject": CHEM})


register(Solver("chem_percent", 6, "শতকরা সংযুতি", "Percentage composition", {"formula": "compound", "element": "optional element", "water": "true for water of crystallisation"},
                _rec_percent, _solve_percent, ["Find the percentage of each element in CaCO3", "CuSO4.5H2O এ কেলাস পানির শতকরা পরিমাণ কত?"], CHEM))


# ================================================================ empirical and molecular formula

def _rec_empirical(text):
    if not has(text, "empirical", "স্থূল সংকেত", "স্থূলসংকেত", "molecular formula", "আণবিক সংকেত"):
        return None
    t = normalize(text)
    pairs = []
    for m in re.finditer(r"\b([A-Z][a-z]?)\s*[=:]?\s*(\d+(?:\.\d+)?)\s*(%|g|gram|গ্রাম)?", t):
        if m.group(1) in ELEMENTS and m.group(3):
            pairs.append((m.group(1), float(m.group(2))))
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(%|g|gram|গ্রাম)\s*(?:of\s*)?([A-Za-zঀ-৿]+)", t):
        sym = NAMES.get(m.group(3).lower()) or (m.group(3) if m.group(3) in ELEMENTS else None)
        if sym and sym not in [a for a, _ in pairs]:
            pairs.append((sym, float(m.group(1))))
    if len(pairs) < 2:
        return None
    mm = re.search(r"(?:molecular mass|আণবিক ভর|molar mass)\D{0,20}?(\d+(?:\.\d+)?)", t, re.I)
    return {"parts": pairs, "molar_mass": float(mm.group(1)) if mm else None}


def _solve_empirical(p):
    parts = p["parts"]
    steps = [Step("প্রতিটি মৌলের শতকরা/ভরকে পারমাণবিক ভর দিয়ে ভাগ করে মোল অনুপাত বের করি।", "Divide each element's % or mass by its atomic mass to get the mole ratio.")]
    ratios = [(el, x / ELEMENTS[el][1]) for el, x in parts]
    steps.append(Step(bn(", ".join(f"{el}: {fmt(x)} ÷ {ELEMENTS[el][1]:g} = {fmt(r)}" for (el, x), (_, r) in zip(parts, ratios))),
                      ", ".join(f"{el}: {fmt(x)} ÷ {ELEMENTS[el][1]:g} = {fmt(r)}" for (el, x), (_, r) in zip(parts, ratios))))
    lo = min(r for _, r in ratios)
    simple = [(el, r / lo) for el, r in ratios]
    steps.append(Step(bn("সবচেয়ে ছোটটি দিয়ে ভাগ করে: " + ", ".join(f"{el} = {r:.2f}" for el, r in simple)), "Divide by the smallest: " + ", ".join(f"{el} = {r:.2f}" for el, r in simple)))
    for k in range(1, 7):
        if all(abs(r * k - round(r * k)) < 0.12 for _, r in simple):
            break
    whole = [(el, int(round(r * k))) for el, r in simple]
    if k > 1:
        steps.append(Step(bn(f"পূর্ণসংখ্যা পেতে {k} দিয়ে গুণ করি: " + ", ".join(f"{el} = {n}" for el, n in whole)), f"Multiply by {k} to get whole numbers: " + ", ".join(f"{el} = {n}" for el, n in whole)))
    emp = "".join(f"{el}{n if n > 1 else ''}" for el, n in whole)
    steps.append(Step(bn(f"স্থূল সংকেত: {emp}"), f"Empirical formula: {emp}"))
    ans = f"empirical formula {emp}"
    ans_bn = f"স্থূল সংকেত {emp}"
    if p.get("molar_mass"):
        em = molar_mass(emp)
        n = round(p["molar_mass"] / em)
        mol = "".join(f"{el}{c * n if c * n > 1 else ''}" for el, c in whole)
        steps.append(Step(bn(f"স্থূল সংকেতের ভর = {em:g}; n = {fmt(p['molar_mass'])} ÷ {em:g} = {n}; আণবিক সংকেত = ({emp}){n} = {mol}"),
                          f"Empirical formula mass = {em:g}; n = {fmt(p['molar_mass'])} ÷ {em:g} = {n}; molecular formula = ({emp}){n} = {mol}"))
        ans += f", molecular formula {mol}"; ans_bn += f", আণবিক সংকেত {mol}"
    return Result("chem_empirical", ans, bn(ans_bn), steps, "শতকরা ÷ পারমাণবিক ভর, তারপর সবচেয়ে ছোট সংখ্যা দিয়ে ভাগ।", "% ÷ atomic mass, then divide by the smallest.", emp, {"subject": CHEM})


register(Solver("chem_empirical", 6, "স্থূল সংকেত ও আণবিক সংকেত", "Empirical and molecular formula", {"parts": "list of [element, percent or grams]", "molar_mass": "optional"},
                _rec_empirical, _solve_empirical, ["A compound has H = 2.04%, S = 32.65% and O = 65.30%. Determine its empirical formula.",
                                                  "A compound contains C 40%, H 6.67% and O 53.33%. Its molecular mass is 180. Find the molecular formula."], CHEM))


# ================================================================ balancing equations and stoichiometry

ARROW = re.compile(r"\s*(?:→|->|=>|⟶|=|⇌|<=>)\s*")


def parse_equation(text: str):
    t = normalize(text).translate(SUB).replace("−", "-")
    t = re.sub(r"\((?:s|l|g|aq)\)", "", t)
    m = re.search(r"((?:\d*[A-Z][A-Za-z0-9().·]*\s*\+\s*)*\d*[A-Z][A-Za-z0-9().·]*)\s*(?:→|->|=>|⟶|=|⇌|<=>)\s*((?:\d*[A-Z][A-Za-z0-9().·]*\s*\+\s*)*\d*[A-Z][A-Za-z0-9().·]*)", t)
    if not m:
        return None
    side = lambda s: [re.sub(r"^\d+", "", x.strip()).rstrip(".·") for x in s.split("+") if x.strip()]
    L, R = side(m.group(1)), side(m.group(2))
    try:
        for f in L + R:
            parse_formula(f)
    except ValueError:
        return None
    return L, R


def balance(L, R):
    species = L + R
    els = sorted({e for f in species for e in parse_formula(f)})
    rows = []
    for e in els:
        rows.append([parse_formula(f).get(e, 0) for f in L] + [-parse_formula(f).get(e, 0) for f in R])
    ns = sp.Matrix(rows).nullspace()
    if len(ns) != 1:
        raise ValueError("cannot balance uniquely")
    v = ns[0]
    v = v * sp.ilcm(*[x.q for x in v])
    if any(x <= 0 for x in v):
        v = -v
    if any(x <= 0 for x in v):
        raise ValueError("cannot balance")
    return [int(x) for x in v]


def eq_str(L, R, c):
    side = lambda fs, cs: " + ".join(f"{k if k > 1 else ''}{f}" for f, k in zip(fs, cs))
    return f"{side(L, c[:len(L)])} → {side(R, c[len(L):])}"


def _rec_balance(text):
    eq = parse_equation(text)
    if not eq:
        return None
    if not has(text, "balance", "সমতা", "সমতাকরণ", "balanced", "সমীকরণ", "equation") or _amount_mentions(text):
        return None
    return {"left": eq[0], "right": eq[1]}


def _amount_mentions(text):
    return bool(quantities(text)) or bool(re.search(r"\d+(?:\.\d+)?\s*(?:mole|mol|মোল|molecules|অণু|liter|litre|লিটার)", normalize(text)))


def _solve_balance(p):
    L, R = p["left"], p["right"]
    c = balance(L, R)
    els = sorted({e for f in L + R for e in parse_formula(f)})
    steps = [Step(bn(f"অসমতাকৃত: {' + '.join(L)} → {' + '.join(R)}"), f"Unbalanced: {' + '.join(L)} → {' + '.join(R)}"),
             Step("দুই পাশে প্রতিটি মৌলের পরমাণুর সংখ্যা সমান করতে সহগ বসাই।", "Put coefficients so each element has the same number of atoms on both sides.")]
    for e in els:
        l = sum(k * parse_formula(f).get(e, 0) for f, k in zip(L, c[:len(L)]))
        steps.append(Step(bn(f"{e}: বাম পাশে {l}, ডান পাশে {l}"), f"{e}: left {l}, right {l}"))
    s = eq_str(L, R, c)
    steps.append(Step(bn(f"সমতাকৃত সমীকরণ: {s}"), f"Balanced: {s}"))
    return Result("chem_balance", s, s, steps, "যে মৌল সবচেয়ে কম জায়গায় আছে সেটা দিয়ে শুরু করো; O আর H শেষে।", "Start with the element that appears in the fewest places; do O and H last.", c, {"subject": CHEM})


register(Solver("chem_balance", 7, "রাসায়নিক সমীকরণের সমতাকরণ", "Balancing chemical equations", {"left": "reactant formulas", "right": "product formulas"},
                _rec_balance, _solve_balance, ["Balance the equation: Al + O2 → Al2O3", "সমীকরণটির সমতা কর: Fe + H2O → Fe3O4 + H2"], CHEM))


def _rec_stoich(text):
    eq = parse_equation(text)
    if not eq:
        return None
    L, R = eq
    t = normalize(text).translate(SUB)
    given = []
    for m in re.finditer(r"(\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?-?\d+\)?)?)\s*(g|gram|গ্রাম|kg|কেজি|mole|mol|মোল|liter|litre|লিটার|L|molecules|টি অণু|অণু)(?![a-z])\s*(?:of\s*)?([A-Z][A-Za-z0-9().]*)?", t):
        unit = m.group(2).lower()
        f = (m.group(3) or "").rstrip(".") or None
        if f and f not in L + R:
            f = None
        if f is None:
            # formula right before the number ("Mg 5 g") or after "of"
            after = t[m.end():m.end() + 25]
            fm = re.search(r"([A-Z][A-Za-z0-9().]*)", after)
            f = fm.group(1) if fm and fm.group(1) in L + R else None
        if f is None:
            continue
        kind = "mass" if unit in ("g", "gram", "গ্রাম", "kg", "কেজি") else "mol" if unit in ("mole", "mol", "মোল") else "vol" if unit in ("liter", "litre", "লিটার", "l") else "n"
        val = _num(m.group(1)) * (1000 if unit in ("kg", "কেজি") else 1)
        given.append((f, kind, val))
    if not given:
        return None
    # what is asked: a species and a kind in the last sentence
    low = re.split(r"[.।](?=\s|$)", t)
    q = [s for s in low if any(w in s.lower() for w in ("?", "how", "what", "find", "calculate", "determine", "কত", "নির্ণয়", "বের"))]
    q = q[-1] if q else t
    want_f = None
    for f in sorted(L + R, key=len, reverse=True):
        if re.search(r"(?<![A-Za-z])" + re.escape(f) + r"(?![a-z0-9])", q) and f not in [g[0] for g in given]:
            want_f = f
            break
    for name, f in COMMON.items():
        if want_f is None and name in q.lower() and f in L + R and f not in [g[0] for g in given]:
            want_f = f
    ql = q.lower()
    want_kind = "vol" if any(w in ql for w in ("volume", "আয়তন", "আয়তন", "liter", "litre", "লিটার")) else "mol" if any(w in ql for w in ("mole", "মোল")) \
        else "n" if any(w in ql for w in ("molecules", "অণু")) else "mass"
    yld = re.search(r"(?:actual|obtained|produced|পাওয়া গেল|পাওয়া যায়|উৎপন্ন হয়)\D{0,30}?(\d+(?:\.\d+)?)\s*(?:g|গ্রাম)", t)
    want_yield = has(text, "yield", "উৎপাদন হার", "শতকরা উৎপাদন")
    actual = float(yld.group(1)) if (yld and want_yield) else None
    if want_yield:
        prod = [g for g in given if g[0] in R and g[1] == "mass"]
        reac = [g for g in given if g[0] in L]
        if prod and reac:
            want_f, actual, given, want_kind = prod[0][0], prod[0][2], reac, "mass"
    if want_f is None:
        return None
    return {"left": L, "right": R, "given": given, "want": want_f, "want_kind": want_kind, "yield_actual": actual}


def _solve_stoich(p):
    L, R = p["left"], p["right"]
    c = balance(L, R)
    coef = dict(zip(L + R, c))
    s = eq_str(L, R, c)
    steps = [Step(bn(f"সমতাকৃত সমীকরণ: {s}"), f"Balanced equation: {s}")]
    to_mol = {}
    for f, kind, val in p["given"]:
        M = molar_mass(f)
        n = val / M if kind == "mass" else val if kind == "mol" else val / STP if kind == "vol" else val / NA
        how = {"mass": f"{fmt(val)} ÷ {M:g}", "mol": f"{fmt(val)}", "vol": f"{fmt(val)} ÷ 22.4", "n": f"{fmt(val)} ÷ {NA:g}"}[kind]
        steps.append(Step(bn(f"{f}: {how} = {fmt(n)} মোল"), f"{f}: {how} = {fmt(n)} mol"))
        to_mol[f] = n
    reactants = [f for f in to_mol if f in L]
    if len(reactants) >= 2:
        ext = {f: to_mol[f] / coef[f] for f in reactants}
        lim = min(ext, key=ext.get)
        steps.append(Step(bn("প্রতিটি বিক্রিয়কের মোল ÷ সহগ: " + ", ".join(f"{f} = {fmt(v)}" for f, v in ext.items()) + f"; সবচেয়ে কম {lim}, তাই {lim} লিমিটিং বিক্রিয়ক"),
                          "Moles ÷ coefficient for each reactant: " + ", ".join(f"{f} = {fmt(v)}" for f, v in ext.items()) + f"; {lim} is smallest, so {lim} is the limiting reactant"))
        base, nb = lim, to_mol[lim]
        for f in reactants:
            if f != lim:
                used = nb * coef[f] / coef[lim]
                left = to_mol[f] - used
                steps.append(Step(bn(f"{f} খরচ হয় {fmt(used)} মোল, বাকি থাকে {fmt(left)} মোল = {fmt(left * molar_mass(f))} গ্রাম"),
                                  f"{f} used {fmt(used)} mol, left over {fmt(left)} mol = {fmt(left * molar_mass(f))} g"))
    else:
        base, nb = next(iter(to_mol.items()))
    want = p.get("want")
    if not want:
        raise ValueError("nothing asked")
    nw = nb * coef[want] / coef[base]
    steps.append(Step(bn(f"সমীকরণ থেকে {coef[base]} মোল {base} ≡ {coef[want]} মোল {want}; তাই {want} = {fmt(nb)} × {coef[want]}/{coef[base]} = {fmt(nw)} মোল"),
                      f"From the equation {coef[base]} mol {base} ≡ {coef[want]} mol {want}; so {want} = {fmt(nb)} × {coef[want]}/{coef[base]} = {fmt(nw)} mol"))
    k = p.get("want_kind", "mass")
    Mw = molar_mass(want)
    if k == "mass":
        v = nw * Mw; u, ub = "g", "গ্রাম"
        steps.append(Step(bn(f"ভর = {fmt(nw)} × {Mw:g} = {fmt(v)} গ্রাম"), f"Mass = {fmt(nw)} × {Mw:g} = {fmt(v)} g"))
    elif k == "vol":
        v = nw * STP; u, ub = "L at STP", "লিটার (প্রমাণ অবস্থায়)"
        steps.append(Step(bn(f"আয়তন = {fmt(nw)} × 22.4 = {fmt(v)} লিটার"), f"Volume = {fmt(nw)} × 22.4 = {fmt(v)} L"))
    elif k == "n":
        v = nw * NA; u, ub = "molecules", "টি অণু"
        steps.append(Step(bn(f"অণু = {fmt(nw)} × {NA:g} = {fmt(v)}"), f"Molecules = {fmt(nw)} × {NA:g} = {fmt(v)}"))
    else:
        v = nw; u, ub = "mol", "মোল"
    ans, ans_bn = f"{want}: {fmt(v)} {u}", f"{want}: {fmt(v)} {ub}"
    if p.get("yield_actual") is not None and k == "mass":
        y = p["yield_actual"] / v * 100
        steps.append(Step(bn(f"শতকরা উৎপাদন = প্রকৃত ÷ তাত্ত্বিক × 100 = {fmt(p['yield_actual'])} ÷ {fmt(v)} × 100 = {fmt(y)}%"),
                          f"Percentage yield = actual ÷ theoretical × 100 = {fmt(p['yield_actual'])} ÷ {fmt(v)} × 100 = {fmt(y)}%"))
        ans += f", yield {fmt(y)}%"; ans_bn += f", উৎপাদন {fmt(y)}%"
    return Result("chem_stoichiometry", ans, bn(ans_bn), steps, "আগে সমীকরণ সমতা করো, তারপর মোল অনুপাত ব্যবহার করো।", "Balance the equation first, then use the mole ratio.", v, {"subject": CHEM})


register(Solver("chem_stoichiometry", 6, "সমীকরণভিত্তিক হিসাব (লিমিটিং বিক্রিয়ক, উৎপাদন)", "Calculations from equations (limiting reactant, yield)",
                {"left": "reactants", "right": "products", "given": "list of [formula, mass|mol|vol|n, value]", "want": "formula asked", "want_kind": "mass|mol|vol|n"},
                _rec_stoich, _solve_stoich, ["2Mg + O2 → 2MgO. How many grams of MgO will be produced from 6 g Mg?",
                                            "N2 + H2 → NH3. How many liters of NH3 will be formed from 4 liter N2 at STP?"], CHEM))


# ================================================================ structure of the atom

AUFBAU = ["1s", "2s", "2p", "3s", "3p", "4s", "3d", "4p", "5s", "4d", "5p", "6s"]
CAP = {"s": 2, "p": 6, "d": 10, "f": 14}


def configuration(z: int) -> list[tuple[str, int]]:
    out, left = [], z
    for sub in AUFBAU:
        if left <= 0:
            break
        k = min(CAP[sub[-1]], left)
        out.append((sub, k)); left -= k
    if z in (24, 29):   # Cr and Cu: half-filled / filled d is more stable
        d = dict(out); d["4s"] = 1; d["3d"] = 5 if z == 24 else 10
        out = [(s, d[s]) for s, _ in out]
    return out


def _rec_atom(text):
    t = normalize(text)
    if not has(text, "electron", "ইলেকট্রন", "proton", "প্রোটন", "neutron", "নিউট্রন", "configuration", "বিন্যাস", "period", "পর্যায়", "পর্যায়", "group", "গ্রুপ", "valence", "যোজ্যতা", "শক্তিস্তর", "shell"):
        return None
    if has(text, "oxidation", "জারণ", "আধান", "চার্জ", "charge", "coulomb", "কুলম্ব"):
        return None
    z = a = None
    charge = 0
    m = re.search(r"(?:atomic number|পারমাণবিক সংখ্যা|পারমানবিক সংখ্যা|z\s*=)\D{0,8}(\d+)", t, re.I)
    if m:
        z = int(m.group(1))
    m = re.search(r"(?:mass number|ভরসংখ্যা|ভর সংখ্যা|a\s*=)\D{0,8}(\d+)", t, re.I)
    if m:
        a = int(m.group(1))
    m = re.search(r"\b(\d+)\s*([A-Z][a-z]?)\b(?!\s*\d)", t) or re.search(r"\b([A-Z][a-z]?)\s*-\s*(\d+)\b", t)
    sym = None
    if m:
        g = m.groups()
        if g[0].isdigit() and g[1] in ELEMENTS:
            sym, a = g[1], a or int(g[0])
        elif not g[0].isdigit() and g[0] in ELEMENTS:
            sym, a = g[0], a or int(g[1])
    if z is None:
        m2 = re.search(r"\b([A-Z][a-z]?)\s*\((\d+)\)", t)
        if m2 and m2.group(1) in ELEMENTS:
            sym, z = m2.group(1), int(m2.group(2))
    if z is None:
        for name, s_ in NAMES.items():
            if name in t.lower():
                sym = s_
        if sym is None:
            for f in re.findall(r"\b([A-Z][a-z]?)\b", t):
                if f in ELEMENTS and f not in ("I", "A", "S", "C", "N", "P", "K", "V", "B", "U") or (f in ("S", "C", "N", "P", "K") and re.search(r"\b" + f + r"\b\s*(?:atom|পরমাণু|element|মৌল)", t)):
                    sym = f
                    break
        if sym:
            z = ELEMENTS[sym][0]
    if z is None:
        return None
    t_sup = t.translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-"))
    m = re.search(r"([A-Z][a-z]?)\s*\^?\s*(\d?)([+-])(?!\d)", t_sup)
    if m and (sym is None or m.group(1) == sym):
        charge = int(m.group(2) or 1) * (1 if m.group(3) == "+" else -1)
    return {"z": z, "a": a, "charge": charge, "symbol": sym}


def _solve_atom(p):
    z, a, q = int(p["z"]), p.get("a"), int(p.get("charge") or 0)
    sym = p.get("symbol") or next((s for s, (n, _) in ELEMENTS.items() if n == z), f"Z={z}")
    e = z - q
    steps = [Step(bn(f"পারমাণবিক সংখ্যা Z = {z}, তাই প্রোটন = {z}"), f"Atomic number Z = {z}, so protons = {z}")]
    ans = [f"protons {z}"]
    ans_bn = [f"প্রোটন {z}"]
    if a:
        steps.append(Step(bn(f"নিউট্রন = ভরসংখ্যা − প্রোটন = {a} − {z} = {a - z}"), f"Neutrons = mass number − protons = {a} − {z} = {a - z}"))
        ans.append(f"neutrons {a - z}"); ans_bn.append(f"নিউট্রন {a - z}")
    steps.append(Step(bn(f"ইলেকট্রন = {z}{' − ' + str(q) if q > 0 else ' + ' + str(-q) if q < 0 else ''} = {e}" + (" (আয়ন)" if q else " (নিরপেক্ষ পরমাণু)")),
                      f"Electrons = {z}{' − ' + str(q) if q > 0 else ' + ' + str(-q) if q < 0 else ''} = {e}" + (" (ion)" if q else " (neutral atom)")))
    ans.append(f"electrons {e}"); ans_bn.append(f"ইলেকট্রন {e}")
    conf = configuration(e)
    cs = " ".join(f"{s}{'^' + str(k)}" for s, k in conf)
    steps.append(Step(bn(f"ইলেকট্রন বিন্যাস (আউফবাউ নীতি, 1s 2s 2p 3s 3p 4s 3d ...): {cs}"), f"Electron configuration (Aufbau order 1s 2s 2p 3s 3p 4s 3d ...): {cs}"))
    if z in (24, 29) and not q:
        steps.append(Step("Cr ও Cu তে অর্ধপূর্ণ/পূর্ণ d অরবিটাল বেশি স্থিতিশীল, তাই 4s এ ১টি ইলেকট্রন।", "Cr and Cu: a half-filled/filled d subshell is more stable, so 4s has 1 electron."))
    shells = {}
    for s, k in conf:
        shells[int(s[0])] = shells.get(int(s[0]), 0) + k
    sh = ", ".join(f"{'KLMNOP'[n - 1]}={k}" for n, k in sorted(shells.items()))
    steps.append(Step(bn(f"শক্তিস্তর অনুযায়ী: {sh}"), f"By shells: {sh}"))
    ans.append(f"configuration {cs}"); ans_bn.append(f"বিন্যাস {cs}")
    if not q:
        conf_n = configuration(z)
        period = max(int(s[0]) for s, _ in conf_n)
        last = conf_n[-1][0][-1]
        val_s = sum(k for s, k in conf_n if int(s[0]) == period and s[-1] == "s")
        val_p = sum(k for s, k in conf_n if int(s[0]) == period and s[-1] == "p")
        d = sum(k for s, k in conf_n if s[-1] == "d" and int(s[0]) == period - 1)
        if last == "s" and d == 0 or last == "p":
            group = val_s if val_p == 0 else 10 + val_s + val_p
            if z == 2:
                group = 18
        else:
            group = val_s + d
        steps.append(Step(bn(f"শেষ শক্তিস্তর {period}, তাই পর্যায় {period}; সর্বশেষ ইলেকট্রন {last} অরবিটালে, তাই {last}-ব্লক; গ্রুপ {group}"),
                          f"Outermost shell is {period}, so period {period}; last electron in {last}, so {last}-block; group {group}"))
        ans.append(f"period {period}, group {group}"); ans_bn.append(f"পর্যায় {period}, গ্রুপ {group}")
    return Result("chem_atom_structure", f"{sym}: " + "; ".join(ans), bn(f"{sym}: " + "; ".join(ans_bn)), steps,
                  "প্রোটন = Z, নিউট্রন = A − Z; ইলেকট্রন সাজাও 1s 2s 2p 3s 3p 4s 3d ক্রমে।", "Protons = Z, neutrons = A − Z; fill electrons in the order 1s 2s 2p 3s 3p 4s 3d.",
                  {"z": z, "e": e}, {"subject": CHEM})


register(Solver("chem_atom_structure", 3, "পরমাণুর গঠন, ইলেকট্রন বিন্যাস ও পর্যায় সারণিতে অবস্থান", "Atomic structure, electron configuration and position in the periodic table",
                {"z": "atomic number", "a": "mass number (optional)", "charge": "ion charge (optional)", "symbol": "element symbol (optional)"},
                _rec_atom, _solve_atom, ["Find the number of protons, neutrons and electrons in 23Na", "পারমাণবিক সংখ্যা ২৬ হলে মৌলটির ইলেকট্রন বিন্যাস লেখ এবং পর্যায় ও গ্রুপ নির্ণয় কর"], CHEM))


def _rec_isotope(text):
    if not has(text, "isotope", "আইসোটোপ", "average atomic mass", "গড় পারমাণবিক ভর", "relative atomic mass", "আপেক্ষিক পারমাণবিক ভর"):
        return None
    t = normalize(text)
    pairs = re.findall(r"(\d+(?:\.\d+)?)\s*(?:%|শতাংশ)", t)
    masses = (
        [int(x) for x in re.findall(r"\b(\d{1,3})\s*[A-Z][a-z]?\b", t)]
        or [int(x) for x in re.findall(r"[A-Z][a-z]?\s*-\s*(\d{1,3})\b", t)]
        or [int(x) for x in re.findall(r"\b(\d{1,3})\s*\(\s*\d+(?:\.\d+)?\s*(?:%|শতাংশ)", t)]
    )
    if len(masses) >= 2 and len(pairs) >= 1:
        ab = [float(x) for x in pairs[:len(masses)]]
        if len(ab) == len(masses) - 1:
            ab.append(100 - sum(ab))
        return {"masses": masses[:len(ab)], "abundance": ab}
    avg = re.search(r"(?:average|গড়|গড়|relative atomic mass|আপেক্ষিক পারমাণবিক ভর)\D{0,25}?(\d+\.\d+)", t)
    if len(masses) == 2 and avg:
        return {"masses": masses, "average": float(avg.group(1))}
    return None


def _solve_isotope(p):
    ms = p["masses"]
    if p.get("average") is not None:
        a1, a2 = ms
        x = (p["average"] - a2) / (a1 - a2) * 100
        steps = [Step(bn(f"ধরি {a1} এর শতকরা x, {a2} এর (100 − x)"), f"Let {a1} be x% and {a2} be (100 − x)%"),
                 Step(bn(f"({a1}x + {a2}(100 − x)) ÷ 100 = {fmt(p['average'])}"), f"({a1}x + {a2}(100 − x)) ÷ 100 = {fmt(p['average'])}"),
                 Step(bn(f"x = {fmt(x)}%, অন্যটি {fmt(100 - x)}%"), f"x = {fmt(x)}%, the other {fmt(100 - x)}%")]
        ans = f"{a1}: {fmt(x)}%, {a2}: {fmt(100 - x)}%"
        return Result("chem_isotope", ans, bn(ans), steps, "", "", x, {"subject": CHEM})
    ab = p["abundance"]
    avg = sum(m * a for m, a in zip(ms, ab)) / 100
    steps = [Step("গড় আপেক্ষিক পারমাণবিক ভর = Σ(ভরসংখ্যা × শতকরা পরিমাণ) ÷ 100", "Average relative atomic mass = Σ(mass number × % abundance) ÷ 100"),
             Step(bn(" + ".join(f"{m} × {fmt(a)}" for m, a in zip(ms, ab)) + f" ÷ 100 = {fmt(avg)}"), " + ".join(f"{m} × {fmt(a)}" for m, a in zip(ms, ab)) + f" ÷ 100 = {fmt(avg)}")]
    return Result("chem_isotope", fmt(avg), bn(fmt(avg)), steps, "প্রতিটি আইসোটোপের ভরকে তার শতকরা দিয়ে গুণ করে যোগ করো, তারপর ১০০ দিয়ে ভাগ।",
                  "Multiply each isotope's mass by its %, add, divide by 100.", avg, {"subject": CHEM})


register(Solver("chem_isotope", 3, "আইসোটোপ থেকে গড় পারমাণবিক ভর", "Average atomic mass from isotopes", {"masses": "mass numbers", "abundance": "percent of each", "average": "or the average, to find %"},
                _rec_isotope, _solve_isotope, ["Chlorine has two isotopes 35Cl (75%) and 37Cl (25%). Find its average atomic mass."], CHEM))


# ================================================================ oxidation number

FIXED = {"F": -1, "Li": 1, "Na": 1, "K": 1, "Rb": 1, "Be": 2, "Mg": 2, "Ca": 2, "Sr": 2, "Ba": 2, "Al": 3, "Zn": 2, "Ag": 1}


def _rec_ox(text):
    if not has(text, "oxidation number", "জারণ সংখ্যা", "jaron songkha", "oxidation state", "জারণ মান"):
        return None
    t = normalize(text).translate(SUB)
    m = re.search(r"([A-Z][a-z]?)\s*(?:in|এ|এর|-এ)\s*([A-Z][A-Za-z0-9()]*)\s*(\^?\s*\d?[+-])?", t)
    if m and m.group(1) in ELEMENTS:
        el, f, ch = m.group(1), m.group(2), m.group(3)
    else:
        fs = [x for x in re.findall(r"([A-Z][A-Za-z0-9()]*)(\^?\s*\d?[+-])?", t) if len(x[0]) > 1]
        if not fs:
            return None
        f, ch = fs[0]
        el = None
        m2 = re.search(r"(?:of|এর)\s*([A-Z][a-z]?)\b", t)
        if m2:
            el = m2.group(1)
    try:
        comp = parse_formula(f)
    except ValueError:
        return None
    charge = 0
    if ch:
        c = ch.replace("^", "").strip()
        charge = int(c[:-1] or 1) * (1 if c[-1] == "+" else -1)
    if el is None:
        el = next((e for e in comp if e not in ("O", "H") and e not in FIXED), None)
    if el is None or el not in comp:
        return None
    return {"formula": f, "element": el, "charge": charge}


def _solve_ox(p):
    f, el, q = p["formula"], p["element"], int(p.get("charge") or 0)
    comp = parse_formula(f)
    x = sp.Symbol("x")
    terms, known = [], []
    metals = [e for e in comp if e in FIXED]
    for e, n in comp.items():
        if e == el:
            terms.append(n * x); continue
        if e in FIXED:
            v = FIXED[e]
        elif e == "O":
            v = -1 if (f in ("H2O2", "Na2O2", "BaO2")) else -2
        elif e == "H":
            v = -1 if metals and len(comp) == 2 else 1
        elif e in ("Cl", "Br", "I") and el != e:
            v = -1
        else:
            raise ValueError("more than one unknown")
        terms.append(n * v); known.append(f"{e} = {v:+d}")
    sol = sp.solve(sp.Eq(sum(terms), q), x)[0]
    steps = [Step(bn("জানা জারণ সংখ্যা: " + ", ".join(known)), "Known oxidation numbers: " + ", ".join(known)),
             Step(bn(f"{el} এর জারণ সংখ্যা x ধরি; সব জারণ সংখ্যার যোগফল = {'আয়নের চার্জ ' + str(q) if q else '0'}"), f"Let {el} be x; the total must equal {'the ion charge ' + str(q) if q else '0'}"),
             Step(bn(f"{sp.sstr(sum(terms))} = {q}"), f"{sp.sstr(sum(terms))} = {q}"),
             Step(bn(f"x = {int(sol):+d}" if sol.is_integer else f"x = {sol}"), f"x = {int(sol):+d}" if sol.is_integer else f"x = {sol}")]
    a = f"{el} in {f}: {int(sol):+d}" if sol.is_integer else f"{el} in {f}: {sol}"
    return Result("chem_oxidation", a, bn(a.replace(" in ", " এর জারণ সংখ্যা (") .replace(":", "):")) if False else bn(f"{f} এ {el} এর জারণ সংখ্যা {int(sol):+d}" if sol.is_integer else f"{f} এ {el}: {sol}"),
                  steps, "O = −2, H = +1, ক্ষার ধাতু +1; মোট যোগফল যৌগে ০, আয়নে চার্জের সমান।", "O = −2, H = +1, alkali metals +1; the total is 0 for a compound and the charge for an ion.", float(sol), {"subject": CHEM})


register(Solver("chem_oxidation", 7, "জারণ সংখ্যা", "Oxidation number", {"formula": "compound or ion", "element": "element asked", "charge": "ion charge"},
                _rec_ox, _solve_ox, ["Determine the oxidation number of Mn in KMnO4", "K2Cr2O7 এ Cr এর জারণ সংখ্যা কত?"], CHEM))


# ================================================================ pH

def _rec_ph(text):
    if not has(text, "ph", "পিএইচ", "poh"):
        return None
    if not re.search(r"\bp\s*h\b|পিএইচ|\bpoh\b", text.lower()):
        return None
    t = normalize(text)
    conc = re.search(r"(\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?-?\d+\)?)?)\s*(?:M\b|molar|মোলার|mol/l|mol l-1|moll-1)", t, re.I)
    h = re.search(r"\[\s*h\s*\+?\s*\]\s*=\s*(\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?-?\d+\)?)?)", t, re.I)
    oh = re.search(r"\[\s*oh\s*-?\s*\]\s*=\s*(\d+(?:\.\d+)?(?:\s*(?:×|x|\*)\s*10\s*\^?\s*\(?-?\d+\)?)?)", t, re.I)
    phv = re.search(r"\bph\s*(?:=|is|of|হলে|value)?\s*(\d+(?:\.\d+)?)", t, re.I)
    fs = formulas_in(text)
    base = any(f in ("NaOH", "KOH", "LiOH") for f in fs) or has(text, "base", "ক্ষার")
    acid = next((f for f in fs if f in ("HCl", "HNO3", "HBr", "HI", "H2SO4")), None)
    alkali = next((f for f in fs if f in ("NaOH", "KOH", "LiOH", "Ca(OH)2", "Ba(OH)2")), None)
    if h:
        return {"H": _num(h.group(1))}
    if oh:
        return {"OH": _num(oh.group(1))}
    if conc and (acid or alkali):
        c = _num(conc.group(1))
        if acid:
            return {"H": c * (2 if acid == "H2SO4" else 1), "note": acid}
        return {"OH": c * (2 if alkali in ("Ca(OH)2", "Ba(OH)2") else 1), "note": alkali}
    if phv:
        return {"pH": float(phv.group(1))}
    return None


def _solve_ph(p):
    steps = []
    if "pH" in p:
        ph = p["pH"]
        h = 10 ** (-ph)
        steps = [Step(bn(f"[H⁺] = 10^(−pH) = 10^(−{fmt(ph)}) = {fmt(h)} মোল/লিটার"), f"[H⁺] = 10^(−pH) = 10^(−{fmt(ph)}) = {fmt(h)} mol/L")]
    elif "H" in p:
        h = p["H"]
        if p.get("note"):
            steps.append(Step(bn(f"{p['note']} তীব্র এসিড, সম্পূর্ণ বিয়োজিত হয়: [H⁺] = {fmt(h)} মোল/লিটার"), f"{p['note']} is a strong acid and dissociates fully: [H⁺] = {fmt(h)} mol/L"))
        ph = -math.log10(h)
        steps.append(Step(bn(f"pH = −log[H⁺] = −log({fmt(h)}) = {fmt(ph)}"), f"pH = −log[H⁺] = −log({fmt(h)}) = {fmt(ph)}"))
    else:
        oh = p["OH"]
        if p.get("note"):
            steps.append(Step(bn(f"{p['note']} তীব্র ক্ষার: [OH⁻] = {fmt(oh)} মোল/লিটার"), f"{p['note']} is a strong base: [OH⁻] = {fmt(oh)} mol/L"))
        poh = -math.log10(oh); ph = 14 - poh
        steps += [Step(bn(f"pOH = −log({fmt(oh)}) = {fmt(poh)}"), f"pOH = −log({fmt(oh)}) = {fmt(poh)}"), Step(bn(f"pH = 14 − pOH = {fmt(ph)}"), f"pH = 14 − pOH = {fmt(ph)}")]
    nature = ("acidic", "অম্লীয়") if ph < 7 - 1e-9 else ("basic", "ক্ষারীয়") if ph > 7 + 1e-9 else ("neutral", "নিরপেক্ষ")
    steps.append(Step(bn(f"pH {fmt(ph)} {'< 7' if ph < 7 else '> 7' if ph > 7 else '= 7'}, তাই দ্রবণটি {nature[1]}"), f"pH {fmt(ph)} {'< 7' if ph < 7 else '> 7' if ph > 7 else '= 7'}, so the solution is {nature[0]}"))
    if "pH" in p:
        return Result("chem_ph", f"[H+] = {fmt(h)} mol/L ({nature[0]})", bn(f"[H⁺] = {fmt(h)} মোল/লিটার ({nature[1]})"), steps, "", "", h, {"subject": CHEM})
    return Result("chem_ph", f"pH = {fmt(ph)} ({nature[0]})", bn(f"pH = {fmt(ph)} ({nature[1]})"), steps, "pH = −log[H⁺]; ক্ষারের জন্য আগে pOH, তারপর 14 − pOH।",
                  "pH = −log[H⁺]; for a base find pOH first, then 14 − pOH.", ph, {"subject": CHEM})


register(Solver("chem_ph", 9, "pH নির্ণয়", "pH calculations", {"H": "[H+] mol/L", "OH": "[OH-] mol/L", "pH": "given pH"}, _rec_ph, _solve_ph,
                ["Find the pH of 0.01 M HCl solution", "0.001 M NaOH দ্রবণের pH কত?"], CHEM))


# ================================================================ heat of reaction from bond energies

BOND = {"C-H": 414, "H-H": 436, "Cl-Cl": 244, "C-Cl": 330, "H-Cl": 432, "O=O": 498, "O-H": 464, "C=O": 805, "N≡N": 946, "N-H": 391, "C-C": 347,
        "C=C": 611, "H-Br": 366, "Br-Br": 193, "I-I": 151, "H-I": 299, "F-F": 158, "H-F": 568, "C-O": 360, "C≡C": 837}
BONDS_IN = {"CH4": {"C-H": 4}, "Cl2": {"Cl-Cl": 1}, "CH3Cl": {"C-H": 3, "C-Cl": 1}, "HCl": {"H-Cl": 1}, "H2": {"H-H": 1}, "O2": {"O=O": 1},
            "H2O": {"O-H": 2}, "CO2": {"C=O": 2}, "N2": {"N≡N": 1}, "NH3": {"N-H": 3}, "C2H6": {"C-C": 1, "C-H": 6}, "C2H4": {"C=C": 1, "C-H": 4},
            "C2H2": {"C≡C": 1, "C-H": 2}, "HBr": {"H-Br": 1}, "Br2": {"Br-Br": 1}, "I2": {"I-I": 1}, "HI": {"H-I": 1}, "F2": {"F-F": 1}, "HF": {"H-F": 1},
            "CH2Cl2": {"C-H": 2, "C-Cl": 2}, "CH3OH": {"C-H": 3, "C-O": 1, "O-H": 1}}


def _rec_bond(text):
    if not has(text, "bond energy", "বন্ধন শক্তি", "বন্ধনশক্তি", "ΔH", "ΔH", "heat of reaction", "বিক্রিয়া তাপ", "enthalpy", "এনথালপি", "heat change", "তাপের পরিবর্তন"):
        return None
    eq = parse_equation(text.replace("ΔH", ""))
    if not eq:
        return None
    t = normalize(text).replace("—", "-")
    given = {}
    for m in re.finditer(r"([A-Z][a-z]?)\s*([-=≡])\s*([A-Z][a-z]?)\s*(?:bond)?\s*[=:]?\s*(\d+(?:\.\d+)?)", t):
        given[f"{m.group(1)}{m.group(2)}{m.group(3)}"] = float(m.group(4))
    if any(f not in BONDS_IN for f in eq[0] + eq[1]):
        return None
    return {"left": eq[0], "right": eq[1], "energies": given}


def _solve_bond(p):
    L, R = p["left"], p["right"]
    c = balance(L, R)
    E = dict(BOND)
    for k, v in (p.get("energies") or {}).items():
        E[k] = v
        a, s, b = k[:-1].rstrip("-=≡"), k, None
    def total(fs, cs):
        parts, tot = [], 0
        for f, k in zip(fs, cs):
            for b, n in BONDS_IN[f].items():
                key = b if b in E else "-".join(reversed(b.split("-")))
                parts.append(f"{k * n}×{b}({E[key]:g})")
                tot += k * n * E[key]
        return parts, tot
    pb, broken = total(L, c[:len(L)])
    pf, formed = total(R, c[len(L):])
    dh = broken - formed
    steps = [Step(bn(f"সমতাকৃত: {eq_str(L, R, c)}"), f"Balanced: {eq_str(L, R, c)}"),
             Step(bn(f"ভাঙা বন্ধনের শক্তি = {' + '.join(pb)} = {fmt(broken)} kJ"), f"Energy to break bonds = {' + '.join(pb)} = {fmt(broken)} kJ"),
             Step(bn(f"গঠিত বন্ধনের শক্তি = {' + '.join(pf)} = {fmt(formed)} kJ"), f"Energy released forming bonds = {' + '.join(pf)} = {fmt(formed)} kJ"),
             Step(bn(f"ΔH = {fmt(broken)} − {fmt(formed)} = {fmt(dh)} kJ/mol"), f"ΔH = {fmt(broken)} − {fmt(formed)} = {fmt(dh)} kJ/mol"),
             Step("ΔH ঋণাত্মক, তাই তাপোৎপাদী বিক্রিয়া।" if dh < 0 else "ΔH ধনাত্মক, তাই তাপহারী বিক্রিয়া।", "ΔH is negative, so the reaction is exothermic." if dh < 0 else "ΔH is positive, so the reaction is endothermic.")]
    kind = ("exothermic", "তাপোৎপাদী") if dh < 0 else ("endothermic", "তাপহারী")
    return Result("chem_bond_energy", f"ΔH = {fmt(dh)} kJ/mol ({kind[0]})", bn(f"ΔH = {fmt(dh)} kJ/mol ({kind[1]})"), steps,
                  "ΔH = ভাঙা বন্ধনের মোট শক্তি − গঠিত বন্ধনের মোট শক্তি", "ΔH = bonds broken − bonds formed", dh, {"subject": CHEM})


register(Solver("chem_bond_energy", 8, "বন্ধন শক্তি থেকে বিক্রিয়া তাপ", "Heat of reaction from bond energies", {"left": "reactants", "right": "products", "energies": "dict bond -> kJ/mol"},
                _rec_bond, _solve_bond, ["Determine the heat change ΔH in the reaction CH4 + Cl2 → CH3Cl + HCl using bond energies"], CHEM))


# ================================================================ Graham's law of diffusion

def _rec_graham(text):
    if not has(text, "diffusion", "ব্যাপন", "effusion", "নিঃসরণ", "graham", "গ্রাহাম", "faster", "দ্রুত"):
        return None
    fs = [f for f in formulas_in(text) if f in GASES or len(parse_formula(f)) >= 1]
    if len(fs) < 2:
        return None
    return {"gas1": fs[0], "gas2": fs[1]}


def _solve_graham(p):
    a, b = p["gas1"], p["gas2"]
    Ma, Mb = molar_mass(a), molar_mass(b)
    r = math.sqrt(Mb / Ma)
    steps = [Step("গ্রাহামের ব্যাপন সূত্র: r₁/r₂ = √(M₂/M₁)", "Graham's law: r₁/r₂ = √(M₂/M₁)"),
             Step(bn(f"M({a}) = {Ma:g}, M({b}) = {Mb:g}"), f"M({a}) = {Ma:g}, M({b}) = {Mb:g}"),
             Step(bn(f"r({a})/r({b}) = √({Mb:g}/{Ma:g}) = {fmt(r)}"), f"r({a})/r({b}) = √({Mb:g}/{Ma:g}) = {fmt(r)}")]
    faster = a if r > 1 else b
    steps.append(Step(bn(f"{faster} হালকা, তাই দ্রুত ব্যাপিত হয়।"), f"{faster} is lighter, so it diffuses faster."))
    return Result("chem_graham", f"r({a}) : r({b}) = {fmt(r)} : 1; {faster} diffuses faster", bn(f"r({a}) : r({b}) = {fmt(r)} : 1; {faster} দ্রুত ব্যাপিত হয়"), steps,
                  "হালকা গ্যাস দ্রুত ব্যাপিত হয়: হার ∝ 1/√M", "Lighter gases diffuse faster: rate ∝ 1/√M", r, {"subject": CHEM})


register(Solver("chem_graham", 2, "গ্যাসের ব্যাপন হার (গ্রাহামের সূত্র)", "Rate of diffusion (Graham's law)", {"gas1": "formula", "gas2": "formula"},
                _rec_graham, _solve_graham, ["Compare the rate of diffusion of H2 and O2"], CHEM))
