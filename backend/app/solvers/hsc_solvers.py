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
    if len(vecs) == 1 and has(text, "magnitude", "মান", "mod", "মডুলাস", "দৈর্ঘ্য", "length", "একক ভেক্টর", "unit vector"):
        return {"a": vecs[0], "b": None, "want": "magnitude"}
    if len(vecs) < 2:
        return None
    want = "cross" if has(text, "cross", "ক্রস", "×", "area", "ক্ষেত্রফল") else ("angle" if has(text, "angle", "কোণ") else "dot")
    return {"a": vecs[0], "b": vecs[1], "want": want}


def _solve_vector(p: dict) -> Result:
    ax, ay, az = p["a"]
    src = source_info("physics", 1, 2, "ভেক্টর", "Vectors")
    amag = math.sqrt(ax * ax + ay * ay + az * az)
    if p["want"] == "magnitude" or p["b"] is None:
        steps = [
            Step(bn(f"A = ({_fmt(ax)}, {_fmt(ay)}, {_fmt(az)})"), f"A = ({_fmt(ax)}, {_fmt(ay)}, {_fmt(az)})"),
            Step(bn(f"মান |A| = √(({_fmt(ax)})² + ({_fmt(ay)})² + ({_fmt(az)})²) = √({_fmt(ax*ax + ay*ay + az*az)}) = {_fmt(amag)}"),
                 f"Magnitude |A| = √(({_fmt(ax)})² + ({_fmt(ay)})² + ({_fmt(az)})²) = {_fmt(amag)}"),
        ]
        return Result("hsc_phy_vector", f"|A| = {_fmt(amag)}", bn(f"|A| = {_fmt(amag)}"), steps,
                      "ভেক্টরের মান |A| = √(Ax² + Ay² + Az²)।", "Vector magnitude |A| = √(Ax² + Ay² + Az²).",
                      amag, {"subject": PHY, "source_override": src})
    bx, by, bz = p["b"]
    dot = ax * bx + ay * by + az * bz
    cx, cy, cz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    cmag = math.sqrt(cx * cx + cy * cy + cz * cz)
    bmag = math.sqrt(bx * bx + by * by + bz * bz)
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
    dn_m = re.search(r"(?:Δn|δn|dn|delta\s*n)\s*=\s*(-?\d+(?:\.\d+)?)", t)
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
    t = to_ascii_digits(text).lower()
    # Boyle's law (constant temperature): P1 V1 = P2 V2
    if has(text, "স্থির তাপমাত্রায়", "constant temperature", "boyle", "বয়েল") or (has(text, "গ্যাস", "gas") and len(re.findall(r"(\d+(?:\.\d+)?)\s*atm", t)) == 2):
        ps = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*(?:atm|pa|mmhg|torr|kpa)", t)]
        vs = [(float(m.group(1)), m.group(2)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(ml|মিলিলিটার|l\b|liter|litre|লিটার)", t)]
        if len(ps) == 2 and len(vs) == 1:
            return {"want": "boyle_V2", "P1": ps[0], "V1": vs[0][0], "P2": ps[1], "v_unit": vs[0][1]}
        if len(ps) == 1 and len(vs) == 2:
            return {"want": "boyle_P2", "P1": ps[0], "V1": vs[0][0], "V2": vs[1][0]}
    # Charles's law (constant pressure): V1/T1 = V2/T2
    if has(text, "স্থির চাপে", "constant pressure", "charles", "চার্লস") or (has(text, "গ্যাস", "gas") and len(re.findall(r"-?\d+(?:\.\d+)?\s*(?:°?\s*c\b|°\s*সে\.|k\b|kelvin|কেলভিন)", t)) == 2):
        ts = []
        for m in re.finditer(r"(-?\d+(?:\.\d+)?)\s*(°?\s*c\b|°\s*সে\.|k\b|kelvin|কেলভিন)", t):
            val = float(m.group(1))
            if "c" in m.group(2) or "সে" in m.group(2):
                val += 273.15
            ts.append(val)
        vs = [(float(m.group(1)), m.group(2)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(ml|মিলিলিটার|l\b|liter|litre|লিটার)", t)]
        if len(ts) == 2 and len(vs) == 1:
            return {"want": "charles_V2", "V1": vs[0][0], "T1": ts[0], "T2": ts[1], "v_unit": vs[0][1]}
    if not has(text, "pv = nrt", "pv=nrt", "ideal gas", "আদর্শ গ্যাস", "atm", "বায়ুমণ্ডলীয়"):
        return None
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
    if p["want"] == "boyle_V2":
        V2 = p["P1"] * p["V1"] / p["P2"]
        u = "mL" if "ml" in p["v_unit"] or "মিলি" in p["v_unit"] else "L"
        steps = [
            Step(bn(f"বয়েলের সূত্র (স্থির তাপমাত্রায়): P₁V₁ = P₂V₂"), "Boyle's law (constant T): P₁V₁ = P₂V₂"),
            Step(bn(f"V₂ = P₁V₁ / P₂ = ({_fmt(p['P1'])} × {_fmt(p['V1'])}) / {_fmt(p['P2'])} = {_fmt(V2)} {u}"),
                 f"V₂ = P₁V₁ / P₂ = {_fmt(V2)} {u}"),
        ]
        return Result("hsc_chem_gas", f"V₂ = {_fmt(V2)} {u}", bn(f"আয়তন V₂ = {_fmt(V2)} {u}"), steps,
                      "স্থির তাপমাত্রায় বয়েলের সূত্র P₁V₁ = P₂V₂ ব্যবহার করো।", "Use Boyle's law P₁V₁ = P₂V₂.",
                      V2, {"subject": CHEM, "source_override": src})
    if p["want"] == "boyle_P2":
        P2 = p["P1"] * p["V1"] / p["V2"]
        steps = [Step(bn(f"P₂ = P₁V₁ / V₂ = ({_fmt(p['P1'])} × {_fmt(p['V1'])}) / {_fmt(p['V2'])} = {_fmt(P2)} atm"),
                      f"P₂ = P₁V₁ / V₂ = {_fmt(P2)} atm")]
        return Result("hsc_chem_gas", f"P₂ = {_fmt(P2)} atm", bn(f"চাপ P₂ = {_fmt(P2)} atm"), steps,
                      "স্থির তাপমাত্রায় বয়েলের সূত্র P₁V₁ = P₂V₂ ব্যবহার করো।", "Use Boyle's law P₁V₁ = P₂V₂.",
                      P2, {"subject": CHEM, "source_override": src})
    if p["want"] == "charles_V2":
        V2 = p["V1"] * p["T2"] / p["T1"]
        u = "mL" if "ml" in p["v_unit"] or "মিলি" in p["v_unit"] else "L"
        steps = [
            Step(bn(f"চার্লসের সূত্র (স্থির চাপে): V₁/T₁ = V₂/T₂; এখানে T₁ = {_fmt(p['T1'])} K, T₂ = {_fmt(p['T2'])} K"),
                 f"Charles's law (constant P): V₁/T₁ = V₂/T₂; T₁ = {_fmt(p['T1'])} K, T₂ = {_fmt(p['T2'])} K"),
            Step(bn(f"V₂ = V₁ × (T₂ / T₁) = {_fmt(p['V1'])} × ({_fmt(p['T2'])} / {_fmt(p['T1'])}) = {_fmt(V2)} {u}"),
                 f"V₂ = V₁ × (T₂ / T₁) = {_fmt(V2)} {u}"),
        ]
        return Result("hsc_chem_gas", f"V₂ = {_fmt(V2)} {u}", bn(f"আয়তন V₂ = {_fmt(V2)} {u}"), steps,
                      "তাপমাত্রাকে কেলভিনে নিয়ে চার্লসের সূত্র V₁/T₁ = V₂/T₂ বসাও।", "Convert °C to Kelvin and use V₁/T₁ = V₂/T₂.",
                      V2, {"subject": CHEM, "source_override": src})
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


# ================================================================ 9. HSC Higher Math 1st Paper Ch 1: Matrix Determinant & Inverse (2x2 & 3x3)

def _rec_matrix(text: str):
    if not has(text, "determinant", "নির্ণায়ক", "matrix", "ম্যাট্রিক্স", "inverse", "বিপরীত"):
        return None
    t = to_ascii_digits(text)
    m = re.search(r"\[\s*(\[\s*-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?){1,2}\s*\](?:\s*,\s*\[\s*-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?){1,2}\s*\]){1,2})\s*\]", t)
    if not m:
        return None
    rows = []
    for rm in re.finditer(r"\[([^\[\]]+)\]", m.group(1)):
        row = [sp.Rational(x.strip()) for x in rm.group(1).split(",")]
        rows.append(row)
    n = len(rows)
    if n not in (2, 3) or any(len(r) != n for r in rows):
        return None
    want = "inverse" if has(text, "inverse", "বিপরীত", "^-1", "⁻¹") else "det"
    return {"rows": [[str(v) for v in r] for r in rows], "want": want}


def _solve_matrix(p: dict) -> Result:
    M = sp.Matrix([[sp.Rational(v) for v in r] for r in p["rows"]])
    n = M.rows
    det = M.det()
    src = source_info("higher_math", 1, 1, "ম্যাট্রিক্স ও নির্ণায়ক", "Matrices & Determinants")
    if p.get("want") == "inverse":
        if det == 0:
            steps = [Step(bn(f"det(A) = 0, তাই এটি ব্যতিক্রমী ম্যাট্রিক্স — বিপরীত ম্যাট্রিক্স বিদ্যমান নয়।"),
                          "det(A) = 0, so the matrix is singular and has no inverse.")]
            return Result("hsc_math_matrix", "No inverse (det = 0)", "বিপরীত ম্যাট্রিক্স নেই (det = ০)", steps,
                          "det(A) ≠ 0 হলেই A⁻¹ = (1/det(A)) adj(A) বিদ্যমান।", "Inverse exists only when det(A) ≠ 0.",
                          None, {"subject": MATH, "source_override": src})
        inv = M.inv()
        inv_rows = [[str(inv[i, j]) for j in range(n)] for i in range(n)]
        inv_str = "[" + ", ".join("[" + ", ".join(r) + "]" for r in inv_rows) + "]"
        dec_rows = [[_fmt(float(inv[i, j])) for j in range(n)] for i in range(n)]
        dec_str = "[" + ", ".join("[" + ", ".join(r) + "]" for r in dec_rows) + "]"
        steps = [
            Step(bn(f"নির্ণায়ক det(A) = {det} (≠ 0, তাই বিপরীত ম্যাট্রিক্স বিদ্যমান)"), f"Determinant det(A) = {det} (≠ 0, invertible)"),
            Step(bn(f"A⁻¹ = (1/{det}) × adj(A) = {inv_str} (দশমিকে: {dec_str})"),
                 f"A⁻¹ = (1/{det}) × adj(A) = {inv_str} (decimal: {dec_str})"),
        ]
        return Result("hsc_math_matrix", f"A⁻¹ = {inv_str} ({dec_str})", bn(f"A⁻¹ = {inv_str} ({dec_str})"), steps,
                      "A⁻¹ = (1/det(A)) · adj(A); 2×2 এর জন্য প্রধান কর্ণ অদলবদল ও গৌণ কর্ণের চিহ্ন পরিবর্তন করো।",
                      "Use A⁻¹ = (1/det(A)) · adj(A).", inv_str, {"subject": MATH, "source_override": src})
    if n == 2:
        a, b, c, d = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
        steps = [Step(bn(f"det(A) = ({a})({d}) − ({b})({c}) = {det}"), f"det(A) = ({a})({d}) − ({b})({c}) = {det}")]
    else:
        steps = [
            Step(bn(f"প্রথম সারি বরাবর বিস্তার করে: det(A) = {M[0,0]}·({M[1,1]}·{M[2,2]} − {M[1,2]}·{M[2,1]}) − {M[0,1]}·({M[1,0]}·{M[2,2]} − {M[1,2]}·{M[2,0]}) + {M[0,2]}·({M[1,0]}·{M[2,1]} − {M[1,1]}·{M[2,0]})"),
                 f"Expand along row 1: det(A) = {det}"),
            Step(bn(f"নির্ণায়ক det(A) = {det}"), f"Determinant det(A) = {det}"),
        ]
    return Result("hsc_math_matrix", f"det = {det}", bn(f"নির্ণায়ক = {det}"), steps,
                  "2×2 এর জন্য ad − bc এবং 3×3 এর জন্য প্রথম সারি বরাবর সহগুণক বিস্তার করো।",
                  "For 2×2 use ad − bc; for 3×3 expand by cofactors.", float(det), {"subject": MATH, "source_override": src})


register(Solver("hsc_math_matrix", 1, "ম্যাট্রিক্স ও নির্ণায়ক (HSC)", "Matrices & Determinants (HSC)",
                {"rows": "2x2 or 3x3 matrix", "want": "det|inverse"}, _rec_matrix, _solve_matrix,
                ["Find the determinant of matrix [[4, 3], [2, 5]]", "Find the inverse of matrix [[4, 7], [2, 6]]"], MATH))


# ================================================================ 10. HSC Higher Math 1st Paper Ch 3: Straight Line

def _rec_line(text: str):
    if not has(text, "slope", "ঢাল", "straight line", "সরলরেখা", "distance", "দূরত্ব", "মধ্যবিন্দু", "midpoint", "perpendicular", "লম্ব"):
        return None
    if has(text, "velocity-time", "v-t", "distance-time", "d-t", "acceleration", "বেগ-সময়", "দূরত্ব-সময়", "ত্বরণ", "graph passes"):
        return None
    t = to_ascii_digits(text).replace("−", "-").replace("–", "-")
    pts = re.findall(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)", t)
    # Perpendicular distance from point (x0, y0) to line ax + by + c = 0
    if len(pts) == 1 and has(text, "perpendicular", "লম্ব", "line", "সরলরেখা", "রেখা"):
        lm = re.search(r"([+-]?\s*\d*(?:\.\d+)?\s*x\s*[+-]\s*\d*(?:\.\d+)?\s*y(?:\s*[+-]\s*\d+(?:\.\d+)?)?)\s*=\s*(-?\d+(?:\.\d+)?)", t.lower())
        if lm:
            return {"want": "perp_dist", "p1": (float(pts[0][0]), float(pts[0][1])), "lhs": lm.group(1), "rhs": lm.group(2)}
    if len(pts) != 2:
        return None
    want = "distance" if has(text, "distance", "দূরত্ব") else ("midpoint" if has(text, "midpoint", "মধ্যবিন্দু") else "slope")
    return {"p1": (float(pts[0][0]), float(pts[0][1])), "p2": (float(pts[1][0]), float(pts[1][1])), "want": want}


def _solve_line(p: dict) -> Result:
    src = source_info("higher_math", 1, 3, "সরলরেখা", "Straight Lines")
    if p["want"] == "perp_dist":
        from .base import parse
        x0, y0 = sp.nsimplify(p["p1"][0]), sp.nsimplify(p["p1"][1])
        xs, ys = sp.symbols("x y")
        expr = sp.expand(parse(p["lhs"], "xy") - parse(p["rhs"], "xy"))
        a = expr.coeff(xs)
        b = expr.coeff(ys)
        c = sp.simplify(expr - a * xs - b * ys)
        num_v = sp.Abs(a * x0 + b * y0 + c)
        den_v = sp.sqrt(a**2 + b**2)
        d = sp.simplify(num_v / den_v)
        d_f = float(d)
        d_str = f"{d}" + (f" = {_fmt(d_f)}" if not d.is_Integer else "")
        steps = [
            Step(bn(f"বিন্দু ({_fmt(float(x0))}, {_fmt(float(y0))}) এবং রেখা {a}x + {b}y + {c} = 0"),
                 f"Point ({_fmt(float(x0))}, {_fmt(float(y0))}) and line {a}x + {b}y + {c} = 0"),
            Step(bn(f"লম্ব দূরত্ব d = |ax₀ + by₀ + c| / √(a² + b²) = |{a}({_fmt(float(x0))}) + {b}({_fmt(float(y0))}) + ({c})| / √({a}² + {b}²) = {num_v} / {den_v} = {d_str}"),
                 f"Perpendicular distance d = |ax₀ + by₀ + c| / √(a² + b²) = {num_v} / {den_v} = {d_str}"),
        ]
        return Result("hsc_math_line", f"d = {d_str}", bn(f"লম্ব দূরত্ব d = {d_str}"), steps,
                      "লম্ব দূরত্বের সূত্র d = |ax₀ + by₀ + c| / √(a² + b²)।",
                      "Use d = |ax₀ + by₀ + c| / √(a² + b²).", d_f, {"subject": MATH, "source_override": src})
    x1, y1 = p["p1"]
    x2, y2 = p["p2"]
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
                {"p1": "(x1,y1)", "p2": "(x2,y2)", "want": "slope|distance|midpoint|perp_dist"},
                _rec_line, _solve_line,
                ["Find the slope of the line through (1, 2) and (3, 6)", "(1, 2) এবং (4, 6) বিন্দু দুটির দূরত্ব কত?"], MATH))


# ================================================================ 11. HSC Higher Math 2nd Paper Ch 3: Complex Numbers

def _parse_complex_expr(s: str) -> sp.Expr | None:
    """Parse a complex expression with i, √, fractions, powers into SymPy using I."""
    from sympy.parsing.sympy_parser import convert_xor, implicit_multiplication_application, parse_expr, standard_transformations
    e = to_ascii_digits(s).replace("−", "-").replace("–", "-").replace("×", "*").replace("÷", "/")
    e = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", e)
    e = e.replace("√", "sqrt")
    # Replace standalone imaginary unit i -> I (not inside 'sin', 'pi', etc.)
    e = re.sub(r"(?<![a-zA-Z])i(?![a-zA-Z])", "I", e)
    e = re.sub(r"(\d)I(?![a-zA-Z])", r"\1*I", e)
    if not e or len(e) > 120 or not re.fullmatch(r"[0-9I+\-*/^(). sqrt]+", e):
        return None
    try:
        return parse_expr(e, local_dict={"I": sp.I, "sqrt": sp.sqrt},
                          global_dict={"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational},
                          transformations=standard_transformations + (implicit_multiplication_application, convert_xor))
    except Exception:
        return None


def _fmt_complex(z: sp.Expr) -> str:
    re_p, im_p = sp.simplify(sp.re(z)), sp.simplify(sp.im(z))
    if im_p == 0:
        return str(re_p)
    if re_p == 0:
        if im_p == 1: return "i"
        if im_p == -1: return "-i"
        return f"{im_p}i"
    sign = "+" if im_p.is_positive or (im_p.is_number and float(im_p.evalf()) >= 0) else "-"
    im_abs = sp.simplify(sp.Abs(im_p))
    im_s = "i" if im_abs == 1 else f"{im_abs}i"
    return f"{re_p} {sign} {im_s}"


def _rec_complex(text: str):
    t = to_ascii_digits(text).replace("−", "-").replace("–", "-")
    # 1. Powers of i: "i^4", "i^7 এর মান কত?"
    m_pow = re.search(r"(?<![a-zA-Z])i\s*\^\s*(-?\d+)", t)
    if m_pow and not re.search(r"[a-hj-z]\s*\^", t.lower()) and not has(
        text, "potential", "battery", "volt", "current", "circuit", "resistance", "velocity", "mass", "force", "বিভব", "ব্যাটারি", "তড়িৎ"
    ):
        return {"kind": "power_i", "n": int(m_pow.group(1))}
    # 2. Square root of complex number: "Find the square root of 3 + 4i" / "3 + 4i এর বর্গমূল"
    if has(text, "square root", "বর্গমূল", "sqrt", "√"):
        m_z = re.search(r"((?:[+-]?\s*(?:√\s*\d+|\d+(?:\.\d+)?)\s*[+-]\s*(?:√\s*\d+|\d*(?:\.\d+)?)\s*i)|(?:[+-]?\s*\d*\s*i))(?![a-zA-Z])", t)
        if m_z and not has(text, "modulus", "argument", "মডুলাস", "আর্গুমেন্ট"):
            z = _parse_complex_expr(m_z.group(1))
            if z is not None and sp.im(z) != 0:
                return {"kind": "sqrt", "raw": m_z.group(1).strip()}
    # 3. Complex simplification / division to a + ib form: e.g. "(1 + i)^3 / (4 + 3i)" or "(2 + 8i) / (3 - 5i)"
    if "/" in t and re.search(r"(?<![a-zA-Z0-9])(?:\d*\s*)?i(?![a-zA-Z])|\d\s*i(?![a-zA-Z])", t):
        m_div = re.search(r"(\([^)]*i[^)]*\)(?:\s*\^\s*\d+)?\s*/\s*\([^)]*i[^)]*\)(?:\s*\^\s*\d+)?)", t)
        if m_div:
            z = _parse_complex_expr(m_div.group(1))
            if z is not None:
                return {"kind": "simplify", "raw": m_div.group(1).strip()}
    # 4. Modulus & argument (supports √3 - i, 3 - 4i before Bangla, pure imaginary -5i, 1 + 4i)
    if has(text, "modulus", "argument", "মডুলাস", "আর্গুমেন্ট", "complex", "জটিল"):
        # Match a ± bi (with optional √) OR pure imaginary ±bi
        m_z = re.search(r"([+-]?\s*(?:√\s*\d+|\d+(?:\.\d+)?)\s*[+-]\s*(?:√\s*\d+|\d*(?:\.\d+)?)\s*i)(?![a-zA-Z])", t)
        if not m_z:
            m_z = re.search(r"(?<![a-zA-Z])([+-]?\s*(?:√\s*\d+|\d*(?:\.\d+)?)\s*i)(?![a-zA-Z])", t)
        if m_z:
            z = _parse_complex_expr(m_z.group(1))
            if z is not None:
                return {"kind": "mod_arg", "raw": m_z.group(1).strip()}
    return None


def _solve_complex(p: dict) -> Result:
    src = source_info("higher_math", 2, 3, "জটিল সংখ্যা", "Complex Numbers")
    kind = p.get("kind", "mod_arg")
    if kind == "power_i":
        n = p["n"]
        r = n % 4
        val_str = {0: "1", 1: "i", 2: "-1", 3: "-i"}[r]
        steps = [
            Step(bn(f"আমরা জানি i² = −1, i³ = −i, i⁴ = 1। এখানে {n} = 4 × {n // 4} + {r}"),
                 f"Since i⁴ = 1, write {n} = 4({n // 4}) + {r}"),
            Step(bn(f"∴ i^{n} = (i⁴)^{n // 4} · i^{r} = 1 · {val_str} = {val_str}"),
                 f"Therefore i^{n} = i^{r} = {val_str}"),
        ]
        return Result("hsc_math_complex", f"i^{n} = {val_str}", bn(f"i^{n} = {val_str}"), steps,
                      "ঘাতকে ৪ দিয়ে ভাগ করে ভাগশেষ (0, 1, 2, 3) দেখো: i⁰=1, i¹=i, i²=-1, i³=-i।",
                      "Divide the exponent by 4 and use the remainder.", val_str, {"subject": MATH, "source_override": src})

    if kind == "simplify":
        z = sp.expand_complex(_parse_complex_expr(p["raw"]))
        re_p, im_p = sp.simplify(sp.re(z)), sp.simplify(sp.im(z))
        ans = _fmt_complex(z)
        steps = [
            Step(bn(f"প্রদত্ত রাশি: {p['raw']}"), f"Given expression: {p['raw']}"),
            Step(bn(f"হরের অনুবন্ধী জটিল সংখ্যা দিয়ে লব ও হরকে গুণ করে সরল করলে পাই: বাস্তব অংশ = {re_p}, কাল্পনিক অংশ = {im_p}"),
                 f"Multiplying numerator and denominator by the conjugate gives real = {re_p}, imag = {im_p}"),
            Step(bn(f"∴ a + ib আকারে মান = {ans}"), f"Standard a + ib form = {ans}"),
        ]
        return Result("hsc_math_complex", ans, bn(ans), steps,
                      "হরের অনুবন্ধী (conjugate) দিয়ে লব ও হরকে গুণ করে i² = −1 বসাও।",
                      "Multiply numerator and denominator by the denominator's conjugate and use i² = −1.",
                      ans, {"subject": MATH, "source_override": src})

    if kind == "sqrt":
        z = sp.expand_complex(_parse_complex_expr(p["raw"]))
        a, b = sp.simplify(sp.re(z)), sp.simplify(sp.im(z))
        r = sp.simplify(sp.sqrt(a**2 + b**2))
        x_val = sp.simplify(sp.sqrt((r + a) / 2))
        y_val = sp.simplify(sp.sqrt((r - a) / 2))
        sgn = "+" if float(b.evalf()) >= 0 else "-"
        ys = "i" if y_val == 1 else f"{y_val}i"
        ans = f"±({x_val} {sgn} {ys})"
        steps = [
            Step(bn(f"z = {p['raw']} ⇒ a = {a}, b = {b}, |z| = √(a² + b²) = {r}"),
                 f"z = {p['raw']} ⇒ a = {a}, b = {b}, |z| = {r}"),
            Step(bn(f"x = √((|z| + a)/2) = {x_val}, y = √((|z| − a)/2) = {y_val}"),
                 f"x = √((|z| + a)/2) = {x_val}, y = √((|z| − a)/2) = {y_val}"),
            Step(bn(f"∴ বর্গমূল = {ans}"), f"Square root = {ans}"),
        ]
        return Result("hsc_math_complex", ans, bn(ans), steps,
                      "√(a ± ib) = ±(√((r+a)/2) ± i√((r−a)/2)), যেখানে r = √(a²+b²)।",
                      "Use √(a ± ib) = ±(√((r+a)/2) ± i√((r−a)/2)) with r = √(a²+b²).",
                      ans, {"subject": MATH, "source_override": src})

    # mod_arg
    z = sp.expand_complex(_parse_complex_expr(p["raw"]))
    a, b = sp.simplify(sp.re(z)), sp.simplify(sp.im(z))
    mod_exact = sp.simplify(sp.sqrt(a**2 + b**2))
    mod_f = float(mod_exact.evalf())
    arg_rad = sp.simplify(sp.atan2(b, a))
    arg_deg = math.degrees(math.atan2(float(b.evalf()), float(a.evalf())))
    mod_s = f"{str(mod_exact).replace('sqrt(', '√(')}" + (f" ≈ {_fmt(mod_f)}" if not mod_exact.is_integer else "")
    mod_s = re.sub(r"√\((\d+)\)", r"√\1", mod_s)
    arg_s = f"{_fmt(arg_deg)}°" + (f" ({str(arg_rad).replace('pi', 'π')})" if arg_rad.has(sp.pi) else "")
    steps = [
        Step(bn(f"z = {p['raw']} ⇒ বাস্তব অংশ x = {a}, কাল্পনিক অংশ y = {b}"), f"z = {p['raw']} ⇒ x = {a}, y = {b}"),
        Step(bn(f"মডুলাস |z| = √(({a})² + ({b})²) = {mod_s}"), f"Modulus |z| = √(({a})² + ({b})²) = {mod_s}"),
        Step(bn(f"মুখ্য আর্গুমেন্ট θ = atan2({b}, {a}) = {arg_s}"), f"Principal argument θ = atan2({b}, {a}) = {arg_s}"),
    ]
    return Result("hsc_math_complex", f"|z| = {mod_s}, arg = {arg_s}",
                  bn(f"|z| = {mod_s}, আর্গুমেন্ট = {arg_s}"), steps,
                  "মডুলাস |z| = √(x² + y²) এবং চতুর্ভাগ অনুযায়ী মুখ্য আর্গুমেন্ট θ বের করো।",
                  "Modulus = √(x² + y²), and compute principal argument θ by quadrant.",
                  mod_f, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_complex", 3, "জটিল সংখ্যা (HSC)", "Complex numbers (HSC)",
                {"kind": "mod_arg|power_i|simplify|sqrt", "raw": "complex expr"}, _rec_complex, _solve_complex,
                ["Find the modulus and argument of 3 + 4i", "Find the square root of 3 + 4i", "i^7 এর মান কত?"], MATH))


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


# ================================================================ 13. HSC Higher Math 2nd Paper Ch 1: Real Numbers, Intervals, Modulus & Inequalities

def _fmt_rat(v: sp.Expr) -> str:
    v = sp.nsimplify(v, rational=True)
    if v == sp.oo:
        return "∞"
    if v == -sp.oo:
        return "-∞"
    if v.is_integer:
        return str(int(v))
    if isinstance(v, sp.Rational):
        return f"{v.p}/{v.q}"
    s = str(v).replace("sqrt", "√")
    s = re.sub(r"√\((\d+)\)", r"√\1", s)
    return s


def _norm_ineq_text(text: str) -> str:
    from ..textutil import normalize_pdf_math
    t = normalize_pdf_math(to_ascii_digits(text))
    t = t.replace("–", "-").replace("—", "-").replace("−", "-").replace("∣", "|")
    t = t.replace("<=", "≤").replace(">=", "≥").replace("!=", "≠")
    t = re.sub(r"\b([a-zA-Z])\s*[\ufffd\uf000-\uf0ff]\s*([(\[])", r"\1 ∈ \2", t)
    t = re.sub(r"([a-zA-Z0-9)])\s*[\ufffd\uf000-\uf0ff]\s*(-?\s*\d)", r"\1 ≤ \2", t)
    return t


def _parse_num_expr(s: str) -> sp.Rational:
    s = s.strip().replace(" ", "")
    return sp.Rational(sp.sympify(s))


def _bars_to_abs(s: str) -> str:
    """Convert nested absolute value bars '|...|' to 'Abs(...)' deterministically."""
    out = []
    depth = 0
    prev_sig = ""
    for ch in s:
        if ch == "|":
            # Opening bar if at start, or after operator/open-paren, or depth == 0
            if depth == 0 or prev_sig in ("", "+", "-", "*", "/", "(", "^", ",", "=", "<", ">", "≤", "≥", "|"):
                out.append("Abs(")
                depth += 1
                prev_sig = "("
            else:
                out.append(")")
                depth -= 1
                prev_sig = ")"
        else:
            out.append(ch)
            if not ch.isspace():
                prev_sig = ch
    if depth != 0:
        raise ValueError("unbalanced | bars")
    return "".join(out)


def _parse_abs_expr(expr: str, var_letters: str = "x") -> sp.Expr:
    """Parse an algebraic/numeric expression that may contain nested |...| bars."""
    from sympy.parsing.sympy_parser import convert_xor, implicit_multiplication_application, parse_expr, standard_transformations
    s = _bars_to_abs(expr.strip())
    s = re.sub(r"(\d)\s*Abs\(", r"\1*Abs(", s)
    s = re.sub(r"\)\s*Abs\(", r")*Abs(", s)
    local = {v: sp.Symbol(v, real=True) for v in var_letters}
    local["Abs"] = sp.Abs
    local["sqrt"] = sp.sqrt
    return parse_expr(
        s, local_dict=local,
        global_dict={"__builtins__": {}, "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational},
        transformations=standard_transformations + (implicit_multiplication_application, convert_xor),
    )


def _parse_x_real(expr: str) -> sp.Expr:
    return _parse_abs_expr(expr, "x")


def _parse_lin_x(expr: str) -> tuple[sp.Rational, sp.Rational] | None:
    """Parse linear expression a*x + b -> (a, b) with a != 0."""
    x = sp.Symbol("x", real=True)
    try:
        e = sp.expand(_parse_x_real(expr))
        if e.has(sp.Abs):
            return None
        poly = sp.Poly(e, x)
        if poly.degree() != 1:
            return None
        a, b = sp.nsimplify(poly.nth(1), rational=True), sp.nsimplify(poly.nth(0), rational=True)
        return (a, b) if a != 0 else None
    except Exception:
        return None


def _interval_str(lo: sp.Expr, hi: sp.Expr, lo_closed: bool, hi_closed: bool) -> str:
    lb = "[" if lo_closed and lo != -sp.oo else "("
    rb = "]" if hi_closed and hi != sp.oo else ")"
    return f"{lb}{_fmt_rat(lo)}, {_fmt_rat(hi)}{rb}"


def _set_str(lo: sp.Expr, hi: sp.Expr, lo_closed: bool, hi_closed: bool, var: str = "x") -> str:
    if lo == -sp.oo and hi == sp.oo:
        return f"{{{var} ∈ ℝ}}"
    if lo == -sp.oo:
        op = "≤" if hi_closed else "<"
        return f"{{{var} ∈ ℝ : {var} {op} {_fmt_rat(hi)}}}"
    if hi == sp.oo:
        op = "≥" if lo_closed else ">"
        return f"{{{var} ∈ ℝ : {var} {op} {_fmt_rat(lo)}}}"
    op1 = "≤" if lo_closed else "<"
    op2 = "≤" if hi_closed else "<"
    return f"{{{var} ∈ ℝ : {_fmt_rat(lo)} {op1} {var} {op2} {_fmt_rat(hi)}}}"


def _modulus_form(lo: sp.Rational, hi: sp.Rational, lo_closed: bool, hi_closed: bool, var: str = "x") -> tuple[str, str]:
    """Express bounded interval (lo, hi) or [lo, hi] in absolute value form |x - c| < r (and integer-scaled)."""
    c = (lo + hi) / 2
    r = (hi - lo) / 2
    op = "≤" if (lo_closed and hi_closed) else "<"
    if c == 0:
        core = f"|{var}|"
    elif c > 0:
        core = f"|{var} - {_fmt_rat(c)}|"
    else:
        core = f"|{var} + {_fmt_rat(-c)}|"
    basic = f"{core} {op} {_fmt_rat(r)}"
    lcm_d = sp.ilcm(c.q, r.q)
    if lcm_d > 1:
        c2, r2 = c * lcm_d, r * lcm_d
        if c2 == 0:
            scaled_core = f"|{lcm_d}{var}|"
        elif c2 > 0:
            scaled_core = f"|{lcm_d}{var} - {_fmt_rat(c2)}|"
        else:
            scaled_core = f"|{lcm_d}{var} + {_fmt_rat(-c2)}|"
        scaled = f"{scaled_core} {op} {_fmt_rat(r2)}"
    else:
        scaled = basic
    if lo_closed != hi_closed:
        excl = _fmt_rat(lo) if not lo_closed else _fmt_rat(hi)
        bn_note = (f"অর্ধ-খোলা ব্যবধির জন্য সরাসরি একটি পরমমান অসমতা হয় না; "
                   f"বদ্ধ রূপ {basic.replace('<', '≤')}"
                   + (f" (অর্থাৎ {scaled.replace('<', '≤')})" if scaled != basic else "")
                   + f", যেখানে {var} ≠ {excl}")
        en_note = (f"Half-open intervals need an endpoint exclusion: {basic.replace('<', '≤')}"
                   + (f" (or {scaled.replace('<', '≤')})" if scaled != basic else "")
                   + f", with {var} ≠ {excl}")
        return bn_note, en_note
    both = f"{basic}" + (f" (বা {scaled})" if scaled != basic else "")
    both_en = f"{basic}" + (f" (or {scaled})" if scaled != basic else "")
    return both, both_en


def _solve_piecewise_rel(lhs_e: sp.Expr, op: str, rhs_e: sp.Expr):
    """Exact real-line SymPy solver for any inequality or equation involving Abs(), polynomials, or rational functions."""
    x = sp.Symbol("x", real=True)
    diff = lhs_e - rhs_e
    # Find denominator poles (singularities) where expression is undefined
    poles = set()
    for sub in sp.preorder_traversal(diff):
        if isinstance(sub, sp.Pow) and sub.exp.is_negative:
            base = sub.base
            for r in sp.solve(sp.Eq(base, 0), x):
                if r.is_real:
                    poles.add(sp.simplify(r))
    # Collect critical points where any Abs(arg) == 0
    abs_args = [a.args[0] for a in diff.atoms(sp.Abs)]
    crit = set(poles)
    for arg in abs_args:
        for r in sp.solve(sp.Eq(arg, 0), x):
            if r.is_real:
                crit.add(sp.simplify(r))
    pts = sorted(crit, key=lambda v: float(v.evalf()))
    # Build open intervals between critical points
    bounds = [-sp.oo] + pts + [sp.oo]
    rel_fn = {"<": sp.Lt, "≤": sp.Le, ">": sp.Gt, "≥": sp.Ge, "=": sp.Eq}[op]

    pieces = []
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        if lo == -sp.oo and hi == sp.oo:
            sample = sp.Integer(0)
        elif lo == -sp.oo:
            sample = hi - 1
        elif hi == sp.oo:
            sample = lo + 1
        else:
            sample = (lo + hi) / 2
        # Replace each Abs(arg) by +arg or -arg based on sign at sample
        expr_piece = diff
        for a in list(diff.atoms(sp.Abs)):
            val = a.args[0].subs(x, sample)
            expr_piece = expr_piece.subs(a, a.args[0] if float(val.evalf()) >= 0 else -a.args[0])
        expr_piece = sp.simplify(expr_piece)
        seg = sp.Interval.open(lo, hi)
        if op == "=":
            sols = sp.solveset(sp.Eq(expr_piece, 0), x, domain=seg)
            pieces.append(sols)
        else:
            if expr_piece.is_number:
                ok = bool(rel_fn(expr_piece, 0))
                if ok:
                    pieces.append(seg)
            else:
                sol = sp.solve_univariate_inequality(rel_fn(expr_piece, 0), x, relational=False, domain=seg)
                pieces.append(sol)

    # Check exact critical points (excluding poles)
    for pt in pts:
        if pt in poles:
            continue
        try:
            val = sp.simplify(diff.subs(x, pt))
            if val.is_finite and bool(rel_fn(val, 0)):
                pieces.append(sp.FiniteSet(pt))
        except Exception:
            pass

    sol_set = sp.Union(*pieces) if pieces else sp.EmptySet
    if poles:
        sol_set = sp.Complement(sol_set, sp.FiniteSet(*poles))
    return sol_set, sorted(poles, key=lambda v: float(v.evalf()))


def _substitute_fx(text: str) -> tuple[str, str | None]:
    """If text defines 'f(x) = <expr>' alongside an inequality containing f(...), substitute it."""
    m = re.search(r"f\s*\(\s*x\s*\)\s*=\s*([0-9xX+\-*/^(). ]+?)(?:,|;|এবং|and|\s{2,})", text)
    if not m:
        return text, None
    rest = text[m.end():].strip()
    if "f(" not in rest.lower() or not re.search(r"[<≤>≥|]", rest):
        return text, None
    x = sp.Symbol("x", real=True)
    f_expr = _parse_x_real(m.group(1).lower())
    def repl(fm):
        arg_e = _parse_x_real(fm.group(1).lower())
        subbed = sp.expand(f_expr.subs(x, arg_e))
        return f"({subbed})"
    new_rest = re.sub(r"f\s*\(\s*([^)]+)\s*\)", repl, rest, flags=re.I)
    return new_rest, f"f(x) = {m.group(1).strip()} বসিয়ে: {new_rest}"


def _solve_single_ineq_clause(clause: str):
    """Solve one inequality clause (simple, double, reciprocal modulus, or multi-modulus) -> (SymPy Set, poles)."""
    c = clause.strip()
    # Strip trailing domain notes like ", x ≠ 1/4"
    c_clean = re.sub(r"[,;]\s*x\s*≠\s*-?\d+(?:/\d+|\.\d+)?", "", c).strip()
    # Check chained / double inequality: A (<|≤) B (<|≤) C
    ops = list(re.finditer(r"[<≤>≥]", c_clean))
    if len(ops) == 2:
        a_s = c_clean[:ops[0].start()].strip()
        op1 = ops[0].group(0)
        b_s = c_clean[ops[0].end():ops[1].start()].strip()
        op2 = ops[1].group(0)
        c_s = c_clean[ops[1].end():].strip()
        ea, eb, ec = _parse_x_real(a_s.lower()), _parse_x_real(b_s.lower()), _parse_x_real(c_s.lower())
        s1, p1 = _solve_piecewise_rel(ea, op1, eb)
        s2, p2 = _solve_piecewise_rel(eb, op2, ec)
        return sp.Intersection(s1, s2), sorted(set(p1) | set(p2), key=lambda v: float(v.evalf()))
    if len(ops) == 1:
        lhs_s = c_clean[:ops[0].start()].strip()
        op = ops[0].group(0)
        rhs_s = c_clean[ops[0].end():].strip()
        el, er = _parse_x_real(lhs_s.lower()), _parse_x_real(rhs_s.lower())
        return _solve_piecewise_rel(el, op, er)
    raise ValueError("not an inequality clause")


def _extract_ineq_clause(chunk: str) -> str | None:
    """Pull the math inequality span out of surrounding Bangla/English framing words."""
    # Remove set-builder wrapper if present: S = {x ∈ R : <clause>}
    m_sb = re.search(r"\{\s*x\s*(?::\s*x\s*∈\s*[Rrℝ]\s*(?:and|এবং|,)\s*|∈\s*[Rrℝ]\s*[:|,]\s*|:\s*)([^}]+)\}", chunk)
    if m_sb:
        chunk = m_sb.group(1)
    m = re.search(r"([0-9xX+\-*/^().| ]+(?:[<≤>≥][0-9xX+\-*/^().| ]+){1,2})", chunk)
    if m and "x" in m.group(1).lower():
        return m.group(1).strip()
    return None


def _rec_hsc_inequality(text: str):
    t = _norm_ineq_text(text)
    low = t.lower()
    # Do not steal discrete SSC set-builder ({x ∈ N : ...} / {x ∈ Z : ...}) or triangle/physics/chem/LP/conics
    if re.search(r"\{\s*[a-z]\s*(?:∈|in)\s*[NZ]\s*[:|]", t):
        return None
    if has(text, "triangle", "ত্রিভুজ", "ohm", "ওহম", "velocity", "বেগ", "mole", "মোল", "slope", "ঢাল",
           "midpoint", "মধ্যবিন্দু", "distance between", "দূরত্ব", "maximize", "minimize", "সর্বোচ্চ মান", "সর্বনিম্ন মান",
           "subject to", "যখন"):
        return None
    if "y" in re.findall(r"(?<![a-z])y(?![a-z])", low):
        return None

    # 0a. Finite set Supremum / Infimum: "A = {1, 2, 3, 4, 5} এর সুপ্রিমাম ও ইনফিমাম"
    if has(low, "supremum", "infimum", "সুপ্রিমাম", "ইনফিমাম", "ঊর্ধ্বসীমা", "নিম্নসীমা"):
        m_fin = re.search(r"\{\s*(-?\d+(?:/\d+|\.\d+)?(?:\s*,\s*-?\d+(?:/\d+|\.\d+)?)+)\s*\}", t)
        if m_fin:
            return {"mode": "finite_sup_inf", "nums": [x.strip() for x in m_fin.group(1).split(",")]}

    # 0b. Pure absolute value arithmetic / algebraic simplification (no <, >, ≤, ≥, =):
    #     e.g. "|1 + 3| + |1 - 3|", "||-2| - |-6||", "|a - 3a| - |5a - 7a|", "||-9a| - |11a - 2a| - 7|"
    if "|" in t and not re.search(r"[<≤>≥=]", t):
        m_abs = re.search(r"([0-9a-zA-Z+\-*/^().| ]*\|[0-9a-zA-Z+\-*/^().| ]+\|[0-9a-zA-Z+\-*/^().| ]*)", t)
        if m_abs:
            cand = m_abs.group(1).strip()
            # Keep only single-letter variable if any (like a or x)
            letters = sorted(set(re.findall(r"[a-z]", cand.lower())))
            if len(letters) <= 1:
                try:
                    _parse_abs_expr(cand.lower(), "".join(letters) or "x")
                    return {"mode": "abs_eval", "expr": cand, "var": letters[0] if letters else ""}
                except Exception:
                    pass

    # 0c. Function substitution: "f(x) = x - 1, -2 < 2 - f(x) < 8" or "f(x) = 3x + 1 এবং 2|f(x - 2)| ≤ 1"
    t_sub, sub_note = _substitute_fx(t)
    if sub_note:
        t = t_sub
        low = t.lower()

    # 0d. Modulus equation: "|x - 1| = |3x - 4|" or "|x - 1| + |2x - 3| = 5"
    if "|" in t and "=" in t and not re.search(r"[<≤>≥]", t):
        m_meq = re.search(r"([0-9xX+\-*/^().| ]+)=([0-9xX+\-*/^().| ]+)", t)
        if m_meq and "x" in (m_meq.group(1) + m_meq.group(2)).lower():
            lhs_s, rhs_s = m_meq.group(1).strip(), m_meq.group(2).strip()
            try:
                _parse_x_real(lhs_s.lower()); _parse_x_real(rhs_s.lower())
                return {"mode": "modulus_eq", "lhs": lhs_s, "rhs": rhs_s, "sub_note": sub_note}
            except Exception:
                pass

    # 1. Interval = Set-builder identity: "x ∈ (-1, 2] = {x : -1 < x ≤ 2}"
    m_eq = re.search(
        r"(?:(\d+)?\s*([a-z])\s*∈\s*)?([(\[])\s*(-?\d+(?:/\d+|\.\d+)?)\s*,\s*(-?\d+(?:/\d+|\.\d+)?)\s*([)\]])"
        r"\s*=\s*\{\s*([a-z])(?:\s*∈\s*[Rrℝ])?\s*[:|]\s*(-?\d+(?:/\d+|\.\d+)?)\s*([<≤])\s*\7\s*([<≤])\s*(-?\d+(?:/\d+|\.\d+)?)\s*\}",
        t,
    )
    if m_eq:
        return {
            "mode": "interval_eq_set", "scale": m_eq.group(1) or "1",
            "var": m_eq.group(2) or m_eq.group(7) or "x",
            "lb": m_eq.group(3), "a": m_eq.group(4), "b": m_eq.group(5), "rb": m_eq.group(6),
            "sa": m_eq.group(8), "sop1": m_eq.group(9), "sop2": m_eq.group(10), "sb": m_eq.group(11),
        }

    # Check discrete domain hint: "x ∈ Z" or "x ∈ N"
    dom_m = re.search(r"x\s*(?:∈|in)\s*([ZNℤℕ])", t)
    domain_kind = "Z" if (dom_m and dom_m.group(1) in ("Z", "ℤ")) else ("N" if (dom_m and dom_m.group(1) in ("N", "ℕ")) else "R")

    # 2. Compound inequalities joined by "এবং" or "and": "|x + 1| < 2 এবং |x - 2| < 3"
    if re.search(r"[<≤>≥]", t) and re.search(r"(?:\band\b|(?:^|\s)এবং(?=\s|$))", t, re.I):
        parts = re.split(r"\s+(?:and|এবং)\s+", t, flags=re.I)
        clauses = [c for p_ in parts if (c := _extract_ineq_clause(p_)) is not None]
        if len(clauses) >= 2:
            return {"mode": "compound", "clauses": clauses, "domain": domain_kind, "sub_note": sub_note}

    # 3. Single inequality (includes double linear, modulus, reciprocal modulus 1/|ax+b|, sum of moduli, polynomial/rational!)
    if re.search(r"[<≤>≥]", t) and not re.search(r"\b(?:m/s|km/h|kg|cm|mm|mol|atm|ohm|volt|watt)\b", low):
        clause = _extract_ineq_clause(t)
        if clause:
            # Check if pure linear double inequality (no | bars, 2 ops, linear middle) -> rich modulus-form answer!
            if "|" not in clause and domain_kind == "R":
                m_dbl = re.fullmatch(
                    r"(-?\d+(?:/\d+|\.\d+)?)\s*([<≤])\s*([0-9xX+\-*/^(). ]{1,30})\s*([<≤])\s*(-?\d+(?:/\d+|\.\d+)?)",
                    clause,
                )
                if m_dbl and _parse_lin_x(m_dbl.group(3).lower()):
                    return {
                        "mode": "double",
                        "lo": m_dbl.group(1), "op1": m_dbl.group(2),
                        "mid": m_dbl.group(3).strip(),
                        "op2": m_dbl.group(4), "hi": m_dbl.group(5),
                        "sub_note": sub_note,
                    }
            return {"mode": "general_ineq", "clause": clause, "domain": domain_kind, "sub_note": sub_note}

    # 4. Standalone interval notation (including scaled variable like "3x ∈ [2/3, 4/3]")
    m_int = re.search(r"(?:(-?\d+(?:/\d+)?)?\s*([a-z])\s*∈\s*)?([(\[])\s*(-?\d+(?:/\d+|\.\d+)?)\s*,\s*(-?\d+(?:/\d+|\.\d+)?)\s*([)\]])", t)
    if m_int:
        lb, a_s, b_s, rb = m_int.group(3), m_int.group(4), m_int.group(5), m_int.group(6)
        explicit = bool(m_int.group(2)) or (lb == "[" or rb == "]") or has(
            low, "interval", "ব্যবধি", "অসমতা", "inequality", "পরমমান", "modulus", "supremum", "infimum",
            "সুপ্রিমাম", "ইনফিমাম", "সেট", "set", "সংখ্যারেখা", "number line", "বাস্তব সংখ্যা"
        )
        if explicit:
            return {"mode": "interval", "scale": m_int.group(1) or "1", "var": m_int.group(2) or "x",
                    "lb": lb, "a": a_s, "b": b_s, "rb": rb}
    return None


def _sympy_set_to_strings(sol_set, poles=None) -> tuple[str, str]:
    """Format a SymPy real solution set into (interval_str, set_builder_str)."""
    poles = poles or []
    if sol_set is sp.EmptySet:
        return "∅ (কোনো সমাধান নেই)", "∅"
    if sol_set is sp.S.Reals:
        return "(-∞, ∞)", "{x ∈ ℝ}"
    if isinstance(sol_set, sp.FiniteSet):
        vals = ", ".join(_fmt_rat(v) for v in sorted(sol_set, key=lambda z: float(z.evalf())))
        return f"{{{vals}}}", f"{{x ∈ ℝ : x = {vals}}}"
    if isinstance(sol_set, sp.Interval):
        iv = _interval_str(sol_set.start, sol_set.end, not sol_set.left_open, not sol_set.right_open)
        sb = _set_str(sol_set.start, sol_set.end, not sol_set.left_open, not sol_set.right_open)
        return iv, sb
    if isinstance(sol_set, sp.Union):
        parts = [p for p in sol_set.args if isinstance(p, sp.Interval)]
        # Check if Union is two adjacent intervals split solely by an excluded pole (e.g. [1/6, 1/4) ∪ (1/4, 1/3])
        if len(parts) == 2 and parts[0].end == parts[1].start and parts[0].right_open and parts[1].left_open and parts[0].end in poles:
            pole = parts[0].end
            lo, hi = parts[0].start, parts[1].end
            lo_c, hi_c = not parts[0].left_open, not parts[1].right_open
            iv = f"{_interval_str(lo, hi, lo_c, hi_c)} \\ {{{_fmt_rat(pole)}}}"
            op1, op2 = ("≤" if lo_c else "<"), ("≤" if hi_c else "<")
            sb = f"{{x ∈ ℝ : {_fmt_rat(lo)} {op1} x {op2} {_fmt_rat(hi)}, x ≠ {_fmt_rat(pole)}}}"
            return iv, sb
        ivs, sbs = [], []
        for part in parts:
            ivs.append(_interval_str(part.start, part.end, not part.left_open, not part.right_open))
            if part.start == -sp.oo:
                sbs.append(f"x {'≤' if not part.right_open else '<'} {_fmt_rat(part.end)}")
            elif part.end == sp.oo:
                sbs.append(f"x {'≥' if not part.left_open else '>'} {_fmt_rat(part.start)}")
            else:
                op1, op2 = ("≤" if not part.left_open else "<"), ("≤" if not part.right_open else "<")
                sbs.append(f"{_fmt_rat(part.start)} {op1} x {op2} {_fmt_rat(part.end)}")
        return " ∪ ".join(ivs), "{x ∈ ℝ : " + " অথবা ".join(sbs) + "}"
    return str(sol_set), str(sol_set)


def _discrete_solutions(sol_set, domain_kind: str) -> list[int]:
    """Filter a real SymPy set to integers (Z) or natural numbers (N)."""
    out = []
    lo_scan, hi_scan = (1, 100) if domain_kind == "N" else (-100, 100)
    for k in range(lo_scan, hi_scan + 1):
        if sol_set.contains(sp.Integer(k)) == sp.S.true:
            out.append(k)
    return out


def _solve_hsc_inequality(p: dict) -> Result:
    src = source_info("higher_math", 2, 1, "বাস্তব সংখ্যা ও অসমতা", "Real Numbers & Inequalities")
    mode = p["mode"]
    sub_note = p.get("sub_note")

    if mode == "finite_sup_inf":
        vals = sorted(_parse_num_expr(v) for v in p["nums"])
        lo, hi = vals[0], vals[-1]
        steps = [
            Step(bn(f"প্রদত্ত সসীম সেট: {{{', '.join(_fmt_rat(v) for v in vals)}}}"),
                 f"Given finite set: {{{', '.join(_fmt_rat(v) for v in vals)}}}"),
            Step(bn(f"ক্ষুদ্রতম উপাদান = {_fmt_rat(lo)} ⇒ গরিষ্ঠ নিম্নসীমা (Infimum) = {_fmt_rat(lo)}"),
                 f"Smallest element = {_fmt_rat(lo)} ⇒ Infimum = {_fmt_rat(lo)}"),
            Step(bn(f"বৃহত্তম উপাদান = {_fmt_rat(hi)} ⇒ লঘিষ্ঠ ঊর্ধ্বসীমা (Supremum) = {_fmt_rat(hi)}"),
                 f"Largest element = {_fmt_rat(hi)} ⇒ Supremum = {_fmt_rat(hi)}"),
        ]
        return Result("hsc_math_inequality", f"Sup = {_fmt_rat(hi)}, Inf = {_fmt_rat(lo)}",
                      bn(f"সুপ্রিমাম (Sup) = {_fmt_rat(hi)}, ইনফিমাম (Inf) = {_fmt_rat(lo)}"), steps,
                      "সসীম সেটের বৃহত্তম উপাদানই সুপ্রিমাম এবং ক্ষুদ্রতম উপাদানই ইনফিমাম।",
                      "For a finite set, Supremum = max element and Infimum = min element.",
                      (float(hi), float(lo)), {"subject": MATH, "source_override": src})

    if mode == "abs_eval":
        var = p.get("var", "")
        e = _parse_abs_expr(p["expr"].lower(), var or "x")
        val = sp.simplify(e)
        steps = [
            Step(bn(f"প্রদত্ত পরমমান রাশি: {p['expr']}"), f"Given modulus expression: {p['expr']}"),
            Step(bn(f"ভেতরের পরমমানগুলো ধাপে ধাপে সরল করে পাই: {str(val).replace('Abs', '|')}"),
                 f"Simplifying nested absolute values step by step gives: {val}"),
        ]
        ans = _fmt_rat(val) if val.is_number else str(val)
        return Result("hsc_math_inequality", ans, bn(ans), steps,
                      "সবচেয়ে ভেতরের পরমমান |...| আগে হিসাব করো; যেকোনো বাস্তব সংখ্যার পরমমান অঋণাত্মক (|−a| = a)।",
                      "Evaluate the innermost |...| bars first; |-a| = |a| ≥ 0.",
                      float(val) if val.is_number else ans, {"subject": MATH, "source_override": src})

    if mode == "modulus_eq":
        el, er = _parse_x_real(p["lhs"].lower()), _parse_x_real(p["rhs"].lower())
        sol_set, _ = _solve_piecewise_rel(el, "=", er)
        sols = sorted(sol_set, key=lambda z: float(z.evalf())) if isinstance(sol_set, sp.FiniteSet) else []
        sol_s = ", ".join(_fmt_rat(v) for v in sols) if sols else "∅"
        steps = []
        if sub_note:
            steps.append(Step(bn(sub_note), sub_note))
        steps.extend([
            Step(bn(f"প্রদত্ত পরমমান সমীকরণ: {p['lhs']} = {p['rhs']}"), f"Given modulus equation: {p['lhs']} = {p['rhs']}"),
            Step(bn(f"সন্ধিবিন্দু (critical points) অনুযায়ী প্রতিটি ব্যবধিতে পরমমান চিহ্ন তুলে সমাধান ও যাচাই করে পাই: x = {sol_s}"),
                 f"Solving across sign intervals and verifying each root gives: x = {sol_s}"),
        ])
        return Result("hsc_math_inequality", f"x = {sol_s}", bn(f"সমাধান: x = {sol_s}"), steps,
                      "পরমমানের ভেতরের রাশি = 0 ধরে সন্ধিবিন্দু বের করো এবং প্রতিটি অংশে চিহ্নসহ সমীকরণটি সমাধান করে যাচাই করো।",
                      "Split at critical points where each |...| is 0, solve, and verify each candidate root.",
                      sol_s, {"subject": MATH, "source_override": src})

    if mode in ("interval", "interval_eq_set"):
        var = p.get("var", "x")
        scale = _parse_num_expr(p.get("scale", "1"))
        a_raw = _parse_num_expr(p["a"])
        b_raw = _parse_num_expr(p["b"])
        if a_raw >= b_raw:
            raise ValueError("interval lower bound must be less than upper bound")
        lo_c, hi_c = (p["lb"] == "["), (p["rb"] == "]")
        a, b = a_raw / scale, b_raw / scale
        if scale < 0:
            a, b = b, a
            lo_c, hi_c = hi_c, lo_c
        iv = _interval_str(a, b, lo_c, hi_c)
        sb = _set_str(a, b, lo_c, hi_c, var)
        op1, op2 = ("≤" if lo_c else "<"), ("≤" if hi_c else "<")

        if lo_c and hi_c:
            kind_bn, kind_en = "বদ্ধ ব্যবধি (Closed interval)", "Closed interval"
        elif not lo_c and not hi_c:
            kind_bn, kind_en = "খোলা ব্যবধি (Open interval)", "Open interval"
        elif not lo_c and hi_c:
            kind_bn, kind_en = "বাম-খোলা ও ডান-বদ্ধ অর্ধ-খোলা ব্যবধি (Left-open, right-closed)", "Half-open interval (left-open, right-closed)"
        else:
            kind_bn, kind_en = "বাম-বদ্ধ ও ডান-খোলা অর্ধ-খোলা ব্যবধি (Left-closed, right-open)", "Half-open interval (left-closed, right-open)"

        length, mid, rad = b - a, (a + b) / 2, (b - a) / 2
        mod_bn, mod_en = _modulus_form(a, b, lo_c, hi_c, var)
        ints = [k for k in range(int(math.floor(float(a))) - 1, int(math.ceil(float(b))) + 2)
                if (k >= a if lo_c else k > a) and (k <= b if hi_c else k < b)]
        ints_str = "{" + ", ".join(map(str, ints[:15])) + ("…" if len(ints) > 15 else "") + "}" if ints else "∅"

        steps = []
        if scale != 1:
            steps.append(Step(bn(f"প্রদত্ত: {_fmt_rat(scale)}{var} ∈ {_interval_str(a_raw, b_raw, p['lb']=='[', p['rb']==']')} ⇒ উভয় প্রান্তকে {_fmt_rat(scale)} দিয়ে ভাগ করে পাই: {var} ∈ {iv}"),
                              f"Given {_fmt_rat(scale)}{var} ∈ {_interval_str(a_raw, b_raw, p['lb']=='[', p['rb']==']')} ⇒ dividing by {_fmt_rat(scale)} gives {var} ∈ {iv}"))
        if mode == "interval_eq_set":
            sa, sb_hi = _parse_num_expr(p["sa"]), _parse_num_expr(p["sb"])
            s_lo_c, s_hi_c = p["sop1"] == "≤", p["sop2"] == "≤"
            exact_match = (a == sa and b == sb_hi and lo_c == s_lo_c and hi_c == s_hi_c)
            steps.append(Step(
                bn(f"পরিষ্কার রূপ: {var} ∈ {iv} = {{{var} : {_fmt_rat(sa)} {p['sop1']} {var} {p['sop2']} {_fmt_rat(sb_hi)}}} — "
                   + ("উভয় পক্ষ সম্পূর্ণ সঠিক ও সমতুল্য (Verified)।" if exact_match else f"সতর্কতা: বাম পক্ষের ব্যবধি {iv} এর সঠিক সেট রূপ হলো {sb}।")),
                f"Clean form: {var} ∈ {iv} = {{{var} : {_fmt_rat(sa)} {p['sop1']} {var} {p['sop2']} {_fmt_rat(sb_hi)}}} — "
                + ("Both sides are exactly equivalent (Verified)." if exact_match else f"Note: {iv} actually corresponds to {sb}."),
            ))
        steps.extend([
            Step(bn(f"ব্যবধির ধরন: {kind_bn}। এখানে প্রান্তবিন্দু {_fmt_rat(a)} {'অন্তর্ভুক্ত' if lo_c else 'অন্তর্ভুক্ত নয়'} এবং {_fmt_rat(b)} {'অন্তর্ভুক্ত' if hi_c else 'অন্তর্ভুক্ত নয়'}।"),
                 f"Type: {kind_en}. Endpoint {_fmt_rat(a)} is {'included' if lo_c else 'excluded'} and {_fmt_rat(b)} is {'included' if hi_c else 'excluded'}."),
            Step(bn(f"অসমতা ও সেট গঠন রূপ: {_fmt_rat(a)} {op1} {var} {op2} {_fmt_rat(b)} অর্থাৎ {sb}"),
                 f"Inequality & set-builder form: {_fmt_rat(a)} {op1} {var} {op2} {_fmt_rat(b)}, i.e., {sb}"),
            Step(bn(f"গরিষ্ঠ নিম্নসীমা (Infimum) = {_fmt_rat(a)}, লঘিষ্ঠ ঊর্ধ্বসীমা (Supremum) = {_fmt_rat(b)}, দৈর্ঘ্য = {_fmt_rat(length)}, মধ্যবিন্দু = {_fmt_rat(mid)}, ব্যাসার্ধ = {_fmt_rat(rad)}"),
                 f"Infimum = {_fmt_rat(a)}, Supremum = {_fmt_rat(b)}, Length = {_fmt_rat(length)}, Midpoint = {_fmt_rat(mid)}, Radius = {_fmt_rat(rad)}"),
            Step(bn(f"পরমমান (Modulus) বিশ্লেষণ: {mod_bn}"), f"Modulus form: {mod_en}"),
            Step(bn(f"এই ব্যবধির পূর্ণসংখ্যা উপাদানগুলো: {ints_str}"), f"Integer elements in this interval: {ints_str}"),
        ])
        ans_bn = f"{var} ∈ {iv} ⇔ {sb} ({kind_bn}; Inf = {_fmt_rat(a)}, Sup = {_fmt_rat(b)})"
        ans_en = f"{var} ∈ {iv} ⇔ {sb} ({kind_en}; Inf = {_fmt_rat(a)}, Sup = {_fmt_rat(b)})"
        return Result("hsc_math_inequality", ans_en, bn(ans_bn), steps,
                      "প্রথম বন্ধনী '(' বা ')' মানে প্রান্তবিন্দু বাদ (< বা >), আর তৃতীয় বন্ধনী '[' বা ']' মানে প্রান্তবিন্দুসহ (≤ বা ≥)।",
                      "Parentheses '(' or ')' exclude the endpoint (< or >); brackets '[' or ']' include it (≤ or ≥).",
                      iv, {"subject": MATH, "source_override": src})

    if mode == "double":
        lo_raw, hi_raw = _parse_num_expr(p["lo"]), _parse_num_expr(p["hi"])
        a_c, b_c = _parse_lin_x(p["mid"].lower())
        lo1 = (lo_raw - b_c) / a_c
        hi1 = (hi_raw - b_c) / a_c
        lo_c, hi_c = (p["op1"] == "≤"), (p["op2"] == "≤")
        if a_c < 0:
            lo1, hi1 = hi1, lo1
            lo_c, hi_c = hi_c, lo_c
        if lo1 >= hi1:
            raise ValueError("empty double inequality")
        iv = _interval_str(lo1, hi1, lo_c, hi_c)
        sb = _set_str(lo1, hi1, lo_c, hi_c)
        op1, op2 = ("≤" if lo_c else "<"), ("≤" if hi_c else "<")
        mid, rad = (lo1 + hi1) / 2, (hi1 - lo1) / 2
        mod_bn, mod_en = _modulus_form(lo1, hi1, lo_c, hi_c)
        # Also compute the direct-shift modulus form keeping the original coefficient (e.g. -1 < 2x - 3 < 5 -> |2x - 5| < 3)
        shift = (lo_raw + hi_raw) / 2
        half_span = (hi_raw - lo_raw) / 2
        steps = []
        if sub_note:
            steps.append(Step(bn(sub_note), sub_note))
        steps.append(Step(bn(f"প্রদত্ত অসমতা: {_fmt_rat(lo_raw)} {p['op1']} {p['mid']} {p['op2']} {_fmt_rat(hi_raw)}"),
                          f"Given inequality: {_fmt_rat(lo_raw)} {p['op1']} {p['mid']} {p['op2']} {_fmt_rat(hi_raw)}"))
        if a_c != 1 or b_c != 0:
            steps.append(Step(bn(f"x এর জন্য সমাধান করে পাই: {_fmt_rat(lo1)} {op1} x {op2} {_fmt_rat(hi1)}"),
                              f"Solving for x gives: {_fmt_rat(lo1)} {op1} x {op2} {_fmt_rat(hi1)}"))
        steps.extend([
            Step(bn(f"ব্যবধি (Interval) রূপ: x ∈ {iv} · সেট গঠন রূপ: {sb} (Inf = {_fmt_rat(lo1)}, Sup = {_fmt_rat(hi1)})"),
                 f"Interval form: x ∈ {iv} · Set-builder form: {sb} (Inf = {_fmt_rat(lo1)}, Sup = {_fmt_rat(hi1)})"),
            Step(bn(f"মধ্যবিন্দু c = {_fmt_rat(mid)}, ব্যাসার্ধ r = {_fmt_rat(rad)} ⇒ পরমমান রূপ: {mod_bn}"),
                 f"Midpoint c = {_fmt_rat(mid)}, radius r = {_fmt_rat(rad)} ⇒ Modulus form: {mod_en}"),
        ])
        ans_bn = f"x ∈ {iv} · সেট রূপ: {sb} · পরমমান: {mod_bn}"
        ans_en = f"x ∈ {iv} · Set: {sb} · Modulus: {mod_en}"
        return Result("hsc_math_inequality", ans_en, bn(ans_bn), steps,
                      "মধ্যবিন্দু c = (a+b)/2 ও ব্যাসার্ধ r = (b−a)/2 বের করে |x − c| < r বা ≤ r আকারে প্রকাশ করো।",
                      "Compute midpoint c = (a+b)/2 and radius r = (b−a)/2, then write |x − c| < r (or ≤ r).",
                      iv, {"subject": MATH, "source_override": src})

    if mode == "compound":
        sets, all_poles, steps = [], [], []
        if sub_note:
            steps.append(Step(bn(sub_note), sub_note))
        for idx, cl in enumerate(p["clauses"], 1):
            s_i, pl_i = _solve_single_ineq_clause(cl)
            sets.append(s_i); all_poles.extend(pl_i)
            iv_i, sb_i = _sympy_set_to_strings(s_i, pl_i)
            steps.append(Step(bn(f"অসমতা {idx} ({cl}): x ∈ {iv_i}"), f"Inequality {idx} ({cl}): x ∈ {iv_i}"))
        inter = sp.Intersection(*sets)
        dom = p.get("domain", "R")
        if dom in ("Z", "N"):
            ds = _discrete_solutions(inter, dom)
            ds_s = ", ".join(map(str, ds)) if ds else "∅"
            steps.append(Step(bn(f"উভয় শর্তের সাধারণ সমাধান (x ∈ {dom}): x = {ds_s}"),
                              f"Common solution for x ∈ {dom}: x = {ds_s}"))
            return Result("hsc_math_inequality", f"x = {ds_s}", bn(f"সমাধান (x ∈ {dom}): x = {ds_s}"), steps,
                          "প্রতিটি অসমতা আলাদাভাবে সমাধান করে সাধারণ অংশ (intersection) নাও।",
                          "Solve each inequality separately and take their intersection.", ds, {"subject": MATH, "source_override": src})
        iv, sb = _sympy_set_to_strings(inter, all_poles)
        steps.append(Step(bn(f"উভয় অসমতার সাধারণ অংশ (Intersection): x ∈ {iv} · সমাধান সেট: {sb}"),
                          f"Intersection of solutions: x ∈ {iv} · Solution set: {sb}"))
        return Result("hsc_math_inequality", f"x ∈ {iv} ({sb})", bn(f"x ∈ {iv} · সমাধান সেট: {sb}"), steps,
                      "প্রতিটি অসমতা আলাদাভাবে সমাধান করে সাধারণ ব্যবধি (intersection) বের করো।",
                      "Solve each inequality separately and intersect their solution sets.", iv, {"subject": MATH, "source_override": src})

    # mode == "general_ineq" (covers reciprocal modulus, double modulus, sum of moduli, polynomial & rational inequalities)
    clause = p["clause"]
    sol_set, poles = _solve_single_ineq_clause(clause)
    dom = p.get("domain", "R")
    steps = []
    if sub_note:
        steps.append(Step(bn(sub_note), sub_note))
    steps.append(Step(bn(f"প্রদত্ত অসমতা: {clause}"), f"Given inequality: {clause}"))
    if poles:
        p_str = ", ".join(_fmt_rat(v) for v in poles)
        steps.append(Step(bn(f"হর শূন্য হতে পারবে না, তাই x ≠ {p_str}"), f"Denominator cannot be zero, so x ≠ {p_str}"))
    iv, sb = _sympy_set_to_strings(sol_set, poles)
    steps.append(Step(bn(f"বাস্তব সংখ্যায় সমাধান (ব্যবধি রূপ): x ∈ {iv}"), f"Real solution (interval): x ∈ {iv}"))
    if isinstance(sol_set, sp.Interval) and sol_set.start.is_finite and sol_set.end.is_finite:
        mod_bn, mod_en = _modulus_form(sp.nsimplify(sol_set.start, rational=True), sp.nsimplify(sol_set.end, rational=True),
                                       not sol_set.left_open, not sol_set.right_open)
        steps.append(Step(bn(f"সুপ্রিমাম = {_fmt_rat(sol_set.end)}, ইনফিমাম = {_fmt_rat(sol_set.start)} · পরমমান: {mod_bn}"),
                          f"Supremum = {_fmt_rat(sol_set.end)}, Infimum = {_fmt_rat(sol_set.start)} · Modulus: {mod_en}"))
    if dom in ("Z", "N"):
        ds = _discrete_solutions(sol_set, dom)
        ds_s = ", ".join(map(str, ds)) if ds else "∅"
        steps.append(Step(bn(f"যেহেতু x ∈ {dom}, নির্ণেয় সমাধান: x = {ds_s}"), f"Since x ∈ {dom}, solution: x = {ds_s}"))
        return Result("hsc_math_inequality", f"x = {ds_s} (from {iv})", bn(f"সমাধান (x ∈ {dom}): x = {ds_s}"), steps,
                      "আগে বাস্তব সংখ্যার ব্যবধি বের করো, তারপর Z (পূর্ণসংখ্যা) বা N (স্বাভাবিক সংখ্যা) অনুযায়ী মান বেছে নাও।",
                      "Solve over R first, then pick the integers (Z) or natural numbers (N) inside the interval.",
                      ds, {"subject": MATH, "source_override": src})
    steps.append(Step(bn(f"সমাধান সেট: {sb}"), f"Solution set: {sb}"))
    return Result("hsc_math_inequality", f"x ∈ {iv} ({sb})", bn(f"x ∈ {iv} · সমাধান সেট: {sb}"), steps,
                  "পরমমান বা ভগ্নাংশ থাকলে সন্ধিবিন্দু ও হর ≠ ০ বিবেচনা করে চিহ্ন-পরীক্ষা (sign analysis) করো।",
                  "Find critical points (and exclude poles where denominator = 0), then test signs on each interval.",
                  iv, {"subject": MATH, "source_override": src})


register(Solver("hsc_math_inequality", 1, "বাস্তব সংখ্যা, ব্যবধি ও অসমতা (HSC)", "Real numbers, intervals & inequalities (HSC)",
                {"mode": "interval|interval_eq_set|double|general_ineq|compound|modulus_eq|abs_eval|finite_sup_inf"},
                _rec_hsc_inequality, _solve_hsc_inequality,
                ["x ∈ (-1, 2] = {x : -1 < x ≤ 2}", "-3 < x < 5 কে পরমমান চিহ্নে প্রকাশ কর", "|2x - 3| < 5 সমাধান কর", "1/|1 - 4x| ≥ 3", "x^2 - 5x + 6 < 0"], MATH))
