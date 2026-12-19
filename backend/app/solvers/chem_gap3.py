"""Chemistry gap batch 3: remaining taxonomy GAP/partial types.

Qualitative hydrolysis, reaction-rate factors, Le Chatelier shifts, hazard
symbols, separation methods, heating-curve plateaus, isotope reverse %,
group/family lookup, ppm/% solution, exo/endothermic ID, nuclear decay,
strong/weak classification, pH dilution, extraction method, polymer
monomer lookup, physical vs chemical change (extended).
Rule/table based only; unknown cases decline honestly, never invent.
"""
import re

from ..textutil import to_ascii_digits
from .base import Result, Solver, Step, register
from .chemistry import CHEM, ELEMENTS, SUB, bn, formulas_in, parse_formula
from .science import fmt, has, normalize


def _t(text):
    return normalize(to_ascii_digits(text)).translate(SUB)


def _res(tid, en, bn_, steps, hint_bn, hint_en, value=None):
    return Result(tid, en, bn(bn_), steps, hint_bn, hint_en, value, {"subject": CHEM})


def _nums(t):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", t)]


# ---------------------------------------------------------------- hydrolysis
# salt -> (nature_en, nature_bn, why_en, why_bn, parent acid/base strength)
_STRONG_ACID_ANIONS = {"Cl", "Br", "I", "NO3", "SO4", "ClO4"}
_WEAK_ACID_ANIONS = {"CO3", "HCO3", "CH3COO", "CN", "S", "PO4", "NO2", "F"}
_STRONG_BASE_CATIONS = {"Na", "K", "Li", "Ca", "Ba", "Sr"}
_WEAK_BASE_CATIONS = {"NH4", "Cu", "Zn", "Fe", "Al", "Pb", "Ag"}
_SALT_RE = re.compile(r"\b(Na|K|Li|Ca|Ba|Sr|NH4|Cu|Zn|Fe|Al|Pb|Ag|Mg)\d*"
                      r"(\(?(?:CO3|HCO3|CH3COO|SO4|NO3|PO4|Cl|Br|I|S|CN|NO2|F)\)?\d*)\b")


def _rec_hydrolysis(text):
    t = _t(text)
    if not has(text, "জলীয় দ্রবণ", "দ্রবণ অম্লীয়", "দ্রবণ ক্ষারীয়", "দ্রবীভূত করলে দ্রবণ",
               "আর্দ্র বিশ্লেষণ", "hydrolysis", "solution acidic", "solution alkaline",
               "solution basic", "dissolved in water", "পানিতে দ্রবীভূত", "drobone",
               "অম্লীয় হবে নাকি", "ক্ষারীয় হবে নাকি", "acidic or alkaline", "acidic or basic"):
        return None
    # a mass plus a volume, or a concentration ask, is a molarity sum - not hydrolysis
    if has(text, "ঘনমাত্রা", "মোলারিটি", "molarity", "concentration", "মোলার"):
        return None
    if re.search(r"\d\s*(?:g|mg|kg|গ্রাম)\b", t, re.I) and re.search(r"\d\s*(?:ml|mL|L|লিটার|মিলিলিটার)\b", t):
        return None
    # acetate-first writing: CH3COONa / CH3COONH4
    m = re.search(r"CH3COO(NH4|Na|K|Ca|Cu|Zn|Fe|Al|Pb|Ag)\d*", t)
    if m:
        return {"cation": m.group(1), "anion": "CH3COO", "salt": m.group(0)}
    m = _SALT_RE.search(t)
    if not m:
        return None
    salt = m.group(0)
    anion = next((a for a in sorted(_STRONG_ACID_ANIONS | _WEAK_ACID_ANIONS, key=len, reverse=True)
                  if a in salt), m.group(2))
    return {"cation": m.group(1), "anion": anion, "salt": salt}


def _solve_hydrolysis(p):
    cat, an, salt = p["cation"], p["anion"], p["salt"]
    strong_acid = an in _STRONG_ACID_ANIONS
    weak_acid = an in _WEAK_ACID_ANIONS
    strong_base = cat in _STRONG_BASE_CATIONS
    weak_base = cat in _WEAK_BASE_CATIONS
    if strong_base and weak_acid:
        en, b, why_en, why_bn = ("alkaline (basic)", "ক্ষারীয়",
            f"{salt} comes from a strong base and a weak acid; the anion hydrolyses, producing OH- ions, so pH > 7.",
            f"{salt} শক্তিশালী ক্ষার ও দুর্বল এসিড থেকে এসেছে; অ্যানায়ন আর্দ্র বিশ্লেষিত হয়ে OH- তৈরি করে, তাই pH > 7।")
    elif weak_base and strong_acid:
        en, b, why_en, why_bn = ("acidic", "অম্লীয়",
            f"{salt} comes from a weak base and a strong acid; the cation hydrolyses, producing H+ ions, so pH < 7.",
            f"{salt} দুর্বল ক্ষার ও শক্তিশালী এসিড থেকে এসেছে; ক্যাটায়ন আর্দ্র বিশ্লেষিত হয়ে H+ তৈরি করে, তাই pH < 7।")
    elif strong_base and strong_acid:
        en, b, why_en, why_bn = ("neutral", "নিরপেক্ষ",
            f"{salt} comes from a strong acid and a strong base; neither ion hydrolyses appreciably, so pH = 7.",
            f"{salt} শক্তিশালী এসিড ও শক্তিশালী ক্ষার থেকে এসেছে; কোনো আয়নই তেমন আর্দ্র বিশ্লেষিত হয় না, তাই pH = 7।")
    elif weak_base and weak_acid:
        en, b, why_en, why_bn = ("depends on relative strengths (often near neutral)", "আপেক্ষিক শক্তির উপর নির্ভর করে (প্রায়ই নিরপেক্ষের কাছাকাছি)",
            f"{salt} comes from a weak acid and a weak base; both ions hydrolyse, so the nature depends on which is relatively stronger. At SSC level, state this rather than guessing.",
            f"{salt} দুর্বল এসিড ও দুর্বল ক্ষার থেকে এসেছে; দুই আয়নই আর্দ্র বিশ্লেষিত হয়, তাই প্রকৃতি আপেক্ষিক শক্তির উপর নির্ভর করে। SSC পর্যায়ে অনুমান না করে এটাই বলো।")
    else:
        return _res("chem_hydrolysis", "I cannot classify this salt's solution from my rules - I will not guess.",
                    "আমার নিয়মে এই লবণের দ্রবণের প্রকৃতি নিশ্চিত বলতে পারছি না — অনুমান করব না।",
                    [Step("লবণটি কোন এসিড ও কোন ক্ষার থেকে এসেছে তা আগে বের করো।",
                          "First find which acid and base the salt came from.")],
                    "শক্তিশালী এসিড/ক্ষার চেনো।", "Identify strong acid/base.", None)
    return _res("chem_hydrolysis", f"{salt} solution is {en}", f"{salt} এর দ্রবণ {b}",
                [Step(why_bn, why_en)],
                "লবণ = কোন এসিড + কোন ক্ষার? শক্তিশালী পক্ষই দ্রবণের প্রকৃতি ঠিক করে।",
                "Salt = which acid + which base? The stronger side decides.", en)


register(Solver("chem_hydrolysis", 9, "লবণের দ্রবণের প্রকৃতি (আর্দ্র বিশ্লেষণ)",
                "Salt solution nature by hydrolysis", {"salt": "salt formula"},
                _rec_hydrolysis, _solve_hydrolysis,
                ["Na2CO3 দ্রবণ ক্ষারীয় নাকি অম্লীয়? কেন?",
                 "NH4Cl পানিতে দ্রবীভূত করলে দ্রবণ অম্লীয় হবে নাকি ক্ষারীয়?",
                 "Is NaCl solution acidic or alkaline?"], CHEM))


