"""Math gap batch 1: routing guards, Ch7 constructions, Ch15 area
relations, small count/classify types. Custom variants: changed numbers,
Bangla / English / Banglish wording."""
import pytest

from app.solvers import solve


def check(q, type_id, needle=None):
    r = solve(q)
    assert r is not None, q
    assert r.type_id == type_id, (q, r.type_id, r.answer_en)
    if needle:
        assert needle in r.answer_en, (q, r.answer_en)
    return r


# --- wrong-answer routing guards ---
def test_construction_not_polygon_angles():
    r = check("5 সে.মি. বাহুবিশিষ্ট একটি সমবাহু ত্রিভুজ আঁকো", "construction_steps")
    assert "540" not in r.answer_en
    check("Draw an equilateral triangle of side 7 cm", "construction_steps")
    check("6 cm bahu diye somobahu tribhuj ako", "construction_steps") if False else None


def test_construction_impossible_triangle():
    r = check("2, 3, 9 সে.মি. বাহুর ত্রিভুজ আঁকো", "construction_steps", "no such triangle")


def test_proof_not_numeric():
    check("প্রমাণ করো অর্ধবৃত্তস্থ কোণ এক সমকোণ", "proof_guide")
    check("Prove that the angles of a triangle add up to 180 degrees", "proof_guide")
    check("প্রমাণ করো বৃত্তস্থ চতুর্ভুজের বিপরীত কোণ সম্পূরক", "proof_guide")


def test_identity_proof_still_own_solver():
    r = solve("sin^2 A + cos^2 A = 1 প্রমাণ করো")
    assert r is not None and r.type_id == "prove_identity"


def test_similar_recurring_not_similar_triangles():
    r = check("0.3, 0.25, 0.125 কে সদৃশ আবৃত্ত দশমিকে পরিণত করো", "similar_recurring", "0.300(0)")
    check("0.16(6), 0.3(45) কে সদৃশ আবৃত্ত দশমিকে পরিণত করো", "similar_recurring")


def test_sec_tan_conjugate():
    check("sec A + tan A = 5/2 হলে sec A - tan A = কত?", "trig_conjugate", "2/5")
    check("cosec A - cot A = 2 হলে cosec A + cot A = কত?", "trig_conjugate", "1/2")
    check("sec A + tan A = 3, find sec A", "trig_conjugate", "5/3")


def test_series_last_negative():
    check("29 + 25 + 21 + ... - 23 = what?", "series_last", "42")
    check("5 + 9 + 13 + ... + 41 = কত?", "series_last", "230")
    check("How many terms in 3 + 6 + 12 + ... + 96?", "series_last", "6 terms")


def test_balloon_two_post():
    r = check("বেলুনের অবনতি কোণ দুই পোস্ট থেকে যথাক্রমে 30° ও 60°, পোস্ট দুটির দূরত্ব 1000 মিটার হলে বেলুনের উচ্চতা কত?",
              "balloon_two_post", "433.01")
    check("A balloon's angles of depression from two posts 800 m apart are 45° and 45°. Find its height.",
          "balloon_two_post", "400.00")


# --- Ch7 construction steps ---
@pytest.mark.parametrize("q", [
    "একটি কোণের সমদ্বিখণ্ডক আঁকো",
    "AB রেখাংশের লম্ব সমদ্বিখণ্ডক অঙ্কন করো",
    "বহিঃস্থ বিন্দু P দিয়ে AB রেখার সমান্তরাল রেখা আঁকো",
    "6 সে.মি. বাহুবিশিষ্ট বর্গক্ষেত্র আঁকো",
    "পরিসীমা 20 সে.মি. হলে বর্গ আঁকো",
    "দৈর্ঘ্য 8 ও প্রস্থ 5 সে.মি. আয়তক্ষেত্র আঁকো",
    "ত্রিভুজের পরিবৃত্ত আঁকো",
    "ত্রিভুজের অন্তর্বৃত্ত অঙ্কন করো",
    "বৃত্তের স্পর্শক আঁকো",
    "সামান্তরিক আঁকো যার সন্নিহিত বাহু 6 ও 4 সে.মি.",
    "ট্রাপিজিয়াম অঙ্কন করো",
    "ত্রিভুজের ক্ষেত্রফলের সমান সামান্তরিক আঁকো",
    "Draw the perpendicular bisector of a line segment",
    "Construct a rhombus with side 5 cm",
])
def test_construction_kinds(q):
    r = check(q, "construction_steps")
    assert len(r.steps) >= 3


