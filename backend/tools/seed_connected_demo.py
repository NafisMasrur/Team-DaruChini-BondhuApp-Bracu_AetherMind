"""DEMO DATA (illustrative, not real people or results): the "Connected Learning" story for Demo Day.

One student, তাসনিম আক্তার (ডেমো) (01999000001), with one Bondhu account connected to:

    X School (school)          রহমান স্যার        Physics      the existing X School demo teacher 01700000002,
                                                                 shown under this name for the story
    Private tuition            আহমেদ স্যার        Physics      01811000002, now dual-role: also teaches
                                                                 Physics in X School Class 10 Science B
    Private tuition            নুসরাত ম্যাম       Chemistry    01811000003
    ABC Coaching Centre        করিম স্যার         Higher Math  01811000001 (was "রহমান স্যার (গণিত)"),
                                                                 dual-role: coaching centre + his own private batches
    Bondhu AI                  personal learning assistant

It only reuses what tools/seed_teacher_demo.py and tools/seed_support_demo.py made. It renames three demo
teacher accounts, makes two of them dual-role, enrolls তাসনিম in the coaching centre, ends her two extra private
links that are not in the story (to the math tutors), and adds one upcoming coaching exam marked "(ডেমো)".
Arif's completed reassessment (30% before, 4/5 = 80% after) was already seeded and is left as it is.

    cd backend
    .venv\\Scripts\\python.exe -m tools.seed_connected_demo           # apply (safe to run again)
    .venv\\Scripts\\python.exe -m tools.seed_connected_demo --undo    # put the old names and links back

Back up backend\\bondhu.db first.
"""
import os
import sys
import time
from datetime import datetime

os.environ.setdefault('DATABASE_URL', 'sqlite:///./bondhu.db')
os.environ.setdefault('LLM_PROVIDER', 'none')
os.environ.setdefault('GEMINI_API_KEY', '')

from sqlalchemy import select  # noqa: E402

from app.bdtime import BD  # noqa: E402
from app.campus_models import Campus, CampusExam, CampusSection, CampusStaff, Enrollment, SectionTeacher  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402, F401  (creates tables)
from app.models import User  # noqa: E402
from app.teacher_models import TeacherConsultation, TeacherConsultationStudent, TeacherProfile, TeacherStudentConnection  # noqa: E402

TASNIM = '01999000001'
RAHMAN, AHMED, KARIM = '01700000002', '01811000002', '01811000001'
NAMES = {RAHMAN: ('রহমান স্যার (Demo Teacher)', 'Demo Teacher'),
         AHMED: ('আহমেদ স্যার (পদার্থ)', 'আহমেদ স্যার (পদার্থ)'),
         KARIM: ('করিম স্যার (উচ্চতর গণিত)', 'রহমান স্যার (গণিত)')}
TYPES = {AHMED: ('both', 'individual'), KARIM: ('both', 'individual')}
BIOS = {KARIM: ('করিম স্যার — ABC Coaching Centre-এ উচ্চতর গণিত পড়ান, নিজের প্রাইভেট ব্যাচও আছে।', 'রহমান স্যার (গণিত) — অভিজ্ঞ math, higher_math শিক্ষক।'),
        AHMED: ('আহমেদ স্যার — X School-এ পদার্থবিজ্ঞান পড়ান, বিকেলে নিজের প্রাইভেট ব্যাচ।', 'আহমেদ স্যার (পদার্থ) — অভিজ্ঞ physics শিক্ষক।')}
