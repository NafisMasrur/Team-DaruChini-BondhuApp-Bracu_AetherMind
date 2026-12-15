"""Physics and Chemistry numericals that are NOT from the books: the solver must recognise the type and get the number."""
import pytest

from app.solvers import solve


@pytest.mark.parametrize("unit", ["km/hour", "km/h", "km / hr", "km per hour", "kmph", "kilometers per hour", "কিমি/ঘন্টা"])
def test_acceleration_from_rest_with_speed_units(unit):
    result = solve(f"The velocity of a car is increased to 60 {unit} within 1 minute of\n"
                   "starting from rest. What is its acceleration?")
    assert result.type_id == "phy_motion"
    assert result.answer_en == "acceleration a = 0.2778 m/s²"
    assert any("5/18" in step.en for step in result.steps)
    assert any("v = u + at" in step.en for step in result.steps)


PHY = [
    ("A piece of iron of mass 390 g has a volume of 50 cm³. Find its density.", "phy_density", 7800),
    ("একটি বস্তুর ঘনত্ব ২৭০০ কেজি/মি³ এবং আয়তন ০.০২ ঘনমিটার হলে ভর কত?", "phy_density", 54),
    ("The main scale reading of a slide callipers is 3.2 cm, vernier coincidence 6 and vernier constant 0.01 cm. Find the length.", "phy_vernier", 0.0326),
    ("A rod measured 20 cm has an absolute error of 0.2 cm. Find the percentage relative error.", "phy_error", 1),
    ("A bike moving at 5 m/s accelerates at 2 m/s² for 4 s. Find its final velocity.", "phy_motion", 13),
    ("একটি ট্রেন ২০ মি/সে বেগে চলছিল, ব্রেক চাপার পর ১০ সেকেন্ডে থেমে যায়। মন্দন কত?", "phy_motion", -2),
    ("A car starts from rest with an acceleration of 3 m/s². How far does it go in 6 s?", "phy_motion", 54),
    ("A body moving at 10 m/s reaches 30 m/s after travelling 100 m with uniform acceleration. Find the acceleration.", "phy_motion", 4),
    ("A cyclist covers 18 km in 1.5 hours. Find the average speed.", "phy_speed", 3.333),
    ("A ball is dropped from a height of 80 m. Find its velocity on reaching the ground.", "phy_free_fall", 39.6),
    ("একটি পাথর খাড়া উপরে ২৯.৪ মি/সে বেগে নিক্ষেপ করা হলো। সর্বোচ্চ উচ্চতা কত?", "phy_free_fall", 44.1),
    ("A 10 kg trolley is pushed with a force of 50 N. The friction is 10 N. Find its acceleration.", "phy_force", 4),
    ("৫ কেজি ভরের একটি বস্তুতে ২ মি/সে² ত্বরণ সৃষ্টি করতে কত বল প্রয়োজন?", "phy_force", 10),
    ("A 0.2 kg ball moving at 20 m/s is stopped by a player in 0.1 s. Find the force.", "phy_momentum", -40),
    ("A 3 kg object moving at 4 m/s hits a 1 kg object at rest and they move together. Find their common velocity.", "phy_collision", 3),
    ("Find the weight of a 60 kg man.", "phy_weight", 588),
    ("A force of 20 N pushes a box 15 m. How much work is done?", "phy_work", 300),
    ("A 1000 kg car moves at 20 m/s. Find its kinetic energy.", "phy_energy", 2e5),
    ("৫০ কেজি ভরের একজন লোক ১০ মিটার উঁচু সিঁড়ি বেয়ে উঠলে তার বিভবশক্তি কত?", "phy_energy", 4900),
    ("A pump lifts 200 kg of water to a height of 15 m in 30 s. Find its power.", "phy_power", 980),
    ("Find the pressure at a depth of 10 m in water.", "phy_pressure", 98000),
    ("A force of 500 N acts on an area of 2 m². Find the pressure.", "phy_pressure", 250),
    ("A body of volume 500 cm³ is fully immersed in water. Find the buoyant force.", "phy_buoyancy", 4.9),
    ("How much heat is needed to raise the temperature of 5 kg of water from 25 °C to 75 °C?", "phy_heat", 1.05e6),
    ("How much heat is needed to melt 2 kg of ice? Latent heat of fusion of ice is 336000 J/kg.", "phy_heat", 6.72e5),
    ("A copper rod is 2 m long at 10 °C and 2.0017 m at 60 °C. Find α.", "phy_expansion", 1.7e-5),
    ("A wave of frequency 200 Hz has a wavelength of 1.7 m. Find its speed.", "phy_wave", 340),
    ("শব্দের বেগ ৩৪০ মি/সে এবং কম্পাঙ্ক ৬৮০ হার্জ হলে তরঙ্গদৈর্ঘ্য কত?", "phy_wave", 0.5),
    ("A boy hears the echo of his shout from a wall after 2 s. The speed of sound is 340 m/s. How far is the wall?", "phy_echo", 340),
    ("An object is placed 15 cm from a concave mirror of focal length 10 cm. Find the image distance.", "phy_mirror", 0.3),
    ("An object is 30 cm from a convex lens of focal length 20 cm. Find the image distance.", "phy_lens", 0.6),
    ("Find the power of a concave lens of focal length -50 cm.", "phy_lens_power", -2),
    ("The speed of light in water is 2.25 × 10^8 m/s. Find the refractive index of water.", "phy_refraction", 1.333),
    ("Two charges of 4 μC and 5 μC are 0.2 m apart. Find the force between them.", "phy_coulomb", 4.5),
    ("A 20 μF capacitor is connected to 100 V. How much charge does it store?", "phy_capacitor", 0.002),
    ("A 60 W bulb is connected to 220 V. Find the current.", "phy_ohm", 0.2727),
    ("১২ ভোল্ট ব্যাটারির সাথে ৪ ওহম রোধ যুক্ত করলে কত প্রবাহ চলবে?", "phy_ohm", 3),
    ("A 1000 W iron is used 2 hours a day for 30 days. Find the energy used in kWh.", "phy_electric_bill", 60),
    ("A current of 0.5 A flows for 2 minutes. How much charge passes?", "phy_charge_current", 60),
    ("A transformer has 100 primary turns and 2000 secondary turns. The primary voltage is 220 V. Find the secondary voltage.", "phy_transformer", 4400),
]

