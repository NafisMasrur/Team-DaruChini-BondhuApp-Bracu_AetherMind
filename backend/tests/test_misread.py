"""ভুল বুঝেছে? জানাও: misread photo reports and the team's review list."""
from app.routers.misread import changes


def account(client, phone, name):
    r = client.post('/auth/register', json={'phone': phone, 'pin': '4321', 'name': name})
    assert r.status_code == 201, r.text
    return {'Authorization': 'Bearer ' + r.json()['token']}


def test_changes_pick_out_the_misread_words():
    assert changes('x2 + 3x = 10', 'x² + 3x = 10') == [{'read': 'x2', 'fixed': 'x²'}]
    assert changes('বেগ 20 m/s, সময় 5 s', 'বেগ 20 m/s, সময় 8 s') == [{'read': '5', 'fixed': '8'}]
    assert changes('same', 'same') == []


def test_student_reports_and_sees_own_reports(client):
    a = account(client, '01922220001', 'Misread A')
    b = account(client, '01922220002', 'Misread B')
    body = {'read_text': 'একটি বস্তুর বেগ 2O m/s', 'corrected_text': 'একটি বস্তুর বেগ 20 m/s',
            'ocr_engine': 'tesseract', 'ocr_note': 'ok', 'subject': 'physics', 'chapter': 'গতি'}
    r = client.post('/misread', headers=a, json=body)
    assert r.status_code == 201, r.text
    got = r.json()
    assert got['status'] == 'new' and got['changes'] == [{'read': '2O', 'fixed': '20'}] and 'ধন্যবাদ' in got['message']
    assert 'phone' not in got and 'user_id' not in got
    # nothing changed, or blank: refused
    assert client.post('/misread', headers=a, json={**body, 'corrected_text': body['read_text'] + '  '}).status_code == 422
    assert client.post('/misread', headers=a, json={**body, 'corrected_text': '   '}).status_code == 422
    assert client.post('/misread', json=body).status_code == 401
    mine = client.get('/misread/mine', headers=a).json()['items']
    assert [m['id'] for m in mine] == [got['id']]
    assert client.get('/misread/mine', headers=b).json()['items'] == []
    # a student is not on the team
    assert client.get('/misread/can-review', headers=a).json() == {'reviewer': False}
    assert client.get('/misread/review', headers=a).status_code == 403
    assert client.patch(f"/misread/{got['id']}", headers=a, json={'status': 'fixed'}).status_code == 403


def test_team_review_list_counts_and_common_misreads(client):
    student = account(client, '01922220003', 'Misread C')
    for read, fixed in [('x2 - 4 = 0', 'x² - 4 = 0'), ('y = x2 + 1', 'y = x² + 1'), ('5 x 3', '5 × 3')]:
        assert client.post('/misread', headers=student, json={'read_text': read, 'corrected_text': fixed}).status_code == 201
    staff = account(client, '01922220004', 'Misread team')
    assert client.post('/campus', headers=staff, json={'name': 'Misread Test School', 'kind': 'school'}).status_code in (200, 201)
    assert client.get('/misread/can-review', headers=staff).json() == {'reviewer': True}
    r = client.get('/misread/review', headers=staff).json()
    assert r['total'] >= 3 and r['counts']['new'] >= 3
    assert r['common'][0] == {'read': 'x2', 'fixed': 'x²', 'times': 2}
    first = r['items'][0]
    assert {'read_text', 'corrected_text', 'changes', 'status'} <= set(first) and 'phone' not in first
    p = client.patch(f"/misread/{first['id']}", headers=staff, json={'status': 'fixed', 'team_note': 'নতুন নিয়ম যোগ হয়েছে'})
    assert p.status_code == 200 and p.json()['status'] == 'fixed' and p.json()['team_note'] == 'নতুন নিয়ম যোগ হয়েছে'
    fixed = client.get('/misread/review?status=fixed', headers=staff).json()['items']
    assert first['id'] in [m['id'] for m in fixed]
    assert client.get('/misread/review?status=bogus', headers=staff).status_code == 422
    assert client.patch('/misread/999999', headers=staff, json={'status': 'seen'}).status_code == 404
    assert client.patch(f"/misread/{first['id']}", headers=staff, json={'status': 'bogus'}).status_code == 422
