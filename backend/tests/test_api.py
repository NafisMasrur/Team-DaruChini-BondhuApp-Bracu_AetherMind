def test_auth(client, auth):
    assert client.post("/auth/login", json={"phone": "01712345678", "pin": "9999"}).status_code == 401
    r = client.post("/auth/login", json={"phone": "+8801712345678", "pin": "1234"})
    assert r.status_code == 200
    assert client.get("/me", headers=auth).json()["name"] == "Arad"
    assert client.get("/me").status_code == 401
    assert client.post("/auth/register", json={"phone": "12345", "pin": "1234"}).status_code == 422


def test_quick_check_updates_mastery(client, auth):
    r = client.post("/check/start", headers=auth).json()
    sid, q, n = r["session_id"], r["question"], 0
    while True:
        n += 1
        # Know math, not science: answer math right, say "জানি না" otherwise.
        from app.db import SessionLocal
        from app.models import Question
        with SessionLocal() as db:
            ans = db.get(Question, q["id"]).answer
        body = {"question_id": q["id"], "answer": ans} if q["topic_id"].startswith("math") else \
               {"question_id": q["id"], "dont_know": True}
        r = client.post(f"/check/{sid}/answer", json=body, headers=auth)
        assert r.status_code == 200, r.text
        r = r.json()
        if r["finished"]:
            break
        q = r["question"]
    assert n == 10
    weak = {t["topic_id"] if "topic_id" in t else t["id"] for t in r["weak_topics"]}
    assert weak and all(not w.startswith("math") for w in weak)


def test_plan_and_mastery(client, auth):
    plan = client.get("/plan/today?refresh=true", headers=auth).json()
    assert plan["items"] and plan["items"][0]["kind"] == "practice"
    assert not plan["items"][0]["topic_id"].startswith("math")
    qs = client.get("/plan/today/0/questions", headers=auth).json()
    assert qs["questions"]
    done = client.post("/plan/today/0/complete", headers=auth).json()
    assert done["items"][0]["done"]


def test_practice_hint_then_answer(client, auth):
    r = client.post("/practice/answer", headers=auth, json={"question_id": "th1", "answer": "15", "attempt_no": 1}).json()
    assert not r["correct"] and r["hint"] and "answer" not in r
    r = client.post("/practice/answer", headers=auth,
                    json={"question_id": "th1", "answer": "15", "attempt_no": 2, "steps": ["h = 30 cos 60", "15"]}).json()
    assert r["answer"] == "51.96" and "cos" in r["mistake"] and r["steps"]
    r = client.post("/practice/answer", headers=auth, json={"question_id": "th1", "answer": "৫১.৯৬ মিটার"}).json()
    assert r["correct"]


def test_variation_roundtrip(client, auth):
    v = client.get("/practice/variation/th1", headers=auth).json()
    p = v["variation_params"]
    import math
    ans = round(p["b"] * math.tan(math.radians(p["a"])), 2)
    r = client.post("/practice/answer", headers=auth,
                    json={"question_id": "th1", "answer": str(ans), "variation_params": p}).json()
    assert r["correct"]


def test_ask_math(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "chaya 30 m, kon 60 degree, uchchota koto?"}).json()
    assert r["kind"] == "math" and r["answer"].startswith("৫১.৯৬") and r["verified_by"] == "SymPy"
    assert r["language_detected"] == "banglish" and r["hint"]
    assert r["source"] and r["source"]["chapter"] == "দূরত্ব ও উচ্চতা" and r["source"]["page"]


def test_ask_fact_with_matching_source(client, auth):
    for text in ["সালোকসংশ্লেষণ কী?", "what is photosynthesis", "salokshongshleshon ki?"]:
        r = client.post("/ask", headers=auth, json={"text": text}).json()
        assert r["kind"] == "passage", (text, r)
        assert r["source"]["book"].startswith("NCTB জীববিজ্ঞান")
        assert r["check_question"]
    r = client.post("/ask", headers=auth, json={"text": "what is photosynthesis"}).json()
    assert "chloroplast" in r["answer"]
    r = client.post("/ask", headers=auth, json={"text": "Newton er tritiyo sutro ki?"}).json()
    assert r["kind"] == "passage" and r["source"]["chapter"] == "বল"


def test_ask_fallback_never_fakes(client, auth):
    for text in ["Who won the 1971 war?", "excellent", "বাংলা ব্যাকরণে সন্ধি কী?", "What is the capital of France?"]:
        r = client.post("/ask", headers=auth, json={"text": text}).json()
        # off-topic chat now gets the polite study-only answer (app/ai_guard.py); never a made-up answer or source
        assert r["kind"] in ("fallback", "refused"), (text, r.get("source"))
        assert r["source"] is None
    r = client.post("/ask", headers=auth, json={"text": "ক্ষেত্রফল কীভাবে বের করব বুঝি না"}).json()
    assert r["kind"] == "fallback" and r["source"] is None
    rep = client.post(f"/ask/{r['doubt_id']}/report", headers=auth).json()
    assert rep["flagged"]


def test_ask_cites_the_real_math_book(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "সমান্তর ধারা কী?"}).json()
    assert r["kind"] == "passage" and r["from_book_scan"]
    assert r["source"]["chapter"] == "সসীম ধারা" and r["source"]["page"] == 250
    assert "সমান্তর ধারা" in r["answer"]
    r = client.post("/ask", headers=auth, json={"text": "chaya 30 m, kon 60 degree, uchchota koto?"}).json()
    assert r["source"]["chapter_no"] == 10 and 197 <= r["source"]["page"] <= 204


def test_photo_needs_provider(client, auth, monkeypatch):
    monkeypatch.setenv("OCR_ENGINE", "none")
    r = client.post("/ask/photo", headers=auth, files={"image": ("q.jpg", b"\xff\xd8\xff", "image/jpeg")})
    assert r.status_code == 503


def test_weekly_report(client, auth):
    r = client.get("/report/weekly", headers=auth).json()
    assert r["stats"]["questions"] >= 10 and "বন্ধু সাপ্তাহিক রিপোর্ট" in r["summary_bn"]
    assert client.get("/report/parent", headers=auth).status_code == 403
