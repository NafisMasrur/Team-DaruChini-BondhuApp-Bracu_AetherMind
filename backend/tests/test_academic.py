"""Exam -> weakness -> "শিক্ষকের সাহায্য চাই" -> teacher inbox -> consultation -> reassessment -> improvement,
with the privacy rules checked on the server (separate student and teacher sessions)."""
import time

from fastapi.testclient import TestClient

from app.main import app
from app.topic_bank import PAR, OHM


def account(client, phone, name):
    r = client.post('/auth/register', json={'phone': phone, 'pin': '4321', 'name': name})
    assert r.status_code == 201, r.text
    return {'Authorization': 'Bearer ' + r.json()['token']}, r.json()['user']['id']


def join(client, admin, cid, student, code, roll):
    assert client.post('/campus/join', headers=student, json={'code': code, 'roll': roll}).status_code == 200
    pending = client.get(f'/campus/{cid}/students?status=pending', headers=admin).json()
    eid = next(r['enrollment_id'] for r in pending if r['roll'] == roll)
    assert client.post(f'/campus/{cid}/students/{eid}/decision', headers=admin, json={'action': 'approve'}).status_code == 200


def item(q):
    keys = ('text', 'subject', 'topic', 'question_type', 'options', 'correct', 'chapter', 'chapter_no', 'subtopic',
            'difficulty', 'concept', 'solution', 'distractors', 'book_ref', 'simulation_id')
    return {k: q[k] for k in keys if q.get(k) is not None}


CQ = {'kind': 'cq', 'text': 'চিত্রে ৬ Ω ও ৩ Ω রোধ সমান্তরালে ১২ V উৎসের সাথে যুক্ত।', 'subject': 'physics', 'topic': 'রোধের সমবায়',
      'question_type': 'সৃজনশীল: বর্তনী', 'chapter': 'চল বিদ্যুৎ', 'marks': 10,
      'parts': [{'label': 'ক', 'text': 'রোধ কাকে বলে?', 'marks': 1, 'rubric': [{'step': 'সংজ্ঞা', 'marks': 1}], 'answer': 'প্রবাহে বাধা'},
                {'label': 'খ', 'text': 'তুল্যরোধ নির্ণয় করো।', 'marks': 2,
                 'rubric': [{'step': '1/R = 1/6 + 1/3 লেখা', 'marks': 1}, {'step': 'R = 2 Ω', 'marks': 1}], 'answer': 'R = 2 Ω'}]}


