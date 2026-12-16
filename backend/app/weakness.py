"""Topic-wise weakness detection from real answers.

Every piece of evidence is one answered (or skipped) question, or one CQ subpart, from an institution exam,
a reassessment or assigned practice. Nothing here guesses: a topic is called weak only with enough answers
behind it, the counts are always shown next to the label, and an error is called a "calculation" or
"concept" mistake only when the wrong option the student picked was written to catch exactly that mistake
(the question's `distractors` metadata), never from a guess about why.

    status        what it means                                        heatmap colour
    strong        mastery >= 75 % with enough evidence                 green
    practice      mastery 50-74 %                                      yellow
    intervention  mastery < 50 %                                       red
    insufficient  fewer than MIN_EVIDENCE answers: no verdict yet      grey
"""
import time
from collections import defaultdict

from sqlalchemy import select

from .academic_models import Assignment, CqAnswer
from .campus_models import CampusExam, CampusSitting, Enrollment
from .models import User

MIN_EVIDENCE = 3
STRONG, PRACTICE = 75, 50
MISTAKE_LABEL = {'concept': 'ধারণাগত ভুল', 'calculation': 'হিসাবের ভুল', 'unit': 'এককের ভুল', 'reading': 'প্রশ্ন বুঝতে ভুল',
                 'unanswered': 'উত্তর দেয়নি'}


def status_of(mastery: int | None, n: int) -> str:
    if n < MIN_EVIDENCE or mastery is None:
        return 'insufficient'
    return 'strong' if mastery >= STRONG else 'practice' if mastery >= PRACTICE else 'intervention'


def confidence_of(n: int, exams: int) -> str:
    if n < MIN_EVIDENCE:
        return 'low'
    if n >= 8 and exams >= 2:
        return 'high'
    return 'medium' if n >= 5 else 'low'


def _q_items(q: dict, i: int, answers: dict, result_row: dict | None, cq: dict) -> list[dict]:
    """The evidence pieces of one question: one for an MCQ, one per subpart for a CQ."""
    base = dict(level=q.get('level'), chapter_no=q.get('chapter_no'), subject=q.get('subject', ''), chapter=q.get('chapter', '') or q.get('topic', ''), topic=q.get('topic', ''),
                subtopic=q.get('subtopic', ''), question_type=q.get('question_type', ''), index=i,
                difficulty=q.get('difficulty', ''), kind=q.get('kind', 'mcq'))
    if q.get('kind') == 'cq':
        out = []
        for p in q.get('parts', []):
            a = cq.get((i, p['label']))
            written = bool(a and a.text.strip())
            marks = a.teacher_marks if a else None
            if not written:
                outcome, got = 'unanswered', 0.0
            elif marks is None:
                outcome, got = 'pending', None
            else:
                got = float(marks)
                outcome = 'correct' if got >= p['marks'] else 'partial' if got > 0 else 'incorrect'
            out.append(dict(base, part=p['label'], topic=p.get('topic') or base['topic'], max_marks=float(p['marks']),
                            marks=got, outcome=outcome, mistake=None if outcome != 'unanswered' else 'unanswered',
                            answer=a.text if a else '', text=p['text']))
        return out
    chosen = answers.get(str(i))
    max_marks = float(q.get('marks', 1))
    if chosen is None:
        outcome, got, mistake = 'unanswered', 0.0, 'unanswered'
    elif chosen == q.get('correct'):
        outcome, got, mistake = 'correct', max_marks, None
    else:
        outcome, got = 'incorrect', 0.0
        mistake = (q.get('distractors') or {}).get(str(chosen))
    opts = q.get('options') or []
    return [dict(base, part='', max_marks=max_marks, marks=got, outcome=outcome, mistake=mistake, text=q.get('text', ''),
                 answer=opts[chosen] if chosen is not None and chosen < len(opts) else None,
                 correct_answer=opts[q['correct']] if opts else None)]


