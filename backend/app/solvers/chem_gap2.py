"""Chemistry gap batch 2: custom-type solvers built on the batch-1 engines.

1. chem_reaction_classify - type(s) of a GIVEN equation, with why (a reaction
   can be displacement AND redox, neutralisation AND double displacement...).
2. chem_hydrocarbon - alkane/alkene/alkyne from formula or name, general
   formula, nth member, condensed structure, alkane isomer count/names (small n).
3. chem_combustion_mass - complete combustion mass chain without a given
   equation: fuel mass -> CO2 / H2O / O2 needed (and the reverse).
4. chem_mass_chain - alloy / ore / fertilizer / percentage-composition mass
   chains, with purity and extraction-yield percentages.
5. chem_bond_type - ionic vs covalent (vs metallic) with reason; polyatomic
   salts get the honest "ionic between ions, covalent inside the ion" answer.
6. chem_salt_from_acid_base - salt name + formula from acid + base (batch-1
   formula writer), plus the reverse (which acid/base made this salt).
7. chem_oxide_character - acidic / basic / amphoteric / neutral oxides and
   the basic -> acidic trend across a period.

All recognizers accept Bangla / English / Banglish cues. Anything outside the
rules is declined honestly (covered=False), never guessed.
"""
import re
from math import gcd

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, register
from .chem_more import ox_states
from .chemistry import (CHEM, COMMON, ELEMENTS, NAMES, SUB, balance, bn, eq_str,
                        formulas_in, molar_mass, parse_equation, parse_formula)
from .reaction_engine import (ANIONS, CATIONS, METALS, TREND, acid_anion,
                              is_acid, is_soluble, salt_formula, split_salt)
from .science import fmt, has, normalize

NONMETALS = {"H", "C", "N", "O", "F", "P", "S", "Cl", "Br", "I", "Se", "He", "Ne", "Ar", "B", "Si"}
EN = {e: v[4] for e, v in TREND.items()}
EN.update({"B": 2.04, "Si": 1.90, "Ag": 1.93, "Pb": 1.87, "Sn": 1.96, "Ba": 0.89,
           "Mn": 1.55, "Cr": 1.66, "Ni": 1.91, "Co": 1.88, "Hg": 2.00, "Au": 2.54, "Be": 1.57})


def _t(text):
    return normalize(to_ascii_digits(text)).translate(SUB)


def _decline(type_id, hint_bn, hint_en, why_bn, why_en):
    return Result(type_id,
                  "I don't know this for certain from my rules - I won't guess. Ask your teacher.",
                  "এটি আমার নিয়মে নিশ্চিত জানি না — অনুমান করে বলব না। শিক্ষককে জিজ্ঞেস করো।",
                  [Step(why_bn, why_en)], hint_bn, hint_en, None,
                  {"subject": CHEM, "covered": False})


_MASS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(kg|কেজি|কিলোগ্রাম|ton|tonne|টন|gram|grams|গ্রাম|g)(?![a-z])", re.I)


def _masses(t):
    """[(grams, start, end)] for every mass mention."""
    out = []
    for m in _MASS_RE.finditer(t):
        unit = m.group(2).lower()
        k = 1000 if unit in ("kg", "কেজি", "কিলোগ্রাম") else 1_000_000 if unit in ("ton", "tonne", "টন") else 1
        out.append((float(m.group(1)) * k, m.start(), m.end()))
    return out