CHEM = [
    ("Find the molar mass of Na2CO3.", "chem_molar_mass", 106),
    ("CaCO3 এর আণবিক ভর কত?", "chem_molar_mass", 100),
    ("How many moles are there in 88 g of CO2?", "chem_mole", 2),
    ("How many molecules are in 9 g of water?", "chem_mole", 3.01e23),
    ("What is the volume of 2 moles of NH3 at STP?", "chem_mole", 44.8),
    ("4 g NaOH is dissolved to make 500 mL solution. Find the molarity.", "chem_molarity", 0.2),
    ("How much water must be added to 100 mL of 2 M HCl to make it 0.5 M?", "chem_molarity", 0.3),
    ("A compound contains 40% C, 6.67% H and 53.33% O. Find its empirical formula.", "chem_empirical", None),
    ("How many grams of CO2 are produced by burning 16 g of CH4? CH4 + 2O2 → CO2 + 2H2O", "chem_stoichiometry", 44),
    ("What mass of KCl is produced from 24.5 g of KClO3? 2KClO3 → 2KCl + 3O2", "chem_stoichiometry", 14.9),
    ("Chlorine has isotopes 35Cl (75%) and 37Cl (25%). Find its average atomic mass.", "chem_isotope", 35.5),
    ("Find the pH of 0.001 M HCl solution.", "chem_ph", 3),
]

