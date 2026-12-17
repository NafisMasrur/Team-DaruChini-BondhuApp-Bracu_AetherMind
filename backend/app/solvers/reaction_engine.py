"""Rule-based chemistry engines (batch 1 gap solvers).

1. chem_reaction_predict - student types any school-level reactants
   (Zn + CuSO4, HCl + NaOH, CH4 + O2, CaCO3 heat...); products are derived
   from rules (activity series, acid-base, solubility, combustion,
   decomposition patterns), then balanced with atom conservation shown.
   Out-of-rule pairs get an honest decline, never an invented product.
2. chem_formula_writer - formula from valency criss-cross, name -> formula,
   valency lookup. Variable valency (Fe2+/Fe3+) gives both, labelled.
3. chem_trend - periodic trend comparison with exception table.
4. chem_galvanic - galvanic anode/cathode + electrolysis products.
"""
import re
from math import gcd

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, register
from .chemistry import CHEM, ELEMENTS, NAMES, balance, bn, eq_str, formulas_in, parse_formula
from .science import has, normalize

# ---------------------------------------------------------------- ion tables
# cation: charge ; anion: (formula piece, charge)
CATIONS = {"H": 1, "Na": 1, "K": 1, "Ag": 1, "NH4": 1, "Li": 1,
           "Mg": 2, "Ca": 2, "Zn": 2, "Cu": 2, "Fe": 2, "Pb": 2, "Ba": 2, "Mn": 2, "Ni": 2, "Co": 2, "Sn": 2, "Hg": 2,
           "Al": 3, "Fe3": 3, "Cr": 3}
ANIONS = {"Cl": 1, "Br": 1, "I": 1, "F": 1, "OH": 1, "NO3": 1, "HCO3": 1, "CH3COO": 1,
          "O": 2, "S": 2, "SO4": 2, "CO3": 2, "SO3": 2, "CrO4": 2,
          "PO4": 3, "N": 3}
CATION_NAME = {"hydrogen": "H", "sodium": "Na", "potassium": "K", "silver": "Ag", "ammonium": "NH4", "lithium": "Li",
               "magnesium": "Mg", "calcium": "Ca", "zinc": "Zn", "copper": "Cu", "iron": "Fe", "lead": "Pb",
               "barium": "Ba", "aluminium": "Al", "aluminum": "Al", "manganese": "Mn", "nickel": "Ni", "tin": "Sn",
               "সোডিয়াম": "Na", "পটাশিয়াম": "K", "ক্যালসিয়াম": "Ca", "ম্যাগনেসিয়াম": "Mg", "জিংক": "Zn", "কপার": "Cu",
               "আয়রন": "Fe", "লোহা": "Fe", "অ্যালুমিনিয়াম": "Al", "সিলভার": "Ag", "অ্যামোনিয়াম": "NH4", "বেরিয়াম": "Ba", "লেড": "Pb"}
ANION_NAME = {"chloride": "Cl", "bromide": "Br", "iodide": "I", "fluoride": "F", "hydroxide": "OH", "nitrate": "NO3",
              "hydrogencarbonate": "HCO3", "bicarbonate": "HCO3", "ethanoate": "CH3COO", "acetate": "CH3COO",
              "oxide": "O", "sulfide": "S", "sulphide": "S", "sulfate": "SO4", "sulphate": "SO4", "carbonate": "CO3",
              "sulfite": "SO3", "phosphate": "PO4", "nitride": "N",
              "ক্লোরাইড": "Cl", "ব্রোমাইড": "Br", "আয়োডাইড": "I", "হাইড্রক্সাইড": "OH", "নাইট্রেট": "NO3",
              "অক্সাইড": "O", "সালফাইড": "S", "সালফেট": "SO4", "কার্বনেট": "CO3", "ফসফেট": "PO4"}
VALENCY = {"H": [1], "Na": [1], "K": [1], "Ag": [1], "Li": [1], "Mg": [2], "Ca": [2], "Zn": [2], "Ba": [2],
           "Al": [3], "Fe": [2, 3], "Cu": [1, 2], "Pb": [2, 4], "Sn": [2, 4], "Mn": [2, 4, 7], "Cr": [3, 6],
           "O": [2], "Cl": [1], "Br": [1], "I": [1], "F": [1], "S": [2, 4, 6], "N": [3, 5], "C": [4], "Si": [4], "P": [3, 5]}
ACTIVITY = ["K", "Na", "Ca", "Mg", "Al", "Zn", "Fe", "Pb", "H", "Cu", "Ag", "Au"]  # most reactive first
METALS = {"K", "Na", "Ca", "Mg", "Al", "Zn", "Fe", "Pb", "Cu", "Ag", "Au", "Mn", "Ni", "Sn", "Hg", "Cr", "Li", "Ba", "Co"}


def _piece(sym, n):
    if n == 1:
        return sym
    return f"({sym}){n}" if len(sym) > 1 and any(c.isdigit() for c in sym[1:]) or sym in ("NH4", "OH") else f"{sym}{n}"


def salt_formula(cation, anion):
    """Criss-cross charges -> neutral formula. cation may be 'Fe3' for Fe(III)."""
    cq = CATIONS[cation]
    aq = ANIONS[anion]
    g = gcd(cq, aq)
    cn, an = aq // g, cq // g
    cat = cation.rstrip("3") if cation == "Fe3" else cation
    return _piece(cat, cn) + _piece(anion, an)


def split_salt(f):
    """'CuSO4' -> ('Cu','SO4'); 'Fe2(SO4)3' -> ('Fe3','SO4'); None if not a known salt."""
    for cat in sorted(CATIONS, key=len, reverse=True):
        base = cat.rstrip("3") if cat == "Fe3" else cat
        for an in sorted(ANIONS, key=len, reverse=True):
            if salt_formula(cat, an) == f:
                return cat, an
    return None


def is_acid(f):
    return f in ("HCl", "HBr", "HI", "HF", "HNO3", "H2SO4", "H2CO3", "H3PO4", "CH3COOH")


def acid_anion(f):
    return {"HCl": "Cl", "HBr": "Br", "HI": "I", "HF": "F", "HNO3": "NO3", "H2SO4": "SO4",
            "H2CO3": "CO3", "H3PO4": "PO4", "CH3COOH": "CH3COO"}[f]