def _percents(t):
    return [(float(m.group(1)), m.start()) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*%", t)]


def _element_asked(t, comp):
    """Element symbol/name mentioned on its own (not only inside a formula)."""
    low = t.lower()
    for name, sym in sorted(NAMES.items(), key=lambda x: -len(x[0])):
        if sym in comp and name in low:
            return sym
    for sym in sorted(comp, key=len, reverse=True):
        if re.search(rf"(?<![A-Za-z]){sym}(?![a-z0-9])", t):
            return sym
    return None


# ================================================================ 1. reaction classifier
_CLASSIFY_CUES = ("কোন ধরনের বিক্রিয়া", "কী ধরনের বিক্রিয়া", "কি ধরনের বিক্রিয়া", "বিক্রিয়ার ধরন",
                  "বিক্রিয়াটি কোন", "কোন প্রকারের বিক্রিয়া", "শ্রেণিবিভাগ", "type of reaction",
                  "what type", "which type", "classify", "reaction type", "kon dhoroner bikriya",
                  "ki dhoroner bikriya", "bikriyar dhoron", "is it a displacement",
                  "প্রতিস্থাপন বিক্রিয়া কি", "সংযোজন বিক্রিয়া কি", "বিয়োজন বিক্রিয়া কি")
_PHYS_CHEM = [
    (("বরফ গলা", "ice melting", "melting of ice", "মোম গলা", "wax melting", "পানি ফুটানো",
      "boiling water", "পানি বাষ্পীভূত", "evaporation of water", "চিনি পানিতে দ্রবীভূত",
      "sugar dissolving"), "physical"),
    (("কাগজ পোড়ানো", "burning paper", "লোহায় মরচে", "rusting", "দুধ টক", "souring of milk",
      "কাঠ পোড়ানো", "burning wood", "ডিম সিদ্ধ", "boiling an egg"), "chemical"),
]


def _rec_classify(text):
    if has(text, "balance", "সমতাকরণ", "সমতা কর", "half reaction", "অর্ধবিক্রিয়া",
           "oxidising agent", "oxidizing agent", "reducing agent", "জারক", "বিজারক"):
        return None
    if has(text, "ভৌত পরিবর্তন", "রাসায়নিক পরিবর্তন", "physical change", "chemical change",
           "ভৌত না রাসায়নিক", "physical or chemical"):
        for cues, kind in _PHYS_CHEM:
            if has(text, *cues):
                return {"mode": "change", "kind": kind}
        return None
    if not has(text, *_CLASSIFY_CUES):
        return None
    eq = parse_equation(text)
    if not eq:
        return None
    dh = re.search(r"(?:ΔH|delta\s*h|dH)\s*=\s*(-?\d+(?:\.\d+)?)", _t(text), re.I)
    return {"mode": "equation", "left": eq[0], "right": eq[1],
            "dh": float(dh.group(1)) if dh else None}


def _is_element(f):
    return len(parse_formula(f)) == 1


def _classify(L, R):
    """[(label_en, label_bn, why_en, why_bn)] - every type that applies, specific first."""
    labels = []
    add = lambda en, bn_, wen, wbn: labels.append((en, bn_, wen, wbn))
    acids = [f for f in L if is_acid(f)]
    salts_l = {f: split_salt(f) for f in L}
    salts_r = {f: split_salt(f) for f in R}
    # combustion
    if "O2" in L:
        fuel = [f for f in L if f != "O2"]
        if fuel and all(set(parse_formula(f)) <= {"C", "H", "O"} or _is_element(f) or f == "CO" for f in fuel):
            add("Combustion", "দহন বিক্রিয়া",
                "A fuel burns in oxygen, giving its oxide(s) (CO2 and H2O for a hydrocarbon).",
                "জ্বালানি অক্সিজেনে পুড়ে অক্সাইড দেয় (হাইড্রোকার্বন হলে CO2 ও পানি)।")
    # neutralisation / acid + carbonate / acid + oxide
    for acid in acids:
        for f in L:
            sp = salts_l.get(f)
            if not sp:
                continue
            if sp[1] == "OH" and "H2O" in R:
                add("Neutralisation (acid-base)", "প্রশমন বিক্রিয়া (এসিড-ক্ষার)",
                    "H+ from the acid and OH- from the alkali form water; the rest is a salt.",
                    "এসিডের H⁺ ও ক্ষারের OH⁻ মিলে পানি হয়, বাকিটা লবণ।")
            elif sp[1] in ("CO3", "HCO3") and "CO2" in R:
                add("Acid + carbonate", "এসিড-কার্বনেট বিক্রিয়া",
                    "Acid + carbonate gives a salt, carbon dioxide (fizzing) and water.",
                    "এসিড + কার্বনেট → লবণ + কার্বন ডাইঅক্সাইড (বুদবুদ) + পানি।")
            elif sp[1] == "O" and "H2O" in R:
                add("Acid + basic oxide", "এসিড + ক্ষারকীয় অক্সাইড বিক্রিয়া",
                    "A basic oxide neutralises the acid, giving a salt and water.",
                    "ক্ষারকীয় অক্সাইড এসিডকে প্রশমিত করে লবণ ও পানি দেয়।")
    # precipitation
    ppt = [f for f, sp in salts_r.items() if sp and not is_soluble(sp[0], sp[1])
           and f not in ("H2O",) and sp[1] not in ("O",)]
    two_salts = len([f for f in L if salts_l[f] and salts_l[f][1] not in ("O", "OH")]) >= 2
    if ppt and (two_salts or set(L) == {"CO2", "Ca(OH)2"}):
        add("Precipitation", "অধঃক্ষেপণ বিক্রিয়া",
            f"{ppt[0]} is insoluble, so it falls out of solution as a precipitate.",
            f"{ppt[0]} অদ্রবণীয়, তাই অধঃক্ষেপ হিসেবে পড়ে।")
    # displacement: element + compound -> element + compound
    if any(_is_element(f) for f in L) and any(_is_element(f) for f in R) \
            and any(not _is_element(f) for f in L) and any(not _is_element(f) for f in R):
        el_l = [f for f in L if _is_element(f)][0]
        el_r = [f for f in R if _is_element(f)][0]
        add("Displacement (single replacement)", "প্রতিস্থাপন বিক্রিয়া",
            f"{el_l} takes the place of {el_r} in its compound - the more reactive element displaces the less reactive one.",
            f"{el_l} যৌগ থেকে {el_r} কে সরিয়ে নিজে তার জায়গা নেয় — বেশি সক্রিয় মৌল কম সক্রিয়কে সরায়।")
    # double displacement: two compounds swap partners
    if len(L) == 2 and len(R) == 2 and all(not _is_element(f) for f in L + R) \
            and not any(lbl[0].startswith("Combustion") for lbl in labels):
        add("Double displacement", "দ্বি-প্রতিস্থাপন বিক্রিয়া",
            "Two compounds swap partners: the cations and anions exchange places.",
            "দুটি যৌগের ধনাত্মক ও ঋণাত্মক আয়ন পরস্পর জায়গা বদল করে।")
    # combination / decomposition by count
    if len(L) >= 2 and len(R) == 1:
        add("Combination (addition / synthesis)", "সংযোজন বিক্রিয়া",
            "Two or more reactants join to form a single product.",
            "দুই বা ততোধিক বিক্রিয়ক মিলে একটিমাত্র উৎপাদ গঠন করে।")
    if len(L) == 1 and len(R) >= 2:
        add("Decomposition", "বিয়োজন বিক্রিয়া",
            "One compound breaks down into two or more simpler substances (usually on heating).",
            "একটি যৌগ ভেঙে দুই বা ততোধিক সরল পদার্থে পরিণত হয় (সাধারণত তাপে)।")
    if set(L) == {"CaO", "H2O"}:
        add("Hydration (slaking)", "আর্দ্রীকরণ (কলিচুন তৈরি)",
            "Calcium oxide takes up water to form slaked lime.",
            "ক্যালসিয়াম অক্সাইড পানি গ্রহণ করে কলিচুন গঠন করে।")
    # redox: oxidation number change
    try:
        changed = []
        ox_l = {f: ox_states(f) for f in L}
        ox_r = {f: ox_states(f) for f in R}
        for el in sorted({e for o in ox_l.values() for e in o}):
            lv = {o[el] for o in ox_l.values() if el in o}
            rv = {o[el] for o in ox_r.values() if el in o}
            if lv and rv and lv != rv:
                changed.append(f"{el}: {'/'.join(str(v) for v in sorted(lv))} → {'/'.join(str(v) for v in sorted(rv))}")
        if changed:
            add("Redox (oxidation-reduction)", "রেডক্স (জারণ-বিজারণ) বিক্রিয়া",
                "Oxidation numbers change (" + "; ".join(changed) + ") - electrons are transferred.",
                "জারণ সংখ্যা বদলায় (" + "; ".join(changed) + ") — ইলেকট্রন স্থানান্তর ঘটে।")
    except Exception:
        pass
    return labels


def _solve_classify(p):
    if p["mode"] == "change":
        phys = p["kind"] == "physical"
        a_en = "Physical change" if phys else "Chemical change"
        a_bn = "ভৌত পরিবর্তন" if phys else "রাসায়নিক পরিবর্তন"
        why_en = ("Only the state/form changes; no new substance is formed and it is usually reversible."
                  if phys else
                  "A new substance with new properties is formed; it is not easily reversed.")
        why_bn = ("শুধু অবস্থা/রূপ বদলায়, নতুন পদার্থ তৈরি হয় না এবং সাধারণত ফিরিয়ে আনা যায়।"
                  if phys else
                  "নতুন ধর্মসহ নতুন পদার্থ তৈরি হয়; সহজে আগের অবস্থায় ফেরানো যায় না।")
        return Result("chem_reaction_classify", a_en, a_bn, [Step(why_bn, why_en)],
                      "নতুন পদার্থ তৈরি হলো কিনা দেখো।", "Check whether a new substance forms.",
                      p["kind"], {"subject": CHEM})
    L, R = p["left"], p["right"]
    labels = _classify(L, R)
    if p.get("dh") is not None:
        if p["dh"] < 0:
            labels.append(("Exothermic", "তাপোৎপাদী বিক্রিয়া",
                           f"ΔH = {fmt(p['dh'])} kJ/mol is negative, so heat is given out.",
                           f"ΔH = {fmt(p['dh'])} kJ/mol ঋণাত্মক, তাই তাপ নির্গত হয়।"))
        elif p["dh"] > 0:
            labels.append(("Endothermic", "তাপহারী বিক্রিয়া",
                           f"ΔH = {fmt(p['dh'])} kJ/mol is positive, so heat is taken in.",
                           f"ΔH = {fmt(p['dh'])} kJ/mol ধনাত্মক, তাই তাপ শোষিত হয়।"))
    if not labels:
        return _decline("chem_reaction_classify",
                        "বিক্রিয়ক ও উৎপাদের সংখ্যা আর ধরন দেখো।",
                        "Count reactants and products and check what kind they are.",
                        "স্কুল পর্যায়ের ধরনে (সংযোজন, বিয়োজন, প্রতিস্থাপন, দ্বি-প্রতিস্থাপন, দহন, প্রশমন, অধঃক্ষেপণ) এটি মেলাতে পারলাম না।",
                        "It does not match the school-level types (combination, decomposition, displacement, double displacement, combustion, neutralisation, precipitation) from my rules.")
    steps = []
    try:
        c = balance(L, R)
        steps.append(Step(bn(f"সমতাকৃত সমীকরণ: {eq_str(L, R, c)}"),
                          f"Balanced equation: {eq_str(L, R, c)}"))
    except Exception:
        steps.append(Step(bn(f"সমীকরণ: {' + '.join(L)} → {' + '.join(R)} (সমতা যাচাই করা যায়নি)"),
                          f"Equation: {' + '.join(L)} → {' + '.join(R)} (could not verify balance)"))
    for en, bn_, wen, wbn in labels:
        steps.append(Step(bn(f"{bn_}: {wbn}"), f"{en}: {wen}"))
    if len(labels) > 1:
        steps.append(Step("একটি বিক্রিয়া একাধিক ধরনের হতে পারে — উপরের সবগুলোই প্রযোজ্য।",
                          "One reaction can belong to more than one type - all of the above apply."))
    a_en = "; ".join(lbl[0] for lbl in labels)
    a_bn = "; ".join(lbl[1] for lbl in labels)
    return Result("chem_reaction_classify", a_en, bn(a_bn), steps,
                  "আগে বিক্রিয়ক-উৎপাদের সংখ্যা দেখো, তারপর কে কাকে সরালো/বদলালো, শেষে জারণ সংখ্যা।",
                  "Count reactants/products first, then who displaced/swapped whom, then oxidation numbers.",
                  [lbl[0] for lbl in labels], {"subject": CHEM})


register(Solver("chem_reaction_classify", 7, "বিক্রিয়ার ধরন নির্ণয় (দেওয়া সমীকরণ)",
                "Classifying a given reaction equation",
                {"left": "reactant formulas", "right": "product formulas"},
                _rec_classify, _solve_classify,
                ["Zn + CuSO4 → ZnSO4 + Cu এটি কোন ধরনের বিক্রিয়া?",
                 "What type of reaction is CaCO3 → CaO + CO2?"], CHEM))


# ================================================================ 2. hydrocarbons
_PREFIX = {1: "meth", 2: "eth", 3: "prop", 4: "but", 5: "pent", 6: "hex", 7: "hept", 8: "oct", 9: "non", 10: "dec"}
_PREFIX_BN = {1: "মিথ", 2: "ইথ", 3: "প্রোপ", 4: "বিউট", 5: "পেন্ট", 6: "হেক্স", 7: "হেপ্ট", 8: "অক্ট", 9: "নন", 10: "ডেক"}
_SERIES = {"alkane": ("ane", "অ্যালকেন", "CnH2n+2", lambda n: 2 * n + 2),
           "alkene": ("ene", "অ্যালকিন", "CnH2n", lambda n: 2 * n),
           "alkyne": ("yne", "অ্যালকাইন", "CnH2n-2", lambda n: 2 * n - 2)}
_ISOMER_COUNT = {1: 1, 2: 1, 3: 1, 4: 2, 5: 3, 6: 5, 7: 9, 8: 18}
_ISOMER_NAMES = {
    4: ["n-butane (CH3-CH2-CH2-CH3)", "2-methylpropane (CH3-CH(CH3)-CH3)"],
    5: ["n-pentane", "2-methylbutane", "2,2-dimethylpropane"],
    6: ["n-hexane", "2-methylpentane", "3-methylpentane", "2,2-dimethylbutane", "2,3-dimethylbutane"],
}
_BN_HC_NAMES = {}
for _n, _p in _PREFIX_BN.items():
    _BN_HC_NAMES[_p + "েন"] = (_n, "alkane")
    _BN_HC_NAMES[_p + "িন"] = (_n, "alkene")
    _BN_HC_NAMES[_p + "াইন"] = (_n, "alkyne")
_BN_HC_NAMES.update({"ইথিলিন": (2, "alkene"), "অ্যাসিটিলিন": (2, "alkyne"), "বেনজিন": (6, "benzene")})
_EN_HC_SPECIAL = {"ethylene": (2, "alkene"), "acetylene": (2, "alkyne"), "benzene": (6, "benzene")}


def _hc_formula(n, series):
    h = _SERIES[series][3](n)
    return f"C{n if n > 1 else ''}H{h}"


def _hc_name(n, series):
    return _PREFIX[n] + _SERIES[series][0]


def _condensed(n, series):
    if series == "alkane":
        if n == 1:
            return "CH4"
        return "-".join(["CH3"] + ["CH2"] * (n - 2) + ["CH3"])
    if series == "alkene":
        if n == 2:
            return "CH2=CH2"
        return "-".join(["CH2=CH"] + ["CH2"] * (n - 3) + ["CH3"]) if n >= 3 else "CH2=CH2"
    if n == 2:
        return "HC≡CH"
    return "-".join(["HC≡C"] + ["CH2"] * (n - 3) + ["CH3"]) if n >= 3 else "HC≡CH"


def _parse_hc_name(t):
    """(n, series) from an English/Bangla hydrocarbon name in the text, or None.
    Also returns (n, 'alcohol'|'aldehyde'|'acid') for -ol/-al/-oic acid names."""
    low = t.lower()
    for name, val in _EN_HC_SPECIAL.items():
        if re.search(rf"\b{name}\b", low):
            return val
    m = re.search(r"\b(meth|eth|prop|but|pent|hex|hept|oct|non|dec)(ane|ene|yne|anol|anal|anoic\s+acid)\b", low)
    if m:
        n = [k for k, v in _PREFIX.items() if v == m.group(1)][0]
        suffix = m.group(2)
        series = {"ane": "alkane", "ene": "alkene", "yne": "alkyne", "anol": "alcohol",
                  "anal": "aldehyde", "anoic acid": "acid"}[re.sub(r"\s+", " ", suffix)]
        return n, series
    for name, val in sorted(_BN_HC_NAMES.items(), key=lambda x: -len(x[0])):
        if name in t:
            return val
    if "ইথানল" in t:
        return 2, "alcohol"
    if "মিথানল" in t:
        return 1, "alcohol"
    return None


def _series_of_formula(comp):
    """(n, series) if comp is a plain hydrocarbon formula, else None."""
    if set(comp) != {"C", "H"}:
        return None
    n, h = comp["C"], comp["H"]
    if h == 2 * n + 2:
        return n, "alkane"
    if h == 2 * n:
        return n, "alkene"
    if h == 2 * n - 2 and n >= 2:
        return n, "alkyne"
    return n, "other"


_HC_CUES = ("হাইড্রোকার্বন", "hydrocarbon", "alkane", "alkene", "alkyne", "অ্যালকেন", "অ্যালকিন",
            "অ্যালকাইন", "সমাবয়ব", "isomer", "সমগোত্রীয়", "homologous", "সাধারণ সংকেত",
            "general formula", "সম্পৃক্ত", "অসম্পৃক্ত", "saturated", "unsaturated",
            "গাঠনিক সংকেত", "structural formula", "গঠন", "structure")


def _rec_hydrocarbon(text):
    t = _t(text)
    if has(text, "দহন", "combustion", "পোড়া", "আণবিক ভর", "molecular mass", "molar mass",
           "মোলার ভর", "bond energy", "বন্ধন শক্তি", "বন্ধন", "bond", "dot", "ডট") or _masses(t):
        return None
    # general formula / nth member of a series
    series_word = None
    for s, cues in (("alkane", ("alkane", "অ্যালকেন")), ("alkene", ("alkene", "অ্যালকিন")),
                    ("alkyne", ("alkyne", "অ্যালকাইন"))):
        if has(text, *cues):
            series_word = s
    if series_word and has(text, "সাধারণ সংকেত", "general formula", "সমগোত্রীয়", "homologous"):
        m = re.search(r"(\d+)\s*(?:তম|র্থ|th|st|nd|rd)?\s*(?:সদস্য|member)", t, re.I) or \
            re.search(r"(?:সদস্য|member)\D{0,10}?(\d+)", t, re.I) or \
            re.search(r"\bn\s*=\s*(\d+)", t, re.I)
        return {"mode": "general", "series": series_word,
                "n": int(m.group(1)) if m else None}
    if series_word and re.search(r"(\d+)\s*(?:তম|র্থ|th|st|nd|rd)\s*(?:সদস্য|member)", t, re.I):
        m = re.search(r"(\d+)", t)
        return {"mode": "general", "series": series_word, "n": int(m.group(1))}
    # formula given
    for f in formulas_in(text):
        try:
            comp = parse_formula(f)
        except ValueError:
            continue
        sf = _series_of_formula(comp)
        if sf and has(text, *_HC_CUES, "কোন ধরনের", "নাম কী", "নাম কি", "what is the name",
                      "কয়টি", "how many"):
            return {"mode": "formula", "formula": f, "n": sf[0], "series": sf[1],
                    "isomers": has(text, "সমাবয়ব", "isomer")}
    # name given
    parsed = _parse_hc_name(t)
    if parsed and has(text, "সংকেত", "formula", "গঠন", "structure", "কোন ধরনের", "সমাবয়ব",
                      "isomer", "কয়টি", "how many", "ধরন", "songket"):
        return {"mode": "name", "n": parsed[0], "series": parsed[1],
                "isomers": has(text, "সমাবয়ব", "isomer")}
    return None


def _isomer_steps(n, series):
    steps, ans = [], ""
    if series != "alkane":
        if n <= 3:
            steps.append(Step(bn(f"{_hc_formula(n, series)} এর কাঠামোগত সমাবয়ব ১টি (দ্বিবন্ধন/ত্রিবন্ধনের অবস্থান বদলানোর জায়গা নেই)।"),
                              f"{_hc_formula(n, series)} has 1 structural isomer (no room to move the multiple bond)."))
            ans = "; isomers: 1"
        else:
            steps.append(Step(bn(f"C{n} থেকে দ্বিবন্ধন/ত্রিবন্ধনের অবস্থান ও শাখা বদলে একাধিক সমাবয়ব হয় (যেমন 1-{_hc_name(n, series)}, 2-{_hc_name(n, series)}); এই পর্যায়ে মোট সংখ্যা না গুনে উদাহরণগুলো শেখো।"),
                              f"From C{n} the multiple bond can move and the chain can branch (e.g. 1-{_hc_name(n, series)}, 2-{_hc_name(n, series)}); at this level learn the examples rather than a total count."))
        return steps, ans
    if n in _ISOMER_COUNT:
        count = _ISOMER_COUNT[n]
        steps.append(Step(bn(f"{_hc_formula(n, 'alkane')} এর কাঠামোগত সমাবয়ব {count}টি।"),
                          f"{_hc_formula(n, 'alkane')} has {count} structural isomer(s)."))
        if n in _ISOMER_NAMES:
            steps.append(Step("সমাবয়বগুলো: " + ", ".join(_ISOMER_NAMES[n]),
                              "They are: " + ", ".join(_ISOMER_NAMES[n])))
        ans = f"; isomers: {count}"
    else:
        steps.append(Step(bn(f"C{n} অ্যালকেনের সমাবয়ব সংখ্যা অনেক বড় হয়ে যায় (C8 এই 18টি) — এই পর্যায়ে C6 পর্যন্ত (5টি) জানলেই চলবে, বড়গুলোর সংখ্যা আমি তালিকা থেকে অনুমান করব না।"),
                          f"Alkane isomer counts grow fast (C8 already has 18) - up to C6 (5 isomers) is enough at this level; I won't list bigger counts from memory."))
    return steps, ans


def _solve_hydrocarbon(p):
    hint_bn = "আগে কার্বন সংখ্যা n ধরো, তারপর H সংখ্যা CnH2n+2 / CnH2n / CnH2n-2 এর কোনটির সঙ্গে মেলে দেখো।"
    hint_en = "Count the carbons (n), then match the H count against CnH2n+2 / CnH2n / CnH2n-2."
    if p["mode"] == "general":
        series, n = p["series"], p.get("n")
        suffix, bn_name, general, _ = _SERIES[series]
        steps = [Step(bn(f"{bn_name} সমগোত্রীয় শ্রেণির সাধারণ সংকেত {general} (n = কার্বন সংখ্যা)।"),
                      f"The {series} homologous series has general formula {general} (n = number of carbons).")]
        ans = f"{series} general formula: {general}"
        if n:
            if series != "alkane" and n < 2:
                return _decline("chem_hydrocarbon", hint_bn, hint_en,
                                f"{bn_name} শ্রেণিতে কমপক্ষে ২টি কার্বন লাগে (দ্বিবন্ধন/ত্রিবন্ধনের জন্য)।",
                                f"The {series} series needs at least 2 carbons for the multiple bond.")
            f = _hc_formula(n, series)
            steps.append(Step(bn(f"n = {n} বসালে সংকেত {f}, নাম {_hc_name(n, series)}, গঠন {_condensed(n, series)}।"),
                              f"With n = {n}: formula {f}, name {_hc_name(n, series)}, structure {_condensed(n, series)}."))
            ans += f"; member {n}: {_hc_name(n, series)} ({f})"
        return Result("chem_hydrocarbon", ans, bn(ans), steps, hint_bn, hint_en, ans, {"subject": CHEM})
    n, series = p["n"], p["series"]
    if series == "benzene":
        steps = [Step("বেনজিন C6H6 একটি অ্যারোমেটিক হাইড্রোকার্বন — ছয় কার্বনের বলয়ে পর্যায়ক্রমে দ্বিবন্ধন থাকে, তাই এটি অ্যালকেন/অ্যালকিন/অ্যালকাইন কোনোটিই নয়।",
                      "Benzene C6H6 is an aromatic hydrocarbon - a ring of six carbons with alternating double bonds, so it is not an alkane, alkene or alkyne.")]
        return Result("chem_hydrocarbon", "benzene: C6H6, aromatic hydrocarbon",
                      "বেনজিন: C6H6, অ্যারোমেটিক হাইড্রোকার্বন", steps, hint_bn, hint_en,
                      "C6H6", {"subject": CHEM})
    if series in ("alcohol", "aldehyde", "acid"):
        func = {"alcohol": ("-OH (hydroxyl)", "CnH2n+1OH"), "aldehyde": ("-CHO (aldehyde)", "CnH2nO"),
                "acid": ("-COOH (carboxylic acid)", "CnH2nO2")}[series]
        name = _PREFIX[n] + {"alcohol": "anol", "aldehyde": "anal", "acid": "anoic acid"}[series]
        if series == "alcohol":
            f = f"C{n if n > 1 else ''}H{2 * n + 1}OH"
            struct = "CH3OH" if n == 1 else "-".join(["CH3"] + ["CH2"] * (n - 2) + ["CH2OH"]) if n > 2 else "CH3-CH2OH"
        elif series == "aldehyde":
            f = f"C{n if n > 1 else ''}H{2 * n}O"
            struct = "H-CHO" if n == 1 else "CH3-CHO" if n == 2 else f"C{n} chain ending in -CHO"
        else:
            f = f"C{n if n > 1 else ''}H{2 * n}O2"
            struct = "H-COOH" if n == 1 else "CH3-COOH" if n == 2 else f"C{n} chain ending in -COOH"
        steps = [Step(bn(f"{name}: {n}টি কার্বন, কার্যকরী মূলক {func[0]}, সাধারণ সংকেত {func[1]}।"),
                      f"{name}: {n} carbon(s), functional group {func[0]}, general formula {func[1]}."),
                 Step(bn(f"আণবিক সংকেত {f}, গঠন {struct}।"), f"Molecular formula {f}, structure {struct}.")]
        return Result("chem_hydrocarbon", f"{name}: {f} ({struct})", bn(f"{name}: {f} ({struct})"),
                      steps, hint_bn, hint_en, f, {"subject": CHEM})
    if series == "other":
        f = p.get("formula", "")
        comp = parse_formula(f)
        du = (2 * comp["C"] + 2 - comp["H"]) // 2
        if f == "C6H6":
            return _solve_hydrocarbon({"mode": "name", "n": 6, "series": "benzene"})
        return _decline("chem_hydrocarbon", hint_bn, hint_en,
                        f"{f} অ্যালকেন (CnH2n+2), অ্যালকিন (CnH2n) বা অ্যালকাইন (CnH2n-2) কোনোটির সাধারণ সংকেতেই পড়ে না (অসম্পৃক্ততার মাত্রা {du}) — বলয়/অ্যারোমেটিক গঠন হতে পারে, শুধু সংকেত দেখে নিশ্চিত বলা যায় না।",
                        f"{f} fits none of alkane (CnH2n+2), alkene (CnH2n) or alkyne (CnH2n-2); its degree of unsaturation is {du}, so it may contain a ring/aromatic system - the formula alone does not prove the structure.")
    f = _hc_formula(n, series)
    name = _hc_name(n, series)
    suffix, bn_name, general, _ = _SERIES[series]
    sat_bn, sat_en = ("সম্পৃক্ত (শুধু একক বন্ধন)", "saturated (single bonds only)") if series == "alkane" \
        else ("অসম্পৃক্ত (দ্বিবন্ধন আছে)", "unsaturated (has a C=C double bond)") if series == "alkene" \
        else ("অসম্পৃক্ত (ত্রিবন্ধন আছে)", "unsaturated (has a C≡C triple bond)")
    steps = [Step(bn(f"কার্বন সংখ্যা n = {n}; {bn_name} শ্রেণির সাধারণ সংকেত {general}, তাই H = {2 * n + 2 if series == 'alkane' else 2 * n if series == 'alkene' else 2 * n - 2}।"),
                  f"Carbons n = {n}; the {series} general formula is {general}, so H = {2 * n + 2 if series == 'alkane' else 2 * n if series == 'alkene' else 2 * n - 2}."),
             Step(bn(f"সংকেত {f}, নাম {name} ({_PREFIX_BN[n]}{'েন' if series == 'alkane' else 'িন' if series == 'alkene' else 'াইন'}), {sat_bn}।"),
                  f"Formula {f}, name {name}, {sat_en}."),
             Step(bn(f"সরল শৃঙ্খল গঠন: {_condensed(n, series)}"),
                  f"Straight-chain structure: {_condensed(n, series)}")]
    if series == "alkene" and n >= 4:
        steps.append(Step(bn(f"সতর্কতা: শুধু {f} দেখে দ্বিবন্ধনের অবস্থান জানা যায় না — 1-{name}, 2-{name} ইত্যাদি হতে পারে; উপরে 1-{name} এর গঠন দেওয়া।"),
                          f"Note: {f} alone does not fix the double-bond position - it could be 1-{name}, 2-{name}, etc.; the structure above is 1-{name}."))
    if series == "alkene":
        steps.append(Step("মনে রেখো: একই সংকেতের বলয়-যৌগ (সাইক্লোঅ্যালকেন)ও সম্ভব — শুধু আণবিক সংকেত দেখে দ্বিবন্ধন আছে কিনা নিশ্চিত হওয়া যায় না।",
                          "Note: a ring compound (cycloalkane) can share this formula - the molecular formula alone does not prove a double bond."))
    ans = f"{f}: {name} ({series}, {sat_en}); structure {_condensed(n, series)}"
    if p.get("isomers"):
        iso_steps, iso_ans = _isomer_steps(n, series)
        steps += iso_steps
        ans += iso_ans
    return Result("chem_hydrocarbon", ans, bn(ans), steps, hint_bn, hint_en, f, {"subject": CHEM})


register(Solver("chem_hydrocarbon", 11, "হাইড্রোকার্বন: নাম, সংকেত, গঠন ও সমাবয়ব",
                "Hydrocarbons: name, formula, structure and isomers",
                {"n": "carbon count", "series": "alkane|alkene|alkyne"},
                _rec_hydrocarbon, _solve_hydrocarbon,
                ["C4H10 কোন ধরনের হাইড্রোকার্বন? এর সমাবয়ব কয়টি?",
                 "Write the formula and structure of butane",
                 "অ্যালকিনের সাধারণ সংকেত কী?"], CHEM))


# ================================================================ 3. combustion mass
def _fuel_formula(t, text):
    """Fuel formula from a formula token or a fuel name (methane/propane/ethanol...)."""
    for f in formulas_in(text):
        try:
            comp = parse_formula(f)
        except ValueError:
            continue
        if "C" in comp and "H" in comp and set(comp) <= {"C", "H", "O"}:
            return f
        if f in ("C", "CO", "H2", "S"):
            return f
    # "X is an alkane with 1 carbon atom" / "X একটি অ্যালকেন যার 1টি কার্বন"
    m = re.search(r"(অ্যালকেন|অ্যালকিন|অ্যালকাইন|alkane|alkene|alkyne)\D{0,30}?(\d+)\s*(?:টি|টা)?\s*(?:কার্বন|carbon)", t, re.I)
    if m:
        ser = {"অ্যালকেন": "alkane", "alkane": "alkane", "অ্যালকিন": "alkene", "alkene": "alkene",
               "অ্যালকাইন": "alkyne", "alkyne": "alkyne"}[m.group(1).lower()]
        n = int(m.group(2))
        if ser in _SERIES and 1 <= n <= 10 and (ser == "alkane" or n >= 2):
            return _hc_formula(n, ser)
    parsed = _parse_hc_name(t)
    if parsed and parsed[1] in _SERIES:
        return _hc_formula(parsed[0], parsed[1])
    if parsed and parsed[1] == "alcohol":
        return f"C{parsed[0] if parsed[0] > 1 else ''}H{2 * parsed[0] + 1}OH"
    for name, f in (("glucose", "C6H12O6"), ("গ্লুকোজ", "C6H12O6"), ("কয়লা", "C"), ("coal", "C"),
                    ("carbon", "C"), ("কার্বন", "C"), ("sulfur", "S"), ("সালফার", "S")):
        if name in t.lower():
            return f
    return None


def _rec_combustion(text):
    t = _t(text)
    if not has(text, "দহন", "combustion", "পোড়া", "burn", "dohon", "porale", "জ্বালানি পুড়"):
        return None
    if parse_equation(text):  # equation given: chem_stoichiometry owns it
        return None
    masses = _masses(t)
    if not masses:
        return None
    fuel = _fuel_formula(t, text)
    if not fuel:
        return None
    # which species carries the given mass? mass immediately before/after a formula
    given_species, given_mass = fuel, masses[0][0]

    def _species_in(window):
        for sp in ("CO2", "H2O", "O2"):
            if re.search(rf"(?<![A-Za-z]){sp}(?![a-z0-9])", window) or \
                    (sp == "CO2" and has(window, "কার্বন ডাইঅক্সাইড", "carbon dioxide")) or \
                    (sp == "H2O" and has(window, "পানি", "water")) or \
                    (sp == "O2" and has(window, "অক্সিজেন", "oxygen")):
                return sp
        return None

    _fuel_word = re.compile(r"(?i)(?:meth|eth|prop|but|pent|hex|hept|oct)(?:ane|ene|yne|anol)|alcohol|glucose|coal|"
                            r"মিথেন|ইথেন|প্রোপেন|বিউটেন|পেন্টেন|হেক্সেন|ইথানল|গ্লুকোজ|কয়লা|অ্যালকেন|alkane")
    for val, start, end in masses:
        after = t[end:end + 18]
        sp = _species_in(after)
        if sp is None and (fuel in after or _fuel_word.search(after)):
            continue  # the mass belongs to the fuel ("22 g of propane")
        sp = sp or _species_in(t[max(0, start - 18):start])
        if sp:
            given_species, given_mass = sp, val
    want = []
    if re.search(r"(?<![A-Za-z0-9])CO2(?![0-9])", t) or has(text, "কার্বন ডাইঅক্সাইড", "carbon dioxide"):
        want.append("CO2")
    if re.search(r"(?<![A-Za-z0-9])H2O(?![0-9])", t) or has(text, "পানি", "water", "জলীয় বাষ্প"):
        want.append("H2O")
    if re.search(r"(?<![A-Za-z0-9])O2(?![0-9])", t) or has(text, "অক্সিজেন", "oxygen"):
        want.append("O2")
    want = [w for w in want if w != given_species]
    if given_species != fuel and fuel not in want:
        want = [fuel] + want
    hk = re.search(r"(\d+(?:\.\d+)?)\s*kJ", t)
    heat_kj = float(hk.group(1)) if hk and has(text, "তাপ নির্গত", "কত তাপ", "heat released", "heat is released",
                                               "heat evolved", "how much heat", "heat produced") else None
    return {"fuel": fuel, "given": given_species, "mass": given_mass, "want": want, "heat_kj": heat_kj,
            "ask_mol": has(text, "কত মোল", "how many mol", "how many moles", "number of moles", "moles of"),
            "volume": has(text, "আয়তন", "volume", "লিটার", "litre", "liter"),
            "incomplete": has(text, "অসম্পূর্ণ দহন", "incomplete combustion", "অক্সিজেনের অভাব",
                              "limited oxygen", "কম অক্সিজেন")}


def _combustion_products(fuel):
    comp = parse_formula(fuel)
    if fuel == "S":
        return ["SO2"]
    if fuel in ("C", "CO"):
        return ["CO2"]
    if fuel == "H2":
        return ["H2O"]
    prods = []
    if "C" in comp:
        prods.append("CO2")
    if "H" in comp:
        prods.append("H2O")
    return prods


def _solve_combustion(p):
    fuel = p["fuel"]
    hint_bn = "আগে দহনের সমতাকৃত সমীকরণ নিজে লেখো: C → CO2, H → H2O, তারপর O সমতা করো।"
    hint_en = "Write the balanced combustion equation yourself first: C -> CO2, H -> H2O, then balance O."
    if p.get("incomplete"):
        return _decline("chem_combustion_mass", hint_bn, hint_en,
                        "অসম্পূর্ণ দহনে CO, কালি (C) ও CO2 এর অনুপাত অক্সিজেনের পরিমাণের উপর নির্ভর করে — নির্দিষ্ট ভর হিসাব করা যায় না। সম্পূর্ণ দহন ধরে হিসাব চাইলে বলো।",
                        "In incomplete combustion the CO / soot / CO2 split depends on how much oxygen there is, so no exact mass can be calculated. Ask again assuming complete combustion if that is what you want.")
    L = [fuel, "O2"] if fuel != "H2" else ["H2", "O2"]
    R = _combustion_products(fuel)
    c = balance(L, R)
    coef = dict(zip(L + R, c))
    eq = eq_str(L, R, c)
    given, mass = p["given"], p["mass"]
    n_given = mass / molar_mass(given)
    steps = [Step(bn(f"সম্পূর্ণ দহনের সমতাকৃত সমীকরণ (ধরে নিচ্ছি পর্যাপ্ত অক্সিজেন আছে): {eq}"),
                  f"Balanced complete-combustion equation (assuming plenty of oxygen): {eq}"),
             Step(bn(f"{given} এর মোল = {fmt(mass)} ÷ {molar_mass(given):g} = {fmt(n_given)} মোল"),
                  f"Moles of {given} = {fmt(mass)} ÷ {molar_mass(given):g} = {fmt(n_given)} mol")]
    if p.get("heat_kj") is not None and given == fuel:
        q = n_given * p["heat_kj"]
        steps.append(Step(bn(f"প্রতি মোল {fuel} পুড়লে {fmt(p['heat_kj'])} kJ তাপ নির্গত হয়; তাই তাপ = {fmt(n_given)} × {fmt(p['heat_kj'])} = {fmt(q)} kJ"),
                          f"Each mole of {fuel} burnt releases {fmt(p['heat_kj'])} kJ; heat = {fmt(n_given)} × {fmt(p['heat_kj'])} = {fmt(q)} kJ"))
        a = f"{fmt(q)} kJ of heat released"
        return Result("chem_combustion_mass", a, bn(f"{fmt(q)} kJ তাপ নির্গত হবে"), steps,
                      hint_bn, hint_en, q, {"subject": CHEM, "equation": eq})
    want = p["want"] or [w for w in R + ["O2"] if w != given]
    answers = []
    for w in want:
        if w not in coef:
            continue
        n_w = n_given * coef[w] / coef[given]
        steps.append(Step(bn(f"সমীকরণ থেকে {coef[given]} মোল {given} ≡ {coef[w]} মোল {w}; তাই {w} = {fmt(n_given)} × {coef[w]}/{coef[given]} = {fmt(n_w)} মোল"),
                          f"From the equation {coef[given]} mol {given} ≡ {coef[w]} mol {w}; so {w} = {fmt(n_given)} × {coef[w]}/{coef[given]} = {fmt(n_w)} mol"))
        if p.get("volume") and w == "O2":
            v = n_w * 22.4
            steps.append(Step(bn(f"প্রমাণ অবস্থায় O2 এর আয়তন = {fmt(n_w)} × 22.4 = {fmt(v)} লিটার"),
                              f"Volume of O2 at STP = {fmt(n_w)} × 22.4 = {fmt(v)} L"))
            answers.append(f"O2: {fmt(v)} L at STP")
        elif p.get("ask_mol"):
            answers.append(f"{w}: {fmt(n_w)} mol")
        else:
            m_w = n_w * molar_mass(w)
            steps.append(Step(bn(f"{w} এর ভর = {fmt(n_w)} × {molar_mass(w):g} = {fmt(m_w)} গ্রাম"),
                              f"Mass of {w} = {fmt(n_w)} × {molar_mass(w):g} = {fmt(m_w)} g"))
            answers.append(f"{w}: {fmt(m_w)} g")
    a = "; ".join(answers)
    return Result("chem_combustion_mass", a, bn(a.replace(" g", " গ্রাম")), steps,
                  hint_bn, hint_en, answers, {"subject": CHEM, "equation": eq})


register(Solver("chem_combustion_mass", 6, "দহনের ভর হিসাব (সমীকরণ দেওয়া নেই)",
                "Combustion mass calculations (no equation given)",
                {"fuel": "fuel formula", "given": "species with given mass", "mass": "grams",
                 "want": "list of CO2/H2O/O2/fuel"},
                _rec_combustion, _solve_combustion,
                ["16 g CH4 সম্পূর্ণ দহনে কত গ্রাম CO2 উৎপন্ন হবে?",
                 "How much oxygen is needed to burn 44 g of propane completely?"], CHEM))


# ================================================================ 4. alloy / ore / fertilizer mass chains
_ALLOYS = {
    "brass": ("পিতল", [("Cu", 60), ("Zn", 40)]), "পিতল": ("পিতল", [("Cu", 60), ("Zn", 40)]),
    "bronze": ("কাঁসা", [("Cu", 90), ("Sn", 10)]), "কাঁসা": ("কাঁসা", [("Cu", 90), ("Sn", 10)]),
    "stainless steel": ("স্টেইনলেস স্টিল", [("Fe", 74), ("Cr", 18), ("Ni", 8)]),
    "স্টেইনলেস": ("স্টেইনলেস স্টিল", [("Fe", 74), ("Cr", 18), ("Ni", 8)]),
    "steel": ("ইস্পাত", [("Fe", 98), ("C", 2)]), "ইস্পাত": ("ইস্পাত", [("Fe", 98), ("C", 2)]),
    "solder": ("ঝালাই ধাতু", [("Pb", 50), ("Sn", 50)]),
    "duralumin": ("ডুরালুমিন", [("Al", 95), ("Cu", 4), ("Mg", 1)]),
}
_FERTILIZERS = {
    "urea": ("ইউরিয়া", "CO(NH2)2", "N"), "ইউরিয়া": ("ইউরিয়া", "CO(NH2)2", "N"),
    "ammonium sulfate": ("অ্যামোনিয়াম সালফেট", "(NH4)2SO4", "N"),
    "ammonium sulphate": ("অ্যামোনিয়াম সালফেট", "(NH4)2SO4", "N"),
    "অ্যামোনিয়াম সালফেট": ("অ্যামোনিয়াম সালফেট", "(NH4)2SO4", "N"),
    "ammonium nitrate": ("অ্যামোনিয়াম নাইট্রেট", "NH4NO3", "N"),
    "অ্যামোনিয়াম নাইট্রেট": ("অ্যামোনিয়াম নাইট্রেট", "NH4NO3", "N"),
    "dap": ("ডিএপি", "(NH4)2HPO4", "N"), "tsp": ("টিএসপি", "Ca(H2PO4)2", "P"),
    "mop": ("এমওপি (পটাশ)", "KCl", "K"), "potash": ("পটাশ", "KCl", "K"), "পটাশ": ("পটাশ", "KCl", "K"),
}
_ORES = {
    "hematite": ("হেমাটাইট", "Fe2O3"), "হেমাটাইট": ("হেমাটাইট", "Fe2O3"),
    "magnetite": ("ম্যাগনেটাইট", "Fe3O4"), "ম্যাগনেটাইট": ("ম্যাগনেটাইট", "Fe3O4"),
    "bauxite": ("বক্সাইট", "Al2O3"), "বক্সাইট": ("বক্সাইট", "Al2O3"),
    "zinc blende": ("জিংক ব্লেন্ড", "ZnS"), "galena": ("গ্যালেনা", "PbS"),
    "cuprite": ("কিউপ্রাইট", "Cu2O"), "siderite": ("সিডেরাইট", "FeCO3"),
    "limestone": ("চুনাপাথর", "CaCO3"), "চুনাপাথর": ("চুনাপাথর", "CaCO3"),
}
_REVERSE_CUES = ("লাগবে", "প্রয়োজন", "দরকার", "needed", "required", "require", "lagbe")


def _pct_near(t, cues):
    """Percentage closest to a cue word (purity, yield...), so that
    '90% pure, 80% yield' assigns each % to its own label."""
    low = t.lower()
    best, best_dist = None, 26
    for val, pos in _percents(t):
        for cue in cues:
            start = 0
            while True:
                i = low.find(cue, start)
                if i < 0:
                    break
                dist = abs(i - pos)
                if dist < best_dist:
                    best, best_dist = val, dist
                start = i + 1
    return best


def _rec_mass_chain(text):
    t = _t(text)
    if parse_equation(text) or has(text, "মোলারিটি", "molarity", "মোলার দ্রবণ", "titration", "টাইট্রেশন"):
        return None
    masses = _masses(t)
    pcts = _percents(t)
    reverse = has(text, *_REVERSE_CUES)
    purity = _pct_near(t, ("বিশুদ্ধ", "pure", "purity", "শুদ্ধতা", "bishuddho"))
    yld = _pct_near(t, ("yield", "উৎপাদন হার", "কার্যকারিতা", "নিষ্কাশন হার", "recovery"))
    # --- alloy
    alloy_name = next((k for k in sorted(_ALLOYS, key=len, reverse=True) if k in t.lower()), None)
    if (alloy_name or has(text, "সংকর ধাতু", "alloy", "সংকর")) and masses:
        comp_pairs = []
        for val, pos in pcts:
            window = t[pos:pos + 22]
            m = re.search(r"%?\s*(?:of\s*)?([A-Z][a-z]?)(?![a-z0-9])", window)
            el = m.group(1) if m and m.group(1) in ELEMENTS else None
            if el is None:
                el = _element_asked(window, {e: 1 for e in ELEMENTS if e in
                                             ("Cu", "Zn", "Sn", "Fe", "Cr", "Ni", "Pb", "Al", "Mg", "C")})
            if el and purity != val and yld != val:
                comp_pairs.append((el, val))
        return {"mode": "alloy", "alloy": alloy_name, "total": masses[0][0],
                "pairs": comp_pairs}
    # --- fertilizer
    fert = next((k for k in sorted(_FERTILIZERS, key=len, reverse=True)
                 if re.search(rf"(?<![a-z]){re.escape(k)}(?![a-z])", t.lower()) or k in t), None)
    if fert or has(text, "সার", "fertilizer", "fertiliser"):
        if fert:
            bn_name, formula, nutrient = _FERTILIZERS[fert]
            fert_en = {"CO(NH2)2": "urea", "(NH4)2SO4": "ammonium sulfate", "NH4NO3": "ammonium nitrate",
                       "(NH4)2HPO4": "DAP", "Ca(H2PO4)2": "TSP", "KCl": "MOP (potash)"}[formula]
            el = _element_asked(t, parse_formula(formula)) or nutrient
            if not masses:
                if has(text, "শতকরা", "percent", "%", "শতাংশ"):
                    return {"mode": "percent_only", "label_bn": bn_name, "label_en": fert_en,
                            "formula": formula, "element": el}
                return None
            return {"mode": "compound", "label_bn": bn_name, "label_en": fert_en,
                    "formula": formula, "element": el, "mass": masses[0][0],
                    "reverse": reverse, "purity": purity, "yield": yld,
                    "kg": has(text, "কত kg", "কত কেজি", "how many kg", "in kg", "কত কিলোগ্রাম")}
    # --- ore
    ore = next((k for k in sorted(_ORES, key=len, reverse=True) if k in t.lower() or k in t), None)
    ore_cue = has(text, "আকরিক", "ore", "খনিজ", "নিষ্কাশন", "extract", "akrik")
    if (ore or ore_cue) and masses:
        formula = _ORES[ore][1] if ore else None
        label_bn = _ORES[ore][0] if ore else "আকরিক"
        if not formula:
            for f in formulas_in(text):
                if len(parse_formula(f)) >= 2:
                    formula = f
                    break
        if formula:
            comp = parse_formula(formula)
            el = _element_asked(t, comp)
            if el is None or el == "O":
                metals = [e for e in comp if e in METALS]
                el = metals[0] if metals else None
            if el:
                return {"mode": "compound", "label_bn": label_bn, "label_en": ore or "ore",
                        "formula": formula, "element": el, "mass": masses[0][0],
                        "reverse": reverse, "purity": purity, "yield": yld}
    # --- generic: mass of compound -> mass of element in it
    if masses and has(text, "কত গ্রাম", "কতটা", "how many grams", "how much", "কত কেজি", "koto gram"):
        for f in formulas_in(text):
            comp = parse_formula(f)
            if len(comp) < 2:
                continue
            el = _element_asked(t, comp)
            if el and has(text, "আছে", "পাওয়া", "contains", "contain", "থাকে", "লাগবে", "পেতে",
                          "obtained", "obtain", "extracted", "produced", "can be got"):
                return {"mode": "compound", "label_bn": f, "label_en": f, "formula": f,
                        "element": el, "mass": masses[0][0], "reverse": reverse,
                        "purity": purity, "yield": yld}
    # --- solution percentage mass: 300 g solution, 15% salt -> salt mass
    if masses and pcts and has(text, "দ্রবণ", "solution", "লবণ", "salt"):
        return {"mode": "solution_pct", "total": masses[0][0], "pct": pcts[0][0]}
    return None


def _solve_mass_chain(p):
    hint_bn = "ধাপে ধাপে যাও: মোট ভর → বিশুদ্ধ অংশ → মৌলের শতকরা অংশ → প্রয়োজনে উৎপাদন হার।"
    hint_en = "Chain it: total mass -> pure part -> element's percentage share -> yield if given."
    if p["mode"] == "solution_pct":
        v = p["total"] * p["pct"] / 100
        steps = [Step(bn(f"দ্রবীভূত পদার্থের ভর = {fmt(p['total'])} × {fmt(p['pct'])}/100 = {fmt(v)} গ্রাম"),
                      f"Mass of solute = {fmt(p['total'])} × {fmt(p['pct'])}/100 = {fmt(v)} g")]
        return Result("chem_mass_chain", f"{fmt(v)} g", bn(f"{fmt(v)} গ্রাম"), steps,
                      hint_bn, hint_en, v, {"subject": CHEM})
    if p["mode"] == "alloy":
        total, pairs = p["total"], p["pairs"]
        steps, answers = [], []
        typical = False
        if not pairs and p.get("alloy"):
            bn_name, pairs = _ALLOYS[p["alloy"]]
            typical = True
            steps.append(Step(bn(f"{bn_name} এর সাধারণ (পাঠ্যবই) সংযুতি ধরা হলো: " +
                                 ", ".join(f"{e} {fmt(v)}%" for e, v in pairs) +
                                 " — আসল সংযুতি তৈরি অনুযায়ী কিছুটা বদলাতে পারে।"),
                              f"Using the usual textbook composition of {p['alloy']}: " +
                              ", ".join(f"{e} {fmt(v)}%" for e, v in pairs) +
                              " - real composition varies a little by manufacture."))
        if not pairs:
            return _decline("chem_mass_chain", hint_bn, hint_en,
                            "সংকর ধাতুটির শতকরা সংযুতি জানা নেই — কোন ধাতু কত শতাংশ তা বললে হিসাব করা যাবে।",
                            "I don't know this alloy's percentage composition - tell me the % of each metal and I can calculate it.")
        given_total_pct = sum(v for _, v in pairs)
        for el, pct in pairs:
            v = total * pct / 100
            steps.append(Step(bn(f"{el} এর ভর = {fmt(total)} × {fmt(pct)}/100 = {fmt(v)} গ্রাম"),
                              f"Mass of {el} = {fmt(total)} × {fmt(pct)}/100 = {fmt(v)} g"))
            answers.append(f"{el}: {fmt(v)} g")
        if given_total_pct < 99.9:
            rest = total * (100 - given_total_pct) / 100
            steps.append(Step(bn(f"বাকি উপাদানের ভর = {fmt(total)} − {fmt(total * given_total_pct / 100)} = {fmt(rest)} গ্রাম"),
                              f"Mass of the rest = {fmt(total)} - {fmt(total * given_total_pct / 100)} = {fmt(rest)} g"))
            answers.append(f"rest: {fmt(rest)} g")
        a = "; ".join(answers) + (" (typical composition)" if typical else "")
        return Result("chem_mass_chain", a, bn(a.replace(" g", " গ্রাম")), steps,
                      hint_bn, hint_en, answers, {"subject": CHEM})
    # compound modes (ore / fertilizer / generic / percent only)
    f, el = p["formula"], p["element"]
    comp = parse_formula(f)
    M = molar_mass(f)
    el_mass = ELEMENTS[el][1] * comp[el]
    frac = el_mass / M
    steps = [Step(bn(f"{f} এর আণবিক ভর = {M:g}; প্রতি সংকেতে {el} এর ভর = {ELEMENTS[el][1]:g} × {comp[el]} = {el_mass:g}"),
                  f"Molar mass of {f} = {M:g}; mass of {el} per formula = {ELEMENTS[el][1]:g} × {comp[el]} = {el_mass:g}"),
             Step(bn(f"{el} এর শতকরা পরিমাণ = {el_mass:g} ÷ {M:g} × 100 = {fmt(frac * 100)}%"),
                  f"Percentage of {el} = {el_mass:g} ÷ {M:g} × 100 = {fmt(frac * 100)}%")]
    if p["mode"] == "percent_only":
        a = f"{el} in {p['label_en']} ({f}): {fmt(frac * 100)}%"
        return Result("chem_mass_chain", a, bn(a), steps, hint_bn, hint_en,
                      frac * 100, {"subject": CHEM})
    purity = (p.get("purity") or 100) / 100
    yld = (p.get("yield") or 100) / 100
    if p.get("purity"):
        steps.append(Step(bn(f"বিশুদ্ধতা {fmt(p['purity'])}% — শুধু এই অংশটাই কাজে লাগে।"),
                          f"Purity is {fmt(p['purity'])}% - only that part counts."))
    if p.get("yield"):
        steps.append(Step(bn(f"উৎপাদন/নিষ্কাশন হার {fmt(p['yield'])}% — তাত্ত্বিক পরিমাণের এই অংশ পাওয়া যায়।"),
                          f"Yield is {fmt(p['yield'])}% - that share of the theoretical amount is obtained."))
    if p.get("reverse"):
        need = p["mass"] / (frac * purity * yld)
        steps.append(Step(bn(f"প্রয়োজনীয় {p['label_bn']} = {fmt(p['mass'])} ÷ ({fmt(frac)} × {fmt(purity)} × {fmt(yld)}) = {fmt(need)} গ্রাম"),
                          f"{p['label_en']} needed = {fmt(p['mass'])} ÷ ({fmt(frac)} × {fmt(purity)} × {fmt(yld)}) = {fmt(need)} g"))
        a = f"{p['label_en']} ({f}) needed: {fmt(need)} g"
        return Result("chem_mass_chain", a, bn(a.replace(" g", " গ্রাম")), steps,
                      hint_bn, hint_en, need, {"subject": CHEM})
    v = p["mass"] * purity * frac * yld
    if p.get("kg"):
        mk, vk = p["mass"] / 1000, v / 1000
        steps.append(Step(bn(f"{el} এর ভর = {fmt(mk)} × {fmt(purity)} × {fmt(frac)} × {fmt(yld)} = {fmt(vk)} কেজি"),
                          f"Mass of {el} = {fmt(mk)} × {fmt(purity)} × {fmt(frac)} × {fmt(yld)} = {fmt(vk)} kg"))
        a = f"{el}: {fmt(vk)} kg"
        return Result("chem_mass_chain", a, bn(a.replace(" kg", " কেজি")), steps,
                      hint_bn, hint_en, vk, {"subject": CHEM})
    steps.append(Step(bn(f"{el} এর ভর = {fmt(p['mass'])} × {fmt(purity)} × {fmt(frac)} × {fmt(yld)} = {fmt(v)} গ্রাম"),
                      f"Mass of {el} = {fmt(p['mass'])} × {fmt(purity)} × {fmt(frac)} × {fmt(yld)} = {fmt(v)} g"))
    a = f"{el}: {fmt(v)} g"
    return Result("chem_mass_chain", a, bn(a.replace(" g", " গ্রাম")), steps,
                  hint_bn, hint_en, v, {"subject": CHEM})


register(Solver("chem_mass_chain", 10, "সংকর ধাতু / আকরিক / সারের ভর হিসাব",
                "Alloy, ore and fertilizer mass chains",
                {"mode": "alloy|compound|solution_pct", "formula": "compound", "element": "element asked",
                 "mass": "grams", "purity": "optional %", "yield": "optional %"},
                _rec_mass_chain, _solve_mass_chain,
                ["200 g পিতলে 60% Cu থাকলে কত গ্রাম Cu আছে?",
                 "500 g Fe2O3 আকরিক থেকে কত গ্রাম Fe পাওয়া যাবে?",
                 "জমিতে 46 g নাইট্রোজেন দিতে কত গ্রাম ইউরিয়া লাগবে?"], CHEM))


# ================================================================ 5. ionic vs covalent
_COVALENT_EXCEPTIONS = {"AlCl3", "AlBr3", "BeCl2", "AlI3"}
_POLY_ANIONS = {"SO4", "CO3", "NO3", "PO4", "OH", "HCO3", "SO3", "CH3COO", "CrO4"}


def _rec_bond_type(text):
    t = _t(text)
    if has(text, "dot-cross", "dot cross", "dot and cross", "ডট-ক্রস", "ডট ক্রস", "lewis", "লুইস",
           "বন্ধন গঠন", "formation of", "diagram", "চিত্র",
           "hybrid", "সংকরায়ণ", "shape", "আকৃতি", "bond angle", "বন্ধন কোণ", "bond energ", "বন্ধন শক্তি",
           "ΔH", "কোন ধরনের সমযোজী", "single, double", "double or triple", "একক, দ্বি", "দ্বিবন্ধন", "ত্রিবন্ধন",
           "triple bond", "double bond"):
        return None
    if not has(text, "বন্ধন", "bond", "ionic", "covalent", "আয়নিক", "সমযোজী", "bondhon",
               "আয়নীয়", "সহযোজী"):
        return None
    if has(text, "গ্রাফাইট", "graphite", "হীরা", "diamond"):
        return {"formula": "C(graphite/diamond)"}
    fs = formulas_in(text)
    if fs:
        return {"formula": fs[0]}
    parsed = _parse_hc_name(t)
    if parsed and parsed[1] in _SERIES:
        return {"formula": _hc_formula(parsed[0], parsed[1])}
    m = re.search(r"(?<![A-Za-z])([A-Z][a-z]?)(?![a-z0-9])", t)
    if m and m.group(1) in ELEMENTS:
        return {"formula": m.group(1)}
    for name, sym in sorted(NAMES.items(), key=lambda x: -len(x[0])):
        if name in t.lower():
            return {"formula": sym}
    return None


def _solve_bond_type(p):
    f = p["formula"]
    hint_bn = "ধাতু + অধাতু হলে সাধারণত ইলেকট্রন স্থানান্তর (আয়নিক); অধাতু + অধাতু হলে ইলেকট্রন ভাগাভাগি (সমযোজী)।"
    hint_en = "Metal + non-metal usually means electron transfer (ionic); non-metal + non-metal means sharing (covalent)."
    if f.startswith("C("):
        steps = [Step("গ্রাফাইট/হীরায় কার্বন পরমাণুগুলো সমযোজী বন্ধনে যুক্ত — প্রতিটি কার্বন ইলেকট্রন ভাগ করে অষ্টক পূর্ণ করে; এটি একটি বিশাল সমযোজী জালক (giant covalent structure)।",
                      "In graphite/diamond the carbon atoms are joined by covalent bonds - each carbon shares electrons to complete its octet; it is a giant covalent structure.")]
        return Result("chem_bond_type", "Covalent (giant covalent structure)",
                      "সমযোজী বন্ধন (বিশাল সমযোজী জালক)", steps, hint_bn, hint_en,
                      "covalent", {"subject": CHEM})
    comp = parse_formula(f)
    els = list(comp)
    # pure element
    if len(els) == 1:
        el = els[0]
        if el in METALS:
            steps = [Step(bn(f"{el} একটি ধাতু — ধাতব আয়নগুলো ইলেকট্রন-সমুদ্রে থাকে, তাই বন্ধন ধাতব বন্ধন।"),
                          f"{el} is a metal - positive ions sit in a sea of delocalised electrons, so the bonding is metallic.")]
            return Result("chem_bond_type", f"Metallic bond in {el}", bn(f"{el} এ ধাতব বন্ধন"),
                          steps, hint_bn, hint_en, "metallic", {"subject": CHEM})
        steps = [Step(bn(f"{f} এ একই অধাতুর পরমাণু ইলেকট্রন ভাগ করে — সমযোজী বন্ধন, তড়িৎ ঋণাত্মকতার পার্থক্য শূন্য বলে অপোলার।"),
                      f"In {f} atoms of the same non-metal share electrons - a covalent bond, non-polar because the electronegativity difference is zero.")]
        return Result("chem_bond_type", f"Covalent (non-polar) bond in {f}",
                      bn(f"{f} এ সমযোজী (অপোলার) বন্ধন"), steps, hint_bn, hint_en,
                      "covalent", {"subject": CHEM})
    sp = split_salt(f)
    metals = [e for e in els if e in METALS]
    nonmetals = [e for e in els if e in NONMETALS]
    # electronegativity difference for a binary compound
    en_note_en = en_note_bn = ""
    if len(els) == 2 and all(e in EN for e in els):
        d = abs(EN[els[0]] - EN[els[1]])
        en_note_en = f" Electronegativity: {els[0]} {EN[els[0]]:.2f}, {els[1]} {EN[els[1]]:.2f}, difference {d:.2f}."
        en_note_bn = f" তড়িৎ ঋণাত্মকতা: {els[0]} {EN[els[0]]:.2f}, {els[1]} {EN[els[1]]:.2f}, পার্থক্য {d:.2f}।"
    if f in _COVALENT_EXCEPTIONS:
        steps = [Step(bn(f"{f} ধাতু+অধাতু হলেও ব্যতিক্রম: ছোট, উচ্চ আধানঘনত্বের ক্যাটায়ন অ্যানায়নের ইলেকট্রন মেঘকে টেনে বিকৃত করে, তাই বন্ধন প্রধানত সমযোজী (SSC পর্যায়ে ব্যতিক্রম হিসেবে মনে রাখো)।{en_note_bn}"),
                      f"{f} is an exception: although metal + non-metal, the small highly-charged cation polarises the anion's electron cloud, so the bonding is mainly covalent (learn it as an SSC-level exception).{en_note_en}")]
        return Result("chem_bond_type", f"Mainly covalent bond in {f} (exception)",
                      bn(f"{f} এ প্রধানত সমযোজী বন্ধন (ব্যতিক্রম)"), steps, hint_bn, hint_en,
                      "covalent", {"subject": CHEM})
    if sp and (sp[0].rstrip("3") in METALS or sp[0] == "NH4"):
        cat, an = sp
        steps = [Step(bn(f"{f} = {cat}⁺ ধরনের ক্যাটায়ন ও {an}⁻ ধরনের অ্যানায়ন — ধাতু/অ্যামোনিয়াম ইলেকট্রন দিয়ে আয়ন গঠন করে, বিপরীত আধান পরস্পরকে আকর্ষণ করে: আয়নিক বন্ধন।{en_note_bn}"),
                      f"{f} consists of {cat} cations and {an} anions - electron transfer forms ions and opposite charges attract: ionic bonding.{en_note_en}")]
        if an in _POLY_ANIONS or cat == "NH4":
            inside = []
            if an in _POLY_ANIONS:
                inside.append(f"{an} আয়নের ভিতরে")
            if cat == "NH4":
                inside.append("NH4 আয়নের ভিতরে N-H")
            steps.append(Step(bn(f"সূক্ষ্ম কথা: আয়নগুলোর মধ্যে বন্ধন আয়নিক, কিন্তু {' ও '.join(inside)} পরমাণুগুলো সমযোজী বন্ধনে যুক্ত।"),
                              "Fine point: the bonding between the ions is ionic, but inside the polyatomic ion(s) the atoms are joined covalently."))
        return Result("chem_bond_type", f"Ionic bond in {f}", bn(f"{f} এ আয়নিক বন্ধন"),
                      steps, hint_bn, hint_en, "ionic", {"subject": CHEM})
    if metals and nonmetals:
        steps = [Step(bn(f"{f} এ ধাতু ({', '.join(metals)}) ও অধাতু ({', '.join(nonmetals)}) আছে — ইলেকট্রন স্থানান্তরে আয়ন গঠিত হয়: আয়নিক বন্ধন।{en_note_bn}"),
                      f"{f} contains a metal ({', '.join(metals)}) and a non-metal ({', '.join(nonmetals)}) - electron transfer forms ions: ionic bonding.{en_note_en}")]
        return Result("chem_bond_type", f"Ionic bond in {f}", bn(f"{f} এ আয়নিক বন্ধন"),
                      steps, hint_bn, hint_en, "ionic", {"subject": CHEM})
    if nonmetals and not metals:
        polar = ""
        if len(els) == 2 and all(e in EN for e in els):
            d = abs(EN[els[0]] - EN[els[1]])
            polar = "polar covalent" if d >= 0.5 else "non-polar (or only slightly polar) covalent"
            polar_bn = "পোলার সমযোজী" if d >= 0.5 else "অপোলার (বা সামান্য পোলার) সমযোজী"
        else:
            polar, polar_bn = "covalent", "সমযোজী"
        steps = [Step(bn(f"{f} এর সব মৌলই অধাতু ({', '.join(els)}) — কেউ ইলেকট্রন ছাড়তে চায় না, তাই ইলেকট্রন জোড় ভাগ করে অষ্টক পূর্ণ করে: {polar_bn} বন্ধন।{en_note_bn}"),
                      f"Every element in {f} is a non-metal ({', '.join(els)}) - neither gives up electrons, so they share pairs to complete their octets: {polar} bonding.{en_note_en}")]
        if f == "CO2":
            steps.append(Step("সূক্ষ্ম কথা: C=O বন্ধন দুটি পোলার হলেও অণুটি সরলরৈখিক ও প্রতিসম বলে সামগ্রিকভাবে অপোলার।",
                              "Fine point: each C=O bond is polar, but the molecule is linear and symmetrical, so overall it is non-polar."))
        return Result("chem_bond_type", f"{polar.capitalize()} bond in {f}",
                      bn(f"{f} এ {polar_bn} বন্ধন"), steps, hint_bn, hint_en,
                      "covalent", {"subject": CHEM})
    return _decline("chem_bond_type", hint_bn, hint_en,
                    f"{f} এর বন্ধনের ধরন আমার নিয়মে নিশ্চিত বলা যাচ্ছে না।",
                    f"I cannot classify the bonding in {f} for certain from my rules.")


register(Solver("chem_bond_type", 5, "আয়নিক বনাম সমযোজী বন্ধন নির্ণয়",
                "Ionic vs covalent bond classification",
                {"formula": "compound formula"},
                _rec_bond_type, _solve_bond_type,
                ["NaCl এ কোন ধরনের বন্ধন, কেন?", "Is the bond in HCl ionic or covalent? Why?"], CHEM))


# ================================================================ 6. salt from acid + base
_ACID_NAMES = {"hydrochloric acid": "HCl", "হাইড্রোক্লোরিক এসিড": "HCl", "sulfuric acid": "H2SO4",
               "sulphuric acid": "H2SO4", "সালফিউরিক এসিড": "H2SO4", "nitric acid": "HNO3",
               "নাইট্রিক এসিড": "HNO3", "carbonic acid": "H2CO3", "কার্বনিক এসিড": "H2CO3",
               "phosphoric acid": "H3PO4", "ফসফরিক এসিড": "H3PO4", "ethanoic acid": "CH3COOH",
               "acetic acid": "CH3COOH", "অ্যাসিটিক এসিড": "CH3COOH"}
_BASE_NAMES = {"sodium hydroxide": "NaOH", "সোডিয়াম হাইড্রক্সাইড": "NaOH",
               "potassium hydroxide": "KOH", "পটাশিয়াম হাইড্রক্সাইড": "KOH",
               "calcium hydroxide": "Ca(OH)2", "ক্যালসিয়াম হাইড্রক্সাইড": "Ca(OH)2",
               "magnesium hydroxide": "Mg(OH)2", "ammonium hydroxide": "NH4OH",
               "অ্যামোনিয়াম হাইড্রক্সাইড": "NH4OH", "limewater": "Ca(OH)2", "চুনের পানি": "Ca(OH)2",
               "ammonia": "NH3", "অ্যামোনিয়া": "NH3"}
_CAT_EN = {"Na": "sodium", "K": "potassium", "Ca": "calcium", "Mg": "magnesium", "Zn": "zinc",
           "Cu": "copper", "Fe": "iron(II)", "Fe3": "iron(III)", "Al": "aluminium", "Ag": "silver",
           "NH4": "ammonium", "Ba": "barium", "Pb": "lead", "Li": "lithium", "H": "hydrogen"}
_CAT_BN = {"Na": "সোডিয়াম", "K": "পটাশিয়াম", "Ca": "ক্যালসিয়াম", "Mg": "ম্যাগনেসিয়াম", "Zn": "জিংক",
           "Cu": "কপার", "Fe": "আয়রন(II)", "Fe3": "আয়রন(III)", "Al": "অ্যালুমিনিয়াম", "Ag": "সিলভার",
           "NH4": "অ্যামোনিয়াম", "Ba": "বেরিয়াম", "Pb": "লেড"}
_AN_EN = {"Cl": "chloride", "Br": "bromide", "I": "iodide", "F": "fluoride", "SO4": "sulfate",
          "NO3": "nitrate", "CO3": "carbonate", "PO4": "phosphate", "CH3COO": "ethanoate",
          "OH": "hydroxide", "O": "oxide", "S": "sulfide"}
_AN_BN = {"Cl": "ক্লোরাইড", "Br": "ব্রোমাইড", "SO4": "সালফেট", "NO3": "নাইট্রেট", "CO3": "কার্বনেট",
          "PO4": "ফসফেট", "OH": "হাইড্রক্সাইড", "O": "অক্সাইড"}
_AN_ACID = {v: k for k, v in {"HCl": "Cl", "HBr": "Br", "HI": "I", "HF": "F", "HNO3": "NO3",
                              "H2SO4": "SO4", "H2CO3": "CO3", "H3PO4": "PO4", "CH3COOH": "CH3COO"}.items()}


def _salt_name(cat, an):
    return (f"{_CAT_EN.get(cat, cat)} {_AN_EN.get(an, an)}",
            f"{_CAT_BN.get(cat, cat)} {_AN_BN.get(an, an)}")


def _rec_salt(text):
    t = _t(text)
    low = t.lower()
    # reverse: which acid + base made this salt?
    if has(text, "কোন এসিড", "কোন ক্ষার", "which acid", "which base", "কোন এসিড ও ক্ষার",
           "acid and base", "এসিড ও ক্ষার থেকে", "এসিড ও ক্ষারক থেকে"):
        for f in formulas_in(text):
            sp = split_salt(f)
            if sp and sp[1] in _AN_ACID:
                return {"mode": "reverse", "salt": f, "cat": sp[0], "an": sp[1]}
        # salt by name: sodium sulfate
        for cat, cname in _CAT_EN.items():
            for an, aname in _AN_EN.items():
                if f"{cname} {aname}" in low and an in _AN_ACID:
                    cat_key = "Fe3" if cname == "iron(III)" else "Fe" if cname == "iron(II)" else \
                        [k for k, v in _CAT_EN.items() if v == cname][0]
                    return {"mode": "reverse", "salt": salt_formula(cat_key, an),
                            "cat": cat_key, "an": an}
        return None
    if not has(text, "লবণ", "salt", "lobon"):
        return None
    acid = next((f for name, f in _ACID_NAMES.items() if name in low or name in t), None)
    base = next((f for name, f in _BASE_NAMES.items() if name in low or name in t), None)
    for f in formulas_in(text):
        if is_acid(f) and not acid:
            acid = f
        sp = split_salt(f)
        if sp and sp[1] in ("OH", "CO3", "HCO3", "O") and not base:
            base = f
        if f == "NH3" and not base:
            base = "NH3"
    if acid and base:
        return {"mode": "forward", "acid": acid, "base": base}
    return None


def _solve_salt(p):
    hint_bn = "লবণের ক্যাটায়ন আসে ক্ষার থেকে, অ্যানায়ন আসে এসিড থেকে — তারপর আধান আড়াআড়ি বদলে সংকেত লেখো।"
    hint_en = "The salt's cation comes from the base, its anion from the acid - then criss-cross the charges."
    if p["mode"] == "reverse":
        cat, an, salt = p["cat"], p["an"], p["salt"]
        acid = _AN_ACID[an]
        base = "NH3 (ammonia solution)" if cat == "NH4" else salt_formula(cat, "OH")
        name_en, name_bn = _salt_name(cat, an)
        steps = [Step(bn(f"{salt} ({name_bn}) এর ক্যাটায়ন {cat}, অ্যানায়ন {an}।"),
                      f"{salt} ({name_en}) has cation {cat} and anion {an}."),
                 Step(bn(f"{an} অ্যানায়ন আসে {acid} এসিড থেকে; {cat} ক্যাটায়ন আসে {base} ক্ষার থেকে।"),
                      f"The {an} anion comes from the acid {acid}; the {cat} cation comes from the base {base}.")]
        a = f"{salt} ({name_en}) = acid {acid} + base {base}"
        return Result("chem_salt_from_acid_base", a, bn(a), steps, hint_bn, hint_en,
                      salt, {"subject": CHEM})
    acid, base = p["acid"], p["base"]
    an = acid_anion(acid)
    if base == "NH3":
        cat, products = "NH4", [salt_formula("NH4", an)]
        L = [acid, "NH3"]
    else:
        sp = split_salt(base)
        if not sp:
            return _decline("chem_salt_from_acid_base", hint_bn, hint_en,
                            f"{base} কে ক্ষার/কার্বনেট হিসেবে চিনতে পারলাম না।",
                            f"I cannot recognise {base} as a base/carbonate in my rules.")
        cat = sp[0]
        salt = salt_formula(cat, an)
        if sp[1] in ("CO3", "HCO3"):
            products = [salt, "CO2", "H2O"]
        else:
            products = [salt, "H2O"]
        L = [acid, base]
    salt = salt_formula(cat, an)
    name_en, name_bn = _salt_name(cat, an)
    c = balance(L, products)
    eq = eq_str(L, products, c)
    steps = [Step(bn(f"ক্ষার {base} থেকে ক্যাটায়ন {cat} (আধান {CATIONS[cat]}+); এসিড {acid} থেকে অ্যানায়ন {an} (আধান {ANIONS[an]}-)।"),
                  f"Cation {cat} (charge {CATIONS[cat]}+) comes from the base {base}; anion {an} (charge {ANIONS[an]}-) comes from the acid {acid}."),
             Step(bn(f"আধান আড়াআড়ি বদলে লবণের সংকেত {salt} — নাম {name_bn}।"),
                  f"Criss-crossing the charges gives the salt {salt} - {name_en}."),
             Step(bn(f"সমতাকৃত সমীকরণ: {eq}"), f"Balanced equation: {eq}")]
    a = f"Salt: {name_en} ({salt}); {eq}"
    return Result("chem_salt_from_acid_base", a, bn(f"লবণ: {name_bn} ({salt}); {eq}"),
                  steps, hint_bn, hint_en, salt, {"subject": CHEM})


register(Solver("chem_salt_from_acid_base", 9, "এসিড ও ক্ষার থেকে লবণের নাম ও সংকেত",
                "Salt name and formula from acid + base",
                {"acid": "acid formula", "base": "base formula"},
                _rec_salt, _solve_salt,
                ["HCl + Ca(OH)2 বিক্রিয়ায় কোন লবণ তৈরি হবে?",
                 "What salt is formed when sulfuric acid reacts with potassium hydroxide?"], CHEM))


# ================================================================ 7. oxide character
_OXIDE_TABLE = {
    "Na2O": ("strongly basic", -3), "K2O": ("strongly basic", -3), "CaO": ("basic", -2.5),
    "BaO": ("basic", -2.5), "MgO": ("basic", -2), "CuO": ("basic", -1), "Fe2O3": ("basic", -1),
    "FeO": ("basic", -1.5), "Ag2O": ("basic", -1), "MnO": ("basic", -1.5),
    "Al2O3": ("amphoteric", 0), "ZnO": ("amphoteric", 0), "PbO": ("amphoteric", 0),
    "SnO": ("amphoteric", 0), "BeO": ("amphoteric", 0), "Cr2O3": ("amphoteric", 0),
    "CO": ("neutral", 0.5), "NO": ("neutral", 0.5), "N2O": ("neutral", 0.5), "H2O": ("neutral", 0.5),
    "SiO2": ("weakly acidic", 1), "B2O3": ("acidic", 1.5), "CO2": ("acidic", 1.5),
    "SO2": ("acidic", 2), "NO2": ("acidic", 2), "P2O5": ("acidic", 2.5), "P4O10": ("acidic", 2.5),
    "SO3": ("strongly acidic", 3), "Cl2O7": ("strongly acidic", 3.5), "Mn2O7": ("strongly acidic", 3),
    "CrO3": ("acidic", 2.5),
}
_OXIDE_BN = {"strongly basic": "শক্তিশালী ক্ষারকীয়", "basic": "ক্ষারকীয়", "amphoteric": "উভধর্মী",
             "neutral": "নিরপেক্ষ", "weakly acidic": "দুর্বল অম্লীয়", "acidic": "অম্লীয়",
             "strongly acidic": "শক্তিশালী অম্লীয়"}
_COMMON_OXIDE = {"Na": "Na2O", "Mg": "MgO", "Al": "Al2O3", "Si": "SiO2", "P": "P2O5", "S": "SO3",
                 "Cl": "Cl2O7", "K": "K2O", "Ca": "CaO", "Zn": "ZnO", "Cu": "CuO", "Fe": "Fe2O3",
                 "C": "CO2", "Pb": "PbO", "Ba": "BaO"}


def _oxide_class(f):
    if f in _OXIDE_TABLE:
        return _OXIDE_TABLE[f]
    comp = parse_formula(f)
    others = [e for e in comp if e != "O"]
    if len(others) != 1 or "O" not in comp:
        return None
    el = others[0]
    if el in ("Al", "Zn", "Pb", "Sn", "Be"):
        return "amphoteric", 0
    if el in METALS:
        return "basic", -1.5
    if el in ("Si", "B"):
        return "weakly acidic", 1
    return "acidic", 2


def _rec_oxide(text):
    t = _t(text)
    if not has(text, "অম্লীয়", "ক্ষারকীয়", "উভধর্মী", "acidic", "basic oxide", "amphoteric",
               "neutral oxide", "নিরপেক্ষ অক্সাইড", "অক্সাইডের ধর্ম", "অক্সাইডের প্রকৃতি",
               "nature of the oxide", "oxide character", "অম্লধর্ম", "ক্ষারধর্ম",
               "omliyo", "kharokiyo"):
        # trend ask: oxides listed + order cue
        if not (has(text, "অক্সাইড", "oxide") and has(text, "সাজাও", "ক্রম", "order", "arrange")):
            return None
    oxides = []
    for f in formulas_in(text):
        comp = parse_formula(f)
        if "O" in comp and len([e for e in comp if e != "O"]) == 1 and f not in oxides:
            oxides.append(f)
    if not oxides and has(text, "অক্সাইড", "oxide"):
        for sym, ox in _COMMON_OXIDE.items():
            if re.search(rf"(?<![A-Za-z]){sym}(?![a-z0-9])", t) and ox not in oxides:
                oxides.append(ox)
    if not oxides:
        return None
    return {"oxides": oxides,
            "order": has(text, "সাজাও", "ক্রম", "order", "arrange", "বাড়ে", "কমে", "trend")}


def _solve_oxide(p):
    hint_bn = "ধাতুর অক্সাইড সাধারণত ক্ষারকীয়, অধাতুর অক্সাইড অম্লীয়; Al2O3, ZnO-এর মতো কয়েকটি উভধর্মী।"
    hint_en = "Metal oxides are usually basic, non-metal oxides acidic; a few like Al2O3 and ZnO are amphoteric."
    oxides = p["oxides"]
    info = [(f, _oxide_class(f)) for f in oxides]
    if any(v is None for _, v in info):
        return _decline("chem_oxide_character", hint_bn, hint_en,
                        "এই অক্সাইডের ধর্ম আমার নিয়মে নিশ্চিত বলা যাচ্ছে না।",
                        "I cannot classify this oxide for certain from my rules.")
    steps = [Step("একই পর্যায়ে বাম থেকে ডানে অক্সাইডের ধর্ম ক্ষারকীয় → উভধর্মী → অম্লীয় হয়, কারণ মৌল ধাতু থেকে অধাতুর দিকে যায়।",
                  "Across a period oxides go basic -> amphoteric -> acidic, because the elements change from metals to non-metals.")]
    for f, (cls, _score) in info:
        el = [e for e in parse_formula(f) if e != "O"][0]
        kind_bn = "ধাতু" if el in METALS else "অধাতু/অপধাতু"
        kind_en = "a metal" if el in METALS else "a non-metal/metalloid"
        react_bn = {"basic": "এসিডের সঙ্গে বিক্রিয়ায় লবণ ও পানি দেয়",
                    "strongly basic": "পানিতে দ্রবীভূত হয়ে শক্তিশালী ক্ষার দেয় ও এসিডকে প্রশমিত করে",
                    "acidic": "ক্ষারের সঙ্গে বিক্রিয়ায় লবণ ও পানি দেয়",
                    "strongly acidic": "পানির সঙ্গে বিক্রিয়ায় শক্তিশালী এসিড দেয়",
                    "weakly acidic": "শক্তিশালী ক্ষারের সঙ্গে ধীরে বিক্রিয়া করে",
                    "amphoteric": "এসিড ও ক্ষার উভয়ের সঙ্গেই বিক্রিয়া করে",
                    "neutral": "এসিড বা ক্ষার কারো সঙ্গেই সাধারণত বিক্রিয়া করে না"}[cls]
        react_en = {"basic": "reacts with acids to give a salt and water",
                    "strongly basic": "dissolves in water to give a strong alkali and neutralises acids",
                    "acidic": "reacts with alkalis to give a salt and water",
                    "strongly acidic": "reacts with water to give a strong acid",
                    "weakly acidic": "reacts only slowly with strong alkalis",
                    "amphoteric": "reacts with both acids and alkalis",
                    "neutral": "reacts with neither acids nor alkalis"}[cls]
        steps.append(Step(bn(f"{f}: {el} {kind_bn}, তাই অক্সাইডটি {_OXIDE_BN[cls]} — {react_bn}।"),
                          f"{f}: {el} is {kind_en}, so the oxide is {cls} - it {react_en}."))
    if p.get("order") and len(info) > 1:
        ranked = [f for f, _ in sorted(info, key=lambda x: x[1][1])]
        steps.append(Step(bn("ক্ষারকীয় থেকে অম্লীয় ক্রম: " + " < ".join(ranked) +
                             " (ডানদিকে অম্লধর্ম বাড়ে)।"),
                          "Order from basic to acidic: " + " < ".join(ranked) +
                          " (acidity increases to the right)."))
        a = "basic → acidic: " + " < ".join(ranked)
        return Result("chem_oxide_character", a, bn("ক্ষারকীয় → অম্লীয়: " + " < ".join(ranked)),
                      steps, hint_bn, hint_en, ranked, {"subject": CHEM})
    a = "; ".join(f"{f}: {cls} oxide" for f, (cls, _) in info)
    a_bn = "; ".join(f"{f}: {_OXIDE_BN[cls]} অক্সাইড" for f, (cls, _) in info)
    return Result("chem_oxide_character", a, bn(a_bn), steps, hint_bn, hint_en,
                  [cls for _, (cls, _) in info], {"subject": CHEM})


register(Solver("chem_oxide_character", 4, "অক্সাইডের অম্লীয়/ক্ষারকীয় ধর্ম ও প্রবণতা",
                "Acidic/basic character of oxides and its trend",
                {"oxides": "list of oxide formulas"},
                _rec_oxide, _solve_oxide,
                ["CO2 অম্লীয় না ক্ষারকীয় অক্সাইড?",
                 "Na2O, MgO, Al2O3, SO3 কে ক্ষারকীয় থেকে অম্লীয় ক্রমে সাজাও"], CHEM))
