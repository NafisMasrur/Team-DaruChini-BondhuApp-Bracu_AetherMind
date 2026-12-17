"""স্মার্ট সতর্কতা: after an exam, the subject teacher of the student's section is told who needs help, in which
topic, why, and from which answers. Checks the Tasnim story (Q1 and Q7 wrong), the permission rules (own sections
and own subjects only, removed teachers lose the alert), no duplicate alerts, the engine signals, the honest
labelling and that no name could ever be handed to an AI wording layer."""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from app import alert_wording, help_alerts
from tests.test_academic import CQ, account, join

PAR = {'kind': 'mcq', 'subject': 'physics', 'chapter': 'চল বিদ্যুৎ', 'topic': 'রোধের সমবায়', 'subtopic': 'সমান্তরাল সমবায়',
       'question_type': 'সমান্তরাল সংযোগের ধারণা', 'text': 'সমান্তরাল সংযোগে কোন রাশিটি প্রতিটি রোধে একই থাকে?',
       'options': ['প্রবাহ', 'বিভব পার্থক্য', 'রোধ', 'ক্ষমতা'], 'correct': 1, 'distractors': {'0': 'concept'}}
OHM = {'kind': 'mcq', 'subject': 'physics', 'chapter': 'চল বিদ্যুৎ', 'topic': 'ওহমের সূত্র', 'subtopic': 'V = IR প্রয়োগ',
       'question_type': 'রোধ নির্ণয়', 'text': '৯ V ব্যাটারি থেকে ৩ A প্রবাহ চললে বর্তনীর রোধ কত?',
       'options': ['২৭ Ω', '৩ Ω', '১২ Ω', '০.৩৩ Ω'], 'correct': 1}
MATH = {'kind': 'mcq', 'subject': 'math', 'chapter': 'বীজগাণিতিক রাশি', 'topic': 'উৎপাদকে বিশ্লেষণ', 'subtopic': 'মধ্যপদ বিভক্তি',
        'question_type': 'দ্বিঘাত রাশির উৎপাদক', 'text': 'x² − 7x + 12 এর উৎপাদক কোনটি?',
        'options': ['(x − 3)(x − 4)', '(x + 3)(x + 4)', '(x − 2)(x − 6)', '(x − 1)(x − 12)'], 'correct': 0}
SER = {'kind': 'mcq', 'subject': 'physics', 'chapter': 'চল বিদ্যুৎ', 'topic': 'রোধের সমবায়', 'subtopic': 'শ্রেণি সমবায়',
       'question_type': 'শ্রেণি সংযোগের ধারণা', 'text': 'শ্রেণি সংযোগে কোন রাশিটি সব রোধে একই থাকে?',
       'options': ['বিভব পার্থক্য', 'প্রবাহ', 'ক্ষমতা', 'রোধ'], 'correct': 1, 'distractors': {'0': 'concept'}}
# Q1 .. Q8 like the live demo exam: Q1 parallel, Q7 series, Q8 a CQ on রোধের সমবায়
EXAM = [PAR, OHM, OHM, MATH, MATH, OHM, SER, CQ]


@pytest.fixture(scope='module')
def school(client):
    admin, _ = account(client, '01955500001', 'Head (alert test)')
    phys, phys_id = account(client, '01955500002', 'রহমান স্যার (alert test)')
    maths, _ = account(client, '01955500003', 'Math teacher (alert test)')
    phys_b, _ = account(client, '01955500004', 'Section B physics teacher')
    stu, stu_id = account(client, '01955500005', 'তাসনিম (alert test)')
    mate, _ = account(client, '01955500006', 'Classmate (alert test)')
    stranger, _ = account(client, '01955500007', 'Other school head (alert test)')
    cid = client.post('/campus', headers=admin, json={'name': 'Alert Test School', 'kind': 'school'}).json()['id']
    client.post('/campus', headers=stranger, json={'name': 'Alert Other School', 'kind': 'school'})
    a = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'A'}).json()
    b = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'B'}).json()
    for sec, phone, subj in ((a, '01955500002', 'পদার্থবিজ্ঞান'), (a, '01955500003', 'গণিত'), (b, '01955500004', 'পদার্থবিজ্ঞান')):
        assert client.post(f"/campus/{cid}/sections/{sec['id']}/teachers", headers=admin, json={'phone': phone, 'subject': subj}).status_code == 201
    join(client, admin, cid, stu, a['code'], '2')
    join(client, admin, cid, mate, a['code'], '3')
    now = time.time()
    r = client.post(f'/campus/{cid}/exams', headers=admin, json={
        'title': 'চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা (alert test)', 'section_id': a['id'], 'duration_minutes': 25,
        'opens_at': now - 60, 'closes_at': now + 3600, 'questions': EXAM, 'release_after': 'submit'})
    assert r.status_code == 201, r.text
    return dict(cid=cid, a=a, b=b, admin=admin, phys=phys, phys_id=phys_id, maths=maths, phys_b=phys_b, stu=stu, stu_id=stu_id,
                mate=mate, stranger=stranger, exam=r.json()['id'])


