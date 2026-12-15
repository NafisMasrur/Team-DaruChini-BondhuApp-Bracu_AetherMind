"""HSC (Class 11-12) Physics, Chemistry, and Higher Math problem-type solvers (1st & 2nd Papers).

Every solver computes exact deterministic answers in Python/SymPy and attaches
the Bangladeshi HSC textbook citation (Shahjahan Tapan & Ishak Sir, Hazari & Nag,
Ketab Uddin & Ruponti Prakashani) via source_override.
"""
import math
import re

import sympy as sp

from ..hsc_books import source_info
from ..textutil import to_ascii_digits, to_bn_digits
from .base import Result, Step, has, register, Solver

bn = to_bn_digits
PHY = "physics"
CHEM = "chemistry"
MATH = "math"


def _fmt(v: float) -> str:
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return f"{v:.4f}".rstrip("0").rstrip(".")


def _parse_vec(s: str) -> tuple[float, float, float] | None:
    """Parse 3D vector like '2i + 3j - 4k' or '2i - j + k'."""
    s = s.replace(" ", "").replace("−", "-")
    if not any(c in s for c in ("i", "j", "k")):
        return None
    coeffs = {"i": 0.0, "j": 0.0, "k": 0.0}
    matched = False
    for m in re.finditer(r"([+-]?\d*(?:\.\d+)?)\*?([ijk])", s):
        matched = True
        raw, axis = m.group(1), m.group(2)
        val = 1.0 if raw in ("", "+") else (-1.0 if raw == "-" else float(raw))
        coeffs[axis] += val
    return (coeffs["i"], coeffs["j"], coeffs["k"]) if matched else None


# ================================================================ 1. HSC Physics 1st Paper Ch 2: Vector

def _rec_vector(text: str):
    t = to_ascii_digits(text).lower().replace("î", "i").replace("ĵ", "j").replace("k̂", "k")
    if not has(text, "vector", "ভেক্টর", "dot", "cross", "ডট", "ক্রস", "a.b", "axb"):
        return None
    # Split into vector expressions (must have >=2 components or follow '=' to avoid matching 'i' in English words like 'find')
    parts = re.findall(r"(?<![a-z])(?:[+-]?\s*\d*(?:\.\d+)?\s*[ijk](?:\s*[+-]\s*\d*(?:\.\d+)?\s*[ijk])+)(?![a-z])", t)
    vecs = [v for p in parts if (v := _parse_vec(p)) is not None]
    if len(vecs) < 2:
        return None
    want = "cross" if has(text, "cross", "ক্রস", "×", "area", "ক্ষেত্রফল") else ("angle" if has(text, "angle", "কোণ") else "dot")
    return {"a": vecs[0], "b": vecs[1], "want": want}


def _solve_vector(p: dict) -> Result:
    ax, ay, az = p["a"]
    bx, by, bz = p["b"]
    dot = ax * bx + ay * by + az * bz
    cx, cy, cz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    cmag = math.sqrt(cx * cx + cy * cy + cz * cz)
    amag = math.sqrt(ax * ax + ay * ay + az * az)
    bmag = math.sqrt(bx * bx + by * by + bz * bz)
    src = source_info("physics", 1, 2, "ভেক্টর", "Vectors")
    steps = [
        Step(bn(f"A = ({_fmt(ax)}, {_fmt(ay)}, {_fmt(az)}), B = ({_fmt(bx)}, {_fmt(by)}, {_fmt(bz)})"),
             f"A = ({_fmt(ax)}, {_fmt(ay)}, {_fmt(az)}), B = ({_fmt(bx)}, {_fmt(by)}, {_fmt(bz)})"),
        Step(bn(f"ডট গুণন A·B = ({_fmt(ax)})({_fmt(bx)}) + ({_fmt(ay)})({_fmt(by)}) + ({_fmt(az)})({_fmt(bz)}) = {_fmt(dot)}"),
             f"Dot product A·B = {_fmt(dot)}"),
    ]
    if p["want"] == "cross":
        ans_en = f"|A × B| = {_fmt(cmag)} (vector: {_fmt(cx)}i + {_fmt(cy)}j + {_fmt(cz)}k)"
        ans_bn = f"|A × B| = {_fmt(cmag)} ({_fmt(cx)}i + {_fmt(cy)}j + {_fmt(cz)}k)"
        steps.append(Step(bn(f"ক্রস গুণন |A × B| = {_fmt(cmag)}"), f"Cross product |A × B| = {_fmt(cmag)}"))
        val = cmag
    elif p["want"] == "angle":
        cos_t = max(-1.0, min(1.0, dot / (amag * bmag))) if amag and bmag else 0.0
        deg = math.degrees(math.acos(cos_t))
        ans_en, ans_bn = f"θ = {_fmt(deg)}°", f"θ = {_fmt(deg)}°"
        steps.append(Step(bn(f"cosθ = (A·B)/(|A||B|) = {_fmt(cos_t)} ⇒ θ = {_fmt(deg)}°"), f"cosθ = {_fmt(cos_t)} ⇒ θ = {_fmt(deg)}°"))
        val = deg
    else:
        ans_en, ans_bn = f"A·B = {_fmt(dot)}", f"A·B = {_fmt(dot)}"
        val = dot
    return Result("hsc_phy_vector", ans_en, bn(ans_bn), steps,
                  "ডট গুণন A·B = AxBx + AyBy + AzBz এবং ক্রস গুণন নির্ণায়ক পদ্ধতিতে বের করো।",
                  "Use A·B = AxBx + AyBy + AzBz for dot product and determinant form for A × B.",
                  val, {"subject": PHY, "source_override": src})