# ---------------------------------------------------------------- rate factors
_RATE = [
    (("তাপমাত্রা", "temperature", "tapmatra", "গরম করলে"),
     "Rate increases with temperature: particles move faster, collide more often and with more energy, so more collisions exceed the activation energy.",
     "তাপমাত্রা বাড়ালে হার বাড়ে: কণা দ্রুত চলে, সংঘর্ষ বেশি ও শক্তিশালী হয়, বেশি সংঘর্ষ সক্রিয়ণ শক্তি অতিক্রম করে।"),
    (("ঘনমাত্রা", "concentration", "ghonmatra"),
     "Rate increases with concentration: more particles per volume means more frequent collisions.",
     "ঘনমাত্রা বাড়ালে হার বাড়ে: একক আয়তনে কণা বেশি, সংঘর্ষ ঘন ঘন হয়।"),
    (("চাপ", "pressure", "chap barale"),
     "For gases, higher pressure pushes particles closer, so collisions are more frequent and rate increases.",
     "গ্যাসের ক্ষেত্রে চাপ বাড়ালে কণা কাছাকাছি আসে, সংঘর্ষ বাড়ে, হার বাড়ে।"),
    (("পৃষ্ঠতল", "surface area", "গুঁড়া", "powder", "chhoto tukra"),
     "Rate increases with surface area: powder/small pieces expose more particles to collide.",
     "পৃষ্ঠতলের ক্ষেত্রফল বাড়ালে (গুঁড়া করলে) হার বাড়ে: বেশি কণা সংঘর্ষে অংশ নিতে পারে।"),
    (("প্রভাবক", "catalyst", "probhabok", "অনুঘটক"),
     "A catalyst speeds up the reaction by providing a path with lower activation energy; it is not used up.",
     "প্রভাবক কম সক্রিয়ণ শক্তির পথ দিয়ে হার বাড়ায়; নিজে শেষ হয়ে যায় না।"),
    (("আলো", "light", "alo"),
     "Some reactions (e.g. photosynthesis, H2+Cl2) need light energy; more light can increase their rate.",
     "কিছু বিক্রিয়ায় (সালোকসংশ্লেষণ, H2+Cl2) আলোর শক্তি লাগে; আলো বাড়ালে হার বাড়তে পারে।"),
]


def _rec_rate(text):
    if not has(text, "বিক্রিয়ার হার", "হার কেন", "হার বাড়ে", "হার কমে", "rate of reaction",
               "reaction rate", "har bare", "har kome"):
        return None
    return {"text": text}


def _solve_rate(p):
    hits = [(en, b) for cues, en, b in _RATE if has(p["text"], *cues)]
    if not hits:
        hits = [(en, b) for _, en, b in _RATE[:5]]
        en = "Factors affecting reaction rate: temperature, concentration, pressure (gases), surface area, catalyst."
        b = "বিক্রিয়ার হারের নিয়ামক: তাপমাত্রা, ঘনমাত্রা, চাপ (গ্যাসে), পৃষ্ঠতলের ক্ষেত্রফল, প্রভাবক।"
    else:
        en, b = hits[0]
    return _res("chem_rate_factors", en, b,
                [Step(b, en),
                 Step("মূল কথা: সংঘর্ষের হার ও সক্রিয়ণ শক্তি অতিক্রম করা সংঘর্ষের সংখ্যা।",
                      "Core idea: collision frequency and how many collisions beat the activation energy.")],
                "সংঘর্ষ তত্ত্ব দিয়ে ভাবো।", "Think collision theory.", en)


register(Solver("chem_rate_factors", 7, "বিক্রিয়ার হারের নিয়ামক", "Factors affecting reaction rate",
                {"factor": "temperature/concentration/pressure/surface/catalyst"},
                _rec_rate, _solve_rate,
                ["তাপমাত্রা বাড়ালে বিক্রিয়ার হার কেন বাড়ে?",
                 "How does a catalyst affect the rate of reaction?"], CHEM))


# ---------------------------------------------------------------- Le Chatelier
def _gas_moles(side):
    total = 0
    for part in side.split("+"):
        part = part.strip()
        m = re.match(r"(\d*)\s*([A-Z][A-Za-z0-9()]*)", part)
        if not m:
            continue
        formula = m.group(2)
        # school-level gases; solids/liquids in curated set excluded
        if formula in ("CaCO3", "CaO", "C", "S", "NaCl"):
            continue
        total += int(m.group(1) or 1)
    return total


def _rec_lechatelier(text):
    t = _t(text)
    if not has(text, "সাম্য", "le chatelier", "equilibrium", "samyo", "সাম্যাবস্থা") and not (
            re.search(r"⇌|⇋|<=>", t) and has(text, "pressure", "temperature", "চাপ", "তাপ", "heat", "concentration",
                                              "ঘনমাত্রা", "catalyst", "প্রভাবক")):
        return None
    if not re.search(r"⇌|<->|↔|=", t):
        return None
    return {"text": text, "t": t}


def _solve_lechatelier(p):
    t = p["t"]
    m = re.search(r"(.+?)(?:⇌|<->|↔|=)(.+?)(?:\s+(?:বিক্রিয়ায়|তাপ|চাপ|ঘনমাত্রা|সাম্য|in|if|when)|$)", t)
    left = m.group(1) if m else ""
    right = m.group(2) if m else ""
    # strip leading prose before first formula-ish token
    left = re.sub(r"^[^A-Z0-9]*", "", left)
    right = re.split(r"\s+(?![A-Z0-9+])", right)[0]
    gl, gr = _gas_moles(left), _gas_moles(right)
    exo = has(p["text"], "তাপোৎপাদী", "exothermic", "ΔH = -", "ΔH=-", "তাপ নির্গত")
    endo = has(p["text"], "তাপহারী", "endothermic", "ΔH = +", "ΔH=+", "তাপ শোষণ")
    # "+ heat" written into the equation: on the product side = exothermic
    if not (exo or endo) and m:
        if re.search(r"(?:\+\s*(?:heat|তাপ)\b)", m.group(2)) or re.search(r"\+\s*(?:heat|তাপ)\s*$", right):
            exo = True
        elif re.search(r"\+\s*(?:heat|তাপ)\b", m.group(1)):
            endo = True
    # known school equilibria heat sign if not stated
    if "NH3" in t and "N2" in t:
        exo = True
    if "CaCO3" in t:
        endo = True
    if has(p["text"], "চাপ বাড়ালে", "চাপ বৃদ্ধি", "pressure increase", "pressure is increased",
           "increase the pressure", "pressure is raised", "chap barale"):
        if gl == gr:
            en = f"Pressure change has no effect: gas moles are equal on both sides ({gl} = {gr})."
            b = f"চাপ বদলালে সাম্য সরবে না: দুই পাশে গ্যাসের মোল সমান ({gl} = {gr})।"
        elif gr < gl:
            en = f"Equilibrium shifts right (forward): pressure favours fewer gas moles ({gl} → {gr})."
            b = f"সাম্য ডানদিকে (সম্মুখ দিকে) সরবে: চাপ কম গ্যাস-মোলের দিকে ঠেলে ({gl} → {gr})।"
        else:
            en = f"Equilibrium shifts left (backward): pressure favours fewer gas moles ({gr} → {gl})."
            b = f"সাম্য বামদিকে (পশ্চাৎ দিকে) সরবে: চাপ কম গ্যাস-মোলের দিকে ঠেলে ({gr} → {gl})।"
    elif has(p["text"], "চাপ কমালে", "pressure decrease", "pressure is decreased", "decrease the pressure",
             "pressure is lowered"):
        if gl == gr:
            en = "Pressure change has no effect: equal gas moles both sides."
            b = "চাপ বদলালে সাম্য সরবে না: দুই পাশে গ্যাসের মোল সমান।"
        elif gr > gl:
            en = f"Equilibrium shifts right: lower pressure favours more gas moles ({gl} → {gr})."
            b = f"সাম্য ডানদিকে সরবে: কম চাপ বেশি গ্যাস-মোলের দিকে ঠেলে ({gl} → {gr})।"
        else:
            en = f"Equilibrium shifts left: lower pressure favours more gas moles ({gr} → {gl})."
            b = f"সাম্য বামদিকে সরবে: কম চাপ বেশি গ্যাস-মোলের দিকে ঠেলে ({gr} → {gl})।"
    elif has(p["text"], "তাপ দিলে", "তাপমাত্রা বাড়ালে", "তাপমাত্রা বৃদ্ধি", "temperature increase",
             "temperature is increased", "temperature is raised", "increase the temperature",
             "raise the temperature", "heated", "tap dile"):
        if endo:
            en = "Equilibrium shifts right: the forward reaction absorbs heat (endothermic), so heating favours products."
            b = "সাম্য ডানদিকে সরবে: সম্মুখ বিক্রিয়া তাপ শোষণ করে (তাপহারী), তাই তাপ দিলে উৎপাদ বাড়ে।"
        elif exo:
            en = "Equilibrium shifts left: the forward reaction releases heat (exothermic), so heating favours reactants."
            b = "সাম্য বামদিকে সরবে: সম্মুখ বিক্রিয়া তাপ ছাড়ে (তাপোৎপাদী), তাই তাপ দিলে বিক্রিয়ক বাড়ে।"
        else:
            en = "I need to know whether the forward reaction is exothermic or endothermic to predict the temperature shift - I will not guess."
            b = "তাপের প্রভাব বলতে সম্মুখ বিক্রিয়া তাপোৎপাদী নাকি তাপহারী জানতে হবে — অনুমান করব না।"
    elif has(p["text"], "ঠান্ডা করলে", "তাপমাত্রা কমালে", "তাপমাত্রা হ্রাস", "cooled", "temperature decrease",
             "temperature is decreased", "temperature is lowered", "decrease the temperature",
             "lower the temperature"):
        if exo:
            en = "Equilibrium shifts right: cooling favours the exothermic forward reaction."
            b = "সাম্য ডানদিকে সরবে: ঠান্ডা করলে তাপোৎপাদী সম্মুখ বিক্রিয়া সুবিধা পায়।"
        elif endo:
            en = "Equilibrium shifts left: cooling disfavours the endothermic forward reaction."
            b = "সাম্য বামদিকে সরবে: ঠান্ডা করলে তাপহারী সম্মুখ বিক্রিয়া বাধা পায়।"
        else:
            en = "I need the heat sign (exothermic/endothermic) to predict this - I will not guess."
            b = "তাপোৎপাদী/তাপহারী না জানলে বলতে পারব না — অনুমান করব না।"
    elif has(p["text"], "ঘনমাত্রা বাড়ালে", "concentration increase", "যোগ করলে", "added"):
        en = "Adding a reactant shifts equilibrium right (towards products); adding a product shifts it left. The system opposes the change."
        b = "বিক্রিয়ক যোগ করলে সাম্য ডানদিকে (উৎপাদের দিকে), উৎপাদ যোগ করলে বামদিকে সরবে। সিস্টেম পরিবর্তনের বিরোধিতা করে।"
    elif has(p["text"], "সরিয়ে নিলে", "removed", "অপসারণ"):
        en = "Removing a product shifts equilibrium right; removing a reactant shifts it left."
        b = "উৎপাদ সরিয়ে নিলে সাম্য ডানদিকে, বিক্রিয়ক সরিয়ে নিলে বামদিকে সরবে।"
    elif has(p["text"], "প্রভাবক", "catalyst"):
        en = "A catalyst does not shift equilibrium; it only reaches equilibrium faster."
        b = "প্রভাবক সাম্য সরায় না; শুধু দ্রুত সাম্যাবস্থায় পৌঁছায়।"
    else:
        en = "Le Chatelier: the equilibrium shifts to oppose the change - pressure favours fewer gas moles, heating favours the endothermic direction."
        b = "লা-শাতেলিয়ের নীতি: সাম্য পরিবর্তনের বিরোধিতা করে সরে — চাপে কম গ্যাস-মোলের দিকে, তাপে তাপহারী দিকে।"
    return _res("chem_le_chatelier", en, b, [Step(b, en)],
                "পরিবর্তনের বিরোধিতা — এটাই মূল নীতি।", "Oppose the change - that is the principle.", en)


