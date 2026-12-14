"""Which interactive simulation (frontend sims.js) goes under an answer, and the solver's own numbers to start it with.

The sim redraws with the same formulas the solver used, so its first screen shows the verified answer.
Returns None when no sim fits; it never changes the answer itself.
"""
import sympy as sp

from .solvers import science
from .solvers.base import parse

# solver id -> sim id
TOPIC_SIM = {"phy_motion": "motion", "phy_speed": "motion", "phy_free_fall": "freefall", "phy_ohm": "ohm",
             "phy_force": "incline", "phy_weight": "incline"}


def _topic_values(type_id: str, text: str) -> dict:
    topic = science.TOPICS.get(type_id)
    if topic is None:
        return {}
    known, _ = science.assign(topic, text)
    target = science.asked(topic, text, known)
    got = science.chain(topic, known, target) if target else None
    vals = got[0] if got else known
    return {k: float(v) for k, v in vals.items()}


def _quadratic(expr) -> dict | None:
    x = sp.Symbol("x")
    try:
        poly = sp.Poly(sp.expand(expr), x)
    except sp.PolynomialError:
        return None
    if poly.degree() != 2 or any(not c.is_number for c in poly.all_coeffs()):
        return None
    a, b, c = (float(v) for v in poly.all_coeffs())
    return {"a": a, "b": b, "c": c}


def _quadratic_values(type_id: str, text: str) -> dict | None:
    from .solvers import algebra, graphs
    if type_id == "equation_one_var":
        p = algebra._rec_equation(text)
        if not p:
            return None
        left, right = p["equation"].split("=", 1)
        L, R = parse(left, "x"), parse(right, "x")
        num, den = sp.fraction(sp.together(L - R))
        return _quadratic(num) if den.is_number else None
    if type_id == "graph_equation":
        p = graphs._rec_graph(text)
        for eq in (p or {}).get("equations", []):
            fy, _ = graphs._as_y(eq)
            q = _quadratic(fy) if fy is not None else None
            if q:
                return q
    return None


def sim_for(type_id: str, text: str) -> dict | None:
    try:
        if type_id in TOPIC_SIM:
            return {"id": TOPIC_SIM[type_id], "values": _topic_values(type_id, text)}
        if type_id == "chem_hybrid":   # 3D molecule and orbital mixing (hybrid-lab.js), on the molecule asked about
            from .solvers import chem_shape
            p = chem_shape._rec_hybrid(text) or {}
            mol = p.get("molecule") or ("" if p.get("unknown") else "CH4")
            return {"id": "hybrid", "values": {"mol": mol}} if mol else None
        if type_id in ("equation_one_var", "graph_equation"):
            q = _quadratic_values(type_id, text)
            return {"id": "quadratic", "values": q} if q else None
    except Exception:   # a sim is extra: never let it break an answer
        return None
    return None
