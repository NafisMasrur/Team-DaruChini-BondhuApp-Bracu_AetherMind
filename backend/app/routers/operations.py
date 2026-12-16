"""Aggregate operating figures only. Disabled until the operator configures a key."""
import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..campus_models import Campus, Enrollment
from ..db import get_db
from ..meter import AIUse
from ..models import User
from ..teacher_models import TeacherProfile, TeacherStudentConnection

router = APIRouter(tags=["operations"])


@router.get("/operations/summary")
def summary(x_operator_key: str = Header(default=""), db: Session = Depends(get_db)):
    key = os.environ.get("BONDHU_OPERATOR_KEY", "")
    if len(key) < 32 or not secrets.compare_digest(key.encode(), x_operator_key.encode()):
        raise HTTPException(403, "Operator access required")
    students = select(Enrollment.user_id).where(Enrollment.status == "active").union(
        select(TeacherStudentConnection.student_id).where(TeacherStudentConnection.status == "active"))
    plans = dict(db.execute(select(User.plan, func.count()).where(User.id.in_(students)).group_by(User.plan)).all())
    teachers = dict(db.execute(select(TeacherProfile.plan, func.count()).group_by(TeacherProfile.plan)).all())
    usage = db.execute(select(
        AIUse.period, func.count(), func.sum(AIUse.calls), func.sum(AIUse.tokens),
        func.count(AIUse.cost_bdt), func.sum(AIUse.cost_bdt), func.count(func.distinct(AIUse.user_id))
    ).where(AIUse.calls > 0).group_by(AIUse.period).order_by(AIUse.period.desc()))
    return dict(campuses=db.scalar(select(func.count(Campus.id))),
                seats=db.scalar(select(func.count()).select_from(Enrollment).where(Enrollment.status == "active")),
                students=plans, teachers=teachers,
                usage=[dict(period=p, requests=n, calls=c, tokens=t, users=u,
                            cost_bdt=cost if priced == n else None, unpriced=n-priced)
                       for p, n, c, t, priced, cost, u in usage])
