"""Chemistry gap batch 3: custom variants BN/EN/Banglish."""
import pytest

from app.solvers import solve

CASES = [
    ("Na2CO3 দ্রবণ ক্ষারীয় নাকি অম্লীয়? কেন?", "chem_hydrolysis", "alkaline"),
    ("NH4Cl পানিতে দ্রবীভূত করলে দ্রবণ অম্লীয় হবে নাকি ক্ষারীয়?", "chem_hydrolysis", "acidic"),
    ("Is NaCl solution acidic or alkaline?", "chem_hydrolysis", "neutral"),
    ("CH3COONa solution acidic or basic?", "chem_hydrolysis", "alkaline"),
    ("তাপমাত্রা বাড়ালে বিক্রিয়ার হার কেন বাড়ে?", "chem_rate_factors", "temperature"),
    ("How does a catalyst affect the rate of reaction?", "chem_rate_factors", "catalyst"),
    ("N2 + 3H2 ⇌ 2NH3 বিক্রিয়ায় চাপ বাড়ালে সাম্য কোন দিকে যাবে?", "chem_le_chatelier", "right"),
    ("CaCO3 ⇌ CaO + CO2 তাপ দিলে সাম্য কোন দিকে সরবে?", "chem_le_chatelier", "right"),
    ("H2 + I2 ⇌ 2HI চাপ বাড়ালে সাম্য কোন দিকে যাবে?", "chem_le_chatelier", "no effect"),
    ("খুলির চিহ্ন hazard symbol মানে কী?", "chem_hazard_symbol", "Toxic"),
    ("কর্পূর ও বালি আলাদা করতে কোন পদ্ধতি ব্যবহার করবে?", "chem_separation", "Sublimation"),
    ("How to separate oil and water?", "chem_separation", "funnel"),
    ("Heating curve এ 0°C এ plateau থাকলে গলনাঙ্ক কত?", "chem_heating_curve", "0"),
    ("কপারের দুটি আইসোটোপের ভর 63 ও 65, গড় ভর 63.5 হলে শতকরা পরিমাণ কত?", "chem_isotope_reverse", "75"),
    ("সোডিয়াম কোন গ্রুপের মৌল, এর পরিবারের নাম কী?", "chem_group_family", "Group 1"),
    ("Which group is chlorine in?", "chem_group_family", "Group 17"),
    ("500 mL পানিতে 5 mg লবণ থাকলে ppm কত?", "chem_ppm_percent", "10"),
    ("ΔH = -286 kJ/mol হলে বিক্রিয়াটি তাপোৎপাদী নাকি তাপহারী?", "chem_exo_endo", "Exothermic"),
    ("ΔH = +180 kJ/mol endothermic or exothermic?", "chem_exo_endo", "Endothermic"),
    ("U-238 আলফা ক্ষয় হলে নতুন মৌলের ভর সংখ্যা ও পারমাণবিক সংখ্যা কত?", "chem_nuclear_decay", "234"),
    ("C-14 beta decay daughter mass number?", "chem_nuclear_decay", "14"),
    ("HCl শক্তিশালী এসিড নাকি দুর্বল এসিড? CH3COOH কেমন?", "chem_strong_weak", "strong acid"),
    ("pH 2 দ্রবণকে 100 গুণ লঘু করলে pH কত হবে?", "chem_ph_dilution", "4"),
    ("pH 12 solution diluted 10 times, new pH?", "chem_ph_dilution", "11"),
    ("অ্যালুমিনিয়াম নিষ্কাশনে কোন পদ্ধতি ব্যবহার হয়?", "chem_extraction_method", "electrolysis"),
    ("Iron extraction method ki?", "chem_extraction_method", "carbon"),
    ("ইথিন থেকে কোন পলিমার তৈরি হয়?", "chem_polymer", "Polythene"),
    ("PVC এর মনোমার কী?", "chem_polymer", "Vinyl chloride"),
    ("লোহায় মরিচা ধরা কোন ধরনের পরিবর্তন?", "chem_change_type", "Chemical"),
    ("Is melting ice a physical or chemical change?", "chem_change_type", "Physical"),
]


@pytest.mark.parametrize("q,tid,expected", CASES)
def test_batch3(q, tid, expected):
    r = solve(q)
    assert r is not None, q
    # the physics decay type reads the same nuclei and gives the same daughter
    same = {"chem_nuclear_decay", "phy_decay_daughter"}
    assert r.type_id == tid or {r.type_id, tid} <= same, (q, r.type_id, r.answer_en)
    assert expected.lower() in r.answer_en.lower(), (q, r.answer_en)


def test_hydrolysis_weak_weak_honest():
    r = solve("CH3COONH4 solution acidic or alkaline?")
    assert r is not None and "depends" in r.answer_en


def test_le_chatelier_catalyst_no_shift():
    r = solve("N2 + 3H2 ⇌ 2NH3 প্রভাবক দিলে সাম্য কোন দিকে যাবে?")
    assert r is not None and "does not shift" in r.answer_en


def test_isotope_reverse_impossible():
    r = solve("আইসোটোপের ভর 63 ও 65, গড় ভর 70 হলে শতকরা পরিমাণ কত?")
    assert r is not None and "Impossible" in r.answer_en
