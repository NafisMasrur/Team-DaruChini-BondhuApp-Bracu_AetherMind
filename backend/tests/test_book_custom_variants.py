"""Custom variations of NCTB Physics, Chemistry, and Math book problems (Bangla & English).

Verifies that Bondhu detects and solves fresh phrasings and numbers of the same book types.
"""
import pytest

from app import solvers


@pytest.mark.parametrize("text,expected_type,expected_sub", [
    # Physics custom variants (Motion, Force, Momentum, Work/Energy, Ohm's law, Wave, Heat)
    ("A bike starts from rest and reaches a velocity of 30 m/s in 6 s. Find its acceleration.", "phy_motion", "5"),
    ("একটি গাড়ি স্থির অবস্থা থেকে যাত্রা শুরু করে 4 s সময়ে 24 m/s বেগ প্রাপ্ত হয়। এর ত্বরণ কত?", "phy_motion", "6"),
    ("What force is needed to give a 12 kg object an acceleration of 3 m/s²?", "phy_force", "36 N"),
    ("৫ kg ভরের একটি বস্তুর উপর কত বল প্রয়োগ করলে ৪ m/s² ত্বরণ সৃষ্টি হবে?", "phy_force", "২০ নিউটন"),
    ("A 20 Ω resistor carries a current of 0.5 A. What is the potential difference?", "phy_ohm", "10 V"),
    ("১৫ Ω রোধের মধ্য দিয়ে ৩ A তড়িৎ প্রবাহিত হলে বিভব পার্থক্য কত?", "phy_ohm", "৪৫ ভোল্ট"),
    ("Find the kinetic energy of a 4 kg ball moving at 5 m/s.", "phy_energy", "50 J"),
    ("A wave has frequency 500 Hz and wavelength 0.68 m. Find its velocity.", "phy_wave", "340 m/s"),
    # Chemistry custom variants (Mole, Molarity, Percent composition, Stoichiometry, Hybridization)
    ("What is the volume of 32 g of oxygen gas at STP?", "chem_mole", "22.4 L at STP"),
    ("প্রমাণ অবস্থায় 64 গ্রাম অক্সিজেন গ্যাসের আয়তন কত?", "chem_mole", "৪৪.৮"),
    ("প্রমাণ অবস্থায় 10 গ্রাম হাইড্রোজেন গ্যাসের আয়তন কত?", "chem_mole", "১১২"),
    ("What is the molarity when 40 g NaOH is dissolved in 500 mL solution?", "chem_molarity", "2 M"),
    ("Find the percentage of nitrogen in NH3.", "chem_percent", "82.35%"),
    ("What is the hybridization and bond angle of NH3?", "chem_hybrid", "sp³"),
    # Math custom variants (Height & distance Bangla/English, Series Bangla/English, Algebra)
    ("18 মিটার লম্বা একটি মই একটি দেওয়ালের ছাদ বরাবর ঠেস দিয়ে ভূমির সঙ্গে 45° কোণ উৎপন্ন করে। দেওয়ালটির উচ্চতা কত?", "height_distance", "১২.৭৩"),
    ("3 মিটার লম্বা একটি মই ভূমির সাথে 60° কোণ তৈরি করে একটি দেওয়ালের শীর্ষ স্পর্শ করে। দেওয়ালের উচ্চতা কত?", "height_distance", "২.৬"),
    ("A 10 m ladder leans against a wall making 30° with the ground. How high does it reach?", "height_distance", "5 m"),
    ("13 + 20 + 27 + 34 + ··· + 111 ধারাটির পদ সংখ্যা কত?", "series_more", "১৫টি পদ"),
    ("কোনো সমান্তর ধারার 12 তম পদ 77 হলে, এর প্রথম 23টি পদের সমষ্টি কত?", "series_more", "১৭৭১"),
    ("If a + b = 7 and ab = 10, find a² + b².", "conditional_value", "29"),
])
def test_custom_book_problem_variants(text, expected_type, expected_sub):
    res = solvers.solve(text)
    assert res is not None, f"Could not detect: {text}"
    assert res.type_id == expected_type, f"Expected {expected_type}, got {res.type_id} for: {text}"
    ans = res.answer_bn if any("\u0980" <= c <= "\u09ff" for c in expected_sub) else res.answer_en
    assert expected_sub in ans, f"Expected {expected_sub!r} in {ans!r} for: {text}"
