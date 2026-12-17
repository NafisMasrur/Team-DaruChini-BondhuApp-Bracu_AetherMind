"""Hybridization, molecular shape and bond angle (chem_hybrid): fixed data, no AI.

Checks the facts against the textbook values, that the 3D drawing really has the stated bond angle, that questions
are recognised (and alloys, dot-and-cross and plain angle questions are not taken), that a molecule outside the data
gets a plain 'not covered' answer, that /ask returns the picture, the 'hybrid' sim and the HSC chapter, and that the
frontend copy of the data in hybrid-lab.js matches backend/data/hybridization.json."""
import json
import re
from pathlib import Path

import pytest

from app import solvers
from app.sim import sim_for
from app.solvers import chem_shape as cs

ROOT = Path(__file__).resolve().parents[2]

# textbook values (HSC Chemistry 1st paper, ch 3): hybridization, shape, angle
EXPECTED = {
    "BeCl2": ("sp", "linear", 180), "CO2": ("sp", "linear", 180), "C2H2": ("sp", "linear", 180), "HCN": ("sp", "linear", 180),
    "BF3": ("sp2", "trigonal planar", 120), "C2H4": ("sp2", "trigonal planar", 120),
    "CH4": ("sp3", "tetrahedral", 109.5), "CCl4": ("sp3", "tetrahedral", 109.5), "C2H6": ("sp3", "tetrahedral", 109.5),
    "NH4+": ("sp3", "tetrahedral", 109.5), "NH3": ("sp3", "trigonal pyramidal", 107), "H2O": ("sp3", "bent", 104.5),
    "PCl5": ("sp3d", "trigonal bipyramidal", 120), "SF6": ("sp3d2", "octahedral", 90),
}


def test_data_matches_textbook_values():
    # the data file must hold exactly the textbook molecules; MOLS may also cache generated ones (hybrid_gen)
    assert {m["id"] for m in cs.DATA["molecules"]} == set(EXPECTED)
    for mid, (hyb, shape, angle) in EXPECTED.items():
        m = cs.MOLS[mid]
        assert m["hybrid"] == hyb, mid
        assert m["shape_en"].startswith(shape), mid
        assert m["angle"] == angle, mid


def test_lone_pairs_and_bonds_add_up_to_the_hybrid_orbitals():
    for mid, m in cs.MOLS.items():
        n = cs.DATA["hybrids"][m["hybrid"]]["n"]
        c = m["centers"][0]
        sigma_on_centre = sum(1 for i, j, _ in m["bonds"] if c in (i, j))
        assert sigma_on_centre + m["lone_pairs"] == n, mid
        assert len([1 for lp in m["lone"] if lp[0] == c]) == m["lone_pairs"], mid
        # electrons in the hybrid boxes: one per bond, two per lone pair (NH4+ gives its pair to H+)
        hyb = [e for name, e in m["boxes"]["hybrid"] if name.startswith("sp")]
        assert len(hyb) == n, mid


@pytest.mark.parametrize("mid", sorted(EXPECTED))
def test_drawing_has_the_stated_angle(mid):
    m = cs.MOLS[mid]
    assert abs(cs.bond_angle(m) - m["angle"]) < 0.5, (mid, cs.bond_angle(m))
    if m.get("angle2"):
        assert abs(cs.bond_angle(m, m["angle2_at"]) - m["angle2"]) < 0.5


@pytest.mark.parametrize("text,mid", [
    ("CH4 এর সংকরণ ও আকৃতি কী?", "CH4"),
    ("What is the bond angle in NH3?", "NH3"),
    ("C2H4 এ কার্বনের সংকরণ কী?", "C2H4"),
    ("h2o er shape ki?", "H2O"),
    ("পানির অণুর আকৃতি কেমন?", "H2O"),
    ("ইথাইন অণুর বন্ধন কোণ কত", "C2H2"),
    ("BeCl2 er hybridization", "BeCl2"),
    ("CO₂ অণুর আকৃতি", "CO2"),
    ("NH4+ এর আকৃতি", "NH4+"),
    ("sp3 hybridization of ammonium ion", "NH4+"),
    ("shape of SF6", "SF6"),
    ("What is the hybridization of carbon in methane?", "CH4"),
    ("Explain the shape of BF3 molecule", "BF3"),
])
def test_recognised(text, mid):
    r = solvers.solve(text)
    assert r is not None and r.type_id == "chem_hybrid", (text, r and r.type_id)
    assert r.value["hybrid"] == cs.MOLS[mid]["hybrid"]
    assert r.extra["hybrid"]["molecule"] == mid
    assert "<svg" in r.extra["figure"]["svg"]
    assert "HSC" in r.steps[0].bn and "৯ম-১০ম" in r.steps[0].bn       # says it is beyond the SSC book


