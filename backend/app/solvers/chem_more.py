"""Chemistry problem types added after the first round: electrolysis (Faraday), redox half-reactions and
dot-and-cross (Lewis) diagrams for the molecules and ionic compounds in the NCTB class 9-10 book."""
import math
import re
from fractions import Fraction
from html import escape

import sympy as sp

from .base import Result, Solver, Step, register
from .chemistry import CHEM, ELEMENTS, NAME_BN, NAMES, SUB, STP, bn, parse_formula
from .science import fmt, has, normalize, quantities

FARADAY = 96500  # C/mol, the value the NCTB book uses


def _el_name(el: str, lang: str = "en") -> str:
    if lang == "bn":
        return NAME_BN.get(el, el)
    return next((n for n, s in NAMES.items() if s == el and n.isascii()), el)


# ================================================================ Ch 8: electrolysis (Faraday's law)

VALENCY = {"Cu": 2, "Ag": 1, "Zn": 2, "Al": 3, "Ni": 2, "Fe": 2, "Au": 3, "Cr": 3, "Na": 1, "K": 1, "Mg": 2, "Ca": 2, "Pb": 2, "Sn": 2, "Hg": 2}
GAS_E = {"H2": 2, "Cl2": 2, "O2": 4}   # electrons per molecule
GAS_WORDS = {"hydrogen": "H2", "হাইড্রোজেন": "H2", "chlorine": "Cl2", "ক্লোরিন": "Cl2", "oxygen": "O2", "অক্সিজেন": "O2"}


def _rec_electrolysis(text: str):
    if not has(text, "electroly", "তড়িৎ বিশ্লেষণ", "তড়িৎবিশ্লেষণ", "তড়িৎ বিশ্লেষ", "electroplat", "deposit", "জমা", "faraday", "ফ্যারাডে", "plating", "প্রলেপ"):
        return None
    t = normalize(text).translate(SUB)
    low = t.lower()
    qs = quantities(text)
    I = next((q.value for q in qs if q.dim == "current"), None)
    tm = sum(q.value for q in qs if q.dim == "time") or None
    Q = next((q.value for q in qs if q.dim == "charge"), None)
    m = next((q.value for q in qs if q.dim == "mass"), None)
    vol = next((q.value for q in qs if q.dim == "vol"), None)
    species = None
    ion = re.search(r"\b([A-Z][a-z]?)\s*\^?\s*(\d)?\s*\+", t)
    if ion and ion.group(1) in VALENCY:
        species = (ion.group(1), int(ion.group(2) or 1))
    if species is None:
        for w, g in GAS_WORDS.items():
            if w in low and ("gas" in low or "গ্যাস" in low or "volume" in low or "আয়তন" in low or "আয়তন" in low or vol):
                species = (g, GAS_E[g])
                break
    if species is None:
        for name, el in sorted(NAMES.items(), key=lambda x: -len(x[0])):
            if el in VALENCY and name in low:
                species = (el, VALENCY[el])
                break
    if species is None:
        for f in re.findall(r"\b([A-Z][a-z]?)(?:SO4|\(NO3\)\d?|NO3|Cl\d?)\b", t):
            if f in VALENCY:
                species = (f, VALENCY[f])
                break
    if species is None:
        return None
    if Q is None and I is not None and tm is not None:
        Q = I * tm
    known = {"I": I, "t": tm, "Q": Q, "m": m, "V": vol}
    if m is None and vol is None and Q is None:
        return None
    if (m is not None or vol is not None) and Q is not None:
        return None  # nothing left to find
    if m is None and vol is None:
        want = "V" if species[0] in GAS_E and has(text, "volume", "আয়তন", "আয়তন", "litre", "liter", "লিটার") else "m"
    else:
        want = "t" if I is not None else "I" if tm is not None else "Q"
    return {"species": list(species), "known": {k: v for k, v in known.items() if v is not None}, "want": want}


