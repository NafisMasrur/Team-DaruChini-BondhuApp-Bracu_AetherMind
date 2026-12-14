"""DEMO DATA for Demo Day: academic support scenarios inside the existing X School demo organization.

It only ADDS to the X School demo data made by tools/seed_demo_students.py. It never deletes or recreates
students, sections or the older demo exams, and it keeps the same 40 demo students (no new students).

    cd backend
    .venv\\Scripts\\python.exe -m tools.seed_support_demo           # add the scenarios (once)
    .venv\\Scripts\\python.exe -m tools.seed_support_demo --force   # take out only what this script added, add again

Back up backend\\bondhu.db first. Every row it adds is marked as demo: exam titles end in "(ডেমো)",
support rows have is_demo = 1, and the two extra teacher accounts are named "(ডেমো শিক্ষক)".

What it adds
  * student 01999000001 is renamed "তাসনিম আক্তার (ডেমো)" (the same record, nothing else changes)
  * two fictional teachers (chemistry; math and physics for Class 9), and Demo Teacher also teaches
    Class 10 Science A physics. Class 9 chemistry has no teacher on purpose: its requests go to the admin.
  * three finished exams per section with full question metadata (electricity, chemical reactions, and a
    monthly test with MCQ + two CQs marked by the teacher subpart by subpart). Each student's answers come
    from a learning profile (for example "good at maths, weak in chemistry", "weak at reading circuit diagrams",
    "strong MCQ, weak CQ"), so every weakness in the reports is backed by real answers.
  * one live exam in Class 10 Science A, open until the trial ends, that "Demo Student" (01700000003) has
    not started, to show the whole flow live
  * help requests with Bangla notes, teacher replies, individual and group consultations, targeted practice,
    reassessments that show measured improvement, and notifications; তাসনিম's full journey on parallel resistance
"""
import os
import random
import sys
import time
from datetime import datetime, timedelta

os.environ.setdefault('DATABASE_URL', 'sqlite:///./bondhu.db')
os.environ.setdefault('LLM_PROVIDER', 'none')
os.environ.setdefault('GEMINI_API_KEY', '')

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import delete, select  # noqa: E402

from app import topic_bank as B  # noqa: E402
from app import weakness  # noqa: E402
from app.academic_models import (Assignment, Consultation, ConsultationStudent, CqAnswer, HelpMessage,  # noqa: E402
                                 HelpRequest, Notification)
from app.auth import hash_pin  # noqa: E402
from app.bdtime import BD, today as bd_today  # noqa: E402
from app.campus_models import (Campus, CampusExam, CampusSection, CampusSitting, CampusStaff, Enrollment,  # noqa: E402
                               SectionTeacher)
from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402
from app.routers.academic import _refresh_cq_outcome  # noqa: E402
from app.routers.campus import finish, label  # noqa: E402

TAG = '(ডেমো)'
CAMPUS_NAME = 'X School'
TRIAL_END = datetime(2027, 1, 31, 23, 59, 59, tzinfo=BD).timestamp()
TASNIM_PHONE, TASNIM_NAME = '01999000001', 'তাসনিম আক্তার (ডেমো)'
LIVE_STUDENT = '01700000003'
TEACHERS = [('01700000005', 'নাসরিন সুলতানা (ডেমো শিক্ষক)', '5555'), ('01700000006', 'মাহবুব আলম (ডেমো শিক্ষক)', '6666')]
E1, E2, E3, LIVE = (f'চল বিদ্যুৎ ক্লাস টেস্ট {TAG}', f'রাসায়নিক বিক্রিয়া কুইজ {TAG}',
                    f'মাসিক পরীক্ষা: MCQ ও সৃজনশীল {TAG}', f'চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ {TAG}')
TITLES = (E1, E2, E3, LIVE, f'চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা (লাইভ ডেমো) {TAG}')   # last one: the earlier name of the live exam


def rubric(*steps):
    return [dict(step=s, marks=m) for s, m in steps]


CQ_MATH = dict(kind='cq', subject='math', level='SSC', chapter='বীজগাণিতিক রাশি', chapter_no=3, topic='উৎপাদকে বিশ্লেষণ',
               subtopic='সৃজনশীল', question_type='সৃজনশীল: উৎপাদক ও সূত্র', difficulty='medium', marks=10,
               book_ref=B.MATH_BOOK + ', অধ্যায় ৩: বীজগাণিতিক রাশি', concept_tested='উৎপাদকে বিশ্লেষণ ও বীজগাণিতিক সূত্রের প্রয়োগ',
               text='P = x² + 5x + 6 এবং Q = x² − 9 দুটি বীজগাণিতিক রাশি।', options=[], correct=0, parts=[
                   dict(label='ক', text='a² − b² সূত্রটি লেখো।', marks=1, level='জ্ঞানমূলক', topic='বীজগাণিতিক সূত্র',
                        rubric=rubric(('a² − b² = (a + b)(a − b) সঠিকভাবে লেখা', 1)), answer='a² − b² = (a + b)(a − b)'),
                   dict(label='খ', text='P কে উৎপাদকে বিশ্লেষণ করো।', marks=2, level='অনুধাবন',
                        rubric=rubric(('যোগফল ৫ ও গুণফল ৬ এমন দুটি সংখ্যা (২, ৩) বের করা', 1), ('(x + 2)(x + 3) লেখা', 1)),
                        answer='x² + 5x + 6 = x² + 2x + 3x + 6 = (x + 2)(x + 3)'),
                   dict(label='গ', text='Q কে উৎপাদকে বিশ্লেষণ করো এবং P ও Q এর সাধারণ উৎপাদক থাকলে নির্ণয় করো।', marks=3, level='প্রয়োগ',
                        rubric=rubric(('Q = (x + 3)(x − 3) লেখা', 1.5), ('সাধারণ উৎপাদক (x + 3) চিহ্নিত করা', 1.5)),
                        answer='Q = x² − 3² = (x + 3)(x − 3); সাধারণ উৎপাদক (x + 3)'),
                   dict(label='ঘ', text='P/Q কে লঘিষ্ঠ আকারে প্রকাশ করো এবং x = 5 হলে মান নির্ণয় করো।', marks=4, level='উচ্চতর দক্ষতা',
                        rubric=rubric(('সাধারণ উৎপাদক কেটে (x + 2)/(x − 3) পাওয়া', 2), ('x = 5 বসানো', 1), ('মান 7/2 পাওয়া', 1)),
                        answer='P/Q = (x + 2)/(x − 3); x = 5 হলে 7/2')])