def is_soluble(cat, an):
    if an in ("NO3", "CH3COO") or cat in ("Na", "K", "NH4", "Li", "H"):
        return True
    if an in ("Cl", "Br", "I"):
        return cat not in ("Ag", "Pb")
    if an == "SO4":
        return cat not in ("Ba", "Pb", "Ca")
    return False  # carbonates, hydroxides, phosphates, sulfides, oxides: insoluble (school rule)


# ---------------------------------------------------------------- reaction rules
DECOMP = {"CaCO3": ["CaO", "CO2"], "MgCO3": ["MgO", "CO2"], "ZnCO3": ["ZnO", "CO2"], "CuCO3": ["CuO", "CO2"],
          "KClO3": ["KCl", "O2"], "H2O2": ["H2O", "O2"], "HgO": ["Hg", "O2"], "AgCl": ["Ag", "Cl2"],
          "NaHCO3": ["Na2CO3", "CO2", "H2O"], "NH4Cl": ["NH3", "HCl"], "H2O": ["H2", "O2"],
          "Pb(NO3)2": ["PbO", "NO2", "O2"], "Cu(OH)2": ["CuO", "H2O"], "Fe(OH)3": ["Fe2O3", "H2O"]}


def _hydrocarbon(f):
    comp = parse_formula(f)
    return set(comp) <= {"C", "H", "O"} and "C" in comp and "H" in comp


