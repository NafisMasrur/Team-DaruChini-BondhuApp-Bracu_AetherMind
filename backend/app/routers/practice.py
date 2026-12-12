"""Practice: hint on the first wrong try, the answer and the likely mistake on the second."""
import random

import sympy as sp

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import mathcheck
from ..auth import current_user
from ..db import get_db
from ..models import Question, User
from ..schemas import PracticeAnswerIn, StepsIn
from ..services import is_correct, record

router = APIRouter(prefix="/practice", tags=["practice"])


@router.get("/variation/{question_id}")
def variation(question_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if q is None:
        raise HTTPException(404, "Question not found")
    if not q.template:
        raise HTTPException(400, "This question has no number template")
    v = mathcheck.make_variation(q.template, seed=random.randrange(1 << 30))
    text = v["text_bn"] if user.language == "bn" else v["text_en"]
    # The answer is not sent; the client sends the params back and the server recomputes it.
    return {"id": q.id, "topic_id": q.topic_id, "type": "numeric", "text": text, "text_bn": v["text_bn"],
            "text_en": v["text_en"], "variation_params": v["params"], "unit": v["unit"]}


def _expected(q: Question, params: dict | None) -> str:
    if params and q.template:
        if set(params) != set(q.template["params"]):
            raise HTTPException(400, "Variation parameters don't match this question")
        expr = mathcheck.safe_parse(q.template["expr"], variables=tuple(params))
        return str(round(float(expr.subs({sp.Symbol(k): float(v) for k, v in params.items()}).evalf()), 2))
    return q.answer


@router.post("/answer")
def answer(body: PracticeAnswerIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = db.get(Question, body.question_id)
    if q is None:
        raise HTTPException(404, "Question not found")
    expected = _expected(q, body.variation_params)
    correct = (not body.dont_know) and is_correct(q, body.answer, expected)
    qid = q.id + (":var" if body.variation_params else "")
    lang = user.language
    # Only the final try counts for mastery, so a hint doesn't punish the student twice.
    final_try = correct or body.attempt_no >= 2 or body.dont_know
    before = after = None
    if final_try:
        before, after = record(db, user, q, body.answer, correct, body.dont_know, body.seconds, "practice",
                               hint_used=body.attempt_no >= 2, question_id=qid)
    resp = {"correct": correct, "mastery_before": before, "mastery_after": after}
    if correct:
        return {**resp, "message": "ঠিক হয়েছে! 🎉" if lang == "bn" else "Correct!", "next": "continue"}
    if not final_try:
        return {**resp, "hint": q.hint_bn if lang == "bn" else q.hint_en, "next": "try_again"}
    out = {**resp, "answer": expected, "next": "continue"}
    if q.qtype != "mcq":
        problem_en = q.text_en
        if body.variation_params and q.template:
            problem_en = q.template["text_en"].format(**{k: mathcheck._fmt(float(v)) for k, v in body.variation_params.items()})
        sol = mathcheck.solve(problem_en)
        if sol:
            out["steps"] = sol.steps_bn if lang == "bn" else sol.steps_en
            check = mathcheck.check_steps(sol, body.steps or [body.answer])
            out["mistake"] = check["reason_bn"] if lang == "bn" else check["reason_en"]
    out["message"] = "চিন্তা নেই, এটা আবার আসবে।" if lang == "bn" else "No worries, this will come back in your review."
    return out


@router.post("/check-steps")
def check_steps(body: StepsIn, user: User = Depends(current_user)):
    sol = mathcheck.solve(body.problem)
    if sol is None:
        raise HTTPException(422, "Bondhu can't solve this problem type yet")
    result = mathcheck.check_steps(sol, body.steps)
    return {**result, "correct_answer": sol.answer_text(user.language),
            "correct_steps": sol.steps_bn if user.language == "bn" else sol.steps_en}
