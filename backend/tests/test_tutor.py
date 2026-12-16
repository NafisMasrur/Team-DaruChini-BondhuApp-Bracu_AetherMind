"""The tutor layer (exam layout, step reasons, twin questions, mistakes, study list) and board importance."""
from app import importance, tutor


def test_board_importance_counts_are_real():
    d = importance.summary()
    for subj in ("physics", "chemistry"):
        s = d["subjects"][subj]
        assert len(s["boards"]) == 9 and s["total_cq"] == 72          # 9 boards x 8 creative questions, SSC 2025
        assert sum(r["cq"] for r in s["chapters"]) == 72
        assert all(r["board_count"] <= 9 and r["cq"] >= r["board_count"] for r in s["chapters"])
    assert importance.chapter("physics", 2)["cq"] == 13 and importance.chapter("physics", 2)["level"] == "high"
    assert importance.chapter("chemistry", 7)["board_count"] == 9
    assert importance.chapter("physics", 13)["level"] == "none"
    assert importance.chapter("math", 5) is None                          # math PDFs carry no chapter tags: not guessed
    assert {n["subject"] for n in d["not_counted"]} >= {"math"}
    row = importance.chapter("physics", 2)
    assert "১৩" in row["sentence_bn"] and "13 of 72" in row["sentence_en"]


def test_importance_endpoints(client):
    r = client.get("/importance").json()
    assert r["subjects"]["physics"]["source"]["years"] == [2025]
    assert client.get("/importance/chemistry/7").json()["importance"]["level"] == "high"
    assert client.get("/importance/math/3").json()["importance"] is None


def test_solved_answer_has_tutor_block(client, auth):
    r = client.post("/ask", headers=auth, json={"text": "একটি বস্তু 10 মি/সে আদিবেগে 2 মি/সে² ত্বরণে 5 সেকেন্ড চললে শেষবেগ কত?"}).json()
    assert r["kind"] == "numerical" and "২০" in r["answer"]
    t = r["tutor"]
    lay = t["exam_layout"]
    assert any("আদিবেগ" in g for g in lay["given"]) and lay["formula"] == "v = u + at" and lay["answer"] == r["answer"]
    assert len(t["step_reasons"]) == len(r["steps"]) and t["step_reasons"][2]["why"]
    tw = t["twin"]
    assert tw and tw["question"] != r.get("solved_text") and tw["verified_by"] == "SymPy"
    # the twin's answer comes from the solver, not from a template
    from app import solvers
    again = solvers.solve_rules(tw["question"])
    assert again and again.type_id == "phy_motion" and again.to_dict("bn")["answer"] == tw["answer"]
    assert t["mistakes"] and t["importance"]["chapter"] == "physics-2"


def test_twin_keeps_type_and_angles_sensible():
    tw = tutor.twin("A tower casts a shadow of 30 m when the sun is at 60 degrees. Find the height.", "height_distance", "en")
    assert tw and "60 degrees" not in tw["question"] and any(f"{a} degrees" in tw["question"] for a in (30, 45))
    assert tutor.twin("photosynthesis kake bole?", "x", "bn") is None


def test_step_reasons_and_mistakes_without_ai():
    rs = tutor.step_reasons(["দেওয়া আছে: x = 2", "সূত্র: v = u + at", "মান বসিয়ে: v = 20", "∴ v = 20 m/s"], "bn")
    assert all(r["why"] for r in rs)
    assert tutor.mistakes("height_distance", "math", "en")[0].startswith("Height")
    assert tutor.mistakes(None, "physics", "bn")


def test_recommend_weak_and_board_weighted():
    chapters = tutor.syllabus_chapters()
    hist = [{"chapter": "physics-2", "correct": 1, "total": 6},      # weak, and the board's top physics chapter
            {"chapter": "physics-9", "correct": 1, "total": 6},      # equally weak, rarely asked
            {"chapter": "chemistry-6", "correct": 9, "total": 10}]   # strong: never recommended
    items = tutor.recommend(hist, chapters, None, k=5)
    keys = [i["chapter"] for i in items]
    assert keys.index("physics-2") < keys.index("physics-9")
    assert "chemistry-6" not in keys
    assert items[0]["why"] and items[0]["mastery"] is not None
    # no practice at all: only high-importance chapters are suggested, marked not started
    fresh = tutor.recommend([], chapters, None, k=3)
    assert fresh and all(i["status"] == "not_started" and i["importance"] == "high" for i in fresh)


def test_next_endpoint_open(client):
    r = client.post("/tutor/next", json={"history": [{"chapter": "chemistry-7", "correct": 0, "total": 4}], "k": 2})
    assert r.status_code == 200
    assert r.json()["items"][0]["chapter"] == "chemistry-7"


def test_previous_board_weight_and_safe_fallbacks():
    from types import SimpleNamespace
    from app import importance
    motion = dict(level="SSC", chapter="গতি", section_id=1)
    board = importance.board_evidence("physics", [motion])
    assert board["cq"] == 13 and board["board_count"] == 8
    assert importance.priority_score([60], board) > importance.priority_score([80], None)
    assert importance.board_evidence("physics", [dict(motion, chapter_no=3)]) is None
    assert importance.board_evidence("physics", [dict(motion, level="HSC")]) is None
    assert importance.board_evidence("physics", [motion], {1: SimpleNamespace(klass="11")}) is None
    assert importance.board_evidence("math", [motion]) is None
    assert importance.board_evidence("chemistry", [dict(level="SSC", chapter_no=7)])["board_count"] == 9
    assert importance.priority_score([60, 70], None) == 130
