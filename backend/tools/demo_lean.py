"""Lean Demo Day state for X School, rebuilt in one command before every rehearsal.

    .venv\\Scripts\\python.exe -m tools.demo_lean            # reset backend/bondhu.db to the lean demo
    .venv\\Scripts\\python.exe -m tools.demo_lean --full     # put the full demo back (1,000 students, 20 sections)
    .venv\\Scripts\\python.exe -m tools.demo_lean --check    # print what the demo db holds now
    add --db PATH to work on another copy (a scratch db for testing)

How it works: the first run saves the full demo as bondhu.db.bak-demo-full (never overwritten). Every lean reset
copies that snapshot back and trims it, so the result is the same each time, whatever happened in the last
rehearsal. The server may keep running. The seed scripts (seed_demo_students, seed_support_demo,
seed_connected_demo, seed_teacher_demo) are untouched and still rebuild the full set.

The lean story (Demo Day, 6 minutes):
  * X School only, one section: Class 10 Section A (50 students), one teacher (রহমান স্যার) and one admin.
    Every other user, section, teacher, private tutor and organisation is deleted (make_story_only).
  * One live exam, "চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ (ডেমো)", is the only open X School exam. Most of the class
    has already sat it: those answers are simulated, every simulated student's name ends in "(ডেমো)".
  * তাসনিম আক্তার (01999000001) starts clean at X School: no past exams, requests, consultations or
    reassessments, so the wrong answers she gives live are the only thing about her the teacher sees.
    Her private-teacher and coaching links (connected-learning story) stay.
  * Only one student is called তাসনিম: two seeded namesakes in 10 A get other names.
  * Scheduled consultations and follow-ups move to the next days, so nothing is "scheduled" in the past.
  * No smart alerts (স্মার্ট সতর্কতা) at X School: the one in the story is made live when তাসনিম submits.
"""
import argparse
import json
import os
import random
import shutil
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / 'bondhu.db'
CAMPUS = 1                      # X School
KEEP_SECTIONS = (1, 2, 3)       # 10 A (story), 10 B and 9 A (support scenarios)
STORY_SECTION = 1               # Class 10 · Science · Section A
LIVE_EXAM_TITLE = 'চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ (ডেমো)'
TASNIM_PHONE = '01999000001'
SPARE_PHONE = '01700000003'
DEMO_TAG = ' (ডেমো)'
JUNK_CAMPUS_NAMES = ('adad', 'ADASDDA')
FILLER_PREFIX = '01600'         # phones of the 1,000-student filler seed
NAMESAKE_FIRST_NAMES = ['তাহসিন', 'তাহিয়া', 'তানজিলা', 'তাহমিনা', 'তাসফিয়া', 'তানহা']   # for every other তাসনিম
# chance a simulated student gets each MCQ of the live exam right; parallel and series combination is the class gap
P_CORRECT = {'সমান্তরাল সংযোগের ধারণা': .45, 'শ্রেণি সংযোগের ধারণা': .55, 'রোধ নির্ণয়': .8,
             'g থেকে kg': .85, 'cm² থেকে m²': .6, 'দ্বিঘাত রাশির উৎপাদক': .75, 'আদর্শ কোণের মান': .8}
SAT_SHARE = .8                  # share of the other 49 students who already sat the live exam
BD = 6 * 3600


def snapshot_path(db: Path) -> Path:
    return db.with_name(db.name + '.bak-demo-full')


def copy_db(src: Path, dst: Path) -> None:
    """Copy one SQLite db into another with the backup API, so a running server simply sees the new data."""
    s, d = sqlite3.connect(src, timeout=15.0), sqlite3.connect(dst, timeout=15.0)
    try:
        s.backup(d)
    finally:
        s.close()
        d.close()


def is_lean(db: Path) -> bool:
    c = sqlite3.connect(db)
    try:
        return bool(c.execute("select 1 from sqlite_master where name='demo_lean_meta'").fetchone())
    finally:
        c.close()


