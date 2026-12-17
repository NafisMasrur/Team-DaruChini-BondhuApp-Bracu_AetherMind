"""Chemistry batch 1: rule-based reaction engine, formula writer, trends, galvanic.
Custom variants: changed reactants/wording, not book questions fitted."""
import pytest
from app.solvers import solve

REACTIONS = [
    ("Zn + CuSO4 বিক্রিয়ায় কী হবে?", "ZnSO4 + Cu"),
    ("Fe + CuSO4 react করলে?", "FeSO4 + Cu"),
    ("Cu + ZnSO4 বিক্রিয়ায় কী হবে?", "No reaction"),
    ("Ag + CuSO4 বিক্রিয়া", "No reaction"),
    ("HCl + NaOH react করলে কী হবে?", "NaCl + H2O"),
    ("H2SO4 + KOH বিক্রিয়া", "K2SO4"),
    ("CH4 + O2 দহন", "CO2 + 2H2O"),
    ("C2H6 + O2 combustion reaction", "4CO2 + 6H2O"),
    ("CaCO3 তাপ দিলে কী হবে?", "CaO + CO2"),
    ("KClO3 heat দিলে?", "2KCl + 3O2"),
    ("AgNO3 + NaCl বিক্রিয়া", "AgCl + NaNO3"),
    ("BaCl2 + Na2SO4 বিক্রিয়া", "BaSO4"),
    ("NaCl + KNO3 বিক্রিয়া", "No reaction"),
    ("HCl + CaCO3 বিক্রিয়া", "CaCl2 + CO2 + H2O"),
    ("Mg + HCl বিক্রিয়া", "MgCl2 + H2"),
    ("Cu + HCl বিক্রিয়া", "No reaction"),
    ("Mg + O2 পোড়ালে কী হবে?", "2MgO"),
    ("Na + H2O বিক্রিয়া", "NaOH"),
    ("CaO + H2O বিক্রিয়া", "Ca(OH)2"),
    ("CO2 + Ca(OH)2 বিক্রিয়া", "CaCO3 + H2O"),
]

@pytest.mark.parametrize("q,expected", REACTIONS)
def test_reaction_engine_custom(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_reaction_predict", q
    assert expected in r.answer_en, (q, r.answer_en)

def test_unknown_reaction_declined_not_invented():
    r = solve("XeF4 + H2O বিক্রিয়ায় কী হবে?")
    assert r is None or "don't know" in r.answer_en or r.extra.get("covered") is False

def test_balance_still_routes_to_balance():
    assert solve("Balance the equation: Al + O2 → Al2O3").type_id == "chem_balance"

FORMULAS = [
    ("ক্যালসিয়াম ফসফেটের সংকেত লেখো", "Ca3(PO4)2"),
    ("Write the formula of aluminium sulfate", "Al2(SO4)3"),
    ("সোডিয়াম কার্বনেটের সংকেত", "Na2CO3"),
    ("ammonium sulfate এর সংকেত লেখো", "(NH4)2SO4"),
    ("iron sulfate এর সংকেত", "Fe2(SO4)3"),  # variable valency: both labelled
    ("লোহার যোজ্যতা কত?", "2 and 3"),
    ("What is the valency of aluminium?", "3"),
]

@pytest.mark.parametrize("q,expected", FORMULAS)
def test_formula_writer(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_formula_writer", q
    assert expected in r.answer_en, (q, r.answer_en)

TRENDS = [
    ("Mg ও Al এর মধ্যে কার আয়নীকরণ শক্তি বেশি?", "Mg > Al"),
    ("N ও O এর আয়নীকরণ শক্তি তুলনা করো", "N > O"),
    ("Na ও Cl এর পারমাণবিক ব্যাসার্ধ তুলনা করো", "Na > Cl"),
    ("F ও Cl এর মধ্যে কার তড়িৎ ঋণাত্মকতা বেশি?", "F > Cl"),
    ("Li, Na, K এর পারমাণবিক আকার বড় থেকে ছোট সাজাও", "K > Na > Li"),
]

@pytest.mark.parametrize("q,expected", TRENDS)
def test_trends(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_trend", q
    assert expected in r.answer_en, (q, r.answer_en)

def test_galvanic_and_electrolysis():
    r = solve("Zn ও Cu দিয়ে গ্যালভানিক কোষে অ্যানোড কোনটি?")
    assert r.type_id == "chem_galvanic" and "Anode: Zn" in r.answer_en
    r = solve("Fe ও Zn গ্যালভানিক কোষে ক্যাথোড কোনটি?")
    assert "Anode: Zn" in r.answer_en and "Cathode: Fe" in r.answer_en
    r = solve("CuSO4 দ্রবণের তড়িৎ বিশ্লেষণে ক্যাথোডে কী জমা হয়?")
    assert r.type_id == "chem_galvanic" and "Cu deposits" in r.answer_en