register(Solver("chem_le_chatelier", 7, "লা-শাতেলিয়ের নীতি: সাম্যের সরণ",
                "Le Chatelier equilibrium shift", {"equation": "reversible equation", "change": "T/P/concentration"},
                _rec_lechatelier, _solve_lechatelier,
                ["N2 + 3H2 ⇌ 2NH3 বিক্রিয়ায় চাপ বাড়ালে সাম্য কোন দিকে যাবে?",
                 "CaCO3 ⇌ CaO + CO2 তাপ দিলে সাম্য কোন দিকে সরবে?"], CHEM))


# ---------------------------------------------------------------- hazard symbols
_HAZARD = [
    (("খুলি", "skull", "বিষাক্ত", "toxic"), "Toxic / very toxic", "বিষাক্ত",
     "Can cause serious harm or death if swallowed, inhaled or absorbed. Wear gloves, never taste, wash hands.",
     "গিললে, শ্বাসে গেলে বা ত্বকে লাগলে মারাত্মক ক্ষতি/মৃত্যু হতে পারে। গ্লাভস পরো, মুখে দিও না, হাত ধোও।"),
    (("আগুন", "শিখা", "flammable", "দাহ্য"), "Flammable", "দাহ্য",
     "Catches fire easily. Keep away from flames and heat.",
     "সহজে আগুন ধরে। আগুন ও তাপ থেকে দূরে রাখো।"),
    (("ক্ষয়কারক", "corrosive", "ক্ষারীয় ক্ষয়"), "Corrosive", "ক্ষয়কারক",
     "Destroys skin/eyes and materials. Wear eye protection and gloves.",
     "ত্বক/চোখ ও বস্তু ক্ষয় করে। চোখের সুরক্ষা ও গ্লাভস পরো।"),
    (("বিস্ফোরক", "explosive"), "Explosive", "বিস্ফোরক",
     "Can explode with heat, shock or friction. Handle in tiny amounts only as instructed.",
     "তাপ, আঘাত বা ঘর্ষণে বিস্ফোরিত হতে পারে। নির্দেশ ছাড়া নাড়াচাড়া করো না।"),
    (("জারণকারক", "oxidising", "oxidizing", "oxidiser"), "Oxidising", "জারণকারক",
     "Makes other things burn more fiercely. Keep away from flammables.",
     "অন্য বস্তুর দহন তীব্র করে। দাহ্য বস্তু থেকে দূরে রাখো।"),
    (("পরিবেশ", "environment", "গাছ মাছ", "মরা গাছ"), "Hazardous to environment", "পরিবেশের জন্য ক্ষতিকর",
     "Harms aquatic life/environment. Do not pour into drains or ponds.",
     "জলজ প্রাণী/পরিবেশের ক্ষতি করে। ড্রেন বা পুকুরে ফেলো না।"),
    (("উত্তেজক", "irritant", "বিস্ময় চিহ্ন", "exclamation"), "Irritant / health hazard", "উত্তেজক / স্বাস্থ্য ঝুঁকি",
     "Irritates skin, eyes or breathing. Avoid contact and inhaling.",
     "ত্বক, চোখ বা শ্বাসে জ্বালা করে। সংস্পর্শ ও শ্বাস এড়াও।"),
    (("গ্যাস সিলিন্ডার", "gas cylinder", "চাপে গ্যাস"), "Gas under pressure", "চাপে থাকা গ্যাস",
     "Pressurised container may explode if heated. Keep cool, secure cylinder.",
     "তাপে সিলিন্ডার বিস্ফোরিত হতে পারে। ঠান্ডা ও সুরক্ষিত রাখো।"),
]


def _rec_hazard(text):
    if not has(text, "hazard", "বিপদ চিহ্ন", "সতর্কতা চিহ্ন", "symbol মানে", "চিহ্ন মানে", "চিহ্নটি"):
        return None
    for cues, *_ in _HAZARD:
        if has(text, *cues):
            return {"cues": cues}
    return None


def _solve_hazard(p):
    for cues, en_n, bn_n, en, b in _HAZARD:
        if cues == p["cues"]:
            return _res("chem_hazard_symbol", f"{en_n}: {en}", f"{bn_n}: {b}",
                        [Step(b, en)], "চিহ্ন দেখে সতর্কতা নাও।", "Read the symbol, take the precaution.", en_n)
    return None


register(Solver("chem_hazard_symbol", 1, "বিপদ/সতর্কতা চিহ্নের অর্থ", "Hazard symbol meaning",
                {"symbol": "symbol description"}, _rec_hazard, _solve_hazard,
                ["খুলির চিহ্ন (skull and crossbones) hazard symbol মানে কী?",
                 "What does the flammable hazard symbol mean?"], CHEM))