def _solve_electrolysis(p: dict) -> Result:
    sp_, n = p["species"]
    k = p["known"]
    gas = sp_ in GAS_E
    M = 2 * ELEMENTS[sp_[:-1]][1] if gas else ELEMENTS[sp_][1]
    ion = sp_ if gas else f"{sp_}{'' if n == 1 else n}+"
    half = f"{'2H⁺' if sp_ == 'H2' else '2Cl⁻' if sp_ == 'Cl2' else '4OH⁻'} → {sp_}{' + 2H2O' if sp_ == 'O2' else ''} {'+' if sp_ != 'H2' else ''}{'' if sp_ == 'H2' else f' {n}e⁻'}" if gas else f"{sp_}{'⁺' if n == 1 else '²⁺' if n == 2 else '³⁺'} + {n}e⁻ → {sp_}"
    if sp_ == "H2":
        half = "2H⁺ + 2e⁻ → H2"
    steps = [Step(bn(f"ইলেকট্রোড বিক্রিয়া: {half}; ১ মোল {sp_} এর জন্য {n} মোল ইলেকট্রন = {n} × 96500 কুলম্ব লাগে।"),
                  f"Electrode reaction: {half}; 1 mol of {sp_} needs {n} mol of electrons = {n} × 96500 C."),
             Step(bn(f"{sp_} এর মোলার ভর = {fmt(M)} গ্রাম/মোল"), f"Molar mass of {sp_} = {fmt(M)} g/mol")]
    Q = k.get("Q")
    if Q is not None and "I" in k and "t" in k:
        steps.append(Step(bn(f"আধান Q = It = {fmt(k['I'])} × {fmt(k['t'])} = {fmt(Q)} কুলম্ব"), f"Charge Q = It = {fmt(k['I'])} × {fmt(k['t'])} = {fmt(Q)} C"))
    want = p["want"]
    if want in ("m", "V"):
        mol = Q / (n * FARADAY)
        steps.append(Step(bn(f"মোল = Q / (nF) = {fmt(Q)} / ({n} × 96500) = {fmt(mol)} মোল"), f"Moles = Q / (nF) = {fmt(Q)} / ({n} × 96500) = {fmt(mol)} mol"))
        if want == "m":
            g = mol * M
            steps.append(Step(bn(f"ভর = মোল × মোলার ভর = {fmt(mol)} × {fmt(M)} = {fmt(g)} গ্রাম"), f"Mass = moles × molar mass = {fmt(mol)} × {fmt(M)} = {fmt(g)} g"))
            en, bn_, val, unit = f"Mass of {sp_} deposited = {fmt(g)} g", f"জমা হওয়া {sp_} এর ভর = {fmt(g)} গ্রাম", g, "g"
        else:
            L = mol * STP
            steps.append(Step(bn(f"STP তে আয়তন = {fmt(mol)} × 22.4 = {fmt(L)} লিটার"), f"Volume at STP = {fmt(mol)} × 22.4 = {fmt(L)} L"))
            en, bn_, val, unit = f"Volume of {sp_} at STP = {fmt(L)} L", f"STP তে {sp_} এর আয়তন = {fmt(L)} লিটার", L, "L"
    else:
        if "m" in k:
            mol = k["m"] * 1000 / M
            steps.append(Step(bn(f"মোল = {fmt(k['m'] * 1000)} / {fmt(M)} = {fmt(mol)} মোল"), f"Moles = {fmt(k['m'] * 1000)} / {fmt(M)} = {fmt(mol)} mol"))
        else:
            mol = k["V"] * 1000 / STP
            steps.append(Step(bn(f"মোল = {fmt(k['V'] * 1000)} / 22.4 = {fmt(mol)} মোল"), f"Moles = {fmt(k['V'] * 1000)} / 22.4 = {fmt(mol)} mol"))
        Q = mol * n * FARADAY
        steps.append(Step(bn(f"প্রয়োজনীয় আধান Q = মোল × n × F = {fmt(mol)} × {n} × 96500 = {fmt(Q)} কুলম্ব"), f"Charge needed Q = moles × n × F = {fmt(mol)} × {n} × 96500 = {fmt(Q)} C"))
        if want == "t":
            t = Q / k["I"]
            steps.append(Step(bn(f"সময় t = Q / I = {fmt(Q)} / {fmt(k['I'])} = {fmt(t)} সেকেন্ড = {fmt(t / 60)} মিনিট"), f"Time t = Q / I = {fmt(Q)} / {fmt(k['I'])} = {fmt(t)} s = {fmt(t / 60)} min"))
            en, bn_, val, unit = f"Time t = {fmt(t)} s (= {fmt(t / 60)} min)", f"সময় t = {fmt(t)} সেকেন্ড (= {fmt(t / 60)} মিনিট)", t, "s"
        elif want == "I":
            I = Q / k["t"]
            steps.append(Step(bn(f"প্রবাহ I = Q / t = {fmt(Q)} / {fmt(k['t'])} = {fmt(I)} অ্যাম্পিয়ার"), f"Current I = Q / t = {fmt(Q)} / {fmt(k['t'])} = {fmt(I)} A"))
            en, bn_, val, unit = f"Current I = {fmt(I)} A", f"প্রবাহ I = {fmt(I)} অ্যাম্পিয়ার", I, "A"
        else:
            en, bn_, val, unit = f"Charge Q = {fmt(Q)} C", f"আধান Q = {fmt(Q)} কুলম্ব", Q, "C"
    return Result("chem_electrolysis", en, bn(bn_), steps, "Q = It; মোল = Q / (n × 96500); ভর = মোল × মোলার ভর।", "Q = It; moles = Q / (n × 96500); mass = moles × molar mass.",
                  val, {"subject": CHEM, "unit": unit})


register(Solver("chem_electrolysis", 8, "তড়িৎ বিশ্লেষণে জমা হওয়া ভর (ফ্যারাডের সূত্র)", "Mass deposited in electrolysis (Faraday's law)",
                {"species": "[element or gas, electrons per atom/molecule]", "known": "I (A), t (s), Q (C), m (kg), V (m³)", "want": "m|V|t|I|Q"},
                _rec_electrolysis, _solve_electrolysis, ["A current of 2 A is passed through CuSO4 solution for 30 minutes. Find the mass of copper deposited.",
                                                         "How long must a current of 5 A flow to deposit 10.8 g of silver?"], CHEM))


