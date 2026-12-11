from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import planner
from ..auth import current_user
from ..config import settings
from ..db import get_db
from ..models import Plan, Question, User
from ..services import public_question, recent_mistakes, topics_with_mastery

router = APIRouter(tags=["plan"])


@router.get("/mastery")
def mastery(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return {"topics": topics_with_mastery(db, user)}


@router.get("/plan/today")
def today(refresh: bool = False, user: User = Depends(current_user), db: Session = Depends(get_db)):
    d = date.today()
    plan = db.scalar(select(Plan).where(Plan.user_id == user.id, Plan.date == d.isoformat()))
    if plan is None or refresh:
        items = planner.build(topics_with_mastery(db, user), recent_mistakes(db, user), settings.plan_minutes,
                              planner.days_until(user.exam_date, d))
        if plan is None:
            plan = Plan(user_id=user.id, date=d.isoformat(), items=items)
            db.add(plan)
        else:
            plan.items = items
        db.commit()
    return {"date": plan.date, "total_minutes": sum(i["minutes"] for i in plan.items),
            "days_to_exam": planner.days_until(user.exam_date, d), "items": plan.items}


@router.get("/plan/today/{index}/questions")
def item_questions(index: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    plan = db.scalar(select(Plan).where(Plan.user_id == user.id, Plan.date == date.today().isoformat()))
    if plan is None or not 0 <= index < len(plan.items):
        raise HTTPException(404, "Plan item not found")
    item = plan.items[index]
    if item["kind"] == "review":
        qs = [db.get(Question, qid) for qid in item["question_ids"]]
    else:
        qs = list(db.scalars(select(Question).where(Question.topic_id == item["topic_id"])))[: item["questions"]]
    return {"item": item, "questions": [public_question(q, user.language) for q in qs if q]}


@router.post("/plan/today/{index}/complete")
def complete(index: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    plan = db.scalar(select(Plan).where(Plan.user_id == user.id, Plan.date == date.today().isoformat()))
    if plan is None or not 0 <= index < len(plan.items):
        raise HTTPException(404, "Plan item not found")
    items = [dict(i) for i in plan.items]
    items[index]["done"] = True
    plan.items = items
    db.commit()
    return {"items": items, "all_done": all(i["done"] for i in items)}