def test_full_support_flow_and_privacy(client):
    admin, _ = account(client, '01933330001', 'Head (support test)')
    phys, phys_id = account(client, '01933330002', 'Physics teacher')
    maths, _ = account(client, '01933330003', 'Math teacher')
    stu, stu_id = account(client, '01933330004', 'Tasnim test')
    mate, mate_id = account(client, '01933330005', 'Classmate')
    other_admin, _ = account(client, '01933330006', 'Other school head')
    cid = client.post('/campus', headers=admin, json={'name': 'Support Test School', 'kind': 'school'}).json()['id']
    other = client.post('/campus', headers=other_admin, json={'name': 'Other School', 'kind': 'school'}).json()['id']
    sec = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'A'}).json()
    for phone, subj in (('01933330002', 'পদার্থবিজ্ঞান'), ('01933330003', 'গণিত')):
        assert client.post(f"/campus/{cid}/sections/{sec['id']}/teachers", headers=admin, json={'phone': phone, 'subject': subj}).status_code == 201
    join(client, admin, cid, stu, sec['code'], '1')
    join(client, admin, cid, mate, sec['code'], '2')

    now = time.time()
    qs = [item(PAR[0]), item(PAR[1]), item(PAR[3]), item(OHM[0]), CQ]
    exam = client.post(f'/campus/{cid}/exams', headers=admin, json={
        'title': 'চল বিদ্যুৎ টেস্ট', 'section_id': sec['id'], 'duration_minutes': 30, 'opens_at': now - 60, 'closes_at': now + 3600,
        'questions': qs, 'release_after': 'submit'})
    assert exam.status_code == 201, exam.text
    eid = exam.json()['id']

    # the student sits the exam: three parallel-resistance answers that add the resistances (the "concept" option)
    sit = client.post(f'/campus/exams/{eid}/start', headers=stu).json()
    assert sit['questions'][4]['kind'] == 'cq' and 'rubric' not in str(sit['questions'][4]) and 'correct' not in sit['questions'][0]
    sid = sit['sitting_id']
    assert client.put(f'/campus/sittings/{sid}/answers', headers=stu, json={'answers': {'0': 0, '1': 0, '2': 0, '3': 2}}).status_code == 200
    assert client.put(f'/campus/sittings/{sid}/cq/4/খ', headers=stu, json={'text': 'R = 6 + 3 = 9 Ω'}).status_code == 200
    res = client.post(f'/campus/sittings/{sid}/submit', headers=stu).json()['result']
    assert [r['outcome'] for r in res] == ['incorrect', 'incorrect', 'incorrect', 'correct', 'pending']
    assert client.put(f'/campus/sittings/{sid}/cq/4/খ', headers=stu, json={'text': 'late'}).status_code == 409

    # result dashboard: answers released after own submission for this exam, CQ waits for marks
    d = client.get(f'/campus/sittings/{sid}/dashboard', headers=stu).json()
    assert d['released'] and d['total']['pending'] == 1 and d['total']['correct'] == 1
    q0 = d['questions'][0]
    assert q0['your_answer'] == '৯ Ω' and q0['correct_answer'] == '২ Ω' and q0['steps'] and q0['book_ref'] and q0['similar']
    assert q0['mistake'] == 'concept'
    assert client.get(f'/campus/sittings/{sid}/dashboard', headers=mate).status_code == 404

    # option B: the student checks their own CQ answer against the rubric (does not change reports)
    sc = client.put(f'/campus/sittings/{sid}/cq/4/খ/self-check', headers=stu, json={'checks': [0]}).json()
    assert sc['self_marks'] == 1

    # the teacher marks the CQ part: only the assigned teacher's sections, never above the part's marks
    assert client.put(f'/campus/{cid}/sittings/{sid}/cq/4/খ/marks', headers=phys, json={'marks': 3}).status_code == 422
    assert client.put(f'/campus/{other}/sittings/{sid}/cq/4/খ/marks', headers=other_admin, json={'marks': 1}).status_code == 404
    pend = client.get(f'/campus/{cid}/cq-marking', headers=phys).json()
    assert len(pend) == 1 and pend[0]['parts'][1]['answer'].startswith('R = 6')
    m = client.put(f'/campus/{cid}/sittings/{sid}/cq/4/খ/marks', headers=phys, json={'marks': 0.5, 'feedback': 'সমান্তরালে যোগ নয়'})
    assert m.json()['outcome'] == 'partial'
    d = client.get(f'/campus/sittings/{sid}/dashboard', headers=stu).json()
    topic = next(t for t in d['topics'] if t['topic'] == 'রোধের সমবায়')
    # 3 wrong MCQs + CQ ক unanswered (0/1) + খ 0.5/2 on this topic: enough evidence, real weakness
    assert topic['evidence'] == 5 and topic['status'] == 'intervention'
    ohm = next(t for t in d['topics'] if t['topic'] == 'ওহমের সূত্র')
    assert ohm['evidence'] == 1 and ohm['status'] == 'insufficient'   # one answer is never a verdict

    # "শিক্ষকের সাহায্য চাই" on the wrong question -> routed to the physics teacher of the section
    note = 'স্যার, সমান্তরাল রোধে কোন সূত্র কখন ব্যবহার করব বুঝতে পারছি না।'
    r = client.post(f'/campus/{cid}/help-requests', headers=stu, json={'scope': 'question', 'sitting_id': sid, 'question_index': 0,
                                                                      'reasons': ['concept', 'shy'], 'wants': ['individual'], 'note': note})
    assert r.status_code == 201, r.text
    rid = r.json()['id']
    assert r.json()['assigned_to']['id'] == phys_id and r.json()['subject'] == 'physics'
    assert client.get(f'/campus/{cid}/inbox', headers=maths).json()['items'] == []          # unrelated teacher sees nothing
    assert client.get(f'/campus/help-requests/{rid}', headers=maths).status_code == 404
    assert client.get(f'/campus/help-requests/{rid}', headers=mate).status_code == 404      # classmates never see it
    assert client.get(f'/campus/help-requests/{rid}', headers=other_admin).status_code == 404
    inbox = client.get(f'/campus/{cid}/inbox', headers=phys).json()['items']
    assert [i['id'] for i in inbox] == [rid] and inbox[0]['note'] == note
    assert [i['id'] for i in client.get(f'/campus/{cid}/inbox', headers=admin).json()['items']] == [rid]
    notes = client.get('/notifications', headers=phys).json()
    assert notes['unread'] >= 1 and notes['items'][0]['ref_id'] == rid
    teachers = f"/campus/{cid}/sections/{sec['id']}/teachers"
    assert client.delete(f'{teachers}/{phys_id}', headers=admin).status_code == 200
    empty = client.get(f'/campus/{cid}/inbox', headers=phys).json()
    assert not empty['items'] and not empty['counts']
    assert client.get(f'/campus/help-requests/{rid}', headers=phys).status_code == 404
    assert not any(n['ref_type'] == 'request' for n in client.get('/notifications', headers=phys).json()['items'])
    assert client.get(f'/campus/{cid}/inbox', headers=admin).json()['items'][0]['id'] == rid
    assert client.post(teachers, headers=admin, json={'phone':'01933330002','subject':'পদার্থবিজ্ঞান'}).status_code == 201
    detail = client.get(f'/campus/help-requests/{rid}', headers=phys).json()
    assert detail['status'] == 'viewed' and detail['question']['your_answer'] == '৯ Ω' and detail['question']['correct_answer'] == '২ Ω'
    assert detail['topic_summary']['status'] == 'intervention' and detail['roll'] == '1'

    # teacher reply (seen by the student) and a private note (never sent to the student)
    client.post(f'/campus/help-requests/{rid}/messages', headers=phys, json={'body': 'সমান্তরালে উল্টো করে যোগ করতে হয়: 1/R = 1/R₁ + 1/R₂', 'kind': 'explanation'})
    client.post(f'/campus/help-requests/{rid}/messages', headers=phys, json={'body': 'ক্লাসে প্রশ্ন করতে সংকোচ করে', 'private': True})
    mine = client.get(f'/campus/{cid}/my-help', headers=stu).json()
    texts = [x['body'] for x in mine[0]['messages']]
    assert any('1/R' in t for t in texts) and not any('সংকোচ' in t for t in texts)
    assert 'private' not in str([x for x in mine[0]['messages'] if x['private']])
    assert client.get('/notifications', headers=stu).json()['unread'] >= 1
    assert client.post(f'/campus/help-requests/{rid}/messages', headers=stu, json={'body': 'secret', 'private': True}).status_code == 422
    client.post(f'/campus/help-requests/{rid}/messages', headers=stu, json={'body': 'ধন্যবাদ স্যার, কাল দেখা করব।'})

    # consultation for the request; the student sees time and place, never the private note
    when = time.time()   # after the exam, before the reassessment
    k = client.post(f'/campus/{cid}/meetings', headers=phys, json={'student_ids': [stu_id], 'topic': 'রোধের সমবায়', 'subject': 'physics',
                                                                     'starts_at': when, 'location': 'রুম ২০৪', 'instructions': 'খাতা আনবে',
                                                                     'private_note': 'বাবা-মাকে জানাতে হবে', 'request_id': rid})
    assert k.status_code == 201, k.text
    kid = k.json()['id']
    mk = client.get(f'/campus/{cid}/my-meetings', headers=stu).json()
    assert mk[0]['location'] == 'রুম ২০৪' and 'private_note' not in mk[0] and 'outcome' not in mk[0]
    assert client.post(f'/campus/{cid}/meetings', headers=maths, json={'student_ids': [stu_id], 'starts_at': when + 9999}).status_code in (201, 403)
    assert client.post(f'/campus/{other}/meetings', headers=other_admin, json={'student_ids': [stu_id], 'starts_at': when}).status_code == 404
    client.patch(f'/campus/meetings/{kid}', headers=phys, json={'status': 'completed', 'attended': [stu_id], 'outcome': 'ভালো বুঝেছে'})
    assert client.get(f'/campus/help-requests/{rid}', headers=phys).json()['status'] == 'reassessment_required'

    # reassessment on the same topic: before = the measured mastery, after = real answers
    a = client.post(f'/campus/{cid}/assignments', headers=phys, json={'student_ids': [stu_id], 'kind': 'reassessment', 'topic': 'রোধের সমবায়',
                                                                       'subtopic': 'সমান্তরাল সমবায়', 'count': 4, 'consultation_id': kid, 'request_id': rid})
    assert a.status_code == 201, a.text
    aid = a.json()[0]['id']
    before = a.json()[0]['before_mastery']
    assert before is not None and before < 50
    take = client.get(f'/campus/assignments/{aid}', headers=stu).json()
    assert 'correct' not in take['questions'][0]
    assert client.get(f'/campus/assignments/{aid}', headers=mate).status_code == 404
    from app.db import SessionLocal
    from app.academic_models import Assignment
    with SessionLocal() as db:
        keys = {str(i): q['correct'] for i, q in enumerate(db.get(Assignment, aid).questions)}
    done = client.post(f'/campus/assignments/{aid}/submit', headers=stu, json={'answers': keys}).json()
    assert done['score'] == done['total'] and done['after_mastery'] == 100 and done['change'] > 0
    meetings = client.get(f'/campus/{cid}/meetings', headers=phys).json()
    imp = next(m for m in meetings if m['id'] == kid)['improvement']
    assert imp and imp[0]['after'] > imp[0]['before']

    # institution dashboard and heatmap (teacher scope), and the evidence behind one cell
    dash = client.get(f'/campus/{cid}/academic', headers=phys).json()
    assert dash['kpi']['students'] == 2 and dash['kpi']['improved'] == 1
    ranked = next(t for t in dash['heatmap']['topics'] if t['topic'] == 'রোধের সমবায়')
    assert ranked['board']['no'] == 11 and ranked['board']['source']['years'] == [2025]
    assert ranked['priority_score'] > 0
    cell = dash['heatmap']['cells'][f'{stu_id}|রোধের সমবায়']
    assert cell['evidence'] >= 5
    ev = client.get(f'/campus/{cid}/academic/cell', headers=phys, params={'student_id': stu_id, 'topic': 'রোধের সমবায়'}).json()
    assert ev['evidence'][-1]['answer'] == '৯ Ω'
    assert client.get(f'/campus/{other}/academic/cell', headers=other_admin, params={'student_id': stu_id, 'topic': 'x'}).status_code == 404
    assert client.get(f'/campus/{cid}/academic', headers=stu).status_code == 403

    # student profile for staff only
    prof = client.get(f'/campus/{cid}/students/{stu_id}/profile', headers=phys).json()
    assert prof['requests'] and next(k for k in prof['consultations'] if k['id'] == kid)['improvement']['change'] > 0
    assert prof['assignments'][0]['change'] > 0
    assert client.get(f'/campus/{cid}/students/{stu_id}/profile', headers=stu).status_code == 403

    # a request in a subject with no teacher in the section goes to the admin
    r2 = client.post(f'/campus/{cid}/help-requests', headers=stu, json={'scope': 'subject', 'subject': 'chemistry', 'reasons': ['other'], 'note': 'রসায়নে সাহায্য'})
    assert r2.json()['assigned_role'] == 'admin'
    # resolve and reopen
    client.patch(f'/campus/help-requests/{rid}', headers=phys, json={'status': 'resolved'})
    assert client.get(f'/campus/help-requests/{rid}', headers=stu).json()['status'] == 'resolved'
    client.patch(f'/campus/help-requests/{rid}', headers=phys, json={'status': 'in_progress'})
    assert client.patch(f'/campus/help-requests/{rid}', headers=phys, json={'assigned_to': phys_id}).status_code == 403

    # personal practice stays private until the student shares one result
    assert client.get(f'/campus/{cid}/students/{stu_id}/profile', headers=phys).json()['shared_practice'] == []
    client.post(f'/campus/{cid}/share-practice', headers=stu, json={'title': 'মক: চল বিদ্যুৎ', 'subject': 'physics', 'score': 7, 'total': 10, 'taken_at': 1.0})
    assert len(client.get(f'/campus/{cid}/students/{stu_id}/profile', headers=phys).json()['shared_practice']) == 1

    # everything is still there after the server restarts
    with TestClient(app) as again:
        assert again.get(f'/campus/{cid}/my-help', headers=stu).json()[0]['id'] in (rid, r2.json()['id'])
        assert again.get('/notifications', headers=stu).json()['items']