# ---------------------------------------------------------------- separation
_SEP = [
    (("কর্পূর", "camphor", "ন্যাপথালিন", "naphthalene", "আয়োডিন", "iodine", "অ্যামোনিয়াম ক্লোরাইড", "ammonium chloride"),
     "Sublimation (ঊর্ধ্বপাতন)", "ঊর্ধ্বপাতন",
     "The substance sublimes (solid → vapour directly) on heating and condenses on a cool surface; sand/impurity stays behind.",
     "তাপে পদার্থটি সরাসরি বাষ্প হয় (ঊর্ধ্বপাতন) ও ঠান্ডা পৃষ্ঠে জমে; বালি/অপদ্রব্য পড়ে থাকে।"),
    (("বালি ও লবণ", "লবণ ও বালি", "sand and salt", "salt and sand"),
     "Dissolve in water, filter off sand, evaporate/crystallise the salt solution",
     "পানিতে গুলিয়ে ছেঁকে বালি আলাদা, তারপর বাষ্পীভবন/কেলাসনে লবণ",
     "Salt dissolves, sand does not: filter, then evaporate water to get salt crystals.",
     "লবণ পানিতে গলে, বালি গলে না: ছেঁকে নাও, তারপর পানি বাষ্পীভূত করে লবণের কেলাস পাও।"),
    (("তেল ও পানি", "oil and water", "পানি ও তেল"),
     "Separating funnel (পৃথকীকরণ ফানেল)", "পৃথকীকরণ ফানেল",
     "Immiscible liquids form layers; run off the lower layer through the funnel tap.",
     "অমিশ্রণীয় তরল স্তর তৈরি করে; ফানেলের নল দিয়ে নিচের স্তর বের করে নাও।"),
    (("অ্যালকোহল ও পানি", "alcohol and water", "ইথানল ও পানি", "ethanol and water", "স্ফুটনাঙ্কের পার্থক্য"),
     "Fractional distillation (আংশিক পাতন)", "আংশিক পাতন",
     "Miscible liquids with different boiling points separate by fractional distillation (ethanol 78°C before water 100°C).",
     "ভিন্ন স্ফুটনাঙ্কের মিশ্রণীয় তরল আংশিক পাতনে আলাদা হয় (ইথানল 78°C আগে, পানি 100°C)।"),
    (("চক গুঁড়া ও পানি", "chalk and water", "অদ্রবণীয় কঠিন", "insoluble solid"),
     "Filtration (ছাঁকন/পরিস্রাবণ)", "ছাঁকন (পরিস্রাবণ)",
     "Insoluble solid stays on filter paper; liquid passes through.",
     "অদ্রবণীয় কঠিন ছাঁকন কাগজে আটকে থাকে; তরল পার হয়ে যায়।"),
    (("লোহার গুঁড়া", "iron filings", "চুম্বক", "magnet"),
     "Magnetic separation (চুম্বক দিয়ে)", "চুম্বকীয় পৃথকীকরণ",
     "Iron is magnetic; a magnet pulls it out of the mixture.",
     "লোহা চুম্বকীয়; চুম্বক দিয়ে মিশ্রণ থেকে টেনে আলাদা করা যায়।"),
    (("রঙ", "dye", "কালি", "ink", "ক্রোমাটোগ্রাফি", "chromatography"),
     "Paper chromatography (কাগজ ক্রোমাটোগ্রাফি)", "কাগজ ক্রোমাটোগ্রাফি",
     "Components travel at different speeds with the solvent on paper and separate into bands.",
     "উপাদানগুলো দ্রাবকের সাথে কাগজে ভিন্ন গতিতে ওঠে ও আলাদা ব্যান্ড তৈরি করে।"),
    (("লবণ পানি থেকে", "salt from seawater", "সমুদ্রের পানি", "seawater", "salt water", "saltwater",
      "লবণাক্ত পানি", "লবণ-পানি", "salt solution"),
     "Evaporation/crystallisation (বাষ্পীভবন/কেলাসন)", "বাষ্পীভবন/কেলাসন",
     "Evaporate the water; dissolved salt crystallises out.",
     "পানি বাষ্পীভূত করলে দ্রবীভূত লবণ কেলাস আকারে পড়ে।"),
]


def _rec_separation(text):
    if not has(text, "আলাদা কর", "পৃথক কর", "separat", "alada kor", "আলাদা করার পদ্ধতি"):
        return None
    for cues, *_ in _SEP:
        if has(text, *cues):
            return {"cues": cues}
    return None


def _solve_separation(p):
    for cues, en_n, bn_n, en, b in _SEP:
        if cues == p["cues"]:
            return _res("chem_separation", en_n, bn_n, [Step(b, en)],
                        "ধর্মের পার্থক্য খুঁজো: দ্রাব্যতা, স্ফুটনাঙ্ক, চুম্বকত্ব।",
                        "Find a property difference: solubility, boiling point, magnetism.", en_n)
    return None


register(Solver("chem_separation", 2, "মিশ্রণ পৃথকীকরণের পদ্ধতি", "Separation method for a mixture",
                {"mixture": "components"}, _rec_separation, _solve_separation,
                ["কর্পূর ও বালি আলাদা করতে কোন পদ্ধতি ব্যবহার করবে?",
                 "How to separate oil and water?"], CHEM))


# ---------------------------------------------------------------- heating curve
def _rec_heating_curve(text):
    if not has(text, "heating curve", "তাপন লেখ", "plateau", "সমতল অংশ", "লেখচিত্রে গলন", "curve এ"):
        return None
    ns = _nums(_t(text))
    if not ns:
        return None
    kind = "melting" if has(text, "গলনাঙ্ক", "melting") else "boiling" if has(text, "স্ফুটনাঙ্ক", "boiling") else "plateau"
    return {"temp": ns[0], "kind": kind}


def _solve_heating_curve(p):
    name_en = {"melting": "melting point", "boiling": "boiling point", "plateau": "phase-change temperature"}[p["kind"]]
    name_bn = {"melting": "গলনাঙ্ক", "boiling": "স্ফুটনাঙ্ক", "plateau": "অবস্থা পরিবর্তনের তাপমাত্রা"}[p["kind"]]
    return _res("chem_heating_curve", f"{name_en} = {fmt(p['temp'])}°C", f"{name_bn} = {fmt(p['temp'])}°C",
                [Step("লেখের সমতল (plateau) অংশে তাপমাত্রা বাড়ে না — তাপ অবস্থা বদলাতে খরচ হয়; সেই তাপমাত্রাই গলনাঙ্ক/স্ফুটনাঙ্ক।",
                      "On the plateau temperature stays constant - heat goes into changing state; that temperature is the melting/boiling point.")],
                "সমতল অংশ খুঁজো।", "Find the flat part.", p["temp"])


register(Solver("chem_heating_curve", 2, "তাপন লেখ থেকে গলনাঙ্ক/স্ফুটনাঙ্ক",
                "Melting/boiling point from heating curve plateau", {"temp": "plateau temperature"},
                _rec_heating_curve, _solve_heating_curve,
                ["Heating curve এ 0°C এ plateau থাকলে গলনাঙ্ক কত?"], CHEM))


# ---------------------------------------------------------------- isotope reverse
def _rec_isotope_reverse(text):
    if not has(text, "আইসোটোপ", "isotope"):
        return None
    if not has(text, "গড় ভর", "average mass", "average atomic mass", "গড় পারমাণবিক ভর",
               "শতকরা পরিমাণ", "abundance", "gor bhor"):
        return None
    # percentages given and the average asked = the forward sum (chem_isotope)
    if "%" in text or re.search(r"(?:find|calculate|what is)\s+(?:its|the)\s+average", text, re.I) or \
            has(text, "গড় পারমাণবিক ভর কত", "গড় ভর কত", "গড় ভর নির্ণয়"):
        return None
    ns = _nums(_t(text))
    if len(ns) < 3:
        return None
    return {"m1": ns[0], "m2": ns[1], "avg": ns[2]}


def _solve_isotope_reverse(p):
    m1, m2, avg = p["m1"], p["m2"], p["avg"]
    if not (min(m1, m2) <= avg <= max(m1, m2)) or m1 == m2:
        return _res("chem_isotope_reverse",
                    f"Impossible: average {fmt(avg)} must lie between {fmt(m1)} and {fmt(m2)}.",
                    f"অসম্ভব: গড় ভর {fmt(avg)} অবশ্যই {fmt(m1)} ও {fmt(m2)} এর মাঝে থাকবে।",
                    [Step("গড় সবসময় দুই মানের মাঝে থাকে।", "An average always lies between the two values.")],
                    "গড়ের সীমা যাচাই করো।", "Check the average range.", None)
    x = (avg - m2) / (m1 - m2) * 100  # % of m1
    return _res("chem_isotope_reverse",
                f"Isotope {fmt(m1)}: {fmt(x)}%, isotope {fmt(m2)}: {fmt(100 - x)}%",
                f"আইসোটোপ {fmt(m1)}: {fmt(x)}%, আইসোটোপ {fmt(m2)}: {fmt(100 - x)}%",
                [Step(f"ধরি {fmt(m1)} এর শতকরা x: ({fmt(m1)}x + {fmt(m2)}(100−x))/100 = {fmt(avg)} → x = {fmt(x)}%",
                      f"Let % of {fmt(m1)} be x: ({fmt(m1)}x + {fmt(m2)}(100-x))/100 = {fmt(avg)} → x = {fmt(x)}%")],
                "ভারযুক্ত গড়ের সমীকরণ বসাও।", "Set up the weighted-average equation.", x)


register(Solver("chem_isotope_reverse", 3, "গড় ভর থেকে আইসোটোপের শতকরা পরিমাণ",
                "Isotope % abundance from average mass", {"m1": "isotope mass 1", "m2": "mass 2", "avg": "average"},
                _rec_isotope_reverse, _solve_isotope_reverse,
                ["কপারের দুটি আইসোটোপের ভর 63 ও 65, গড় ভর 63.5 হলে শতকরা পরিমাণ কত?"], CHEM))


# ---------------------------------------------------------------- group/family
_FAMILY = {1: ("Alkali metals", "ক্ষার ধাতু"), 2: ("Alkaline earth metals", "মৃৎক্ষার ধাতু"),
           17: ("Halogens", "হ্যালোজেন"), 18: ("Noble gases", "নিষ্ক্রিয় গ্যাস"),
           16: ("Chalcogens", "চালকোজেন"), 15: ("Pnictogens", "পনিকটোজেন")}


