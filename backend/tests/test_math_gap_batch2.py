"""Math gap batch 2: word-problem formers, clock, inverse mensuration,
characteristic+mantissa, fuller proof guides, Ch7 triangle constructions.
Custom variants: changed numbers, Bangla / English / Banglish wording,
plus routing guards so existing solvers keep their questions."""
import pytest

from app.solvers import solve


def check(q, type_id, needle=None):
    r = solve(q)
    assert r is not None, q
    assert r.type_id == type_id, (q, r.type_id, r.answer_en)
    if needle:
        assert needle in r.answer_en, (q, r.answer_en)
    assert r.hint_en and r.hint_bn and r.steps
    return r


# --- Ch5 quadratic word problems ---
def test_consecutive_product():
    check("দুটি ক্রমিক বিজোড় সংখ্যার গুণফল 143 হলে সংখ্যা দুটি কত?", "word_quadratic", "11 and 13")
    check("দুটি ক্রমিক জোড় সংখ্যার গুণফল 168 হলে সংখ্যা দুটি কত?", "word_quadratic", "12 and 14")
    check("The product of two consecutive integers is 132. Find them.", "word_quadratic", "11 and 12")
    check("dui kromik songkhar gunfol 90 hole songkha duti koto?", "word_quadratic", "9 and 10")


def test_consecutive_squares():
    check("দুটি ক্রমিক সংখ্যার বর্গের যোগফল 85 হলে সংখ্যা দুটি কত?", "word_quadratic", "6, 7")
    check("তিনটি ক্রমিক সংখ্যার বর্গের যোগফল 77 হলে সংখ্যাগুলো কত?", "word_quadratic", "4, 5, 6")


def test_numbers_sum_diff_product():
    check("দুটি সংখ্যার যোগফল 17 ও গুণফল 72 হলে সংখ্যা দুটি কত?", "word_quadratic", "9 and 8")
    check("একটি সংখ্যা অপরটির চেয়ে 5 বেশি এবং গুণফল 84 হলে সংখ্যা দুটি কত?", "word_quadratic", "7 and 12")
    check("Two numbers differ by 3 and their product is 108. Find the numbers.",
          "word_quadratic", "9 and 12")


def test_numbers_impossible_declines():
    r = check("দুটি সংখ্যার যোগফল 4 ও গুণফল 30 হলে সংখ্যা দুটি কত?", "word_quadratic", "No such")


def test_rectangle_word():
    check("একটি আয়তক্ষেত্রের দৈর্ঘ্য প্রস্থের চেয়ে 4 মিটার বেশি এবং ক্ষেত্রফল 96 বর্গমিটার হলে দৈর্ঘ্য ও প্রস্থ কত?",
          "word_quadratic", "length 12, width 8")
    check("A rectangle has perimeter 34 cm and area 60 cm². Find its length and width.",
          "word_quadratic", "length 12, width 5")
    check("একটি আয়তক্ষেত্রের দৈর্ঘ্য প্রস্থের 3 গুণ এবং ক্ষেত্রফল 108 বর্গমিটার হলে প্রস্থ কত?",
          "word_quadratic", "length 18, width 6")
    r = check("একটি আয়তক্ষেত্রের পরিসীমা 20 মিটার ও ক্ষেত্রফল 40 বর্গমিটার হলে বাহু কত?",
              "word_quadratic", "No such rectangle")


# --- Ch12 digit + fraction formers ---
def test_digit_sum_diff():
    check("দুই অঙ্কের একটি সংখ্যার অঙ্কদ্বয়ের যোগফল 11 ও অন্তর 3, দশকের অঙ্ক বড় হলে সংখ্যাটি কত?",
          "word_digit_fraction", "74")
    check("The sum of the digits of a two-digit number is 13 and the difference of the digits is 5, "
          "the units digit is greater. Find the number.", "word_digit_fraction", "49")
    r = check("দুই অঙ্কের সংখ্যার অঙ্কদ্বয়ের যোগফল 10 ও অন্তর 3 হলে সংখ্যাটি কত?",
              "word_digit_fraction", "No such")


def test_digit_reverse_total():
    r = check("একটি দুই অঙ্কের সংখ্যা ও বিপরীত সংখ্যার যোগফল 121 হলে সংখ্যাটি কত হতে পারে?",
              "word_digit_fraction", "29")
    assert "92" in r.answer_en
    check("একটি দুই অঙ্কের সংখ্যা ও বিপরীত সংখ্যার যোগফল 100 হলে সংখ্যাটি কত?",
          "word_digit_fraction", "multiple of 11")


