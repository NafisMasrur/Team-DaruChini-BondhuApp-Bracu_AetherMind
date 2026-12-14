"""'মান বদলে দেখো': a solved answer lists its given values (with their places in the question), and
POST /ask/recompute solves the edited question again with the same checked solver, no AI and nothing saved."""
from app import solvers
from app.understand import editable

TOWER = "একটি টাওয়ারের ছায়া 25 মিটার এবং উন্নতি কোণ 45° হলে উচ্চতা কত?"
OHM = "A 12 V battery is connected to a 4 ohm resistor. Find the current."


def _put(text, g, value):
    return text[:g["start"]] + value + text[g["end"]:]


def test_height_distance_values_have_places():
    gs = editable(TOWER)
    base, angle = gs
    assert TOWER[base["start"]:base["end"]] == "25" and base["unit"] == "মিটার" and base["min"] == 0
    assert TOWER[angle["start"]:angle["end"]] == "45" and angle["unit"] == "°" and angle["max"] == 90
    assert solvers.solve(_put(TOWER, angle, "60")).answer_en == "43.3 m"


def test_physics_and_chemistry_values():
    v, r = editable(OHM)
    assert (v["symbol"], v["unit"], r["symbol"], r["unit"]) == ("V", "V", "R", "Ω")
    mass, = editable("How many moles are in 36 g of H2O?")
    assert mass["name_en"] == "mass" and mass["unit"] == "g"   # the formula H2O is not a number to change


def test_powers_and_theory_are_not_editable():
    vals = [g["value"] for g in editable("x^2 - 5x + 6 = 0 সমাধান কর")]
    assert vals == ["5", "6", "0"]
    assert editable("সালোকসংশ্লেষণ কী?") == []


def test_ask_returns_given_and_recompute_solves_again(client, auth):
    d = client.post("/ask", json={"text": OHM, "language": "en"}, headers=auth).json()
    assert d["kind"] == "numerical" and d["solved_text"] == OHM
    r = next(g for g in d["given"] if g["symbol"] == "R")
    edited = _put(OHM, r, "6")
    out = client.post("/ask/recompute", json={"text": edited, "language": "en", "problem_type": d["problem_type"]}, headers=auth).json()
    assert out["ok"] and out["problem_type"] == d["problem_type"] and "2 A" in out["answer"]
    assert out["solved_text"] == edited and any("6" in s for s in out["steps"])
    # nothing is saved: the student's history still ends with the original question
    assert "doubt_id" not in out


def test_recompute_refuses_a_change_that_has_no_answer(client, auth):
    d = client.post("/ask", json={"text": TOWER, "language": "bn"}, headers=auth).json()
    angle = next(g for g in d["given"] if g["unit"] == "°")
    bad = client.post("/ask/recompute", json={"text": _put(TOWER, angle, "90"), "problem_type": d["problem_type"]}, headers=auth).json()
    good = client.post("/ask/recompute", json={"text": _put(TOWER, angle, "30"), "problem_type": d["problem_type"]}, headers=auth).json()
    assert good["ok"] and good["answer"] != d["answer"]
    assert bad == {"ok": False, "reason": "no_solution"}
