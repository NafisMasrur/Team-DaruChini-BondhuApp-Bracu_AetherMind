"""Physics gap batch 2 (2026-12-17 taxonomy remaining partials).

Every case is a custom variant (changed numbers / BN / EN / Banglish wording),
never a fitted book question. Guard cases pin neighbouring types so the new
recognizers cannot steal them.
"""
import pytest

from app.solvers import solve

CASES = [
    # 1.1 standalone unit conversion
    ("5 km ke metre e convert koro", "phy_unit_conversion", "5000 m"),
    ("Convert 2.5 hours to seconds", "phy_unit_conversion", "9000 s"),
    ("৩.৫ কিলোমিটার = কত মিটার?", "phy_unit_conversion", "3500 m"),
    ("500 g koto kg?", "phy_unit_conversion", "0.5 kg"),
    ("72 km/h = koto m/s?", "phy_unit_conversion", "20 m/s"),
    ("2 litre = koto m3?", "phy_unit_conversion", "0.002 m³"),
    ("10 inch = koto cm?", "phy_unit_conversion", "25.4 cm"),
    ("3 kWh = koto joule?", "phy_unit_conversion", "1.08 × 10^7 J"),
    ("Convert 1.5 tonne to kg", "phy_unit_conversion", "1500 kg"),
    ("২ ঘণ্টা = কত সেকেন্ড?", "phy_unit_conversion", "7200 s"),
    ("how many cm in 2.5 metre?", "phy_unit_conversion", "250 cm"),
    ("0.8 g/cc = koto kg/m3?", "phy_unit_conversion", "800 kg/m³"),
    ("5 hp = koto watt?", "phy_unit_conversion", "3730 W"),
    # 3.2 force over time / impulse-momentum compose
    ("5 kg bostur upor 100 N bol 10 s dhore kaj korle beg o durotto koto?",
     "phy_force_time", "final velocity v = 200 m/s, distance s = 1000 m"),
    ("A 4 kg body, force 20 N acts for 3 s from rest. Find final velocity and distance.",
     "phy_force_time", "impulse Δp = 60"),
    ("ভর 2 kg, বল 10 N, সময় 4 s হলে ভরবেগের পরিবর্তন ও শেষ বেগ কত?",
     "phy_force_time", "final velocity v = 20 m/s"),
    ("impulse: 50 N force for 0.2 s on 1 kg ball at rest, final speed?",
     "phy_force_time", "final velocity v = 10 m/s"),
    ("A 10 kg box, applied force 60 N, friction 10 N, for 4 s. Final velocity and distance?",
     "phy_force_time", "final velocity v = 20 m/s, distance s = 40 m"),
    ("বল 100 N, সময় 5 s, দূরত্ব 125 m হলে ভর কত? স্থির থেকে শুরু",
     "phy_force_time", "mass m = 10 kg"),
    # 4.7 staged / multi-step efficiency
    ("একটি মোটরের কর্মদক্ষতা 80%, আরেক ধাপে 90% হলে মোট কর্মদক্ষতা কত?",
     "phy_efficiency_stages", "72%"),
    ("4 stages each 10% loss, overall efficiency koto?", "phy_efficiency_stages", "65.61%"),
    ("input 500 J, stage1 efficiency 80%, stage2 75%, useful output koto?",
     "phy_efficiency_stages", "useful output = 300 J"),
    ("তিন ধাপে প্রতি ধাপে 20% অপচয় হলে মোট কর্মদক্ষতা কত?", "phy_efficiency_stages", "51.2%"),
    ("input power 2000 W, two stages efficiency 90% and 80%, useful power koto?",
     "phy_efficiency_stages", "useful output = 1440 W"),
    # 4.8 E = mc², SSC wording, both directions
    ("1 g bhorer somotullo shokti koto? E=mc2", "phy_mass_energy", "9 × 10^13 J"),
    ("ভর 2 kg সম্পূর্ণ শক্তিতে রূপান্তরিত হলে কত শক্তি পাওয়া যাবে?",
     "phy_mass_energy", "1.8 × 10^17 J"),
    ("How much mass is equivalent to 9e16 J energy?", "phy_mass_energy", "mass m = 1 kg"),
    ("শক্তি 1.8×10^17 J হলে সমতুল্য ভর কত?", "phy_mass_energy", "mass m = 2 kg"),
    ("E = mc^2, m = 0.5 kg hole E koto?", "phy_mass_energy", "4.5 × 10^16 J"),
    # 5.2 mixture density (all masses count)
    ("1 kg pani o 0.25 kg lobon mishiye ayoton 1200 cc hole mishroner ghonotto koto?",
     "phy_mixture_density", "1041.67 kg/m³"),
    ("মিশ্রণের ঘনত্ব: 2 kg তরল A ও 3 kg তরল B, মোট আয়তন 4 litre",
     "phy_mixture_density", "1250 kg/m³"),
    ("Mix 200 g salt in water, total volume 1 litre, mixture density?",
     "phy_mixture_density", "1200 kg/m³"),
    ("500 ml panite 100 g chini mishale ghonotto koto?", "phy_mixture_density", "1200 kg/m³"),
    ("দুটি তরল মিশ্রণ: ঘনত্ব 800 kg/m3 আয়তন 2 litre ও ঘনত্ব 1000 kg/m3 আয়তন 3 litre, মিশ্রণের ঘনত্ব কত?",
     "phy_mixture_density", "920 kg/m³"),
    # 7.1 pendulum period / length / g / frequency
    ("সরল দোলকের দৈর্ঘ্য 1 m হলে পর্যায়কাল কত?", "phy_pendulum", "period T = 2.01 s"),
    ("Pendulum length 0.25 m, period and frequency koto?", "phy_pendulum", "frequency f = 0.9965 Hz"),
    ("দোলকের পর্যায়কাল 2 s হলে দৈর্ঘ্য কত?", "phy_pendulum", "length L = 0.9929 m"),
    ("pendulum period 1.5 s, g koto? length 0.56 m", "phy_pendulum", "g = 9.83 m/s²"),
    ("pendulum length 100 cm, period koto?", "phy_pendulum", "period T = 2.01 s"),
    ("চাঁদে দোলকের দৈর্ঘ্য 1 m, g = 1.6 m/s2 হলে পর্যায়কাল কত?", "phy_pendulum", "period T = 4.97 s"),
    # 9.4 TIR / optical fibre critical angle
    ("optical fibre core refractive index 1.50 cladding 1.45, critical angle koto?",
     "phy_tir_critical", "75.16°"),
    ("পূর্ণ অভ্যন্তরীণ প্রতিফলনের সংকট কোণ: n1=1.5 n2=1.33", "phy_tir_critical", "62.46°"),
    ("glass n=1.5 theke bayute critical angle koto, incidence 50 degree hole TIR hobe ki?",
     "phy_tir_critical", "total internal reflection will occur"),
    ("fibre e apoton kon 80 degree, core 1.48 clad 1.46, TIR hobe ki?",
     "phy_tir_critical", "no total internal reflection"),
    ("critical angle 42 degree hole refractive index koto?", "phy_tir_critical", "n = 1.49"),
    ("n1 = 1.33, n2 = 1.5, critical angle koto?", "phy_tir_critical", "no critical angle"),
    # 10.3 electric field strength variants
    ("3 C charge 10 N bol onubhob korle electric field strength koto?",
     "phy_electric_field", "E = 3.33 N/C"),
    ("তড়িৎ প্রাবল্য: আধান 2e-6 C থেকে 0.3 m দূরে ক্ষেত্র কত?",
     "phy_electric_field", "2 × 10^5 N/C"),
    ("Electric field at 2 m from charge 4e-6 C?", "phy_electric_field", "E = 9000 N/C"),
    ("বিভব পার্থক্য 100 V, দূরত্ব 0.5 m হলে তড়িৎ প্রাবল্য কত?",
     "phy_electric_field", "E = 200 V/m"),
    ("E = F/q, F=20 N q=4 C hole E koto?", "phy_electric_field", "E = 5 N/C"),
    ("electric field E = 500 N/C, charge 2e-6 C hole force koto?",
     "phy_electric_field", "force F = 0.001 N"),
]