def sit(client, who, exam, answers, cq=None):
    s = client.post(f'/campus/exams/{exam}/start', headers=who).json()
    assert client.put(f"/campus/sittings/{s['sitting_id']}/answers", headers=who, json={'answers': answers}).status_code == 200
    for part, text in (cq or {}).items():
        assert client.put(f"/campus/sittings/{s['sitting_id']}/cq/7/{part}", headers=who, json={'text': text}).status_code == 200
    r = client.post(f"/campus/sittings/{s['sitting_id']}/submit", headers=who)
    assert r.status_code == 200, r.text
    return s['sitting_id']


def alerts(client, who):
    return [n for n in client.get('/notifications', headers=who).json()['items'] if n['kind'] == 'help_alert']


def test_tasnim_q1_q7_wrong_reaches_her_physics_teacher(client, school):
    S = school
    assert alerts(client, S['phys']) == []
    # Tasnim: Q1 প্রবাহ and Q7 বিভব পার্থক্য (both wrong), the rest right, the CQ left empty
    sid = sit(client, S['stu'], S['exam'], {'0': 0, '1': 1, '2': 1, '3': 0, '4': 0, '5': 1, '6': 0})
    got = alerts(client, S['phys'])
    assert len(got) == 1 and not got[0]['read']
    n = got[0]
    assert n['title'] == 'স্মার্ট সতর্কতা: তাসনিম (alert test)-এর রোধের সমবায় টপিকে সাহায্য দরকার'
    assert '১ ও ৭ নম্বর প্রশ্ন ভুল' in n['body'] and 'দক্ষতা ০%' in n['body']
    a = client.get(f"/campus/help-alerts/{n['ref_id']}", headers=S['phys']).json()
    assert a['student'] == {'id': S['stu_id'], 'name': 'তাসনিম (alert test)'}
    assert (a['subject'], a['topic'], a['level'], a['status']) == ('physics', 'রোধের সমবায়', 'urgent', 'open')
    assert [r['code'] for r in a['reasons']][:2] == ['weak', 'wrong_now']
    assert 'ধারণাগত ভুল ২ বার' in [r['text'] for r in a['reasons']]
    mcq = [(e['question'], e['answer'], e['correct_answer']) for e in a['evidence'] if not e['part']]
    assert mcq == [(1, 'প্রবাহ', 'বিভব পার্থক্য'), (7, 'বিভব পার্থক্য', 'প্রবাহ')]
    assert {e['question'] for e in a['evidence'] if e['part']} == {8}          # the empty CQ parts
    # honest labelling: engine and fixed template, not AI-written
    assert a['wording'] == 'template' and 'AI-এর লেখা নয়' in a['label']
    # the math teacher of the same section gets nothing: the right answers in math are not a problem
    assert alerts(client, S['maths']) == []
    # submitting again does not send a second alert
    client.post(f'/campus/sittings/{sid}/submit', headers=S['stu'])
    assert len(alerts(client, S['phys'])) == 1

    # the ranked list puts her first, with the topic and the reason
    r = client.get(f"/campus/{S['cid']}/help-alerts", headers=S['phys']).json()
    top = r['students'][0]
    assert top['student']['id'] == S['stu_id'] and top['top']['topic'] == 'রোধের সমবায়' and top['alert']['fresh']
    assert top['top']['mastery'] == 0 and top['level'] == 'urgent' and 'AI-এর লেখা নয়' in r['label']
    # the bell opens the alert, "done" marks it read and closed
    d = client.post(f"/campus/help-alerts/{n['ref_id']}/done", headers=S['phys']).json()
    assert d['status'] == 'done' and alerts(client, S['phys'])[0]['read']


