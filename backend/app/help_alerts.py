"""স্মার্ট সতর্কতা: which student needs the teacher's help most, in which topic, and why.

Computed by Bondhu's own engine from the institution's real answers (app/weakness.py and the BKT update in
app/intervention_engine.py). No language model, no external call: student names never leave this server.
Every point of the need score has a plain Bangla reason and the answers behind it, so a teacher can check it.

Signals and points (one student, one topic; the topic with the most points is the student's headline):
    weak topic          mastery < 50 % with at least 3 answers:   40 + (50 - mastery)      e.g. 0 %  -> 90
    needs practice      mastery 50-74 % with at least 3 answers:   (75 - mastery) // 2
    several wrong now   2+ questions of this topic wrong or skipped in the latest exam:  +10
    repeated mistake    the same question type wrong in 2+ different exams: +15 each
    same mistake kind   one kind of mistake (concept, calculation, unit, reading) 2+ times: +5 each
    asked for help      an open "শিক্ষকের সাহায্য চাই" request on this topic: +10
  per student and subject:
    score drop          latest exam 20+ points below the average of the earlier ones: +20
  per student:
    missed exams        a section exam that closed in the last 21 days with no sitting: +15 each (max 30)

A student is listed from 25 points. Level: 70+ urgent (জরুরি), 45+ high (বেশি দরকার), else watch (নজরে রাখুন).
Equal scores: the most recent answers first, so a fresh exam result shows at the top.

A teacher sees only the students of their own sections, and only the subjects they teach there
(an admin sees every section and subject). Alerts are sent to the teacher of that subject in the student's
section, the same routing as a help request; with no such teacher the institution admin gets it.
"""
from __future__ import annotations

import logging
import time
from collections import defaultdict

from sqlalchemy import select

from . import weakness
from .academic_models import HelpAlert, HelpRequest, Notification
from .alert_wording import LEVEL_BN, bn, compose
from .campus_models import CampusExam, CampusSection, CampusSitting, Enrollment, SectionTeacher
from .intervention_engine import bkt_update
from .models import User

log = logging.getLogger(__name__)

LIST_FROM, URGENT, HIGH = 25, 70, 45
DROP_POINTS, DROP_MIN = 20, 20
MISSED_DAYS, MISSED_POINTS, MISSED_MAX = 21, 15, 30
OPEN_REQUEST = ('new', 'viewed', 'in_progress', 'consultation_scheduled', 'awaiting_student', 'reassessment_required')
WRONG = ('incorrect', 'unanswered', 'partial')
ENGINE_LABEL = 'স্বয়ংক্রিয় স্মার্ট সতর্কতা: পরীক্ষার উত্তর থেকে Bondhu ইঞ্জিনের হিসাব, AI-এর লেখা নয়'


def level_of(score: int) -> str:
    return 'urgent' if score >= URGENT else 'high' if score >= HIGH else 'watch'


def _src(x) -> tuple:
    return (x['source'], x.get('exam_id'), x.get('assignment_id'))


def _q_label(x) -> str:
    return f"প্রশ্ন {bn(x['index'] + 1)}" + (f" ({x['part']})" if x.get('part') else '')


def _join_bn(parts: list[str]) -> str:
    return parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' ও ' + parts[-1]


