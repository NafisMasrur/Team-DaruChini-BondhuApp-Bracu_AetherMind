import re

import pytest

from app import bookq, solvers


def test_every_book_question_still_solves_the_same():
    bank = bookq.bank()
    assert len(bank) >= 30
    for q in bank:
        res = solvers.solve(q["text"])
        assert res is not None, q["text"]
        assert res.type_id == q["type"] and res.answer_en == q["answer_en"], q["text"]
        assert q["page"] and q["chapter_no"]


@pytest.mark.parametrize("text", [
    "solve me a question from NCTB Textbook", "Give me a question from the book", "give me a physics problem",
    "বই থেকে একটা অংক দাও", "ত্রিকোণমিতির একটা অংক দাও", "boi theke ekta onko dao", "chapter 13 er ekta onko dao",
    "অধ্যায় ১০ থেকে একটা প্রশ্ন দাও", "any random math question?",
])
def test_spots_requests(text):
    assert bookq.is_request(text)


@pytest.mark.parametrize("text", [
    "x^2 - 5x + 6 = 0 সমাধান কর", "সালোকসংশ্লেষণ কী?", "সমান্তর ধারা কী?", "What is the capital of France?",
    "A car starts from rest and reaches 20 m/s in 5 s. Find the acceleration.", "Newton er tritiyo sutro ki?",
])
def test_leaves_real_questions_alone(text):
    assert not bookq.is_request(text)


def _ask(client, auth, text):
    return client.post("/ask", headers=auth, json={"text": text}).json()


def test_ask_for_a_book_question(client, auth):
    r = _ask(client, auth, "solve me a question from NCTB Textbook")
    assert r["kind"] in ("math", "numerical") and r["hint"] and r["steps"] and r["answer"]
    bq = r["book_question"]
    assert bq["text"] and bq["page"] and r["intro"]
    assert r["source"]["page"] == bq["page"] and r["source"]["book"] == bq["book"]
    assert r["reply_language"] == "en"


def test_book_question_by_subject_topic_and_chapter(client, auth):
    r = _ask(client, auth, "give me a physics problem from the book")
    assert r["subject"] == "physics"
    r = _ask(client, auth, "ত্রিকোণমিতির একটা অংক দাও")
    assert r["problem_type"] in ("height_distance", "angle_depression") and r["reply_language"] == "bn"
    r = _ask(client, auth, "chapter 13 er ekta onko dao")
    assert r["book_question"]["chapter_no"] == 13
    r = _ask(client, auth, "chemistry question from textbook")
    assert r["subject"] == "chemistry"


def test_no_repeat_back_to_back(client, auth):
    seen = {_ask(client, auth, "give me a question from the book")["book_question"]["text"] for _ in range(4)}
    assert len(seen) == 4


def test_fallback_suggests_examples(client, auth):
    r = _ask(client, auth, "What is the capital of France?")
    assert r["kind"] == "fallback" and len(r["examples"]) >= 3


def test_every_book_question_has_both_languages():
    for q in bookq.bank():
        assert q["text_bn"] and q["text_en"], q["text"]
        assert re.search(r"[ঀ-৿]", q["text_bn"]) and not re.search(r"[ঀ-৿]", q["text_en"]), q["text"]


@pytest.mark.parametrize("text,lang", [
    ("In bangla", "bn"), ("in Bangla please", "bn"), ("বাংলায় বলো", "bn"), ("bangla te bolo", "bn"), ("translate to bangla", "bn"),
    ("explain it in bengali", "bn"), ("in English", "en"), ("ইংরেজিতে বলো", "en"),
    ("bangla grammar sondhi ki?", None), ("What passed in Bangla and English?", None), ("বাংলায় সন্ধি কাকে বলে?", None),
])
def test_language_switch_words(text, lang):
    assert bookq.language_switch(text) == lang


def test_in_bangla_redoes_the_last_book_question_in_bangla(client, auth):
    r = _ask(client, auth, "give me a math question from the book")
    assert r["reply_language"] == "en"
    en_q = r["book_question"]["text"]
    b = _ask(client, auth, "In bangla")
    assert b["set_language"] == "bn" and b["reply_language"] == "bn"
    assert re.search(r"[ঀ-৿]", b["book_question"]["text"]) and b["book_question"]["text"] != en_q
    assert re.search(r"[ঀ-৿]", b["hint"]) and re.search(r"[ঀ-৿]", b["answer"]) and any(re.search(r"[ঀ-৿]", s) for s in b["steps"])
    assert re.search(r"[ঀ-৿]", b["intro"])
    e = _ask(client, auth, "in English")
    assert e["set_language"] == "en" and e["book_question"]["text"] == en_q or not re.search(r"[ঀ-৿]", e["book_question"]["text"])


def test_in_bangla_redoes_a_normal_answer(client, auth):
    _ask(client, auth, "A car starts from rest and reaches 20 m/s in 5 s. Find the acceleration.")
    b = _ask(client, auth, "বাংলায় বলো")
    assert b["reply_language"] == "bn" and b["kind"] == "numerical" and re.search(r"[ঀ-৿]", b["answer"])


def test_asking_in_bangla_gives_bangla_book_text(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "give me a series question from the book", "language": "bn"}).json()
    assert r["reply_language"] == "bn" and re.search(r"[ঀ-৿]", r["book_question"]["text"])