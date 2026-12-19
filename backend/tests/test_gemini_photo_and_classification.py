"""Tests for Gemini Vision photo identification + Bondhu solver classification
across /ask/photo/read, /ask/photo, and /ask (using a deterministic mock — no network).
"""
import json

import pytest

from app import ai_layer
from app.routers import ask as ask_router


class FakeGeminiMultimodal:
    """Stands in for httpx inside app/ai_layer.py for both text and vision calls."""

    def __init__(self):
        self.sent = []
        self.replies = []
        self.fail = False

    def post(self, url, json=None, headers=None, timeout=None):  # noqa: A002
        self.sent.append({"url": url, "body": json, "headers": headers, "timeout": timeout})
        if self.fail:
            raise ConnectionError("offline")
        reply = self.replies.pop(0) if self.replies else {"allowed": False, "category": "off_topic"}
        return _Resp({"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": json_dumps(reply)}]}}]})


def json_dumps(x):
    return json.dumps(x, ensure_ascii=False)


class _Resp:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


@pytest.fixture
def gemini(monkeypatch):
    fake = FakeGeminiMultimodal()
    monkeypatch.setenv("AI_LAYER", "1")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setenv("AI_DAILY_LIMIT", "20")
    monkeypatch.setattr(ai_layer, "httpx", fake)
    from app.db import SessionLocal
    with SessionLocal() as db:
        db.query(ai_layer.AICache).delete()
        db.query(ai_layer.AIDailyUse).delete()
        db.commit()
    return fake


def _uid(client, auth):
    return client.get("/me", headers=auth).json()["id"]


def test_photo_read_uses_gemini_vision_and_maps_to_bondhu_solver(client, auth, gemini):
    uid = _uid(client, auth)
    gemini.replies = [{
        "allowed": True,
        "category": "math",
        "language": "bn",
        "subject": "math",
        "class_level": "11-12",
        "chapter_hint": "কনিক (পরাবৃত্ত)",
        "solver_id": "hsc_math_conics",
        "problem_type_bn": "পরাবৃত্তের উপকেন্দ্র ও নিয়ামক নির্ণয়",
        "problem_type_en": "Parabola focus & directrix",
        "raw_text": "y² = 8x পরাবৃত্তের উপকেন্দ্র ও নিয়ামকের সমীকরণ নির্ণয় কর।",
        "engine_problem": "y^2 = 8x পরাবৃত্তের উপকেন্দ্র ও নিয়ামকের সমীকরণ নির্ণয় কর",
        "problems": ["y^2 = 8x পরাবৃত্তের উপকেন্দ্র ও নিয়ামকের সমীকরণ নির্ণয় কর"],
        "given": ["y^2 = 8x"],
        "find": "উপকেন্দ্র ও নিয়ামকের সমীকরণ",
        "has_diagram": False,
        "note_bn": "এটি HSC উচ্চতর গণিত ২য় পত্রের কনিক (পরাবৃত্ত) অধ্যায়ের অংক।",
        "note_en": "Identified as an HSC Higher Math 2nd Paper parabola problem.",
    }]
    img_bytes = b"\x89PNG\r\n\x1a\nFAKE_PARABOLA_IMAGE"
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("parabola.png", img_bytes, "image/png")})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["ocr_engine"] == "gemini"
    assert d["note"] is None and d["check"] is False
    assert d["ai_identified"]["solver_id"] == "hsc_math_conics"
    assert d["ai_identified"]["solvable_by_engine"] is True
    assert d["understood"]["structured"] is True
    assert d["understood"]["topic"]["id"] == "hsc_math_conics"
    assert ai_layer.used_today(uid) == 1

    # Verify multimodal payload included inlineData image + Bondhu solver catalog
    sent_body = gemini.sent[0]["body"]
    parts = sent_body["contents"][0]["parts"]
    assert parts[0]["inlineData"]["mimeType"] == "image/png"
    assert "hsc_math_conics" in sent_body["systemInstruction"]["parts"][0]["text"]
    assert "hsc_math_inequality" in sent_body["systemInstruction"]["parts"][0]["text"]

    # Confirming the photo text solves accurately through Bondhu's SymPy engine
    solved = client.post("/ask", headers=auth, json={"text": d["read_text"], "language": "bn"}).json()
    assert solved["kind"] == "math" and solved["problem_type"] == "hsc_math_conics"
    assert "(২, ০)" in solved["answer"] and solved["verified_by"] == "SymPy"

    # Re-uploading the exact same photo is served from cache (no second Gemini call)
    r2 = client.post("/ask/photo/read", headers=auth, files={"image": ("parabola.png", img_bytes, "image/png")})
    assert r2.status_code == 200 and len(gemini.sent) == 1 and ai_layer.used_today(uid) == 1