def topic_need(xs: list[dict], open_topics: set) -> dict:
    """Need points of one student in one topic, with reasons and the answers behind them."""
    s = weakness.summarize(xs)
    done = [x for x in xs if x['outcome'] != 'pending']
    score, reasons = 0, []
    m = s['mastery']
    if s['status'] == 'intervention':
        score += 40 + (50 - m)
        reasons.append(dict(code='weak', text=f"দক্ষতা {bn(m)}% ({bn(s['evidence'])}টি উত্তরে)"))
    elif s['status'] == 'practice':
        score += (75 - m) // 2
        reasons.append(dict(code='practice', text=f"দক্ষতা {bn(m)}%, আরও অনুশীলন দরকার"))
    latest = max(done, key=lambda x: x['at']) if done else None
    last = [x for x in done if latest and _src(x) == _src(latest)]
    wrong_last = [x for x in last if x['outcome'] in WRONG]
    wrong_q = sorted({x['index'] for x in wrong_last})
    if len(wrong_q) >= 2:
        score += 10
        mcq = sorted({x['index'] for x in wrong_last if not x.get('part') and x['outcome'] == 'incorrect'})
        skipped = sorted({x['index'] for x in wrong_last if x.get('part') and x['outcome'] == 'unanswered'})
        bits = []
        if mcq:
            bits.append(_join_bn([bn(i + 1) for i in mcq]) + ' নম্বর প্রশ্ন ভুল')
        if skipped:
            bits.append(_join_bn([bn(i + 1) for i in skipped]) + ' নম্বর সৃজনশীলের উত্তর নেই')
        rest = [i for i in wrong_q if i not in mcq and i not in skipped]
        if rest:
            bits.append(_join_bn([bn(i + 1) for i in rest]) + ' নম্বর প্রশ্নে নম্বর কম')
        reasons.append(dict(code='wrong_now', text='সর্বশেষ পরীক্ষায় ' + ', '.join(bits), exam=latest['exam']))
    for qt in s['repeated']:
        score += 15
        reasons.append(dict(code='repeated', text=f'একই ধরনের প্রশ্নে ({qt}) একাধিক পরীক্ষায় ভুল'))
    for kind, n in sorted(s['mistake_kinds'].items(), key=lambda kv: -kv[1]):
        if kind == 'unanswered':
            continue
        score += 5
        reasons.append(dict(code='mistake_' + kind, text=f"{weakness.MISTAKE_LABEL.get(kind, kind)} {bn(n)} বার"))
    if (xs[0]['subject'], xs[0]['topic']) in open_topics:
        score += 10
        reasons.append(dict(code='asked', text='নিজে সাহায্য চেয়েছে (খোলা অনুরোধ)'))
    evidence = [dict(exam=x['exam'], question=x['index'] + 1, part=x.get('part', ''), label=_q_label(x), text=x['text'][:200],
                     outcome=x['outcome'], answer=x.get('answer'), correct_answer=x.get('correct_answer'), mistake=x.get('mistake'),
                     at=x['at'])
                for x in sorted(done, key=lambda x: (-x['at'], x['index'])) if x['outcome'] in WRONG][:8]
    return dict(subject=xs[0]['subject'], chapter=xs[0]['chapter'], topic=xs[0]['topic'], score=score, reasons=reasons,
                mastery=m, status=s['status'], evidence_count=s['evidence'], wrong=s['incorrect'] + s['unanswered'] + s['partial'],
                bkt_pct=round(bkt_update(done) * 100), evidence=evidence, last_at=latest['at'] if latest else 0,
                last_source=_src(latest) if latest else None)


def subject_drop(xs: list[dict]) -> dict | None:
    """Latest exam of one subject far below the earlier ones (two or more exams needed)."""
    tr = [t for t in weakness.trend(xs) if t['mastery'] is not None]
    if len(tr) < 2:
        return None
    before = sum(t['mastery'] for t in tr[:-1]) / (len(tr) - 1)
    if before - tr[-1]['mastery'] < DROP_MIN:
        return None
    return dict(code='drop', text=f"নম্বর কমেছে: আগের গড় {bn(round(before))}% থেকে সর্বশেষ পরীক্ষায় {bn(tr[-1]['mastery'])}%")


def missed_exams(db, campus_id: int, members: dict, now: float) -> dict[int, list[str]]:
    """Students with no sitting at all in a section exam that closed in the last MISSED_DAYS days."""
    out = defaultdict(list)
    exams = list(db.scalars(select(CampusExam).where(CampusExam.campus_id == campus_id, CampusExam.closes_at <= now,
                                                     CampusExam.closes_at >= now - MISSED_DAYS * 86400)))
    for e in exams:
        sat = set(db.scalars(select(CampusSitting.user_id).where(CampusSitting.exam_id == e.id)))
        for uid, m in members.items():
            joined = m.decided_at or m.requested_at or 0
            if uid not in sat and e.opens_at >= joined and (e.section_id == m.section_id if e.section_id else e.classroom == m.classroom):
                out[uid].append(e.title)
    return out


def teacher_subjects(db, campus_id: int, user_id: int) -> dict[int, set[str] | None]:
    """{section_id: subject keys this teacher teaches there}; None = every subject (a row with no subject)."""
    from .routers.academic import subject_key
    out: dict[int, set | None] = {}
    for sec, subj in db.execute(select(SectionTeacher.section_id, SectionTeacher.subject)
                                .join(CampusSection, CampusSection.id == SectionTeacher.section_id)
                                .where(CampusSection.campus_id == campus_id, SectionTeacher.user_id == user_id)):
        key = subject_key(subj)
        if not key:
            out[sec] = None
        elif out.get(sec, set()) is not None:
            out.setdefault(sec, set()).add(key)
    return out