CQ_PHYS = dict(kind='cq', subject='physics', level='SSC', chapter='চল বিদ্যুৎ', chapter_no=11, topic='রোধের সমবায়',
               subtopic='সৃজনশীল', question_type='সৃজনশীল: মিশ্র বর্তনী', difficulty='hard', marks=10, simulation_id='ohm',
               book_ref=B.PHY_BOOK + ', অধ্যায় ১১: চল বিদ্যুৎ', concept_tested='সমান্তরাল ও শ্রেণি সমবায়ের তুল্যরোধ ও প্রবাহ',
               text='একটি বর্তনীতে ১২ V ব্যাটারির সাথে ৬ Ω ও ৩ Ω রোধ সমান্তরালে এবং তার সাথে ৪ Ω রোধ শ্রেণিতে যুক্ত।', options=[], correct=0, parts=[
                   dict(label='ক', text='তড়িৎ রোধ কাকে বলে?', marks=1, level='জ্ঞানমূলক', topic='ওহমের সূত্র',
                        rubric=rubric(('পরিবাহকের যে ধর্ম প্রবাহে বাধা দেয়, তা লেখা', 1)), answer='পরিবাহকের যে ধর্মের জন্য এর মধ্য দিয়ে তড়িৎ প্রবাহ বাধা পায় তাকে রোধ বলে।'),
                   dict(label='খ', text='সমান্তরালে যুক্ত রোধে বিভব পার্থক্য কেন সমান থাকে? ব্যাখ্যা করো।', marks=2, level='অনুধাবন',
                        rubric=rubric(('দুই প্রান্ত একই দুই বিন্দুতে যুক্ত বলা', 1), ('তাই বিভব পার্থক্য সমান ব্যাখ্যা', 1)),
                        answer='সমান্তরালে প্রতিটি রোধের দুই প্রান্ত একই দুই বিন্দুতে যুক্ত, তাই সবগুলোর বিভব পার্থক্য সমান।'),
                   dict(label='গ', text='বর্তনীর তুল্যরোধ নির্ণয় করো।', marks=3, level='প্রয়োগ',
                        rubric=rubric(('1/Rp = 1/6 + 1/3 লেখা', 1), ('Rp = 2 Ω', 1), ('R = 2 + 4 = 6 Ω', 1)),
                        answer='1/Rp = 1/6 + 1/3 = 1/2, Rp = 2 Ω; R = 2 + 4 = 6 Ω'),
                   dict(label='ঘ', text='৩ Ω রোধের মধ্য দিয়ে প্রবাহ ৪ Ω রোধের প্রবাহের সমান কিনা বিশ্লেষণ করো।', marks=4, level='উচ্চতর দক্ষতা',
                        rubric=rubric(('মোট প্রবাহ I = 12/6 = 2 A', 1), ('সমান্তরাল অংশের বিভব 2 × 2 = 4 V', 1),
                                      ('৩ Ω এ প্রবাহ 4/3 A', 1), ('সমান নয়, সিদ্ধান্ত', 1)),
                        answer='I = 2 A (৪ Ω এ), সমান্তরাল অংশে V = 4 V, ৩ Ω এ I = 4/3 A, তাই সমান নয়।')])
# typical wrong answers, used for weak written parts (what a teacher sees in the marking list)
WEAK_TEXT = {('physics', 'গ'): '1/R = 6 + 3 = 9, R = 9 + 4 = 13 Ω', ('physics', 'ঘ'): 'প্রবাহ সব জায়গায় সমান, তাই সমান।',
             ('physics', 'খ'): 'কারণ রোধ সমান।', ('physics', 'ক'): 'রোধ হলো বিদ্যুৎ।',
             ('math', 'গ'): 'Q = (x − 3)², সাধারণ উৎপাদক নেই', ('math', 'ঘ'): 'P/Q = 5/−9', ('math', 'খ'): '(x + 1)(x + 6)',
             ('math', 'ক'): 'a² − b² = (a − b)²'}

EXAM1 = [B.PAR[0], B.PAR[1], B.PAR[3], B.SER[0], B.OHM[0], B.OHM[1], B.OHM[2], B.DIAG[0], B.DIAG[1], B.DIAG[2]]
EXAM2 = B.EQN + B.REDOX
EXAM3 = [B.FACT[0], B.FACT[1], B.TRIG[0], B.TRIG[1], B.UNIT[0], B.UNIT[1], B.PAR[2], B.PAR[5], CQ_MATH, CQ_PHYS]
EXAM_LIVE = [B.PAR[4], B.OHM[3], B.UNIT[2], B.UNIT[3], B.FACT[2], B.TRIG[2], B.SER[1], CQ_PHYS]