# ================================================================ Ch 7: oxidation numbers of every element, and redox half-reactions

POLY = {"SO4": (-2, {"S": 6, "O": -2}), "SO3": (-2, {"S": 4, "O": -2}), "NO3": (-1, {"N": 5, "O": -2}), "NO2": (-1, {"N": 3, "O": -2}),
        "CO3": (-2, {"C": 4, "O": -2}), "PO4": (-3, {"P": 5, "O": -2}), "OH": (-1, {"O": -2, "H": 1}), "NH4": (1, {"N": -3, "H": 1}),
        "MnO4": (-1, {"Mn": 7, "O": -2}), "Cr2O7": (-2, {"Cr": 6, "O": -2}), "ClO3": (-1, {"Cl": 5, "O": -2}), "HCO3": (-1, {"H": 1, "C": 4, "O": -2})}
FIXED = {"F": -1, "Li": 1, "Na": 1, "K": 1, "Be": 2, "Mg": 2, "Ca": 2, "Ba": 2, "Al": 3, "Zn": 2, "Ag": 1}
METALS = set(FIXED) | {"Fe", "Cu", "Mn", "Cr", "Pb", "Sn", "Ni", "Hg", "Au", "Co"}


def ox_states(formula: str, charge: int = 0) -> dict:
    comp = parse_formula(formula)
    if len(comp) == 1:
        el, n = next(iter(comp.items()))
        return {el: Fraction(charge, n)}
    # one unknown after the usual rules
    known, unknown = {}, []
    peroxide = formula in ("H2O2", "Na2O2", "BaO2")
    metal_hydride = "H" in comp and len(comp) == 2 and any(e in METALS for e in comp)
    for el in comp:
        if el in FIXED:
            known[el] = Fraction(FIXED[el])
        elif el == "O":
            known[el] = Fraction(-1 if peroxide else -2)
        elif el == "H":
            known[el] = Fraction(-1 if metal_hydride else 1)
        else:
            unknown.append(el)
    if len(unknown) == 1 and not ("O" not in comp and "H" not in comp and len(comp) == 2 and unknown[0] in ("Cl", "Br", "I", "S", "N") and len(known) == 0):
        u = unknown[0]
        rest = sum(known[e] * comp[e] for e in known)
        known[u] = Fraction(charge - rest) / comp[u]
        return known
    if len(unknown) == 2 and not ("O" in comp):
        # binary salt of a metal and a halogen / sulfide: the non-metal takes its usual negative value
        for nm, v in (("Cl", -1), ("Br", -1), ("I", -1), ("S", -2), ("N", -3)):
            if nm in unknown:
                known[nm] = Fraction(v)
                other = [e for e in unknown if e != nm][0]
                rest = sum(known[e] * comp[e] for e in known)
                known[other] = Fraction(charge - rest) / comp[other]
                return known
    if len(unknown) == 0:
        return known
    if not unknown or len(comp) == 2:
        # binary compound of two non-fixed elements, e.g. CuCl2 / FeCl3 handled above; SO2, NO2 handled by O rule
        pass
    # a cation with a known polyatomic anion: CuSO4, Fe2(SO4)3, Cu(NO3)2, NH4Cl ...
    for grp, (gq, gox) in sorted(POLY.items(), key=lambda x: -len(x[0])):
        m = re.search(r"\(" + grp + r"\)(\d+)|" + grp + r"(?![a-z])", formula)
        if not m:
            continue
        k = int(m.group(1) or 1) if m.group(1) else 1
        gcomp = parse_formula(grp)
        rest = {e: comp[e] - k * gcomp.get(e, 0) for e in comp}
        rest = {e: n for e, n in rest.items() if n}
        if len(rest) == 1:
            el, n = next(iter(rest.items()))
            out = {e: Fraction(v) for e, v in gox.items()}
            out[el] = Fraction(charge - k * gq) / n
            return out
    raise ValueError("cannot assign oxidation numbers")


def _split_species(tok: str):
    tok = tok.strip().replace("⁺", "+").replace("⁻", "-")
    for a, b in zip("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789"):
        tok = tok.replace(a, b)
    m = re.match(r"^(\d*)\s*([A-Z][A-Za-z0-9()]*?)\s*(?:\^\s*(\d*)\s*([+-])|((\d*)([+-])))?$", tok)
    if not m:
        raise ValueError("bad species")
    coef = int(m.group(1) or 1)
    body = m.group(2)
    if m.group(4):
        q = int(m.group(3) or 1) * (1 if m.group(4) == "+" else -1)
        return coef, body, q
    if m.group(7):
        digits = m.group(6) or ""
        sign = 1 if m.group(7) == "+" else -1
        # the digits before the sign: charge for a single element ("Fe3+"); the last digit for a group ("SO42-")
        full = body + digits
        stripped = re.sub(r"\d+$", "", full)
        trail = full[len(stripped):]
        if re.fullmatch(r"[A-Z][a-z]?", stripped) and trail and int(trail) <= 4:
            return coef, stripped, int(trail) * sign
        if len(trail) >= 2:
            return coef, full[:-1], int(full[-1]) * sign
        return coef, full, sign
    return coef, body, 0


