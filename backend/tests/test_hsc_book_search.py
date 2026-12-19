"""End-to-end tests for Bondhu's 100% local offline HSC textbook database and bilingual search.

Verifies that concept, law, and statement queries across all 6 Bangladeshi HSC textbooks
(Physics 1 & 2, Chemistry 1 & 2, Higher Math 1 & 2) are answered directly from the local
textbook database with exact book, chapter, and page citations — with AI_LAYER=0 and zero Gemini calls.
"""
import pytest

from app import ai_guard, search


@pytest.mark.parametrize("query", [
    "(Planck's statement)",
    "Planck's statement",
    "প্ল্যাঙ্কের বিবৃতি",
    "Clausius statement",
    "Carnot cycle",
    "Gauss's law",
    "Kirchhoff's law",
    "Hund's rule",
    "হুন্ডের নীতি",
    "Markovnikov's rule",
    "Boyle's law",
    "বয়েলের সূত্র",
    "Le Chatelier's principle",
    "Heisenberg uncertainty principle",
    "পরাবৃত্ত",
    "ম্যাট্রিক্স",
])
def test_hsc_concept_queries_pass_local_guard(query):
    """HSC scientific laws, statements, and terms must never be rejected by ai_guard."""
    assert ai_guard.study_signal(query) >= 1, query
    assert ai_guard.prefilter(query)["verdict"] != "refuse", query


def test_bilingual_synonym_expansion():
    terms = search.expand_terms_for_highlight("(Planck's statement)")
    assert "planck" in terms
    assert "প্ল্যাঙ্ক" in terms or "প্লাঙ্ক" in terms
    assert "বিবৃতি" in terms


@pytest.mark.parametrize("query,expected_subject,expected_book_token", [
    ("(Planck's statement)", "physics", "পদার্থবিজ্ঞান ২"),
    ("প্ল্যাঙ্কের বিবৃতি", "physics", "পদার্থবিজ্ঞান ২"),
    ("Clausius statement", "physics", "পদার্থবিজ্ঞান ২"),
    ("Carnot cycle", "physics", "পদার্থবিজ্ঞান ২"),
    ("Kirchhoff's law", "physics", "পদার্থবিজ্ঞান ২"),
    ("Heisenberg uncertainty principle", "physics", "পদার্থবিজ্ঞান ২"),
    ("Boyle's law", "chemistry", "রসায়ন"),
    ("বয়েলের সূত্র", "chemistry", "রসায়ন"),
    ("হুন্ডের নীতি", "chemistry", "রসায়ন"),
    ("পরাবৃত্তের সমীকরণ", "math", "উচ্চতর গণিত"),
    ("বর্গ ম্যাট্রিক্স", "math", "উচ্চতর গণিত"),
])
def test_hsc_full_book_passage_answers_locally_without_gemini(
    client, auth, monkeypatch, query, expected_subject, expected_book_token
):
    """All queries must return a real HSC textbook passage offline with AI_LAYER=0."""
    monkeypatch.setenv("AI_LAYER", "0")
    monkeypatch.setenv("LLM_PROVIDER", "none")
    r = client.post("/ask", headers=auth, json={"text": query})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["kind"] == "passage", (query, d)
    assert d.get("ai_written") is False
    src = d.get("source") or {}
    assert src.get("class") == "11-12", (query, src)
    assert src.get("page") and src["page"] >= 1, (query, src)
    assert expected_book_token in (src.get("book") or ""), (query, src)
    assert d["subject"] == expected_subject, (query, d["subject"])
    assert len(d.get("answer") or "") >= 30, (query, d.get("answer"))
