"""End-to-end tests for all 6 Zero-LLM Bondhu capabilities:
1. Handwriting OCR preprocessing (ruled-line removal + adaptive threshold)
2. Classical CV diagram analyzer (OpenCV shape detection + SymPy solve + /ask/diagram)
3. Deterministic theory CQ rubric grader (/teacher/cq/auto-suggest)
4. Personalized mistake-type explanation (/explain/mistake)
5. Teacher BKT recommendation engine (/teacher/recommendations)
6. Whole-class weakness & teaching adjustment analysis (/teacher/class-analysis)
"""
from __future__ import annotations

import cv2
import numpy as np
from PIL import Image

from app import diagram_cv, intervention_engine, ocr, theory_grader, topic_bank


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_handwriting_clean_removes_ruled_lines():
    # Create a synthetic 400x200 notebook image with horizontal ruled lines and a dark digit/stroke
    arr = np.full((200, 400), 245, dtype=np.uint8)
    for y in (50, 100, 150):
        cv2.line(arr, (0, y), (399, y), 120, 2)
    # Draw a bold vertical stroke (like part of handwritten '1' or 'L')
    cv2.line(arr, (180, 30), (180, 170), 20, 6)
    cv2.line(arr, (180, 170), (240, 170), 20, 6)

    cleaned = ocr.handwriting_clean(Image.fromarray(arr, mode="L"))
    assert cleaned is not None
    out = np.array(cleaned)
    # Horizontal ruled line at (40, 50) far from the vertical stroke should be erased to white (255)
    assert out[50, 40] > 200
    # The handwritten vertical stroke at (180, 80) should remain dark (< 50)
    assert out[80, 180] < 50


