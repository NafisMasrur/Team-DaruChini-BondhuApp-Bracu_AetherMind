"""Messy real-world typing: bare expressions, x*x for x², Bangla words for operators, missing spaces and commas,
Bangla digits, Banglish frames, and statistics in loose formats. Answers checked by hand (statistics against the
NCTB General Math 9-10 book, chapter 17 worked examples)."""
import pytest

from app import solvers

CASES = [
    # bare expressions: the student just types the expression
    ("x*x +y*y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x^2-5x+6", "expression", "x² - 5x + 6 = (x - 3)(x - 2)"),
    ("(a+b)^3", "expression", "a³ + 3a²b + 3ab² + b³"),
    ("2x+3y-x", "expression", "x + 3y"),
    ("x²+y²", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x**2 - 9", "expression", "x² - 9 = (x - 3)(x + 3)"),
    ("(x+2)(x+3)", "expression", "x² + 5x + 6"),
    ("x^2+2xy+y^2", "expression", "x² + 2xy + y² = (x + y)²"),
    ("4x^2 - 12x + 9", "expression", "4x² - 12x + 9 = (2x - 3)²"),
    ("x2-5x+6", "expression", "x² - 5x + 6 = (x - 3)(x - 2)"),
    ("x3 - 8", "expression", "x³ - 8 = (x - 2)(x² + 2x + 4)"),
    ("x^3+y^3", "expression", "x³ + y³ = (x + y)(x² - xy + y²)"),
    ("x^2 + 4", "expression", "x² + 4 (it can't be factorised over the real numbers)"),
    ("ab+ac", "expression", "ab + ac = a(b + c)"),
    ("a+a+a", "expression", "3a"),
    ("x²-২x+১", "expression", "x² - 2x + 1 = (x - 1)²"),
    ("(x+1)/(x^2-1)", "algebraic_simplify", "1/(x - 1)"),
    # the many ways to write x times x
    ("x*x*x", "expression", "x³"),
    ("x গুণ x + y গুণ y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x ক্রস x", "expression", "x²"),
    ("x star x + y star y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x into x", "expression", "x²"),
    ("x X x + y X y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x×x+y×y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x.x + y.y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("xx + yy", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("X*X + Y*Y", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x স্কয়ার + y স্কয়ার", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("x বর্গ - y বর্গ", "expression", "x² - y² = (x - y)(x + y)"),
    ("x কিউব + y কিউব", "expression", "x³ + y³ = (x + y)(x² - xy + y²)"),
    ("x square + 2x + 1", "expression", "x² + 2x + 1 = (x + 1)²"),
    ("a+b whole square", "expression", "a² + 2ab + b²"),
    ("x plus y whole square", "expression", "x² + 2xy + y²"),
    ("(a-b) whole cube", "expression", "a³ - 3a²b + 3ab² - b³"),
    ("a*a*a - b*b*b", "expression", "a³ - b³ = (a - b)(a² + ab + b²)"),
    ("x*x + y*y er man koto", "expression", "x² + y² (it can't be factorised over the real numbers)"),
    ("factorise koro a2-b2", "factorise", "(a - b)(a + b)"),
    ("plz factorize x*x - 9", "factorise", "(x - 3)(x + 3)"),
    ("simplyfy x*x + x*x", "expression", "2x²"),
    # equations without 'solve', other letters, systems without a comma
    ("2y + 3 = 11", "equation_one_var", "y = 4"),
    ("3a-4=8", "equation_one_var", "a = 4"),
    ("y*y = 25", "equation_one_var", "y = -5, y = 5"),
    ("সমাধান কর 2y = 10", "equation_one_var", "y = 5"),
    ("x ^2 -5x+6 =0", "equation_one_var", "x = 2, x = 3"),
    ("x+y=5 x-y=1", "simultaneous", "x = 3, y = 2"),
    ("2x + y = 8 and x - y = 1", "simultaneous", "x = 3, y = 2"),
    # plain arithmetic and fractions
    ("২+৩×৪", "arithmetic", "14"),
    ("1/2 + 3/4", "arithmetic", "5/4 ≈ 1.25"),
    ("4 x 5", "arithmetic", "20"),
    ("√49 × 2", "arithmetic", "14"),
]


@pytest.mark.parametrize("text,type_id,answer", CASES)
def test_messy_input(text, type_id, answer):
    r = solvers.solve(text)
    assert r is not None, text
    assert (r.type_id, r.answer_en) == (type_id, answer)
    assert r.steps and r.to_dict("bn")["answer"]


def test_x_times_x_explained_and_identity_named():
    r = solvers.solve("x*x +y*y")
    en = " ".join(s.en for s in r.steps)
    assert "x × x = x²" in en and "sum of two squares" in en and "a² + b² = (a + b)² − 2ab" in en
    assert "বাস্তব সংখ্যায়" in " ".join(s.bn for s in r.steps)
    assert "difference of two squares" in " ".join(s.en for s in solvers.solve("a^2-b^2").steps)
    assert "a perfect square" in " ".join(s.en for s in solvers.solve("x^2+2xy+y^2").steps)


@pytest.mark.parametrize("text", ["excellent", "cat", "what is ph", "Who won the 1971 war?", "সালোকসংশ্লেষণ কী?", "x+1 ar"])
def test_words_are_not_math(text):
    assert solvers.solve(text) is None


def test_photo_reading_stays_strict():
    # a half-read photo line must not count as 'solvable' when the photo reader judges its readings
    assert solvers.solve("(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)", strict=True) is None
    assert solvers.solve("x^2 - 5x + 6 = 0", strict=True) is not None


def test_guesses_offer_the_math_inside():
    assert solvers.guesses("amar x*x + y*y ta bujhi na help")[0] == "x*x + y*y"
    assert solvers.guesses("eta ki x^2-5x+6 bolo to")[:2] == ["x^2-5x+6", "factorise x^2-5x+6"]
    assert solvers.guesses("5 8 3 8 10 7 eigula diye ki kori") == ["mean, median and mode of 5, 8, 3, 8, 10, 7"]
    assert solvers.guesses("What is the capital of France?") == []


def test_fallback_has_guess_buttons(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "amar x*x + y*y ta bujhi na help"}).json()
    assert r["kind"] == "fallback" and r["source"] is None
    assert r["guesses"][0] == "x*x + y*y" and r["examples"][0] == "x*x + y*y"
    r = client.post("/ask", headers=auth, json={"text": r["examples"][0]}).json()
    assert r["kind"] == "math" and r["answer"].startswith("x² + y²")


STATS = [
    # NCTB book, chapter 17: example 12 (median, L = lower limit 48), 13-15 (mode), 8 (mean, short-cut method)
    ("সময় 30-35, 36-41, 42-47, 48-53, 54-59, 60-65 গণসংখ্যা 3 10 18 25 8 6 মধ্যক নির্ণয় কর", "median 48.96"),
    ("শ্রেণি 31-40 41-50 51-60 61-70 71-80 81-90 91-100 গণসংখ্যা 4 6 8 12 9 7 4 প্রচুরক নির্ণয় কর", "mode 66.71"),
    ("শ্রেণি 41-50 51-60 61-70 71-80 গণসংখ্যা 25 20 15 8 প্রচুরক", "mode 49.33"),
    ("শ্রেণি 11-20 21-30 31-40 41-50 গণসংখ্যা 4 16 20 25 prochurok koto", "mode 42.67"),
    ("উৎপাদন খরচ 2-6 6-10 10-14 14-18 18-22 22-26 26-30 30-34 গণসংখ্যা 1 9 21 47 52 36 19 3 গড় নির্ণয় কর", "mean 19.21"),
    # n/2 lands exactly on the end of a class: the (n/2)-th term is that class's last term
    ("শ্রেণি 0-9 10-19 20-29 30-39 গণসংখ্যা 5 5 6 4 মধ্যক", "median 20"),
    ("classes 0-10, 10-20, 20-30, 30-40 frequency 5, 5, 10, 10 median", "median 25"),
    ("class 10 to 20, 20 to 30, 30 to 40, 40 to 50 frequency 3, 7, 6, 4 find mean, sd", "mean 30.5, SD 9.73"),
    ("find cumulative frequency: 31-40 41-50 51-60 61-70 f 4 10 6 2", "cumulative 4, 14, 20, 22"),
    # raw data in loose formats
    ("২, ৪, ৪, ৫ এর গড় কত", "mean 3.75"),
    ("data: 5 7 9", "mean 7, median 7, no mode"),
    ("mean of 2,4,4,5", "mean 3.75"),
    ("gor ber koro 10 20 30", "mean 20"),
    ("moddhok koto 7 3 9 1", "median 5"),
    ("find mode 1 2 2 3 3 3", "mode 3"),
    ("average of 10 marks: 45 67 89 56 78 90 34 56 78 56", "mean 64.9"),
    ("Find the variance and standard deviation of 2, 4, 4, 4, 5, 5, 7, 9", "variance 4, SD 2"),
    ("ভেদাঙ্ক ও পরিমিত ব্যবধান নির্ণয় কর: ১০, ১২, ১৪, ১৬, ১৮", "variance 8, SD 2.83"),
    ("quartiles of 1,3,5,7,9,11,13,15", "Q1 4, Q2 8, Q3 12"),
    ("mean deviation of 4, 6, 8, 10", "mean deviation 2"),
    ("range of 12 5 19 8", "range 15"),  # book: (highest − lowest) + 1
    # discrete frequency tables
    ("x: 10 20 30 40, f: 2 3 5 4 find mean median mode", "mean 27.86, median 30, mode 30"),
    ("নম্বর 40 45 50 55 গণসংখ্যা 2 4 6 3 মধ্যক কত", "median 50"),
]


@pytest.mark.parametrize("text,answer", STATS)
def test_statistics_messy(text, answer):
    r = solvers.solve(text)
    assert r is not None and r.type_id == "statistics", text
    assert r.answer_en == answer