def _rec_group_family(text):
    if not has(text, "কোন গ্রুপ", "গ্রুপের মৌল", "পরিবারের নাম", "which group", "family name",
               "kon group", "হ্যালোজেন কিনা", "নিষ্ক্রিয় গ্যাস কিনা"):
        return None
    return {"text": text}


def _solve_group_family(p):
    # find element by symbol or BN/EN name
    t = _t(p["text"])
    found = None
    for sym, data in ELEMENTS.items():
        names = [sym]
        # ELEMENTS values vary; match symbol as word
        if re.search(rf"\b{sym}\b", t):
            found = sym
            break
    bn_names = {"chlorine": "Cl", "sodium": "Na", "potassium": "K", "calcium": "Ca", "magnesium": "Mg", "fluorine": "F", "bromine": "Br", "iodine": "I", "helium": "He", "neon": "Ne", "argon": "Ar", "oxygen": "O", "nitrogen": "N", "carbon": "C", "sulfur": "S", "lithium": "Li", "সোডিয়াম": "Na", "পটাশিয়াম": "K", "পটাসিয়াম": "K", "ক্যালসিয়াম": "Ca", "ম্যাগনেসিয়াম": "Mg",
                "ক্লোরিন": "Cl", "ফ্লোরিন": "F", "ব্রোমিন": "Br", "আয়োডিন": "I",
                "হিলিয়াম": "He", "নিয়ন": "Ne", "আর্গন": "Ar", "অক্সিজেন": "O",
                "নাইট্রোজেন": "N", "কার্বন": "C", "সালফার": "S", "লিথিয়াম": "Li"}
    if not found:
        for name, sym in bn_names.items():
            if name in p["text"] or name in p["text"].lower():
                found = sym
                break
    if not found:
        return _res("chem_group_family", "Tell me the element name or symbol and I will give its group and family.",
                    "মৌলের নাম বা প্রতীক বলো, গ্রুপ ও পরিবার বলে দিচ্ছি।",
                    [Step("যেমন: সোডিয়াম (Na), ক্লোরিন (Cl)।", "For example: sodium (Na), chlorine (Cl).")],
                    "মৌল চেনো।", "Name the element.", None)
    # group from known table (SSC main group)
    groups = {"H": 1, "Li": 1, "Na": 1, "K": 1, "Be": 2, "Mg": 2, "Ca": 2, "Sr": 2, "Ba": 2,
              "B": 13, "Al": 13, "C": 14, "Si": 14, "N": 15, "P": 15, "O": 16, "S": 16,
              "F": 17, "Cl": 17, "Br": 17, "I": 17, "He": 18, "Ne": 18, "Ar": 18, "Kr": 18}
    g = groups.get(found)
    if g is None:
        return _res("chem_group_family",
                    f"{found} is a transition/other-block element; at SSC level group naming focuses on main groups 1, 2, 13-18.",
                    f"{found} অবস্থান্তর/অন্য ব্লকের মৌল; SSC পর্যায়ে প্রধান গ্রুপ 1, 2, 13–18 নিয়েই আলোচনা হয়।",
                    [Step("ইলেকট্রন বিন্যাস থেকে পর্যায়/গ্রুপ বের করা যায়।",
                          "Period/group can be derived from electron configuration.")],
                    "বিন্যাস দেখো।", "Check configuration.", None)
    fam_en, fam_bn = _FAMILY.get(g, ("Main group element", "প্রধান গ্রুপের মৌল"))
    return _res("chem_group_family", f"{found}: Group {g} - {fam_en}",
                f"{found}: গ্রুপ {g} — {fam_bn}",
                [Step(f"যোজ্যতা ইলেকট্রন সংখ্যা থেকে গ্রুপ {g}।", f"Valence electrons place it in group {g}.")],
                "যোজ্যতা ইলেকট্রন গুনো।", "Count valence electrons.", g)


register(Solver("chem_group_family", 4, "মৌলের গ্রুপ ও পরিবার", "Element group and family name",
                {"element": "name or symbol"}, _rec_group_family, _solve_group_family,
                ["সোডিয়াম কোন গ্রুপের মৌল, এর পরিবারের নাম কী?",
                 "Which group is chlorine in?"], CHEM))


# ---------------------------------------------------------------- ppm / % solution
def _find_ppm_molarity(text: str):
    """Detect '<M> M <Formula>' for molarity-to-ppm conversion (ppm = M × MolarMass × 1000)."""
    from .chemistry import COMMON, FORMULA_RE, molar_mass
    t = _t(text)
    mm = re.search(r"(\d+(?:\.\d+)?)\s*M(?![a-z])", t)
    if not mm:
        return None
    M_val = float(mm.group(1))
    # Try chemical formulas in original text (skip single-letter M)
    for m in FORMULA_RE.finditer(t):
        f = m.group(1)
        if f in ("M", "L", "V", "P", "T"):
            continue
        try:
            mw = molar_mass(f)
            if mw > 0:
                return M_val, f, mw
        except Exception:
            continue
    low = t.lower()
    for name, f in COMMON.items():
        if name in low:
            return M_val, f, molar_mass(f)
    return None


def _rec_ppm(text):
    if not has(text, "ppm", "শতকরা দ্রবণ", "% solution", "percent solution"):
        return None
    if "ppm" in text.lower() and _find_ppm_molarity(text):
        return {"text": text, "ns": _nums(_t(text)), "from_molarity": True}
    ns = _nums(_t(text))
    if len(ns) < 2:
        return None
    return {"text": text, "ns": ns}


def _solve_ppm(p):
    t = _t(p["text"]).lower()
    if p.get("from_molarity"):
        found = _find_ppm_molarity(p["text"])
        if found:
            M_val, formula, mw = found
            ppm = M_val * mw * 1000.0
            steps = [
                Step(f"{formula} এর আণবিক ভর M = {fmt(mw)} g/mol", f"Molar mass of {formula}, M = {fmt(mw)} g/mol"),
                Step(f"ppm = মোলারিটি (S) × আণবিক ভর (M) × 1000 = {fmt(M_val)} × {fmt(mw)} × 1000 = {fmt(ppm)} ppm",
                     f"ppm = Molarity × Molar mass × 1000 = {fmt(M_val)} × {fmt(mw)} × 1000 = {fmt(ppm)} ppm"),
            ]
            return _res("chem_ppm_percent", f"{fmt(ppm)} ppm", f"{fmt(ppm)} ppm", steps,
                        "মোলারিটি থেকে ppm বের করার সূত্র: ppm = S × M × 1000।",
                        "From molarity: ppm = S × MolarMass × 1000.", ppm)
    a, b = p["ns"][0], p["ns"][1]
    um = re.search(r"(\d+(?:\.\d+)?)\s*(mg|মিলিগ্রাম|g|গ্রাম)\b", t)
    uv = re.search(r"(\d+(?:\.\d+)?)\s*(ml|মিলিলিটার|l|লিটার|kg|কেজি)\b", t)
    if "ppm" in t and um and uv and um.start() != uv.start():
        mg = float(um.group(1)) * (1 if um.group(2) in ("mg", "মিলিগ্রাম") else 1000)
        litres = float(uv.group(1)) / (1000 if uv.group(2) in ("ml", "মিলিলিটার") else 1)
        if litres > 0:
            ppm = mg / litres
            return _res("chem_ppm_percent", f"{fmt(ppm)} ppm", f"{fmt(ppm)} ppm",
                        [Step(f"ppm = mg/L (পানির জন্য mg/kg একই) = {fmt(mg)} mg / {fmt(litres)} L = {fmt(ppm)} ppm",
                              f"ppm = mg per litre (= mg per kg of water) = {fmt(mg)} mg / {fmt(litres)} L = {fmt(ppm)} ppm")],
                        "ppm মানে প্রতি লিটারে mg।", "ppm means mg per litre.", ppm)
    if "ppm" in t:
        # assume first number mg/L or g/kg style: ppm = mg per litre
        # detect order: volume mentioned with mL/L
        if re.search(rf"{re.escape(fmt(b))}\s*(ml|l|লিটার)", t) or b > a:
            mg, vol_ml = a, b
        else:
            mg, vol_ml = b, a
        ppm = mg / (vol_ml / 1000)
        return _res("chem_ppm_percent", f"{fmt(ppm)} ppm", f"{fmt(ppm)} ppm",
                    [Step(f"ppm = mg/L = {fmt(mg)} mg / {fmt(vol_ml/1000)} L = {fmt(ppm)} ppm",
                          f"ppm = mg per litre = {fmt(mg)} / {fmt(vol_ml/1000)} = {fmt(ppm)} ppm")],
                    "ppm মানে প্রতি লিটারে mg।", "ppm means mg per litre.", ppm)
    pct = a / b * 100
    return _res("chem_ppm_percent", f"{fmt(pct)}% solution", f"{fmt(pct)}% দ্রবণ",
                [Step(f"% = (দ্রাব/দ্রবণ) × 100 = ({fmt(a)}/{fmt(b)}) × 100 = {fmt(pct)}%",
                      f"% = (solute/solution) × 100 = {fmt(pct)}%")],
                "দ্রাব ভাগ দ্রবণ।", "Solute over solution.", pct)