COACHING_EXAM = 'উচ্চতর গণিত সাপ্তাহিক টেস্ট (ডেমো)'
HM = [  # authored by hand, answers checked by hand
    ('log₂ 8 এর মান কত?', ['৩', '৪', '২', '৮'], 0, 'লগারিদম', '2³ = 8, তাই log₂ 8 = 3।'),
    ('A = {1, 2, 3} সেটের উপসেট কয়টি?', ['৬', '৮', '৯', '৩'], 1, 'সেট ও ফাংশন', 'n টি উপাদানের সেটের উপসেট 2ⁿ টি; 2³ = 8।'),
    ('2, 6, 18, ... গুণোত্তর ধারার সাধারণ অনুপাত কত?', ['৩', '৪', '২', '১২'], 0, 'অনুক্রম ও ধারা', '6 ÷ 2 = 3।'),
    ('sin²θ + cos²θ = ?', ['০', '১', '২', 'tan θ'], 1, 'ত্রিকোণমিতি', 'এটি মৌলিক ত্রিকোণমিতিক অভেদ।'),
    ('f(x) = 2x + 3 হলে f(2) = ?', ['৫', '৬', '৭', '৮'], 2, 'সেট ও ফাংশন', '2 × 2 + 3 = 7।'),
]


def bd(y, m, d, h=0, mi=0):
    return datetime(y, m, d, h, mi, tzinfo=BD).timestamp()


def user(db, phone):
    u = db.scalar(select(User).where(User.phone == phone))
    if not u:
        raise SystemExit(f'Demo account {phone} is missing. Run tools.seed_teacher_demo and tools.seed_support_demo first.')
    return u


def staff(db, campus, u, section, subject):
    if not db.scalar(select(CampusStaff.id).where(CampusStaff.campus_id == campus.id, CampusStaff.user_id == u.id)):
        db.add(CampusStaff(campus_id=campus.id, user_id=u.id, role='teacher'))
    if not db.scalar(select(SectionTeacher.id).where(SectionTeacher.section_id == section.id, SectionTeacher.user_id == u.id,
                                                     SectionTeacher.subject == subject)):
        db.add(SectionTeacher(section_id=section.id, user_id=u.id, subject=subject))


def apply(db):
    school = db.scalar(select(Campus).where(Campus.name == 'X School'))
    coaching = db.scalar(select(Campus).where(Campus.kind == 'coaching', Campus.name == 'ABC Coaching Centre'))
    if not school or not coaching:
        raise SystemExit('X School or ABC Coaching Centre is missing.')
    school.kind = 'school'
    for phone, (new, _old) in NAMES.items():
        user(db, phone).name = new
    for phone, (new, _old) in TYPES.items():
        tp = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user(db, phone).id))
        if tp:
            tp.teacher_type = new
            tp.bio = BIOS[phone][0]
    sec_b = db.scalar(select(CampusSection).where(CampusSection.campus_id == school.id, CampusSection.klass == '10',
                                                  CampusSection.section == 'B'))
    sec_c = db.scalar(select(CampusSection).where(CampusSection.campus_id == coaching.id))
    staff(db, school, user(db, AHMED), sec_b, 'পদার্থবিজ্ঞান')
    staff(db, coaching, user(db, KARIM), sec_c, 'উচ্চতর গণিত')

    t = user(db, TASNIM)
    for phone in (RAHMAN, KARIM):   # not part of the story: her math links to the two math tutors
        c = db.scalar(select(TeacherStudentConnection).where(TeacherStudentConnection.student_id == t.id,
                                                             TeacherStudentConnection.teacher_id == user(db, phone).id))
        if c and c.status == 'active':
            c.status, c.decided_at = 'revoked', time.time()
    label = f'{sec_c.klass} · {sec_c.group} · {sec_c.section}'.replace('Class Class', 'Class')
    if not label.startswith('Class'):
        label = 'Class ' + label
    m = db.scalar(select(Enrollment).where(Enrollment.campus_id == coaching.id, Enrollment.user_id == t.id))
    if not m:
        db.add(Enrollment(campus_id=coaching.id, user_id=t.id, classroom=label, section_id=sec_c.id, roll='07', status='active',
                          requested_at=time.time(), decided_at=time.time(), decision_note=''))
    else:
        m.status, m.classroom = 'active', label
    if not db.scalar(select(CampusExam.id).where(CampusExam.campus_id == coaching.id, CampusExam.title == COACHING_EXAM)):
        db.add(CampusExam(campus_id=coaching.id, title=COACHING_EXAM, classroom=label, section_id=sec_c.id, duration_minutes=20,
                          opens_at=bd(2026, 12, 24, 18), closes_at=bd(2026, 12, 24, 23, 59), release_after='close',
                          questions=[dict(text=q, subject='higher_math', topic=topic, question_type=topic, options=o, correct=c,
                                          concept=why, solution='', video_id=None, video_start=0, simulation_id=None)
                                     for q, o, c, topic, why in HM]))
    for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == coaching.id, CampusExam.title == COACHING_EXAM)):
        e.opens_at, e.closes_at, e.classroom = bd(2026, 12, 24, 18), bd(2026, 12, 24, 23, 59), label
    # Ahmed Sir's scheduled consultation with তাসনিম stays in the future for Demo Day (21 Dec 2026)
    ahmed = user(db, AHMED)
    for k in db.scalars(select(TeacherConsultation).join(TeacherConsultationStudent, TeacherConsultationStudent.consultation_id == TeacherConsultation.id)
                        .where(TeacherConsultation.teacher_id == ahmed.id, TeacherConsultationStudent.user_id == t.id,
                               TeacherConsultation.status == 'scheduled')):
        k.starts_at = bd(2026, 12, 22, 17)
    db.commit()
    print('Connected Learning demo applied: তাসনিম -> X School (রহমান স্যার), আহমেদ স্যার, নুসরাত ম্যাম, ABC Coaching (করিম স্যার).')


