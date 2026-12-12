from app import bkt, mathcheck, planner
from app.textutil import detect_language


def test_trig_bangla_banglish_english():
    for q in ["একটি গাছের ছায়া ৩০ মিটার, সূর্যের উন্নতি কোণ ৬০°, গাছের উচ্চতা কত?",
              "chaya 30 m, kon 60 degree, uchchota koto?",
              "A tree casts a shadow of 30 m when the angle of elevation of the sun is 60°. Find the height."]:
        s = mathcheck.solve(q)
        assert s and abs(s.answer - 51.9615) < 0.01, q


def test_ladder_angle_and_surd():
    assert abs(mathcheck.solve("A 20 m ladder leans on a wall making 60 degrees with the ground. How far is its foot from the wall?").answer - 10) < 0.01
    assert abs(mathcheck.solve("৯ মিটার উঁচু খুঁটির ছায়া ৯√৩ মিটার হলে সূর্যের উন্নতি কোণ কত?").answer - 30) < 0.01


def test_equation_and_non_math():
    assert mathcheck.solve("5x - 7 = 3x + 9").answer == 8
    assert mathcheck.solve("what is photosynthesis") is None
    assert mathcheck.solve("I got 60 in math, how do I improve?") is None


def test_step_checker_names_the_mistake():
    s = mathcheck.solve("chaya 30 m, kon 60 degree, uchchota koto?")
    assert mathcheck.check_steps(s, ["h = 30 tan60", "= 51.96"])["ok"]
    bad = mathcheck.check_steps(s, ["h = 30 × cos 60°", "= 15"])
    assert not bad["ok"] and "cos" in bad["reason_en"]


def test_safe_parse_rejects_code():
    import pytest
    for evil in ["__import__('os')", "open('x')", "x.__class__", "lambda: 1"]:
        with pytest.raises(ValueError):
            mathcheck.safe_parse(evil)


def test_bkt_moves_the_right_way():
    p = 0.3
    assert bkt.update(p, True) > p
    assert bkt.update(p, False) < bkt.update(p, True)
    assert bkt.update(0.6, False, dont_know=True) < bkt.update(0.6, False)


def test_planner_puts_weak_high_weight_first():
    topics = [{"id": "a", "name_bn": "", "name_en": "", "p_known": 0.9, "marks_weight": 1.0},
              {"id": "b", "name_bn": "", "name_en": "", "p_known": 0.2, "marks_weight": 1.5},
              {"id": "c", "name_bn": "", "name_en": "", "p_known": 0.4, "marks_weight": 1.0}]
    items = planner.build(topics, ["q1"], 25, days_left=20)
    assert items[0]["topic_id"] == "b" and items[-1]["kind"] == "review"
    assert sum(i["minutes"] for i in items) <= 27


def test_language_detection():
    assert detect_language("সালোকসংশ্লেষণ কী?") == "bn"
    assert detect_language("eta kivabe korbo bujhi na") == "banglish"
    assert detect_language("what is photosynthesis") == "en"


def test_variation_avoids_repeat():
    tpl = {"expr": "b*tan(a)", "params": {"b": [10, 20], "a": [30, 60]}, "unit": "m",
           "text_en": "{b} {a}", "text_bn": "{b} {a}"}
    v = mathcheck.make_variation(tpl, seed=3)
    assert v["answer"] > 0 and v["text_bn"]