register(Solver("chem_ppm_percent", 6, "ppm ও শতকরা দ্রবণ", "ppm and percent solution",
                {"solute": "mass", "solution": "mass/volume"}, _rec_ppm, _solve_ppm,
                ["500 mL পানিতে 5 mg লবণ থাকলে ppm কত?"], CHEM))


# ---------------------------------------------------------------- exo/endo ID
def _rec_exo_endo(text):
    if not has(text, "তাপোৎপাদী", "তাপহারী", "exothermic", "endothermic", "tapoutpadi", "tapohari"):
        return None
    return {"text": text, "t": _t(text)}


def _solve_exo_endo(p):
    t = p["t"]
    m = re.search(r"ΔH\s*=\s*([-+−]?\s*\d+(?:\.\d+)?)", t)
    if m:
        dh = float(m.group(1).replace("−", "-").replace(" ", ""))
        if dh < 0:
            en, b = "Exothermic (তাপোৎপাদী): ΔH is negative, heat is released to surroundings.", "তাপোৎপাদী: ΔH ঋণাত্মক, তাপ পরিবেশে নির্গত হয়।"
        elif dh > 0:
            en, b = "Endothermic (তাপহারী): ΔH is positive, heat is absorbed from surroundings.", "তাপহারী: ΔH ধনাত্মক, পরিবেশ থেকে তাপ শোষিত হয়।"
        else:
            en, b = "ΔH = 0: no net heat change.", "ΔH = 0: নিট তাপ পরিবর্তন নেই।"
        return _res("chem_exo_endo", en, b, [Step(b, en)], "ΔH এর চিহ্ন দেখো।", "Check ΔH sign.", dh)
    examples = [(("দহন", "combustion", "পোড়া"), "Exothermic", "তাপোৎপাদী"),
                (("সালোকসংশ্লেষণ", "photosynthesis"), "Endothermic", "তাপহারী"),
                (("প্রশমন", "neutralisation", "neutralization"), "Exothermic", "তাপোৎপাদী"),
                (("শ্বসন", "respiration"), "Exothermic", "তাপোৎপাদী"),
                (("বরফ গলা", "melting ice", "বাষ্পীভবন", "evaporation"), "Endothermic", "তাপহারী"),
                (("CaO", "চুনে পানি", "slaking"), "Exothermic", "তাপোৎপাদী")]
    for cues, en_n, bn_n in examples:
        if has(p["text"], *cues):
            return _res("chem_exo_endo", en_n, bn_n,
                        [Step(f"{bn_n} বিক্রিয়া/প্রক্রিয়া।", f"{en_n} reaction/process.")],
                        "তাপ বের হয় নাকি ঢোকে?", "Heat out or heat in?", en_n)
    return _res("chem_exo_endo",
                "Exothermic releases heat (ΔH negative); endothermic absorbs heat (ΔH positive). Tell me the reaction or ΔH.",
                "তাপোৎপাদীতে তাপ নির্গত হয় (ΔH ঋণাত্মক); তাপহারীতে তাপ শোষিত হয় (ΔH ধনাত্মক)। বিক্রিয়া বা ΔH বলো।",
                [Step("চিহ্নই উত্তর।", "The sign is the answer.")],
                "ΔH এর চিহ্ন।", "ΔH sign.", None)


register(Solver("chem_exo_endo", 8, "তাপোৎপাদী/তাপহারী নির্ণয়", "Exothermic/endothermic identification",
                {"dh": "ΔH value or reaction"}, _rec_exo_endo, _solve_exo_endo,
                ["ΔH = -286 kJ/mol হলে বিক্রিয়াটি তাপোৎপাদী নাকি তাপহারী?"], CHEM))


# ---------------------------------------------------------------- nuclear decay
def _rec_nuclear(text):
    if not has(text, "আলফা ক্ষয়", "বিটা ক্ষয়", "alpha decay", "beta decay", "নিউক্লিয় ক্ষয়",
               "radioactive decay", "তেজস্ক্রিয় ক্ষয়"):
        return None
    return {"text": text, "t": _t(text)}


def _solve_nuclear(p):
    t = p["t"]
    from .physics_more import decay_parse, _Z_OF
    got = decay_parse(p["text"])  # raw text: superscript A and subscript Z must not be glued together
    if got:
        Z, A, sym = got
        m = None
    else:
        m = re.search(r"\b([A-Z][a-z]?)-(\d{2,3})\b", t) or re.search(r"\b(\d{2,3})([A-Z][a-z]?)\b", t)
    z_table = {"U": 92, "Th": 90, "Ra": 88, "Rn": 86, "Po": 84, "Pb": 82, "C": 6, "Co": 27, "Sr": 38, "I": 53, "P": 15}
    if got:
        pass
    elif m:
        if m.group(1).isalpha():
            sym, A = m.group(1), int(m.group(2))
        else:
            A, sym = int(m.group(1)), m.group(2)
        Z = z_table.get(sym)
    else:
        ns = [int(x) for x in _nums(t)]
        sym = None
        zm = re.search(r"Z\s*=\s*(\d+)", t); am = re.search(r"A\s*=\s*(\d+)", t)
        if zm and am:
            Z, A = int(zm.group(1)), int(am.group(1))
        elif len(ns) >= 2:
            A, Z = max(ns), min(ns)  # mass number is always the larger
        elif ns:
            A, Z = ns[0], None
        else:
            A, Z = None, None
    if A is None:
        return _res("chem_nuclear_decay", "Tell me the parent nucleus (e.g. U-238) and decay type (alpha/beta).",
                    "মাতৃ নিউক্লিয়াস (যেমন U-238) ও ক্ষয়ের ধরন (আলফা/বিটা) বলো।",
                    [Step("আলফা: A−4, Z−2; বিটা−: A একই, Z+1।", "Alpha: A-4, Z-2; beta-: A same, Z+1.")],
                    "A ও Z এর পরিবর্তন।", "Changes in A and Z.", None)
    if has(p["text"], "আলফা", "alpha"):
        A2, Z2 = A - 4, (Z - 2 if Z else None)
        rule_en, rule_bn = "Alpha particle is ⁴₂He: mass number falls by 4, atomic number by 2.", "আলফা কণা ⁴₂He: ভর সংখ্যা 4 কমে, পারমাণবিক সংখ্যা 2 কমে।"
    elif has(p["text"], "বিটা+", "beta+", "positron", "পজিট্রন"):
        A2, Z2 = A, (Z - 1 if Z else None)
        rule_en, rule_bn = "Beta+ (positron): mass number unchanged, atomic number falls by 1.", "বিটা+ (পজিট্রন): ভর সংখ্যা একই, পারমাণবিক সংখ্যা 1 কমে।"
    else:
        A2, Z2 = A, (Z + 1 if Z else None)
        rule_en, rule_bn = "Beta- particle is an electron: mass number unchanged, atomic number rises by 1 (neutron → proton).", "বিটা− কণা ইলেকট্রন: ভর সংখ্যা একই, পারমাণবিক সংখ্যা 1 বাড়ে (নিউট্রন → প্রোটন)।"
    dsym = next((k for k, v in _Z_OF.items() if v == Z2), None) if Z2 else None
    ans_en = f"Daughter: mass number A = {A2}" + (f", atomic number Z = {Z2}" if Z2 else "") + (f" ({dsym}-{A2})" if dsym else "")
    ans_bn = f"কন্যা নিউক্লিয়াস: ভর সংখ্যা A = {A2}" + (f", পারমাণবিক সংখ্যা Z = {Z2}" if Z2 else "") + (f" ({dsym}-{A2})" if dsym else "")
    return _res("chem_nuclear_decay", ans_en, ans_bn, [Step(rule_bn, rule_en)],
                "A/Z সংরক্ষণ।", "Conservation of A and Z.", A2)


register(Solver("chem_nuclear_decay", 8, "নিউক্লিয় ক্ষয়ে কন্যা নিউক্লিয়াস", "Nuclear decay daughter nucleus",
                {"parent": "e.g. U-238", "decay": "alpha/beta"}, _rec_nuclear, _solve_nuclear,
                ["U-238 আলফা ক্ষয় হলে নতুন মৌলের ভর সংখ্যা ও পারমাণবিক সংখ্যা কত?",
                 "C-14 beta decay daughter?"], CHEM))


# ---------------------------------------------------------------- strong/weak
_STRONG = {"HCl": "strong acid", "HNO3": "strong acid", "H2SO4": "strong acid (first proton)",
           "HBr": "strong acid", "HI": "strong acid", "NaOH": "strong base", "KOH": "strong base",
           "Ca(OH)2": "strong base", "Ba(OH)2": "strong base"}