# ---------------------------------------------------------------- learning profiles (what drives the answers)
# p: chance of a right answer by topic (base for the rest); style: the wrong option they tend to pick;
# cq: written-answer quality by subject; skip: chance to leave a question; trend: multiplier for exams 1, 2, 3
PROFILES = {
    'tasnim': dict(base=.82, p={'রোধের সমবায়': .0, 'বর্তনী চিত্র': .55, 'ওহমের সূত্র': .7, 'উৎপাদকে বিশ্লেষণ': .97, 'বীজগাণিতিক সূত্র': .97,
                                'ত্রিকোণমিতিক অনুপাত': .92}, style='concept', cq={'math': .9, 'physics': .3}, skip=.0),
    'math_strong_chem_weak': dict(base=.7, p={'উৎপাদকে বিশ্লেষণ': .95, 'বীজগাণিতিক সূত্র': .95, 'ত্রিকোণমিতিক অনুপাত': .9,
                                              'রাসায়নিক সমীকরণ': .2, 'জারণ-বিজারণ': .15}, style='concept', cq={'math': .9, 'physics': .6}),
    'theory_good_numeric_poor': dict(base=.6, theory=.92, numeric=.3, style='calculation', cq={'math': .45, 'physics': .5}),
    'diagram_weak': dict(base=.72, p={'বর্তনী চিত্র': .1}, style='reading', cq={'math': .7, 'physics': .4}),
    'redox_weak': dict(base=.72, p={'জারণ-বিজারণ': .1, 'রাসায়নিক সমীকরণ': .3}, style='concept', cq={'math': .7, 'physics': .65}),
    'algebra_weak': dict(base=.7, p={'উৎপাদকে বিশ্লেষণ': .1, 'বীজগাণিতিক সূত্র': .2}, style='concept', cq={'math': .2, 'physics': .65}),
    'trig_weak': dict(base=.72, p={'ত্রিকোণমিতিক অনুপাত': .1}, style='concept', cq={'math': .55, 'physics': .65}),
    'unit_weak': dict(base=.7, p={'এককের রূপান্তর': .05}, style='unit', cq={'math': .65, 'physics': .55}),
    'mcq_strong_cq_weak': dict(base=.9, style='concept', cq={'math': .2, 'physics': .15}),
    'skipper': dict(base=.62, skip=.4, style='concept', cq={'math': .4, 'physics': .35}, cq_skip=.6),
    'repeat_same_type': dict(base=.7, qtype={'জারণ সংখ্যা নির্ণয়': .0, 'সমীকরণ সমতা করা': .15}, style='calculation', cq={'math': .6, 'physics': .6}),
    'improving': dict(base=.6, p={'রোধের সমবায়': .15, 'ওহমের সূত্র': .35}, style='concept', cq={'math': .6, 'physics': .35}, trend=(.8, 1.0, 1.35)),
    'declining': dict(base=.85, style='concept', cq={'math': .55, 'physics': .5}, trend=(1.0, .65, .4)),
    'high_perf_gap': dict(base=.95, p={'জারণ-বিজারণ': .2}, style='concept', cq={'math': .95, 'physics': .9}),
    'needs_confidence': dict(base=.6, skip=.15, style='concept', cq={'math': .45, 'physics': .4}, cq_skip=.5),
    'average': dict(base=.66, style='concept', cq={'math': .6, 'physics': .55}),
    'strong': dict(base=.92, style='calculation', cq={'math': .9, 'physics': .88}),
}
ORDER = ['tasnim', 'math_strong_chem_weak', 'theory_good_numeric_poor', 'diagram_weak', 'redox_weak', 'algebra_weak', 'strong',
         'trig_weak', 'unit_weak', 'mcq_strong_cq_weak', 'skipper', 'repeat_same_type', 'improving', 'declining',
         'high_perf_gap', 'needs_confidence', 'average', 'math_strong_chem_weak', 'diagram_weak', 'improving', 'average', 'strong',
         'unit_weak', 'theory_good_numeric_poor', 'declining', 'algebra_weak', 'mcq_strong_cq_weak',
         'strong', 'redox_weak', 'trig_weak', 'average', 'skipper', 'improving', 'high_perf_gap', 'needs_confidence', 'average',
         'diagram_weak', 'math_strong_chem_weak', 'repeat_same_type', 'average']


def chance(prof, q, exam_no, after_help=False):
    p = prof.get('p', {}).get(q['topic'], prof['base'])
    if 'qtype' in prof and q['question_type'] in prof['qtype']:
        p = prof['qtype'][q['question_type']]
    if q.get('qform') == 'theory' and 'theory' in prof:
        p = prof['theory']
    if q.get('qform') == 'numeric' and 'numeric' in prof:
        p = prof['numeric']
    if 'trend' in prof:
        p *= prof['trend'][exam_no]
    if after_help:
        p = max(p, .88)
    return max(.0, min(.98, p))


def pick(rnd, prof, q, p):
    if rnd.random() < prof.get('skip', .03):
        return None
    if rnd.random() < p:
        return q['correct']
    wrong = [i for i in range(len(q['options'])) if i != q['correct']]
    styled = [i for i in wrong if (q.get('distractors') or {}).get(str(i)) == prof.get('style')]
    return rnd.choice(styled) if styled and rnd.random() < .85 else rnd.choice(wrong)


def bd_at(day, hour, minute=0):
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=BD).timestamp()


# ---------------------------------------------------------------- remove (only this script's rows)

def remove(db, campus):
    exams = list(db.scalars(select(CampusExam).where(CampusExam.campus_id == campus.id, CampusExam.title.in_(TITLES))))
    eids = [e.id for e in exams]
    sids = list(db.scalars(select(CampusSitting.id).where(CampusSitting.exam_id.in_(eids))))
    reqs = list(db.scalars(select(HelpRequest.id).where(HelpRequest.campus_id == campus.id, HelpRequest.is_demo.is_(True))))
    cons = list(db.scalars(select(Consultation.id).where(Consultation.campus_id == campus.id, Consultation.is_demo.is_(True))))
    asg = list(db.scalars(select(Assignment.id).where(Assignment.campus_id == campus.id, Assignment.is_demo.is_(True))))
    db.execute(delete(Notification).where(((Notification.ref_type == 'request') & Notification.ref_id.in_(reqs)) |
                                          ((Notification.ref_type == 'consultation') & Notification.ref_id.in_(cons)) |
                                          ((Notification.ref_type == 'assignment') & Notification.ref_id.in_(asg))))
    db.execute(delete(Assignment).where(Assignment.id.in_(asg)))
    db.execute(delete(ConsultationStudent).where(ConsultationStudent.consultation_id.in_(cons)))
    db.execute(delete(Consultation).where(Consultation.id.in_(cons)))
    db.execute(delete(HelpMessage).where(HelpMessage.request_id.in_(reqs)))
    db.execute(delete(HelpRequest).where(HelpRequest.id.in_(reqs)))
    db.execute(delete(CqAnswer).where(CqAnswer.sitting_id.in_(sids)))
    db.execute(delete(CampusSitting).where(CampusSitting.id.in_(sids)))
    db.execute(delete(CampusExam).where(CampusExam.id.in_(eids)))
    db.commit()
    return dict(exams=len(eids), sittings=len(sids), requests=len(reqs), consultations=len(cons), assignments=len(asg))


# ---------------------------------------------------------------- seed

