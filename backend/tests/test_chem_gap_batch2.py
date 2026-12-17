"""Chemistry batch 2: reaction classifier, hydrocarbons, combustion mass,
alloy/ore/fertilizer mass chains, bond type, salt from acid+base, oxide
character. Custom variants: changed substances/numbers/wording, not book
questions fitted. Routing guards keep batch-1 prediction/balance/
stoichiometry intact."""
import pytest
from app.solvers import solve

CLASSIFY = [
    ("Zn + CuSO4 → ZnSO4 + Cu এটি কোন ধরনের বিক্রিয়া?", "Displacement"),
    ("Fe + CuSO4 → FeSO4 + Cu বিক্রিয়ার ধরন কী?", "Displacement"),
    ("What type of reaction is CaCO3 → CaO + CO2?", "Decomposition"),
    ("2KClO3 → 2KCl + 3O2 কোন ধরনের বিক্রিয়া?", "Decomposition"),
    ("HCl + NaOH → NaCl + H2O কোন ধরনের বিক্রিয়া?", "Neutralisation"),
    ("AgNO3 + NaCl → AgCl + NaNO3 বিক্রিয়ার ধরন কী?", "Precipitation"),
    ("BaCl2 + Na2SO4 → BaSO4 + 2NaCl কোন ধরনের বিক্রিয়া?", "Double displacement"),
    ("CH4 + O2 → CO2 + H2O কোন ধরনের বিক্রিয়া?", "Combustion"),
    ("2Mg + O2 → 2MgO কোন ধরনের বিক্রিয়া?", "Combination"),
    ("CaO + H2O → Ca(OH)2 বিক্রিয়ার ধরন", "Combination"),
    ("HCl + CaCO3 → CaCl2 + CO2 + H2O কোন ধরনের বিক্রিয়া?", "Acid + carbonate"),
    ("H2 + Cl2 → 2HCl, ΔH = -184 kJ/mol. এটি কোন ধরনের বিক্রিয়া?", "Exothermic"),
    ("বরফ গলা ভৌত না রাসায়নিক পরিবর্তন?", "Physical change"),
    ("লোহায় মরচে পড়া ভৌত না রাসায়নিক পরিবর্তন?", "Chemical change"),
]


