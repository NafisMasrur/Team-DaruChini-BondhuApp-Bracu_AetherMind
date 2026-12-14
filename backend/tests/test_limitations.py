"""Question types that used to be listed as 'not covered' in TYPES.md and SCIENCE_TYPES.md.
Every question here was written fresh for this test (not copied from a book) and every answer was checked by hand."""
import pytest

from app.solvers import solve

NUMERIC = [
    # Physics ch 2: velocity-time graph from its points (area = distance)
    ("A velocity-time graph passes through (0, 0), (4, 20), (10, 20) and (14, 0). Find the acceleration in each part and the total distance.", "phy_vt_graph", 200),
    ("For a v-t graph: t = 0, 5, 10 and v = 10, 20, 20 (m/s). Find the total distance.", "phy_vt_graph", 175),
    # Physics ch 5: hydraulic press
    ("In a hydraulic press the small piston has an area of 10 cm² and the large piston 500 cm². A force of 100 N is applied on the small piston. Find the force on the large piston.", "phy_hydraulic", 5000),
    ("The radii of the small and large pistons of a hydraulic lift are 2 cm and 20 cm. What force must be applied on the small piston to lift a car of mass 1000 kg?", "phy_hydraulic", 98),
    ("হাইড্রোলিক প্রেসের ছোট পিস্টনের ক্ষেত্রফল ০.০১ বর্গমিটার এবং বড় পিস্টনের ক্ষেত্রফল ০.৫ বর্গমিটার। ছোট পিস্টনে ২০ নিউটন বল প্রয়োগ করলে বড় পিস্টনে কত বল পাওয়া যাবে?", "phy_hydraulic", 1000),
    # Physics ch 6: mixing (heat lost = heat gained)
    ("200 g of water at 80 °C is mixed with 300 g of water at 20 °C. Find the final temperature.", "phy_mixing", 44),
    ("৮০ °C তাপমাত্রার ২ কেজি পানির সাথে ২০ °C তাপমাত্রার ৩ কেজি পানি মেশানো হলো। মিশ্রণের তাপমাত্রা কত?", "phy_mixing", 44),
    ("A 0.5 kg piece of copper at 100 °C is dropped into 1 kg of water at 20 °C. The final temperature is 23.6 °C. Find the specific heat of copper.", "phy_mixing", 395.8),
    # Physics ch 6: area and volume expansion
    ("The linear expansion coefficient of copper is 1.7 × 10^-5 /°C. Find its volume expansion coefficient.", "phy_expansion_av", 5.1e-5),
    ("A metal plate of area 2 m² is heated from 20 °C to 120 °C. α = 1.2 × 10^-5 /°C. Find the new area.", "phy_expansion_av", 2.0048),
    # Physics ch 9: critical angle (the acute angle, not 180° minus it)
    ("The refractive index of water is 1.33. Find the critical angle.", "phy_refraction", 48.75),
    ("The critical angle of glass is 42°. Find the refractive index of glass.", "phy_refraction", 1.494),
    # Physics ch 11: series and parallel together
    ("Two resistors of 6 Ω and 3 Ω are connected in parallel and the combination is connected in series with a 4 Ω resistor. Find the equivalent resistance.", "phy_network_mixed", 6),
    ("A 4 Ω resistor is connected in series with a parallel combination of 6 Ω and 12 Ω. Find the equivalent resistance. The supply is 12 V.", "phy_network_mixed", 8),
    ("৬ ওহম ও ৩ ওহম রোধ দুটি সমান্তরালে যুক্ত করে তার সাথে ৪ ওহম রোধ শ্রেণিতে যুক্ত করা হলো। তুল্যরোধ কত?", "phy_network_mixed", 6),
    ("Resistors of 2 Ω and 4 Ω are joined in series, and this is connected in parallel with a 3 Ω resistor. Find the equivalent resistance.", "phy_network_mixed", 2),
    # Physics ch 13: half-life
    ("The half-life of a radioactive substance is 5 days. How much of 80 g remains after 15 days?", "phy_half_life", 0.01),
    ("100 g of a radioactive element becomes 25 g in 12 years. Find its half-life.", "phy_half_life", 6),
    ("The half-life of radium is 1600 years. In how many years will 1 g of radium become 0.25 g?", "phy_half_life", 3200),
    ("What fraction of a radioactive sample remains after 20 days if its half-life is 5 days?", "phy_half_life", 0.0625),
    # Chemistry ch 8: electrolysis
    ("A current of 2 A is passed through CuSO4 solution for 30 minutes. Find the mass of copper deposited.", "chem_electrolysis", 1.1845),
    ("How long must a current of 5 A flow to deposit 10.8 g of silver?", "chem_electrolysis", 1930),
    # Math ch 5: word problems without the AI
    ("A boat goes 24 km downstream in 2 hours and 16 km upstream in 2 hours. Find the speed of the boat in still water and the speed of the stream.", "word_boat", 10),
    ("স্থির পানিতে একটি নৌকার বেগ ঘণ্টায় ১০ কিমি এবং স্রোতের বেগ ঘণ্টায় ২ কিমি। নৌকাটি স্রোতের অনুকূলে ২৪ কিমি গিয়ে আবার ফিরে আসতে কত সময় লাগবে?", "word_boat", 5),
    ("A can do a piece of work in 10 days and B can do it in 15 days. In how many days can they do it together?", "word_work", 6),
    ("A and B together can do a work in 12 days. A alone can do it in 20 days. In how many days can B alone do it?", "word_work", 30),
    ("একটি নল চৌবাচ্চা ৬ ঘণ্টায় পূর্ণ করে, অন্য একটি নল ৯ ঘণ্টায় খালি করে। দুটি নল একসাথে খুলে দিলে কত ঘণ্টায় চৌবাচ্চা পূর্ণ হবে?", "word_work", 18),
    ("10 men can do a work in 12 days. In how many days can 15 men do it?", "word_work", 8),
    ("Find the simple interest on Tk 5000 at 8% per annum for 3 years.", "word_interest", 1200),
    ("At what rate of simple interest will Tk 2000 give an interest of Tk 480 in 3 years?", "word_interest", 8),
    ("শতকরা বার্ষিক ৫ টাকা হারে কত টাকার ৪ বছরের মুনাফা ৬০০ টাকা হবে?", "word_interest", 3000),
    ("১০০০০ টাকার ১০% হারে ২ বছরের চক্রবৃদ্ধি মুনাফা কত?", "word_interest", 2100),
    # trains
    ("A train 150 m long is running at 54 km/h. How long will it take to cross a platform 300 m long?", "word_train", 30),
    ("৭২ কিমি/ঘণ্টা বেগে চলমান ২০০ মিটার লম্বা একটি ট্রেন একটি খুঁটি কত সেকেন্ডে অতিক্রম করবে?", "word_train", 10),
    ("A train running at 72 km/h crosses a pole in 9 seconds. Find the length of the train.", "word_train", 180),
    ("A train 200 m long crosses a bridge in 30 seconds at a speed of 36 km/h. Find the length of the bridge.", "word_train", 100),
    ("A train 120 m long passes a pole in 6 seconds. Find the speed of the train.", "word_train", 72),
    ("Two trains 100 m and 150 m long are moving in opposite directions at 40 km/h and 50 km/h. In how much time will they cross each other?", "word_train", 10),
    ("Two trains 100 m and 150 m long are moving in the same direction at 60 km/h and 42 km/h. In how much time will the faster train cross the other?", "word_train", 50),
    # meeting and overtaking
    ("Two towns are 120 km apart. Two cyclists start from them at the same time towards each other at 15 km/h and 25 km/h. When do they meet?", "word_meeting", 3),
    ("A man walks at 5 km/h. Two hours later another man starts from the same place at 9 km/h. When will he catch up?", "word_meeting", 2.5),
    ("দুটি স্থানের দূরত্ব ১০০ কিমি। দুইজন একই সময়ে পরস্পরের দিকে ঘণ্টায় ২০ কিমি ও ৩০ কিমি বেগে রওনা দিলে কত ঘণ্টা পরে মিলিত হবে?", "word_meeting", 2),
    # profit, loss and discount
    ("A watch is bought for Tk 800 and sold for Tk 920. Find the profit percentage.", "word_profit", 15),
    ("একটি পণ্য ১০% ক্ষতিতে বিক্রয় করা হলো। আরও ৯০ টাকা বেশিতে বিক্রয় করলে ৫% লাভ হতো। পণ্যটির ক্রয়মূল্য কত?", "word_profit", 600),
    ("A shirt costing Tk 500 is sold at a profit of 20%. Find the selling price.", "word_profit", 600),
    ("By selling a book for Tk 450 a shopkeeper loses 10%. Find the cost price.", "word_profit", 500),
    ("The marked price of a fan is Tk 2000. A discount of 15% is given. Find the selling price.", "word_profit", 1700),
    ("একজন দোকানদার ক্রয়মূল্যের চেয়ে ২০% বেশি দাম লিখে ১০% ছাড়ে বিক্রি করলে তার শতকরা কত লাভ হয়?", "word_profit", 8),
    ("৫০০ টাকায় একটি জিনিস কিনে ৪৫০ টাকায় বিক্রি করলে শতকরা কত ক্ষতি হয়?", "word_profit", -10),
]