def predict(reactants, heat=False):
    """Return (products, type_bn, type_en, why_bn, why_en) or ('NO', ...) or None (out of rule)."""
    R = reactants
    # decomposition of one compound
    if len(R) == 1:
        if R[0] in DECOMP and (heat or R[0] in ("H2O2", "AgCl", "H2O")):
            return DECOMP[R[0]], "বিয়োজন বিক্রিয়া", "Decomposition", \
                "তাপ/শক্তি পেয়ে একটি যৌগ ভেঙে সরল পদার্থে পরিণত হয়।", "One compound breaks into simpler substances on heating."
        return None
    if len(R) != 2:
        return None
    a, b = R
    # combustion: fuel + O2
    if "O2" in R:
        fuel = b if a == "O2" else a
        if _hydrocarbon(fuel) or fuel in ("CO", "H2", "C", "S"):
            if _hydrocarbon(fuel):
                return ["CO2", "H2O"], "দহন বিক্রিয়া", "Combustion", \
                    "হাইড্রোকার্বন অক্সিজেনে সম্পূর্ণ পুড়লে কার্বন ডাইঅক্সাইড ও পানি হয়।", \
                    "A hydrocarbon burning completely in oxygen gives carbon dioxide and water."
            return [{"CO": "CO2", "H2": "H2O", "C": "CO2", "S": "SO2"}[fuel]], "দহন বিক্রিয়া", "Combustion", \
                "অক্সিজেনের সঙ্গে যুক্ত হয়ে অক্সাইড গঠন করে।", "It combines with oxygen to form its oxide."
        if fuel in METALS:
            return [salt_formula(fuel if fuel in CATIONS else fuel, "O")], "দহন/সংযোজন বিক্রিয়া", "Combustion / combination", \
                "ধাতু অক্সিজেনে পুড়ে ধাতব অক্সাইড গঠন করে।", "The metal burns in oxygen to form its oxide."
        return None
    # acid + carbonate / hydrogencarbonate
    for acid, other in ((a, b), (b, a)):
        if is_acid(acid):
            sp = split_salt(other)
            if sp and sp[1] in ("CO3", "HCO3"):
                return [salt_formula(sp[0], acid_anion(acid)), "CO2", "H2O"], "এসিড-কার্বনেট বিক্রিয়া", "Acid + carbonate", \
                    "এসিড কার্বনেটের সঙ্গে বিক্রিয়ায় লবণ, কার্বন ডাইঅক্সাইড ও পানি দেয় (বুদবুদ ওঠে)।", \
                    "Acid + carbonate gives a salt, carbon dioxide (fizzing) and water."
            if sp and sp[1] == "OH":  # neutralization
                return [salt_formula(sp[0], acid_anion(acid)), "H2O"], "প্রশমন বিক্রিয়া", "Neutralisation", \
                    "এসিডের H⁺ আর ক্ষারের OH⁻ মিলে পানি হয়, বাকিটা লবণ।", \
                    "H+ from the acid and OH- from the alkali make water; the rest is the salt."
            if sp and sp[1] == "O":  # acid + metal oxide
                return [salt_formula(sp[0], acid_anion(acid)), "H2O"], "এসিড-ক্ষারক অক্সাইড বিক্রিয়া", "Acid + metal oxide", \
                    "ক্ষারকীয় অক্সাইড এসিডকে প্রশমিত করে লবণ ও পানি দেয়।", \
                    "A basic oxide neutralises the acid, giving a salt and water."
            if other in METALS:  # metal + acid
                if acid == "HNO3":
                    return None  # oxidising acid: no simple H2 rule at SSC, decline honestly
                if ACTIVITY.index(other) < ACTIVITY.index("H"):
                    cat = other if other in CATIONS else other
                    return [salt_formula(cat, acid_anion(acid)), "H2"], "ধাতু-এসিড বিক্রিয়া (প্রতিস্থাপন)", "Metal + acid (displacement)", \
                        f"{other} সক্রিয়তা সিরিজে হাইড্রোজেনের উপরে, তাই এসিড থেকে হাইড্রোজেনকে সরিয়ে লবণ গঠন করে।", \
                        f"{other} is above hydrogen in the reactivity series, so it displaces hydrogen from the acid."
                return "NO", "কোনো বিক্রিয়া নয়", "No reaction", \
                    f"{other} সক্রিয়তা সিরিজে হাইড্রোজেনের নিচে, তাই লঘু এসিড থেকে হাইড্রোজেন সরাতে পারে না।", \
                    f"{other} is below hydrogen in the reactivity series, so it cannot displace hydrogen from a dilute acid."
    # displacement: metal + salt solution
    for metal, other in ((a, b), (b, a)):
        sp = split_salt(other)
        if metal in METALS and sp and sp[0].rstrip("3") in METALS:
            in_salt = sp[0].rstrip("3")
            if metal in ACTIVITY and in_salt in ACTIVITY:
                if ACTIVITY.index(metal) < ACTIVITY.index(in_salt):
                    cat = metal if metal in CATIONS else metal
                    return [salt_formula(cat, sp[1]), in_salt], "প্রতিস্থাপন বিক্রিয়া", "Displacement", \
                        f"{metal} সক্রিয়তা সিরিজে {in_salt} এর উপরে, তাই লবণ থেকে {in_salt} কে সরিয়ে নিজে লবণ গঠন করে।", \
                        f"{metal} is above {in_salt} in the reactivity series, so it displaces {in_salt} from its salt."
                return "NO", "কোনো বিক্রিয়া নয়", "No reaction", \
                    f"{metal} সক্রিয়তা সিরিজে {in_salt} এর নিচে, তাই লবণ থেকে {in_salt} কে সরাতে পারে না।", \
                    f"{metal} is below {in_salt} in the reactivity series, so it cannot displace {in_salt} from its salt."
    # double displacement / precipitation
    sa, sb = split_salt(a), split_salt(b)
    if sa and sb and sa[1] not in ("O", "OH") and sb[1] not in ("O", "OH"):
        p1, p2 = salt_formula(sa[0], sb[1]), salt_formula(sb[0], sa[1])
        if not is_soluble(sa[0], sb[1]) or not is_soluble(sb[0], sa[1]):
            ppt = p1 if not is_soluble(sa[0], sb[1]) else p2
            return [p1, p2], "দ্বি-প্রতিস্থাপন / অধঃক্ষেপণ বিক্রিয়া", "Double displacement / precipitation", \
                f"আয়ন অদল-বদল হয় এবং {ppt} অদ্রবণীয় বলে অধঃক্ষেপ পড়ে।", \
                f"The ions swap partners and {ppt} is insoluble, so it precipitates."
        return "NO", "কোনো বিক্রিয়া নয়", "No reaction", \
            "দুটি সম্ভাব্য উৎপাদই দ্রবণীয় — অধঃক্ষেপ, পানি বা গ্যাস কিছুই তৈরি হয় না, তাই দ্রবণে কোনো বিক্রিয়া ঘটে না।", \
            "Both possible products are soluble - no precipitate, water or gas forms, so nothing happens in solution."
    # combination specials
    pair = {a, b}
    if pair == {"CaO", "H2O"}:
        return ["Ca(OH)2"], "সংযোজন বিক্রিয়া", "Combination", "ক্যালসিয়াম অক্সাইড পানির সঙ্গে যুক্ত হয়ে কলিচুন হয়।", \
            "Calcium oxide combines with water to form slaked lime."
    if pair == {"NH3", "HCl"}:
        return ["NH4Cl"], "সংযোজন বিক্রিয়া", "Combination", "অ্যামোনিয়া ও হাইড্রোজেন ক্লোরাইড মিলে সাদা ধোঁয়ার মতো অ্যামোনিয়াম ক্লোরাইড হয়।", \
            "Ammonia and hydrogen chloride combine to give white fumes of ammonium chloride."
    if pair == {"CO2", "Ca(OH)2"}:
        return ["CaCO3", "H2O"], "অধঃক্ষেপণ বিক্রিয়া", "Precipitation", \
            "চুনের পানিতে CO2 দিলে অদ্রবণীয় ক্যালসিয়াম কার্বনেটে ঘোলা হয়ে যায় (চুনের পানি পরীক্ষা)।", \
            "CO2 turns limewater milky with insoluble calcium carbonate (the limewater test)."
    for metal, non in ((a, b), (b, a)):
        if metal in METALS and non in ("Cl2", "Br2", "S", "I2"):
            an = {"Cl2": "Cl", "Br2": "Br", "S": "S", "I2": "I"}[non]
            cat = metal if metal in CATIONS else metal
            return [salt_formula(cat, an)], "সংযোজন বিক্রিয়া", "Combination", \
                "ধাতু অধাতুর সঙ্গে সরাসরি যুক্ত হয়ে যৌগ গঠন করে।", "The metal combines directly with the non-metal."
    # metal + water (cold)
    for metal, other in ((a, b), (b, a)):
        if other == "H2O" and metal in ("Na", "K", "Ca", "Li"):
            return [salt_formula(metal, "OH"), "H2"], "ধাতু-পানি বিক্রিয়া", "Metal + water", \
                "খুব সক্রিয় ধাতু ঠান্ডা পানির সঙ্গেই বিক্রিয়া করে হাইড্রক্সাইড ও হাইড্রোজেন দেয়।", \
                "A very reactive metal reacts even with cold water, giving the hydroxide and hydrogen."
    return None


REACT_CUES = ("বিক্রিয়া", "reaction", "react", "কী হবে", "কি হবে", "উৎপাদ", "product", "bikriya", "ki hobe",
              "দহন", "combustion", "পোড়ালে", "তাপ দিলে", "heat", "heated", "→ ?", "-> ?")


# common reactant names, longest first so "sodium hydroxide" is not read as "sodium"
_NAMED = [("সোডিয়াম হাইড্রক্সাইড", "NaOH"), ("sodium hydroxide", "NaOH"), ("পটাসিয়াম হাইড্রক্সাইড", "KOH"),
          ("পটাশিয়াম হাইড্রক্সাইড", "KOH"), ("potassium hydroxide", "KOH"),
          ("হাইড্রোক্লোরিক এসিড", "HCl"), ("hydrochloric acid", "HCl"), ("লঘু সালফিউরিক এসিড", "H2SO4"),
          ("সালফিউরিক এসিড", "H2SO4"), ("sulfuric acid", "H2SO4"), ("sulphuric acid", "H2SO4"),
          ("নাইট্রিক এসিড", "HNO3"), ("nitric acid", "HNO3"),
          ("সোডিয়াম", "Na"), ("sodium", "Na"), ("পটাসিয়াম", "K"), ("পটাশিয়াম", "K"), ("potassium", "K"),
          ("ক্যালসিয়াম", "Ca"), ("calcium", "Ca"), ("ম্যাগনেসিয়াম", "Mg"), ("magnesium", "Mg"),
          ("জিংক", "Zn"), ("দস্তা", "Zn"), ("zinc", "Zn"), ("লোহা", "Fe"), ("iron", "Fe"),
          ("কপার", "Cu"), ("তামা", "Cu"), ("copper", "Cu"), ("অ্যালুমিনিয়াম", "Al"), ("aluminium", "Al"),
          ("aluminum", "Al"), ("পানি", "H2O"), ("water", "H2O"), ("অক্সিজেন", "O2"), ("oxygen", "O2")]


