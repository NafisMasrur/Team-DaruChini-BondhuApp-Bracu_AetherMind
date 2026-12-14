"""Photos of questions that are not from the book: read on this computer, then solved by the normal engine."""
from pathlib import Path

import pytest

from app import ocr

PHOTOS = Path(__file__).parent / "photos"
CAN_READ = ocr.engines()["tesseract"] or ocr.engines()["windows"]
needs_ocr = pytest.mark.skipif(not CAN_READ, reason="no local OCR on this computer")


def _read(client, auth, name):
    return client.post("/ask/photo/read", headers=auth, files={"image": (name, (PHOTOS / name).read_bytes(), "image/png")})


@needs_ocr
@pytest.mark.parametrize("name,words,answer", [
    ("en1.png", ["pole", "30"], "17.32"),
    ("en2.png", ["stone", "45"], "29.7"),
])
def test_read_then_solve(client, auth, name, words, answer):
    r = _read(client, auth, name)
    assert r.status_code == 200, r.text
    text = r.json()["read_text"]
    assert all(w in text for w in words), text
    a = client.post("/ask", headers=auth, json={"text": text, "language": "en"}).json()
    assert a["kind"] in ("math", "numerical") and answer in a["answer"], (text, a.get("answer"))


@needs_ocr
def test_small_print_is_read_for_the_student_to_check(client, auth):
    # Windows OCR often drops "=" in "2x + 3 = 17"; that's why the app shows the text to fix before solving.
    text = _read(client, auth, "en3.png").json()["read_text"]
    assert "2x" in text and "17" in text


@needs_ocr
def test_bangla_photo(client, auth):
    r = _read(client, auth, "bn1.png").json()
    if ocr.engines()["tesseract_bangla"]:
        a = client.post("/ask", headers=auth, json={"text": r["read_text"]}).json()
        assert a["kind"] == "math" and "২০.৭৮" in a["answer"]
    else:
        # English-only OCR keeps just the numbers: the app warns the student and asks them to type it
        assert r["note"] in ("bangla_missing", "unreadable")


@needs_ocr
def test_textbook_photo_cube_identity(client, auth):
    # the student's photo: "সরল করো: ক) (7x+3b)³ − (5x+3b)³ − 6x(7x+3b)(5x+3b)", answer 8x³
    r = _read(client, auth, "bn_simplify.png").json()
    assert "(7x + 3b)^3" in r["read_text"].replace("(7x+3b)", "(7x + 3b)"), r
    assert r["note"] != "unreadable"
    a = client.post("/ask", headers=auth, json={"text": r["read_text"], "language": "bn"}).json()
    assert a["kind"] == "math" and "৮x³" in a["answer"], a.get("answer")
    steps = str(a["steps"])
    assert "ধরি, p = ৭x + ৩b" in steps and "(p − q)³" in steps, steps


@needs_ocr
@pytest.mark.parametrize("scale,fmt", [(0.75, "PNG"), (1.25, "PNG"), (1.5, "PNG"), (2.0, "JPEG"), (3.0, "PNG")])
def test_same_photo_at_other_sizes(scale, fmt):
    # one size reads fine and the next drops a bracket or reads x as "m.": several readings + repair must cope
    import io
    from PIL import Image
    from app import solvers
    im = Image.open(PHOTOS / "bn_simplify.png").convert("RGB")
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, fmt)
    r = ocr.read(buf.getvalue(), "image/png")
    s = solvers.solve(r["text"])
    assert s and s.answer_en == "8x³", r


@needs_ocr
def test_photo_with_bangla_label():
    from app import solvers
    r = ocr.read((PHOTOS / "bn_simplify_label.png").read_bytes(), "image/png")
    assert solvers.solve(r["text"]).answer_en == "8x³", r


@pytest.mark.parametrize("readings,want,sure", [
    # what the student saw: x read as "m.", the "+" as "-l-", the last bracket lost
    (["(7m. + 3b)^3 - (5x + 3b)^3 - 6x(7x + -l- 3b)"], "(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)(5x + 3b)", False),
    (["(7x + 3b)^3 - (5x -F 3b)^3 - + -l- 3b)", "(7c + 3b)^3 - (5c + 3b)^3 - 6c(7c + 3b)(5c + 3b)",
      "(7x + 3b)^3 - (5x + 3b)^3 - 6x(7a: + 3b) (5x + 3b)"], "(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)(5x + 3b)", False),
    (["(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)(5x + 3b)"] * 2, "(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)(5x + 3b)", True),
])
def test_choose_and_repair(readings, want, sure):
    got, is_sure = ocr._choose([ocr._clean(r) for r in readings])
    assert (got, is_sure) == (want, sure)


