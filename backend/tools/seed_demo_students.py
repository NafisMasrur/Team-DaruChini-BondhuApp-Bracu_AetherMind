"""DEMO DATA for the institution portals: the demo organization "X School" with 40 demo students.

This data is kept on purpose: it is what we use to show the /college and /student features
(Demo Day 21 Dec 2026 and after). Nothing in the app deletes it, and no "remove dummy data"
step may touch it. It lives in the local SQLite file, so it survives server restarts.

    cd backend
    .venv\\Scripts\\python.exe -m tools.seed_demo_students --refresh  # keep the data, just rename to X School,
                                                                     # keep the trial and the open exam open
    .venv\\Scripts\\python.exe -m tools.seed_demo_students            # rebuild the demo data from scratch
    .venv\\Scripts\\python.exe -m tools.seed_demo_students --remove --yes-delete-demo-data
                                                                     # take every demo row out (only on purpose)

Only for the LOCAL database (DATABASE_URL, default sqlite:///./bondhu.db). Back it up first.

What it does
  * names the demo organization "X School" (an older "Demo College (local)" row is renamed)
  * extends its trial to 31 Jan 2027 (Bangladesh time), so the portal stays open
  * adds two sections (Class 10 Science B, Class 9 Science A) next to the existing Class 10 Science A,
    and assigns the demo teacher to Class 10 Science B as well
  * registers 40 students through the real API (phone 01999000001-01999000040, PIN 2468,
    every name ends in "(ডেমো)"), joins each with its section's secret code, and approves the
    request as the admin, with a roll number
  * gives them 4 finished class tests over the last 2.5 weeks (per section), one exam that is open
    now (until the trial ends) and one upcoming exam (after Demo Day) (every demo exam title ends in "(ডেমো)"), with varied results:
    strong, average and struggling students, some missed exams and unanswered questions
  * school-day attendance for the last 3 weeks (Friday and Saturday off), a few teacher
    consultations (with a private note and a message for the student), and some personal
    practice on each student's own Bondhu account

Running it again first removes the old demo students and demo exams, so it never doubles up.
It is deterministic (fixed random seed). It never touches real accounts or non-demo exams.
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

from app.auth import make_token  # noqa: E402
from app.bdtime import BD, today as bd_today  # noqa: E402
from app.campus_models import (Attendance, Campus, CampusExam, CampusSection, CampusSitting,  # noqa: E402
                               Enrollment, Intervention, RecoveryCredit, SectionTeacher)
from app.db import Base, SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Attempt, Question, User  # noqa: E402
from app.routers.campus import finish  # noqa: E402

CAMPUS_NAME = 'X School'
OLD_NAMES = ('Demo College (local)',)   # earlier name of the same demo organization
TEACHER_PHONE = '01700000002'
PHONE_PREFIX = '01999000'
TAG = '(ডেমো)'
PIN = '2468'
TRIAL_END = datetime(2027, 1, 31, 23, 59, 59, tzinfo=BD).timestamp()
DEMO_DAY = datetime(2026, 12, 21, tzinfo=BD).date()
NEW_SECTIONS = [('10', 'Science', 'B'), ('9', 'Science', 'A')]

NAMES = ['তাসনিম রহমান', 'আরিফ হোসেন', 'নুসরাত জাহান', 'সাকিব আল হাসান', 'মাহমুদা আক্তার', 'রাকিবুল ইসলাম', 'সুমাইয়া খাতুন', 'ফাহিম মাহমুদ',
         'জান্নাতুল ফেরদৌস', 'তানভীর আহমেদ', 'মারিয়া সুলতানা', 'ইমরান কবির', 'আফসানা মিমি', 'রিফাত হাসান', 'সাদিয়া ইসলাম', 'নাঈম উদ্দিন',
         'ফারজানা ইয়াসমিন', 'শাহরিয়ার নাফিস', 'তাহমিনা বেগম', 'মেহেদী হাসান', 'রুমানা আফরোজ', 'আসিফ ইকবাল', 'নাদিয়া চৌধুরী', 'জাহিদ হাসান',
         'লামিয়া আক্তার', 'সজীব দাস', 'প্রিয়াঙ্কা সরকার', 'মিনহাজুল আবেদীন', 'ইশরাত জাহান', 'রাহাত খান', 'সানজিদা আলম', 'তৌহিদুল ইসলাম',
         'অর্পিতা রায়', 'মুশফিকুর রহিম', 'শারমিন সুলতানা', 'আবির হাসান', 'ঐশী দেব', 'কামরুল হাসান', 'রিয়া মজুমদার', 'হাসিবুল হক']

# ---------------------------------------------------------------- the question papers
def q(subject, topic, qtype, text, options, correct, concept='', solution=''):
    return dict(text=text, subject=subject, topic=topic, question_type=qtype, options=options, correct=correct,
                concept=concept, solution=solution, video_id=None, video_start=0, simulation_id=None)


TRIG = [
    q('math', 'ত্রিকোণমিতিক অনুপাত', 'আদর্শ কোণের মান', 'sin 30° এর মান কত?', ['১/২', '√৩/২', '১', '০'], 0, 'আদর্শ কোণ ০°, ৩০°, ৪৫°, ৬০°, ৯০°-এর sin মান যথাক্রমে ০, ১/২, ১/√২, √৩/২, ১।'),
    q('math', 'ত্রিকোণমিতিক অনুপাত', 'আদর্শ কোণের মান', 'tan 45° এর মান কত?', ['০', '১', '√৩', '১/√৩'], 1, 'tan 45° = sin 45° / cos 45° = ১।'),
    q('math', 'ত্রিকোণমিতিক অনুপাত', 'আদর্শ কোণের মান', 'cos 60° এর মান কত?', ['১/২', '√৩/২', '০', '১'], 0, 'cos 60° = sin 30° = ১/২।'),
    q('math', 'ত্রিকোণমিতিক অনুপাত', 'ত্রিকোণমিতিক অভেদ', 'sin²θ + cos²θ = কত?', ['০', '১', '২', 'tan θ'], 1, 'পিথাগোরাসের উপপাদ্য থেকে sin²θ + cos²θ = ১।'),
    q('math', 'উচ্চতা ও দূরত্ব', 'একটি কোণ দিয়ে উচ্চতা নির্ণয়', 'একটি মিনারের পাদদেশ থেকে ৩০ মিটার দূরের একটি বিন্দুতে মিনারের শীর্ষের উন্নতি কোণ ৪৫° হলে মিনারের উচ্চতা কত?',
      ['১৫ মিটার', '৩০ মিটার', '৩০√৩ মিটার', '৬০ মিটার'], 1, 'উচ্চতা = দূরত্ব × tan(উন্নতি কোণ)।', 'tan 45° = উচ্চতা / ৩০\nউচ্চতা = ৩০ × ১ = ৩০ মিটার'),
    q('math', 'উচ্চতা ও দূরত্ব', 'একটি কোণ দিয়ে উচ্চতা নির্ণয়', 'একটি গাছ থেকে ২০ মিটার দূরে গাছের মাথার উন্নতি কোণ ৬০° হলে গাছের উচ্চতা কত?',
      ['২০ মিটার', '১০√৩ মিটার', '২০√৩ মিটার', '৪০ মিটার'], 2, 'উচ্চতা = দূরত্ব × tan(উন্নতি কোণ)।', 'tan 60° = উচ্চতা / ২০\nউচ্চতা = ২০√৩ মিটার'),
    q('math', 'উচ্চতা ও দূরত্ব', 'মই ও দেয়ালের সমস্যা', '১০ মিটার লম্বা একটি মই ভূমির সাথে ৩০° কোণ করে দেয়ালে হেলান দেওয়া। মইটি দেয়ালের কত উচ্চতায় পৌঁছেছে?',
      ['৫ মিটার', '৫√৩ মিটার', '১০ মিটার', '২০ মিটার'], 0, 'মই অতিভুজ, দেয়ালের উচ্চতা লম্ব: উচ্চতা = মই × sin(কোণ)।', 'sin 30° = উচ্চতা / ১০\nউচ্চতা = ১০ × ১/২ = ৫ মিটার'),
    q('math', 'উচ্চতা ও দূরত্ব', 'অবনতি কোণ', '৫০ মিটার উঁচু একটি ছাদ থেকে মাটির একটি বিন্দুর অবনতি কোণ ৪৫° হলে বিন্দুটি দালান থেকে কত দূরে?',
      ['২৫ মিটার', '৫০ মিটার', '৫০√৩ মিটার', '১০০ মিটার'], 1, 'অবনতি কোণ = ঐ বিন্দু থেকে উন্নতি কোণ (একান্তর কোণ)।', 'tan 45° = ৫০ / দূরত্ব\nদূরত্ব = ৫০ মিটার'),
]
ALGEBRA = [
    q('math', 'সরল সমীকরণ', 'এক চলকের সমীকরণ সমাধান', '2x + 3 = 11 হলে x = কত?', ['৩', '৪', '৫', '৭'], 1, 'পক্ষান্তর করে চলককে একদিকে আনো।', '2x = 11 − 3 = 8\nx = 4'),
    q('math', 'সরল সমীকরণ', 'এক চলকের সমীকরণ সমাধান', '5x − 7 = 3x + 5 হলে x = কত?', ['৪', '৫', '৬', '১২'], 2, 'x-এর পদ একদিকে, ধ্রুবক অন্যদিকে।', '5x − 3x = 5 + 7\n2x = 12\nx = 6'),
    q('math', 'সরল সমীকরণ', 'এক চলকের সমীকরণ সমাধান', 'x/3 = 4 হলে x = কত?', ['৭', '১২', '৪/৩', '১'], 1, 'উভয় পক্ষকে ৩ দিয়ে গুণ করো।', 'x = 4 × 3 = 12'),
    q('math', 'বীজগাণিতিক সূত্র', 'বর্গের সূত্র', '(a + b)² = কত?', ['a² + b²', 'a² + 2ab + b²', 'a² − 2ab + b²', '2a + 2b'], 1, '(a + b)² = a² + 2ab + b²।'),
    q('math', 'বীজগাণিতিক সূত্র', 'বর্গের সূত্র', '(a − b)² = কত?', ['a² − b²', 'a² + 2ab + b²', 'a² − 2ab + b²', 'a² + b²'], 2, '(a − b)² = a² − 2ab + b²।'),
    q('math', 'বীজগাণিতিক সূত্র', 'উৎপাদকে বিশ্লেষণ', 'a² − b² এর উৎপাদক কোনটি?', ['(a − b)²', '(a + b)(a − b)', '(a + b)²', 'a(a − b)'], 1, 'দুটি বর্গের অন্তর = যোগফল × বিয়োগফল।'),
    q('math', 'সরল সহসমীকরণ', 'অপনয়ন পদ্ধতি', 'x + y = 10 এবং x − y = 2 হলে x = কত?', ['৪', '৬', '৮', '১২'], 1, 'দুটি সমীকরণ যোগ করলে y বাদ যায়।', '2x = 12\nx = 6'),
    q('math', 'সরল সহসমীকরণ', 'অপনয়ন পদ্ধতি', 'x + y = 7 এবং x − y = 1 হলে y = কত?', ['৩', '৪', '৬', '৮'], 0, 'দুটি সমীকরণ বিয়োগ করলে x বাদ যায়।', '2y = 6\ny = 3'),
]
PHYSICS = [
    q('physics', 'গতি', 'দ্রুতি নির্ণয়', 'একটি বস্তু ২০ সেকেন্ডে ১০০ মিটার পথ অতিক্রম করলে এর গড় দ্রুতি কত?', ['২ m/s', '৫ m/s', '২০ m/s', '২০০০ m/s'], 1, 'দ্রুতি = দূরত্ব / সময়।', 'দ্রুতি = ১০০ / ২০ = ৫ m/s'),
    q('physics', 'গতি', 'একক ও মাত্রা', 'বেগের SI একক কোনটি?', ['m/s', 'm/s²', 'N', 'J'], 0, 'বেগ = সরণ / সময়, তাই একক m/s।'),
    q('physics', 'গতি', 'একক ও মাত্রা', 'ত্বরণের SI একক কোনটি?', ['m/s', 'm/s²', 'N', 'kg'], 1, 'ত্বরণ = বেগের পরিবর্তন / সময়, তাই m/s²।'),
    q('physics', 'গতি', 'গতির সমীকরণ', 'স্থির অবস্থা থেকে ২ m/s² সুষম ত্বরণে চলা একটি গাড়ির ৫ সেকেন্ড পরে বেগ কত?', ['৫ m/s', '৭ m/s', '১০ m/s', '২৫ m/s'], 2, 'v = u + at।', 'v = ০ + ২ × ৫ = ১০ m/s'),
    q('physics', 'বল', 'F = ma প্রয়োগ', '৫ kg ভরের বস্তুতে ৪ m/s² ত্বরণ সৃষ্টি করতে কত বল লাগবে?', ['১.২৫ N', '৯ N', '২০ N', '৪০ N'], 2, 'নিউটনের দ্বিতীয় সূত্র: F = ma।', 'F = ৫ × ৪ = ২০ N'),
    q('physics', 'বল', 'F = ma প্রয়োগ', '২ kg ভরের বস্তুতে ১০ N বল প্রয়োগ করলে ত্বরণ কত?', ['৫ m/s²', '৮ m/s²', '১২ m/s²', '২০ m/s²'], 0, 'a = F / m।', 'a = ১০ / ২ = ৫ m/s²'),
    q('physics', 'বল', 'নিউটনের সূত্রের ধারণা', 'বস্তুর জড়তার পরিমাপ কোনটি?', ['বেগ', 'ভর', 'বল', 'ত্বরণ'], 1, 'ভর যত বেশি, জড়তা তত বেশি।'),
    q('physics', 'বল', 'নিউটনের সূত্রের ধারণা', '"প্রত্যেক ক্রিয়ারই একটি সমান ও বিপরীত প্রতিক্রিয়া আছে" — এটি নিউটনের কোন সূত্র?', ['প্রথম সূত্র', 'দ্বিতীয় সূত্র', 'তৃতীয় সূত্র', 'মহাকর্ষ সূত্র'], 2, 'নিউটনের তৃতীয় সূত্র।'),
]
CHEMISTRY = [
    q('chemistry', 'মোল ধারণা', 'অ্যাভোগাড্রো সংখ্যা', '১ মোল পদার্থে কতটি কণা থাকে?', ['৬.০২২ × ১০²³', '৩.০১১ × ১০²³', '১ × ১০²³', '৬.০২২ × ১০²²'], 0, '১ মোল = অ্যাভোগাড্রো সংখ্যক (৬.০২২ × ১০²³) কণা।'),
    q('chemistry', 'মোল ধারণা', 'আণবিক ভর নির্ণয়', 'H₂O এর আণবিক ভর কত? (H = 1, O = 16)', ['১০', '১৬', '১৮', '২০'], 2, 'আণবিক ভর = পরমাণুগুলোর ভরের যোগফল।', '২ × ১ + ১৬ = ১৮'),
    q('chemistry', 'মোল ধারণা', 'আণবিক ভর নির্ণয়', 'CO₂ এর আণবিক ভর কত? (C = 12, O = 16)', ['২৮', '৩২', '৪৪', '৪৬'], 2, 'আণবিক ভর = পরমাণুগুলোর ভরের যোগফল।', '১২ + ২ × ১৬ = ৪৪'),
    q('chemistry', 'মোল ধারণা', 'ভর থেকে মোল সংখ্যা', '৩৬ g পানিতে কত মোল পানি আছে?', ['১', '২', '৩', '১৮'], 1, 'মোল সংখ্যা = ভর / আণবিক ভর।', '৩৬ / ১৮ = ২ মোল'),
    q('chemistry', 'মোল ধারণা', 'ভর থেকে মোল সংখ্যা', '৮৮ g CO₂ এ কত মোল CO₂ আছে?', ['১', '২', '৪', '৪৪'], 1, 'মোল সংখ্যা = ভর / আণবিক ভর।', '৮৮ / ৪৪ = ২ মোল'),
    q('chemistry', 'মোল ধারণা', 'ভর থেকে মোল সংখ্যা', '৪ g হাইড্রোজেন গ্যাসে (H₂) কত মোল আছে?', ['১', '২', '৪', '৮'], 1, 'H₂ এর আণবিক ভর ২।', '৪ / ২ = ২ মোল'),
    q('chemistry', 'মোল ধারণা', 'আণবিক ভর নির্ণয়', '১ মোল NaCl এর ভর কত? (Na = 23, Cl = 35.5)', ['৩৫.৫ g', '৫৮.৫ g', '৬২ g', '৭১ g'], 1, '১ মোলের ভর = গ্রামে প্রকাশিত আণবিক ভর।', '২৩ + ৩৫.৫ = ৫৮.৫ g'),
    q('chemistry', 'গ্যাসের মোলার আয়তন', 'STP-তে আয়তন', 'STP-তে ১ মোল যেকোনো গ্যাসের আয়তন কত?', ['১১.২ L', '২২.৪ L', '২৪ L', '১ L'], 1, 'STP-তে ১ মোল গ্যাস = ২২.৪ লিটার।'),
]
# (title, questions, days ago, minutes)
PAST_EXAMS = [('ত্রিকোণমিতি ক্লাস টেস্ট', TRIG, 17, 20), ('বীজগণিত সাপ্তাহিক পরীক্ষা', ALGEBRA, 12, 20),
              ('গতি ও বল কুইজ', PHYSICS, 7, 15), ('মোল ধারণা পরীক্ষা', CHEMISTRY, 3, 15)]
OPEN_EXAM = ('মিশ্র রিভিশন টেস্ট', TRIG[4:] + PHYSICS[:2] + CHEMISTRY[3:5] + ALGEBRA[6:])
NEXT_EXAM = ('অর্ধবার্ষিক মডেল টেস্ট', TRIG[:2] + ALGEBRA[:2] + PHYSICS[4:6] + CHEMISTRY[:2])


def bd_at(day, hour, minute=0) -> float:
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=BD).timestamp()


def next_exam_day(today):
    return max(today + timedelta(days=4), DEMO_DAY + timedelta(days=3))


def refresh(db, campus) -> dict:
    """Keep every demo row as it is; only the name, the trial and the exam dates move."""
    campus.name = CAMPUS_NAME
    campus.access_until = max(campus.access_until, TRIAL_END)
    opened = upcoming = 0
    nd = next_exam_day(bd_today())
    for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == campus.id)):
        if not e.title.endswith(TAG):
            continue
        if e.title.startswith(OPEN_EXAM[0]):
            e.closes_at = max(e.closes_at, TRIAL_END)
            opened += 1
        elif e.title.startswith(NEXT_EXAM[0]) and not db.scalar(select(CampusSitting.id).where(CampusSitting.exam_id == e.id)):
            e.opens_at, e.closes_at = bd_at(nd, 10), bd_at(nd, 13)
            upcoming += 1
    db.commit()
    return dict(name=campus.name, trial_until=datetime.fromtimestamp(campus.access_until, BD).isoformat(),
                open_exams_until_trial_end=opened, upcoming_exams_on=nd.isoformat() if upcoming else None)


def demo_users(db):
    return list(db.scalars(select(User).where(User.phone.like(PHONE_PREFIX + '%'), User.name.like('%' + TAG))))


def remove(db, campus, drop_sections=False) -> dict:
    users = demo_users(db)
    ids = [u.id for u in users]
    exams = [e for e in db.scalars(select(CampusExam).where(CampusExam.campus_id == campus.id)) if e.title.endswith(TAG)]
    exam_ids = [e.id for e in exams]
    sittings = list(db.scalars(select(CampusSitting.id).where(CampusSitting.exam_id.in_(exam_ids) | CampusSitting.user_id.in_(ids))))
    db.execute(delete(RecoveryCredit).where(RecoveryCredit.sitting_id.in_(sittings) | RecoveryCredit.user_id.in_(ids)))
    db.execute(delete(CampusSitting).where(CampusSitting.id.in_(sittings)))
    db.execute(delete(CampusExam).where(CampusExam.id.in_(exam_ids)))
    enrollments = list(db.scalars(select(Enrollment.id).where(Enrollment.user_id.in_(ids))))
    db.execute(delete(Attendance).where(Attendance.enrollment_id.in_(enrollments)))
    db.execute(delete(Intervention).where(Intervention.user_id.in_(ids)))
    db.execute(delete(Enrollment).where(Enrollment.id.in_(enrollments)))
    # every other table that belongs to a user (personal practice, plans, feature tables ...)
    for table in reversed(Base.metadata.sorted_tables):
        if table.name != 'users' and 'user_id' in table.c:
            db.execute(table.delete().where(table.c.user_id.in_(ids)))
    db.execute(delete(User).where(User.id.in_(ids)))
    dropped = 0
    if drop_sections:
        for klass, group, sec in NEW_SECTIONS:
            s = db.scalar(select(CampusSection).where(CampusSection.campus_id == campus.id, CampusSection.klass == klass,
                                                      CampusSection.group == group, CampusSection.section == sec))
            if s and not db.scalar(select(Enrollment.id).where(Enrollment.section_id == s.id)) \
                    and not db.scalar(select(CampusExam.id).where(CampusExam.section_id == s.id)):
                db.execute(delete(SectionTeacher).where(SectionTeacher.section_id == s.id))
                db.delete(s)
                dropped += 1
    db.commit()
    return dict(students=len(ids), exams=len(exam_ids), sections=dropped)


def seed(client, db, campus) -> dict:
    rnd = random.Random(2026)
    campus.access_until = max(campus.access_until, TRIAL_END)
    db.commit()
    admin = {'Authorization': 'Bearer ' + make_token(db.get(User, campus.owner_id))}
    C = f'/campus/{campus.id}'

    # sections (the existing Class 10 Science A plus two more), the demo teacher also teaches 10 Science B
    for klass, group, sec in NEW_SECTIONS:
        r = client.post(C + '/sections', headers=admin, json={'klass': klass, 'group': group, 'section': sec})
        assert r.status_code in (201, 409), r.text
    sections = {(s['klass'], s['group'], s['section']): s for s in client.get(C + '/sections', headers=admin).json()}
    order = [('10', 'Science', 'A')] + NEW_SECTIONS
    missing = [k for k in order if k not in sections]
    assert not missing, f'Missing sections {missing}'
    teacher = db.scalar(select(User).where(User.phone == TEACHER_PHONE))
    if teacher:
        client.post(C + f"/sections/{sections[('10', 'Science', 'B')]['id']}/teachers", headers=admin,
                    json={'phone': TEACHER_PHONE, 'subject': 'পদার্থবিজ্ঞান'})
    for key in order:  # a disabled or expired code would stop the real join flow
        s = sections[key]
        if s['code_state'] != 'open':
            client.patch(C + f"/sections/{s['id']}/code", headers=admin, json={'active': True, 'clear_expiry': True})

    # 40 students through the real API: register -> join with the section code -> admin approves
    students = []
    split = [14, 13, 13]
    for i, name in enumerate(NAMES):
        k = 0 if i < split[0] else 1 if i < split[0] + split[1] else 2
        key = order[k]
        taken = {m.roll for m in db.scalars(select(Enrollment).where(Enrollment.section_id == sections[key]['id']))}
        roll = next(str(n) for n in range(1, 200) if str(n) not in taken)
        phone = PHONE_PREFIX + f'{i + 1:03d}'
        r = client.post('/auth/register', json={'phone': phone, 'pin': PIN, 'name': f'{name} {TAG}',
                                                'klass': int(key[0]), 'group': 'science'})
        assert r.status_code == 201, r.text
        me = {'Authorization': 'Bearer ' + r.json()['token']}
        r = client.post('/campus/join', headers=me, json={'code': sections[key]['code'], 'roll': roll})
        assert r.status_code == 200, r.text
        uid = db.scalar(select(User.id).where(User.phone == phone))
        eid = db.scalar(select(Enrollment.id).where(Enrollment.campus_id == campus.id, Enrollment.user_id == uid))
        r = client.post(C + f'/students/{eid}/decision', headers=admin, json={'action': 'approve'})
        assert r.status_code == 200, r.text
        db.expire_all()
        kind = 'strong' if i % 5 == 0 else 'weak' if i % 10 in (3, 7) or i % 7 == 6 else 'average'
        ability = {'strong': 0.9, 'average': 0.66, 'weak': 0.36}[kind] + rnd.uniform(-0.06, 0.06)
        weak_subject = rnd.choice(['math', 'physics', 'chemistry'])
        students.append(dict(uid=uid, eid=eid, section=sections[key]['id'], kind=kind, ability=ability,
                             weak_subject=weak_subject, topic_bias={}))

    today = bd_today()
    now = time.time()

    # exams: four finished class tests per section, one open now, one coming up
    def add_exam(title, questions, section_id, opens, closes, minutes):
        e = CampusExam(campus_id=campus.id, title=f'{title} {TAG}', classroom=next(s['label'] for s in sections.values() if s['id'] == section_id),
                       section_id=section_id, duration_minutes=minutes, opens_at=opens, closes_at=closes, questions=questions)
        db.add(e)
        db.flush()
        return e

    def sit(st, e, submitted_at):
        answers = {}
        for i, qq in enumerate(e.questions):
            p = st['ability'] - (0.22 if qq['subject'] == st['weak_subject'] else 0)
            p += st['topic_bias'].setdefault(qq['question_type'], rnd.uniform(-0.15, 0.12))
            skip = {'strong': 0.01, 'average': 0.05, 'weak': 0.13}[st['kind']]
            if rnd.random() < skip:
                continue
            if rnd.random() < max(0.05, min(0.97, p)):
                answers[str(i)] = qq['correct']
            else:
                answers[str(i)] = rnd.choice([j for j in range(len(qq['options'])) if j != qq['correct']])
        s = CampusSitting(exam_id=e.id, user_id=st['uid'], deadline=submitted_at + 60, answers=answers, result=[])
        finish(s, e)
        s.submitted_at = submitted_at
        db.add(s)

    exams = 0
    for key in order:
        sid = sections[key]['id']
        roster = [s for s in students if s['section'] == sid]
        for title, questions, ago, minutes in PAST_EXAMS:
            d = today - timedelta(days=ago)
            opens = bd_at(d, 10)
            e = add_exam(title, questions, sid, opens, opens + 3 * 3600, minutes)
            exams += 1
            for st in roster:
                miss = {'strong': 0.02, 'average': 0.07, 'weak': 0.2}[st['kind']]
                if rnd.random() < miss:
                    continue
                sit(st, e, opens + rnd.randint(8, minutes) * 60 + rnd.randint(0, 50))
        title, questions = OPEN_EXAM
        e = add_exam(title, questions, sid, bd_at(today - timedelta(days=1), 9), TRIAL_END, 20)
        exams += 1
        for st in roster:
            if rnd.random() < 0.55:
                sit(st, e, now - rnd.randint(1, 20) * 3600)
        title, questions = NEXT_EXAM
        nd = next_exam_day(today)
        add_exam(title, questions, sid, bd_at(nd, 10), bd_at(nd, 13), 30)
        exams += 1

    # attendance: the last three weeks of school days (Friday and Saturday off)
    marks = 0
    for back in range(21, -1, -1):
        d = today - timedelta(days=back)
        if d.weekday() in (4, 5):
            continue
        for st in students:
            present = {'strong': 0.96, 'average': 0.89, 'weak': 0.76}[st['kind']]
            x = rnd.random()
            status = 'present' if x < present else 'late' if x < present + 0.06 else 'excused' if x < present + 0.09 else 'absent'
            db.merge(Attendance(enrollment_id=st['eid'], day=d.isoformat(), status=status))
            marks += 1
    db.commit()   # the API calls below read the exams and attendance through their own session

    # teacher consultations for some struggling students (private note vs message the student sees)
    weak = [s for s in students if s['kind'] == 'weak'][:8]
    plans = [('scheduled', 2, 'বৃহস্পতিবার টিফিনের পর ২০৪ নম্বর রুমে এসো, খাতা নিয়ে।', 'অনুশীলন কম, বাসায় সময় পায় না বলে জানিয়েছে।'),
             ('scheduled', 3, 'রবিবার ছুটির পর ১৫ মিনিট থেকো, একসাথে কয়েকটা অংক করব।', 'সূত্র মুখস্থ, কিন্তু প্রয়োগে ভুল।'),
             ('resolved', -2, 'গত সপ্তাহের আলোচনার পর ভালো উন্নতি হয়েছে।', 'দ্বিতীয় পরীক্ষায় উন্নতি দেখা গেছে।'),
             ('open', None, '', 'অভিভাবকের সাথে কথা বলা দরকার।')]
    consults = 0
    report = client.get(C + '/report', headers=admin).json()['students']
    for n, st in enumerate(weak[:6]):
        rows = [r for r in report if r['user_id'] == st['uid'] and r['signal'] == 'needs_support']
        if not rows:
            continue
        status, days, message, note = plans[n % len(plans)]
        when = bd_at(today + timedelta(days=days), 14) if days is not None else None
        r = client.put(C + '/support', headers=admin, json={'user_id': st['uid'], 'topic': rows[0]['topic'], 'question_type': rows[0]['question_type'],
                                                            'status': status, 'scheduled_at': when, 'student_message': message, 'note': note})
        assert r.status_code == 200, r.text
        consults += 1

    # personal practice on each student's own Bondhu account (private: the institution never sees it)
    qs = list(db.scalars(select(Question)))
    attempts = 0
    for st in students:
        for _ in range(rnd.randint(4, {'strong': 30, 'average': 18, 'weak': 9}[st['kind']])):
            qq = rnd.choice(qs)
            ok = rnd.random() < st['ability']
            at = datetime.combine(today - timedelta(days=rnd.randint(0, 18)), datetime.min.time(), BD) + timedelta(hours=rnd.randint(15, 22), minutes=rnd.randint(0, 59))
            db.add(Attempt(user_id=st['uid'], question_id=qq.id, topic_id=qq.topic_id, source='practice', answer=qq.answer if ok else '',
                           correct=ok, seconds=rnd.randint(20, 240), created_at=at))
            attempts += 1
    db.commit()
    kinds = {k: sum(s['kind'] == k for s in students) for k in ('strong', 'average', 'weak')}
    return dict(students=len(students), kinds=kinds, exams=exams, attendance_marks=marks, consultations=consults,
                practice_attempts=attempts, trial_until=datetime.fromtimestamp(campus.access_until, BD).isoformat())


def main():
    import logging
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('httpx2').setLevel(logging.WARNING)
    with TestClient(app) as client, SessionLocal() as db:   # TestClient runs startup: tables and new columns exist
        campus = db.scalar(select(Campus).where(Campus.name.in_((CAMPUS_NAME,) + OLD_NAMES)))
        if campus is None:
            sys.exit(f'No institution named {CAMPUS_NAME!r} in {os.environ["DATABASE_URL"]}')
        if '--remove' in sys.argv:
            if '--yes-delete-demo-data' not in sys.argv:
                sys.exit('The X School demo data is kept for demos. Add --yes-delete-demo-data to really delete it.')
            print('removed', remove(db, campus, drop_sections=True))
            return
        if '--refresh' in sys.argv:
            print('kept the demo data', refresh(db, campus))
            return
        campus.name = CAMPUS_NAME
        print('cleared old demo data', remove(db, campus))
        print('added', seed(client, db, campus))


if __name__ == '__main__':
    main()
