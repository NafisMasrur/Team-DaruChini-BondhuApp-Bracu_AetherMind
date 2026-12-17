"""Physics gap batch 1 (2026-12-17 taxonomy): wrong-target fixes + missing types.

Every case is a custom variant (changed numbers / BN / EN / Banglish wording),
never a fitted book question.
"""
import pytest

from app.solvers import solve

CASES = [
    # Snell angle, not speed; relative RI; find n; TIR guard
    ("Air to glass refractive index 1.6 incidence angle 45 degrees, find refraction angle", "phy_snell", "26.23"),
    ("আপতন কোণ 60°, প্রতিসরণ কোণ 45° হলে প্রতিসরণাঙ্ক কত?", "phy_snell", "1.22"),
    ("কাচের প্রতিসরণাঙ্ক ১.৫২ ও পানির ১.৩৩ হলে আপেক্ষিক প্রতিসরণাঙ্ক কত?", "phy_snell", "0.875"),
    ("n1 = 1.5, n2 = 1, incidence angle = 60 degrees, refraction angle koto?", "phy_snell", "total internal reflection"),
    # Floating fraction, not chemistry %
    ("কাঠের ঘনত্ব 500 kg/m3, পানিতে কত শতাংশ ডুবে থাকবে?", "phy_floating", "50%"),
    ("A block of density 0.8 g/cc floats in water. What percentage is submerged?", "phy_floating", "80%"),
    ("density 1200 kg/m3 er bostu panite vasbe ki, koto shotangsho dube thakbe?", "phy_floating", "sinks"),
    # Latent heat target Q; ice mixing incl. partial melt
    ("0.5 kg ice melt korte koto tap lagbe? latent heat 336000 J/kg", "phy_latent_heat", "1.68"),
    ("How much heat melts 2 kg of ice? Latent heat 334 kJ/kg", "phy_latent_heat", "6.68"),
    ("100 g ice into 1 kg water at 30 C, final temperature? latent heat 334000 J/kg", "phy_ice_mixing", "20.04"),
    ("৫০০ g বরফ 1 kg পানিতে মেশালে শেষ তাপমাত্রা কত? পানির তাপমাত্রা 10 °C, সুপ্ত তাপ 334000 J/kg", "phy_ice_mixing", "0 °C"),
    # Coulomb routing (H atom)
    ("Hydrogen atom electron proton charge 1.6e-19 C distance 5.3e-11 m Coulomb force koto?", "phy_coulomb_force", "8.2"),
    ("দুটি আধান 2e-6 C ও 3e-6 C, দূরত্ব 0.3 m হলে কুলম্ব বল কত?", "phy_coulomb_force", "0.6"),
    # Temperature scales + equal
    ("98.4 degree Fahrenheit Celsius e koto?", "phy_temp_scale", "36.89"),
    ("Convert 300 Kelvin to Celsius", "phy_temp_scale", "26.85"),
    ("কোন তাপমাত্রায় সেলসিয়াস ও ফারেনহাইট স্কেলের মান সমান হবে?", "phy_temp_scale", "40"),
    ("Celsius ar Kelvin soman hobe kon tapmatray?", "phy_temp_scale", "never equal"),
    # Cells EMF
    ("দুটি 1.5 V কোষ শ্রেণিতে যুক্ত করলে মোট বিভব কত?", "phy_cells", "3 V"),
    ("Three 2 V cells in parallel, total EMF koto?", "phy_cells", "2 V"),
    # Plane mirror
    ("দুটি সমতল আয়না 60° কোণে থাকলে কয়টি প্রতিবিম্ব হবে?", "phy_plane_mirror", "5"),
    ("A person 1.7 m tall needs a full-length mirror. Minimum length koto?", "phy_plane_mirror", "0.85"),
    # Gravitation
    ("পৃথিবীর পৃষ্ঠ থেকে 400 km উচ্চতায় g এর মান কত?", "phy_gravitation", "8.68"),
    ("Gravity at height 6400 km above Earth, g koto?", "phy_gravitation", "2.45"),
    # Spring + KE=PE
    ("স্প্রিং ধ্রুবক 100000 N/m, 5 kg বস্তু 10 m/s বেগে স্প্রিংয়ে আঘাত করলে সংকোচন কত?", "phy_spring_energy", "0.0707"),
    ("50 m/s বেগে ছোড়া বস্তুর কোন উচ্চতায় গতিশক্তি ও বিভবশক্তি সমান হবে?", "phy_spring_energy", "63.78"),
    # Charge equilibrium + potential
    ("+9C ও +16C আধান 1 m দূরে থাকলে কোথায় তৃতীয় আধান রাখলে বল শূন্য হবে?", "phy_charge_equilibrium", "0.4286"),
    ("5 C আধান সরাতে 100 J কাজ হলে বিভব পার্থক্য কত?", "phy_charge_equilibrium", "20 V"),
    # Error propagation
    ("বর্গাকার বইয়ের দৈর্ঘ্য মাপতে 10% ত্রুটি হলে ক্ষেত্রফলে ত্রুটি কত শতাংশ?", "phy_error_propagation", "20%"),
    ("Length error 2% hole volume e error koto %?", "phy_error_propagation", "6%"),
    # Sound vs temperature
    ("10 °C তাপমাত্রায় শব্দের বেগ 338 m/s হলে 30 °C তাপমাত্রায় কত?", "phy_sound_temp", "350"),
    # Young's modulus, crown, density heating
    ("একটি তারে 1000 N বল, প্রস্থচ্ছেদ 1 mm2, দৈর্ঘ্য 2 m, প্রসারণ 1 mm হলে ইয়াংস মডুলাস কত?", "phy_youngs_modulus", "2 × 10^12"),
    ("একটি মুকুটের বাতাসে ভর 10 kg, পানিতে আপাত ভর 9.4 kg হলে ঘনত্ব কত?", "phy_crown_density", "16666"),
    ("সোনার ঘনত্ব 19300 kg/m3, দৈর্ঘ্য প্রসারণ সহগ 14 × 10^-6 /°C, তাপমাত্রা 100 °C বাড়ালে নতুন ঘনত্ব কত?", "phy_density_heating", "19219"),
    # Transformer DC, decay
    ("ট্রান্সফরমারের মুখ্য কুণ্ডলীতে 12 V DC দিলে গৌণ বিভব কত?", "phy_transformer_dc", "0 V"),
    ("একটি নিউক্লিয়াসের পারমাণবিক সংখ্যা 92, ভরসংখ্যা 238, আলফা ক্ষয়ের পর কন্যা মৌলের Z ও A কত?", "phy_decay_daughter", "Z = 90"),
    ("Z = 6, A = 14 nucleus beta decay hole daughter Z A koto?", "phy_decay_daughter", "Z = 7"),
]


@pytest.mark.parametrize("question,type_id,expected", CASES)
def test_physics_gap_batch1(question, type_id, expected):
    result = solve(question)
    assert result is not None, question
    # a plain two-charge question stays with the older, proven Coulomb solver
    older = {"phy_coulomb_force": "phy_coulomb"}
    assert result.type_id in (type_id, older.get(type_id)), (question, result.type_id, result.answer_en)
    assert expected in result.answer_en, (question, result.answer_en)
