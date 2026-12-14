"""The "তোমার প্রশ্নটি আমি এভাবে বুঝেছি" step for photo questions, and the OCR repairs of physics units and
chemistry formulas it relies on."""
import pytest

from app import ocr, solvers
from app.understand import understand

CAR = "একটি গাড়ি স্থির অবস্থা থেকে ৫ m/s² ত্বরণে ৮ সেকেন্ড চলে। অতিক্রান্ত দূরত্ব নির্ণয় করো।"


def _by(u, symbol):
    return next(g for g in u["given"] if g["symbol"] == symbol)


def test_physics_motion_is_laid_out():
    u = understand(CAR)
    assert u["structured"] and u["subject"] == "physics" and u["subject_bn"] == "পদার্থবিজ্ঞান"
    assert u["chapter"]["no"] == 2 and u["chapter"]["bn"] == "গতি" and u["chapter"]["en"] == "Motion"
    assert u["topic"]["id"] == "phy_motion"
    u0, a, t = _by(u, "u"), _by(u, "a"), _by(u, "t")
    assert u0["value"] == "0" and u0["from_words"] == "স্থির অবস্থা থেকে" and not u0["editable"]
    assert a["value"] == "৫" and a["unit"] == "m/s²" and a["confidence"] == "high" and a["editable"]
    assert t["value"] == "৮" and t["unit"] == "সেকেন্ড"
    # the place of each number is exact, so the app can edit it in the student's text
    assert CAR[a["start"]:a["end"]] == "৫" and CAR[t["start"]:t["end"]] == "৮"
    assert u["find"]["symbol"] == "s" and u["find"]["name_bn"] == "দূরত্ব"
    assert "at²" in u["formula"]
    assert u["confidence"]["overall"] == "high"
    assert solvers.solve(CAR).answer_en == "distance s = 160 m"


def test_edited_value_is_solved():
    u = understand(CAR)
    a = _by(u, "a")
    edited = CAR[:a["start"]] + "4" + CAR[a["end"]:]
    assert solvers.solve(edited).answer_en == "distance s = 128 m"


def test_chemistry_moles_from_mass():
    text = "How many moles are in 36 g of water?"
    u = understand(text)
    assert u["structured"] and u["subject"] == "chemistry" and u["chapter"]["no"] == 6
    sub = next(g for g in u["given"] if g["name_en"] == "substance")
    mass = next(g for g in u["given"] if g["name_en"] == "mass")
    assert sub["value"] == "H2O" and mass["value"] == "36" and mass["unit"] == "g" and text[mass["start"]:mass["end"]] == "36"
    assert u["find"]["name_bn"] == "মোল সংখ্যা" and u["formula"] == "n = m ÷ M"
    assert solvers.solve(text).answer_en == "2 mol"


def test_math_equation():
    u = understand("x^2 - 5x + 6 = 0 সমাধান কর")
    assert u["structured"] and u["subject"] == "math" and u["chapter"]["no"] == 5
    assert u["expression"] == "x^2 - 5x + 6 = 0" and u["given"] == []
    assert u["find"]["name_bn"]


def test_theory_question_is_not_structured():
    u = understand("সালোকসংশ্লেষণ কী?")
    assert not u["structured"] and u["subject"] == "biology"


def test_ohm_values_and_units():
    u = understand("A 10 Ω resistor carries 2 A current. Find the voltage.")
    assert _by(u, "R")["unit"] == "Ω" and _by(u, "I")["unit"] == "A" and u["find"]["symbol"] == "V" and u["formula"] == "V = IR"


def test_readings_that_disagree_mark_the_value():
    text = "একটি গাড়ি স্থির অবস্থা থেকে 5 m/s² ত্বরণে 8 সেকেন্ড চলে। অতিক্রান্ত দূরত্ব নির্ণয় করো।"
    readings = [text, text.replace("8 সেকেন্ড", "3 সেকেন্ড"), text.replace("8 সেকেন্ড", "6 সেকেন্ড")]
    u = understand(text, sure=False, readings=readings)
    assert _by(u, "t")["confidence"] == "low" and _by(u, "t")["why"] == "ocr_disagree"
    assert _by(u, "a")["confidence"] == "high"
    assert u["confidence"]["overall"] == "low"


def test_unsure_reading_without_readings_marks_numbers():
    u = understand(CAR, sure=False)
    assert _by(u, "a")["confidence"] == "low"


def test_garbled_or_unitless_numbers_are_marked():
    from app.understand import _conf
    text = "speed 5 m/s for Il0 s"
    assert _conf({"start": 18, "end": 19, "value": "0", "unit": "s", "dim": "time"}, text, True, None) == ("low", "garbled")
    assert _conf({"start": 6, "end": 7, "value": "5", "unit": "", "dim": "vel"}, text, True, None) == ("low", "no_unit")
    assert _conf({"start": 6, "end": 7, "value": "5", "unit": "m/s", "dim": "vel"}, text, True, None) == ("high", None)
    # a reading too broken to match a question type: no card, the plain text box instead
    assert not understand("A car moves with 5 m/s² for l0 s. Find the distance.")["structured"]


