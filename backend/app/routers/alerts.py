"""স্মার্ট সতর্কতা for teachers and admins: the ranked "who needs help most" list and one alert's detail.
The numbers come from app/help_alerts.py (Bondhu's engine); nothing here calls an AI or any outside service."""
import time

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import help_alerts
from ..academic_models import HelpAlert, Notification
from ..alert_wording import LEVEL_BN
from ..auth import current_user
from ..db import get_db
from ..models import User
from .campus import allowed_sections, check_section, staff_campus

router = APIRouter(prefix='/campus', tags=['smart-alerts'])
FRESH = 3 * 86400


def alert_view(db, a: HelpAlert) -> dict:
    st = db.get(User, a.student_id)
    return dict(id=a.id, campus_id=a.campus_id, student=dict(id=a.student_id, name=st.name if st else ''), section_id=a.section_id,
                subject=a.subject, chapter=a.chapter, topic=a.topic, score=a.score, level=a.level, level_bn=LEVEL_BN.get(a.level, a.level),
                title=a.title, body=a.body, reasons=a.reasons, evidence=a.evidence, other_topics=a.other_topics, source=a.source,
                wording=a.wording, status=a.status, created_at=a.created_at, label=help_alerts.ENGINE_LABEL)


@router.get('/{campus_id}/help-alerts')
def ranked(campus_id: int, section_id: int | None = None, limit: int = Query(10, ge=1, le=100),
           user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Students of this person's sections who need help, most need first, each with reasons and evidence."""
    c, role = staff_campus(db, campus_id, user)
    allowed = allowed_sections(db, c, user, role)
    if section_id is not None:
        check_section(allowed, section_id)
        allowed = {section_id}
    subjects = None if role == 'admin' else help_alerts.teacher_subjects(db, c.id, user.id)
    rows = help_alerts.rank(db, c.id, allowed, subjects)
    q = select(HelpAlert).where(HelpAlert.campus_id == c.id, HelpAlert.status == 'open')
    if role != 'admin':
        q = q.where(HelpAlert.teacher_id == user.id)
    latest = {}
    for a in db.scalars(q.order_by(HelpAlert.created_at)):
        if help_alerts.visible(db, a, user):
            latest[a.student_id] = a
    now = time.time()
    for r in rows:
        a = latest.get(r['student']['id'])
        r['alert'] = dict(id=a.id, created_at=a.created_at, topic=a.topic, fresh=now - a.created_at < FRESH) if a else None
    # an alert from an exam submitted in the last 3 days is pinned on top, newest first; the rest stay in need order
    rows.sort(key=lambda r: -(r['alert']['created_at'] if r['alert'] and r['alert']['fresh'] else 0))
    return dict(role=role, label=help_alerts.ENGINE_LABEL, generated_at=time.time(), total=len(rows), students=rows[:limit],
                rules=dict(list_from=help_alerts.LIST_FROM, urgent=help_alerts.URGENT, high=help_alerts.HIGH))


def _alert(db, aid: int, user: User) -> HelpAlert:
    a = db.get(HelpAlert, aid)
    if a is None or not help_alerts.visible(db, a, user):
        raise HTTPException(404, 'Alert not found')
    return a


@router.get('/help-alerts/{aid}')
def detail(aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return alert_view(db, _alert(db, aid, user))


@router.post('/help-alerts/{aid}/done')
def done(aid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = _alert(db, aid, user)
    a.status, a.done_at = 'done', time.time()
    for n in db.scalars(select(Notification).where(Notification.user_id == user.id, Notification.ref_type == 'help_alert',
                                                   Notification.ref_id == a.id, Notification.read_at.is_(None))):
        n.read_at = time.time()
    db.commit()
    return alert_view(db, a)
