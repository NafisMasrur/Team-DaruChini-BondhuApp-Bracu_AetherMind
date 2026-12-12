"""Each NCTB problem type, in Bangla, Banglish and English wording. Answers checked by hand."""
import pytest

from app import solvers

CASES = [
    ("3x - 5 = 2x + 7", "equation_one_var", "x = 12"),
    ("x^2 - 5x + 6 = 0", "equation_one_var", "x = 2, x = 3"),
    ("সমাধান কর: 2x^2 + 3x - 2 = 0", "equation_one_var", "x = -2, x = 1/2 ≈ 0.50"),
    ("1/(x-1) + 1/(x+1) = 1", "equation_one_var", "x = 1 - √2 ≈ -0.41, x = 1 + √2 ≈ 2.41"),
    ("x + y = 10, x - y = 2", "simultaneous", "x = 6, y = 4"),
    ("2x + 3y = 13 এবং 3x - y = 3 সমাধান কর", "simultaneous", "x = 2, y = 3"),
    ("Factorise: x^2 + 5x + 6", "factorise", "(x + 2)(x + 3)"),
    ("উৎপাদকে বিশ্লেষণ কর: a^3 - 8", "factorise", "(a - 2)(a² + 2a + 4)"),
    ("factorise x^3 - 6x^2 + 11x - 6", "factorise", "(x - 3)(x - 2)(x - 1)"),
    ("a + b = 5, ab = 6 hole a^2 + b^2 er man koto?", "conditional_value", "13"),
    ("x + 1/x = 3 হলে x^3 + 1/x^3 এর মান নির্ণয় কর", "conditional_value", "18"),
    ("a - b = 3, ab = 10 hole a^3 - b^3 koto?", "conditional_value", "117"),
    ("log_2 32", "logarithm", "5"),
    ("log_sqrt3 81 এর মান কত?", "logarithm", "8"),
    ("log_x 81 = 4 হলে x = ?", "logarithm", "x = 3"),
    ("Simplify: (2^5 * 2^3) / 2^6", "simplify", "4"),
    ("সরল কর: 8^(2/3)", "simplify", "4"),
    ("0.2(3) recurring to fraction", "recurring_decimal", "7/30"),
    ("৫.১২̇৩̇ কে ভগ্নাংশে প্রকাশ কর", "recurring_decimal", "2536/495"),
    ("U = {1,2,3,4,5,6}, A = {1,2,3}, B = {2,4,6}; find A∪B, A∩B, A'", "sets", "A∪B = {1, 2, 3, 4, 6}; A∩B = {2}; A' = {4, 5, 6}"),
    ("Divide 600 taka in the ratio 2:3:5", "ratio", "120 : 180 : 300"),
    ("a:b = 2:3, b:c = 4:5, find a:b:c", "ratio", "8 : 12 : 15"),
    ("2 + 5 + 8 + ... এর প্রথম ২০টি পদের সমষ্টি কত?", "series", "610"),
    ("3, 6, 12, ... এর 8th term কত?", "series", "384"),
    ("sin^2 30 + cos^2 60 er man koto?", "trig_value", "1/2 ≈ 0.50"),
    ("Find tan45 + 2 sin30 cos60", "trig_value", "3/2 ≈ 1.50"),
    ("sinA = 3/5 hole cosA o tanA koto?", "trig_ratios_from_one", "cosA = 4/5, tanA = 3/4, cotA = 4/3, secA = 5/4, cosecA = 5/3"),
    ("2sinθ = 1 হলে θ = ?", "trig_equation", "θ = 30°"),
    ("Solve 2cos^2θ = 1 + sinθ", "trig_equation", "θ = 30°"),
    ("chaya 30 m, kon 60 degree, uchchota koto?", "height_distance", "51.96 m"),
    ("From a point the angle of elevation of a tower is 30°. After walking 20 m towards it, the angle is 60°. Find the height.",
     "height_distance", "10√3 ≈ 17.32 m"),
    ("সমকোণী ত্রিভুজের দুই বাহু ৬ ও ৮ সেমি, অতিভুজ কত?", "pythagoras", "10"),
    ("A right triangle has hypotenuse 13 and one side 5. Find the other side.", "pythagoras", "12"),
    ("Find the sum of interior angles of an 8-sided polygon", "polygon_angles", "sum 1080°, each interior 135°, each exterior 45°"),
    ("প্রতিটি বহিঃকোণ ৪০° হলে বহুভুজের বাহু কয়টি?", "polygon_angles", "9 sides"),
    ("একটি বেলনের ব্যাসার্ধ ৭ সেমি ও উচ্চতা ১০ সেমি হলে আয়তন কত?", "mensuration", "700π ≈ 2199.11 (unit³)"),
    ("Find the area of a triangle with sides 13, 14 and 15 cm", "mensuration", "84"),
    ("A cone has radius 3 cm and height 4 cm. Find its total surface area.", "mensuration", "24π ≈ 75.40 (unit²)"),
    ("Find the mean, median and mode of 5, 8, 3, 8, 10, 7", "statistics", "mean 6.83, median 7.5, mode 8"),
    ("শ্রেণি 31-40, 41-50, 51-60, 61-70 গণসংখ্যা 4, 10, 6, 2 হলে গড় ও মধ্যক নির্ণয় কর", "statistics", "mean 48.23, median 48"),  # book rule: L = lower limit 41 (NCTB ch 17, ex 12)
]


@pytest.mark.parametrize("text,type_id,answer", CASES)
def test_textbook_types(text, type_id, answer):
    r = solvers.solve(text)
    assert r is not None, text
    assert r.type_id == type_id
    assert r.answer_en == answer
    assert r.steps and r.hint_bn and r.hint_en
    assert all(s.bn and s.en for s in r.steps)


# New numbers and new wording the book never used: the recognizer still finds the type.
UNSEEN = [
    ("7x + 4 = 3x + 24", 5.0),
    ("A ladder 13 m long reaches a window; it makes 60 degrees with the ground. How high is the window?", 11.258),
    ("একটি মিনারের ছায়া ৪০ মিটার, সূর্যের উন্নতি কোণ ৩০°, মিনারের উচ্চতা কত?", 23.094),
    ("tanθ = 5/12 hole sinθ koto?", None),
    ("4, 9, 14, ... er 25 tomo pod koto? 25th term", 124.0),
    ("Divide 1500 taka among three friends in the ratio 1:2:3", None),
    ("Find the volume of a cylinder with radius 3.5 cm and height 12 cm", 461.81),
]


@pytest.mark.parametrize("text,value", UNSEEN)
def test_unseen_problems(text, value):
    r = solvers.solve(text)
    assert r is not None, text
    if value is not None:
        v = r.value[0] if isinstance(r.value, list) else r.value
        assert abs(float(v) - value) < 0.01, (text, r.answer_en)


def test_non_math_is_not_forced():
    for text in ["what is photosynthesis", "আমি অংকে দুর্বল কী করব?", "Who won in 1971?"]:
        assert solvers.solve(text) is None