def _named_reactants(text):
    low, found = text.lower(), []
    taken = [False] * len(low)
    for name, f in _NAMED:
        i = low.find(name)
        while i >= 0:
            if not any(taken[i:i + len(name)]) and not (name.isascii() and (
                    (i and low[i - 1].isalpha()) or (i + len(name) < len(low) and low[i + len(name)].isalpha()))):
                for k in range(i, i + len(name)):
                    taken[k] = True
                found.append((i, f))
            i = low.find(name, i + 1)
    return [f for _, f in sorted(found)]


def _rec_reaction(text):
    t = normalize(to_ascii_digits(text)).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    if has(text, "balance", "সমতাকরণ", "সমতা কর", "bond energy", "বন্ধন শক্তি", "mole", "মোল", "gram", "গ্রাম",
           "limiting", "yield", "উৎপাদন শতকরা", "oxidation number", "জারণ সংখ্যা", "জারক", "বিজারক", "oxidising agent", "oxidizing agent", "reducing agent", "logic", "circuit"):
        return None
    if re.search(r"(?:→|->|=>)\s*\d*\s*[A-Z(]", t):  # products already given (even '→ 2H2O'): other solvers' job
        return None
    if "^" in t:
        return None  # a math-style rewrite (O2 -> O^2): the plain text is read on the next pass
    if re.search(r"⇌|<=>|⇋|equilibrium|সাম্য|le chatelier|লা-শাতেলিয়ে", t, re.I):
        return None  # equilibrium questions belong to chem_le_chatelier
    if re.search(r"\d\s*(?:g|kg|mg|ml|l|mol)\b", t.lower()):
        return None  # a quantity is given: a stoichiometry/molarity question, not product prediction
    heat = has(text, "তাপ দিলে", "তাপে", "heated", "heat দিলে", "heat dile", "△", "Δ", "পোড়া", "burn", "decomposition", "বিয়োজন")
    # explicit "A + B" of formulas
    m = re.search(r"([A-Z][A-Za-z0-9()]*)\s*\+\s*([A-Z][A-Za-z0-9()]*)", t)
    reactants = None
    if m:
        try:
            parse_formula(m.group(1)); parse_formula(m.group(2))
            reactants = [m.group(1), m.group(2)]
        except ValueError:
            reactants = None
    if reactants is None:
        fs = formulas_in(text)
        if len(fs) == 1 and fs[0] in DECOMP and has(text, "তাপ দিলে", "heat দিলে", "heated", "decomposition", "বিয়োজন", "ভেঙে", "electrolysis", "তড়িৎ বিশ্লেষণ") and not re.search(r"\d+\s*(kg|g|°|celsius|joule|j\b)", t.lower()):
            reactants = fs
        elif len(fs) >= 2 and has(text, *REACT_CUES):
            reactants = fs[:2]
        elif len(fs) < 2 and has(text, "বিক্রিয়া", "react") and has(text, "উৎপন্ন", "উৎপাদ", "কী হয়", "কি হয়", "কী হবে",
                                                                "কি হবে", "product", "what happens", "what forms", "formed"):
            named = _named_reactants(text)
            if len(named) == 2 and named[0] != named[1]:
                reactants = named
    if not reactants:
        return None
    if len(reactants) == 2 and not (m or has(text, *REACT_CUES)):
        return None
    return {"reactants": reactants, "heat": heat}


def _solve_reaction(p):
    R, heat = p["reactants"], p.get("heat", False)
    out = predict(R, heat)
    if out is None:
        a_bn = "এই বিক্রিয়াটি আমার নিয়মে নিশ্চিত জানি না — অনুমান করে উৎপাদ বলব না। শিক্ষককে জিজ্ঞেস করো।"
        a_en = "I don't know this reaction for certain from my rules - I won't guess a product. Ask your teacher."
        return Result("chem_reaction_predict", a_en, a_bn,
                      [Step(bn(f"বিক্রিয়ক: {' + '.join(R)}"), f"Reactants: {' + '.join(R)}"),
                       Step("স্কুল পর্যায়ের নিয়মে (সক্রিয়তা সিরিজ, এসিড-ক্ষার, দ্রাব্যতা, দহন, বিয়োজন) এটি পড়ে না।",
                            "It does not fall under the school-level rules (reactivity series, acid-base, solubility, combustion, decomposition).")],
                      "প্রথমে দেখো বিক্রিয়ক দুটি কোন ধরনের: ধাতু, এসিড, কার্বনেট, নাকি লবণ?",
                      "First check what the reactants are: metal, acid, carbonate, or salt?",
                      None, {"subject": CHEM, "covered": False})
    products, type_bn, type_en, why_bn, why_en = out
    if products == "NO":
        return Result("chem_reaction_predict", f"No reaction: {' + '.join(R)}", bn(f"কোনো বিক্রিয়া ঘটে না: {' + '.join(R)}"),
                      [Step(bn(why_bn), why_en)],
                      "সক্রিয়তা সিরিজে কে উপরে আছে আগে দেখো।", "Check who is higher in the reactivity series first.",
                      "no reaction", {"subject": CHEM})
    c = balance(R, products)
    eq = eq_str(R, products, c)
    steps = [Step(bn(f"বিক্রিয়ার ধরন: {type_bn}"), f"Type: {type_en}"),
             Step(bn(why_bn), why_en),
             Step(bn(f"সমতাকৃত সমীকরণ: {eq}"), f"Balanced equation: {eq}")]
    for e in sorted({e for f in R + products for e in parse_formula(f)}):
        l = sum(k * parse_formula(f).get(e, 0) for f, k in zip(R, c[:len(R)]))
        steps.append(Step(bn(f"{e}: দুই পাশেই {l}টি পরমাণু ✓"), f"{e}: {l} atoms on both sides ✓"))
    return Result("chem_reaction_predict", eq, eq, steps,
                  "আগে বিক্রিয়ার ধরন চেনো, তারপর নিয়ম দিয়ে উৎপাদ বের করো, শেষে সমতা করো।",
                  "Name the reaction type first, use its rule for the products, then balance.",
                  eq, {"subject": CHEM})


