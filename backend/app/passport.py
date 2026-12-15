"""Learning Passport: one student's results from every connected learning environment, side by side.

A student can be enrolled in a school and a coaching centre (campus_* tables) and be connected to private
teachers (teacher_* tables). Each environment keeps its own records. This module only READS them, for the
student themself, and (with the student's consent) for a connected private teacher.

Nothing is guessed: a concept is matched across environments only by the words of the stored question
metadata (topic, subtopic, question type), the same weakness rules (app/weakness.py) are used everywhere,
and a concept is called a recurring weakness only when two or more environments each have enough answers
(MIN_EVIDENCE) below the intervention line. Reassessments and assigned practice are shown separately as
"after support", never mixed into the exam evidence.

Personal AI chats are never part of the passport. Personal mock exams are kept on the student's own device
(localStorage), so the server never sees them; the student portal adds them on screen only.
"""
from collections import defaultdict

from sqlalchemy import select

from . import weakness
from .campus_models import Campus, Enrollment
from .models import User
from .teacher_models import TeacherStudentConnection
from .teacher_weakness import collect_teacher

# Concepts that schools, coaching centres and tutors name differently. Matched on stored metadata words only.
CONCEPTS = [
    ('physics:parallel_resistance', 'physics', 'চল বিদ্যুৎ', 'সমান্তরাল রোধ', 'Parallel resistance', ('সমান্তরাল', 'parallel')),
    ('physics:series_resistance', 'physics', 'চল বিদ্যুৎ', 'শ্রেণি রোধ', 'Series resistance', ('শ্রেণি রোধ', 'শ্রেণিতে', 'শ্রেণি সমবায়', 'series')),
    ('physics:ohms_law', 'physics', 'চল বিদ্যুৎ', 'ওহমের সূত্র', "Ohm's law", ('ওহম', 'ohm')),
    ('physics:newton', 'physics', 'বল', 'নিউটনের সূত্র', "Newton's laws", ('নিউটন', 'newton', 'F = ma')),
    ('physics:motion', 'physics', 'গতি', 'গতি', 'Motion', ('গতি', 'দ্রুতি', 'বেগ', 'motion')),
]
KIND_LABEL = {'school': ('স্কুল', 'School'), 'college': ('কলেজ', 'College'), 'coaching': ('কোচিং', 'Coaching centre'),
              'private': ('প্রাইভেট শিক্ষক', 'Private teacher')}
SHARE_KEYS = ('subject_perf', 'personal_mock', 'personal_practice', 'institutional_results')


def concept_of(item: dict) -> tuple[str, str, str, str]:
    """(key, subject, chapter, label) for one evidence item."""
    words = ' '.join(str(item.get(k) or '') for k in ('topic', 'subtopic', 'question_type')).lower()
    for key, subject, chapter, label, _en, keys in CONCEPTS:
        if (not item.get('subject') or item['subject'] == subject) and any(k.lower() in words for k in keys):
            return key, subject, chapter, label
    topic = item.get('topic') or item.get('chapter') or 'অন্যান্য'
    return f"{item.get('subject', '')}:{topic}", item.get('subject', ''), item.get('chapter', ''), topic


def _sources(db, student_id: int, teacher_scope: int | None = None) -> list[dict]:
    """Every environment the student is connected to, with its evidence. teacher_scope limits private
    teachers to that one teacher (used when a private teacher looks with consent)."""
    out = []
    for m, camp in db.execute(select(Enrollment, Campus).join(Campus, Campus.id == Enrollment.campus_id)
                              .where(Enrollment.user_id == student_id, Enrollment.status == 'active')):
        items = weakness.collect(db, camp.id, student_ids={student_id})
        out.append(dict(key=f'campus:{camp.id}', kind=camp.kind if camp.kind in KIND_LABEL else 'school',
                        label=camp.name, detail=m.classroom, items=items))
    q = select(TeacherStudentConnection, User).join(User, User.id == TeacherStudentConnection.teacher_id) \
        .where(TeacherStudentConnection.student_id == student_id, TeacherStudentConnection.status == 'active')
    for c, t in db.execute(q):
        if teacher_scope is not None and t.id != teacher_scope:
            continue
        items = collect_teacher(db, t.id, student_ids={student_id})
        out.append(dict(key=f'teacher:{t.id}', kind='private', label=t.name or 'শিক্ষক', detail=', '.join(c.subjects or []),
                        items=items, connection_id=c.id, sharing=dict(c.sharing_prefs or {})))
    return out


