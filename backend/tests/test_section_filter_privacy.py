"""Regression: a teacher limited to some sections must not learn the names of other sections or classes
from the institution dashboard's filter lists, whatever class or section filter is picked.
(Before the fix, choosing a class filled the section list with every section in the institution.)"""
from tests.test_academic import account


def test_dashboard_filters_show_only_the_teachers_sections(client):
    admin, _ = account(client, '01977110001', 'Head (filter test)')
    teacher, _ = account(client, '01977110002', 'Section 10A teacher')
    cid = client.post('/campus', headers=admin, json={'name': 'Filter Test School', 'kind': 'school'}).json()['id']
    a = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'A'}).json()
    b = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '10', 'group': 'Science', 'section': 'B'}).json()
    c9 = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '9', 'group': 'Science', 'section': 'A'}).json()
    assert client.post(f"/campus/{cid}/sections/{a['id']}/teachers", headers=admin,
                       json={'phone': '01977110002', 'subject': 'পদার্থবিজ্ঞান'}).status_code == 201

    for query in ('', '?klass=10', '?klass=9', f"?section_id={a['id']}", f"?klass=10&section_id={a['id']}"):
        r = client.get(f'/campus/{cid}/academic{query}', headers=teacher)
        assert r.status_code == 200, (query, r.text)
        f = r.json()['filters']
        assert [s['id'] for s in f['sections']] == [a['id']], query
        assert f['classes'] == ['10'], query
        assert not {b['id'], c9['id']} & {s['id'] for s in f['sections']}, query

    # a section that is not theirs is still refused
    assert client.get(f"/campus/{cid}/academic?section_id={b['id']}", headers=teacher).status_code == 403

    # the admin keeps the full lists, and the response shape is unchanged
    f = client.get(f'/campus/{cid}/academic?klass=10', headers=admin).json()['filters']
    assert {s['id'] for s in f['sections']} == {a['id'], b['id'], c9['id']}
    assert f['classes'] == ['10', '9']
    assert set(f) == {'sections', 'classes', 'exams', 'subjects', 'chapters'}
    assert set(f['sections'][0]) == {'id', 'label', 'klass'}