@pytest.mark.parametrize("text,other", [
    ("সংকর ধাতু কাকে বলে?", None),                                 # alloy, not hybridization
    ("Draw the dot and cross diagram of H2O.", "chem_dot_cross"),
    ("CH4 এ বন্ধন গঠন দেখাও", "chem_dot_cross"),
    ("ত্রিভুজের তিন কোণের সমষ্টি কত?", None),
    ("The refractive index of water is 1.33. Find the critical angle.", "phy_refraction"),
])
def test_not_taken(text, other):
    r = solvers.solve(text)
    assert (r.type_id if r else None) != "chem_hybrid"
    if other:
        assert r is not None and r.type_id == other


def test_any_single_centre_molecule_is_generated():
    # students can type any single-centre molecule: VSEPR-generated structure + sim
    for q, hybrid, shape in [("XeF4 এর সংকরণ কী?", "sp3d2", "square planar"),
                             ("SO2 এর সংকরণ কী?", "sp2", "bent"),
                             ("What is the hybridization of SF4?", "sp3d", "seesaw"),
                             ("NO3- এর আকৃতি কী?", "sp2", "trigonal planar")]:
        r = solvers.solve(q)
        assert r.type_id == "chem_hybrid" and r.value["hybrid"] == hybrid, q
        assert shape in r.value["shape"], q
        assert "figure" in r.extra, q
    assert sim_for("chem_hybrid", "XeF4 এর সংকরণ কী?") == {"id": "hybrid", "values": {"mol": "XeF4"}}


def test_unsupported_molecule_is_not_guessed():
    r = solvers.solve("C3H8 এর সংকরণ কী?")
    assert r is None or r.extra.get("covered") is False


def test_general_question_explains_all_types():
    r = solvers.solve("সংকরণ কাকে বলে?")
    assert r.type_id == "chem_hybrid"
    joined = " ".join(s.en for s in r.steps)
    for word in ("sp:", "sp²:", "sp³:", "linear", "tetrahedral"):
        assert word in joined
    assert sim_for("chem_hybrid", "সংকরণ কাকে বলে?") == {"id": "hybrid", "values": {"mol": "CH4"}}


def test_ask_returns_picture_sim_and_hsc_chapter(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "NH3 এর সংকরণ, আকৃতি ও বন্ধন কোণ কত?"})
    assert r.status_code == 200, r.text
    b = r.json()
    assert b["problem_type"] == "chem_hybrid" and b["subject"] == "chemistry"
    assert "sp³" in b["answer"] and "পিরামিডীয়" in b["answer"] and "১০৭" in b["answer"]
    assert b["figure"]["svg"].startswith("<svg")
    assert b["sim"] == {"id": "hybrid", "values": {"mol": "NH3"}}
    assert b["source"]["class"] == "11-12" and b["source"]["chapter_no"] == 3 and "৯ম-১০ম" in b["source"]["note"]


def test_ask_in_english(client, auth):
    b = client.post("/ask", headers=auth, json={"text": "What is the hybridization and shape of C2H4?"}).json()
    assert b["problem_type"] == "chem_hybrid" and "sp²" in b["answer"] and "trigonal planar" in b["answer"]
    assert b["source"]["chapter"] == "Periodic Properties of Elements and Chemical Bonding" and b["source"]["book"].startswith("NCTB Chemistry")


def test_frontend_copy_matches_the_data():
    js = (ROOT / "hybrid-lab.js").read_text(encoding="utf-8")
    m = re.search(r"/\*HYBRID-DATA\*/(.*?)/\*END-HYBRID-DATA\*/", js, re.S)
    assert m, "data markers missing in hybrid-lab.js"
    assert json.loads(m.group(1)) == cs.DATA, "run: python backend/tools/gen_hybridization.py backend/data/hybridization.json"


def test_pages_load_the_lab():
    for page in ("index.html", "sims.html"):
        html = (ROOT / page).read_text(encoding="utf-8")
        assert html.index("sims.js") < html.index("hybrid-lab.js"), page