def test_fraction_formers():
    check("একটি ভগ্নাংশের লব ও হরের যোগফল 17; উভয়ের সঙ্গে 3 যোগ করলে ভগ্নাংশটি 8/15 হয়। ভগ্নাংশটি কত?",
          "word_digit_fraction", "5/12")
    check("The denominator of a fraction is 4 more than the numerator and the fraction equals 3/5. "
          "Find the fraction.", "word_digit_fraction", "6/10")
    check("একটি ভগ্নাংশের হর লবের চেয়ে 6 বেশি এবং ভগ্নাংশটি 5/8 হলে ভগ্নাংশটি কত?",
          "word_digit_fraction", "10/16")


def test_classic_digit_still_word_digits():
    check("The sum of the digits of a two-digit number is 9. If the digits are interchanged "
          "the number increases by 27. Find the number.", "word_digits", "36")


# --- clock hands ---
def test_clock_angle():
    check("ঘড়িতে 4টা 20 মিনিটে কাঁটাদ্বয়ের মধ্যবর্তী কোণ কত?", "clock_angle", "10°")
    check("What is the angle between the hands of a clock at 7:20?", "clock_angle", "100°")
    check("ghorite 9ta 30 minute katadwayer moddhoborti kon koto?", "clock_angle", "105°")


def test_clock_events():
    check("At what time after 3 o'clock do the hands of a clock coincide?",
          "clock_angle", "3:16:21.8")
    r = check("4টার পর ঘড়ির কাঁটা দুটি কখন মিলিত হবে?", "clock_angle", "4:21:49.1")
    check("After 5 o'clock, when are the hands of a clock opposite each other?",
          "clock_angle", "6:00:00.0")


# --- inverse mensuration ---
def test_inverse_square_circle():
    check("একটি বর্গক্ষেত্রের ক্ষেত্রফল 144 বর্গ সে.মি. হলে বাহু কত?", "mensuration_inverse", "side 12")
    check("একটি বর্গক্ষেত্রের পরিসীমা 52 সে.মি. হলে বাহু কত?", "mensuration_inverse", "side 13")
    r = check("A circle has area 154 cm². Find its radius.", "mensuration_inverse", "7.00")
    assert abs(r.value - 7.0) < 0.01
    check("একটি বৃত্তের পরিধি 88 সে.মি. হলে ব্যাসার্ধ কত?", "mensuration_inverse", "14.01")


def test_inverse_rectangle_triangle():
    check("একটি আয়তক্ষেত্রের ক্ষেত্রফল 96 বর্গমিটার ও প্রস্থ 8 মিটার হলে দৈর্ঘ্য কত?",
          "mensuration_inverse", "length 12")
    check("একটি আয়তক্ষেত্রের পরিসীমা 40 মিটার ও দৈর্ঘ্য 13 মিটার হলে প্রস্থ কত?",
          "mensuration_inverse", "width 7")
    check("একটি ত্রিভুজের ক্ষেত্রফল 84 বর্গ সে.মি. ও ভূমি 14 সে.মি. হলে উচ্চতা কত?",
          "mensuration_inverse", "height 12")
    check("একটি সামান্তরিকের ক্ষেত্রফল 90 বর্গ সে.মি. ও ভূমি 15 সে.মি. হলে উচ্চতা কত?",
          "mensuration_inverse", "height 6")
    check("একটি রম্বসের ক্ষেত্রফল 96 বর্গ সে.মি. ও একটি কর্ণ 12 সে.মি. হলে অপর কর্ণ কত?",
          "mensuration_inverse", "diagonal 16")


def test_inverse_solids():
    check("একটি ঘনকের আয়তন 343 ঘন সে.মি. হলে বাহু কত?", "mensuration_inverse", "side 7")
    check("একটি ঘনকের সমগ্রতলের ক্ষেত্রফল 150 বর্গ সে.মি. হলে বাহু কত?",
          "mensuration_inverse", "side 5")
    r = check("একটি বেলনের আয়তন 770 ঘন সে.মি. ও ব্যাসার্ধ 7 সে.মি. হলে উচ্চতা কত?",
              "mensuration_inverse", "5.00")
    assert abs(r.value - 5.0) < 0.01
    check("একটি আয়তাকার ঘনবস্তুর আয়তন 240 ঘন সে.মি., দৈর্ঘ্য 8 ও প্রস্থ 6 সে.মি. হলে উচ্চতা কত?",
          "mensuration_inverse", "height 5")
    r = check("A sphere has volume 113.1 cm³. Find its radius.", "mensuration_inverse")
    assert abs(r.value - 3.0) < 0.05


def test_forward_mensuration_not_stolen():
    check("একটি আয়তক্ষেত্রের দৈর্ঘ্য 12 মিটার ও প্রস্থ 5 মিটার হলে ক্ষেত্রফল কত?", "mensuration", "60")
    check("একটি বৃত্তের ব্যাসার্ধ 7 সে.মি. হলে ক্ষেত্রফল কত?", "mensuration", "153.94")