def _parse_ionic_equation(text: str):
    t = normalize(text).translate(SUB).replace("−", "-")
    t = re.sub(r"\((?:s|l|g|aq)\)", "", t)
    m = re.search(r"([0-9A-Z][^→=>⟶\n]*?)\s*(?:→|->|=>|⟶|=)\s*([0-9A-Z][^\n?।]*)", t)
    if not m:
        return None
    def side(s, left):
        parts = [x.strip() for x in re.split(r"\s+\+\s+", s.strip()) if x.strip()]
        if not parts:
            raise ValueError("empty side")
        if left:
            parts[0] = parts[0].split()[-1]
        else:
            parts[-1] = parts[-1].split()[0]
        return [_split_species(x.strip(" .,;:?।")) for x in parts]
    try:
        L, R = side(m.group(1), True), side(m.group(2), False)
        for _, f, _ in L + R:
            parse_formula(f)
    except ValueError:
        return None
    return L, R


def _balance_ionic(L, R):
    species = L + R
    els = sorted({e for _, f, _ in species for e in parse_formula(f)})
    rows = [[parse_formula(f).get(e, 0) for _, f, _ in L] + [-parse_formula(f).get(e, 0) for _, f, _ in R] for e in els]
    rows.append([q for _, _, q in L] + [-q for _, _, q in R])
    ns = sp.Matrix(rows).nullspace()
    if len(ns) != 1:
        raise ValueError("cannot balance uniquely")
    v = ns[0] * sp.ilcm(*[x.q for x in ns[0]])
    if any(x <= 0 for x in v):
        v = -v
    if any(x <= 0 for x in v):
        raise ValueError("cannot balance")
    return [int(x) for x in v]