def test_photo_direct_ask_uses_gemini_vision_and_solves_with_sympy(client, auth, gemini):
    gemini.replies = [{
        "allowed": True,
        "category": "math",
        "language": "bn",
        "subject": "math",
        "class_level": "11-12",
        "chapter_hint": "বাস্তব সংখ্যা ও অসমতা",
        "solver_id": "hsc_math_inequality",
        "problem_type_bn": "পরমমান অসমতা",
        "problem_type_en": "Modulus inequality",
        "raw_text": "|2x - 3| < 5",
        "engine_problem": "|2x - 3| < 5 সমাধান কর",
        "problems": ["|2x - 3| < 5 সমাধান কর"],
        "given": ["|2x - 3| < 5"],
        "find": "x এর সমাধান ব্যবধি",
        "has_diagram": False,
        "note_bn": "এটি পরমমান অসমতার অংক।",
        "note_en": "Identified as a modulus inequality.",
    }]
    r = client.post("/ask/photo", headers=auth, files={"image": ("ineq.png", b"\x89PNG_INEQ", "image/png")})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["ocr_engine"] == "gemini"
    assert d["problem_type"] == "hsc_math_inequality"
    assert d["verified_by"] == "SymPy"
    assert "(-১, ৪)" in d["answer"]
    assert d["ai_identified"]["solver_id"] == "hsc_math_inequality"


def test_photo_diagram_labels_read_by_gemini_solve_in_engine(client, auth, gemini):
    gemini.replies = [{
        "allowed": True,
        "category": "math",
        "language": "en",
        "subject": "math",
        "class_level": "9-10",
        "chapter_hint": "Pythagoras",
        "solver_id": "pythagoras",
        "problem_type_bn": "পিথাগোরাসের উপপাদ্য",
        "problem_type_en": "Pythagoras' theorem",
        "raw_text": "Right triangle ABC with AB = 6 cm, BC = 8 cm. Find AC.",
        "engine_problem": "A right triangle has legs 6 cm and 8 cm. Find the hypotenuse.",
        "problems": ["A right triangle has legs 6 cm and 8 cm. Find the hypotenuse."],
        "given": ["leg 1 = 6 cm", "leg 2 = 8 cm"],
        "find": "hypotenuse AC",
        "has_diagram": True,
        "note_bn": "চিত্রের সমকোণী ত্রিভুজের বাহু ৬ সেমি ও ৮ সেমি থেকে অতিভুজ বের করতে হবে।",
        "note_en": "Read legs 6 cm and 8 cm from the right-triangle diagram.",
    }]
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("tri.png", b"\x89PNG_TRI", "image/png")}).json()
    assert r["ai_identified"]["has_diagram"] is True
    assert r["ai_identified"]["solvable_by_engine"] is True
    solved = client.post("/ask", headers=auth, json={"text": r["read_text"], "language": "en"}).json()
    assert solved["problem_type"] == "pythagoras" and "10" in solved["answer"]