def rank(db, campus_id: int, sections: set[int] | None, subjects: dict | None = None, student_ids: set[int] | None = None,
         now: float | None = None) -> list[dict]:
    """Students who need help, most need first. sections=None: whole institution; subjects: teacher_subjects()
    to keep only the subjects a teacher teaches in each section (None: all subjects)."""
    now = now or time.time()
    members = {m.user_id: m for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == campus_id, Enrollment.status == 'active'))
               if (sections is None or m.section_id in sections) and (student_ids is None or m.user_id in student_ids)}
    if not members:
        return []
    items = [x for x in weakness.collect(db, campus_id, student_ids=set(members), sections=sections)
             if subjects is None or subjects.get(x['section_id'], set()) is None or x['subject'] in subjects.get(x['section_id'], set())]
    open_topics = defaultdict(set)
    for r in db.scalars(select(HelpRequest).where(HelpRequest.campus_id == campus_id, HelpRequest.status.in_(OPEN_REQUEST),
                                                  HelpRequest.student_id.in_(list(members)))):
        open_topics[r.student_id].add((r.subject, r.topic))
    missed = missed_exams(db, campus_id, members, now)
    names = weakness.user_names(db, set(members))
    secs = {s.id: s for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == campus_id))}
    from .routers.campus import label
    per_student = weakness.by(items, 'user_id')
    out = []
    for uid, m in members.items():
        xs = per_student.get((uid,), [])
        topics = [topic_need(ts, open_topics[uid]) for ts in weakness.by(xs, 'subject', 'chapter', 'topic').values()]
        for subj, sx in weakness.by(xs, 'subject').items():
            drop = subject_drop(sx)
            if drop:
                best = max((t for t in topics if t['subject'] == subj[0]), key=lambda t: t['score'])
                best['score'] += DROP_POINTS
                best['reasons'].append(drop)
        topics.sort(key=lambda t: (-t['score'], t['mastery'] if t['mastery'] is not None else 101))
        top = topics[0] if topics and topics[0]['score'] > 0 else None
        student_reasons, extra = [], 0
        if missed.get(uid):
            extra = min(MISSED_MAX, MISSED_POINTS * len(missed[uid]))
            student_reasons.append(dict(code='missed', text=f"শেষ {bn(MISSED_DAYS)} দিনে {bn(len(missed[uid]))}টি পরীক্ষা দেয়নি: "
                                                            + ', '.join(missed[uid][:3])))
        score = (top['score'] if top else 0) + extra
        if score < LIST_FROM:
            continue
        sec = secs.get(m.section_id)
        out.append(dict(student=dict(id=uid, name=names.get(uid, ''), roll=m.roll, section_id=m.section_id,
                                     classroom=label(sec) if sec else m.classroom),
                        score=score, level=level_of(score), level_bn=LEVEL_BN[level_of(score)], top=top,
                        student_reasons=student_reasons,
                        other_topics=[dict(subject=t['subject'], topic=t['topic'], mastery=t['mastery'], score=t['score'])
                                      for t in topics[1:] if t['score'] >= LIST_FROM][:4],
                        last_at=max([t['last_at'] for t in topics] or [0])))
    out.sort(key=lambda r: (-r['score'], -r['last_at'], r['student']['name']))
    return out


def facts(entry: dict) -> dict:
    """What the wording needs, without the student's name (see alert_wording.ai_payload)."""
    t = entry['top'] or dict(subject='', chapter='', topic='', mastery=None, reasons=[])
    return dict(subject=t['subject'], chapter=t['chapter'], topic=t['topic'], mastery=t['mastery'], level=entry['level'],
                reasons=t['reasons'] + entry['student_reasons'])


# ---------------------------------------------------------------- alerts sent after new answers