def undo(db):
    for phone, (_new, old) in NAMES.items():
        user(db, phone).name = old
    for phone, (_new, old) in TYPES.items():
        tp = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user(db, phone).id))
        if tp:
            tp.teacher_type = old
            tp.bio = BIOS[phone][1]
    school = db.scalar(select(Campus).where(Campus.name == 'X School'))
    coaching = db.scalar(select(Campus).where(Campus.kind == 'coaching', Campus.name == 'ABC Coaching Centre'))
    school.kind = 'college'
    t = user(db, TASNIM)
    for phone in (RAHMAN, KARIM):
        c = db.scalar(select(TeacherStudentConnection).where(TeacherStudentConnection.student_id == t.id,
                                                             TeacherStudentConnection.teacher_id == user(db, phone).id))
        if c:
            c.status = 'active'
    for camp, phone in ((school, AHMED), (coaching, KARIM)):
        u = user(db, phone)
        for st in db.scalars(select(SectionTeacher).join(CampusSection, CampusSection.id == SectionTeacher.section_id)
                             .where(CampusSection.campus_id == camp.id, SectionTeacher.user_id == u.id)):
            db.delete(st)
        for st in db.scalars(select(CampusStaff).where(CampusStaff.campus_id == camp.id, CampusStaff.user_id == u.id)):
            db.delete(st)
    for m in db.scalars(select(Enrollment).where(Enrollment.campus_id == coaching.id, Enrollment.user_id == t.id)):
        db.delete(m)
    for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == coaching.id, CampusExam.title == COACHING_EXAM)):
        db.delete(e)
    for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == coaching.id, CampusExam.title == COACHING_EXAM)):
        e.opens_at, e.closes_at, e.classroom = bd(2026, 12, 24, 18), bd(2026, 12, 24, 23, 59), label
    # Ahmed Sir's scheduled consultation with তাসনিম stays in the future for Demo Day (21 Dec 2026)
    ahmed = user(db, AHMED)
    for k in db.scalars(select(TeacherConsultation).join(TeacherConsultationStudent, TeacherConsultationStudent.consultation_id == TeacherConsultation.id)
                        .where(TeacherConsultation.teacher_id == ahmed.id, TeacherConsultationStudent.user_id == t.id,
                               TeacherConsultation.status == 'scheduled')):
        k.starts_at = bd(2026, 12, 22, 17)
    db.commit()
    print('Connected Learning demo undone.')


if __name__ == '__main__':
    with SessionLocal() as s:
        undo(s) if '--undo' in sys.argv else apply(s)
