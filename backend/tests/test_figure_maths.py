"""Figure maths: solved only when the picture's values are stated in words.

When the values live only in the picture, the ask router must offer the
figure-data confirm flow with the right fields for that figure type, and
must not silently assume a type (square-minus-circle, central angle, ...).
"""
import pytest

from app.routers.ask import _figure_check
from app.solvers import solve

CASES = [
    # Circle theorems
    ('চিত্রে ∠AOB = 80° হলে ∠ACB = কত?', '40°'),
    ('চিত্রে ABCD চক্রীয় চতুর্ভুজ, ∠A = 110° হলে ∠C = কত?', '70°'),
    ('চিত্রে O কেন্দ্র, PT স্পর্শক, ∠OPT = কত?', '90°'),
    # Parallel lines / straight line (relation must be named, never guessed)
    ('চিত্রে AB ∥ CD, অনুরূপ কোণ ∠EGB = 120° হলে ∠GHD = কত?', '120°'),
    ('চিত্রে AB ∥ CD, সহ-অন্তঃ কোণ = 120° হলে অপর কোণটি কত?', '60°'),
    ('পাশের চিত্রে সরলরেখার উপর কোণগুলো 70°, x°, 60° হলে x এর মান কত?', 'x = 50°'),
    # Shaded area variants
    ('গাঢ় চিহ্নিত অংশের ক্ষেত্রফল নির্ণয় করো। বাইরের বৃত্তের ব্যাসার্ধ 10 সে.মি., ভিতরের বৃত্তের ব্যাসার্ধ 6 সে.মি.', '64π'),
    ('চিত্রে আয়তক্ষেত্রের দৈর্ঘ্য 20 সে.মি., প্রস্থ 14 সে.মি. এবং ভিতরে অর্ধবৃত্তের ব্যাসার্ধ 7 সে.মি. হলে ছায়াকৃত অংশের ক্ষেত্রফল কত?', '203.03'),
    ('বর্গক্ষেত্রের বাহু 14 সে.মি. ও বৃত্তের ব্যাসার্ধ 7 সে.মি. হলে ছায়াকৃত অংশের ক্ষেত্রফল কত?', '42.06'),
    # Trapezium from a figure
    ('চিত্রে ট্রাপিজিয়ামের সমান্তরাল বাহু 10 সে.মি. ও 16 সে.মি., উচ্চতা 8 সে.মি. হলে ক্ষেত্রফল কত?', '104'),
]


@pytest.mark.parametrize('question,expected', CASES)
def test_figure_maths_with_values_in_words(question, expected):
    result = solve(question)
    assert result is not None, question
    assert expected in result.answer_en, (question, result.answer_en)


def test_figure_without_values_is_not_guessed():
    assert solve('পাশের চিত্রে ∠ECD = কত ডিগ্রি?') is None
    # Parallel lines with no named relation: equal or supplementary is unknowable.
    assert solve('চিত্রে AB ∥ CD এবং ∠EGB = 120° হলে ∠GHD = কত?') is None


def test_figure_check_routing():
    # Unknown angle figure: keep the student's question, ask for the values.
    fig = _figure_check('পাশের চিত্রে ∠ECD = কত ডিগ্রি?', 'bn')
    assert fig['kind'] == 'figure_check'
    assert '∠ECD' in fig['figure_template']
    assert 'AOB' not in fig['figure_template']
    # Unknown shaded shape: do not assume square minus circle.
    fig = _figure_check('গাঢ় চিহ্নিত অংশের ক্ষেত্রফল নির্ণয় করো', 'bn')
    assert [f['key'] for f in fig['figure_fields']] == ['given']
    # Named types get their own fields.
    fig = _figure_check('চিত্রে ABCD চক্রীয় চতুর্ভুজের ∠C = কত?', 'bn')
    assert 'চক্রীয়' in fig['figure_template']
    fig = _figure_check('চিত্রে AB ∥ CD হলে ∠GHD = কত?', 'bn')
    assert [f['key'] for f in fig['figure_fields']] == ['relation', 'angle']
    fig = _figure_check('চিত্রে বর্গক্ষেত্রের ভিতরে বৃত্ত, ছায়াকৃত অংশের ক্ষেত্রফল কত?', 'bn')
    assert [f['key'] for f in fig['figure_fields']] == ['side', 'radius']