register(Solver("hsc_phy_vector", 2, "ভেক্টর ডট ও ক্রস গুণন (HSC)", "Vector dot & cross product (HSC)",
                {"a": "vector A", "b": "vector B", "want": "dot|cross|angle"},
                _rec_vector, _solve_vector,
                ["Find the dot product of A = 2i + 3j - k and B = i - 2j + 4k",
                 "A = 2i + 3j + k এবং B = i + 2j - k ভেক্টরদ্বয়ের মধ্যবর্তী কোণ কত?"], PHY))


# ================================================================ 2. HSC Physics 1st Paper Ch 3: Projectile

def _rec_projectile(text: str):
    if not has(text, "projectile", "প্রাস", "নিক্ষেপ", "নিক্ষিপ্ত", "launched", "thrown at"):
        return None
    t = to_ascii_digits(text).lower()
    u_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:m/s|ms\^-?1|ms⁻¹|মি\./সে\.|মিটার/সেকেন্ড)", t)
    ang_m = re.search(r"(\d+(?:\.\d+)?)\s*(?:°|deg|degree|ডিগ্রি)", t)
    if not (u_m and ang_m):
        return None
    want = "height" if has(text, "maximum height", "সর্বোচ্চ উচ্চতা", "উচ্চতা") else (
        "time" if has(text, "time of flight", "বিচরণকাল", "উড্ডয়নকাল") else "range"
    )
    return {"u": float(u_m.group(1)), "angle": float(ang_m.group(1)), "want": want}


def _solve_projectile(p: dict) -> Result:
    u, deg, g = p["u"], p["angle"], 9.8
    rad = math.radians(deg)
    R = (u ** 2) * math.sin(2 * rad) / g
    H = (u ** 2) * (math.sin(rad) ** 2) / (2 * g)
    T = 2 * u * math.sin(rad) / g
    src = source_info("physics", 1, 3, "গতিবিদ্যা", "Dynamics")
    steps = [
        Step(bn(f"u = {_fmt(u)} m/s, θ = {_fmt(deg)}°, g = 9.8 m/s²"), f"u = {_fmt(u)} m/s, θ = {_fmt(deg)}°, g = 9.8 m/s²"),
        Step(bn(f"অনুভূমিক পাল্লা R = u²sin(2θ)/g = {_fmt(R)} m"), f"Horizontal range R = u²sin(2θ)/g = {_fmt(R)} m"),
        Step(bn(f"সর্বোচ্চ উচ্চতা H = u²sin²θ/(2g) = {_fmt(H)} m; বিচরণকাল T = 2u sinθ/g = {_fmt(T)} s"),
             f"Max height H = {_fmt(H)} m; time of flight T = {_fmt(T)} s"),
    ]
    if p["want"] == "height":
        ans_en, ans_bn, val = f"H = {_fmt(H)} m", f"সর্বোচ্চ উচ্চতা H = {_fmt(H)} মিটার", H
    elif p["want"] == "time":
        ans_en, ans_bn, val = f"T = {_fmt(T)} s", f"বিচরণকাল T = {_fmt(T)} সেকেন্ড", T
    else:
        ans_en, ans_bn, val = f"R = {_fmt(R)} m (H = {_fmt(H)} m)", f"পাল্লা R = {_fmt(R)} মিটার (H = {_fmt(H)} মিটার)", R
    return Result("hsc_phy_projectile", ans_en, bn(ans_bn), steps,
                  "প্রাসের পাল্লা R = u²sin(2θ)/g এবং সর্বোচ্চ উচ্চতা H = u²sin²θ/(2g)।",
                  "Use R = u²sin(2θ)/g and H = u²sin²θ/(2g).",
                  val, {"subject": PHY, "source_override": src})