def test_diagram_cv_detects_right_triangle_and_solves(client):
    # Draw a clean right triangle on a white 400x300 canvas
    img = np.full((300, 400, 3), 255, dtype=np.uint8)
    pts = np.array([[80, 230], [80, 80], [280, 230]], np.int32).reshape((-1, 1, 2))
    cv2.polylines(img, [pts], isClosed=True, color=(0, 0, 0), thickness=4)
    ok, buf = cv2.imencode(".png", img)
    assert ok

    # Direct module check with hint text
    res = diagram_cv.analyze_diagram(buf.tobytes(), hint_text="AB = 3, BC = 4")
    assert res["primary_shape"] == "right_triangle"
    assert res["extracted_numbers"] == ["3", "4"]
    assert res["solved"] is True
    assert any(d in str(res["solve_result"]["answer"]) for d in ("5", "৫"))

    # HTTP endpoint check
    reg = client.post("/auth/register", json={"phone": "01899000001", "pin": "1234", "name": "Dia Student"})
    assert reg.status_code == 201
    tok = reg.json()["token"]
    resp = client.post(
        "/ask/diagram",
        headers=_h(tok),
        files={"file": ("tri.png", buf.tobytes(), "image/png")},
        data={"hint": "লম্ব 6 এবং ভূমি 8"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["primary_shape"] == "right_triangle"
    assert body["solved"] is True
    assert any(d in str(body["solve_result"]["answer"]) for d in ("10", "১০"))


def test_theory_cq_rubric_grader_and_endpoint(client):
    rubric = [
        {"point": "সমান্তরাল সংযোগে বিভব পার্থক্য সমান থাকে", "keywords": ["সমান্তরাল", "বিভব", "সমান"], "marks": 1.0},
        {"point": "প্রতিটি রোধের মধ্য দিয়ে ভিন্ন প্রবাহ চলে", "keywords": ["প্রবাহ", "ভিন্ন"], "marks": 1.0},
    ]
    full = theory_grader.grade_theory_answer(
        "সমান্তরাল সংযোগে প্রতিটি রোধের দুই প্রান্তে বিভব পার্থক্য সমান থাকে এবং আলাদা প্রবাহ প্রবাহিত হয়।",
        rubric=rubric,
        max_marks=2.0,
    )
    assert full["suggested_marks"] == 2.0
    assert len(full["matched_concepts"]) == 2
    assert full["missing_concepts"] == []

    partial = theory_grader.grade_theory_answer(
        "parallel সংযোগে voltage একই থাকে।",
        rubric=rubric,
        max_marks=2.0,
    )
    assert 0.5 <= partial["suggested_marks"] <= 1.5
    assert len(partial["matched_concepts"]) == 1
    assert len(partial["missing_concepts"]) == 1

    # Endpoint check as teacher
    t_reg = client.post(
        "/teacher/register",
        json={"name": "Rubric Teacher", "phone": "01899000002", "pin": "1234", "subjects": ["physics"]},
    )
    assert t_reg.status_code == 201
    t_tok = t_reg.json()["token"]
    r = client.post(
        "/teacher/cq/auto-suggest",
        headers=_h(t_tok),
        json={"answer_text": "জারণ বিক্রিয়ায় ইলেকট্রন ত্যাগ ঘটে।", "model_answer": "জারণ হলো ইলেকট্রন ত্যাগ এবং বিজারণ হলো ইলেকট্রন গ্রহণ।", "max_marks": 2.0},
    )
    assert r.status_code == 200, r.text
    assert r.json()["suggested_marks"] > 0


def test_personalized_mistake_explanation_and_endpoint(client):
    q = topic_bank.PAR[0]  # 6 ohm and 3 ohm in parallel -> correct=1 (2 ohm), 0=concept (9 ohm), 3=calculation (0.5 ohm)
    concept_exp = intervention_engine.personalized_explanation(q, chosen_index=0, student_history={"repeated": 3}, lang="bn")
    assert concept_exp["mistake_kind"] == "concept"
    assert concept_exp["is_correct"] is False
    assert "3 বার" in concept_exp["explanation_bn"]

    calc_exp = intervention_engine.personalized_explanation(q, chosen_index=3, lang="en")
    assert calc_exp["mistake_kind"] == "calculation"
    assert "arithmetic" in calc_exp["explanation_en"].lower()

    reg = client.post("/auth/register", json={"phone": "01899000003", "pin": "1234", "name": "Exp Student"})
    assert reg.status_code == 201
    tok = reg.json()["token"]
    r = client.post(
        "/explain/mistake",
        headers=_h(tok),
        json={"question": q, "chosen_index": 0, "student_history": {"mastery": 30}, "lang": "bn"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["mistake_kind"] == "concept"


def test_teacher_recommendations_and_class_analysis_flow(client):
    # Register teacher and 2 students, connect them, run an exam where both struggle on parallel resistance
    t_reg = client.post(
        "/teacher/register",
        json={"name": "BKT Teacher", "phone": "01899000004", "pin": "1234", "subjects": ["physics"]},
    )
    assert t_reg.status_code == 201
    t_tok = t_reg.json()["token"]

    stu_tokens = []
    stu_ids = []
    for i, phone in enumerate(("01899000005", "01899000006")):
        s_reg = client.post("/auth/register", json={"phone": phone, "pin": "1234", "name": f"Stu {i+1}"})
        assert s_reg.status_code == 201
        s_tok = s_reg.json()["token"]
        stu_tokens.append(s_tok)
        stu_ids.append(s_reg.json()["user"]["id"])
        s_code = client.get("/student/teachers", headers=_h(s_tok)).json()["student_code"]
        inv = client.post("/teacher/invite-student", headers=_h(t_tok), json={"student_code": s_code, "subjects": ["physics"]})
        assert inv.status_code == 201, inv.text
        conn_id = inv.json()["connection_id"]
        acc = client.post(
            f"/student/teachers/connections/{conn_id}/decide",
            headers=_h(s_tok),
            json={"accept": True},
        )
        assert acc.status_code == 200

    # Create and publish an exam with 4 parallel resistance MCQs
    qs = [dict(q) for q in topic_bank.PAR[:4]]
    ex = client.post(
        "/teacher/exams",
        headers=_h(t_tok),
        json={
            "title": "Parallel Circuit Check",
            "subject": "physics",
            "exam_type": "mcq",
            "duration_minutes": 15,
            "student_ids": stu_ids,
            "questions": qs,
            "publish": True,
        },
    )
    assert ex.status_code == 201, ex.text
    exam_id = ex.json()["id"]

    # Both students start sitting, save option 0 (concept distractor) on all 4 questions, and submit
    for s_tok in stu_tokens:
        sit = client.post(f"/student/teacher-exams/{exam_id}/start", headers=_h(s_tok))
        assert sit.status_code == 200, sit.text
        sid = sit.json()["sitting_id"]
        put = client.put(
            f"/student/teacher-sittings/{sid}/answers",
            headers=_h(s_tok),
            json={"answers": {"0": 0, "1": 0, "2": 0, "3": 0}},
        )
        assert put.status_code == 200, put.text
        sub = client.post(f"/student/teacher-sittings/{sid}/submit", headers=_h(s_tok))
        assert sub.status_code == 200, sub.text

    # 1. Teacher Recommendations (BKT)
    recs_res = client.get("/teacher/recommendations", headers=_h(t_tok))
    assert recs_res.status_code == 200, recs_res.text
    recs = recs_res.json()["recommendations"]
    assert len(recs) == 2
    assert recs[0]["board"]["no"] == 11 and recs[0]["board_priority"] > 0
    assert recs[0]["topic"] == "রোধের সমবায়"
    assert recs[0]["action"] in ("individual_consultation", "concept_review")
    assert len(recs[0]["suggested_questions"]) >= 1

    # 2. Whole-Class Analysis
    ca_res = client.get("/teacher/class-analysis", headers=_h(t_tok))
    assert ca_res.status_code == 200, ca_res.text
    ca = ca_res.json()
    assert ca["total_students"] == 2
    assert len(ca["topics"]) >= 1
    top = ca["topics"][0]
    assert top["topic"] == "রোধের সমবায়"
    assert top["struggling_pct"] == 100.0
    assert top["dominant_mistake"] == "concept"
    assert "১৫ মিনিট" in top["teaching_adjustment_bn"]