def test_photo_multi_problem_page_from_gemini(client, auth, gemini):
    gemini.replies = [{
        "allowed": True,
        "category": "math",
        "language": "en",
        "subject": "math",
        "class_level": "11-12",
        "chapter_hint": "Real Numbers",
        "solver_id": "hsc_math_inequality",
        "problem_type_bn": "অসমতা",
        "problem_type_en": "Inequalities",
        "raw_text": "1. |x - 1| < 3\n2. x^2 - 5x + 6 < 0",
        "engine_problem": "|x - 1| < 3",
        "problems": ["|x - 1| < 3", "x^2 - 5x + 6 < 0"],
        "given": [],
        "find": "solution intervals",
        "has_diagram": False,
        "note_bn": "পাতায় ২টি অসমতার অংক পাওয়া গেছে।",
        "note_en": "Found 2 inequality problems on the page.",
    }]
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("page.png", b"\x89PNG_PAGE", "image/png")}).json()
    assert r["ocr_engine"] == "gemini"
    assert len(r["problems"]) == 2
    assert r["understood"] is None  # multi-problem page shows checklist
    assert r["ai_identified"]["solvable_by_engine"] is True


def test_photo_off_topic_is_refused_for_free(client, auth, gemini):
    uid = _uid(client, auth)
    gemini.replies = [{"allowed": False, "category": "off_topic"}]
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("selfie.png", b"\x89PNG_SELFIE", "image/png")}).json()
    assert r["note"] == "refused" and r["refusal"]["kind"] == "refused"
    assert ai_layer.used_today(uid) == 0


def test_photo_gemini_failure_falls_back_to_local_ocr(client, auth, gemini, monkeypatch):
    gemini.fail = True
    monkeypatch.setattr(ask_router.ocr, "read", lambda data, mime: {
        "text": "2x + 3 = 17", "engine": "local-test-ocr", "note": None, "check": False, "problems": ["2x + 3 = 17"]
    })
    r = client.post("/ask/photo/read", headers=auth, files={"image": ("eq.png", b"\x89PNG_FALLBACK", "image/png")}).json()
    assert r["ocr_engine"] == "local-test-ocr" and r["read_text"] == "2x + 3 = 17"


def test_messy_hsc_text_question_classified_by_gemini_before_passage_search(client, auth, gemini):
    from app import solvers
    messy = "bhai ekta parabritto ache jar somikoron y square soman 8x, etar upokendro r niyamok ber kore dao"
    clean = "y^2 = 8x পরাবৃত্তের উপকেন্দ্র ও নিয়ামকের সমীকরণ নির্ণয় কর"
    assert solvers.solve_rules(messy) is None
    gemini.replies = [{
        "allowed": True,
        "category": "math",
        "solver_id": "hsc_math_conics",
        "problem_type_bn": "কনিক (পরাবৃত্ত)",
        "problem_type_en": "Conics (Parabola)",
        "problem": clean,
        "engine_query": "",
        "find": "উপকেন্দ্র ও নিয়ামক",
        "note_bn": "এটি পরাবৃত্তের আদর্শ সমীকরণ y² = 4ax আকারের অংক।",
        "note_en": "Matches standard parabola form y² = 4ax.",
    }]
    r = client.post("/ask", headers=auth, json={"text": messy, "language": "bn"}).json()
    assert r["kind"] == "fallback" and r.get("ai_understood")
    ai = r["ai_understood"]
    assert ai["solver_id"] == "hsc_math_conics"
    assert ai["problem"] == clean
    assert "পরাবৃত্ত" in ai["problem_type_bn"]
    # Confirming solves via Bondhu's SymPy engine
    s = client.post("/ask", headers=auth, json={"text": ai["problem"], "language": "bn"}).json()
    assert s["problem_type"] == "hsc_math_conics" and s["verified_by"] == "SymPy" and "(২, ০)" in s["answer"]


def test_status_endpoints_report_gemini_enabled(client, auth, gemini):
    h = client.get("/health").json()
    assert h["ok"] is True and h["ai_helper"] is True and h["ai_model"]
    ps = client.get("/ask/photo/status", headers=auth).json()
    assert ps["gemini"] is True