register(Solver("hsc_phy_projectile", 3, "প্রাসের গতি (HSC)", "Projectile motion (HSC)",
                {"u": "initial speed m/s", "angle": "launch angle deg", "want": "range|height|time"},
                _rec_projectile, _solve_projectile,
                ["Find the range of a projectile launched at 30 m/s at 45°",
                 "৪০ m/s বেগে ৩০° কোণে নিক্ষিপ্ত প্রাসের সর্বোচ্চ উচ্চতা কত?"], PHY))


# ================================================================ 3. HSC Physics 1st Paper Ch 8: SHM / Pendulum

def _rec_shm(text: str):
    if not has(text, "pendulum", "সরল দোলক", "দোলক", " দোলনকাল", "time period", "দোলন"):
        return None
    t = to_ascii_digits(text).lower()
    lm = re.search(r"(\d+(?:\.\d+)?)\s*(?:m\b|মিটার|cm|সেমি)", t)
    if not lm:
        return None
    L = float(lm.group(1))
    if "cm" in lm.group(0) or "সেমি" in lm.group(0):
        L /= 100.0
    return {"L": L}


def _solve_shm(p: dict) -> Result:
    L, g = p["L"], 9.8
    T = 2 * math.pi * math.sqrt(L / g)
    src = source_info("physics", 1, 8, "পর্যাবৃত্ত গতি", "Periodic Motion")
    steps = [
        Step(bn(f"কার্যকর দৈর্ঘ্য L = {_fmt(L)} m, g = 9.8 m/s²"), f"Effective length L = {_fmt(L)} m, g = 9.8 m/s²"),
        Step(bn(f"দোলনকাল T = 2π√(L/g) = 2π√({_fmt(L)}/9.8) = {_fmt(T)} s"), f"Time period T = 2π√(L/g) = {_fmt(T)} s"),
    ]
    return Result("hsc_phy_shm", f"T = {_fmt(T)} s", bn(f"দোলনকাল T = {_fmt(T)} সেকেন্ড"), steps,
                  "সরল দোলকের সূত্র T = 2π√(L/g) ব্যবহার করো।", "Use T = 2π√(L/g).",
                  T, {"subject": PHY, "source_override": src})


register(Solver("hsc_phy_shm", 8, "সরল দোলক ও পর্যাবৃত্ত গতি (HSC)", "Simple pendulum & SHM (HSC)",
                {"L": "length in m"}, _rec_shm, _solve_shm,
                ["Find the time period of a simple pendulum of length 1 m"], PHY))


# ================================================================ 4. HSC Physics 2nd Paper Ch 1: Carnot Efficiency

def _rec_thermo(text: str):
    if not has(text, "carnot", "কার্নো", "কর্মদক্ষতা", "efficiency", "heat engine", "তাপ ইঞ্জিন"):
        return None
    t = to_ascii_digits(text).lower()
    temps = re.findall(r"(-?\d+(?:\.\d+)?)\s*(?:°?\s*c\b|°\s*সে\.|k\b|kelvin|কেলভিন)", t)
    if len(temps) < 2:
        return None
    vals = []
    for m in re.finditer(r"(-?\d+(?:\.\d+)?)\s*(°?\s*c\b|°\s*সে\.|k\b|kelvin|কেলভিন)", t):
        v = float(m.group(1))
        if "c" in m.group(2) or "সে" in m.group(2):
            v += 273.15
        vals.append(v)
    t_high, t_low = max(vals[0], vals[1]), min(vals[0], vals[1])
    if t_high <= 0:
        return None
    return {"T1": t_high, "T2": t_low}


def _solve_thermo(p: dict) -> Result:
    T1, T2 = p["T1"], p["T2"]
    eff = (1.0 - T2 / T1) * 100.0
    src = source_info("physics", 2, 1, "তাপগতিবিদ্যা", "Thermodynamics")
    steps = [
        Step(bn(f"উৎসের তাপমাত্রা T₁ = {_fmt(T1)} K, তাপগ্রাহকের তাপমাত্রা T₂ = {_fmt(T2)} K"),
             f"Source T₁ = {_fmt(T1)} K, Sink T₂ = {_fmt(T2)} K"),
        Step(bn(f"কর্মদক্ষতা η = (1 − T₂/T₁) × 100% = (1 − {_fmt(T2)}/{_fmt(T1)}) × 100% = {_fmt(eff)}%"),
             f"Efficiency η = (1 − T₂/T₁) × 100% = {_fmt(eff)}%"),
    ]
    return Result("hsc_phy_thermo", f"η = {_fmt(eff)}%", bn(f"কর্মদক্ষতা η = {_fmt(eff)}%"), steps,
                  "তাপমাত্রা কেলভিনে (K = °C + 273.15) নিয়ে η = (1 − T₂/T₁)×100% বসাও।",
                  "Convert °C to Kelvin first, then use η = (1 − T₂/T₁)×100%.",
                  eff, {"subject": PHY, "source_override": src})