def test_alerts_follow_section_and_subject_permissions(client, school):
    S = school
    aid = next(n['ref_id'] for n in client.get('/notifications', headers=S['phys']).json()['items'] if n['kind'] == 'help_alert')
    # a teacher of another section, a classmate, the student herself and another school never see it
    for who in ('phys_b', 'mate', 'stu', 'stranger'):
        assert client.get(f'/campus/help-alerts/{aid}', headers=S[who]).status_code == 404, who
        assert alerts(client, S[who]) == [], who
    assert client.post(f'/campus/help-alerts/{aid}/done', headers=S['phys_b']).status_code == 404
    # the ranked list: other-section teacher sees nobody from 10 A and may not ask for it
    assert client.get(f"/campus/{S['cid']}/help-alerts", headers=S['phys_b']).json()['students'] == []
    assert client.get(f"/campus/{S['cid']}/help-alerts?section_id={S['a']['id']}", headers=S['phys_b']).status_code == 403
    assert client.get(f"/campus/{S['cid']}/help-alerts", headers=S['mate']).status_code == 403
    assert client.get(f"/campus/{S['cid']}/help-alerts", headers=S['stranger']).status_code == 403
    # the math teacher of 10 A sees only math topics: Tasnim's physics gap is not on their list
    for row in client.get(f"/campus/{S['cid']}/help-alerts", headers=S['maths']).json()['students']:
        assert row['top']['subject'] == 'math'
    # the admin sees the whole school and can open the alert
    assert client.get(f'/campus/help-alerts/{aid}', headers=S['admin']).status_code == 200
    assert client.get(f"/campus/{S['cid']}/help-alerts", headers=S['admin']).json()['students'][0]['student']['id'] == S['stu_id']
    # a teacher removed from the section loses the alert at once, and gets it back when reassigned
    teachers = f"/campus/{S['cid']}/sections/{S['a']['id']}/teachers"
    assert client.delete(f"{teachers}/{S['phys_id']}", headers=S['admin']).status_code == 200
    assert alerts(client, S['phys']) == []
    assert client.get(f'/campus/help-alerts/{aid}', headers=S['phys']).status_code == 404
    assert client.get(f"/campus/{S['cid']}/help-alerts", headers=S['phys']).json()['students'] == []
    assert client.post(teachers, headers=S['admin'], json={'phone': '01955500002', 'subject': 'পদার্থবিজ্ঞান'}).status_code == 201
    assert client.get(f'/campus/help-alerts/{aid}', headers=S['phys']).status_code == 200


def test_a_good_result_sends_no_alert(client, school):
    S = school
    before = len(alerts(client, S['phys']))
    # every MCQ right and the CQ written (it waits for the teacher's marks, so it is not counted yet)
    sit(client, S['mate'], S['exam'], {'0': 1, '1': 1, '2': 1, '3': 0, '4': 0, '5': 1, '6': 1}, {'ক': 'প্রবাহে বাধা', 'খ': 'R = 2 Ω'})
    assert len(alerts(client, S['phys'])) == before


def ev(i, outcome, at, topic='রোধের সমবায়', qtype='ধারণা', source='exam', exam_id=1, mistake=None, part=''):
    return dict(subject='physics', chapter='চল বিদ্যুৎ', topic=topic, question_type=qtype, index=i, part=part, text='q', outcome=outcome,
                marks=1.0 if outcome == 'correct' else 0.0, max_marks=1.0, mistake=mistake, source=source, exam_id=exam_id,
                exam=f'পরীক্ষা {exam_id}', at=at, answer=None, correct_answer=None)


