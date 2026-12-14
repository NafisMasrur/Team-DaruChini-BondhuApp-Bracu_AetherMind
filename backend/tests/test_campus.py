import time
from app.db import SessionLocal
from app.models import User
from app.campus_models import Campus, CampusExam, CampusSitting


def account(client, phone, name):
    r = client.post('/auth/register', json={'phone': phone, 'pin': '4321', 'name': name})
    assert r.status_code == 201, r.text
    return {'Authorization': 'Bearer ' + r.json()['token']}, r.json()['user']['id']


def enroll(client, admin, cid, student, code, roll):
    assert client.post('/campus/join', headers=student, json={'code': code, 'roll': roll}).status_code == 200
    pending = client.get(f'/campus/{cid}/students?status=pending', headers=admin).json()
    eid = next(r['enrollment_id'] for r in pending if r['roll'] == roll)
    assert client.post(f'/campus/{cid}/students/{eid}/decision', headers=admin, json={'action': 'approve'}).status_code == 200
    return eid


def test_section_code_enrollment_and_approval(client):
    admin, _ = account(client, '01911111111', 'Head teacher')
    student, sid_user = account(client, '01911111112', 'Rafi')
    copycat, _ = account(client, '01911111113', 'Someone with the code')
    c = client.post('/campus', headers=admin, json={'name': 'Model School', 'kind': 'school'}).json()
    cid = c['id']
    assert 'join_code' not in c
    sec = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'a'}).json()
    assert sec['label'] == 'Class 10 · Science · Section A' and len(sec['code']) == 9 and sec['code_state'] == 'open'
    assert client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'A'}).status_code == 409
    assert client.post(f'/campus/{cid}/sections', headers=student, json={'klass': '9', 'section': 'B'}).status_code == 403
    # Preview shows exactly what the code fixes; lower case and no dash still work.
    p = client.post('/campus/join/preview', headers=student, json={'code': sec['code'].replace('-', '').lower()}).json()
    assert (p['institution'], p['klass'], p['group'], p['section']) == ('Model School', '10', 'Science', 'A')
    assert client.post('/campus/join/preview', headers=student, json={'code': 'ZZZZ-ZZZZ'}).status_code == 404
    # Join request is pending; the student cannot see institution data yet.
    r = client.post('/campus/join', headers=student, json={'code': sec['code'], 'roll': '12'})
    assert r.status_code == 200 and r.json()['status'] == 'pending'
    assert client.post('/campus/join', headers=student, json={'code': sec['code'], 'roll': '12'}).status_code == 409
    mine = [i for i in client.get('/campus/mine', headers=student).json()['institutions'] if i['id'] == cid][0]
    assert mine['status'] == 'pending' and mine['classroom'] == sec['label'] and mine['roll'] == '12'
    assert client.get(f'/campus/{cid}/exams', headers=student).status_code == 403
    # Someone else using the same code with the same roll: admin sees the clash and rejects.
    client.post('/campus/join', headers=copycat, json={'code': sec['code'], 'roll': '12'})
    pending = client.get(f'/campus/{cid}/students?status=pending', headers=admin).json()
    assert len(pending) == 2 and client.get(f'/campus/{cid}/students', headers=student).status_code == 403
    real = next(p for p in pending if p['user_id'] == sid_user)
    fake = next(p for p in pending if p['user_id'] != sid_user)
    assert '•' in real['phone']
    assert client.post(f'/campus/{cid}/students/{real["enrollment_id"]}/decision', headers=admin, json={'action': 'approve'}).status_code == 200
    assert client.get(f'/campus/{cid}/students?status=pending', headers=admin).json()[0]['roll_taken'] is True
    assert client.post(f'/campus/{cid}/students/{fake["enrollment_id"]}/decision', headers=admin, json={'action': 'approve'}).status_code == 409
    assert client.post(f'/campus/{cid}/students/{fake["enrollment_id"]}/decision', headers=admin, json={'action': 'reject', 'note': 'Roll 12 is Rafi'}).status_code == 200
    rejected = [i for i in client.get('/campus/mine', headers=copycat).json()['institutions'] if i['id'] == cid][0]
    assert rejected['status'] == 'rejected' and rejected['decision_note'] == 'Roll 12 is Rafi'
    assert client.get(f'/campus/{cid}/exams', headers=student).status_code == 200
    # Code controls: disable, expiry, regenerate.
    sid = sec['id']
    other, _ = account(client, '01911111114', 'Late student')
    assert client.patch(f'/campus/{cid}/sections/{sid}/code', headers=admin, json={'active': False}).json()['code_state'] == 'disabled'
    assert client.post('/campus/join/preview', headers=other, json={'code': sec['code']}).status_code == 404
    client.patch(f'/campus/{cid}/sections/{sid}/code', headers=admin, json={'active': True, 'expires_at': time.time() - 5})
    assert client.post('/campus/join', headers=other, json={'code': sec['code'], 'roll': '30'}).status_code == 410
    fresh = client.patch(f'/campus/{cid}/sections/{sid}/code', headers=admin, json={'regenerate': True, 'clear_expiry': True}).json()
    assert fresh['code'] != sec['code'] and fresh['code_state'] == 'open'
    assert client.post('/campus/join/preview', headers=other, json={'code': sec['code']}).status_code == 404
    assert client.post('/campus/join/preview', headers=other, json={'code': fresh['code']}).status_code == 200
    # Section transfer by the institution.
    sec_b = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'B'}).json()
    moved = client.patch(f'/campus/{cid}/students/{real["enrollment_id"]}', headers=admin, json={'section_id': sec_b['id']}).json()
    assert moved['classroom'].endswith('Section B')
    # The same account also joins a coaching centre; each institution is separate.
    coach, _ = account(client, '01911111115', 'Coaching owner')
    cc = client.post('/campus', headers=coach, json={'name': 'Udvash Coaching', 'kind': 'coaching'}).json()['id']
    cs = client.post(f'/campus/{cc}/sections', headers=coach, json={'klass': '10', 'group': 'Science', 'section': 'Morning'}).json()
    enroll(client, coach, cc, student, cs['code'], 'C-7')
    kinds = {i['kind'] for i in client.get('/campus/mine', headers=student).json()['institutions'] if i['role'] == 'student'}
    assert kinds == {'school', 'coaching'}
    assert client.get(f'/campus/{cid}/students', headers=coach).status_code == 403