register(Solver("hsc_phy_thermo", 1, "কার্নো ইঞ্জিন ও তাপগতিবিদ্যা (HSC)", "Carnot engine efficiency (HSC)",
                {"T1": "source K", "T2": "sink K"}, _rec_thermo, _solve_thermo,
                ["A Carnot engine operates between 227°C and 27°C. Find its efficiency."], PHY))


# ================================================================ 5. HSC Physics 2nd Paper Ch 8: Relativity

def _rec_relativity(text: str):
    if not has(text, "relativity", "আপেক্ষিকতা", "time dilation", "dilated time", "কাল দীর্ঘায়ন", "e = mc", "mc^2", "mc²"):
        return None
    t = to_ascii_digits(text).lower()
    if has(text, "e = mc", "mc^2", "mc²", "শক্তি", "energy"):
        mm = re.search(r"(\d+(?:\.\d+)?)\s*(?:kg|কেজি|g\b|গ্রাম)", t)
        if mm:
            m_val = float(mm.group(1))
            if "g" in mm.group(0) and "k" not in mm.group(0):
                m_val /= 1000.0
            return {"kind": "energy", "m": m_val}
    vm = re.search(r"(\d+(?:\.\d+)?)\s*c\b", t)
    tm = re.search(r"(\d+(?:\.\d+)?)\s*(?:s\b|sec|years?|বছর|সেকেন্ড)", t)
    if vm and tm and float(vm.group(1)) < 1:
        return {"kind": "time", "v_c": float(vm.group(1)), "t0": float(tm.group(1))}
    return None


def _solve_relativity(p: dict) -> Result:
    src = source_info("physics", 2, 8, "আধুনিক পদার্থবিজ্ঞানের সূচনা", "Modern Physics")
    if p["kind"] == "energy":
        c = 3e8
        E = p["m"] * c * c
        steps = [Step(bn(f"E = mc² = {_fmt(p['m'])} × (3×10⁸)² = {E:.3e} J"), f"E = mc² = {E:.3e} J")]
        return Result("hsc_phy_relativity", f"E = {E:.3e} J", bn(f"E = {E:.3e} জুল"), steps,
                      "আইনস্টাইনের সূত্র E = mc² ব্যবহার করো।", "Use Einstein's E = mc².",
                      E, {"subject": PHY, "source_override": src})
    t_dil = p["t0"] / math.sqrt(1 - p["v_c"] ** 2)
    steps = [Step(bn(f"t = t₀ / √(1 − v²/c²) = {_fmt(p['t0'])} / √(1 − {_fmt(p['v_c'])}²) = {_fmt(t_dil)}"),
                  f"t = t₀ / √(1 − v²/c²) = {_fmt(t_dil)}")]
    return Result("hsc_phy_relativity", f"t = {_fmt(t_dil)}", bn(f"কাল দীর্ঘায়ন t = {_fmt(t_dil)}"), steps,
                  "t = t₀ / √(1 − v²/c²) সূত্র ব্যবহার করো।", "Use t = t₀ / √(1 − v²/c²).",
                  t_dil, {"subject": PHY, "source_override": src})


register(Solver("hsc_phy_relativity", 8, "আপেক্ষিকতা (HSC)", "Relativity (HSC)",
                {"kind": "energy|time"}, _rec_relativity, _solve_relativity,
                ["A clock moves at 0.6c for 10 years proper time. Find dilated time."], PHY))


# ================================================================ 6. HSC Chemistry 1st Paper Ch 4: Kp & Kc