def ensure_snapshot(db: Path) -> Path:
    snap = snapshot_path(db)
    if not snap.exists():
        if is_lean(db):
            raise RuntimeError(f'{db.name} is already lean and there is no {snap.name}: restore a backup first.')
        shutil.copyfile(db, snap)
        print(f'saved the full demo as {snap.name}')
    return snap


def ids(c, sql, *a):
    return [r[0] for r in c.execute(sql, a)]


def delete_in(c, table, col, values):
    values = list(values)
    for i in range(0, len(values), 500):
        chunk = values[i:i + 500]
        c.execute(f'delete from {table} where {col} in ({",".join("?" * len(chunk))})', chunk)


def drop_sittings(c, sitting_ids):
    delete_in(c, 'campus_cq_answers', 'sitting_id', sitting_ids)
    delete_in(c, 'campus_recovery_credits', 'sitting_id', sitting_ids)
    delete_in(c, 'campus_sittings', 'id', sitting_ids)


def drop_requests(c, req_ids):
    delete_in(c, 'campus_help_messages', 'request_id', req_ids)
    delete_in(c, 'campus_help_requests', 'id', req_ids)


def drop_consultations(c, cons_ids):
    delete_in(c, 'campus_consultation_students', 'consultation_id', cons_ids)
    delete_in(c, 'campus_consultations', 'id', cons_ids)


def bd_day_at(days_ahead: int, hour: int, minute: int = 0, now: float | None = None) -> float:
    """Epoch seconds for hour:minute Bangladesh time, days_ahead days after today (Bangladesh date)."""
    now = now or time.time()
    midnight_bd = (now + BD) // 86400 * 86400 - BD
    return midnight_bd + days_ahead * 86400 + hour * 3600 + minute * 60


def ensure_alert_table(db: Path) -> None:
    """The smart-alert table (campus_help_alerts) is newer than the saved full demo: create it, empty, so a
    server that keeps running across the reset can store Tasnim's alert at once."""
    from sqlalchemy import create_engine
    from app import campus_models, models  # noqa: F401 - the tables its foreign keys point to
    from app.academic_models import HelpAlert
    engine = create_engine(f'sqlite:///{db}')
    try:
        HelpAlert.__table__.create(engine, checkfirst=True)
    finally:
        engine.dispose()