TEXT = [
    ("Find the dimension of force.", "phy_dimension", "[MLT⁻²]"),
    ("চাপের মাত্রা কী?", "phy_dimension", "[ML⁻¹T⁻²]"),
    ("Write the dimensions of work and power.", "phy_dimension", "power: [ML²T⁻³]"),
    ("Check whether s = ut + ½at² is dimensionally correct.", "phy_dimension", "is dimensionally correct"),
    ("Check whether v = u + at^2 is dimensionally correct.", "phy_dimension", "is not dimensionally correct"),
    ("Convert 45 to binary.", "phy_number_system", "(101101)_2"),
    ("(101101)2 কে দশমিকে রূপান্তর কর।", "phy_number_system", "(45)_10"),
    ("Convert (2F)16 to decimal.", "phy_number_system", "(47)_10"),
    ("Convert 0.625 to binary.", "phy_number_system", "(0.101)_2"),
    ("Add the binary numbers 1011 and 1101.", "phy_number_system", "(11000)₂"),
    ("Draw the truth table of a NAND gate.", "phy_logic_gate", "outputs 1110"),
    ("Draw the truth table of an XOR gate.", "phy_logic_gate", "outputs 0110"),
    ("Y = A.B + C', A = 1, B = 0, C = 0. Find the output of the logic circuit.", "phy_logic_gate", "Y = 1"),
    ("Write the half-reactions for Zn + Cu2+ → Zn2+ + Cu", "chem_redox", "Zn → Zn²⁺ + 2e⁻"),
    ("Write the oxidation and reduction half-reactions: Zn + CuSO4 → ZnSO4 + Cu", "chem_redox", "Oxidation (zinc 0 → +2"),
    ("2Na + Cl2 → 2NaCl বিক্রিয়ায় জারক ও বিজারক কোনটি?", "chem_redox", "Cl2 + 2e⁻ → 2Cl⁻"),
    ("Identify the oxidising and reducing agents: CuO + H2 → Cu + H2O", "chem_redox", "H2 → 2H⁺ + 2e⁻"),
    ("Draw the dot and cross diagram of H2O.", "chem_dot_cross", "2 lone pair(s) on O"),
    ("Show the formation of covalent bond in N2 with a dot and cross diagram.", "chem_dot_cross", "N≡N"),
    ("NaCl এ আয়নিক বন্ধন কীভাবে গঠিত হয় ডট-ক্রস চিত্রে দেখাও।", "chem_dot_cross", "Na loses 1"),
    ("Draw the dot and cross diagram of CaCl2.", "chem_dot_cross", "Ca loses 2"),
    ("In what ratio must rice at Tk 60 per kg be mixed with rice at Tk 45 per kg so that the mixture costs Tk 50 per kg?", "word_mixture", "1 : 2"),
]