_WEAK = {"CH3COOH": "weak acid", "H2CO3": "weak acid", "NH4OH": "weak base", "NH3": "weak base",
         "HCOOH": "weak acid", "C6H5COOH": "weak acid", "Al(OH)3": "weak base", "Fe(OH)3": "weak base"}


def _rec_strong_weak(text):
    if not has(text, "শক্তিশালী এসিড", "দুর্বল এসিড", "শক্তিশালী ক্ষার", "দুর্বল ক্ষার",
               "strong acid", "weak acid", "strong base", "weak base", "shoktishali", "durbol"):
        return None
    return {"text": text, "t": _t(text)}


def _solve_strong_weak(p):
    found = []
    for table, label in ((_STRONG, ""), (_WEAK, "")):
        for f, kind in table.items():
            if f in p["t"]:
                found.append(f"{f}: {kind}")
    if not found:
        return _res("chem_strong_weak",
                    "Strong acids (HCl, HNO3, H2SO4) and bases (NaOH, KOH) ionise completely; weak ones (CH3COOH, NH4OH) ionise partially. Name the acid/base.",
                    "শক্তিশালী এসিড (HCl, HNO3, H2SO4) ও ক্ষার (NaOH, KOH) সম্পূর্ণ আয়নিত হয়; দুর্বল (CH3COOH, NH4OH) আংশিক। এসিড/ক্ষারের নাম বলো।",
                    [Step("সম্পূর্ণ আয়নন = শক্তিশালী।", "Complete ionisation = strong.")],
                    "আয়ননের মাত্রা।", "Degree of ionisation.", None)
    en = "; ".join(found)
    return _res("chem_strong_weak", en, en,
                [Step("শক্তিশালী মানে পানিতে সম্পূর্ণ আয়নিত; দুর্বল মানে আংশিক আয়নিত, সাম্য থাকে।",
                      "Strong = completely ionised in water; weak = partially ionised, equilibrium remains.")],
                "সম্পূর্ণ নাকি আংশিক আয়নন?", "Complete or partial ionisation?", en)


register(Solver("chem_strong_weak", 9, "শক্তিশালী/দুর্বল এসিড-ক্ষার", "Strong/weak acid-base classification",
                {"species": "acid/base formula"}, _rec_strong_weak, _solve_strong_weak,
                ["HCl শক্তিশালী এসিড নাকি দুর্বল এসিড? CH3COOH কেমন?"], CHEM))


# ---------------------------------------------------------------- pH dilution
def _rec_ph_dilution(text):
    if not has(text, "লঘু করলে", "dilut", "loghu korle", "পানি মেশালে pH", "dilution"):
        return None
    if "ph" not in _t(text).lower():
        return None
    ns = _nums(_t(text))
    if len(ns) < 2:
        return None
    return {"ph": ns[0], "factor": ns[1], "text": text}


def _solve_ph_dilution(p):
    import math
    ph, f = p["ph"], p["factor"]
    if f <= 0:
        return None
    delta = math.log10(f)
    if ph < 7:
        new = min(7.0, ph + delta)
        note_en = "Diluting an acid raises pH towards 7 (never past 7 by dilution alone)."
        note_bn = "এসিড লঘু করলে pH 7 এর দিকে বাড়ে (শুধু লঘু করে 7 পার হয় না)।"
    elif ph > 7:
        new = max(7.0, ph - delta)
        note_en = "Diluting an alkali lowers pH towards 7."
        note_bn = "ক্ষার লঘু করলে pH 7 এর দিকে কমে।"
    else:
        new = 7.0
        note_en = note_bn = "Neutral stays neutral."
    return _res("chem_ph_dilution", f"New pH ≈ {fmt(new)}", f"নতুন pH ≈ {fmt(new)}",
                [Step(f"{fmt(f)} গুণ লঘু → [H+] {fmt(f)} গুণ কম → pH {fmt(delta)} বদলায়। {note_bn}",
                      f"{fmt(f)}x dilution changes pH by log10({fmt(f)}) = {fmt(delta)}. {note_en}")],
                "10 গুণ লঘু = pH 1 বদল।", "10x dilution = 1 pH unit.", new)


register(Solver("chem_ph_dilution", 9, "লঘু করলে pH পরিবর্তন", "pH change on dilution",
                {"ph": "initial pH", "factor": "dilution factor"}, _rec_ph_dilution, _solve_ph_dilution,
                ["pH 2 দ্রবণকে 100 গুণ লঘু করলে pH কত হবে?"], CHEM))


# ---------------------------------------------------------------- extraction
def _rec_extraction(text):
    if not has(text, "নিষ্কাশনে কোন পদ্ধতি", "নিষ্কাশনের পদ্ধতি", "extraction method", "কোন পদ্ধতিতে নিষ্কাশন",
               "nishkashon poddoti", "how is", "how are", "কীভাবে নিষ্কাশন", "কিভাবে নিষ্কাশন"):
        return None
    if not has(text, "নিষ্কাশ", "extract"):
        return None
    if re.search(r"\d", text):  # a mass sum belongs to chem_mass_chain
        return None
    return {"text": text, "t": _t(text)}


def _solve_extraction(p):
    electro = {"অ্যালুমিনিয়াম": "Al", "aluminium": "Al", "aluminum": "Al", "সোডিয়াম": "Na", "sodium": "Na",
               "পটাশিয়াম": "K", "potassium": "K", "ক্যালসিয়াম": "Ca", "calcium": "Ca", "ম্যাগনেসিয়াম": "Mg", "magnesium": "Mg"}
    carbon = {"লোহা": "Fe", "iron": "Fe", "জিংক": "Zn", "zinc": "Zn", "সিসা": "Pb", "lead": "Pb",
              "টিন": "Sn", "tin": "Sn", "কপার": "Cu", "copper": "Cu"}
    native = {"সোনা": "Au", "gold": "Au", "রূপা": "Ag", "silver": "Ag", "প্লাটিনাম": "Pt", "platinum": "Pt"}
    for name, sym in electro.items():
        if name in p["text"] or re.search(rf"\b{sym}\b", p["t"]):
            return _res("chem_extraction_method",
                        f"{sym} is very reactive (above carbon), so it is extracted by electrolysis of its molten compound.",
                        f"{sym} খুব সক্রিয় (কার্বনের উপরে), তাই গলিত যৌগের তড়িৎ বিশ্লেষণে নিষ্কাশন হয়।",
                        [Step("কার্বন এদের বিজারিত করতে পারে না।", "Carbon cannot reduce these metals.")],
                        "সক্রিয়তা সিরিজে কার্বনের অবস্থান।", "Position vs carbon in reactivity series.", sym)
    for name, sym in carbon.items():
        if name in p["text"] or re.search(rf"\b{sym}\b", p["t"]):
            return _res("chem_extraction_method",
                        f"{sym} is below carbon in reactivity, so carbon reduction of its oxide (smelting) extracts it.",
                        f"{sym} সক্রিয়তায় কার্বনের নিচে, তাই অক্সাইডের কার্বন বিজারণে নিষ্কাশন হয়।",
                        [Step("যেমন Fe2O3 + 3CO → 2Fe + 3CO2 (ব্লাস্ট ফার্নেস)।",
                              "E.g. Fe2O3 + 3CO → 2Fe + 3CO2 in the blast furnace.")],
                        "কার্বনের নিচে = কার্বন বিজারণ।", "Below carbon = carbon reduction.", sym)
    for name, sym in native.items():
        if name in p["text"] or re.search(rf"\b{sym}\b", p["t"]):
            return _res("chem_extraction_method",
                        f"{sym} is unreactive and found native/free in nature; it mainly needs separation/purification.",
                        f"{sym} নিষ্ক্রিয়, প্রকৃতিতে মুক্ত অবস্থায় পাওয়া যায়; মূলত পৃথকীকরণ/বিশোধন লাগে।",
                        [Step("সক্রিয়তা সিরিজের একদম নিচে।", "Bottom of the reactivity series.")],
                        "নিষ্ক্রিয় ধাতু।", "Unreactive metal.", sym)
    return _res("chem_extraction_method",
                "Extraction depends on reactivity: above carbon → electrolysis; below carbon → carbon reduction; unreactive → found native. Name the metal.",
                "নিষ্কাশন সক্রিয়তার উপর নির্ভর করে: কার্বনের উপরে → তড়িৎ বিশ্লেষণ; নিচে → কার্বন বিজারণ; নিষ্ক্রিয় → মুক্ত অবস্থায়। ধাতুর নাম বলো।",
                [Step("সক্রিয়তা সিরিজই সিদ্ধান্ত দেয়।", "The reactivity series decides.")],
                "কার্বনের উপরে নাকি নিচে?", "Above or below carbon?", None)