def _rec_kp_kc(text: str):
    if not has(text, "kp", "kc"):
        return None
    t = to_ascii_digits(text).lower()
    kc_m = re.search(r"kc\s*=\s*(\d+(?:\.\d+)?)", t)
    kp_m = re.search(r"kp\s*=\s*(\d+(?:\.\d+)?)", t)
    dn_m = re.search(r"(?:Δn|dn|delta\s*n)\s*=\s*(-?\d+(?:\.\d+)?)", t)
    t_m = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:°?\s*c\b|°\s*সে\.|k\b|kelvin|কেলভিন)", t)
    if not (dn_m and t_m and (kc_m or kp_m)):
        return None
    temp = float(t_m.group(1))
    if "c" in t_m.group(0) or "সে" in t_m.group(0):
        temp += 273.15
    if kc_m:
        return {"given": "kc", "val": float(kc_m.group(1)), "dn": float(dn_m.group(1)), "T": temp}
    return {"given": "kp", "val": float(kp_m.group(1)), "dn": float(dn_m.group(1)), "T": temp}


def _solve_kp_kc(p: dict) -> Result:
    R = 0.0821
    src = source_info("chemistry", 1, 4, "রাসায়নিক পরিবর্তন", "Chemical Changes")
    factor = (R * p["T"]) ** p["dn"]
    if p["given"] == "kc":
        kp = p["val"] * factor
        steps = [Step(bn(f"Kp = Kc(RT)^Δn = {_fmt(p['val'])} × (0.0821 × {_fmt(p['T'])})^{_fmt(p['dn'])} = {_fmt(kp)}"),
                      f"Kp = Kc(RT)^Δn = {_fmt(kp)}")]
        return Result("hsc_chem_kp_kc", f"Kp = {_fmt(kp)}", bn(f"Kp = {_fmt(kp)}"), steps,
                      "সূত্র: Kp = Kc(RT)^Δn, এখানে R = 0.0821 L·atm/(mol·K)।", "Use Kp = Kc(RT)^Δn with R = 0.0821.",
                      kp, {"subject": CHEM, "source_override": src})
    kc = p["val"] / factor
    steps = [Step(bn(f"Kc = Kp / (RT)^Δn = {_fmt(kc)}"), f"Kc = Kp / (RT)^Δn = {_fmt(kc)}")]
    return Result("hsc_chem_kp_kc", f"Kc = {_fmt(kc)}", bn(f"Kc = {_fmt(kc)}"), steps,
                  "সূত্র: Kp = Kc(RT)^Δn।", "Use Kp = Kc(RT)^Δn.",
                  kc, {"subject": CHEM, "source_override": src})


register(Solver("hsc_chem_kp_kc", 4, "Kp ও Kc সম্পর্ক (HSC)", "Kp and Kc relation (HSC)",
                {"given": "kc|kp", "val": "value", "dn": "Δn", "T": "K"}, _rec_kp_kc, _solve_kp_kc,
                ["Calculate Kp if Kc = 2.5, dn = 1 at 27°C"], CHEM))


# ================================================================ 7. HSC Chemistry 2nd Paper Ch 1: Ideal Gas (PV=nRT)

def _rec_ideal_gas(text: str):
    if not has(text, "pv = nrt", "pv=nrt", "ideal gas", "আদর্শ গ্যাস", "atm", "বায়ুমণ্ডলীয়"):
        return None
    t = to_ascii_digits(text).lower()
    pm = re.search(r"(\d+(?:\.\d+)?)\s*atm", t)
    vm = re.search(r"(\d+(?:\.\d+)?)\s*(?:l\b|liter|litre|লিটার)", t)
    nm = re.search(r"(\d+(?:\.\d+)?)\s*(?:mol|moles|মোল)", t)
    tm = re.search(r"(-?\d+(?:\.\d+)?)\s*(?:°?\s*c\b|k\b|kelvin)", t)
    if not tm:
        return None
    T = float(tm.group(1)) + (273.15 if "c" in tm.group(0) else 0.0)
    if pm and nm and not vm:
        return {"want": "V", "P": float(pm.group(1)), "n": float(nm.group(1)), "T": T}
    if vm and nm and not pm:
        return {"want": "P", "V": float(vm.group(1)), "n": float(nm.group(1)), "T": T}
    if pm and vm and not nm:
        return {"want": "n", "P": float(pm.group(1)), "V": float(vm.group(1)), "T": T}
    return None