def test_teacher_scope_exam_report_consultation_and_credits(client):
    admin, _ = account(client, '01811111111', 'Admin')
    teacher, _ = account(client, '01811111110', 'Math teacher')
    student, uid = account(client, '01811111112', 'Student')
    outsider, _ = account(client, '01811111113', 'Other institution')
    other_sec, _ = account(client, '01811111114', 'Other section')
    cid = client.post('/campus', headers=admin, json={'name': 'Local Test School'}).json()['id']
    a = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'A'}).json()
    b = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'B'}).json()
    assert client.post(f'/campus/{cid}/sections/{a["id"]}/teachers', headers=admin, json={'phone': '01811111110', 'subject': 'Math'}).status_code == 201
    enroll(client, admin, cid, student, a['code'], '1')
    enroll(client, admin, cid, other_sec, b['code'], '1')
    # Teacher sees only the assigned section, without codes; no approvals or settings.
    secs = client.get(f'/campus/{cid}/sections', headers=teacher).json()
    assert [s['id'] for s in secs] == [a['id']] and 'code' not in secs[0]
    assert client.get(f'/campus/{cid}/staff', headers=teacher).status_code == 403
    assert len(client.get(f'/campus/{cid}/students', headers=teacher).json()) == 1
    q = {'text': 'A 10 m shadow at 45 degrees. Height?', 'subject': 'math', 'topic': 'উচ্চতা ও দূরত্ব', 'question_type': 'একটি কোণ দিয়ে উচ্চতা',
         'options': ['10 m', '20 m'], 'correct': 0, 'concept': 'Height = shadow × tan(angle).', 'solution': 'tan 45° = h/10\nh = 10 m'}
    payload = {'title': 'Class test', 'section_id': a['id'], 'duration_minutes': 10, 'opens_at': time.time() - 10,
               'closes_at': time.time() + 1000, 'questions': [q] * 5}
    assert client.post(f'/campus/{cid}/exams', headers=student, json=payload).status_code == 403
    assert client.post(f'/campus/{cid}/exams', headers=teacher, json=payload | {'section_id': b['id']}).status_code == 403
    created = client.post(f'/campus/{cid}/exams', headers=teacher, json=payload)
    assert created.status_code == 201, created.text
    eid = created.json()['id']
    assert client.post(f'/campus/exams/{eid}/start', headers=outsider).status_code == 403
    assert client.post(f'/campus/exams/{eid}/start', headers=other_sec).status_code == 403
    assert client.post(f'/campus/exams/{eid}/start', headers=teacher).status_code == 403
    listed = client.get(f'/campus/{cid}/exams', headers=student).json()
    assert listed[0]['phase'] == 'ongoing' and listed[0]['submitted'] is False
    assert client.get(f'/campus/{cid}/exams', headers=other_sec).json() == []
    start = client.post(f'/campus/exams/{eid}/start', headers=student).json()
    assert 'correct' not in start['questions'][0] and 'concept' not in start['questions'][0]
    sid = start['sitting_id']
    assert client.put(f'/campus/sittings/{sid}/answers', headers=student, json={'answers': {'0': 9}}).status_code == 422
    client.put(f'/campus/sittings/{sid}/answers', headers=student, json={'answers': {'0': 0, '1': 0, '2': 1, '3': 1}})
    result = client.post(f'/campus/sittings/{sid}/submit', headers=student).json()
    assert result['score'] == 2 and result['result'][4]['outcome'] == 'unanswered'
    difficult = client.get(f'/campus/{cid}/difficult-questions', headers=teacher).json()
    assert len(difficult) == 3
    assert all(row['responses'] == 1 and row['support_rate'] == 100 for row in difficult)
    assert sum(row['unanswered'] for row in difficult) == 1
    assert client.get(f'/campus/{cid}/difficult-questions', headers=student).status_code == 403
    assert client.get(f'/campus/{cid}/difficult-questions', headers=outsider).status_code == 403
    assert client.get(f'/campus/{cid}/difficult-questions?section_id={b["id"]}', headers=teacher).status_code == 403
    # Teacher evidence and student report: 5 questions, 2 wrong, 1 unanswered.
    rows = client.get(f'/campus/{cid}/report', headers=teacher).json()['students']
    assert len(rows) == 1 and rows[0]['signal'] == 'needs_support' and (rows[0]['incorrect'], rows[0]['unanswered']) == (2, 1)
    assert client.get(f'/campus/{cid}/report', headers=student).status_code == 403
    assert client.get(f'/campus/{cid}/report', headers=outsider).status_code == 403
    ov = client.get(f'/campus/{cid}/overview', headers=admin).json()
    assert ov['students'] == 2 and ov['follow_up'] == 1 and ov['pending'] == 0
    # Consultation: private note stays with staff, message and time reach the student.
    plan = {'user_id': uid, 'topic': q['topic'], 'question_type': q['question_type'], 'status': 'scheduled',
            'note': 'Private: weak on tan ratio', 'student_message': 'Tuesday after class, room 3', 'scheduled_at': time.time() + 86400}
    assert client.put(f'/campus/{cid}/support', headers=teacher, json=plan | {'scheduled_at': None}).status_code == 422
    assert client.put(f'/campus/{cid}/support', headers=teacher, json=plan).status_code == 200
    assert client.get(f'/campus/{cid}/consultations', headers=teacher).json()[0]['note'] == 'Private: weak on tan ratio'
    mine = client.get(f'/campus/{cid}/my-report', headers=student).json()
    assert 'note' not in mine['students'][0]['support'] and mine['students'][0]['support']['student_message'].startswith('Tuesday')
    assert len(mine['mistakes']) == 3 and mine['mistakes'][0]['explain_ready'] is False
    support = client.get(f'/campus/{cid}/my-support', headers=student).json()
    assert support[0]['status'] == 'scheduled' and 'note' not in support[0]
    # Attendance, teacher scope.
    today = time.strftime('%Y-%m-%d')
    assert client.put(f'/campus/{cid}/attendance/{today}/{uid}', headers=teacher, json={'status': 'present'}).status_code == 200
    other_uid = client.get(f'/campus/{cid}/students?section_id={b["id"]}', headers=admin).json()[0]['user_id']
    assert client.put(f'/campus/{cid}/attendance/{today}/{other_uid}', headers=teacher, json={'status': 'present'}).status_code == 403
    assert client.get(f'/campus/{cid}/my-attendance', headers=student).json()['present'] == 1
    assert client.get(f'/campus/{cid}/attendance-report', headers=admin).json()
    # "Explain it": released after the window, 3 free new questions per account, re-open is free.
    assert client.get(f'/campus/sittings/{sid}/recovery', headers=student).status_code == 409
    with SessionLocal() as db:
        db.get(CampusExam, eid).closes_at = time.time() - 1
        db.commit()
    rec = client.get(f'/campus/sittings/{sid}/recovery', headers=student).json()
    assert len(rec['items']) == 3 and rec['remaining'] == 3 and not rec['items'][0]['unlocked']
    first = client.post(f'/campus/sittings/{sid}/recovery/{rec["items"][0]["index"]}', headers=student).json()
    assert first['steps'] == ['tan 45° = h/10', 'h = 10 m'] and first['remaining'] == 2
    again = client.post(f'/campus/sittings/{sid}/recovery/{rec["items"][0]["index"]}', headers=student).json()
    assert again['remaining'] == 2
    for item in rec['items'][1:]:
        client.post(f'/campus/sittings/{sid}/recovery/{item["index"]}', headers=student)
    assert client.get('/campus/help-credits', headers=student).json()['remaining'] == 0
    # A second exam: no credits left -> subscription required.
    payload['title'] = 'Second test'
    eid2 = client.post(f'/campus/{cid}/exams', headers=admin, json=payload).json()['id']
    sid2 = client.post(f'/campus/exams/{eid2}/start', headers=student).json()['sitting_id']
    client.post(f'/campus/sittings/{sid2}/submit', headers=student)
    with SessionLocal() as db:
        db.get(CampusExam, eid2).closes_at = time.time() - 1
        db.commit()
    assert client.post(f'/campus/sittings/{sid2}/recovery/0', headers=student).status_code == 402
    with SessionLocal() as db:
        db.get(User, uid).plan = 'private'
        db.commit()
    assert client.post(f'/campus/sittings/{sid2}/recovery/0', headers=student).status_code == 200
    assert client.get(f'/campus/sittings/{sid}/recovery', headers=outsider).status_code == 404
    # Deadline: late answers cannot replace saved ones.
    payload['title'] = 'Deadline test'
    eid3 = client.post(f'/campus/{cid}/exams', headers=admin, json=payload).json()['id']
    sid3 = client.post(f'/campus/exams/{eid3}/start', headers=student).json()['sitting_id']
    with SessionLocal() as db:
        db.get(CampusSitting, sid3).deadline = time.time() - 1
        db.commit()
    assert client.put(f'/campus/sittings/{sid3}/answers', headers=student, json={'answers': {'0': 0}}).status_code == 409
    assert client.post(f'/campus/sittings/{sid3}/submit', headers=student).json()['score'] == 0
    with SessionLocal() as db:
        db.get(Campus, cid).access_until = time.time() - 1
        db.commit()
    assert client.post(f'/campus/{cid}/exams', headers=admin, json=payload).status_code == 402
    assert client.get(f'/campus/{cid}/report', headers=admin).status_code == 200