def test_office_hour_request(client):
    admin, _ = account(client, '01931110001', 'Head')
    teacher, tid = account(client, '01931110002', 'Teacher')
    stu, uid = account(client, '01931110003', 'Student')
    mate, _ = account(client, '01931110004', 'Classmate')
    cid = client.post('/campus', headers=admin, json={'name': 'Office Hours School', 'kind': 'school'}).json()['id']
    base = f'/campus/{cid}'
    sec = client.post(base+'/sections', headers=admin, json={'klass': '10', 'section': 'A'}).json()
    client.post(base+f"/sections/{sec['id']}/teachers", headers=admin, json={'phone': '01931110002', 'subject': 'physics'})
    for i, headers in enumerate([stu, mate]):
        join(client, admin, cid, headers, sec['code'], str(i+1))
    start = (int(time.time())//1800+4)*1800
    data = {'starts_at': start}
    assert client.post(base+'/hours', headers=stu, json=data).status_code == 403
    h = client.post(base+'/hours', headers=teacher, json=data).json()
    assert client.post(base+'/hours', headers=teacher, json=data).status_code == 409
    assert client.get(base+'/hours', headers=stu).json()[0]['id'] == h['id']
    body = dict(hour_id=h['id'], scope='topic', topic='Motion', subject='math', reasons=['consultation'])
    assert client.post(base+'/help-requests', headers=stu, json=body).status_code == 403
    body['subject'] = 'physics'
    req = client.post(base+'/help-requests', headers=stu, json=body).json()
    assert client.post(base+'/help-requests', headers=mate, json=body).status_code == 409
    assert not client.get(base+'/hours', headers=mate).json()
    detail = client.get(f"/campus/help-requests/{req['id']}", headers=teacher).json()
    assert detail['requested_start'] == start
    response = client.post(base+'/meetings', headers=teacher, json=dict(
        student_ids=[uid], request_id=req['id'], starts_at=start, topic='Motion'))
    assert response.status_code == 201, response.text

    paper = client.post(base+'/exams', headers=teacher, json=dict(
        title='Paper CT', section_id=sec['id'], paper=True, duration_minutes=30,
        opens_at=time.time()-3600, closes_at=time.time()-600, questions=[item(PAR[0]), item(PAR[1])]))
    assert paper.status_code == 201, paper.text
    path = base+f"/exams/{paper.json()['id']}/offline/{uid}"
    answers = {'answers': {'0': PAR[0]['correct']}}
    assert client.post(path, headers=stu, json=answers).status_code == 403
    assert client.post(path, headers=teacher, json=answers).json()['score'] == 1
    assert client.post(path, headers=teacher, json=answers).status_code == 409