# --- characteristic + mantissa ---
def test_char_mantissa():
    r = check("0.00456 এর সাধারণ লগের পূর্ণক ও অংশক নির্ণয় করো", "log_char_mantissa", "0.6590")
    assert "3̅" in r.answer_en
    check("Find the characteristic and mantissa of log 456", "log_char_mantissa",
          "characteristic 2, mantissa 0.6590")
    check("log 0.0789 এর পূর্ণক ও অংশক কত?", "log_char_mantissa", "0.8971")


def test_char_mantissa_reverse():
    r = check("একটি সংখ্যার লগের পূর্ণক 2 ও অংশক 0.6590 হলে সংখ্যাটি কত?",
              "log_char_mantissa", "456")
    assert abs(r.value - 456) < 1


def test_characteristic_only_still_scientific():
    check("0.0035 এর সাধারণ লগের পূর্ণক কত?", "scientific_form")


# --- fuller proof guides ---
@pytest.mark.parametrize("q", [
    "প্রমাণ করো ত্রিভুজের বহিঃস্থ কোণ অন্তঃস্থ বিপরীত কোণ দুটির যোগফলের সমান",
    "প্রমাণ করো সমকোণী ত্রিভুজের অতিভুজের মধ্যবিন্দু তিন শীর্ষ থেকে সমান দূরে অবস্থিত",
    "প্রমাণ করো কেন্দ্র থেকে জ্যার উপর লম্ব জ্যাকে সমদ্বিখণ্ডিত করে",
    "প্রমাণ করো সমান জ্যা কেন্দ্র থেকে সমান দূরে অবস্থিত",
    "প্রমাণ করো একই বৃত্তাংশস্থ কোণগুলো সমান",
    "প্রমাণ করো বহিঃস্থ বিন্দু থেকে বৃত্তে অঙ্কিত দুইটি স্পর্শক সমান",
    "দেখাও যে a/b = c/d হলে যোজন-বিয়োজন প্রক্রিয়ায় (a+b)/(a-b) = (c+d)/(c-d)",
    "প্রমাণ করো সমান্তর ধারার সমষ্টির সূত্র Sn = n/2{2a+(n-1)d}",
    "প্রমাণ করো প্রথম nটি বিজোড় সংখ্যার যোগফল n²",
    "প্রমাণ করো ত্রিভুজের বাহু দুটির মধ্যবিন্দুর সংযোগ রেখাংশ তৃতীয় বাহুর সমান্তরাল ও অর্ধেক",
    "প্রমাণ করো সদৃশ ত্রিভুজের ক্ষেত্রফলের অনুপাত অনুরূপ বাহুর বর্গের অনুপাতের সমান",
    "Prove that equal chords of a circle are equidistant from the centre",
    "Prove that the line joining the midpoints of two sides of a triangle is parallel to the third side",
])
def test_proof_guide_applied(q):
    r = check(q, "proof_guide_applied")
    assert len(r.steps) >= 3


def test_old_proof_and_identity_not_stolen():
    check("প্রমাণ করো অর্ধবৃত্তস্থ কোণ এক সমকোণ", "proof_guide")
    check("sin^2 A + cos^2 A = 1 প্রমাণ করো", "prove_identity")


# --- Ch7 triangle construction variants ---
@pytest.mark.parametrize("q", [
    "পরিসীমা 14 সে.মি. ও ভূমি-কোণ 60° ও 45° হলে ত্রিভুজটি আঁকো",
    "ভূমি 6 সে.মি., অপর দুই বাহুর যোগফল 10 সে.মি. ও ভূমি-কোণ 50° হলে ত্রিভুজ আঁকো",
    "ভূমি 7 সে.মি., অপর দুই বাহুর অন্তর 2 সে.মি. ও ভূমি-কোণ 40° হলে ত্রিভুজ অঙ্কন করো",
    "ভূমি 8 সে.মি. ও ভূমি-কোণ 55° ও 65° হলে ত্রিভুজটি আঁকো",
    "Construct a triangle with base 6 cm, sum of the other two sides 10 cm and a base angle of 50°.",
    "Construct a triangle whose perimeter is 15 cm and base angles are 60° and 45°.",
])
def test_construction_triangle_variants(q):
    r = check(q, "construction_triangle")
    assert len(r.steps) >= 3


def test_construction_impossible_variants():
    check("ভূমি 10 সে.মি., অপর দুই বাহুর যোগফল 8 সে.মি. হলে ত্রিভুজ আঁকো",
          "construction_triangle", "No such triangle")
    check("পরিসীমা 14 সে.মি. ও ভূমি-কোণ 100° ও 90° হলে ত্রিভুজটি আঁকো",
          "construction_triangle", "No such triangle")


def test_plain_construction_not_stolen():
    check("5 সে.মি. বাহুবিশিষ্ট একটি সমবাহু ত্রিভুজ আঁকো", "construction_steps")