def collect(db, campus_id: int, student_ids: set[int] | None = None, sections: set[int] | None = None,
            exam_id: int | None = None, since: float | None = None, until: float | None = None,
            include_assignments: bool = True) -> list[dict]:
    """All evidence pieces in one institution, oldest first. sections=None means every section."""
    members = {m.user_id: m for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == campus_id, Enrollment.status == 'active'))}
    names = {}
    q = select(CampusSitting, CampusExam).join(CampusExam, CampusExam.id == CampusSitting.exam_id) \
        .where(CampusExam.campus_id == campus_id, CampusSitting.submitted_at.is_not(None))
    if student_ids is not None:
        q = q.where(CampusSitting.user_id.in_(student_ids))
    if exam_id is not None:
        q = q.where(CampusExam.id == exam_id)
    rows = list(db.execute(q))
    sitting_ids = [s.id for s, _ in rows]
    cq = defaultdict(dict)
    if sitting_ids:
        for a in db.scalars(select(CqAnswer).where(CqAnswer.sitting_id.in_(sitting_ids))):
            cq[a.sitting_id][(a.question_index, a.part)] = a
    out = []
    for s, e in rows:
        m = members.get(s.user_id)
        if m is None or (sections is not None and m.section_id not in sections):
            continue
        at = s.submitted_at
        if (since and at < since) or (until and at > until):
            continue
        for i, qq in enumerate(e.questions):
            for item in _q_items(qq, i, s.answers or {}, None, cq[s.id]):
                item.update(user_id=s.user_id, section_id=m.section_id, source='exam', exam_id=e.id, exam=e.title,
                            sitting_id=s.id, at=at)
                out.append(item)
    if include_assignments and exam_id is None:
        aq = select(Assignment).where(Assignment.campus_id == campus_id, Assignment.status == 'submitted')
        if student_ids is not None:
            aq = aq.where(Assignment.student_id.in_(student_ids))
        for a in db.scalars(aq):
            m = members.get(a.student_id)
            if m is None or (sections is not None and m.section_id not in sections):
                continue
            if (since and a.submitted_at < since) or (until and a.submitted_at > until):
                continue
            for i, qq in enumerate(a.questions):
                for item in _q_items(qq, i, a.answers or {}, None, {}):
                    item.update(user_id=a.student_id, section_id=m.section_id, source=a.kind, exam_id=None,
                                exam=a.title, assignment_id=a.id, at=a.submitted_at)
                    out.append(item)
    out.sort(key=lambda x: x['at'])
    return out


def summarize(items: list[dict]) -> dict:
    """Counts, mastery and verdict for one group of evidence (pending CQ parts are left out until marked)."""
    done = [x for x in items if x['outcome'] != 'pending']
    n = len(done)
    got = sum(x['marks'] or 0 for x in done)
    mx = sum(x['max_marks'] for x in done)
    mastery = round(got / mx * 100) if mx else None
    exams = len({(x['source'], x.get('exam_id'), x.get('assignment_id')) for x in done})
    counts = {k: sum(1 for x in done if x['outcome'] == k) for k in ('correct', 'incorrect', 'partial', 'unanswered')}
    mistakes = defaultdict(int)
    for x in done:
        if x['mistake']:
            mistakes[x['mistake']] += 1
    # a kind of mistake is named only when it happened at least twice
    kinds = {k: v for k, v in mistakes.items() if v >= 2}
    # the same question type answered wrongly in two or more different exams
    wrong_by_type = defaultdict(set)
    for x in done:
        if x['outcome'] in ('incorrect', 'unanswered'):
            wrong_by_type[x['question_type']].add((x['source'], x.get('exam_id'), x.get('assignment_id')))
    repeated = sorted(t for t, ex in wrong_by_type.items() if len(ex) >= 2)
    return dict(evidence=n, pending=len(items) - n, exams=exams, mastery=mastery, marks=round(got, 1), max_marks=round(mx, 1),
                status=status_of(mastery, n), confidence=confidence_of(n, exams), mistake_kinds=kinds,
                repeated=repeated, **counts)


def by(items: list[dict], *keys) -> dict:
    groups = defaultdict(list)
    for x in items:
        groups[tuple(x[k] for k in keys)].append(x)
    return groups


def trend(items: list[dict]) -> list[dict]:
    """Score of each exam / reassessment in time order."""
    out = []
    for (src, eid, aid), xs in by([dict(x, assignment_id=x.get('assignment_id')) for x in items], 'source', 'exam_id', 'assignment_id').items():
        s = summarize(xs)
        if s['max_marks']:
            out.append(dict(source=src, exam_id=eid, assignment_id=aid, title=xs[0]['exam'], at=xs[0]['at'],
                            mastery=s['mastery'], marks=s['marks'], max_marks=s['max_marks']))
    return sorted(out, key=lambda r: r['at'])


def before_after(items: list[dict], when: float) -> dict | None:
    """Mastery before and after a moment (a consultation). Needs two answers on each side."""
    before = [x for x in items if x['at'] < when and x['outcome'] != 'pending']
    after = [x for x in items if x['at'] >= when and x['outcome'] != 'pending']
    if len(before) < 2 or len(after) < 2:
        return None
    b, a = summarize(before), summarize(after)
    return dict(before=b['mastery'], after=a['mastery'], change=(a['mastery'] or 0) - (b['mastery'] or 0),
                before_evidence=b['evidence'], after_evidence=a['evidence'])


def student_topics(items: list[dict]) -> list[dict]:
    rows = []
    for (subject, chapter, topic), xs in by(items, 'subject', 'chapter', 'topic').items():
        s = summarize(xs)
        s.update(subject=subject, chapter=chapter, topic=topic, trend=trend(xs))
        rows.append(s)
    order = {'intervention': 0, 'practice': 1, 'insufficient': 2, 'strong': 3}
    return sorted(rows, key=lambda r: (order[r['status']], r['mastery'] if r['mastery'] is not None else 101))


def now() -> float:
    return time.time()


def user_names(db, ids) -> dict:
    return {u.id: u.name for u in db.scalars(select(User).where(User.id.in_(list(ids))))} if ids else {}
