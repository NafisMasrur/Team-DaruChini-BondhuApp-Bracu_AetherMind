"""End-to-end regression checks. Expected values come from the problem, not solver output."""
import math

import pytest

from app import solvers


def ask(client, auth, question, language="en"):
    r = client.post("/ask", headers=auth, json={"text": question, "language": language})
    assert r.status_code == 200, r.text
    return r.json()


@pytest.mark.parametrize("q,expected", [
    ("A train speeds up from 8 m/s to 38 m/s in 6 s. Find its average acceleration.", 5),
    ("A train changes speed from 36 km/h to 72 km/h in 5 seconds. Find the acceleration.", 2),
    ("A train slows from 26 m/s to 6 m/s in 5 s. Calculate its average acceleration.", -4),
    ("একটি ট্রেনের বেগ ৫ সেকেন্ডে ১০ মি/সে থেকে ৩০ মি/সে হল। ত্বরণ কত?", 4),
    ("একটি বাসের বেগ ৬ সেকেন্ডে ৩৬ কিমি/ঘণ্টা থেকে ৭২ কিমি/ঘণ্টা হয়। গড় ত্বরণ কত?", 10/6),
    ("A train starts from rest and reaches 48 m/s in 8 s. What is its acceleration?", 6),
    ("A car accelerates from 3 to 9 m/s in 3 s. Find its acceleration.", 2),
    ("A car accelerates from 36 to 72 km/h in 5 s. Find its acceleration.", 2),
    ("একটি গাড়ির বেগ ৩ থেকে ৯ মি/সে হয় ৩ সেকেন্ডে। ত্বরণ কত?", 2),
])
def test_motion_is_not_a_train_crossing(q, expected):
    solution = solvers.solve_rules(q)
    assert solution and solution.type_id == "phy_motion"
    assert float(solution.value) == pytest.approx(expected)
    assert solution.answer_en.endswith("m/s²")


@pytest.mark.parametrize("q,expected", [
    ("I connect a 9 ohm and an 18 ohm resistor side by side in parallel. What resistance do I get?", "6"),
    ("I wired 5 and 10 ohms in parallel. What's the effective resistance?", "10/3"),
    ("Two resistors of 15 Ω and 30 Ω are in parallel. What is the resistance across the pair?", "10"),
    ("What resistance do I get if I connect 2.5 Ω and 1.5 Ω in series?", "4"),
    ("৩, ৬ ও ২ ওহম রোধ সমান্তরালে যুক্ত করলে তুল্য রোধ কত?", "1"),
    ("১২ ওহম আর ৪ ওহম সমান্তরাল সংযোগে মোট রোধ কত হবে?", "3"),
    ("2 kΩ and 500 Ω in series. Find total resistance.", "2500"),
    ("Two resistors of 3Ω and 6Ω in series. How much resistance is there?", "9"),
])
def test_resistance_rephrased(client, auth, q, expected):
    got = ask(client, auth, q)
    assert got.get("problem_type") == "phy_network", got
    assert got["answer"] == f"R = {expected} Ω"
    assert got["steps"]


CYLINDER = ("If the height of a right circular cylinder is {h} cm and radius of the base is {r} cm, "
            "determine its volume and the area of the whole surface.")


@pytest.mark.parametrize("h,r", [(10, 7), (11, 4), (16, 9), (5, 12)])
def test_p347_and_changed_values(client, auth, h, r):
    got = ask(client, auth, CYLINDER.format(h=h, r=r))
    assert got.get("problem_type") == "mensuration", got
    assert f"{r*r*h}π" in got["answer"] and "cm³" in got["answer"]
    assert f"{2*r*(r+h)}π" in got["answer"] and "cm²" in got["answer"]
    assert len(got["steps"]) >= 5


@pytest.mark.parametrize("q,values", [
    ("A cylinder has radius 7 cm and height 0.1 m. Find its total surface area and volume.", ("238π", "490π", "cm³", "cm²")),
    ("A cylinder has diameter 14 cm and height 10 cm. Find its curved surface area and volume.", ("140π", "490π")),
    ("A cylinder has height and radius 10 and 7 cm respectively. Find its volume and total surface area.", ("490π", "238π")),
    ("একটি বেলনের উচ্চতা ১০ সেমি এবং ভূমির ব্যাসার্ধ ৭ সেমি। আয়তন ও সমগ্র তলের ক্ষেত্রফল নির্ণয় করো।", ("490π", "238π")),
    ("A circle has radius 7 cm. Find its area and circumference.", ("49π", "14π")),
    ("A rectangle is 12 m long and 5 m wide. Find its area, perimeter and diagonal.", ("60 m²", "34 m", "13 m")),
    ("A cube has side 5 cm. Find its volume and total surface area.", ("125 cm³", "150 cm²")),
    ("A cone has radius 3 cm and height 4 cm. Find its volume and total surface area.", ("12π", "24π")),
    ("A cylindrical container is 5 cm high and has a radius of 4 cm. Find its volume.", ("80π", "cm³")),
])
def test_multiple_requested_measurements(q, values):
    answer = solvers.solve_rules(q)
    assert answer and all(x in answer.answer_en for x in values), answer


def test_solve_in_bangla(client, auth):
    got = ask(client, auth, "একটি বেলনের ব্যাসার্ধ ৭ সেমি ও উচ্চতা ১০ সেমি। আয়তন ও পৃষ্ঠতলের ক্ষেত্রফল কত?", "bn")
    assert "৪৯০π" in got["answer"] and "২৩৮π" in got["answer"]
    assert "সেমি³" in got["answer"] and "সেমি²" in got["answer"]


@pytest.mark.parametrize("q", [
    "If the height of a right circular cylinder is 13 cm, determine its volume and the area of the whole surface.",
    "A train travels at 8 m/s for 6 s. What is its average acceleration?",
    "I have 9 ohm and 18 ohm resistors. What is the equivalent resistance?",
])
def test_missing_values_dont_become_textbook_answers(client, auth, q):
    got = ask(client, auth, q)
    assert got["kind"] == "fallback" and not got.get("source"), got
    assert not got.get("guesses")


def test_new_circuit_values():
    for a in (3, 5, 8, 27):
        for b in (2, 7, 17):
            for layout, expected in (("series", a+b), ("parallel", a*b/(a+b))):
                q = f"Connect {a} ohms and {b} ohms in {layout}. What resistance do we get?"
                got = solvers.solve_rules(q)
                assert got and math.isclose(float(got.value), expected)
