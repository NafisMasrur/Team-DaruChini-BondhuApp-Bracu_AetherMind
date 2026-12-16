"""Overview semantics regression (mobile release P0, 16 Dec 2026).

Class 9 A has 12 enrolled. Physics topic "X": 6 need help, 4 other assessed, 1 with too few answers, 1 with none.
Math has a topic with the same title "X" that nobody needs help with. The server must keep the two apart
(subject + chapter + topic), and the overview model (section-summary.js) must read
"৬ জনের সহায়তা দরকার · ১০ জন মূল্যায়িত · ২ জনের তথ্য বাকি". A teacher of 9 B only must not reach 9 A,
also not through the API directly. All people here are made up."""
import json
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from tests.test_academic import account, join

ROOT = Path(__file__).resolve().parents[2]


def mcq(subject, chapter, n):
    return {'text': f'{subject} প্রশ্ন {n}: সঠিক উত্তর বাছো', 'subject': subject, 'topic': 'X', 'chapter': chapter,
            'question_type': 'MCQ', 'options': ['ক', 'খ', 'গ', 'ঘ'], 'correct': 0}


def exam(client, admin, cid, sec, title, qs):
    now = time.time()
    r = client.post(f'/campus/{cid}/exams', headers=admin, json={'title': title, 'section_id': sec, 'duration_minutes': 30,
                                                               'opens_at': now - 60, 'closes_at': now + 3600, 'questions': qs,
                                                               'release_after': 'submit'})
    assert r.status_code == 201, r.text
    return r.json()['id']


def sit(client, stu, eid, answers):
    s = client.post(f'/campus/exams/{eid}/start', headers=stu).json()
    assert client.put(f"/campus/sittings/{s['sitting_id']}/answers", headers=stu, json={'answers': answers}).status_code == 200
    assert client.post(f"/campus/sittings/{s['sitting_id']}/submit", headers=stu).status_code == 200


@pytest.fixture(scope='module')
def school(client):
    admin, _ = account(client, '01944440001', 'Head (overview test)')
    teacher, _ = account(client, '01944440002', 'Teacher of 9 B only')
    cid = client.post('/campus', headers=admin, json={'name': 'Overview Test School', 'kind': 'school'}).json()['id']
    a = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '9', 'group': 'Science', 'section': 'A'}).json()
    b = client.post(f'/campus/{cid}/sections', headers=admin, json={'klass': '9', 'group': 'Science', 'section': 'B'}).json()
    assert client.post(f"/campus/{cid}/sections/{b['id']}/teachers", headers=admin,
                       json={'phone': '01944440002', 'subject': 'পদার্থবিজ্ঞান'}).status_code == 201
    kids = []
    for i in range(1, 13):
        h, uid = account(client, f'019444410{i:02d}', f'শিক্ষার্থী {i}')
        join(client, admin, cid, h, a['code'], str(i))
        kids.append((h, uid))
    other, other_id = account(client, '01944442001', 'শিক্ষার্থী খ১')
    join(client, admin, cid, other, b['code'], '1')
    phy = [mcq('physics', 'বল', n) for n in range(3)]
    mat = [mcq('math', 'সরল সমীকরণ', n) for n in range(3)]
    e1 = exam(client, admin, cid, a['id'], 'CT ১', phy + mat)
    e2 = exam(client, admin, cid, a['id'], 'CT ১ (দেরিতে)', [mcq('physics', 'বল', 9)])
    e3 = exam(client, admin, cid, a['id'], 'CT গণিত', mat)
    for i, (h, _) in enumerate(kids, 1):
        if i <= 10:   # 1-6 miss every physics question (need help), 7-10 get them right; everyone gets math right
            wrong = i <= 6
            sit(client, h, e1, {str(q): (1 if wrong and q < 3 else 0) for q in range(6)})
        if i == 11:   # one physics answer only: too little evidence
            sit(client, h, e2, {'0': 0})
        if i >= 11:
            sit(client, h, e3, {str(q): 0 for q in range(3)})
    return dict(admin=admin, teacher=teacher, cid=cid, a=a, b=b, kids=kids, other_id=other_id)


