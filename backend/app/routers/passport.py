"""Learning Passport endpoints: the student's own cross-environment view, and a consent-gated view for a
connected private teacher. See app/passport.py for the rules."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import passport
from ..auth import current_user
from ..db import get_db
from ..models import User
from ..teacher_models import TeacherProfile
from .teacher_auth import _audit, require_teacher
from .teacher_support import _require_connected_student

router = APIRouter(tags=["learning passport"])


@router.get("/student/learning-passport")
def my_learning_passport(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return passport.for_student(db, user.id)


@router.get("/teacher/students/{student_id}/connected-gaps")
def connected_gaps(student_id: int, ctx: tuple[User, TeacherProfile] = Depends(require_teacher), db: Session = Depends(get_db)):
    user, _ = ctx
    conn = _require_connected_student(db, user.id, student_id)
    out = passport.for_private_teacher(db, user.id, conn)
    if out['consent']['institutional_results']:
        _audit(db, user.id, "viewed_connected_gaps", "user", student_id, {"subjects": out['consent']['subjects']})
        db.commit()
    return out
