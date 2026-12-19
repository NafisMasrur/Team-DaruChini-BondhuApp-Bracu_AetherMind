"""Permanent regression tests for cross-subject textbook bugs & hijack guards
across HSC Higher Math 1st & 2nd Paper, Physics, Chemistry, and SSC Math.
Every test runs strictly against Bondhu's deterministic local engine (no Gemini).
"""
import pytest

from app import solvers


@pytest.mark.parametrize("text,expected_type,must_contain", [
    # --- HSC Higher Math 2nd Paper Ch 1: Real Numbers, Intervals, Modulus & Inequalities ---
    ("x \uf0ce (\u2013 1, 2] = {x : \u2013 1 < x \uf0a3 2}", "hsc_math_inequality", "(-1, 2]"),
    ("3x ∈ [2/3, 4/3] কে অসমতায় প্রকাশ কর", "hsc_math_inequality", "[2/9, 4/9]"),
    ("A = {1, 2, 3, 4, 5} এর সুপ্রিমাম ও ইনফিমাম নির্ণয় কর", "hsc_math_inequality", "Sup = 5, Inf = 1"),
    ("|1 + 3| + |1 - 3|", "hsc_math_inequality", "6"),
    ("||-2| - |-6||", "hsc_math_inequality", "4"),
    ("f(x) = 3x + 1 এবং 2|f(x - 2)| ≤ 1", "hsc_math_inequality", "[3/2, 11/6]"),
    ("1/|1 - 4x| ≥ 3 সমাধান কর", "hsc_math_inequality", "1/4"),
    ("1 < |x| < 3 সমাধান কর", "hsc_math_inequality", "(-3, -1)"),
    ("|x - 1| + |x - 3| ≤ 4", "hsc_math_inequality", "[0, 4]"),
    ("|x - 1| = |3x - 4| সমাধান কর", "hsc_math_inequality", "3/2"),
    ("|x + 1| < 2 এবং |x - 2| < 3", "hsc_math_inequality", "(-1, 1)"),
    ("|x - 1| < 2 এবং |x - 2| < 1", "hsc_math_inequality", "(1, 3)"),
    ("|x - 5| < 3 এবং x < 5", "hsc_math_inequality", "(2, 5)"),
    ("|x - 2| ≤ 1 এবং |x - 3| ≤ 1", "hsc_math_inequality", "[2, 3]"),
    ("|2x - 1| < 3 যেখানে x ∈ Z", "hsc_math_inequality", "0, 1"),
    ("0.66666... কে সাধারণ ভগ্নাংশে প্রকাশ কর", "recurring_decimal", "2/3"),
    ("9.727272... কে মূলদ ভগ্নাংশে প্রকাশ কর", "recurring_decimal", "107/11"),

    # --- HSC Higher Math 2nd Paper Ch 2–10 ---
    ("Maximize Z = 3x + 4y subject to x + y <= 4, x >= 0, y >= 0", "hsc_math_lp", "16"),
    ("3 - 4i এর মডুলাস ও আর্গুমেন্ট নির্ণয় কর", "hsc_math_complex", "5"),
    ("√3 - i এর মডুলাস ও আর্গুমেন্ট কত?", "hsc_math_complex", "2"),
    ("i^7 এর মান কত?", "hsc_math_complex", "-i"),
    ("(1 + i)^3 / (4 + 3i) কে a + ib আকারে প্রকাশ কর", "hsc_math_complex", "-2/25"),
    ("Find the square root of 3 + 4i", "hsc_math_complex", "2 + i"),
    ("2x^2 - 5x + 3 = 0 এর নিশ্চায়ক কত?", "equation_one_var", "1"),
    ("x^2 - 2x + 2 = 0 সমাধান কর", "equation_one_var", "1 + i"),
    ("(x + 1/x)^6 এর বিস্তৃতিতে মধ্যপদ কত?", "hsc_math_binomial_term", "20"),
    ("y^2 = 8x পরাবৃত্তের উপকেন্দ্র ও নিয়ামকের সমীকরণ নির্ণয় কর", "hsc_math_conics", "(2, 0)"),
    ("x^2/25 + y^2/9 = 1 উপবৃত্তের উৎকেন্দ্রিকতা কত?", "hsc_math_conics", "4/5"),
    ("x^2/9 - y^2/16 = 1 অধিবৃত্তের উৎকেন্দ্রিকতা কত?", "hsc_math_conics", "5/3"),
    ("sin^-1(1/2) এর মুখ্য মান কত?", "hsc_math_inv_trig", "30°"),
    ("tan^-1(2) + tan^-1(3) এর মান কত?", "hsc_math_inv_trig", "3π/4"),
    ("নৌকার বেগ 14 km/h, স্রোতের বেগ 9 km/h এবং মধ্যবর্তী কোণ 60° হলে লব্ধি বেগ কত?", "hsc_math_resultant", "20.07"),
    ("দুটি বলের বৃহত্তম লব্ধি 17 N এবং ক্ষুদ্রতম লব্ধি 7 N হলে বল দুটি কত?", "hsc_math_resultant", "12"),
    ("2, 4, 6, 8, 10 এর মধ্যমা হতে গড় ব্যবধান নির্ণয় কর", "statistics", "2.4"),

    # --- HSC Higher Math 1st Paper ---
    ("Find the inverse of matrix [[4, 7], [2, 6]]", "hsc_math_matrix", "0.6"),
    ("Find the determinant of matrix [[1, 2, 3], [0, 4, 5], [1, 0, 6]]", "hsc_math_matrix", "22"),
    ("(1, 2) বিন্দু হতে 3x + 4y - 5 = 0 রেখার লম্ব দূরত্ব কত?", "hsc_math_line", "6/5"),
    ("x^2 + y^2 - 6x + 4y - 12 = 0 বৃত্তের কেন্দ্র ও ব্যাসার্ধ কত?", "hsc_math_circle", "(3, -2)"),
    ("d/dx (3x^3 - 5x^2 + 4x - 7)", "hsc_math_calculus", "9x^2"),
    ("lim (x->2) (x^2 - 4)/(x - 2)", "hsc_math_calculus", "4"),
    ("integrate x^2 dx from 0 to 3", "hsc_math_calculus", "9"),

    # --- Physics (SSC + HSC) ---
    ("স্থির অবস্থান থেকে একটি গাড়ি 4 m/s^2 ত্বরণে 5 সেকেন্ড চললে শেষবেগ ও দূরত্ব কত?", "phy_motion", "20 m/s"),
    ("স্থির অবস্থান থেকে একটি গাড়ি 4 m/s^2 ত্বরণে 5 সেকেন্ড চললে শেষবেগ ও দূরত্ব কত?", "phy_motion", "50 m"),
    ("A = 3i + 4j + 12k ভেক্টরের মান কত?", "hsc_phy_vector", "13"),
    ("একটি অবতল দর্পণের ফোকাস দূরত্ব 15 cm এবং লক্ষ্যবস্তু 30 cm দূরে থাকলে বিম্ব কত দূরে গঠিত হবে?", "phy_mirror", "0.3"),
    ("A force of 50 N is applied on a body of mass 5 kg. Its acceleration will be (a) 12 m/s^2 (b) 8 m/s^2 (c) 10 m/s^2 (d) 5 m/s^2", "phy_force", "10 m/s²"),

    # --- Chemistry (SSC + HSC) ---
    ("স্থির চাপে 27°C তাপমাত্রায় কোনো গ্যাসের আয়তন 300 mL হলে 127°C তাপমাত্রায় আয়তন কত?", "hsc_chem_gas", "399.95"),
    ("স্থির তাপমাত্রায় 2 atm চাপে কোনো গ্যাসের আয়তন 6 L হলে 3 atm চাপে আয়তন কত?", "hsc_chem_gas", "4"),
    ("0.01 M Na2CO3 দ্রবণের ঘনমাত্রা ppm এককে কত?", "chem_ppm_percent", "1060"),
    ("Kc = 2.5, Δn = 1 এবং তাপমাত্রা 27°C হলে Kp কত?", "hsc_chem_kp_kc", "61.6058"),
    ("50 g CaCO3 কে তাপ দিলে কত গ্রাম CaO উৎপন্ন হবে?", "hsc_chem_decomp", "28"),
    ("250 mL আয়তনিক ফ্লাস্কে 0.2 molar Nacl দ্রবণ কীভাবে প্রস্তুত করবে?", "chem_molarity", "2.93"),

    # --- SSC General Math ---
    ("একটি দ্রব্য ক্রয় করে 28% ক্ষতিতে বিক্রয় করা হলো। বিক্রয়মূল্য ও ক্রয়মূল্যের অনুপাত নির্ণয় করো।", "profit_loss_ratio", "18 : 25"),
    ("একটি কলম 11 টাকায় বিক্রয় করলে 10% লাভ হয়। কলমটির ক্রয়মূল্য কত?", "word_profit", "10"),
])
def test_cross_subject_exact_solvers(text, expected_type, must_contain):
    res = solvers.solve(text)
    assert res is not None, f"Failed to solve: {text}"
    assert res.type_id == expected_type, f"Expected {expected_type}, got {res.type_id}: {res.answer_en}"
    assert must_contain in res.answer_en, f"Expected {must_contain!r} in {res.answer_en!r}"