def _solve_ideal_gas(p: dict) -> Result:
    R = 0.0821
    src = source_info("chemistry", 2, 1, "পরিবেশ রসায়ন", "Environmental Chemistry")
    if p["want"] == "V":
        V = p["n"] * R * p["T"] / p["P"]
        steps = [Step(bn(f"V = nRT/P = {_fmt(p['n'])}×0.0821×{_fmt(p['T'])}/{_fmt(p['P'])} = {_fmt(V)} L"), f"V = nRT/P = {_fmt(V)} L")]
        return Result("hsc_chem_gas", f"V = {_fmt(V)} L", bn(f"আয়তন V = {_fmt(V)} লিটার"), steps,
                      "PV = nRT সূত্র ব্যবহার করো (R = 0.0821)।", "Use PV = nRT.", V, {"subject": CHEM, "source_override": src})
    if p["want"] == "P":
        P = p["n"] * R * p["T"] / p["V"]
        steps = [Step(bn(f"P = nRT/V = {_fmt(P)} atm"), f"P = nRT/V = {_fmt(P)} atm")]
        return Result("hsc_chem_gas", f"P = {_fmt(P)} atm", bn(f"চাপ P = {_fmt(P)} atm"), steps,
                      "PV = nRT সূত্র ব্যবহার করো।", "Use PV = nRT.", P, {"subject": CHEM, "source_override": src})
    n = p["P"] * p["V"] / (R * p["T"])
    steps = [Step(bn(f"n = PV/(RT) = {_fmt(n)} mol"), f"n = PV/(RT) = {_fmt(n)} mol")]
    return Result("hsc_chem_gas", f"n = {_fmt(n)} mol", bn(f"মোল n = {_fmt(n)}"), steps,
                  "PV = nRT সূত্র ব্যবহার করো।", "Use PV = nRT.", n, {"subject": CHEM, "source_override": src})


register(Solver("hsc_chem_gas", 1, "আদর্শ গ্যাস সমীকরণ PV = nRT (HSC)", "Ideal gas law PV = nRT (HSC)",
                {"want": "V|P|n"}, _rec_ideal_gas, _solve_ideal_gas,
                ["Find the volume of 2 mol ideal gas at 1 atm and 27°C"], CHEM))


# ================================================================ 8. HSC Chemistry 2nd Paper Ch 4: Faraday's Law

def _rec_faraday(text: str):
    if not has(text, "faraday", "ফ্যারাডে", "electrolysis", "তড়িৎ বিশ্লেষণ", "deposited", "সঞ্চিত"):
        return None
    t = to_ascii_digits(text).lower()
    im = re.search(r"(\d+(?:\.\d+)?)\s*(?:a\b|amp|অ্যাম্পিয়ার)", t)
    tm = re.search(r"(\d+(?:\.\d+)?)\s*(?:s\b|sec|min|মিনিট|সেকেন্ড|hr|hour|ঘণ্টা)", t)
    if not (im and tm):
        return None
    I = float(im.group(1))
    sec = float(tm.group(1))
    if any(w in tm.group(0) for w in ("min", "মিনিট")):
        sec *= 60
    elif any(w in tm.group(0) for w in ("hr", "hour", "ঘণ্টা")):
        sec *= 3600
    # Metal defaults: Cu (63.5, n=2), Ag (108, n=1), Zn (65.4, n=2), Al (27, n=3)
    M, n = 63.5, 2
    if has(text, "silver", "ag", "রুপা"):
        M, n = 108.0, 1
    elif has(text, "zinc", "zn", "জিংক"):
        M, n = 65.4, 2
    elif has(text, "al", "aluminium", "aluminum", "অ্যালুমিনিয়াম"):
        M, n = 27.0, 3
    return {"I": I, "t": sec, "M": M, "n": n}


def _solve_faraday(p: dict) -> Result:
    F = 96500.0
    W = p["M"] * p["I"] * p["t"] / (p["n"] * F)
    src = source_info("chemistry", 2, 4, "তড়িৎ রসায়ন", "Electrochemistry")
    steps = [
        Step(bn(f"W = MIt/(nF) = ({_fmt(p['M'])} × {_fmt(p['I'])} × {_fmt(p['t'])}) / ({p['n']} × 96500) = {_fmt(W)} g"),
             f"W = MIt/(nF) = {_fmt(W)} g"),
    ]
    return Result("hsc_chem_faraday", f"W = {_fmt(W)} g", bn(f"সঞ্চিত ভর W = {_fmt(W)} গ্রাম"), steps,
                  "ফ্যারাডের প্রথম সূত্র W = MIt/(nF), যেখানে F = 96500 C।",
                  "Use Faraday's law W = MIt/(nF) with F = 96500 C.",
                  W, {"subject": CHEM, "source_override": src})


register(Solver("hsc_chem_faraday", 4, "ফ্যারাডের তড়িৎ বিশ্লেষণ সূত্র (HSC)", "Faraday's law of electrolysis (HSC)",
                {"I": "current A", "t": "time s", "M": "molar mass", "n": "valency"},
                _rec_faraday, _solve_faraday,
                ["Find mass of Cu deposited by 2 A current for 965 s (Faraday)"], CHEM))