GUARDS = [
    # neighbouring types must keep their questions
    ("কাঠের ঘনত্ব 500 kg/m3, পানিতে কত শতাংশ ডুবে থাকবে?", "phy_floating"),
    ("A car travels 60 km in 2 hours, speed koto?", "phy_speed"),
    ("100 W bulb 5 hours cholle koto unit?", "phy_electric_bill"),
    ("98.4 degree Fahrenheit Celsius e koto?", "phy_temp_scale"),
    ("density 800 kg/m3, volume 2 m3 hole mass koto?", "phy_density"),
    ("force 20 N mass 4 kg hole acceleration koto?", "phy_force"),
    ("একটি বস্তুর ভর 5 kg, আয়তন 0.01 m3 হলে ঘনত্ব কত?", "phy_density"),
    ("motor 1000 W, 15 s e 100 kg 10 m tulle efficiency koto?", "phy_motor_efficiency"),
    ("Air to glass refractive index 1.6 incidence angle 45 degrees, find refraction angle", "phy_snell"),
    ("দুটি আধান 2 μC ও 3 μC, দূরত্ব 0.3 m হলে বল কত?", "phy_coulomb"),
    ("wave frequency 50 Hz, wavelength 2 m hole speed koto?", "phy_wave"),
    ("স্প্রিং ধ্রুবক 100 N/m, প্রসারণ 0.1 m হলে শক্তি কত?", "phy_spring_energy"),
    ("বর্গাকার বইয়ের দৈর্ঘ্য মাপতে 10% ত্রুটি হলে ক্ষেত্রফলে ত্রুটি কত শতাংশ?", "phy_error_propagation"),
]


@pytest.mark.parametrize("question,type_id,expected", CASES)
def test_physics_gap_batch2(question, type_id, expected):
    result = solve(question)
    assert result is not None, question
    assert result.type_id == type_id, (question, result.type_id, result.answer_en)
    assert expected in result.answer_en, (question, result.answer_en)
    assert result.hint_bn and result.hint_en and result.steps


@pytest.mark.parametrize("question,type_id", GUARDS)
def test_physics_gap_batch2_guards(question, type_id):
    result = solve(question)
    assert result is not None, question
    assert result.type_id == type_id, (question, result.type_id, result.answer_en)
