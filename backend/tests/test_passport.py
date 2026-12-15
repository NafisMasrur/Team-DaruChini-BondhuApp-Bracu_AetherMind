"""Connected learning: one student, a school and a private teacher.

Covers the live flow used on Demo Day (teacher assigns an exam to one connected student and it appears in the
student's list), the Learning Passport (same concept matched across environments, recurring weakness only with
enough answers in two places), and consent: a private teacher sees school results only after the student allows it.
"""
import time

from tests.test_campus import account, enroll


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


PARALLEL_SCHOOL = {'text': '6 Ω ও 3 Ω সমান্তরালে। তুল্যরোধ?', 'subject': 'physics', 'topic': 'রোধের সমবায়',
                   'question_type': 'সমান্তরাল রোধের তুল্যরোধ', 'options': ['2 Ω', '9 Ω'], 'correct': 0}
PARALLEL_TUTOR = {'kind': 'mcq', 'text': '4 Ω ও 4 Ω সমান্তরালে। তুল্যরোধ?', 'subject': 'physics', 'topic': 'সমান্তরাল সমবায়',
                  'options': ['8 Ω', '2 Ω'], 'correct': 1, 'marks': 1}


def test_connected_student_exam_assignment_passport_and_consent(client):
    admin, _ = account(client, '01866000001', 'School admin')
    school_t, _ = account(client, '01866000002', 'Rahman Sir')
    student, sid = account(client, '01866000003', 'Tasnim')
    cid = client.post('/campus', headers=admin, json={'name': 'Passport School', 'kind': 'school'}).json()['id']
    sec = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'A'}).json()
    assert client.post(f'/campus/{cid}/sections/{sec["id"]}/teachers', headers=admin, json={'phone': '01866000002', 'subject': 'Physics'}).status_code == 201
    enroll(client, admin, cid, student, sec['code'], '1')

    # School exam: 4 parallel-resistance questions, 1 correct (25 %)
    exam = client.post(f'/campus/{cid}/exams', headers=school_t, json={
        'title': 'School test', 'section_id': sec['id'], 'duration_minutes': 10, 'opens_at': time.time() - 10,
        'closes_at': time.time() + 1000, 'questions': [PARALLEL_SCHOOL] * 4}).json()['id']
    sit = client.post(f'/campus/exams/{exam}/start', headers=student).json()['sitting_id']
    client.put(f'/campus/sittings/{sit}/answers', headers=student, json={'answers': {'0': 0, '1': 1, '2': 1, '3': 1}})
    client.post(f'/campus/sittings/{sit}/submit', headers=student)

    # Independent teacher, connected by Bondhu student ID
    t = client.post('/teacher/register', json={'name': 'Ahmed Sir', 'phone': '01866000004', 'pin': '1234', 'subjects': ['physics']}).json()
    t_tok = t['token']
    code = client.get('/student/teachers', headers=student).json()['student_code']
    conn = client.post('/teacher/invite-student', headers=_h(t_tok), json={'student_code': code, 'subjects': ['physics']}).json()['connection_id']
    assert client.post(f'/student/teachers/connections/{conn}/decide', headers=student, json={'accept': True}).status_code == 200

    # Live flow: an exam assigned to this one student shows up in the student's list
    created = client.post('/teacher/exams', headers=_h(t_tok), json={'title': 'Parallel quiz', 'subject': 'physics',
                                                                      'questions': [PARALLEL_TUTOR] * 4, 'student_ids': [sid]})
    assert created.status_code == 201, created.text
    assert created.json()['assigned_students'] == 1
    mine = client.get('/student/teacher-exams', headers=student).json()['exams']
    te = next(e for e in mine if e['title'] == 'Parallel quiz')
    st = client.post(f'/student/teacher-exams/{te["id"]}/start', headers=student).json()['sitting_id']
    client.put(f'/student/teacher-sittings/{st}/answers', headers=student, json={'answers': {'0': 1, '1': 0, '2': 0, '3': 0}})
    client.post(f'/student/teacher-sittings/{st}/submit', headers=student)
    res = client.get(f'/student/teacher-sittings/{st}/result', headers=student).json()
    assert [q['outcome'] for q in res['questions']] == ['correct', 'incorrect', 'incorrect', 'incorrect']

    # Learning Passport: both places, same concept, recurring
    p = client.get('/student/learning-passport', headers=student).json()
    row = next(r for r in p['concepts'] if r['key'] == 'physics:parallel_resistance')
    assert row['recurring'] and len(row['weak_in']) == 2
    assert {c['mastery'] for c in row['cells'].values()} == {25}
    assert {s['kind'] for s in p['sources']} == {'school', 'private'}

    # Consent: the tutor sees only his own exams until the student allows school results
    g = client.get(f'/teacher/students/{sid}/connected-gaps', headers=_h(t_tok)).json()
    assert g['consent']['institutional_results'] is False
    assert [s['kind'] for s in g['sources']] == ['private']
    client.patch(f'/student/teachers/connections/{conn}/sharing', headers=student, json={'sharing_prefs': {'institutional_results': True}})
    g = client.get(f'/teacher/students/{sid}/connected-gaps', headers=_h(t_tok)).json()
    assert g['consent']['institutional_results'] is True
    assert {s['kind'] for s in g['sources']} == {'school', 'private'}
    assert next(r for r in g['concepts'] if r['key'] == 'physics:parallel_resistance')['recurring']
    # ...and loses it again when the student turns it off
    client.patch(f'/student/teachers/connections/{conn}/sharing', headers=student, json={'sharing_prefs': {'institutional_results': False}})
    assert [s['kind'] for s in client.get(f'/teacher/students/{sid}/connected-gaps', headers=_h(t_tok)).json()['sources']] == ['private']

    # A teacher who is not connected cannot look
    other = client.post('/teacher/register', json={'name': 'Stranger', 'phone': '01866000005', 'pin': '1234'}).json()['token']
    assert client.get(f'/teacher/students/{sid}/connected-gaps', headers=_h(other)).status_code == 403


def test_concepts_match_by_stored_words(client):
    from app.passport import concept_of
    assert concept_of({'subject': 'physics', 'topic': 'রোধের সমবায়', 'question_type': 'সমান্তরালে প্রবাহ'})[0] == 'physics:parallel_resistance'
    assert concept_of({'subject': 'physics', 'topic': 'রোধের সমবায়', 'question_type': 'শ্রেণি রোধের তুল্যরোধ'})[0] == 'physics:series_resistance'
    assert concept_of({'subject': 'math', 'topic': 'উৎপাদকে বিশ্লেষণ'})[0] == 'math:উৎপাদকে বিশ্লেষণ'