register(Solver("chem_extraction_method", 10, "ধাতু নিষ্কাশনের পদ্ধতি", "Metal extraction method by reactivity",
                {"metal": "metal name"}, _rec_extraction, _solve_extraction,
                ["অ্যালুমিনিয়াম নিষ্কাশনে কোন পদ্ধতি ব্যবহার হয়, তড়িৎ বিশ্লেষণ নাকি কার্বন বিজারণ?"], CHEM))


# ---------------------------------------------------------------- polymer
_POLYMER = [
    (("ইথিন", "ethene", "ethylene"), "Polythene (polyethylene)", "পলিথিন",
     "Ethene monomers join by addition polymerisation (C=C opens).", "ইথিন মনোমার যুত পলিমারকরণে যুক্ত হয় (C=C খুলে যায়)।"),
    (("ভিনাইল ক্লোরাইড", "vinyl chloride"), "PVC (polyvinyl chloride)", "PVC",
     "Vinyl chloride polymerises to PVC.", "ভিনাইল ক্লোরাইড থেকে PVC হয়।"),
    (("প্রোপিন", "propene"), "Polypropene", "পলিপ্রোপিন",
     "Propene addition-polymerises to polypropene.", "প্রোপিন থেকে পলিপ্রোপিন হয়।"),
    (("স্টাইরিন", "styrene"), "Polystyrene", "পলিস্টাইরিন",
     "Styrene polymerises to polystyrene.", "স্টাইরিন থেকে পলিস্টাইরিন হয়।"),
    (("টেট্রাফ্লুরোইথিন", "tetrafluoroethene", "teflon", "টেফলন"), "PTFE (Teflon)", "টেফলন (PTFE)",
     "Tetrafluoroethene polymerises to PTFE/Teflon.", "টেট্রাফ্লুরোইথিন থেকে টেফলন হয়।"),
    (("গ্লুকোজ", "glucose"), "Starch/cellulose (natural polymer)", "স্টার্চ/সেলুলোজ (প্রাকৃতিক পলিমার)",
     "Glucose units join by condensation to starch/cellulose.", "গ্লুকোজ ঘনীভবনে স্টার্চ/সেলুলোজ গঠন করে।"),
    (("অ্যামিনো এসিড", "amino acid"), "Protein (polypeptide)", "প্রোটিন",
     "Amino acids join by peptide bonds in condensation polymerisation.", "অ্যামিনো এসিড পেপটাইড বন্ধনে প্রোটিন গঠন করে।"),
]


def _rec_polymer(text):
    if not has(text, "পলিমার", "polymer", "মনোমার", "monomer"):
        return None
    return {"text": text}


_MONOMER_OF = [(("পলিথিন", "polythene", "polyethylene", "polyethene"), "Ethene (CH2=CH2)", "ইথিন (CH2=CH2)"),
               (("pvc", "polyvinyl chloride", "পিভিসি"), "Vinyl chloride (CH2=CHCl)", "ভিনাইল ক্লোরাইড (CH2=CHCl)"),
               (("টেফলন", "teflon", "ptfe"), "Tetrafluoroethene (CF2=CF2)", "টেট্রাফ্লুরোইথিন (CF2=CF2)"),
               (("পলিপ্রোপিন", "polypropene", "polypropylene"), "Propene (CH2=CH-CH3)", "প্রোপিন (CH2=CH-CH3)"),
               (("পলিস্টাইরিন", "polystyrene"), "Styrene", "স্টাইরিন"),
               (("স্টার্চ", "starch", "সেলুলোজ", "cellulose"), "Glucose", "গ্লুকোজ"),
               (("প্রোটিন", "protein"), "Amino acids", "অ্যামিনো এসিড")]


def _solve_polymer(p):
    if has(p["text"], "মনোমার", "monomer") and not has(p["text"], "কোন পলিমার", "which polymer", "what polymer"):
        for cues, en_n, bn_n in _MONOMER_OF:
            if has(p["text"], *cues):
                return _res("chem_polymer", f"Monomer: {en_n}", f"মনোমার: {bn_n}",
                            [Step("পলিমার ভাঙলে যে ছোট একক বারবার পাওয়া যায় সেটিই মনোমার।",
                                  "The small unit that repeats in the polymer is its monomer.")],
                            "মনোমার চেনো।", "Identify monomer.", en_n)
    for cues, en_n, bn_n, en, b in _POLYMER:
        if has(p["text"], *cues):
            return _res("chem_polymer", en_n, bn_n, [Step(b, en)],
                        "মনোমারের নাম থেকে পলিমার।", "Monomer name gives polymer.", en_n)
    # reverse: polymer -> monomer
    rev = [("পলিথিন", "Ethene", "ইথিন"), ("pvc", "Vinyl chloride", "ভিনাইল ক্লোরাইড"),
           ("টেফলন", "Tetrafluoroethene", "টেট্রাফ্লুরোইথিন"), ("স্টার্চ", "Glucose", "গ্লুকোজ")]
    for cue, en_n, bn_n in rev:
        if cue in _t(p["text"]).lower():
            return _res("chem_polymer", f"Monomer: {en_n}", f"মনোমার: {bn_n}",
                        [Step("পলিমার ভাঙলে মনোমার পাওয়া যায়।", "Breaking the polymer gives its monomer.")],
                        "মনোমার চেনো।", "Identify monomer.", en_n)
    return _res("chem_polymer",
                "Name the monomer (ethene, vinyl chloride...) or polymer (polythene, PVC...) and I will match it.",
                "মনোমার (ইথিন, ভিনাইল ক্লোরাইড…) বা পলিমারের (পলিথিন, PVC…) নাম বলো, মিলিয়ে দিচ্ছি।",
                [Step("যুত পলিমারকরণে C=C খোলে।", "Addition polymerisation opens C=C.")],
                "মনোমার/পলিমার জোড়া।", "Monomer-polymer pair.", None)


register(Solver("chem_polymer", 11, "মনোমার ও পলিমার", "Monomer-polymer identification",
                {"name": "monomer or polymer"}, _rec_polymer, _solve_polymer,
                ["ইথিন থেকে কোন পলিমার তৈরি হয়?", "PVC এর মনোমার কী?"], CHEM))


# ---------------------------------------------------------------- physical vs chemical (extended)
_PHYS = ("বরফ গলা", "melting", "পানি বাষ্প", "evaporation", "দ্রবীভূত", "dissolving sugar",
         "চিনি গলা", "কাগজ ছেঁড়া", "tearing paper", "আকৃতি বদল", "গলা মোম", "melting wax")
_CHEM_CH = ("মরিচা", "rusting", "পোড়া", "burning", "দহন", "combustion", "দই", "curd",
            "রান্না", "cooking", "পচন", "rotting", "সালোকসংশ্লেষণ", "photosynthesis")


def _rec_change_type(text):
    if not has(text, "ভৌত পরিবর্তন", "রাসায়নিক পরিবর্তন", "physical change", "chemical change",
               "কোন ধরনের পরিবর্তন"):
        return None
    return {"text": text}


def _solve_change_type(p):
    if has(p["text"], *_CHEM_CH):
        return _res("chem_change_type", "Chemical change", "রাসায়নিক পরিবর্তন",
                    [Step("নতুন পদার্থ তৈরি হয়, সাধারণত অপরিবর্তনীয়; তাপ/আলো/গ্যাস/রঙ বদল দেখা যেতে পারে।",
                          "New substance forms, usually irreversible; heat/light/gas/colour change may occur.")],
                    "নতুন পদার্থ তৈরি হলো কিনা?", "Is a new substance formed?", "chemical")
    if has(p["text"], *_PHYS):
        return _res("chem_change_type", "Physical change", "ভৌত পরিবর্তন",
                    [Step("শুধু অবস্থা/আকৃতি বদলায়, নতুন পদার্থ তৈরি হয় না; সাধারণত পরিবর্তনীয়।",
                          "Only state/shape changes, no new substance; usually reversible.")],
                    "নতুন পদার্থ তৈরি হলো কিনা?", "Is a new substance formed?", "physical")
    return _res("chem_change_type",
                "Physical change: no new substance, usually reversible. Chemical change: new substance forms. Describe the change.",
                "ভৌত পরিবর্তন: নতুন পদার্থ নয়, সাধারণত পরিবর্তনীয়। রাসায়নিক পরিবর্তন: নতুন পদার্থ তৈরি হয়। পরিবর্তনটা বর্ণনা করো।",
                [Step("নতুন পদার্থই মূল পার্থক্য।", "New substance is the key difference.")],
                "নতুন পদার্থ?", "New substance?", None)


register(Solver("chem_change_type", 7, "ভৌত বনাম রাসায়নিক পরিবর্তন", "Physical vs chemical change",
                {"scenario": "described change"}, _rec_change_type, _solve_change_type,
                ["লোহায় মরিচা ধরা কোন ধরনের পরিবর্তন?",
                 "Is melting ice a physical or chemical change?"], CHEM))
