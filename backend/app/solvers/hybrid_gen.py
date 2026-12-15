"""Generate a hybridization molecule record for any single-centre formula a student types.

VSEPR steric-number method: steric = (centre valence electrons + monovalent
atoms - cation charge + anion charge) / 2. Steric 2..6 maps to
sp, sp2, sp3, sp3d, sp3d2; lone pairs = steric - attached atoms.
Returns None for anything this cannot honestly describe (chains with several
centres, odd-electron species, transition metals, diatomics).
"""
import math
import re

# symbol: (valence electrons, period, electronegativity)
EL = {
    "H": (1, 1, 2.20), "Be": (2, 2, 1.57), "B": (3, 2, 2.04), "C": (4, 2, 2.55),
    "N": (5, 2, 3.04), "O": (6, 2, 3.44), "F": (7, 2, 3.98), "Mg": (2, 3, 1.31),
    "Al": (3, 3, 1.61), "Si": (4, 3, 1.90), "P": (5, 3, 2.19), "S": (6, 3, 2.58),
    "Cl": (7, 3, 3.16), "As": (5, 4, 2.18), "Se": (6, 4, 2.55), "Br": (7, 4, 2.96),
    "Sn": (4, 5, 1.96), "Sb": (5, 5, 2.05), "Te": (6, 5, 2.10), "I": (7, 5, 2.66),
    "Xe": (8, 5, 2.60), "Kr": (8, 4, 3.00),
}
MONOVALENT = {"H", "F", "Cl", "Br", "I"}
HYBRID = {2: "sp", 3: "sp2", 4: "sp3", 5: "sp3d", 6: "sp3d2"}
SUP = {"sp": "sp", "sp2": "sp²", "sp3": "sp³", "sp3d": "sp³d", "sp3d2": "sp³d²"}
SUB = str.maketrans("0123456789+-", "₀₁₂₃₄₅₆₇₈₉⁺⁻")

# (steric, lone pairs) -> shape names and typical bond angle
SHAPES = {
    (2, 0): ("সরলরৈখিক", "linear", 180),
    (3, 0): ("ত্রিকোণীয় সমতলীয়", "trigonal planar", 120),
    (3, 1): ("কৌণিক (V-আকৃতি)", "bent (V-shaped)", 119),
    (4, 0): ("চতুস্তলকীয়", "tetrahedral", 109.5),
    (4, 1): ("ত্রিকোণীয় পিরামিডীয়", "trigonal pyramidal", 107),
    (4, 2): ("কৌণিক (V-আকৃতি)", "bent (V-shaped)", 104.5),
    (5, 0): ("ত্রিকোণীয় দ্বি-পিরামিডীয়", "trigonal bipyramidal", 120),
    (5, 1): ("ঢেঁকি-আকৃতি (seesaw)", "seesaw", 120),
    (5, 2): ("T-আকৃতি", "T-shaped", 90),
    (5, 3): ("সরলরৈখিক", "linear", 180),
    (6, 0): ("অষ্টতলকীয়", "octahedral", 90),
    (6, 1): ("বর্গ পিরামিডীয়", "square pyramidal", 90),
    (6, 2): ("বর্গ সমতলীয়", "square planar", 90),
}


def _dirs(steric, lone):
    """(bond directions, lone-pair directions) as unit vectors."""
    tet = [(0, 1, 0), (0.943, -0.333, 0), (-0.471, -0.333, 0.817), (-0.471, -0.333, -0.817)]
    if steric == 2:
        slots = [(-1, 0, 0), (1, 0, 0)]
    elif steric == 3:
        slots = [(0, 1, 0), (-0.866, -0.5, 0), (0.866, -0.5, 0)]
        if lone == 1:  # lone pair on top, bonds squeezed below
            return [(-0.866, -0.5, 0), (0.866, -0.5, 0)], [(0, 1, 0)]
    elif steric == 4:
        slots = tet
        if lone == 1:
            return tet[1:], [tet[0]]
        if lone == 2:
            return [(-0.791, -0.612, 0), (0.791, -0.612, 0)], [(0, 0.582, 0.813), (0, 0.582, -0.813)]
    elif steric == 5:
        axial = [(0, 1.15, 0), (0, -1.15, 0)]
        equat = [(1.1, 0, 0), (-0.55, 0, 0.953), (-0.55, 0, -0.953)]
        if lone == 0:
            return axial + equat, []
        # lone pairs take equatorial slots first (least repulsion)
        return axial + equat[lone:], equat[:lone]
    else:  # 6
        slots = [(0, 1.1, 0), (0, -1.1, 0), (1.1, 0, 0), (-1.1, 0, 0), (0, 0, 1.1), (0, 0, -1.1)]
        if lone == 1:
            return slots[:1] + slots[2:], [slots[1]]
        if lone == 2:
            return slots[2:], slots[:2]
    return slots[:steric - lone], slots[steric - lone:]