def build(db, student_id: int, sources: list[dict]) -> dict:
    concepts = {}
    cells = defaultdict(dict)
    for src in sources:
        groups = defaultdict(lambda: {'exam': [], 'support': []})
        for x in src['items']:
            key, subject, chapter, label = concept_of(x)
            concepts.setdefault(key, dict(key=key, subject=subject, chapter=chapter, label=label))
            groups[key]['exam' if x.get('source') == 'exam' else 'support'].append(x)
        for key, g in groups.items():
            cell = {}
            if g['exam']:
                s = weakness.summarize(g['exam'])
                cell.update(mastery=s['mastery'], evidence=s['evidence'], correct=s['correct'], status=s['status'],
                            exams=s['exams'])
            if g['support']:
                s = weakness.summarize(g['support'])
                cell['after_support'] = dict(mastery=s['mastery'], evidence=s['evidence'])
            cells[key][src['key']] = cell
    rows = []
    for key, c in concepts.items():
        row_cells = cells[key]
        weak = [k for k, v in row_cells.items() if v.get('status') == 'intervention']
        measured = [k for k, v in row_cells.items() if v.get('mastery') is not None]
        rows.append(dict(c, cells=row_cells, weak_in=weak, recurring=len(weak) >= 2, environments=len(measured)))
    order = lambda r: (not r['recurring'], -len(r['weak_in']), -r['environments'], r['label'])  # noqa: E731
    rows.sort(key=order)
    return dict(
        sources=[{k: v for k, v in s.items() if k != 'items'} | {'kind_label': KIND_LABEL[s['kind']][0],
                                                               'evidence': len(s['items'])} for s in sources],
        concepts=rows,
        recurring=[r for r in rows if r['recurring']],
        rules=dict(min_evidence=weakness.MIN_EVIDENCE, intervention_below=weakness.PRACTICE,
                   note='একটি বিষয়কে বারবার-হওয়া দুর্বলতা বলা হয় শুধু তখনই, যখন অন্তত দুটি আলাদা জায়গায় '
                        f'প্রতিটিতে কমপক্ষে {weakness.MIN_EVIDENCE}টি উত্তরের ভিত্তিতে নম্বর {weakness.PRACTICE}%-এর নিচে।'),
        never_shared=['ব্যক্তিগত AI চ্যাট', 'শিক্ষকের নিজস্ব নোট'],
    )


def for_student(db, student_id: int) -> dict:
    return build(db, student_id, _sources(db, student_id))


def for_private_teacher(db, teacher_id: int, conn: TeacherStudentConnection) -> dict:
    """What a connected private teacher may see: their own results always; the student's institution results
    only if the student turned on 'institutional_results' for this teacher, and only in the connected subjects.
    Other private teachers' results are never included."""
    prefs = dict(conn.sharing_prefs or {})
    consent = bool(prefs.get('institutional_results'))
    srcs = _sources(db, conn.student_id, teacher_scope=teacher_id)
    if not consent:
        srcs = [s for s in srcs if s['kind'] == 'private']
    subjects = set(conn.subjects or [])
    if subjects:
        for s in srcs:
            s['items'] = [x for x in s['items'] if not x.get('subject') or x['subject'] in subjects]
    out = build(db, conn.student_id, srcs)
    for s in out['sources']:
        s.pop('sharing', None)
        s.pop('connection_id', None)
    out['consent'] = dict(institutional_results=consent, subjects=sorted(subjects))
    return out