# ================================================================ 9. HSC Higher Math 1st Paper Ch 1: Matrix Determinant

def _rec_matrix(text: str):
    if not has(text, "determinant", "নির্ণায়ক", "matrix", "ম্যাট্রিক্স", "inverse", "বিপরীত"):
        return None
    t = to_ascii_digits(text)
    m = re.search(r"\[\s*\[\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\]\s*,\s*\[\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\]\s*\]", t)
    if not m:
        return None
    return {"vals": [float(m.group(i)) for i in range(1, 5)]}


def _solve_matrix(p: dict) -> Result:
    a, b, c, d = p["vals"]
    det = a * d - b * c
    src = source_info("higher_math", 1, 1, "ম্যাট্রিক্স ও নির্ণায়ক", "Matrices & Determinants")
    steps = [Step(bn(f"det(A) = ({_fmt(a)})({_fmt(d)}) − ({_fmt(b)})({_fmt(c)}) = {_fmt(det)}"),
                  f"det(A) = ({_fmt(a)})({_fmt(d)}) − ({_fmt(b)})({_fmt(c)}) = {_fmt(det)}")]
    return Result("hsc_math_matrix", f"det = {_fmt(det)}", bn(f"নির্ণায়ক = {_fmt(det)}"), steps,
                  "2×2 ম্যাট্রিক্সের নির্ণায়ক = ad − bc।", "Determinant of 2×2 matrix = ad − bc.",
                  det, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_matrix", 1, "ম্যাট্রিক্স ও নির্ণায়ক (HSC)", "Matrices & Determinants (HSC)",
                {"vals": "[a, b, c, d]"}, _rec_matrix, _solve_matrix,
                ["Find the determinant of matrix [[4, 3], [2, 5]]"], MATH))


# ================================================================ 10. HSC Higher Math 1st Paper Ch 3: Straight Line

def _rec_line(text: str):
    if not has(text, "slope", "ঢাল", "straight line", "সরলরেখা", "distance between", "মধ্যবিন্দু", "midpoint"):
        return None
    t = to_ascii_digits(text)
    pts = re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", t)
    if len(pts) < 2:
        return None
    want = "distance" if has(text, "distance", "দূরত্ব") else ("midpoint" if has(text, "midpoint", "মধ্যবিন্দু") else "slope")
    return {"p1": (float(pts[0][0]), float(pts[0][1])), "p2": (float(pts[1][0]), float(pts[1][1])), "want": want}


def _solve_line(p: dict) -> Result:
    x1, y1 = p["p1"]
    x2, y2 = p["p2"]
    src = source_info("higher_math", 1, 3, "সরলরেখা", "Straight Lines")
    if p["want"] == "distance":
        d = math.hypot(x2 - x1, y2 - y1)
        steps = [Step(bn(f"d = √(({_fmt(x2)}−{_fmt(x1)})² + ({_fmt(y2)}−{_fmt(y1)})²) = {_fmt(d)}"), f"d = {_fmt(d)}")]
        return Result("hsc_math_line", f"d = {_fmt(d)}", bn(f"দূরত্ব = {_fmt(d)}"), steps,
                      "দুই বিন্দুর দূরত্ব √((x₂−x₁)² + (y₂−y₁)²)।", "Use √((x₂−x₁)² + (y₂−y₁)²).", d, {"subject": MATH, "source_override": src})
    if p["want"] == "midpoint":
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ans = f"({_fmt(mx)}, {_fmt(my)})"
        steps = [Step(bn(f"মধ্যবিন্দু = (({ _fmt(x1) }+{ _fmt(x2) })/2, ({ _fmt(y1) }+{ _fmt(y2) })/2) = {ans}"), f"Midpoint = {ans}")]
        return Result("hsc_math_line", ans, bn(ans), steps, "মধ্যবিন্দু ((x₁+x₂)/2, (y₁+y₂)/2)।", "Midpoint ((x₁+x₂)/2, (y₁+y₂)/2).", ans, {"subject": MATH, "source_override": src})
    if x2 == x1:
        raise ValueError("vertical line")
    m = (y2 - y1) / (x2 - x1)
    steps = [Step(bn(f"ঢাল m = (y₂−y₁)/(x₂−x₁) = ({_fmt(y2)}−{_fmt(y1)})/({_fmt(x2)}−{_fmt(x1)}) = {_fmt(m)}"), f"Slope m = {_fmt(m)}")]
    return Result("hsc_math_line", f"m = {_fmt(m)}", bn(f"ঢাল m = {_fmt(m)}"), steps,
                  "ঢাল m = (y₂−y₁)/(x₂−x₁)।", "Slope m = (y₂−y₁)/(x₂−x₁).", m, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_line", 3, "সরলরেখা, ঢাল ও দূরত্ব (HSC)", "Straight lines, slope & distance (HSC)",
                {"p1": "(x1,y1)", "p2": "(x2,y2)", "want": "slope|distance|midpoint"},
                _rec_line, _solve_line,
                ["Find the slope of the line through (1, 2) and (3, 6)"], MATH))