@pytest.mark.parametrize("text,forbidden_type", [
    # Pie chart must never hijack "piece" / "pieces"
    ("A piece of ice of mass 100 gm is dropped into water of 1 liter at temperature 30 °C. What will be the final temperature?", "stats_chart"),
    ("Three fishermen have caught 690 pieces of fish in ratio 2:3:5.", "stats_chart"),
    # Logic gate must never hijack "elongate" or "investigate"
    ("State of Matter and Pressure (a) Write Hooke's Law. (b) How much will a wire elongate if M = 2.7 kg?", "phy_logic_gate"),
    # Number system must never hijack MCQ option labels like (a) 2, (b) 8, (a) 16
    ("If x + y = 6 and 2x = 4, what is the value of y? (a) 2 (b) 4 (c) 6 (d) 8", "phy_number_system"),
    ("If A = {2,3,4} and B = {1,2}, how many elements are in A x B? (a) 16 (b) 8 (c) 6 (d) 5", "phy_number_system"),
    # Mensuration must never hijack physics thrown ball velocity or conics
    ("If you throw a tennis ball at a wall with a velocity of 10 m/s, what happens?", "mensuration"),
    # Arithmetic must never square "182 বর্গমিটার" or multiply OCR scientific mass
    ("একটি ত্রিভুজের দুই বাহুর দৈর্ঘ্য 26 মিটার, 28 মিটার এবং ক্ষেত্রফল 182 বর্গমিটার হলে অন্তর্ভুক্ত কোণ কত?", "arithmetic"),
    ("কোনো মৌলের একটি পরমাণুর প্রকৃত ভর 4.482 * 107 গ্রাম হলে এর আপেক্ষিক পারমাণবিক ভর কত?", "arithmetic"),
    # profit_loss_ratio must never hijack non-ratio profit/loss questions
    ("টাকায় 10টি আইসক্রিম বিক্রয় করলে 2% লাভ হবে?", "profit_loss_ratio"),
    # OCR-corrupted Na,CO, must never be misread as bare Na (23 g/mol) or CO (28 g/mol)
    ("2 লিটার 0.1 মোলার Na,CO, দ্রবণের মধ্যে কী পরিমাণ Na,CO, আছে?", "chem_molarity"),
])
def test_no_cross_subject_hijacks(text, forbidden_type):
    res = solvers.solve(text)
    if res is not None:
        assert res.type_id != forbidden_type, f"Hijacked by {forbidden_type}: {res.answer_en} for {text!r}"


def test_guesses_no_bogus_stats_on_non_stats():
    gs = solvers.guesses("x ∈ (-1, 2] unknown fancy problem 1, 2, 3")
    assert not any("mean, median" in g.lower() for g in gs), gs