@pytest.mark.parametrize("q,tid,val", NUMERIC)
def test_numeric(q, tid, val):
    r = solve(q)
    assert r is not None, q
    assert r.type_id == tid, (q, r.type_id, r.answer_en)
    got = r.value[0] if isinstance(r.value, (list, tuple)) else r.value
    assert float(got) == pytest.approx(val, rel=2e-3), (q, r.value, r.answer_en)
    assert r.steps and r.answer_bn


@pytest.mark.parametrize("q,tid,text", TEXT)
def test_text(q, tid, text):
    r = solve(q)
    assert r is not None, q
    assert r.type_id == tid, (q, r.type_id, r.answer_en)
    assert text in r.answer_en, r.answer_en
    assert r.steps and r.answer_bn


def test_drawings_come_with_a_figure():
    for q in ("Draw the dot and cross diagram of CO2.", "Draw the dot and cross diagram of MgO.",
              "A velocity-time graph passes through (0, 0), (4, 20), (10, 20) and (14, 0). Find the total distance."):
        r = solve(q)
        assert r.extra["figure"]["svg"].startswith("<svg"), q


def test_redox_names_the_agents():
    r = solve("Write the half-reactions for Zn + Cu2+ → Zn2+ + Cu")
    assert r.extra["oxidising_agent"] == ["Cu²⁺"] and r.extra["reducing_agent"] == ["Zn"]


@pytest.mark.parametrize("q,tid", [
    ("If each side of a regular hexagon is 8 cm, find its area.", "mensuration_more"),     # 'hex' inside 'hexagon' is not a number base
    ("৫০০ গ্রাম পানির তাপমাত্রা ২০ °C থেকে ৮০ °C করতে কত তাপ লাগবে?", "phy_heat"),          # 'মাত্রা' inside 'তাপমাত্রা' is not 'dimension'
    ("A force of 20 N pushes a box 15 m. How much work is done?", "phy_work"),             # physics work is not a 'work and time' problem
    ("Two resistors of 4 Ω and 6 Ω are connected in series. Find the equivalent resistance.", "phy_network"),
    ("A thing is bought and sold at 28% loss. Find the ratio of buying and selling price.", "profit_loss_ratio"),
])
def test_new_types_do_not_take_other_questions(q, tid):
    r = solve(q)
    assert r is not None and r.type_id == tid, (q, r and r.type_id)


@pytest.mark.parametrize("text,kind", [
    ("Draw the dot and cross diagram of H2O.", "chemistry"),
    ("Find the half-life: 100 g of a radioactive element becomes 25 g in 12 years.", "physics"),
    ("A boat goes 24 km downstream in 2 hours and 16 km upstream in 2 hours. Find the speed of the boat in still water and the speed of the stream.", "math"),
])
def test_ask_endpoint_returns_new_types(client, auth, text, kind):
    r = client.post("/ask", headers=auth, json={"text": text})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["kind"] in ("math", "numerical") and body["subject"] == kind, body
    assert body["answer"] and body["steps"]