# ================================================================ 11. HSC Higher Math 2nd Paper Ch 3: Complex Numbers

def _rec_complex(text: str):
    if not has(text, "modulus", "argument", "মডুলাস", "আর্গুমেন্ট", "complex", "জটিল"):
        return None
    t = to_ascii_digits(text).replace(" ", "").replace("−", "-")
    m = re.search(r"(-?\d+(?:\.\d+)?)([+-]\d*(?:\.\d+)?)i\b", t)
    if not m:
        return None
    a = float(m.group(1))
    b_raw = m.group(2)
    b = 1.0 if b_raw == "+" else (-1.0 if b_raw == "-" else float(b_raw))
    return {"a": a, "b": b}


def _solve_complex(p: dict) -> Result:
    a, b = p["a"], p["b"]
    mod = math.hypot(a, b)
    arg_deg = math.degrees(math.atan2(b, a))
    src = source_info("higher_math", 2, 3, "জটিল সংখ্যা", "Complex Numbers")
    steps = [
        Step(bn(f"মডুলাস |z| = √({_fmt(a)}² + {_fmt(b)}²) = {_fmt(mod)}"), f"Modulus |z| = {_fmt(mod)}"),
        Step(bn(f"আর্গুমেন্ট θ = tan⁻¹({_fmt(b)}/{_fmt(a)}) = {_fmt(arg_deg)}°"), f"Argument θ = {_fmt(arg_deg)}°"),
    ]
    return Result("hsc_math_complex", f"|z| = {_fmt(mod)}, arg = {_fmt(arg_deg)}°",
                  bn(f"|z| = {_fmt(mod)}, আর্গুমেন্ট = {_fmt(arg_deg)}°"), steps,
                  "মডুলাস = √(a²+b²) এবং আর্গুমেন্ট = tan⁻¹(b/a)।", "Modulus = √(a²+b²), argument = tan⁻¹(b/a).",
                  mod, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_complex", 3, "জটিল সংখ্যার মডুলাস ও আর্গুমেন্ট (HSC)", "Complex number modulus & argument (HSC)",
                {"a": "real", "b": "imag"}, _rec_complex, _solve_complex,
                ["Find the modulus and argument of 3 + 4i"], MATH))


# ================================================================ 12. HSC Higher Math 1st Paper Ch 5: Permutations & Combinations

def _rec_perm_comb(text: str):
    t = to_ascii_digits(text)
    m = re.search(r"\b(\d+)\s*([pPcC])\s*(\d+)\b", t)
    if not m:
        return None
    n, kind, r = int(m.group(1)), m.group(2).upper(), int(m.group(3))
    if r > n or n > 100:
        return None
    return {"n": n, "r": r, "kind": kind}


def _solve_perm_comb(p: dict) -> Result:
    n, r, kind = p["n"], p["r"], p["kind"]
    val = math.perm(n, r) if kind == "P" else math.comb(n, r)
    src = source_info("higher_math", 1, 5, "বিন্যাস ও সমাবেশ", "Permutations & Combinations")
    formula = f"{n}! / ({n}−{r})!" if kind == "P" else f"{n}! / ({r}!({n}−{r})!)"
    steps = [Step(bn(f"{n}{kind}{r} = {formula} = {val}"), f"{n}{kind}{r} = {formula} = {val}")]
    return Result("hsc_math_perm_comb", f"{n}{kind}{r} = {val}", bn(f"{n}{kind}{r} = {val}"), steps,
                  "বিন্যাস nPr = n!/(n−r)! এবং সমাবেশ nCr = n!/(r!(n−r)!)।", "Use nPr or nCr formula.",
                  val, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_perm_comb", 5, "বিন্যাস ও সমাবেশ (HSC)", "Permutations & Combinations (HSC)",
                {"n": "n", "r": "r", "kind": "P|C"}, _rec_perm_comb, _solve_perm_comb,
                ["Calculate 6C2", "5P3 এর মান কত?"], MATH))