def _sup(q: int) -> str:
    if q == 0:
        return ""
    s = ("" if abs(q) == 1 else str(abs(q))) + ("+" if q > 0 else "-")
    return s.translate(str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"))


def _sp_str(f, q):
    return f + _sup(q)


def _rec_redox(text: str):
    if not has(text, "half reaction", "half-reaction", "half equation", "half-equation", "অর্ধবিক্রিয়া", "অর্ধ-বিক্রিয়া", "অর্ধ বিক্রিয়া", "redox", "রেডক্স",
               "oxidising agent", "oxidizing agent", "reducing agent", "জারক", "বিজারক", "oxidised", "oxidized", "reduced", "জারিত", "বিজারিত",
               "জারণ-বিজারণ", "জারণ ও বিজারণ", "oxidation and reduction"):
        return None
    eq = _parse_ionic_equation(text)
    if not eq:
        return None
    L, R = eq
    if len(L) + len(R) < 3:
        return None
    return {"left": [[f, q] for _, f, q in L], "right": [[f, q] for _, f, q in R]}


def _solve_redox(p: dict) -> Result:
    L = [(1, f, int(q)) for f, q in p["left"]]
    R = [(1, f, int(q)) for f, q in p["right"]]
    coefs = _balance_ionic(L, R)
    cl, cr = coefs[:len(L)], coefs[len(L):]
    oxL = [ox_states(f, q) for _, f, q in L]
    oxR = [ox_states(f, q) for _, f, q in R]
    side = lambda S, C: " + ".join(f"{c if c > 1 else ''}{_sp_str(f, q)}" for (_, f, q), c in zip(S, C))
    balanced = f"{side(L, cl)} → {side(R, cr)}"
    steps = [Step(bn(f"সমতাকৃত সমীকরণ: {balanced}"), f"Balanced equation: {balanced}")]
    lines_en, lines_bn = [], []
    for (_, f, q), ox in zip(L + R, oxL + oxR):
        s = ", ".join(f"{e} = {'+' if v > 0 else ''}{v}" for e, v in ox.items())
        lines_en.append(f"{_sp_str(f, q)}: {s}")
    steps.append(Step(bn("জারণ সংখ্যা: " + "; ".join(lines_en)), "Oxidation numbers: " + "; ".join(lines_en)))
    halves, ox_agent, red_agent = [], [], []
    changed = []
    for el in sorted({e for o in oxL for e in o}):
        left = [(i, o[el]) for i, o in enumerate(oxL) if el in o]
        right = [(j, o[el]) for j, o in enumerate(oxR) if el in o]
        for i, a in left:
            for j, b in right:
                if a != b:
                    changed.append((el, i, j, a, b))
    if not changed:
        raise ValueError("not a redox reaction")
    seen = set()
    for el, i, j, a, b in changed:
        if (el, i) in seen:
            continue
        seen.add((el, i))
        (_, fL, qL), (_, fR, qR) = L[i], R[j]
        nL = cl[i] * parse_formula(fL)[el]
        diff = b - a
        ne = abs(nL * diff)

        def form(f, q, coef, oxv):
            comp = parse_formula(f)
            if len(comp) == 1:
                return f"{coef if coef > 1 else ''}{_sp_str(f, q)}"
            k = coef * comp[el]
            if oxv.denominator == 1 and abs(oxv) <= 3 and not any(g in f for g in POLY):
                return f"{k if k > 1 else ''}{el}{_sup(int(oxv))}"
            return f"{k if k > 1 else ''}{el}({'+' if oxv > 0 else ''}{oxv})"
        lhs = form(fL, qL, cl[i], a)
        k_right = nL
        comp_r = parse_formula(fR)
        coef_r = Fraction(k_right, comp_r[el])
        rhs = form(fR, qR, int(coef_r) if coef_r.denominator == 1 else 1, b) if coef_r.denominator == 1 else form(fR, qR, 1, b)
        g = math.gcd(math.gcd(int(nL), int(ne)), 1000) if ne.denominator == 1 else 1
        e_txt = f"{ne if ne != 1 else ''}e⁻"
        if diff > 0:
            h_en = f"Oxidation ({_el_name(el)} {'+' if a > 0 else ''}{a} → {'+' if b > 0 else ''}{b}, loses electrons): {lhs} → {rhs} + {e_txt}"
            h_bn = f"জারণ ({_el_name(el, 'bn')} {'+' if a > 0 else ''}{a} → {'+' if b > 0 else ''}{b}, ইলেকট্রন ত্যাগ): {lhs} → {rhs} + {e_txt}"
            red_agent.append(_sp_str(fL, qL))
        else:
            h_en = f"Reduction ({_el_name(el)} {'+' if a > 0 else ''}{a} → {'+' if b > 0 else ''}{b}, gains electrons): {lhs} + {e_txt} → {rhs}"
            h_bn = f"বিজারণ ({_el_name(el, 'bn')} {'+' if a > 0 else ''}{a} → {'+' if b > 0 else ''}{b}, ইলেকট্রন গ্রহণ): {lhs} + {e_txt} → {rhs}"
            ox_agent.append(_sp_str(fL, qL))
        halves.append((h_en, h_bn))
        steps.append(Step(bn(h_bn), h_en))
    steps.append(Step(bn(f"জারক (নিজে বিজারিত হয়): {', '.join(dict.fromkeys(ox_agent)) or '—'}; বিজারক (নিজে জারিত হয়): {', '.join(dict.fromkeys(red_agent)) or '—'}"),
                      f"Oxidising agent (itself reduced): {', '.join(dict.fromkeys(ox_agent)) or '—'}; reducing agent (itself oxidised): {', '.join(dict.fromkeys(red_agent)) or '—'}"))
    steps.append(Step("ত্যাগ করা ইলেকট্রন = গ্রহণ করা ইলেকট্রন; দুই অর্ধবিক্রিয়া যোগ করলে পূর্ণ সমীকরণ পাওয়া যায়।",
                      "Electrons lost = electrons gained; adding the two half-reactions gives the full equation."))
    en = " | ".join(h[0] for h in halves)
    return Result("chem_redox", en, bn(" | ".join(h[1] for h in halves)), steps, "জারণ সংখ্যা বাড়লে জারণ (ইলেকট্রন ত্যাগ), কমলে বিজারণ (ইলেকট্রন গ্রহণ)।",
                  "Oxidation number up = oxidation (electrons lost); down = reduction (electrons gained).", [h[0] for h in halves],
                  {"subject": CHEM, "oxidising_agent": list(dict.fromkeys(ox_agent)), "reducing_agent": list(dict.fromkeys(red_agent))})


register(Solver("chem_redox", 7, "রেডক্স বিক্রিয়া: জারণ ও বিজারণ অর্ধবিক্রিয়া", "Redox: oxidation and reduction half-reactions",
                {"left": "list of [formula, charge]", "right": "list of [formula, charge]"}, _rec_redox, _solve_redox,
                ["Write the oxidation and reduction half-reactions: Zn + CuSO4 → ZnSO4 + Cu", "2Na + Cl2 → 2NaCl বিক্রিয়ায় জারক ও বিজারক কোনটি?"], CHEM))


# ================================================================ Ch 5: dot-and-cross diagrams

VALENCE = {"H": 1, "C": 4, "N": 5, "O": 6, "F": 7, "Cl": 7, "Br": 7, "I": 7, "S": 6, "P": 5, "Si": 4}
# covalent molecules: centre atom and its partners with bond order
COVALENT = {"H2": ("H", [("H", 1)]), "Cl2": ("Cl", [("Cl", 1)]), "F2": ("F", [("F", 1)]), "Br2": ("Br", [("Br", 1)]), "I2": ("I", [("I", 1)]),
            "O2": ("O", [("O", 2)]), "N2": ("N", [("N", 3)]), "HCl": ("Cl", [("H", 1)]), "HF": ("F", [("H", 1)]), "HBr": ("Br", [("H", 1)]),
            "H2O": ("O", [("H", 1), ("H", 1)]), "H2S": ("S", [("H", 1), ("H", 1)]), "NH3": ("N", [("H", 1), ("H", 1), ("H", 1)]),
            "PH3": ("P", [("H", 1), ("H", 1), ("H", 1)]), "CH4": ("C", [("H", 1)] * 4), "CCl4": ("C", [("Cl", 1)] * 4), "SiH4": ("Si", [("H", 1)] * 4),
            "CO2": ("C", [("O", 2), ("O", 2)]), "CS2": ("C", [("S", 2), ("S", 2)]), "HCN": ("C", [("H", 1), ("N", 3)]), "CH3Cl": ("C", [("H", 1), ("H", 1), ("H", 1), ("Cl", 1)])}
CATION = {"Li": 1, "Na": 1, "K": 1, "Mg": 2, "Ca": 2, "Ba": 2, "Be": 2, "Al": 3}
ANION = {"F": -1, "Cl": -1, "Br": -1, "I": -1, "O": -2, "S": -2, "N": -3}
NAME_WORDS = {"hydrogen gas": "H2", "chlorine gas": "Cl2", "oxygen gas": "O2", "nitrogen gas": "N2", "water": "H2O", "পানি": "H2O", "ammonia": "NH3",
              "অ্যামোনিয়া": "NH3", "অ্যামোনিয়া": "NH3", "methane": "CH4", "মিথেন": "CH4", "carbon dioxide": "CO2", "কার্বন ডাইঅক্সাইড": "CO2",
              "sodium chloride": "NaCl", "সোডিয়াম ক্লোরাইড": "NaCl", "সোডিয়াম ক্লোরাইড": "NaCl", "magnesium oxide": "MgO", "ম্যাগনেসিয়াম অক্সাইড": "MgO",
              "calcium chloride": "CaCl2", "ক্যালসিয়াম ক্লোরাইড": "CaCl2", "hydrogen chloride": "HCl", "হাইড্রোজেন ক্লোরাইড": "HCl", "carbon tetrachloride": "CCl4"}


def _shells(z: int) -> list[int]:
    out, left = [], z
    for cap in (2, 8, 8, 2):
        if left <= 0:
            break
        out.append(min(cap, left))
        left -= cap
    return out


def _ionic_parts(f: str):
    comp = parse_formula(f)
    if len(comp) != 2:
        return None
    (a, na), (b, nb) = comp.items()
    if a in ANION and b in CATION:
        (a, na), (b, nb) = (b, nb), (a, na)
    if a not in CATION or b not in ANION or CATION[a] * na + ANION[b] * nb != 0:
        return None
    return a, na, b, nb


def _rec_dot_cross(text: str):
    if not has(text, "dot and cross", "dot-and-cross", "dot cross", "ডট ও ক্রস", "ডট-ক্রস", "ডট ক্রস", "lewis", "লুইস", "ইলেকট্রন ডট", "electron dot",
               "bond formation", "বন্ধন গঠন", "show how", "দেখাও", "how is", "কীভাবে", "কিভাবে", "covalent bond in", "ionic bond in", "সমযোজী বন্ধন", "আয়নিক বন্ধন", "আয়নিক বন্ধন"):
        return None
    if not has(text, "bond", "বন্ধন", "dot", "ডট", "lewis", "লুইস", "structure", "গঠন"):
        return None
    t = normalize(text).translate(SUB)
    low = t.lower()
    found = None
    for w, f in sorted(NAME_WORDS.items(), key=lambda x: -len(x[0])):
        if w in low:
            found = f
            break
    if found is None:
        for f in re.findall(r"(?<![A-Za-z])([A-Z][a-z]?\d*(?:[A-Z][a-z]?\d*)*)(?![a-z])", t):
            if f in COVALENT or (len(f) > 1 and _safe_ionic(f)):
                found = f
                break
    if found is None:
        return None
    return {"formula": found}


def _safe_ionic(f):
    try:
        return _ionic_parts(f)
    except ValueError:
        return None


def _svg_covalent(center, partners, lp):
    W, H = 420, 300
    cx, cy, R, D = W / 2, H / 2 + 6, 40, 66
    dirs = [(-1, 0), (1, 0), (0, 1), (0, -1)] if len(partners) != 1 else [(1, 0)]
    if len(partners) == 1:
        cx -= D / 2
    parts = [f'<rect width="{W}" height="{H}" fill="white"/>']
    used = dirs[:len(partners)]
    atoms = [(cx, cy, center)] + [(cx + dx * D, cy + dy * D, p) for (dx, dy), (p, _) in zip(used, partners)]
    for x, y, s in atoms:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
        parts.append(f'<text x="{x:.1f}" y="{y + 6:.1f}" font-size="18" font-weight="600" text-anchor="middle" fill="#111827">{escape(s)}</text>')

    def dot(x, y):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#2563eb"/>')

    def cross(x, y):
        parts.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" font-size="15" font-weight="700" text-anchor="middle" fill="#dc2626">×</text>')
    for (dx, dy), (p, order) in zip(used, partners):
        mx, my = cx + dx * D / 2, cy + dy * D / 2
        px, py = -dy, dx
        for k in range(order):
            off = (k - (order - 1) / 2) * 16
            bx, by = mx + px * off, my + py * off
            dot(bx - dx * 5, by - dy * 5)
            cross(bx + dx * 5, by + dy * 5)
        # the partner's lone pairs, on its free sides
        plp = (VALENCE[p] - order) // 2
        free = [d for d in [(dx, dy), (-dy, dx), (dy, -dx)]][:plp]
        for fx, fy in free:
            x0, y0 = cx + dx * D + fx * (R - 4), cy + dy * D + fy * (R - 4)
            cross(x0 - fy * 6, y0 - fx * 6)
            cross(x0 + fy * 6, y0 + fx * 6)
    free = [d for d in dirs if d not in used] if len(partners) > 1 else [(-1, 0), (0, -1), (0, 1)]
    for (fx, fy) in free[:lp]:
        x0, y0 = cx + fx * (R - 4), cy + fy * (R - 4)
        dot(x0 - fy * 6, y0 - fx * 6)
        dot(x0 + fy * 6, y0 + fx * 6)
    parts.append(f'<text x="12" y="{H - 12}" font-size="12" fill="#2563eb">• {escape(center)} এর ইলেকট্রন / electrons of {escape(center)}</text>')
    parts.append(f'<text x="12" y="{H - 30}" font-size="12" fill="#dc2626">× {escape(partners[0][0])} এর ইলেকট্রন / electrons of {escape(partners[0][0])}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="dot and cross diagram">{"".join(parts)}</svg>'


def _svg_ionic(metal, nm_, nonmetal, nn):
    ions = [(metal, CATION[metal], False)] * nm_ + [(nonmetal, ANION[nonmetal], True)] * nn
    W, H = max(240, 130 * len(ions) + 20), 220
    parts = [f'<rect width="{W}" height="{H}" fill="white"/>']
    for k, (s, q, anion) in enumerate(ions):
        x, y, R = 75 + k * 130, 110, 40
        parts.append(f'<circle cx="{x}" cy="{y}" r="{R}" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
        parts.append(f'<text x="{x}" y="{y + 6}" font-size="18" font-weight="600" text-anchor="middle" fill="#111827">{escape(s)}</text>')
        parts.append(f'<text x="{x - R - 8}" y="{y + 10}" font-size="44" fill="#64748b" text-anchor="middle">[</text><text x="{x + R + 8}" y="{y + 10}" font-size="44" fill="#64748b" text-anchor="middle">]</text>')
        parts.append(f'<text x="{x + R + 20}" y="{y - 30}" font-size="15" fill="#111827">{escape(_sup(q))}</text>')
        if anion:
            gained = -q
            pos = [(0, -1), (1, 0), (0, 1), (-1, 0)]
            n = 0
            for fx, fy in pos:
                for side in (-1, 1):
                    ex, ey = x + fx * (R - 4) + (-fy) * side * 6, y + fy * (R - 4) + fx * side * 6
                    if n < gained:
                        parts.append(f'<text x="{ex:.1f}" y="{ey + 5:.1f}" font-size="15" font-weight="700" text-anchor="middle" fill="#dc2626">×</text>')
                    else:
                        parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="#2563eb"/>')
                    n += 1
    parts.append(f'<text x="12" y="{H - 12}" font-size="12" fill="#dc2626">× {escape(metal)} থেকে আসা ইলেকট্রন / electron from {escape(metal)}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="dot and cross diagram">{"".join(parts)}</svg>'


def _solve_dot_cross(p: dict) -> Result:
    f = p["formula"]
    if f in COVALENT:
        c, partners = COVALENT[f]
        lp = (VALENCE[c] - sum(o for _, o in partners)) // 2
        shared = sum(o for _, o in partners)
        kinds = {1: "single", 2: "double", 3: "triple"}
        kinds_bn = {1: "একক", 2: "দ্বি", 3: "ত্রি"}
        steps = [Step(bn(f"{f} সমযোজী যৌগ: পরমাণুগুলো ইলেকট্রন ভাগাভাগি (শেয়ার) করে।"), f"{f} is covalent: the atoms share electrons.")]
        for el in dict.fromkeys([c] + [p_ for p_, _ in partners]):
            z = ELEMENTS[el][0]
            sh = ",".join(map(str, _shells(z)))
            need = 2 - VALENCE[el] if el == "H" else 8 - VALENCE[el]
            steps.append(Step(bn(f"{el} ({sh}): যোজ্যতা স্তরে {VALENCE[el]}টি ইলেকট্রন, স্থিতিশীল হতে আরও {need}টি দরকার।"),
                              f"{el} ({sh}): {VALENCE[el]} outer electron(s), needs {need} more to be stable."))
        for p_, o in partners:
            steps.append(Step(bn(f"{c} ও {p_} এর মধ্যে {o} জোড়া ইলেকট্রন শেয়ার: {kinds_bn[o]} বন্ধন ({c}{'–=≡'[o - 1]}{p_})"),
                              f"{c} and {p_} share {o} pair(s): a {kinds[o]} bond ({c}{'–=≡'[o - 1]}{p_})"))
        plps = [f"{p_}: {(VALENCE[p_] - o) // 2}" for p_, o in partners if (VALENCE[p_] - o) // 2]
        steps.append(Step(bn(f"মোট বন্ধন জোড় = {shared}; {c} এর মুক্তজোড় ইলেকট্রন = {lp}" + (f"; অন্য পরমাণুর মুক্তজোড়: {', '.join(plps)}" if plps else "")),
                          f"Bond pairs = {shared}; lone pairs on {c} = {lp}" + (f"; lone pairs on the others: {', '.join(plps)}" if plps else "")))
        steps.append(Step("ডট-ক্রস চিত্রে: • = এক পরমাণুর ইলেকট্রন, × = অন্য পরমাণুর ইলেকট্রন; দুই বৃত্তের মাঝে শেয়ার করা জোড় (নিচের ছবি)।",
                          "In the dot-and-cross diagram: • = one atom's electrons, × = the other's; shared pairs sit where the circles overlap (figure below)."))
        struct = c + "".join(f"{'–=≡'[o - 1]}{p_}" for p_, o in partners[:1])
        if len(partners) > 1:
            struct = " ".join(f"{c}{'–=≡'[o - 1]}{p_}" for p_, o in partners)
        en = f"{f}: covalent; {shared} shared pair(s), {lp} lone pair(s) on {c}; bonds: {struct}"
        bn_ = f"{f}: সমযোজী; {shared} জোড়া শেয়ার, {c} এ {lp}টি মুক্তজোড়; বন্ধন: {struct}"
        fig = {"type": "svg", "svg": _svg_covalent(c, partners, lp), "tables": []}
        return Result("chem_dot_cross", en, bn(bn_), steps, "যোজ্যতা ইলেকট্রন গুনে দেখো কয় জোড়া শেয়ার করলে সবার অষ্টক (H এর দুই) পূর্ণ হয়।",
                      "Count the outer electrons and see how many pairs must be shared so each atom has 8 (H has 2).", {"shared_pairs": shared, "lone_pairs": lp},
                      {"subject": CHEM, "figure": fig})
    parts = _ionic_parts(f)
    if not parts:
        raise ValueError("not in the table")
    m, nm_, x, nx = parts
    qm, qx = CATION[m], ANION[x]
    steps = [Step(bn(f"{f} আয়নিক যৌগ: ধাতু ইলেকট্রন দেয়, অধাতু নেয়।"), f"{f} is ionic: the metal gives electrons, the non-metal takes them.")]
    zm, zx = ELEMENTS[m][0], ELEMENTS[x][0]
    sm, sx = _shells(zm), _shells(zx)
    ions_m = sm[:-1]
    ions_x = sx[:-1] + [8]
    steps.append(Step(bn(f"{m} ({','.join(map(str, sm))}) → {m}{_sup(qm)} ({','.join(map(str, ions_m))}) + {qm}e⁻"), f"{m} ({','.join(map(str, sm))}) → {m}{_sup(qm)} ({','.join(map(str, ions_m))}) + {qm}e⁻"))
    steps.append(Step(bn(f"{x} ({','.join(map(str, sx))}) + {-qx}e⁻ → {x}{_sup(qx)} ({','.join(map(str, ions_x))})"), f"{x} ({','.join(map(str, sx))}) + {-qx}e⁻ → {x}{_sup(qx)} ({','.join(map(str, ions_x))})"))
    steps.append(Step(bn(f"চার্জ সমান করতে {nm_}টি {m}{_sup(qm)} ও {nx}টি {x}{_sup(qx)} লাগে: {f}"), f"To balance the charges: {nm_} {m}{_sup(qm)} and {nx} {x}{_sup(qx)}: {f}"))
    steps.append(Step("ডট-ক্রস চিত্রে: × = ধাতু থেকে আসা ইলেকট্রন, • = অধাতুর নিজের ইলেকট্রন; আয়নগুলো বন্ধনীতে চার্জসহ (নিচের ছবি)।",
                      "In the dot-and-cross diagram: × = electrons that came from the metal, • = the non-metal's own; ions in brackets with their charge (figure below)."))
    en = f"{f}: ionic; {nm_} {m}{_sup(qm)} + {nx} {x}{_sup(qx)}; {m} loses {qm} electron(s), {x} gains {-qx}"
    bn_ = f"{f}: আয়নিক; {m} {qm}টি ইলেকট্রন দেয়, {x} {-qx}টি নেয়; {nm_}টি {m}{_sup(qm)} ও {nx}টি {x}{_sup(qx)}"
    fig = {"type": "svg", "svg": _svg_ionic(m, nm_, x, nx), "tables": []}
    return Result("chem_dot_cross", en, bn(bn_), steps, "ধাতু বাইরের স্তরের ইলেকট্রন দিয়ে ধনাত্মক আয়ন, অধাতু নিয়ে ঋণাত্মক আয়ন হয়।",
                  "The metal gives its outer electrons (positive ion); the non-metal takes them (negative ion).", {"transferred": qm * nm_}, {"subject": CHEM, "figure": fig})


register(Solver("chem_dot_cross", 5, "ডট-ক্রস (লুইস) চিত্রে বন্ধন গঠন", "Dot-and-cross (Lewis) diagrams of bonds", {"formula": "molecule or ionic compound"},
                _rec_dot_cross, _solve_dot_cross, ["Draw the dot and cross diagram of H2O.", "NaCl এ আয়নিক বন্ধন কীভাবে গঠিত হয় ডট-ক্রস চিত্রে দেখাও।"], CHEM))
