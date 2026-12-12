"""The topic-wise practice bank (../practice-bank.js) must be built from current data and every MCQ must be sound."""
import json
from pathlib import Path

from tools import build_practice_bank as bpb


def _shipped():
    js = (Path(__file__).resolve().parents[2] / "practice-bank.js").read_text(encoding="utf-8")
    return json.loads(js[js.index("=") + 1:].strip().rstrip(";"))


def test_every_mcq_has_four_distinct_options_and_one_answer():
    bank, report = bpb.build()
    assert not report["invalid"], report["invalid"]
    for q in bank["questions"]:
        assert bpb.validate(q) == [], q["id"]


def test_validator_catches_the_classic_mistakes():
    base = {"stem": {"bn": "একটি প্রশ্ন, কত হবে?", "en": "Some question, how much?"}, "correct": "Right angle"}
    assert bpb.validate({**base, "opts": ["Acute angle", "Right angle", "Obtuse angle", "Right angle"]})  # duplicate
    assert bpb.validate({**base, "opts": ["Acute", "Obtuse", "Straight", "Reflex"]})  # answer missing
    assert bpb.validate({**base, "correct": "5 m", "opts": ["5 m", "৫ m", "6 m", "7 m"]})  # same after digits
    assert bpb.validate({**base, "correct": "{x} m", "opts": ["{x} m", "1 m", "2 m", "3 m"]})  # template leftover


def test_counts_are_real_and_the_shipped_file_is_current():
    bank, _ = bpb.build()
    shipped = _shipped()
    assert shipped == json.loads(json.dumps(bank, ensure_ascii=False)), "run: python -m tools.build_practice_bank"
    per = {}
    for q in bank["questions"]:
        per[q["chapter"]] = per.get(q["chapter"], 0) + 1
    for s in bank["subjects"]:
        for c in s["chapters"]:
            assert c["count"] == per.get(c["key"], 0)