def test_old_prototype_database_is_upgraded(tmp_path):
    from sqlalchemy import create_engine, inspect, text
    from app.campus_models import upgrade_schema
    eng = create_engine(f'sqlite:///{tmp_path / "old.db"}')
    with eng.begin() as conn:
        conn.execute(text('CREATE TABLE campus_enrollments (id INTEGER PRIMARY KEY, campus_id INT, user_id INT, classroom VARCHAR(80))'))
        conn.execute(text("INSERT INTO campus_enrollments VALUES (1, 1, 1, '10A')"))
    upgrade_schema(eng)
    assert {'section_id', 'roll', 'status'} <= {c['name'] for c in inspect(eng).get_columns('campus_enrollments')}
    with eng.connect() as conn:
        assert conn.execute(text('SELECT status FROM campus_enrollments')).scalar() == 'active'


def test_staff_preview_and_bangladesh_day(client):
    from app.routers import campus as campus_router
    admin, _ = account(client, '01911111171', 'Owner')
    cid = client.post('/campus', headers=admin, json={'name': 'Preview School', 'kind': 'school'}).json()['id']
    sec = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '8', 'section': 'C'}).json()
    # Staff see straight away that they cannot join their own institution as a student.
    assert client.post('/campus/join/preview', headers=admin, json={'code': sec['code']}).json()['already'] == 'staff'
    # Overview counts "today" by the Bangladesh calendar, the day the teacher's browser marks.
    assert client.get(f'/campus/{cid}/overview', headers=admin).json()['today'] == campus_router.bd_today().isoformat()