def test_same_title_stays_distinct_on_the_server(client, school):
    d = client.get(f"/campus/{school['cid']}/academic", headers=school['admin']).json()
    xs = [t for t in d['heatmap']['topics'] if t['topic'] == 'X']
    assert sorted(t['subject'] for t in xs) == ['math', 'physics']
    cells = d['heatmap']['cells']
    uid1 = school['kids'][0][1]
    assert cells[f'{uid1}|physics|বল|X']['status'] == 'intervention'
    assert cells[f'{uid1}|math|সরল সমীকরণ|X']['status'] == 'strong'
    uid11, uid12 = school['kids'][10][1], school['kids'][11][1]
    assert cells[f'{uid11}|physics|বল|X']['status'] == 'insufficient'
    assert f'{uid12}|physics|বল|X' not in cells


@pytest.mark.skipif(shutil.which('node') is None, reason='node not installed')
def test_overview_model_reads_the_server_response(client, school, tmp_path):
    d = client.get(f"/campus/{school['cid']}/academic", headers=school['admin']).json()
    secs = [{'id': s['id'], 'klass': s['klass'], 'label': s['label']} for s in d['filters']['sections']]
    (tmp_path / 'acad.json').write_text(json.dumps({'acad': d, 'sections': secs, 'a': school['a']['id']}, ensure_ascii=False), encoding='utf-8')
    script = f"""
      const SS = require({json.dumps(str(ROOT / 'section-summary.js'))});
      const {{acad, sections, a}} = JSON.parse(require('fs').readFileSync({json.dumps(str(tmp_path / 'acad.json'))}, 'utf8'));
      const g = SS.build(acad, sections, {{klass: '9', section: String(a)}}).groups[0];
      const phy = g.topics.find(t => t.subject === 'physics' && t.topic === 'X');
      const mat = g.topics.find(t => t.subject === 'math' && t.topic === 'X');
      const b = SS.learners(acad, g, phy);
      process.stdout.write(JSON.stringify({{enrolled: g.enrolled, phy: SS.countLine(phy.stats), mat: [mat.stats.need, mat.stats.assessed],
        people: Object.values(b).flat().length, ten: SS.build(acad, sections, {{klass: '10', section: String(a)}}).groups.length}}));
    """
    out = json.loads(subprocess.run(['node', '-e', script], capture_output=True, text=True, encoding='utf-8', check=True).stdout)
    assert out['enrolled'] == 12
    assert out['phy'] == '৬ জনের সহায়তা দরকার · ১০ জন মূল্যায়িত · ২ জনের তথ্য বাকি'
    assert out['mat'] == [0, 12]
    assert out['people'] == 12          # all 12 learners appear in the topic details
    assert out['ten'] == 0              # class 10 never keeps 9 A


def test_restricted_teacher_cannot_reach_another_section(client, school):
    cid, t, a = school['cid'], school['teacher'], school['a']['id']
    assert client.get(f'/campus/{cid}/academic?section_id={a}', headers=t).status_code == 403
    mine = client.get(f'/campus/{cid}/academic', headers=t).json()
    assert {r['section_id'] for r in mine['heatmap']['rows']} == {school['b']['id']}
    by_class = client.get(f'/campus/{cid}/academic?klass=9', headers=t).json()
    assert {r['section_id'] for r in by_class['heatmap']['rows']} == {school['b']['id']}
    assert not any(k.startswith(f"{school['kids'][0][1]}|") for k in by_class['heatmap']['cells'])
    uid = school['kids'][0][1]
    assert client.get(f'/campus/{cid}/academic/cell?student_id={uid}&topic=X&subject=physics&chapter=বল', headers=t).status_code in (403, 404)
    assert client.get(f'/campus/{cid}/students/{uid}/profile', headers=t).status_code in (403, 404)
    assert client.get(f"/campus/{cid}/students/{school['other_id']}/profile", headers=t).status_code == 200


@pytest.mark.xfail(strict=True, reason='Known: with ?klass= the filter list names sections the teacher is not assigned to '
                                        '(labels only, no learners or results). Access rules are out of scope for the visual release.')
def test_filter_labels_do_not_name_unassigned_sections(client, school):
    d = client.get(f"/campus/{school['cid']}/academic?klass=9", headers=school['teacher']).json()
    assert {s['id'] for s in d['filters']['sections']} == {school['b']['id']}