register(Solver("chem_reaction_predict", 7, "বিক্রিয়ার উৎপাদ নির্ণয় (নিয়মভিত্তিক)", "Predicting reaction products by rules",
                {"reactants": "list of reactant formulas", "heat": "true if heated"},
                _rec_reaction, _solve_reaction,
                ["Zn + CuSO4 বিক্রিয়ায় কী হবে?", "What happens when HCl + NaOH react?", "CH4 + O2 দহন বিক্রিয়া"], CHEM))


# ---------------------------------------------------------------- formula writer
def _ion_of(word):
    w = word.strip().lower()
    if w in CATION_NAME:
        return CATION_NAME[w], "cat"
    if w in ANION_NAME:
        return ANION_NAME[w], "an"
    if w in NAMES:
        return NAMES[w], "el"
    m = re.fullmatch(r"([A-Z][a-z]?)([0-9]*)([+-])", word.strip())
    if m and m.group(1) in ELEMENTS:
        sym, n, sign = m.group(1), int(m.group(2) or 1), m.group(3)
        if sign == "+" and sym == "Fe" and n == 3:
            return "Fe3", "cat"
        if sign == "+" and sym in CATIONS and CATIONS[sym] == n:
            return sym, "cat"
        if sign == "-" and sym in ANIONS and ANIONS[sym] == n:
            return sym, "an"
    if re.fullmatch(r"[A-Z][a-z]?", word.strip()) and word.strip() in ELEMENTS:
        return word.strip(), "el"
    # radical written as formula: SO4, NO3, CO3, NH4, OH, PO4
    if word.strip() in ANIONS:
        return word.strip(), "an"
    if word.strip() in CATIONS:
        return word.strip(), "cat"
    return None, None


def _formula_for(cat, an):
    """All labelled formulas (variable valency -> more than one)."""
    outs = []
    cats = [cat]
    if cat == "Fe":
        cats = ["Fe", "Fe3"]
    for c in cats:
        if c in CATIONS and an in ANIONS:
            label = {"Fe": "Fe²⁺", "Fe3": "Fe³⁺"}.get(c, c)
            outs.append((label, salt_formula(c, an)))
    return outs


_GIVEN_VAL = re.compile(r"([A-Z][A-Za-z0-9]*)\s*(?:-?এর|এর|'s)?\s*(?:যোজনী|যোজ্যতা|valency|valence)\s*(?:is|=|হলো|হল)?\s*(\d)")
_GIVEN_VAL_EN = re.compile(r"(?:valency|valence)\s+of\s+([A-Z][A-Za-z0-9]*)\s*(?:is|=)\s*(\d)")


def _given_valencies(t):
    """[(species, valency)] when the question states both valencies itself."""
    pairs = [(m.group(1), int(m.group(2))) for m in _GIVEN_VAL.finditer(t)]
    if len(pairs) < 2:
        pairs = [(m.group(1), int(m.group(2))) for m in _GIVEN_VAL_EN.finditer(t)]
    if len(pairs) != 2 or pairs[0][0] == pairs[1][0] or not all(1 <= v <= 4 for _, v in pairs):
        return None
    for sp, _ in pairs:
        try:
            if not set(parse_formula(sp)) <= set(ELEMENTS):
                return None
        except ValueError:
            return None
    return pairs


def _group_piece(sp, n):
    if n == 1:
        return sp
    return f"({sp}){n}" if len(parse_formula(sp)) > 1 or any(c.isdigit() for c in sp) else f"{sp}{n}"


def _rec_formula_writer(text):
    t = normalize(to_ascii_digits(text)).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    low = t.lower()
    given = _given_valencies(t)
    if given:
        return {"mode": "given", "pairs": given}
    # valency lookup
    if has(text, "যোজ্যতা", "valency", "valence") and not has(text, "সংকেত", "formula of", "songket"):
        for name, sym in sorted(NAMES.items(), key=lambda x: -len(x[0])):
            if name in low and sym in VALENCY:
                return {"mode": "valency", "species": sym}
        for sym in VALENCY:
            if re.search(rf"(?<![A-Za-z]){sym}(?![a-z])", t):
                return {"mode": "valency", "species": sym}
        return None
    if has(text, "empirical", "স্থূল", "molecular mass", "আণবিক ভর", "molar mass"):
        return None
    if not has(text, "সংকেত", "formula", "songket", "যৌগের সংকেত"):
        return None
    # compound name: "calcium phosphate", "ক্যালসিয়াম কার্বনেটের সংকেত"
    for cname, cat in sorted(CATION_NAME.items(), key=lambda x: -len(x[0])):
        for aname, an in sorted(ANION_NAME.items(), key=lambda x: -len(x[0])):
            if f"{cname} {aname}" in low or f"{cname}{aname}" in low.replace(" ", ""):
                return {"mode": "write", "cat": cat, "an": an}
    # "X ও Y এর যৌগের সংকেত" / "formula of compound of X and Y" / ion pair
    words = re.findall(r"[A-Za-z][a-z]*[0-9]*[+-]?|[A-Z][a-z]?[0-9]*|[\u0980-\u09FF]+", t)
    found = []
    for w in words:
        sym, kind = _ion_of(w)
        if sym and (sym, kind) not in found:
            found.append((sym, kind))
    cats = [s for s, k in found if k in ("cat", "el") and s in CATIONS or s == "Fe3"]
    ans = [s for s, k in found if k == "an"]
    els = [s for s, k in found if k == "el"]
    if cats and ans:
        return {"mode": "write", "cat": cats[0], "an": ans[0]}
    if len(els) >= 2:  # element + element: metal/non-metal or two non-metals by valency
        a, b = els[0], els[1]
        if a in METALS and b in ANIONS:
            return {"mode": "write", "cat": a, "an": b}
        if b in METALS and a in ANIONS:
            return {"mode": "write", "cat": b, "an": a}
        if a in VALENCY and b in VALENCY:
            return {"mode": "elements", "a": a, "b": b}
    return None