TEXT = [
    ("Find the percentage of nitrogen in NH4NO3.", "chem_percent", "35"),
    ("Balance: C3H8 + O2 → CO2 + H2O", "chem_balance", "C3H8 + 5O2 → 3CO2 + 4H2O"),
    ("সমতা কর: Fe + O2 → Fe2O3", "chem_balance", "4Fe + 3O2 → 2Fe2O3"),
    ("A compound contains 40% C, 6.67% H and 53.33% O. Find its empirical formula.", "chem_empirical", "CH2O"),
    ("Write the electron configuration of Cl.", "chem_atom_structure", "3s^2 3p^5"),
    ("Find the number of protons, neutrons and electrons in 27Al.", "chem_atom_structure", "neutrons 14"),
    ("Find the oxidation number of S in H2SO4.", "chem_oxidation", "+6"),
    ("Compare the rates of diffusion of CH4 and SO2.", "chem_graham", "2 : 1"),
]


@pytest.mark.parametrize("q,tid,val", PHY + [c for c in CHEM if c[2] is not None])
def test_numerical(q, tid, val):
    r = solve(q)
    assert r is not None, q
    assert r.type_id == tid, (q, r.type_id)
    got = r.value[0] if isinstance(r.value, (list, tuple)) else r.value
    if isinstance(got, str):
        got = float(got.split("=")[-1])
    assert got == pytest.approx(val, rel=2e-3), (q, r.value, r.answer_en)
    assert len(r.steps) >= 1


@pytest.mark.parametrize("q,tid,text", TEXT)
def test_chem_text_answer(q, tid, text):
    r = solve(q)
    assert r is not None and r.type_id == tid
    assert text in r.answer_en, r.answer_en


def test_lens_says_image_nature():
    r = solve("An object is 30 cm from a convex lens of focal length 20 cm. Find the image distance.")
    assert any("real and inverted" in s.en for s in r.steps)


def test_negative_force_is_explained():
    r = solve("A 0.2 kg ball moving at 20 m/s is stopped by a player in 0.1 s. Find the force.")
    assert any("against the motion" in s.en for s in r.steps)

@pytest.mark.parametrize("question, expected", [
    ("A car starts from rest and reaches 60 km h^-1 in 1 minute. Find its acceleration.", 5/18),
    ("A car starts from rest and reaches 20 m/sec in 5 seconds. Find its acceleration.", 4),
    ("A car starts from rest and reaches 20 meters per second in 5 seconds. Find its acceleration.", 4),
    ("A car moving at 60 km/h travels for 30 minutes. How far does it travel?", 30000),
    ("একটি গাড়ি স্থির অবস্থা থেকে ১ মিনিটে ৬০ কি.মি./ঘণ্টা বেগ অর্জন করে। এর ত্বরণ কত?", 5/18),
    ("A car starts from rest and reaches 60 km/h in half a minute. Find the acceleration.", 5/9),
    ("A car starts from rest and reaches 60 km/h in 1 min 30 s. Find its acceleration.", 5/27),
    ("A car travelling at 10 m/s accelerates at 2 m/s² for 5 s. Find the distance.", 75),
    ("A car starts from rest and covers 100 m in 10 s. Find its acceleration.", 2),
    ("A car moving at 72 km/h stops in 10 seconds. Find its acceleration.", -2),
])
def test_motion_wording(question, expected):
    assert float(solve(question).value) == pytest.approx(expected, rel=1e-5)


def test_motion_two_requested_quantities():
    result = solve("A car starts from rest and reaches 72 km/h in 10 s. Find its acceleration and distance travelled.")
    assert "a = 2 m/s²" in result.answer_en
    assert "s = 100 m" in result.answer_en


@pytest.mark.parametrize("unit, acceleration", [
    ("km/min", 1000/60), ("km/s", 1000), ("m/min", 1/60), ("cm/sec", 0.01),
    ("km per minute", 1000/60), ("m.s⁻¹", 1), ("km.h⁻¹", 5/18),
])
def test_compound_units_are_not_distances(unit, acceleration):
    result = solve(f"A car starts from rest and reaches 60 {unit} in 1 minute. Find its acceleration.")
    assert float(result.value) == pytest.approx(acceleration)


def test_unknown_rate_not_read_as_distance():
    from app.solvers.science import quantities
    assert not quantities("60 km/fortnight")
