"""Curated figure bank: every entry solves to its verified answer, matching
is strict, and a generic figure question never matches the wrong figure."""
import pytest

from app import figure_bank
from app.solvers import solve


@pytest.mark.parametrize("entry", figure_bank.FIGURES, ids=lambda e: e["id"])
def test_every_bank_figure_solves(entry):
    for lang in ("bn", "en"):
        result = solve(entry[f"solvable_{lang}"])
        assert result is not None, entry["id"]
        assert entry["expected"] in result.answer_en, (entry["id"], lang, result.answer_en)


def test_matching_is_strict():
    assert figure_bank.match("পাশের চিত্রে ∠ECD = কত ডিগ্রি?") is None
    assert figure_bank.match("গাঢ় চিহ্নিত অংশের ক্ষেত্রফল নির্ণয় করো") is None
    assert figure_bank.match("চক্রীয় চতুর্ভুজের বিপরীত কোণ কত?")["id"] == "fig-cyclic-110"
    assert figure_bank.match("বাইরের বৃত্ত ও ভিতরের বৃত্তের মাঝের ছায়া")["id"] == "fig-annulus-10-6"


def test_pick_by_chapter():
    assert figure_bank.pick("chapter 16 figure bank")["chapter"] == 16