@pytest.mark.parametrize("raw,clean", [
    # misread x: changed
    ("(7x + 3b)^3 - (5c + 3b)^3 - 6c(7x + 3b)", "(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)"),
    ("(7m. + 3b)^3 - (5x + 3b)^3", "(7x + 3b)^3 - (5x + 3b)^3"),
    ("Solve: 2T + 3 = 17", "Solve: 2x + 3 = 17"),
    # real letters: kept
    ("x = 5t", "x = 5t"),
    ("If x = 2t and t = 3, find x", "If x = 2t and t = 3, find x"),
    ("Simplify: (2x + 3t)^2 - t^2", "Simplify: (2x + 3t)^2 - t^2"),
    ("Factorise: 6x^2 + 5r + r^2", "Factorise: 6x^2 + 5r + r^2"),
    ("Expand (3m + 2)^2", "Expand (3m + 2)^2"),
    ("Simplify: (a+b)^3 + (a-b)^3 + 6a(a^2-b^2)", "Simplify: (a+b)^3 + (a-b)^3 + 6a(a^2-b^2)"),
    ("Area of a circle of radius 7 cm", "Area of a circle of radius 7 cm"),
])
def test_x_fix_only_changes_misread_x(raw, clean):
    assert ocr._clean(raw) == clean


@pytest.mark.parametrize("text,answer", [
    ("m + 1/m = a হলে, m^3 + 1/m^3 এর মান নির্ণয় করো।", "a³ - 3a"),
    ("a = √6 + √5 হলে, (a^6 - 1)/a^3 এর মান নির্ণয় করো।", "46√5"),
    ("x - 1/x = √3 হলে, x^6 + 1/x^6 এর মান নির্ণয় করো।", "110"),
])
def test_values_from_the_book_page(text, answer):
    from app import solvers
    r = solvers.solve(text)
    assert r.type_id == "conditional_value" and r.answer_en.startswith(answer), r.answer_en


def test_stacked_fractions_are_laid_flat():
    from io import BytesIO
    from PIL import Image
    from app import layout
    flat = Image.open(BytesIO(layout.linearize((PHOTOS / "bn_m_cube.png").read_bytes()))).convert("L")
    assert layout.find_fractions(flat)[0] == []  # no stacked fraction left
    assert layout.linearize((PHOTOS / "bn_simplify.png").read_bytes()) is None


def test_repair_leaves_units_alone():
    assert ocr._clean("A car goes 30 m. in 5 s.") == "A car goes 30 m. in 5 s."
    assert ocr._clean("Profit is 20% of 5 t") == "Profit is 20% of 5 t"
    # a stray digit the cube identity does not have: not rebuilt
    assert ocr._complete_cube_identity("(7x + 3b)^3 - (5x + 3b)^3 - 9y") is None


@pytest.mark.parametrize("raw,clean", [
    ("2. (7a; + 3b)3 — (5T + 3b)3 — 6T(7a; + 3b)(5a; + 3b)", "(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)(5x + 3b)"),
    ("২. সরল করো: ক) (7x+3b)³ − (5x+3b)³", "সরল করো: (7x+3b)^3 - (5x+3b)^3"),
    ("Solve: x² − ৫x + ৬ = 0", "Solve: x^2 - 5x + 6 = 0"),
])
def test_math_cleanup(raw, clean):
    assert ocr._clean(raw) == clean


def test_unreadable_is_flagged():
    assert ocr._result("1 2 600", "windows", None)["note"] == "unreadable"
    assert ocr._result(";;| ~", "windows", None)["note"] == "unreadable"
    assert ocr._result("Solve: 2x + 3 = 17", "windows", None)["note"] is None


@pytest.mark.parametrize("text,answer", [
    ("সরল করো: (7x+3b)^3 − (5x+3b)^3 − 6x(7x+3b)(5x+3b)", "8x³"),
    ("Simplify: (7x+3b)³ − (5x+3b)³ − 6x(7x+3b)(5x+3b)", "8x³"),
    ("Simplify: (a+b)^3 + (a-b)^3 + 6a(a^2-b^2)", "8a³"),
])
def test_cube_identity(text, answer):
    from app import solvers
    r = solvers.solve(text)
    assert r.type_id == "cube_identity" and r.answer_en == answer
    assert any("³ = " in s.bn and "সূত্র" in s.bn for s in r.steps)


