"""Tests for Bangladeshi HSC Books (1st & 2nd Papers) in DB, 12 HSC solvers,
outside-the-book question understanding, author citations, and study suggestions.
"""
import pytest

from app import hsc_books
from app.models import NctbChunk


def test_hsc_books_seeded_in_db(client):
    from app.db import SessionLocal
    with SessionLocal() as db:
        hsc_books.seed_hsc_chunks(db)
        chunks = db.query(NctbChunk).filter(NctbChunk.klass == "11-12").all()
        assert len(chunks) >= 32  # 16 chapters x (bn + en)
        books_text = " ".join(c.book for c in chunks)
        assert "তপন" in books_text or "Tapan" in books_text
        assert "ইসহাক" in books_text or "Ishak" in books_text
        assert "হাজারী" in books_text or "Hazari" in books_text
        assert "কেতাব" in books_text or "Ketab" in books_text
        assert "রূপন্তী" in books_text or "Ruponti" in books_text


@pytest.mark.parametrize("text,expected_type,expected_ans,expected_author", [
    # Physics 1st Paper (Shahjahan Tapan) & 2nd Paper (Amir & Ishak Sir)
    ("Find the dot product of A = 2i + 3j - k and B = i - 2j + 4k", "hsc_phy_vector", "-8", "Tapan"),
    ("A = 2i + 3j + k এবং B = i + 2j - k ভেক্টরদ্বয়ের মধ্যবর্তী কোণ কত?", "hsc_phy_vector", "৪০.২০৩", "Tapan"),
    ("Find the range of a projectile launched at 30 m/s at 45°", "hsc_phy_projectile", "91.8367", "Tapan"),
    ("Find the time period of a simple pendulum of length 1 m", "hsc_phy_shm", "2.0071", "Tapan"),
    ("A Carnot engine operates between 227°C and 27°C. Find its efficiency.", "hsc_phy_thermo", "39.988%", "Ishak"),
    ("A clock moves at 0.6c for 10 years proper time. Find dilated time.", "hsc_phy_relativity", "12.5", "Ishak"),
    # Chemistry 1st & 2nd Paper (Hazari & Nag)
    ("Calculate Kp if Kc = 2.5, dn = 1 at 27°C", "hsc_chem_kp_kc", "61.6058", "Hazari"),
    ("Find the volume of 2 mol ideal gas at 1 atm and 27°C", "hsc_chem_gas", "49.2846", "Hazari"),
    ("Find mass of Cu deposited by 2 A current for 965 s (Faraday)", "hsc_chem_faraday", "0.635", "Hazari"),
    # Higher Math 1st & 2nd Paper (Ketab Uddin & Ruponti)
    ("Find the determinant of matrix [[4, 3], [2, 5]]", "hsc_math_matrix", "14", "Ketab"),
    ("Find the slope of the line through (1, 2) and (3, 6)", "hsc_math_line", "2", "Ketab"),
    ("Find the modulus and argument of 3 + 4i", "hsc_math_complex", "5", "Ketab"),
    ("Calculate 6C2", "hsc_math_perm_comb", "15", "Ketab"),
    ("differentiate 3x^2 + 5x", "poly_derivative", "6*x + 5", "Ketab"),
    # Higher Math 2nd Paper Ch 1: Real Numbers, Intervals & Inequalities (including PDF Symbol PUA glyphs)
    ("x \uf0ce (\u2013 1, 2] = {x : \u2013 1 < x \uf0a3 2}", "hsc_math_inequality", "(-1, 2]", "Ketab"),
    ("-3 < x < 5 কে পরমমান চিহ্নে প্রকাশ কর", "hsc_math_inequality", "|x - ১| < ৪", "Ketab"),
    ("|2x - 3| < 5 সমাধান কর", "hsc_math_inequality", "(-১, ৪)", "Ketab"),
    ("x^2 - 5x + 6 < 0", "hsc_math_inequality", "(2, 3)", "Ketab"),
])
def test_ask_hsc_outside_book_with_citation_and_suggestions(client, auth, text, expected_type, expected_ans, expected_author):
    r = client.post("/ask", headers=auth, json={"text": text})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["problem_type"] == expected_type, d
    assert expected_ans in d["answer"], d
    assert d["source"]["class"] == "11-12"
    assert expected_author in (d["source"].get("authors", "") + " " + d["source"].get("book", "")), d["source"]
    assert len(d.get("suggestions") or []) >= 2