def make_lean(c: sqlite3.Connection, now: float) -> dict:
    # 1. test organisations nobody demos
    junk = ids(c, f'select id from campuses where name in ({",".join("?" * len(JUNK_CAMPUS_NAMES))})', *JUNK_CAMPUS_NAMES)
    for cid in junk:
        secs = ids(c, 'select id from campus_sections where campus_id=?', cid)
        exams = ids(c, 'select id from campus_exams where campus_id=?', cid)
        drop_sittings(c, ids(c, f'select id from campus_sittings where exam_id in ({",".join("?" * len(exams))})', *exams) if exams else [])
        delete_in(c, 'campus_exams', 'id', exams)
        delete_in(c, 'campus_section_teachers', 'section_id', secs)
        delete_in(c, 'campus_enrollments', 'campus_id', [cid])
        delete_in(c, 'campus_sections', 'id', secs)
        for t in ('campus_staff', 'notifications', 'campus_interventions', 'campus_shared_practice', 'office_hours'):
            delete_in(c, t, 'campus_id', [cid])
        delete_in(c, 'campuses', 'id', [cid])

    # 2. X School: only the sections the story uses
    drop_secs = ids(c, f'select id from campus_sections where campus_id=? and id not in ({",".join("?" * len(KEEP_SECTIONS))})', CAMPUS, *KEEP_SECTIONS)
    if drop_secs:
        q = ",".join("?" * len(drop_secs))
        exams = ids(c, f'select id from campus_exams where section_id in ({q})', *drop_secs)
        if exams:
            drop_sittings(c, ids(c, f'select id from campus_sittings where exam_id in ({",".join("?" * len(exams))})', *exams))
        delete_in(c, 'campus_exams', 'id', exams)
        drop_requests(c, ids(c, f'select id from campus_help_requests where section_id in ({q})', *drop_secs))
        enr = ids(c, f'select id from campus_enrollments where section_id in ({q})', *drop_secs)
        delete_in(c, 'campus_attendance', 'enrollment_id', enr)
        delete_in(c, 'campus_enrollments', 'id', enr)
        delete_in(c, 'campus_section_teachers', 'section_id', drop_secs)
        delete_in(c, 'campus_sections', 'id', drop_secs)
    # 10 B and 9 A keep their named demo students only (the filler seed added 37 each to reach 50)
    fill = ids(c, f'select e.id from campus_enrollments e join users u on u.id=e.user_id where e.campus_id=? and e.section_id<>? and u.phone like ?',
               CAMPUS, STORY_SECTION, FILLER_PREFIX + '%')
    delete_in(c, 'campus_attendance', 'enrollment_id', fill)
    delete_in(c, 'campus_enrollments', 'id', fill)

    # 3. one তাসনিম, and every 10 A student is visibly a demo student
    namesakes = c.execute("select id, name from users where name like 'তাসনিম%' and phone<>? order by id", (TASNIM_PHONE,)).fetchall()
    for n, (uid, name) in enumerate(namesakes):
        c.execute('update users set name=? where id=?', (NAMESAKE_FIRST_NAMES[n % len(NAMESAKE_FIRST_NAMES)] + name[len('তাসনিম'):], uid))
    story = ids(c, 'select user_id from campus_enrollments where campus_id=? and section_id=?', CAMPUS, STORY_SECTION)
    for uid in story:
        c.execute("update users set name=name||? where id=? and phone like ? and name not like '%(ডেমো)%'", (DEMO_TAG, uid, FILLER_PREFIX + '%'))

    # 4. তাসনিম starts clean at X School
    tasnim = c.execute('select id from users where phone=?', (TASNIM_PHONE,)).fetchone()[0]
    school_exams = ids(c, 'select id from campus_exams where campus_id=?', CAMPUS)
    drop_sittings(c, ids(c, f'select id from campus_sittings where user_id=? and exam_id in ({",".join("?" * len(school_exams))})', tasnim, *school_exams))
    drop_requests(c, ids(c, 'select id from campus_help_requests where campus_id=? and student_id=?', CAMPUS, tasnim))
    solo = ids(c, '''select k.id from campus_consultations k join campus_consultation_students s on s.consultation_id=k.id
                     where k.campus_id=? group by k.id having sum(s.user_id=?)>0 and count(*)=1''', CAMPUS, tasnim)
    drop_consultations(c, solo)
    c.execute('delete from campus_consultation_students where user_id=? and consultation_id in (select id from campus_consultations where campus_id=?)', (tasnim, CAMPUS))
    c.execute('delete from campus_assignments where campus_id=? and student_id=?', (CAMPUS, tasnim))
    c.execute('delete from campus_interventions where campus_id=? and user_id=?', (CAMPUS, tasnim))
    c.execute('delete from campus_recovery_credits where user_id=?', (tasnim,))
    c.execute('delete from notifications where campus_id=? and (user_id=? or (ref_type is not null and body like ?))', (CAMPUS, tasnim, '%তাসনিম%'))
    # smart alerts are made live (Tasnim's exam makes the one the story shows): start with none at X School
    c.execute('delete from campus_help_alerts where campus_id=?', (CAMPUS,))
    c.execute("delete from notifications where campus_id=? and kind='help_alert'", (CAMPUS,))
    # dangling consultations/assignments of removed requests
    c.execute('update campus_consultations set request_id=null where request_id is not null and request_id not in (select id from campus_help_requests)')
    c.execute('update campus_assignments set request_id=null where request_id is not null and request_id not in (select id from campus_help_requests)')

    # 5. one open exam at X School: the live one. The mixed revision tests close on their own day.
    live = c.execute('select id, questions, opens_at from campus_exams where campus_id=? and section_id=? and title=?',
                     (CAMPUS, STORY_SECTION, LIVE_EXAM_TITLE)).fetchone()
    if not live:
        raise RuntimeError('live exam not found: run tools.seed_support_demo on the full demo first')
    live_id, qs = live[0], json.loads(live[1])
    c.execute('update campus_exams set opens_at=?, closes_at=? where id=?', (bd_day_at(-3, 9, 0, now), bd_day_at(45, 23, 59, now), live_id))
    for eid, opens in c.execute('select id, opens_at from campus_exams where campus_id=? and id<>? and closes_at>? and opens_at<=?',
                                (CAMPUS, live_id, now, now)).fetchall():
        c.execute('update campus_exams set closes_at=? where id=?', (opens + 6 * 3600, eid))

    # 6. the rest of 10 A sat the live exam (simulated, deterministic)
    drop_sittings(c, ids(c, 'select id from campus_sittings where exam_id=?', live_id))
    rng = random.Random(20261221)
    # Demo Student (01700000003) stays unsubmitted too: a spare account for the live exam if তাসনিম's login fails
    spare = c.execute("select id from users where phone=?", (SPARE_PHONE,)).fetchone()
    others = sorted(u for u in story if u not in (tasnim, spare and spare[0]))
    sat = sorted(rng.sample(others, round(len(others) * SAT_SHARE)))
    teacher = c.execute("select id from users where phone='01700000002'").fetchone()[0]
    for n, uid in enumerate(sat):
        ability = min(.97, max(.3, rng.gauss(.72, .15)))     # one student's overall strength
        submitted = bd_day_at(-3 + n * 3 // len(sat), 16 + n % 5, (n * 7) % 60, now)
        answers, result, cq_rows = {}, [], []
        for i, q in enumerate(qs):
            row = dict(question=i, subject=q['subject'], topic=q['topic'], question_type=q['question_type'])
            if q.get('kind') == 'cq':
                # a written answer the teacher already marked: weaker students lose the parallel-circuit parts
                for part in q.get('parts', []):
                    hard = part['label'] in ('খ', 'গ', 'ঘ')
                    share = min(1, max(0, ability - (.22 if hard else 0) + rng.gauss(0, .12)))
                    cq_rows.append((i, part['label'], 'ডেমো উত্তর (simulated)', round(part['marks'] * share)))
                result.append(dict(row, outcome='pending'))
                continue
            p = min(.97, max(.05, P_CORRECT.get(q['question_type'], .7) + (ability - .72)))
            if rng.random() < .04:
                outcome = 'unanswered'
            elif rng.random() < p:
                answers[str(i)], outcome = q['correct'], 'correct'
            else:
                answers[str(i)] = rng.choice([k for k in range(len(q['options'])) if k != q['correct']])
                outcome = 'incorrect'
            result.append(dict(row, outcome=outcome))
        cur = c.execute('insert into campus_sittings (exam_id, user_id, deadline, submitted_at, answers, result) values (?,?,?,?,?,?)',
                        (live_id, uid, submitted, submitted, json.dumps(answers), json.dumps(result, ensure_ascii=False)))
        c.executemany('insert into campus_cq_answers (sitting_id, question_index, part, text, self_checks, self_marks, teacher_marks, teacher_id, feedback, marked_at) '
                      'values (?,?,?,?,?,?,?,?,?,?)',
                      [(cur.lastrowid, qi, lab, txt, '[]', None, float(m), teacher, '', submitted + 3600) for qi, lab, txt, m in cq_rows])

    # 7. nothing scheduled in the past: open consultations and follow-ups move to the coming days
    for n, (kid,) in enumerate(c.execute("select id from campus_consultations where campus_id=? and status='scheduled' order by id", (CAMPUS,)).fetchall()):
        c.execute('update campus_consultations set starts_at=? where id=?', (bd_day_at(1 + n % 3, 14 + n % 3, 30 * (n % 2), now), kid))
    for n, (iid,) in enumerate(c.execute("select id from campus_interventions where campus_id=? and status='scheduled' order by id", (CAMPUS,)).fetchall()):
        c.execute('update campus_interventions set scheduled_at=? where id=?', (bd_day_at(1 + n % 3, 13, 0, now), iid))
    c.execute("update campuses set access_until=max(access_until, ?) where id=?", (bd_day_at(45, 23, 59, now), CAMPUS))

    c.execute('create table demo_lean_meta (key text primary key, value text)')
    meta = dict(built_at=time.strftime('%Y-%m-%d %H:%M', time.localtime(now)), live_exam=live_id, tasnim=tasnim,
                simulated_sittings=len(sat), story_students=len(story))
    c.executemany('insert into demo_lean_meta values (?,?)', [(k, str(v)) for k, v in meta.items()])
    return meta


ADMIN_PHONE, TEACHER_PHONE = '01700000001', '01700000002'
# tables whose rows belong to one user, by the column that names the user
USER_TABLES = (('ai_daily_use', 'user_id'), ('ai_use', 'user_id'), ('attempts', 'user_id'), ('check_sessions', 'user_id'),
               ('doubts', 'user_id'), ('mastery', 'user_id'), ('photo_misreads', 'user_id'), ('plans', 'user_id'),
               ('audit_logs', 'actor_id'), ('notifications', 'user_id'), ('campus_sittings', 'user_id'),
               ('campus_consultation_students', 'user_id'), ('campus_recovery_credits', 'user_id'),
               ('campus_shared_practice', 'user_id'), ('teacher_profiles', 'user_id'), ('account_handles', 'user_id'))
# private-tutor world (teacher portal): not part of the school story
TUTOR_TABLES = ('teacher_assignments', 'teacher_attendance', 'teacher_batch_members', 'teacher_batches', 'teacher_consultation_students',
                'teacher_consultations', 'teacher_cq_answers', 'teacher_exam_assignments', 'teacher_exams', 'teacher_help_messages',
                'teacher_help_requests', 'teacher_homework', 'teacher_homework_submissions', 'teacher_invite_codes', 'teacher_routines',
                'teacher_sittings', 'teacher_student_connections')


def has_table(c, name):
    return bool(c.execute("select 1 from sqlite_master where type='table' and name=?", (name,)).fetchone())


def make_story_only(c: sqlite3.Connection) -> dict:
    """The 18 Dec cut: X School only, Class 10 Section A only (50 students), one teacher (রহমান স্যার), one admin.
    Everyone else (the 1,000-student filler, other teachers, tutors, the coaching centre) is deleted, and the school
    starts with no help requests, consultations or notifications, so what the demo creates is all there is."""
    admin = c.execute('select id from users where phone=?', (ADMIN_PHONE,)).fetchone()[0]
    teacher = c.execute('select id from users where phone=?', (TEACHER_PHONE,)).fetchone()[0]
    # other organisations: every campus-scoped row
    campus_tables = [t for (t,) in c.execute("select name from sqlite_master where type='table'")
                     if t != 'campuses' and any(r[1] == 'campus_id' for r in c.execute(f'pragma table_info({t})'))]
    for t in campus_tables:
        c.execute(f'delete from {t} where campus_id is not null and campus_id<>?', (CAMPUS,))
    c.execute('delete from campuses where id<>?', (CAMPUS,))
    # X School: one section
    c.execute('delete from campus_sections where id<>?', (STORY_SECTION,))
    c.execute('delete from campus_exams where section_id is null or section_id<>?', (STORY_SECTION,))
    c.execute('delete from campus_enrollments where section_id is null or section_id<>?', (STORY_SECTION,))
    # one teacher, one admin
    c.execute('delete from campus_staff where user_id not in (?,?)', (admin, teacher))
    c.execute('delete from campus_section_teachers where user_id<>? or section_id<>?', (teacher, STORY_SECTION))
    c.execute('delete from campus_teacher_invites')
    # a clean slate for the story: requests, consultations, follow-ups and alerts are made live
    for t in ('campus_help_requests', 'campus_consultations', 'campus_assignments', 'campus_interventions', 'office_hours',
              'campus_shared_practice', 'notifications'):
        c.execute(f'delete from {t}')
    if has_table(c, 'campus_help_alerts'):
        c.execute('delete from campus_help_alerts')
    for t in TUTOR_TABLES:
        if has_table(c, t):
            c.execute(f'delete from {t}')
    # users: the 50 students of 10 A, the teacher and the admin
    keep = set(ids(c, 'select user_id from campus_enrollments where section_id=?', STORY_SECTION)) | {admin, teacher}
    c.execute('create temp table keep_users (id integer primary key)')
    c.executemany('insert into keep_users values (?)', [(u,) for u in keep])
    for t, col in USER_TABLES:
        if has_table(c, t):
            c.execute(f'delete from {t} where {col} is not null and {col} not in (select id from keep_users)')
    c.execute('delete from teacher_questions where owner_id<>?', (teacher,))
    removed = c.execute('delete from users where id not in (select id from keep_users)').rowcount
    c.execute('drop table keep_users')
    # rows whose parent is gone
    c.execute('delete from campus_sittings where exam_id not in (select id from campus_exams)')
    c.execute('delete from campus_cq_answers where sitting_id not in (select id from campus_sittings)')
    c.execute('delete from campus_recovery_credits where sitting_id not in (select id from campus_sittings)')
    c.execute('delete from campus_help_messages where request_id not in (select id from campus_help_requests)')
    c.execute('delete from campus_consultation_students where consultation_id not in (select id from campus_consultations)')
    c.execute('delete from campus_attendance where enrollment_id not in (select id from campus_enrollments)')
    return dict(users_removed=removed, users=len(keep))


def check(db: Path) -> None:
    c = sqlite3.connect(db)
    lean = is_lean(db)
    print(f'{db}: {"lean demo" if lean else "full demo"}')
    if lean:
        print('  built', dict(c.execute('select key, value from demo_lean_meta')))
    print('  organisations:', [r[0] for r in c.execute('select name from campuses order by id')])
    for sid, kl, sec, n in c.execute('''select s.id, s.klass, s.section, count(e.id) from campus_sections s
                                        left join campus_enrollments e on e.section_id=s.id where s.campus_id=? group by s.id''', (CAMPUS,)):
        print(f'  class {kl} {sec}: {n} students')
    now = time.time()
    for t, cl, n, sub in c.execute('''select e.title, e.classroom, count(s.id), sum(s.submitted_at is not null) from campus_exams e
                                      left join campus_sittings s on s.exam_id=e.id where e.campus_id=? and e.opens_at<=? and e.closes_at>? group by e.id''',
                                   (CAMPUS, now, now)):
        print(f'  open exam: {t} [{cl}] sat {sub or 0}/{n}')
    tasnim = c.execute('select id, name from users where phone=?', (TASNIM_PHONE,)).fetchone()
    k = c.execute('select count(*) from campus_sittings s join campus_exams e on e.id=s.exam_id where s.user_id=? and e.campus_id=?', (tasnim[0], CAMPUS)).fetchone()[0]
    print(f'  {tasnim[1]}: {k} X School exam sittings')
    print('  staff:', [f'{r} {n}' for r, n in c.execute('select s.role, u.name from campus_staff s join users u on u.id=s.user_id order by s.role')])
    print('  users in the db:', c.execute('select count(*) from users').fetchone()[0])
    print('  students named তাসনিম:', c.execute("select count(distinct u.id) from users u join campus_enrollments e on e.user_id=u.id where u.name like '%তাসনিম%'").fetchone()[0])
    c.close()


def preserve_textbook_data(live_db: Path, work_db: Path) -> int:
    """Keep all ingested SSC + HSC textbook passages (nctb_chunks) from live_db when resetting from an older snapshot."""
    c = sqlite3.connect(work_db)
    try:
        c.execute('attach database ? as live_src', (str(live_db),))
        for table in ('nctb_chunks', 'topics', 'questions'):
            live_has = c.execute("select 1 from live_src.sqlite_master where type='table' and name=?", (table,)).fetchone()
            work_has = c.execute("select 1 from main.sqlite_master where type='table' and name=?", (table,)).fetchone()
            if not (live_has and work_has):
                continue
            live_n = c.execute(f'select count(*) from live_src.{table}').fetchone()[0]
            work_n = c.execute(f'select count(*) from main.{table}').fetchone()[0]
            if live_n > work_n:
                work_cols = [r[1] for r in c.execute(f'pragma main.table_info({table})')]
                live_cols = {r[1] for r in c.execute(f'pragma live_src.table_info({table})')}
                cols = [col for col in work_cols if col in live_cols]
                col_list = ','.join(cols)
                c.execute(f'delete from main.{table}')
                c.execute(f'insert into main.{table} ({col_list}) select {col_list} from live_src.{table}')
        c.commit()
        chunks = c.execute('select count(*) from main.nctb_chunks').fetchone()[0] if has_table(c, 'nctb_chunks') else 0
        c.execute('detach database live_src')
        return chunks
    finally:
        c.close()


def reset_lean(db: Path = DEFAULT_DB) -> dict:
    """Reset db to the clean lean Demo Day state while preserving all SSC/HSC textbook chunks."""
    db = Path(db).resolve()
    if not db.exists():
        raise FileNotFoundError(f'no database at {db}')
    snap = ensure_snapshot(db)
    work = db.with_name(f'{db.name}.lean-tmp-{os.getpid()}')
    shutil.copyfile(snap, work)
    try:
        ensure_alert_table(work)
        chunks = preserve_textbook_data(db, work)
        now = time.time()
        c = sqlite3.connect(work)
        try:
            meta = make_lean(c, now)
            meta |= make_story_only(c)
            meta['textbook_chunks'] = chunks
            meta['live_exam_title'] = LIVE_EXAM_TITLE
            meta['tasnim_sittings'] = 0
            meta['open_exams'] = c.execute(
                'select count(*) from campus_exams where campus_id=? and opens_at<=? and closes_at>?',
                (CAMPUS, now, now),
            ).fetchone()[0]
            c.executemany(
                'insert or replace into demo_lean_meta values (?,?)',
                [(k, str(meta[k])) for k in ('users_removed', 'users', 'textbook_chunks')],
            )
            c.commit()
        finally:
            c.close()
        copy_db(work, db)
    finally:
        work.unlink(missing_ok=True)
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--db', type=Path, default=DEFAULT_DB)
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--full', action='store_true', help='put the full demo back from the snapshot')
    g.add_argument('--check', action='store_true', help='only print what the db holds')
    a = ap.parse_args()
    db = a.db.resolve()
    if not db.exists():
        sys.exit(f'no database at {db}')
    if a.check:
        return check(db)
    snap = ensure_snapshot(db)
    if a.full:
        work = db.with_name(f'{db.name}.full-tmp-{os.getpid()}')
        shutil.copyfile(snap, work)
        try:
            preserve_textbook_data(db, work)
            copy_db(work, db)
        finally:
            work.unlink(missing_ok=True)
        print(f'full demo restored from {snap.name}')
        return check(db)
    meta = reset_lean(db)
    print('lean demo ready:', meta)
    check(db)


if __name__ == '__main__':
    main()