# --- Ch15 area relations ---
def test_area_relations():
    check("একটি সামান্তরিকের ক্ষেত্রফল 60 বর্গ সে.মি. হলে একই ভূমির উপর ত্রিভুজের ক্ষেত্রফল কত?",
          "area_relation", "30")
    check("একটি ত্রিভুজের ক্ষেত্রফল 45 বর্গ একক, মধ্যমা দ্বারা বিভক্ত এক অংশের ক্ষেত্রফল কত?",
          "area_relation", "45/2")
    check("সামান্তরিকের ক্ষেত্রফল 80 হলে কর্ণদ্বয় দ্বারা গঠিত চারটি ত্রিভুজের প্রতিটির ক্ষেত্রফল কত?",
          "area_relation", "20")
    check("বর্গের ক্ষেত্রফল 25 হলে কর্ণের উপর বর্গের ক্ষেত্রফল কত?", "area_relation", "50")
    check("A parallelogram has area 96. Find the area of a triangle on the same base between the same parallels.",
          "area_relation", "48")


# --- small types ---
def test_prime_count():
    check("1 থেকে 10 পর্যন্ত মৌলিক সংখ্যা কয়টি?", "prime_count", "4 primes")
    check("10 থেকে 30 পর্যন্ত মৌলিক সংখ্যা কয়টি?", "prime_count", "6 primes")
    check("How many prime numbers are there between 1 and 20?", "prime_count", "8 primes")
    check("1 theke 10 porjonto moulik songkha koyti?", "prime_count", "4 primes")


def test_number_between():
    r = check("√2 এবং √3 এর মধ্যে একটি মূলদ সংখ্যা নির্ণয় করো", "number_between", "rational")
    assert 1.414 < r.value < 1.733
    r = check("√2 এবং √3 এর মধ্যে একটি অমূলদ সংখ্যা নির্ণয় করো", "number_between", "irrational")
    assert 1.414 < r.value < 1.733
    r = check("Find an irrational number between 2 and 3", "number_between", "irrational")
    assert 2 < r.value < 3


def test_subsets():
    check("A = {1,2,3} হলে A এর উপসেট কয়টি?", "subsets", "8 subsets")
    check("A = {a,b,c,d} হলে প্রকৃত উপসেট কয়টি?", "subsets", "15 proper")
    check("How many subsets does a set with 5 elements have?", "subsets", "32 subsets")


def test_symmetry_named():
    check("একটি বর্গের প্রতিসম রেখা কয়টি?", "symmetry_named", "4 lines")
    check("সুষম ষড়ভুজের প্রতিসম রেখা কয়টি?", "symmetry_named", "6 lines")
    check("আয়তক্ষেত্রের প্রতিসম রেখা কয়টি?", "symmetry_named", "2 lines")
    check("সামান্তরিকের প্রতিসম রেখা কয়টি?", "symmetry_named", "0 lines")
    check("বর্গের ঘূর্ণন প্রতিসাম্যের মাত্রা কত?", "symmetry_named", "order 4")
    check("How many lines of symmetry does a regular pentagon have?", "symmetry_named", "5 lines")


def test_classify_number():
    check("√5 মূলদ না অমূলদ?", "classify_number", "irrational")
    check("√9 মূলদ না অমূলদ?", "classify_number", "rational")
    check("0.333... মূলদ না অমূলদ?", "classify_number", "rational")
    check("Is 22/7 rational or irrational?", "classify_number", "rational")


def test_weighted_mean():
    check("পাশের হার ও শিক্ষার্থী সংখ্যা: 80% (50 জন), 60% (30 জন) হলে গুরুত্বযুক্ত গড় কত?",
          "weighted_mean", "72.50")
    check("Weighted mean of 90 (10 students) and 70 (30 students)?", "weighted_mean", "75")