def _solve_formula_writer(p):
    if p["mode"] == "given":
        (a, va), (b, vb) = p["pairs"]
        g = gcd(va, vb)
        f = _group_piece(a, vb // g) + _group_piece(b, va // g)
        steps = [Step(bn(f"{a} এর যোজনী {va}, {b} এর যোজনী {vb} — আড়াআড়ি বদল করে নিচে বসাই" +
                         (f" এবং {g} দিয়ে সরল করি" if g > 1 else "") + "।"),
                      f"Valency of {a} is {va}, of {b} is {vb} - criss-cross them as subscripts" +
                      (f" and divide by {g}" if g > 1 else "") + "."),
                 Step(bn(f"একাধিক পরমাণুর মূলক (যেমন PO4, OH) একাধিকবার লাগলে বন্ধনীতে রাখি। সংকেত: {f}"),
                      f"A group of several atoms (like PO4, OH) goes in brackets when it is needed more than once. Formula: {f}")]
        return Result("chem_formula_writer", f, f, steps, "যোজনী দুটি আড়াআড়ি বদলে দাও।",
                      "Criss-cross the two valencies.", f, {"subject": CHEM})
    if p["mode"] == "valency":
        sym, vals = p["species"], VALENCY[p["species"]]
        v = " ও ".join(str(x) for x in vals)
        a_en = f"Valency of {sym} = {' and '.join(str(x) for x in vals)}" + (" (variable valency)" if len(vals) > 1 else "")
        steps = [Step(bn(f"{sym} এর যোজ্যতা {v}" + (" — পরিবর্তনশীল যোজ্যতা, যৌগ অনুযায়ী বদলায়।" if len(vals) > 1 else "।")),
                      a_en + ("." if len(vals) == 1 else " - it changes from compound to compound, so the compound name must say which one (e.g. iron(II) / iron(III))."))]
        return Result("chem_formula_writer", a_en, bn(f"{sym} এর যোজ্যতা = {v}"), steps,
                      "যোজ্যতা মানে অন্য পরমাণুর সঙ্গে যুক্ত হওয়ার ক্ষমতা।", "Valency is combining capacity.",
                      vals, {"subject": CHEM})
    if p["mode"] == "elements":
        a, b = p["a"], p["b"]
        va, vb = VALENCY[a][0], VALENCY[b][0]
        g = gcd(va, vb)
        f = _piece(a, vb // g) + _piece(b, va // g)
        steps = [Step(bn(f"{a} এর যোজ্যতা {va}, {b} এর যোজ্যতা {vb} — আড়াআড়ি বদল করে নিচে বসাই।"),
                      f"Valency of {a} is {va}, of {b} is {vb} - criss-cross them as subscripts."),
                 Step(bn(f"সংকেত: {f}"), f"Formula: {f}")]
        return Result("chem_formula_writer", f, f, steps, "যোজ্যতা দুটি আড়াআড়ি বদলে দাও।",
                      "Criss-cross the two valencies.", f, {"subject": CHEM})
    outs = _formula_for(p["cat"], p["an"])
    steps = []
    for label, f in outs:
        cq = CATIONS[p["cat"]] if label == p["cat"] else CATIONS["Fe3" if label == "Fe³⁺" else p["cat"]]
        steps.append(Step(bn(f"{label} এর আধান {cq}+, {p['an']} এর আধান {ANIONS[p['an']]}- — আড়াআড়ি বদলে সংকেত {f} (মোট আধান শূন্য)।"),
                          f"{label} has charge {cq}+, {p['an']} has {ANIONS[p['an']]}- - criss-cross gives {f} (total charge zero)."))
    if len(outs) > 1:
        steps.append(Step("আয়রনের যোজ্যতা পরিবর্তনশীল — কোনটি চাই তা নামে বলতে হয়: আয়রন(II) না আয়রন(III)।",
                          "Iron has variable valency - the name must say iron(II) or iron(III)."))
    a = "; ".join(f"{label}: {f}" if len(outs) > 1 else f for label, f in outs)
    return Result("chem_formula_writer", a, a, steps, "আধান দুটি আড়াআড়ি বদলে নিচে বসাও, তারপর সরল করো।",
                  "Criss-cross the charges as subscripts, then simplify.", a, {"subject": CHEM})


register(Solver("chem_formula_writer", 5, "যোজ্যতা থেকে সংকেত লেখা", "Writing formulas from valency",
                {"mode": "write|elements|valency", "cat": "cation", "an": "anion"},
                _rec_formula_writer, _solve_formula_writer,
                ["ক্যালসিয়াম ফসফেটের সংকেত লেখো", "Write the formula of aluminium sulfate", "লোহার যোজ্যতা কত?"], CHEM))


# ---------------------------------------------------------------- periodic trends
# symbol: (period, group, atomic radius pm, IE1 kJ/mol, electronegativity)
TREND = {"H": (1, 1, 53, 1312, 2.20), "Li": (2, 1, 167, 520, 0.98), "Be": (2, 2, 112, 899, 1.57),
         "B": (2, 13, 87, 801, 2.04), "C": (2, 14, 67, 1086, 2.55), "N": (2, 15, 56, 1402, 3.04),
         "O": (2, 16, 48, 1314, 3.44), "F": (2, 17, 42, 1681, 3.98), "Na": (3, 1, 190, 496, 0.93),
         "Mg": (3, 2, 145, 738, 1.31), "Al": (3, 13, 118, 578, 1.61), "Si": (3, 14, 111, 787, 1.90),
         "P": (3, 15, 98, 1012, 2.19), "S": (3, 16, 88, 1000, 2.58), "Cl": (3, 17, 79, 1251, 3.16),
         "K": (4, 1, 243, 419, 0.82), "Ca": (4, 2, 194, 590, 1.00), "Br": (4, 17, 94, 1140, 2.96),
         "I": (5, 17, 115, 1008, 2.66), "Fe": (4, 8, 126, 762, 1.83), "Cu": (4, 11, 128, 746, 1.90),
         "Zn": (4, 12, 134, 906, 1.65)}
TREND_PROPS = [("radius", ("পারমাণবিক ব্যাসার্ধ", "পারমাণবিক আকার", "atomic radius", "atomic size", "আকার বড়", "আকার ছোট")),
               ("ie", ("আয়নীকরণ শক্তি", "আয়নিকরণ শক্তি", "ionization energy", "ionisation energy", "আয়নীকরণ")),
               ("en", ("তড়িৎ ঋণাত্মকতা", "ইলেকট্রন আসক্তি", "electronegativity", "electron affinity")),
               ("metallic", ("ধাতব ধর্ম", "metallic character", "ধাতব চরিত্র"))]


def _rec_trend(text):
    prop = next((k for k, cues in TREND_PROPS if has(text, *cues)), None)
    if not prop or not has(text, "বেশি", "কম", "বড়", "ছোট", "greater", "larger", "smaller", "higher", "lower",
                            "compare", "তুলনা", "সাজাও", "order", "ক্রম", "kar beshi", "কার"):
        return None
    t = normalize(to_ascii_digits(text)); low = t.lower()
    els = []
    for name, sym in sorted(NAMES.items(), key=lambda x: -len(x[0])):
        if name in low and sym in TREND and sym not in els:
            els.append(sym)
    for sym in TREND:
        if re.search(rf"(?<![A-Za-z]){sym}(?![a-z])", t) and sym not in els:
            els.append(sym)
    return {"prop": prop, "elements": els} if len(els) >= 2 else None


def _solve_trend(p):
    prop, els = p["prop"], p["elements"]
    idx = {"radius": 2, "ie": 3, "en": 4}[prop] if prop != "metallic" else None
    if prop == "metallic":  # larger radius + lower IE = more metallic; rank by IE ascending
        ranked = sorted(els, key=lambda e: TREND[e][3])
        name_bn, name_en, unit = "ধাতব ধর্ম", "metallic character", ""
        vals = {e: "" for e in els}
    else:
        ranked = sorted(els, key=lambda e: -TREND[e][idx])
        name_bn = {"radius": "পারমাণবিক ব্যাসার্ধ", "ie": "আয়নীকরণ শক্তি", "en": "তড়িৎ ঋণাত্মকতা"}[prop]
        name_en = {"radius": "atomic radius", "ie": "ionisation energy", "en": "electronegativity"}[prop]
        unit = {"radius": " pm", "ie": " kJ/mol", "en": ""}[prop]
        vals = {e: f"{TREND[e][idx]:g}{unit}" for e in els}
    order = " > ".join(ranked)
    steps = [Step("একই পর্যায়ে বাম থেকে ডানে পারমাণবিক আকার কমে, আয়নীকরণ শক্তি ও তড়িৎ ঋণাত্মকতা বাড়ে; একই গ্রুপে নিচে নামলে আকার বাড়ে, আয়নীকরণ শক্তি কমে।",
                  "Across a period atomic size falls while ionisation energy and electronegativity rise; down a group size rises and ionisation energy falls.")]
    if prop != "metallic":
        steps.append(Step(bn("; ".join(f"{e} = {vals[e]}" for e in ranked)),
                          "; ".join(f"{e} = {vals[e]}" for e in ranked)))
    pair = set(els)
    if prop == "ie" and {"Mg", "Al"} <= pair:
        steps.append(Step("ব্যতিক্রম: Mg এর আয়নীকরণ শক্তি Al এর চেয়ে বেশি — Mg এর 3s উপস্তর পূর্ণ, Al এর বাড়তি ইলেকট্রন 3p তে থাকে বলে সহজে বের হয়।",
                          "Exception: Mg has higher IE than Al - Mg's 3s subshell is full, Al's extra electron is in 3p and leaves more easily."))
    if prop == "ie" and {"N", "O"} <= pair:
        steps.append(Step("ব্যতিক্রম: N এর আয়নীকরণ শক্তি O এর চেয়ে বেশি — N এর 2p উপস্তর অর্ধপূর্ণ ও স্থিতিশীল।",
                          "Exception: N has higher IE than O - N's 2p subshell is half-filled and stable."))
    if prop == "ie" and {"Be", "B"} <= pair:
        steps.append(Step("ব্যতিক্রম: Be এর আয়নীকরণ শক্তি B এর চেয়ে বেশি — Be এর 2s উপস্তর পূর্ণ।",
                          "Exception: Be has higher IE than B - Be's 2s subshell is full."))
    steps.append(Step(bn(f"{name_bn} এর ক্রম: {order}"), f"Order of {name_en}: {order}"))
    return Result("chem_trend", f"{name_en}: {order}", bn(f"{name_bn}: {order}"), steps,
                  "আগে পর্যায় আর গ্রুপ দেখো, তারপর ব্যতিক্রম আছে কিনা যাচাই করো।",
                  "Check period and group first, then look for exceptions.", ranked, {"subject": CHEM})


register(Solver("chem_trend", 4, "পর্যায় সারণির ধর্মের তুলনা", "Periodic trend comparison",
                {"prop": "radius|ie|en|metallic", "elements": "element symbols"},
                _rec_trend, _solve_trend,
                ["Mg ও Al এর মধ্যে কার আয়নীকরণ শক্তি বেশি?", "Compare the atomic radius of Na and Cl"], CHEM))


# ---------------------------------------------------------------- galvanic / electrolysis
ELECTROLYSIS = {
    "NaCl": ("গলিত NaCl", "molten NaCl", "ক্যাথোডে Na, অ্যানোডে Cl2", "Na at the cathode, Cl2 at the anode"),
    "CuSO4": ("CuSO4 দ্রবণ", "CuSO4 solution", "ক্যাথোডে Cu জমা হয়, অ্যানোডে O2", "Cu deposits at the cathode, O2 at the anode"),
    "H2SO4": ("লঘু H2SO4", "dilute H2SO4", "ক্যাথোডে H2, অ্যানোডে O2 (আয়তনে 2:1)", "H2 at the cathode, O2 at the anode (2:1 by volume)"),
    "H2O": ("পানি (সামান্য এসিড মিশিয়ে)", "water (with a little acid)", "ক্যাথোডে H2, অ্যানোডে O2", "H2 at the cathode, O2 at the anode"),
    "ZnSO4": ("ZnSO4 দ্রবণ", "ZnSO4 solution", "ক্যাথোডে Zn, অ্যানোডে O2", "Zn at the cathode, O2 at the anode"),
    "AgNO3": ("AgNO3 দ্রবণ", "AgNO3 solution", "ক্যাথোডে Ag জমা হয়, অ্যানোডে O2", "Ag deposits at the cathode, O2 at the anode"),
}


def _rec_galvanic(text):
    t = normalize(to_ascii_digits(text)); low = t.lower()
    if has(text, "তড়িৎ বিশ্লেষণ", "electrolysis", "ক্যাথোডে কী", "অ্যানোডে কী", "cathode", "anode") \
            and not has(text, "গ্যালভানিক", "galvanic", "তড়িৎ রাসায়নিক কোষ", "electrochemical cell", "ড্যানিয়েল", "daniel"):
        for f in ELECTROLYSIS:
            if f in t:
                return {"mode": "electrolysis", "formula": f}
        if has(text, "তড়িৎ বিশ্লেষণ", "electrolysis"):
            return None
    if not has(text, "গ্যালভানিক", "galvanic", "তড়িৎ রাসায়নিক কোষ", "electrochemical cell", "ড্যানিয়েল", "daniel",
               "অ্যানোড", "ক্যাথোড", "anode", "cathode"):
        return None
    metals = []
    for name, sym in sorted(NAMES.items(), key=lambda x: -len(x[0])):
        if name in low and sym in METALS and sym in ACTIVITY and sym not in metals:
            metals.append(sym)
    for sym in ACTIVITY:
        if sym in METALS and re.search(rf"(?<![A-Za-z]){sym}(?![a-z])", t) and sym not in metals:
            metals.append(sym)
    return {"mode": "galvanic", "metals": metals[:2]} if len(metals) >= 2 else None


def _solve_galvanic(p):
    if p["mode"] == "electrolysis":
        bn_name, en_name, bn_prod, en_prod = ELECTROLYSIS[p["formula"]]
        steps = [Step(bn(f"{bn_name} এর তড়িৎ বিশ্লেষণে ধনাত্মক আয়ন ক্যাথোডে (ঋণাত্মক তড়িৎদ্বার) যায়, ঋণাত্মক আয়ন অ্যানোডে।"),
                      f"In electrolysis of {en_name}, positive ions move to the cathode, negative ions to the anode."),
                 Step(bn(f"উৎপাদ: {bn_prod}।"), f"Products: {en_prod}.")]
        return Result("chem_galvanic", en_prod, bn(bn_prod), steps,
                      "ক্যাথোডে বিজারণ, অ্যানোডে জারণ — মনে রাখো।", "Reduction at the cathode, oxidation at the anode.",
                      en_prod, {"subject": CHEM})
    m1, m2 = p["metals"]
    if m1 == m2:
        a_en = "Same metal on both sides - no galvanic cell, no electron flow."
        return Result("chem_galvanic", a_en, "দুই পাশে একই ধাতু — গ্যালভানিক কোষ হবে না, ইলেকট্রন প্রবাহও হবে না।",
                      [Step("দুটি ভিন্ন ধাতু লাগে, যাতে একটি অন্যটির চেয়ে বেশি সক্রিয় হয়।",
                            "Two different metals are needed, one more reactive than the other.")],
                      "সক্রিয়তার পার্থক্যই কোষের প্রাণ।", "The reactivity difference drives the cell.",
                      None, {"subject": CHEM})
    anode, cathode = sorted([m1, m2], key=lambda m: ACTIVITY.index(m))
    aq = CATIONS.get(anode, 2); cq = CATIONS.get(cathode, 2)
    notation = f"{anode}|{anode}{aq if aq > 1 else ''}+‖{cathode}{cq if cq > 1 else ''}+|{cathode}"
    steps = [Step(bn(f"{anode} সক্রিয়তা সিরিজে {cathode} এর উপরে — বেশি সক্রিয় ধাতুই অ্যানোড হয়।"),
                  f"{anode} is above {cathode} in the reactivity series - the more reactive metal is the anode."),
             Step(bn(f"অ্যানোডে জারণ: {anode} → {anode}{aq if aq > 1 else ''}+ + {aq}e-"),
                  f"At the anode (oxidation): {anode} -> {anode}{aq if aq > 1 else ''}+ + {aq}e-"),
             Step(bn(f"ক্যাথোডে বিজারণ: {cathode}{cq if cq > 1 else ''}+ + {cq}e- → {cathode}"),
                  f"At the cathode (reduction): {cathode}{cq if cq > 1 else ''}+ + {cq}e- -> {cathode}"),
             Step(bn(f"ইলেকট্রন বাইরের তার দিয়ে {anode} থেকে {cathode} এর দিকে যায়। কোষ সংকেত: {notation}"),
                  f"Electrons flow through the wire from {anode} to {cathode}. Cell notation: {notation}")]
    a_en = f"Anode: {anode}, Cathode: {cathode} ({notation})"
    return Result("chem_galvanic", a_en, bn(f"অ্যানোড: {anode}, ক্যাথোড: {cathode} ({notation})"), steps,
                  "বেশি সক্রিয় ধাতু = অ্যানোড, সেখানে জারণ হয়।", "More reactive metal = anode, oxidation happens there.",
                  notation, {"subject": CHEM})


register(Solver("chem_galvanic", 8, "গ্যালভানিক কোষ ও তড়িৎ বিশ্লেষণের উৎপাদ", "Galvanic cell and electrolysis products",
                {"mode": "galvanic|electrolysis", "metals": "two metals", "formula": "electrolyte"},
                _rec_galvanic, _solve_galvanic,
                ["Zn ও Cu দিয়ে গ্যালভানিক কোষে অ্যানোড কোনটি?", "CuSO4 দ্রবণের তড়িৎ বিশ্লেষণে ক্যাথোডে কী জমা হয়?"], CHEM))
