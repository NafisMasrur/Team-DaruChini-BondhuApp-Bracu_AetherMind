"""Direct access to the problem-type library: list the types, solve a problem, check a student's steps."""
from fastapi import APIRouter, Depends, HTTPException

from .. import solvers
from ..auth import current_user
from ..mathcheck import close_enough, number_from
from ..models import User
from ..schemas import StepsIn

router = APIRouter(prefix="/math", tags=["math"])


@router.get("/types")
def types(subject: str | None = None):
    """All problem types, or one subject's: math, physics or chemistry."""
    if subject:
        return {"subject": subject, "book": solvers.BOOKS.get(subject), "types": solvers.catalogue(subject)}
    return {"book": solvers.BOOK, "types": solvers.catalogue()}


@router.post("/solve")
def solve(body: dict, user: User = Depends(current_user)):
    text = str(body.get("text", ""))[:1000]
    res = solvers.solve(text)
    if res is None:
        raise HTTPException(422, "Bondhu doesn't recognise this problem type yet")
    s = solvers.REGISTRY[res.type_id]
    return {"type": res.type_id, "subject": s.subject, "chapter": s.chapter,
            "chapter_name": solvers.chapter_name(s.subject, s.chapter, user.language),
            **res.to_dict(user.language)}


@router.post("/check-steps")
def check_steps(body: StepsIn, user: User = Depends(current_user)):
    """Find the first typed step whose number doesn't appear in a correct solution path."""
    res = solvers.solve(body.problem)
    if res is None:
        raise HTTPException(422, "Bondhu doesn't recognise this problem type yet")
    lang = user.language
    final = next((number_from(s.split("=")[-1]) for s in reversed(body.steps) if number_from(s.split("=")[-1]) is not None), None)
    target = res.value if isinstance(res.value, (int, float)) else None
    try:
        target = float(target) if target is not None else float(res.value[0]) if isinstance(res.value, list) and res.value else None
    except (TypeError, ValueError):
        target = None
    ok = final is not None and target is not None and close_enough(final, target)
    return {"ok": ok, "your_value": final, "correct_answer": res.answer_bn if lang == "bn" else res.answer_en,
            "message": ("সব ঠিক আছে!" if ok else "উত্তর মিলছে না। নিচের ধাপগুলোর সাথে মিলিয়ে দেখো।") if lang == "bn" else
                       ("All correct!" if ok else "That doesn't match. Compare with the steps below."),
            "correct_steps": res.to_dict(lang)["steps"]}