def test_photo_status(client, auth):
    s = client.get("/ask/photo/status", headers=auth).json()
    assert {"tesseract", "tesseract_bangla", "windows", "gemini"} <= set(s)


def test_wrong_file_type(client, auth):
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("a.txt", b"hello", "text/plain")})
    assert r.status_code == 415


# ---- pix2tex: printed textbook math (fractions, powers, roots) and whole pages split into problems

def _need_pix2tex():
    from app import mathocr, ocr
    if not mathocr.available() or not ocr.engines()["tesseract"]:
        pytest.skip("pix2tex or Tesseract is not installed here")


@pytest.mark.parametrize("tex, text", [
    (r"m+\frac{1}{m}=a", "m + 1/m = a"),
    (r"m^{3}+{\frac{1}{m^{3}}}", "m^3 + 1/(m^3)"),
    (r"a={\sqrt{6}}+{\sqrt{5}}", "a = √6 + √5"),
    (r"\frac{a^{6}-1}{a^{3}}", "(a^6 - 1)/(a^3)"),
    (r"23\left(x^{2}+{\frac{1}{x^{2}}}\right)", "23(x^2 + 1/(x^2))"),
    (r"\scriptstyle x\,\neq\,0", "x ≠ 0"),
])
def test_latex_to_text(tex, text):
    from app.mathocr import latex_to_text
    assert latex_to_text(tex) == text


def test_split_page_into_parts():
    from app.mathocr import split_problems
    got = split_problems(["17. x - 1/x = √3 যেখানে x ≠ 0", "ক) প্রমাণ করো যে, x^2 - √3x = 1", "খ) x^6 + 1/(x^6) এর মান নির্ণয় করো"])
    assert got == ["x - 1/x = √3 হলে, প্রমাণ করো যে, x^2 - √3x = 1", "x - 1/x = √3 হলে, x^6 + 1/(x^6) এর মান নির্ণয় করো"]


def test_photo_m_plus_one_over_m():
    _need_pix2tex()
    from app import ocr, solvers
    r = ocr.read((PHOTOS / "bn_m_cube.png").read_bytes(), "image/png")
    s = solvers.solve(r["text"])
    assert s and s.answer_en == "a³ - 3a", r


def test_photo_whole_page_every_part_solves():
    _need_pix2tex()
    from app import ocr, solvers
    r = ocr.read((PHOTOS / "bn_page_12_17.png").read_bytes(), "image/png")
    assert len(r["problems"]) == 9, r["problems"]   # 12, 13 ক খ, 14, 15, 16, 17 ক খ গ
    answers = [solvers.solve(q) for q in r["problems"]]
    assert all(answers), list(zip(r["problems"], answers))
    got = [a.answer_en for a in answers]
    assert "46√5" in got[5] and got[-1] == "110"


# ---- a garbled reading must never come back as a confident answer

@pytest.mark.parametrize("text,bad", [
    ("সরল করো: (7a + 38)1 - (5a + 3b)? ~ 62(7a + 3b)(5x + 3b)", True),   # Tesseract alone, the QA report's misread
    ("(7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b", True),                     # a bracket lost
    ("সরল করো: (7x + 3b)^3 - (5x + 3b)^3 - 6x(7x + 3b)(5x + 3b)", False),
    ("A pole casts a shadow 10 m long when the sun is at 30°. How tall is the pole?", False),
    ("|x - 2| = 5", False),
])
def test_garbled(text, bad):
    assert ocr.garbled(text) is bad


def test_garbled_reading_is_flagged_for_checking():
    got = ocr._flag_garbled({"text": "(7a + 38)1 - (5a + 3b)? ~ 62(7a + 3b)(5x + 3b)", "engine": "tesseract", "note": None, "check": False})
    assert got["note"] == "garbled" and got["check"] is True


@needs_ocr
def test_textbook_photo_without_windows_ocr(monkeypatch):
    # where Windows OCR is missing or fails, Tesseract alone misreads the cube identity; pix2tex must win
    _need_pix2tex()
    from app import solvers
    real = ocr.engines
    monkeypatch.setattr(ocr, "engines", lambda: {**real(), "windows": False})
    r = ocr.read((PHOTOS / "bn_simplify.png").read_bytes(), "image/png")
    assert "(7x + 3b)^3" in r["text"] and r["note"] != "garbled", r
    assert solvers.solve(r["text"]).answer_en == "8x³", r