def seed(db, campus):
    rnd = random.Random(1221)
    today = bd_today()
    now = time.time()
    day = lambda n, h=10, m=0: bd_at(today - timedelta(days=n), h, m)   # n days ago at h:m Bangladesh time
    secs = {(s.klass, s.group, s.section): s for s in db.scalars(select(CampusSection).where(CampusSection.campus_id == campus.id))}
    order = [secs[('10', 'Science', 'A')], secs[('10', 'Science', 'B')], secs[('9', 'Science', 'A')]]
    admin = db.get(User, campus.owner_id)

    # 40 demo students in their roll order, the same records as before
    studs = []
    for i in range(40):
        u = db.scalar(select(User).where(User.phone == f'01999000{i + 1:03d}'))
        m = db.scalar(select(Enrollment).where(Enrollment.campus_id == campus.id, Enrollment.user_id == u.id))
        assert u and m and m.status == 'active', f'demo student {i + 1} missing'
        studs.append(dict(i=i, u=u, m=m, prof=PROFILES[ORDER[i]], kind=ORDER[i]))
    tasnim = studs[0]
    tasnim['u'].name = TASNIM_NAME

    # teachers
    demo_teacher = db.scalar(select(User).where(User.phone == '01700000002'))
    teachers = {'demo': demo_teacher}
    for (phone, name, pin), key in zip(TEACHERS, ('chem', 'math9')):
        t = db.scalar(select(User).where(User.phone == phone))
        if t is None:
            t = User(phone=phone, pin_hash=hash_pin(pin), name=name, klass=10)
            db.add(t)
            db.flush()
        teachers[key] = t
    db.flush()

    def assign(t, sec, subject):
        if not db.scalar(select(CampusStaff.id).where(CampusStaff.campus_id == campus.id, CampusStaff.user_id == t.id)):
            db.add(CampusStaff(campus_id=campus.id, user_id=t.id, role='teacher'))
        if not db.scalar(select(SectionTeacher.id).where(SectionTeacher.section_id == sec.id, SectionTeacher.user_id == t.id,
                                                          SectionTeacher.subject == subject)):
            db.add(SectionTeacher(section_id=sec.id, user_id=t.id, subject=subject))
        db.flush()
    s1, s2, s3 = order
    assign(demo_teacher, s1, 'পদার্থবিজ্ঞান')
    assign(teachers['chem'], s1, 'রসায়ন')
    assign(teachers['chem'], s2, 'রসায়ন')
    assign(teachers['math9'], s2, 'গণিত')
    assign(teachers['math9'], s3, 'গণিত')
    assign(teachers['math9'], s3, 'পদার্থবিজ্ঞান')
    marker = {s1.id: {'math': demo_teacher, 'physics': demo_teacher, 'chemistry': teachers['chem']},
              s2.id: {'math': teachers['math9'], 'physics': demo_teacher, 'chemistry': teachers['chem']},
              s3.id: {'math': teachers['math9'], 'physics': teachers['math9'], 'chemistry': admin}}

    # ------------------------------------------------ exams and answers
    def add_exam(title, qs, sec, opens, closes, minutes, release='close'):
        e = CampusExam(campus_id=campus.id, title=title, classroom=label(sec), section_id=sec.id, duration_minutes=minutes,
                       opens_at=opens, closes_at=closes, questions=[dict(q) for q in qs], release_after=release)
        db.add(e)
        db.flush()
        return e

    consult_at = {tasnim['u'].id: day(6, 14)}       # after this, তাসনিম's parallel-resistance answers come from what she learned
    for st in studs:
        if st['kind'] == 'improving':
            consult_at[st['u'].id] = day(6, 15)

    def sit(st, e, exam_no, at, marker_t=None, mark=True):
        prof = st['prof']
        after = consult_at.get(st['u'].id) is not None and at > consult_at[st['u'].id]
        answers = {}
        for i, q in enumerate(e.questions):
            if q.get('kind') == 'cq':
                continue
            help_topic = after and q['topic'] in ('রোধের সমবায়', 'ওহমের সূত্র')
            c = pick(rnd, prof, q, chance(prof, q, exam_no, help_topic))
            if c is not None:
                answers[str(i)] = c
        s = CampusSitting(exam_id=e.id, user_id=st['u'].id, deadline=at + 60, answers=answers, result=[])
        db.add(s)
        db.flush()
        for i, q in enumerate(e.questions):
            if q.get('kind') != 'cq':
                continue
            qual = prof.get('cq', {}).get(q['subject'], prof['base'])
            if after and q['topic'] == 'রোধের সমবায়':
                qual = max(qual, .85)
            if 'trend' in prof:
                qual *= prof['trend'][exam_no]
            for p in q['parts']:
                skip = prof.get('cq_skip', .03) * (1.6 if p['label'] in ('গ', 'ঘ') else .5)
                if rnd.random() < skip:
                    continue
                share = max(0, min(1, qual + rnd.uniform(-.2, .2)))
                good = share >= .6
                text = p['answer'] if good else WEAK_TEXT.get((q['subject'], p['label']), 'জানি না, যতটুকু পেরেছি লিখেছি।')
                a = CqAnswer(sitting_id=s.id, question_index=i, part=p['label'], text=text)
                if mark:
                    got = round(p['marks'] * share * 2) / 2
                    a.teacher_marks = min(float(p['marks']), got)
                    a.teacher_id = (marker_t or demo_teacher).id
                    a.marked_at = at + 86400
                    if not good and p['label'] in ('গ', 'ঘ'):
                        a.feedback = 'ধাপগুলো আবার দেখো: ' + (p.get('rubric') or [{'step': ''}])[0]['step']
                if rnd.random() < .35:   # some students also checked themselves against the rubric (option B)
                    k = len(p.get('rubric', []))
                    a.self_checks = list(range(max(0, round(k * share))))
                    a.self_marks = sum(r['marks'] for r in p['rubric'][:len(a.self_checks)])
                db.add(a)
        db.flush()
        finish(s, e)
        s.submitted_at = at
        for i, q in enumerate(e.questions):
            if q.get('kind') == 'cq':
                _refresh_cq_outcome(db, s, e, i)
        return s

    made = dict(exams=0, sittings=0)
    for sec in order:
        roster = [st for st in studs if st['m'].section_id == sec.id]
        e1 = add_exam(E1, EXAM1, sec, day(10, 10), day(10, 13), 20)
        e2 = add_exam(E2, EXAM2, sec, day(8, 10), day(8, 13), 15)
        e3 = add_exam(E3, EXAM3, sec, day(5, 10), day(5, 13), 60)
        made['exams'] += 3
        for st in roster:
            for n, e in enumerate((e1, e2, e3)):
                if st['kind'] == 'skipper' and n == 1:
                    continue   # missed the chemistry quiz
                unmarked = e is e3 and sec is s1 and st['m'].roll in ('11', '12', '13', '14')   # left for the marking demo
                sit(st, e, n, e.opens_at + rnd.randint(12, 50) * 60, marker_t=marker[sec.id][('math')] if False else None, mark=not unmarked)
                made['sittings'] += 1
    # CQ marks belong to the right teacher per subject
    for a, s, e in db.execute(select(CqAnswer, CampusSitting, CampusExam).join(CampusSitting, CampusSitting.id == CqAnswer.sitting_id)
                              .join(CampusExam, CampusExam.id == CampusSitting.exam_id).where(CampusExam.title == E3)):
        if a.teacher_marks is not None:
            subj = e.questions[a.question_index]['subject']
            t = marker[e.section_id][subj]
            a.teacher_id = t.id
    live = add_exam(LIVE, EXAM_LIVE, s1, day(1, 9), TRIAL_END, 25, release='submit')
    made['exams'] += 1
    for st in [x for x in studs if x['m'].section_id == s1.id][3:9]:   # a few have already taken it
        sit(st, live, 2, now - rnd.randint(2, 20) * 3600)
        made['sittings'] += 1
    db.commit()

    # ------------------------------------------------ support scenarios
    by_kind = {}
    for st in studs:
        by_kind.setdefault(st['kind'], []).append(st)
    exams_of = {(e.section_id, e.title): e for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == campus.id, CampusExam.title.in_(TITLES)))}

    def sitting(st, title):
        e = exams_of[(st['m'].section_id, title)]
        return db.scalar(select(CampusSitting).where(CampusSitting.exam_id == e.id, CampusSitting.user_id == st['u'].id)), e

    def note(uid, kind, title, body, ref_type, ref_id, at, read=True):
        db.add(Notification(user_id=uid, campus_id=campus.id, kind=kind, title=title, body=body, ref_type=ref_type, ref_id=ref_id,
                            created_at=at, read_at=at + 3600 if read else None))

    def request(st, at, subject, *, scope='topic', title=None, q_index=None, part='', topic='', chapter='', reasons=(), wants=(),
                text='', status='new', to=None):
        s, e = sitting(st, title) if title else (None, None)
        teacher = to or marker[st['m'].section_id][subject]
        r = HelpRequest(campus_id=campus.id, student_id=st['u'].id, section_id=st['m'].section_id, scope=scope,
                        exam_id=e.id if e else None, sitting_id=s.id if s else None, question_index=q_index, part=part,
                        subject=subject, chapter=chapter, topic=topic, reasons=list(reasons), wants=list(wants), note=text,
                        assigned_to=teacher.id, assigned_role='admin' if teacher.id == campus.owner_id else 'teacher',
                        status=status, created_at=at, updated_at=at, is_demo=True)
        db.add(r)
        db.flush()
        if text:
            db.add(HelpMessage(request_id=r.id, author_id=st['u'].id, role='student', body=text, created_at=at))
        note(teacher.id, 'request_new', f"নতুন সাহায্যের অনুরোধ: {st['u'].name}", (topic or chapter or subject) + ' · ' + text[:150],
             'request', r.id, at, read=status not in ('new',))
        return r, teacher

    def msg(r, author, role, body, at, kind='message', private=False, link=''):
        db.add(HelpMessage(request_id=r.id, author_id=author.id, role=role, kind=kind, body=body, private=private, link=link, created_at=at))
        r.updated_at = max(r.updated_at, at)
        if role != 'student' and not private:
            note(r.student_id, 'teacher_reply', f'{author.name} তোমার অনুরোধের উত্তর দিয়েছেন', body[:160], 'request', r.id, at,
                 read=at < now - 2 * 86400)
        elif role == 'student':
            note(r.assigned_to, 'student_reply', 'শিক্ষার্থী উত্তর দিয়েছে', body[:160], 'request', r.id, at, read=at < now - 86400)

    def consult(teacher, students, at, topic, subject, *, kind='individual', mode='physical', location='', instructions='',
                private='', status='scheduled', request=None, proactive=False, outcome='', minutes=30):
        k = Consultation(campus_id=campus.id, teacher_id=teacher.id, kind=kind, mode=mode, subject=subject, topic=topic, starts_at=at,
                         duration_minutes=minutes, location=location, instructions=instructions, private_note=private, status=status,
                         request_id=request.id if request else None, proactive=proactive, outcome=outcome,
                         created_at=min(at, now) - 86400, is_demo=True)
        db.add(k)
        db.flush()
        for st in students:
            db.add(ConsultationStudent(consultation_id=k.id, user_id=st['u'].id, attended=True if status == 'completed' else None))
            note(st['u'].id, 'consultation', f'{teacher.name} তোমাকে {"গ্রুপ " if kind == "group" else ""}পরামর্শ সেশনে ডেকেছেন',
                 topic + (' · ' + location if location else ''), 'consultation', k.id, k.created_at, read=status == 'completed')
        return k

    def reassess(teacher, st, topic, at, done_at=None, k=None, r=None, subtopic='', kind='reassessment', note_text='', perfect=None):
        qs = B.for_topic(topic, [], 4, prefer=subtopic)
        items = [x for x in weakness.collect(db, campus.id, student_ids={st['u'].id}) if x['topic'] == topic and x['at'] < (k.starts_at if k else at)]
        before = weakness.summarize(items)['mastery'] if items else None
        a = Assignment(campus_id=campus.id, teacher_id=teacher.id, student_id=st['u'].id, kind=kind,
                       title=('পুনঃমূল্যায়ন: ' if kind == 'reassessment' else 'অনুশীলন: ') + topic, subject=qs[0]['subject'], topic=topic,
                       note=note_text, questions=qs, total=len(qs), before_mastery=before, consultation_id=k.id if k else None,
                       request_id=r.id if r else None, created_at=at, is_demo=True)
        db.add(a)
        db.flush()
        note(st['u'].id, kind, ('নতুন পুনঃমূল্যায়ন: ' if kind == 'reassessment' else 'শিক্ষক অনুশীলন দিয়েছেন: ') + topic, note_text[:150],
             'assignment', a.id, at, read=done_at is not None)
        if done_at:
            right = perfect if perfect is not None else len(qs)
            a.answers = {str(i): q['correct'] if i < right else (q['correct'] + 1) % len(q['options']) for i, q in enumerate(qs)}
            a.result = [dict(question=i, outcome='correct' if i < right else 'incorrect') for i in range(len(qs))]
            a.score, a.status, a.submitted_at = right, 'submitted', done_at
            note(teacher.id, 'assignment_done', f"{st['u'].name} {a.title} শেষ করেছে", f'{right}/{len(qs)}', 'assignment', a.id, done_at,
                 read=done_at < now - 86400)
        return a

    T, C, M = demo_teacher, teachers['chem'], teachers['math9']
    stats = dict(requests=0, conversations=0, consultations=0, reassessments=0)

    # তাসনিম আক্তার: good at maths, keeps adding resistances in parallel circuits
    st = tasnim
    e1 = exams_of[(st['m'].section_id, E1)]
    r, _ = request(st, day(9, 20, 10), 'physics', scope='question', title=E1, q_index=0, topic='রোধের সমবায়', chapter='চল বিদ্যুৎ',
                   reasons=('concept', 'another_explanation'), wants=('written', 'individual', 'practice'), status='resolved',
                   text='স্যার, আমি সূত্রটা বুঝতে পারছি কিন্তু কোন অঙ্কে কোন সূত্র ব্যবহার করব সেটা বুঝতে পারছি না। সমান্তরাল রোধে আমি বারবার রোধগুলো যোগ করে ফেলি। আমাকে একটু আলাদাভাবে বুঝিয়ে দিলে ভালো হতো।')
    msg(r, T, 'teacher', 'তাসনিম, খুব ভালো প্রশ্ন। শ্রেণিতে রোধ সরাসরি যোগ হয় (R = R₁ + R₂), কিন্তু সমান্তরালে উল্টো করে যোগ করতে হয়: 1/R = 1/R₁ + 1/R₂। মনে রাখো, সমান্তরালে তুল্যরোধ সবসময় সবচেয়ে ছোট রোধের চেয়েও কম হয়। তাই ৬ Ω আর ৩ Ω এর উত্তর ৯ Ω হতে পারে না।',
        day(8, 18), kind='explanation')
    msg(r, T, 'teacher', 'এই সিমুলেশনে সমান্তরাল বর্তনী বানিয়ে রোধ বদলে দেখো, প্রবাহ কীভাবে ভাগ হয়।', day(8, 18, 5), kind='material', link='sims.html?sim=ohm')
    msg(r, T, 'teacher', 'চিত্র দেখে বুঝতে কষ্ট হয়, তাই সামনাসামনি বোঝাতে চাই। পরের সপ্তাহের শুরুতে একটা সেশন রাখছি।', day(8, 18, 8), private=True)
    msg(r, st['u'], 'student', 'ধন্যবাদ স্যার! এখন বুঝলাম কেন ৯ Ω ভুল। সেশনে আসব।', day(8, 21))
    k = consult(T, [st], consult_at[st['u'].id], 'রোধের সমবায়', 'physics', location='রুম ২০৪ (বিজ্ঞান ভবন)',
                instructions='খাতা আর ক্যালকুলেটর নিয়ে এসো। সমান্তরাল বর্তনীর ৩টি অঙ্ক একসাথে করব।', private='শ্রেণি ও সমান্তরাল গুলিয়ে ফেলে; চিত্রে সংযোগ চিনতে সময় লাগে।',
                status='completed', request=r, outcome='১/R পদ্ধতি নিজে করতে পেরেছে। পুনঃমূল্যায়ন দেওয়া হলো।')
    a = reassess(T, st, 'রোধের সমবায়', day(6, 16), day(4, 19), k=k, r=r, subtopic='সমান্তরাল সমবায়',
                 note_text='সেশনের পর ছোট পুনঃমূল্যায়ন। ধীরে ধীরে করো, তাড়াহুড়ো নেই।')
    msg(r, T, 'teacher', f'পুনঃমূল্যায়নে {a.score}/{a.total}! আগে এই topic-এ তোমার নম্বর ছিল {a.before_mastery}%। চমৎকার উন্নতি, তাসনিম।', day(4, 20))
    msg(r, st['u'], 'student', 'অনেক ধন্যবাদ স্যার, এখন সমান্তরাল রোধ আর ভয় লাগে না।', day(4, 21))
    note(st['u'].id, 'request_resolved', 'তোমার সাহায্যের অনুরোধ সমাধান হয়েছে বলে চিহ্নিত', 'রোধের সমবায়', 'request', r.id, day(4, 20, 5), read=False)
    stats['requests'] += 1; stats['conversations'] += 1; stats['consultations'] += 1; stats['reassessments'] += 1

    # two more measured improvements after consultations
    for st, teacher, dd in ((by_kind['improving'][1], T, 5), (by_kind['improving'][2], M, 5)):
        r, _ = request(st, day(9, 19), 'physics', scope='topic', topic='রোধের সমবায়', chapter='চল বিদ্যুৎ', reasons=('calculation', 'another_explanation'),
                       wants=('individual',), status='resolved', text='রোধের অঙ্কগুলোতে বারবার ভুল হচ্ছে। একবার দেখিয়ে দিলে ভালো হয়।', to=teacher)
        msg(r, teacher, 'teacher', 'ঠিক আছে, ছুটির পর দেখা করো। আগে বইয়ের ১১.৫ উদাহরণটা একবার পড়ে এসো।', day(9, 21))
        k = consult(teacher, [st], consult_at[st['u'].id], 'রোধের সমবায়', 'physics', location='শিক্ষক কক্ষ', status='completed', request=r,
                    instructions='বইয়ের উদাহরণ ১১.৫ পড়ে এসো।', outcome='ধাপগুলো ঠিকঠাক লিখতে পারছে।')
        reassess(teacher, st, 'রোধের সমবায়', day(5, 16), day(3, 20), k=k, r=r, perfect=3)
        stats['requests'] += 1; stats['conversations'] += 1; stats['consultations'] += 1; stats['reassessments'] += 1

    # a completed group consultation on redox for students who share that weakness
    group = [by_kind['redox_weak'][0], by_kind['math_strong_chem_weak'][0], by_kind['math_strong_chem_weak'][1]]
    consult(C, group, day(3, 13), 'জারণ-বিজারণ', 'chemistry', kind='group', location='রসায়ন ল্যাব',
            instructions='জারণ সংখ্যা বের করার নিয়ম একসাথে অনুশীলন করব। পর্যায় সারণি সাথে রাখবে।', status='completed',
            outcome='সবাই জারণ সংখ্যার নিয়ম লিখতে পেরেছে; সমতাকরণ আরও অনুশীলন দরকার।', proactive=True)
    stats['consultations'] += 1
    r, _ = request(by_kind['high_perf_gap'][0], day(7, 20), 'chemistry', topic='জারণ-বিজারণ', chapter='রাসায়নিক বিক্রিয়া', reasons=('concept',),
                   wants=('written',), status='resolved', text='জারক আর বিজারক কোনটা কোনটা গুলিয়ে ফেলি। মনে রাখার কোনো উপায় আছে?')
    msg(r, C, 'teacher', 'মনে রাখো: যে ইলেকট্রন নেয় সে জারক (নিজে বিজারিত হয়)। "নেয় = জারক" দিয়ে মনে রাখো।', day(7, 21), kind='explanation')
    msg(r, by_kind['high_perf_gap'][0]['u'], 'student', 'বুঝেছি ম্যাম, ধন্যবাদ!', day(7, 22))
    stats['requests'] += 1; stats['conversations'] += 1

    # ten requests still open, with different reasons, scopes and states
    open_cases = [
        (by_kind['diagram_weak'][0], 'physics', dict(scope='question', title=E1, q_index=7, topic='বর্তনী চিত্র', chapter='চল বিদ্যুৎ',
         reasons=('diagram', 'question'), wants=('individual',), status='consultation_scheduled',
         text='বর্তনীর ছবি দেখলে বুঝতে পারি না কোন রোধ শ্রেণিতে আর কোনটা সমান্তরালে। ছবি দেখে চেনার একটা উপায় শিখতে চাই।')),
        (by_kind['redox_weak'][0], 'chemistry', dict(scope='chapter', chapter='রাসায়নিক বিক্রিয়া', topic='জারণ-বিজারণ',
         reasons=('concept', 'another_explanation'), wants=('written', 'practice'), status='in_progress',
         text='ম্যাম, জারণ সংখ্যা বের করতে গেলে চিহ্ন (+/−) গুলিয়ে ফেলি। আরেকটু অনুশীলন দরকার।')),
        (by_kind['algebra_weak'][0], 'math', dict(scope='topic', topic='উৎপাদকে বিশ্লেষণ', chapter='বীজগাণিতিক রাশি',
         reasons=('concept',), wants=('practice',), status='viewed', text='মধ্যপদ বিভক্তি করতে গেলে কোন দুটি সংখ্যা নেব বুঝতে পারি না।')),
        (by_kind['unit_weak'][0], 'physics', dict(scope='question', title=E3, q_index=4, topic='এককের রূপান্তর', chapter='ভৌত রাশি এবং পরিমাপ',
         reasons=('calculation',), wants=('written',), status='awaiting_student', text='km/h থেকে m/s করতে কখন ৫/১৮ দিয়ে গুণ আর কখন ভাগ করব?')),
        (by_kind['mcq_strong_cq_weak'][0], 'math', dict(scope='cq_part', title=E3, q_index=8, part='ঘ', topic='উৎপাদকে বিশ্লেষণ',
         chapter='বীজগাণিতিক রাশি', reasons=('question', 'another_explanation'), wants=('written', 'individual'), status='new',
         text='MCQ পারি কিন্তু সৃজনশীলের ঘ অংশে কী লিখতে হবে বুঝি না। কয়টা ধাপ লিখলে পুরো নম্বর পাব?')),
        (by_kind['needs_confidence'][0], 'physics', dict(scope='exam', title=E3, reasons=('shy', 'consultation'), wants=('individual',),
         status='consultation_scheduled', text='স্যার, ক্লাসে সবার সামনে প্রশ্ন করতে লজ্জা লাগে। আলাদা করে একটু সময় দিলে খুব উপকার হতো।')),
        (by_kind['math_strong_chem_weak'][1], 'chemistry', dict(scope='subject', reasons=('concept',), wants=('group', 'practice'),
         status='new', text='গণিতে ভালো করি কিন্তু রসায়নের সমীকরণ মেলাতে পারি না। গ্রুপে অনুশীলন হলে যোগ দিতে চাই।')),
        (by_kind['declining'][1], 'physics', dict(scope='exam', title=E3, reasons=('other',), wants=('individual',), status='new',
         text='আগের পরীক্ষাগুলোতে ভালো করছিলাম, এবার নম্বর অনেক কমে গেছে। কোথায় সমস্যা হচ্ছে বুঝতে চাই।')),
        (by_kind['skipper'][1], 'chemistry', dict(scope='subject', reasons=('question', 'other'), wants=('written',), status='new',
         text='রসায়ন কুইজটা দিতে পারিনি, অসুস্থ ছিলাম। কী কী পড়তে হবে জানালে ভালো হয়।')),
        (by_kind['trig_weak'][1], 'math', dict(scope='topic', topic='ত্রিকোণমিতিক অনুপাত', chapter='ত্রিকোণমিতিক অনুপাত',
         reasons=('concept', 'diagram'), wants=('individual',), status='consultation_scheduled',
         text='ত্রিভুজের কোন বাহু লম্ব আর কোনটা ভূমি, কোণ বদলালে গুলিয়ে যায়।')),
        (by_kind['improving'][0], 'physics', dict(scope='topic', topic='রোধের সমবায়', chapter='চল বিদ্যুৎ', reasons=('calculation',),
         wants=('practice',), status='reassessment_required', text='সেশনের পর কিছুটা বুঝেছি, আরও কয়েকটা অঙ্ক করতে চাই।')),
    ]
    opened = {}
    for n, (st, subj, kw) in enumerate(open_cases):
        r, teacher = request(st, day(4 - n % 4, 19, 5 * n), subj, **kw)
        opened[st['i']] = (r, teacher)
        stats['requests'] += 1
    # conversations on some of them
    r, t = opened[by_kind['redox_weak'][0]['i']]
    msg(r, t, 'teacher', 'চিহ্ন মনে রাখতে: যৌগের সব জারণ সংখ্যার যোগফল শূন্য। আগে জানা মৌলগুলো (O = −2, H = +1) বসাও, তারপর বাকিটা বের করো।', day(3, 20), kind='explanation')
    msg(r, by_kind['redox_weak'][0]['u'], 'student', 'ম্যাম, KMnO₄ এ Mn এর মান +৭ পেলাম, ঠিক আছে?', day(3, 21))
    msg(r, t, 'teacher', 'একদম ঠিক! আরও ৫টি অনুশীলন দিলাম।', day(2, 18))
    reassess(t, by_kind['redox_weak'][0], 'জারণ-বিজারণ', day(2, 18, 5), kind='practice', note_text='জারণ সংখ্যার ৫টি অনুশীলন। শেষ হলে জমা দিও।')
    stats['conversations'] += 1
    r, t = opened[by_kind['unit_weak'][0]['i']]
    msg(r, t, 'teacher', 'km/h → m/s করতে ৫/১৮ দিয়ে গুণ, m/s → km/h করতে ১৮/৫ দিয়ে গুণ। ৭২ km/h কে নিজে একবার m/s এ করে আমাকে উত্তরটা লিখে পাঠাও তো।', day(1, 19))
    stats['conversations'] += 1
    r, t = opened[by_kind['diagram_weak'][0]['i']]
    msg(r, t, 'teacher', 'ছবিতে আঙুল দিয়ে প্রবাহের পথ ধরে যাও: একটাই পথ হলে শ্রেণি, পথ ভাগ হলে সমান্তরাল। বৃহস্পতিবার সেশনে ছবি নিয়ে অনুশীলন করব।', day(2, 20), kind='explanation')
    msg(r, by_kind['diagram_weak'][0]['u'], 'student', 'আচ্ছা স্যার, সেশনে আসব।', day(2, 21))
    stats['conversations'] += 1
    r, t = opened[by_kind['algebra_weak'][0]['i']]
    msg(r, t, 'teacher', 'দুর্বল বলে মনে হচ্ছে না, শুধু নিয়মটা বসেনি। আগে ৫টি অনুশীলন করো।', day(1, 17), private=True)

    # scheduled consultations (individual, online, group, and one the teacher started without a request)
    st = by_kind['diagram_weak'][0]
    consult(T, [st], bd_at(today + timedelta(days=2), 13, 30), 'বর্তনী চিত্র', 'physics', location='রুম ২০৪',
            instructions='বইয়ের ১১ অধ্যায়ের বর্তনী চিত্রগুলো দেখে আসবে।', request=opened[st['i']][0])
    st = by_kind['needs_confidence'][0]
    consult(T, [st], bd_at(today + timedelta(days=1), 20, 0), 'পরীক্ষার প্রস্তুতি', 'physics', mode='online',
            location='https://meet.google.com/demo-bondhu-01', instructions='অনলাইনে ২০ মিনিট কথা বলব। ক্যামেরা চালু না করলেও চলবে।',
            private='আত্মবিশ্বাসের অভাব; আলাদা মনোযোগ দরকার।', request=opened[st['i']][0], minutes=20)
    st = by_kind['trig_weak'][1]
    consult(M, [st], bd_at(today + timedelta(days=2), 12, 0), 'ত্রিকোণমিতিক অনুপাত', 'math', location='গণিত কক্ষ',
            instructions='ত্রিকোণমিতির চার্টটা সাথে আনবে।', request=opened[st['i']][0])
    unit_group = [by_kind['unit_weak'][0], by_kind['unit_weak'][1]]
    consult(T, unit_group, bd_at(today + timedelta(days=3), 14, 0), 'এককের রূপান্তর', 'physics', kind='group', location='রুম ২০৪',
            instructions='এককের রূপান্তরের ছোট টেবিল বানাব। খাতা আনবে।', minutes=40)
    st = by_kind['declining'][0]
    consult(T, [st], bd_at(today + timedelta(days=1), 14, 30), 'সাম্প্রতিক পরীক্ষায় নম্বর কমে যাওয়া', 'physics', location='শিক্ষক কক্ষ',
            instructions='গত তিনটি পরীক্ষার খাতা নিয়ে এসো, একসাথে দেখব।', private='পরপর তিন পরীক্ষায় নম্বর কমছে; নিজে থেকে ডাকা হলো।', proactive=True)
    st = by_kind['improving'][0]
    a = reassess(T, st, 'রোধের সমবায়', day(1, 18), note_text='সেশনের পর ৪টি প্রশ্নের পুনঃমূল্যায়ন।', r=opened[st['i']][0])
    stats['consultations'] += 5
    db.commit()
    return dict(made, **stats, teachers=[t.name for t in teachers.values()])


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    import logging
    logging.getLogger('httpx').setLevel(logging.WARNING)
    with TestClient(app), SessionLocal() as db:   # startup creates the new tables and columns
        campus = db.scalar(select(Campus).where(Campus.name == CAMPUS_NAME))
        if campus is None:
            sys.exit(f'No institution named {CAMPUS_NAME!r}. Run tools.seed_demo_students first.')
        exists = db.scalar(select(CampusExam.id).where(CampusExam.campus_id == campus.id, CampusExam.title.in_(TITLES)))
        if exists and '--force' not in sys.argv:
            print('The support demo is already in this database. Use --force to take it out and add it again.')
            return
        if exists:
            print('removed', remove(db, campus))
        print('added', seed(db, campus))


if __name__ == '__main__':
    main()