@pytest.mark.parametrize("raw,clean", [
    ("A car accelerates at 5 m/s2 for 8 s", "A car accelerates at 5 m/s² for 8 s"),
    ("a = 3 ms-2 and u = 4 ms-1", "a = 3 m/s² and u = 4 m/s"),
    ("a = 2 m s^-2", "a = 2 m/s²"),
    ("a = 2 m/s^2", "a = 2 m/s²"),
    ("a = 2 m/s²", "a = 2 m/s²"),
    # a raised ² read as "?": only mid-sentence, a real question mark at the end stays
    ("an acceleration of 5 m/s? for 8 s", "an acceleration of 5 m/s² for 8 s"),
    ("What is 5 m/s?", "What is 5 m/s?"),
    ("৫ মি/সে2 ত্বরণে", "5 মি/সে² ত্বরণে"),
    ("a car at 72 kmh-1", "a car at 72 km/h"),
    ("Water at 25oC and 100 º C", "Water at 25°C and 100°C"),
    ("Heated to 40^0C", "Heated to 40°C"),
    ("A resistance of 10 O carries 2 A", "A resistance of 10 Ω carries 2 A"),
    ("রোধ 2 kQ", "রোধ 2 kΩ"),
    ("How many moles in 49 g H2S04?", "How many moles in 49 g H2SO4?"),
    ("10 g C02, CaC03, H20, KMn04", "10 g CO2, CaCO3, H2O, KMnO4"),
    ("H₂SO₄ এর আণবিক ভর", "H2SO4 এর আণবিক ভর"),
    ("NaCl and CaCO3 and H2SO4", "NaCl and CaCO3 and H2SO4"),
    ("Ca(OH)2 + 2HCl -> CaCl2 + 2H2O", "Ca(OH)2 + 2HCl → CaCl2 + 2H2O"),
    ("2H2 + O2 —> 2H2O", "2H2 + O2 → 2H2O"),
    ("Na + Cl2 => NaCl", "Na + Cl2 → NaCl"),
    ("Al2(SO4)3 এর আণবিক ভর", "Al2(SO4)3 এর আণবিক ভর"),
    # math repairs and plain units untouched
    ("Simplify: (7x+3b)3 - (5x+3b)3", "Simplify: (7x+3b)^3 - (5x+3b)^3"),
    ("A car goes 30 m. in 5 s.", "A car goes 30 m. in 5 s."),
    ("C10H22", "C10H22"),
    ("x - 1 > 0", "x - 1 > 0"),
    ("Solve: x² − ৫x + ৬ = 0", "Solve: x^2 - 5x + 6 = 0"),
    ("Area of a circle of radius 7 cm", "Area of a circle of radius 7 cm"),
])
def test_ocr_science_repairs(raw, clean):
    assert ocr._clean(raw) == clean


def test_repaired_reading_still_solves():
    assert solvers.solve(ocr._clean("A car starts from rest with 5 ms-2 for 8 s. Find the distance.")).answer_en == "distance s = 160 m"
    assert solvers.solve(ocr._clean("How many moles are in 49 g of H2S04?")).answer_en == "0.5 mol"
    assert "2H2O" in solvers.solve(ocr._clean("Balance: H2 + O2 —> H20")).answer_en


def test_photo_read_returns_understood(client, auth, monkeypatch):
    """The endpoint keeps its old fields and adds "understood" (OCR replaced by a fixed reading)."""
    from app.routers import ask
    monkeypatch.setattr(ask.ocr, "read", lambda data, mime: {"text": CAR, "engine": "test", "note": None, "check": False,
                                                             "problems": [CAR], "readings": [CAR, CAR]})
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("q.png", b"\x89PNG fake", "image/png")})
    assert r.status_code == 200, r.text
    d = r.json()
    assert {"read_text", "ocr_engine", "note", "check", "problems"} <= set(d)
    u = d["understood"]
    assert u["structured"] and u["subject"] == "physics" and u["find"]["symbol"] == "s"
    a = client.post("/ask", headers=auth, json={"text": d["read_text"], "language": "bn"}).json()
    assert "১৬০" in a["answer"]


def test_photo_read_page_of_problems_has_no_card(client, auth, monkeypatch):
    from app.routers import ask
    monkeypatch.setattr(ask.ocr, "read", lambda data, mime: {"text": "x+1=2\nx+2=5", "engine": "test", "note": None, "check": False,
                                                             "problems": ["x+1=2", "x+2=5"]})
    d = client.post("/ask/photo/read", headers=auth, files={"image": ("q.png", b"\x89PNG fake", "image/png")}).json()
    assert d["understood"] is None and len(d["problems"]) == 2


def test_formula_the_readings_disagree_on_is_marked():
    text = "How many moles are there in 49 g of HOSOH?"
    u = understand(text, sure=False, readings=[text, text.replace("HOSOH", "H2SO4"), text.replace("HOSOH", "HSO")])
    sub = next(g for g in u["given"] if g["name_en"] == "substance")
    assert sub["confidence"] == "low" and sub["editable"] and text[sub["start"]:sub["end"]] == "HOSOH"


# ---- real photos (generated from printed text), read on this computer
from pathlib import Path  # noqa: E402

PHOTOS = Path(__file__).parent / "photos"
needs_ocr = pytest.mark.skipif(not ocr.engines()["tesseract"], reason="Tesseract is not installed here")


@needs_ocr
@pytest.mark.parametrize("name", ["bn_physics_car.png", "en_physics_car.png"])
def test_physics_photo_is_understood_and_solved(client, auth, name):
    if name.startswith("bn") and not ocr.engines()["tesseract_bangla"]:
        pytest.skip("no Bangla OCR here")
    r = client.post("/ask/photo/read", headers=auth, files={"image": (name, (PHOTOS / name).read_bytes(), "image/png")})
    d = r.json()
    u = d["understood"]
    assert u and u["structured"] and u["topic"]["id"] == "phy_motion", d
    assert {(g["symbol"], g["value"]) for g in u["given"]} >= {("u", "0"), ("a", "5"), ("t", "8")}
    assert next(g for g in u["given"] if g["symbol"] == "a")["unit"] == "m/s²"
    assert u["find"]["symbol"] == "s"
    a = client.post("/ask", headers=auth, json={"text": d["read_text"], "language": "en"}).json()
    assert "160" in a["answer"], a.get("answer")