def test_engine_signals_repeated_mistake_and_drop():
    # the same question type wrong in two exams, and the latest exam far below the first one
    xs = [ev(0, 'correct', 1, exam_id=1), ev(1, 'correct', 1, exam_id=1), ev(2, 'correct', 1, exam_id=1, qtype='ক'),
          ev(0, 'incorrect', 2, exam_id=2, mistake='calculation'), ev(1, 'incorrect', 2, exam_id=2, mistake='calculation'),
          ev(2, 'correct', 2, exam_id=2, qtype='ক'), ev(0, 'incorrect', 3, exam_id=3), ev(1, 'incorrect', 3, exam_id=3)]
    t = help_alerts.topic_need(xs, set())
    codes = [r['code'] for r in t['reasons']]
    assert 'repeated' in codes and 'mistake_calculation' in codes and 'wrong_now' in codes
    drop = help_alerts.subject_drop(xs)
    assert drop and drop['code'] == 'drop' and drop['text'] == 'নম্বর কমেছে: আগের গড় ৬৬% থেকে সর্বশেষ পরীক্ষায় ০%'
    # one answer is never a verdict, and a strong topic adds nothing
    assert help_alerts.topic_need([ev(0, 'incorrect', 1)], set())['score'] == 0
    assert help_alerts.topic_need([ev(i, 'correct', 1) for i in range(4)], set())['score'] == 0
    # an open help request on the topic counts, with its own reason
    asked = help_alerts.topic_need(xs, {('physics', 'রোধের সমবায়')})
    assert asked['score'] == t['score'] + 10 and 'asked' in [r['code'] for r in asked['reasons']]
    assert help_alerts.level_of(105) == 'urgent' and help_alerts.level_of(50) == 'high' and help_alerts.level_of(30) == 'watch'


def test_missed_exams_put_a_quiet_student_on_the_list(client, school):
    from app.campus_models import CampusExam
    from app.db import SessionLocal
    S = school
    now = time.time()
    with SessionLocal() as db:
        for n in (1, 2):
            db.add(CampusExam(campus_id=S['cid'], title=f'ক্লাস টেস্ট {n} (alert test)', classroom='', duration_minutes=20,
                              opens_at=now + n, closes_at=now + 5, questions=[OHM], section_id=S['a']['id']))
        db.commit()
    time.sleep(6)   # both exams close a moment after the students joined, with no sitting
    rows = client.get(f"/campus/{S['cid']}/help-alerts?limit=50", headers=S['admin']).json()['students']
    mate = next(r for r in rows if r['student']['name'] == 'Classmate (alert test)')
    assert mate['score'] == 30 and mate['level'] == 'watch'
    assert mate['student_reasons'][0]['text'].startswith('শেষ ২১ দিনে ২টি পরীক্ষা দেয়নি')


def test_ai_wording_is_off_and_could_never_get_a_name(monkeypatch):
    facts = dict(subject='physics', chapter='চল বিদ্যুৎ', topic='রোধের সমবায়', mastery=0, level='urgent',
                 reasons=[dict(code='weak', text='দক্ষতা ০% (৫টি উত্তরে)')])
    title, body, wording = alert_wording.compose(facts, 'তাসনিম আক্তার')
    assert title == 'তাসনিম আক্তার-এর রোধের সমবায় টপিকে সাহায্য দরকার' and body.startswith('পদার্থবিজ্ঞান: দক্ষতা ০%')
    assert wording == 'template' and not alert_wording.ai_switched_on()
    seen = []
    monkeypatch.setenv('ALERT_AI_WORDING', '1')
    monkeypatch.setattr(alert_wording, '_ai_rewrite', lambda payload: seen.append(payload))
    assert alert_wording.compose(facts, 'তাসনিম আক্তার')[2] == 'template'      # switch on, nothing connected: template
    assert seen and 'তাসনিম' not in str(seen[0]) and set(seen[0]) <= {'subject', 'topic', 'chapter', 'mastery', 'level', 'reasons'}


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / 'bondhu.db.bak-demo-full'
STORY = r'''
import json, os, sqlite3, sys
from fastapi.testclient import TestClient
from app.main import app
db = os.environ['DATABASE_URL'][len('sqlite:///'):]
with TestClient(app) as c:
    def login(phone, pin):
        return {'Authorization': 'Bearer ' + c.post('/auth/login', json={'phone': phone, 'pin': pin}).json()['token']}
    teacher, tasnim, admin = login('01700000002', '2222'), login('01999000001', '2468'), login('01700000001', '1111')
    out = {'before': [n for n in c.get('/notifications', headers=teacher).json()['items'] if n['kind'] == 'help_alert']}
    eid, qs = sqlite3.connect(db).execute("select id, questions from campus_exams where title like ?", ('%লাইভ (ডেমো)',)).fetchone()
    qs = json.loads(qs)
    answers = {str(i): q['correct'] for i, q in enumerate(qs) if q.get('kind') != 'cq'}
    answers['0'], answers['6'] = qs[0]['options'].index('প্রবাহ'), qs[6]['options'].index('বিভব পার্থক্য')
    s = c.post(f'/campus/exams/{eid}/start', headers=tasnim).json()
    c.put(f"/campus/sittings/{s['sitting_id']}/answers", headers=tasnim, json={'answers': answers})
    out['score'] = c.post(f"/campus/sittings/{s['sitting_id']}/submit", headers=tasnim).json()['score']
    out['after'] = [n for n in c.get('/notifications', headers=teacher).json()['items'] if n['kind'] == 'help_alert']
    out['list'] = c.get('/campus/1/help-alerts?limit=3', headers=teacher).json()['students']
    out['admin_list'] = c.get('/campus/1/help-alerts?limit=3', headers=admin).json()['students']
    # the lean demo has one teacher only: the chemistry teacher of the full demo is gone
    out['chem_login'] = c.post('/auth/login', json={'phone': '01700000005', 'pin': '5555'}).status_code
    # the teacher books a consultation with Tasnim: the school admin sees it on the overview and in the bell
    tid = sqlite3.connect(db).execute("select id from users where phone='01999000001'").fetchone()[0]
    out['booked'] = c.post('/campus/1/meetings', headers=teacher, json={'student_ids': [tid], 'kind': 'individual', 'mode': 'physical',
                           'subject': 'physics', 'topic': 'রোধের সমবায়', 'starts_at': __import__('time').time() + 86400,
                           'duration_minutes': 20, 'location': 'রুম ২০৪'}).status_code
    out['admin_upcoming'] = c.get('/campus/1/academic', headers=admin).json()['upcoming']
    out['admin_bell'] = [n['title'] for n in c.get('/notifications', headers=admin).json()['items'] if n['kind'] == 'consultation']
    out['counts'] = [sqlite3.connect(db).execute(q).fetchone()[0] for q in (
        'select count(*) from campuses', 'select count(*) from campus_sections', 'select count(*) from campus_enrollments',
        "select count(*) from campus_staff where role='teacher'", "select count(*) from campus_staff where role='admin'", 'select count(*) from users')]
print('RESULT' + json.dumps(out, ensure_ascii=False))
'''