def parse(formula):
    f = formula.strip().replace(" ", "")
    charge = 0
    m = re.search(r"(\d?)([+-])$", f)
    if m:
        # NO3- / NH4+ : the digit is a subscript, charge is 1.
        # CO32- / SO42- : two digits before the sign, the last is the charge.
        if m.group(1) and m.start() > 0 and f[m.start() - 1].isdigit():
            charge = int(m.group(1)) * (1 if m.group(2) == "+" else -1)
            f = f[:m.start()]
        else:
            charge = 1 if m.group(2) == "+" else -1
            f = f[:-1]
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", f)
    if not parts or "".join(e + n for e, n in parts) != f:
        return None
    counts = {}
    for e, n in parts:
        if e not in EL:
            return None
        counts[e] = counts.get(e, 0) + int(n or 1)
    return counts, charge


def generate(formula):
    parsed = parse(formula)
    if not parsed:
        return None
    counts, charge = parsed
    # centre: least electronegative non-H element present once (chains rejected)
    centres = [e for e in counts if e != "H"]
    if not centres:
        return None
    centre = min(centres, key=lambda e: EL[e][2])
    if counts[centre] != 1:
        return None
    if any(counts[e] > 1 and e not in MONOVALENT and e != "O" and e != "S" for e in centres if e != centre):
        return None
    terminals = []
    for e, n in counts.items():
        terminals += [e] * (n - 1 if e == centre else n)
    attached = len(terminals)
    if attached < 2 or attached > 6:
        return None
    valence, period, _ = EL[centre]
    mono = sum(1 for e in terminals if e in MONOVALENT)
    steric_num = valence + mono - charge
    if steric_num % 2 or steric_num // 2 not in HYBRID:
        return None
    steric = steric_num // 2
    lone_pairs = steric - attached
    if lone_pairs < 0 or lone_pairs > 3 or (steric, lone_pairs) not in SHAPES:
        return None
    hybrid = HYBRID[steric]
    shape_bn, shape_en, angle = SHAPES[(steric, lone_pairs)]
    bond_dirs, lone_dirs = _dirs(steric, lone_pairs)
    if len(bond_dirs) != attached:
        return None
    atoms = [[centre, 0, 0, 0]]
    bonds = []
    for i, (e, d) in enumerate(zip(terminals, bond_dirs), start=1):
        length = 1.0 if e == "H" else 1.25 if e in ("Cl", "Br", "I") else 1.12
        n = math.hypot(*d) or 1
        atoms.append([e] + [round(c / n * length, 3) for c in d])
        bonds.append([0, i, 1])
    lone = [[0] + [round(c / (math.hypot(*d) or 1), 3) for c in d] for d in lone_dirs]
    # orbital boxes
    shell = period
    s_e = min(2, valence)
    p_e = valence - s_e
    ground = [[f"{shell}s", s_e]] + [[f"{shell}p", min(2, max(0, p_e - i))] if p_e > 3 else
                                     [f"{shell}p", 1 if i < p_e else 0] for i in range(3)]
    if steric > 4:
        ground += [[f"{shell}d", 0]] * (steric - 4)
    hybrid_boxes = [[SUP[hybrid], 2]] * lone_pairs + [[SUP[hybrid], 1]] * attached
    leftover = {2: 2, 3: 1}.get(steric, 0)
    hybrid_boxes += [["p", 1 if i == 0 and attached > 1 else 0] for i in range(leftover)]
    base = "".join(e + (str(n) if n > 1 else "") for e, n in counts.items())
    pretty = base.translate(SUB) + (("" if abs(charge) == 1 else str(abs(charge)).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")))
                                    + ("⁺" if charge > 0 else "⁻") if charge else "")
    mix_bn = (f"{centre} এর σ বন্ধন {attached}টি + মুক্তজোড় {lone_pairs}টি = {steric}টি ইলেকট্রন জোড়ের অঞ্চল, "
              f"তাই সংকরণ {SUP[hybrid]}।")
    mix_en = (f"{centre} has {attached} σ bond(s) + {lone_pairs} lone pair(s) = {steric} electron-pair regions, "
              f"so the hybridization is {SUP[hybrid]}.")
    why_bn = f"{steric}টি অঞ্চল সবচেয়ে দূরে সরে থাকে; মুক্তজোড় থাকলে বন্ধন কোণ একটু কমে। আকৃতি {shape_bn}, কোণ প্রায় {angle}°।"
    why_en = (f"The {steric} regions spread as far apart as possible; lone pairs squeeze the bond angle a little. "
              f"Shape: {shape_en}, angle about {angle}°.")
    return {
        "id": formula.strip().replace(" ", ""), "formula": pretty,
        "name_bn": pretty, "name_en": pretty, "names": [],
        "center": centre, "hybrid": hybrid, "shape_bn": shape_bn, "shape_en": shape_en,
        "angle": angle, "angle_label": f"{terminals[0]}–{centre}–{terminals[1]}",
        "angle_text": f"প্রায় {angle}° / about {angle}°",
        "sigma": attached, "pi": 0, "lone_pairs": lone_pairs,
        "boxes": {"ground": ground, "excited": None, "hybrid": hybrid_boxes},
        "mix_bn": mix_bn, "mix_en": mix_en, "why_bn": why_bn, "why_en": why_en,
        "atoms": atoms, "bonds": bonds, "lone": lone, "centers": [0],
        "angle_at": [1, 0, 2], "generated": True,
    }