@pytest.mark.parametrize("q,expected", CLASSIFY)
def test_reaction_classifier(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_reaction_classify", q
    assert expected in r.answer_en, (q, r.answer_en)
    assert r.hint_en and r.hint_bn  # hint-first


def test_classifier_lists_all_applicable_types():
    r = solve("Zn + CuSO4 → ZnSO4 + Cu এটি কোন ধরনের বিক্রিয়া?")
    assert "Displacement" in r.answer_en and "Redox" in r.answer_en
    r = solve("HCl + NaOH → NaCl + H2O কোন ধরনের বিক্রিয়া?")
    assert "Neutralisation" in r.answer_en and "Double displacement" in r.answer_en


HYDROCARBON = [
    ("C4H10 কোন ধরনের হাইড্রোকার্বন? এর সমাবয়ব কয়টি?", "butane (alkane"),
    ("C4H10 কোন ধরনের হাইড্রোকার্বন? এর সমাবয়ব কয়টি?", "isomers: 2"),
    ("C5H12 এর সমাবয়ব কয়টি?", "isomers: 3"),
    ("C6H14 এর সমাবয়ব কয়টি?", "isomers: 5"),
    ("C3H6 কোন ধরনের হাইড্রোকার্বন?", "propene (alkene"),
    ("C2H2 কোন ধরনের হাইড্রোকার্বন? গঠন কী?", "ethyne (alkyne"),
    ("butane এর সংকেত ও গঠন লেখো", "C4H10"),
    ("প্রোপিনের সংকেত কী?", "C3H6"),
    ("pentane এর গাঠনিক সংকেত", "CH3-CH2-CH2-CH2-CH3"),
    ("অ্যালকিনের সাধারণ সংকেত কী? ৪র্থ সদস্যের নাম কী?", "butene (C4H8)"),
    ("alkane এর সাধারণ সংকেত কী?", "CnH2n+2"),
    ("ethanol এর সংকেত ও গঠন", "C2H5OH"),
    ("C6H6 কোন ধরনের হাইড্রোকার্বন?", "aromatic"),
]


@pytest.mark.parametrize("q,expected", HYDROCARBON)
def test_hydrocarbon(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_hydrocarbon", q
    assert expected in r.answer_en, (q, r.answer_en)


COMBUSTION = [
    ("16 g CH4 সম্পূর্ণ দহনে কত গ্রাম CO2 উৎপন্ন হবে?", "CO2: 44 g"),
    ("32 g CH4 দহনে কত গ্রাম পানি উৎপন্ন হবে?", "H2O: 72 g"),
    ("44 g propane সম্পূর্ণ পোড়ালে কত গ্রাম অক্সিজেন লাগবে?", "O2: 160 g"),
    ("46 g ethanol সম্পূর্ণ দহনে কত গ্রাম CO2 হবে?", "CO2: 88 g"),
    ("88 g CO2 উৎপন্ন হলে কত গ্রাম CH4 পুড়েছিল সম্পূর্ণ দহনে?", "CH4: 32 g"),
    ("10 g CH4 দহনে STP তে কত লিটার অক্সিজেন লাগবে?", "O2: 28 L"),
    ("30 g C2H6 সম্পূর্ণ দহনে কত গ্রাম CO2 উৎপন্ন হবে?", "CO2: 88 g"),
]


@pytest.mark.parametrize("q,expected", COMBUSTION)
def test_combustion_mass(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_combustion_mass", q
    assert expected in r.answer_en, (q, r.answer_en)


def test_incomplete_combustion_declined_not_guessed():
    r = solve("16 g CH4 অসম্পূর্ণ দহনে কত গ্রাম CO হবে?")
    assert r is not None and r.extra.get("covered") is False


MASS_CHAIN = [
    ("200 g পিতলে 60% Cu থাকলে কত গ্রাম Cu আছে?", "Cu: 120 g"),
    ("একটি সংকর ধাতুতে 75% Cu ও 25% Zn আছে। 400 g সংকরে প্রতিটির ভর কত?", "Cu: 300 g"),
    ("একটি সংকর ধাতুতে 75% Cu ও 25% Zn আছে। 400 g সংকরে প্রতিটির ভর কত?", "Zn: 100 g"),
    ("300 g কাঁসায় কত গ্রাম Sn আছে?", "Sn: 30 g"),
    ("500 g Fe2O3 আকরিক থেকে কত গ্রাম Fe পাওয়া যাবে?", "Fe: 350 g"),
    ("1000 g বক্সাইট (80% বিশুদ্ধ) থেকে কত গ্রাম Al পাওয়া যাবে?", "Al: 423.53 g"),
    ("112 g Fe পেতে কত গ্রাম Fe2O3 আকরিক লাগবে?", "160 g"),
    ("500 g হেমাটাইট আকরিক (90% বিশুদ্ধ, নিষ্কাশন হার 80% yield) থেকে কত গ্রাম Fe পাওয়া যাবে?", "Fe: 252 g"),
    ("100 g ইউরিয়ায় কত গ্রাম নাইট্রোজেন আছে?", "N: 46.67 g"),
    ("জমিতে 46 g নাইট্রোজেন দিতে কত গ্রাম ইউরিয়া লাগবে?", "98.57 g"),
    ("ইউরিয়ায় নাইট্রোজেনের শতকরা পরিমাণ কত?", "46.67%"),
    ("132 g অ্যামোনিয়াম সালফেটে কত গ্রাম নাইট্রোজেন আছে?", "N: 28 g"),
    ("200 g CaCO3 এ কত গ্রাম Ca আছে?", "Ca: 80 g"),
    ("300 g দ্রবণে 15% লবণ থাকলে লবণের ভর কত?", "45 g"),
]


@pytest.mark.parametrize("q,expected", MASS_CHAIN)
def test_mass_chain(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_mass_chain", q
    assert expected in r.answer_en, (q, r.answer_en)


BOND = [
    ("NaCl এ কোন ধরনের বন্ধন, কেন?", "Ionic"),
    ("MgO তে বন্ধনের ধরন কী?", "Ionic"),
    ("HCl এ বন্ধন আয়নিক না সমযোজী?", "Polar covalent"),
    ("CH4 এ কোন ধরনের বন্ধন?", "covalent"),
    ("H2O তে বন্ধন আয়নিক না সমযোজী, কেন?", "Polar covalent"),
    ("CaCO3 এ কোন ধরনের বন্ধন আছে?", "Ionic"),
    ("NH4Cl এ বন্ধনের ধরন কী?", "Ionic"),
    ("AlCl3 এ কোন বন্ধন?", "Mainly covalent"),
    ("Fe ধাতুতে কোন বন্ধন?", "Metallic"),
    ("গ্রাফাইটে কোন ধরনের বন্ধন?", "Covalent"),
    ("CO2 তে কোন ধরনের বন্ধন?", "covalent"),
]


@pytest.mark.parametrize("q,expected", BOND)
def test_bond_type(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_bond_type", q
    assert expected.lower() in r.answer_en.lower(), (q, r.answer_en)


def test_polyatomic_salt_bond_nuance():
    r = solve("CaCO3 এ কোন ধরনের বন্ধন আছে?")
    steps = " ".join(s.en for s in r.steps)
    assert "inside the polyatomic ion" in steps


SALT = [
    ("HCl + Ca(OH)2 বিক্রিয়ায় কোন লবণ তৈরি হবে?", "calcium chloride (CaCl2)"),
    ("What salt is formed when sulfuric acid reacts with potassium hydroxide?",
     "potassium sulfate (K2SO4)"),
    ("H2SO4 + NH3 বিক্রিয়ায় কোন লবণ হবে?", "ammonium sulfate ((NH4)2SO4)"),
    ("HNO3 + NaOH বিক্রিয়ায় কোন লবণ তৈরি হবে?", "sodium nitrate (NaNO3)"),
    ("HCl + Na2CO3 বিক্রিয়ায় কোন লবণ তৈরি হবে?", "sodium chloride (NaCl)"),
    ("Na2SO4 কোন এসিড ও ক্ষার থেকে তৈরি?", "acid H2SO4 + base NaOH"),
    ("calcium nitrate কোন এসিড ও ক্ষার থেকে তৈরি?", "acid HNO3"),
]


@pytest.mark.parametrize("q,expected", SALT)
def test_salt_from_acid_base(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_salt_from_acid_base", q
    assert expected in r.answer_en, (q, r.answer_en)


OXIDE = [
    ("CO2 অম্লীয় না ক্ষারকীয় অক্সাইড?", "CO2: acidic oxide"),
    ("Na2O কোন ধরনের অক্সাইড — অম্লীয় না ক্ষারকীয়?", "strongly basic"),
    ("Al2O3 এর অক্সাইডের ধর্ম কী?", "amphoteric"),
    ("ZnO উভধর্মী অক্সাইড কিনা?", "amphoteric"),
    ("CO কোন ধরনের অক্সাইড — অম্লীয়, ক্ষারকীয় না নিরপেক্ষ?", "neutral"),
    ("SO3 অম্লীয় অক্সাইড কিনা?", "strongly acidic"),
    ("Na2O, MgO, Al2O3, SO3 কে ক্ষারকীয় থেকে অম্লীয় ক্রমে সাজাও",
     "Na2O < MgO < Al2O3 < SO3"),
    ("Na, Mg, Al, Si, S এর অক্সাইডগুলো ক্ষারকীয় থেকে অম্লীয় ক্রমে সাজাও",
     "Na2O < MgO < Al2O3 < SiO2 < SO3"),
]


@pytest.mark.parametrize("q,expected", OXIDE)
def test_oxide_character(q, expected):
    r = solve(q)
    assert r is not None and r.type_id == "chem_oxide_character", q
    assert expected in r.answer_en, (q, r.answer_en)


# ---------------------------------------------------------- routing guards
def test_batch1_routing_still_works():
    assert solve("Balance the equation: Al + O2 → Al2O3").type_id == "chem_balance"
    r = solve("Zn + CuSO4 বিক্রিয়ায় কী হবে?")
    assert r.type_id == "chem_reaction_predict" and "ZnSO4 + Cu" in r.answer_en
    r = solve("CH4 + O2 দহন")
    assert r.type_id == "chem_reaction_predict" and "CO2 + 2H2O" in r.answer_en
    r = solve("HCl + NaOH react করলে কী হবে?")
    assert r.type_id == "chem_reaction_predict" and "NaCl + H2O" in r.answer_en
    r = solve("2Mg + O2 → 2MgO. How many grams of MgO will be produced from 6 g Mg?")
    assert r.type_id == "chem_stoichiometry" and "10 g" in r.answer_en
    assert solve("ক্যালসিয়াম ফসফেটের সংকেত লেখো").type_id == "chem_formula_writer"
    assert solve("Mg ও Al এর মধ্যে কার আয়নীকরণ শক্তি বেশি?").type_id == "chem_trend"
    assert solve("CuSO4 দ্রবণের তড়িৎ বিশ্লেষণে ক্যাথোডে কী জমা হয়?").type_id == "chem_galvanic"
    assert solve("Find the percentage of nitrogen in CO(NH2)2").type_id == "chem_percent"
    assert solve("10 g CaCO3 তে কত মোল আছে?").type_id == "chem_mole"