@pytest.mark.skipif(not SNAPSHOT.exists(), reason='the saved full demo (bondhu.db.bak-demo-full) is only on the demo laptop')
def test_demo_day_story_on_a_copy_of_the_lean_demo(tmp_path):
    """reset-demo.cmd state + Tasnim answers Q1 and Q7 wrong in the live exam -> রহমান স্যার gets the alert."""
    db = tmp_path / 'demo.db'
    shutil.copyfile(SNAPSHOT, tmp_path / 'demo.db.bak-demo-full')
    shutil.copyfile(SNAPSHOT, db)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', DATABASE_URL=f'sqlite:///{db}', LLM_PROVIDER='none')
    r = subprocess.run([sys.executable, '-m', 'tools.demo_lean', '--db', str(db)], cwd=ROOT, env=env, capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0 and 'lean demo ready' in r.stdout, r.stdout + r.stderr
    r = subprocess.run([sys.executable, '-c', STORY], cwd=ROOT, env=env, capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stderr[-3000:]
    import json
    out = json.loads(r.stdout.split('RESULT', 1)[1])
    assert out['before'] == [] and out['score'] == 5
    assert len(out['after']) == 1
    n = out['after'][0]
    assert n['title'] == 'স্মার্ট সতর্কতা: তাসনিম আক্তার (ডেমো)-এর রোধের সমবায় টপিকে সাহায্য দরকার'
    assert '১ ও ৭ নম্বর প্রশ্ন ভুল' in n['body']
    assert out['list'][0]['student']['name'] == 'তাসনিম আক্তার (ডেমো)' and out['list'][0]['alert']['fresh']
    assert out['admin_list'][0]['student']['name'] == 'তাসনিম আক্তার (ডেমো)'
    assert out['chem_login'] == 401
    assert out['counts'] == [1, 1, 50, 1, 1, 52]     # one school, one section of 50, one teacher, one admin
    assert out['booked'] == 201
    assert [s['name'] for s in out['admin_upcoming'][0]['students']] == ['তাসনিম আক্তার (ডেমো)']
    assert out['admin_bell'] == ['পরামর্শ নির্ধারিত: রহমান স্যার (Demo Teacher) · তাসনিম আক্তার (ডেমো)']