def on_new_answers(db, campus_id: int, student_id: int, source: str, source_id: int) -> list[HelpAlert]:
    """Called right after an exam sitting or an assignment is submitted. If the new answers put a topic of this
    exam over the line (weak, repeated, a drop), the subject teacher of the student's section gets one alert."""
    from .routers.academic import notify, route_teacher
    from .campus_models import Campus
    c = db.get(Campus, campus_id)
    m = db.scalar(select(Enrollment).where(Enrollment.campus_id == campus_id, Enrollment.user_id == student_id))
    if c is None or m is None or m.status != 'active':
        return []
    name = db.get(User, student_id).name
    key = (source, source_id)
    topics = _fresh_topics(db, campus_id, student_id, key)
    by_teacher: dict[int, list[dict]] = defaultdict(list)
    for t in topics:
        if t['status'] != 'intervention' and not any(r['code'] in ('repeated', 'drop') for r in t['reasons']):
            continue
        teacher_id, _role = route_teacher(db, c, m.section_id, t['subject'])
        by_teacher[teacher_id].append(t)
    made = []
    for teacher_id, ts in by_teacher.items():
        ts.sort(key=lambda t: -t['score'])
        if db.scalar(select(HelpAlert.id).where(HelpAlert.teacher_id == teacher_id, HelpAlert.student_id == student_id,
                                                HelpAlert.source == source, HelpAlert.source_id == source_id)):
            continue
        t = ts[0]
        score = t['score']
        entry = dict(top=t, score=score, level=level_of(score), student_reasons=[])
        f = facts(entry)
        title, body, wording = compose(f, name)
        others = [dict(subject=o['subject'], topic=o['topic'], mastery=o['mastery']) for o in ts[1:4]]
        if others:
            body = (body + ' · আরও দুর্বল: ' + ', '.join(o['topic'] for o in others))[:600]
        a = HelpAlert(campus_id=campus_id, teacher_id=teacher_id, student_id=student_id, section_id=m.section_id, subject=t['subject'],
                      chapter=t['chapter'], topic=t['topic'], score=score, level=level_of(score), title=title, body=body,
                      reasons=f['reasons'], evidence=t['evidence'], other_topics=others, source=source, source_id=source_id,
                      wording=wording, status='open', created_at=time.time())
        db.add(a)
        db.flush()
        notify(db, teacher_id, campus_id, 'help_alert', 'স্মার্ট সতর্কতা: ' + title, body, 'help_alert', a.id)
        made.append(a)
    return made


def _fresh_topics(db, campus_id: int, student_id: int, key: tuple) -> list[dict]:
    """Need of every topic the new sitting / assignment touched, computed over all the student's answers."""
    m = db.scalar(select(Enrollment).where(Enrollment.campus_id == campus_id, Enrollment.user_id == student_id))
    xs = weakness.collect(db, campus_id, student_ids={student_id})
    if key[0] == 'exam':
        touched = {(x['subject'], x['chapter'], x['topic']) for x in xs if x['source'] == 'exam' and x.get('sitting_id') == key[1]}
    else:
        touched = {(x['subject'], x['chapter'], x['topic']) for x in xs if x.get('assignment_id') == key[1]}
    open_topics = {(r.subject, r.topic) for r in db.scalars(select(HelpRequest).where(
        HelpRequest.campus_id == campus_id, HelpRequest.student_id == student_id, HelpRequest.status.in_(OPEN_REQUEST)))}
    groups = weakness.by(xs, 'subject', 'chapter', 'topic')
    out = [topic_need(groups[k], open_topics) for k in touched if k in groups]
    for subj, sx in weakness.by(xs, 'subject').items():
        drop = subject_drop(sx)
        cand = [t for t in out if t['subject'] == subj[0]]
        if drop and cand:
            best = max(cand, key=lambda t: t['score'])
            best['score'] += DROP_POINTS
            best['reasons'].append(drop)
    return out


def safe_on_new_answers(db, campus_id, student_id, source, source_id) -> None:
    """Never let an alert problem break a student's submission."""
    try:
        on_new_answers(db, campus_id, student_id, source, source_id)
        db.commit()
    except Exception:   # noqa: BLE001 - the submission is already saved; the alert is best effort
        db.rollback()
        log.exception('help alert after %s %s failed', source, source_id)


# ---------------------------------------------------------------- who may see an alert

def visible(db, a: HelpAlert, user: User) -> bool:
    """The alert's own teacher (while still teaching the student's section) or the institution admin."""
    from .campus_models import Campus
    from .routers.campus import allowed_sections, role_in
    c = db.get(Campus, a.campus_id)
    role = role_in(db, c, user) if c else None
    if role is None:
        return False
    if role == 'admin':
        return True
    if a.teacher_id != user.id:
        return False
    m = db.scalar(select(Enrollment).where(Enrollment.campus_id == a.campus_id, Enrollment.user_id == a.student_id))
    if m is None or m.status != 'active':
        return False
    allowed = allowed_sections(db, c, user, role)
    return m.section_id in allowed


def hidden_alert_ids(db, user: User) -> set[int]:
    """help_alert notifications of this user that they may no longer open (e.g. removed from the section)."""
    ids = list(db.scalars(select(Notification.ref_id).where(Notification.user_id == user.id, Notification.ref_type == 'help_alert')))
    if not ids:
        return set()
    alerts = {a.id: a for a in db.scalars(select(HelpAlert).where(HelpAlert.id.in_(ids)))}
    return {i for i in ids if i not in alerts or not visible(db, alerts[i], user)}
