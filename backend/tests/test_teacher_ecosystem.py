"""End-to-end tests for the Bondhu Teacher Management & Academic Intervention ecosystem."""
import time


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_teacher_registration_activation_and_workspaces(client):
    # 1. Independent teacher registration
    r = client.post(
        "/teacher/register",
        json={
            "name": "Karim Sir",
            "phone": "01822000001",
            "pin": "1234",
            "teacher_type": "individual",
            "subjects": ["physics", "math"],
            "qualifications": "M.Sc. Physics",
            "experience_years": 4,
            "bio": "Private physics tutor",
        },
    )
    assert r.status_code == 201, r.text
    d = r.json()
    t_tok = d["token"]
    assert d["teacher"]["teacher_code"].startswith("BND-TCH-")
    assert d["teacher"]["teacher_type"] == "individual"
    assert d["teacher"]["verification_status"] == "unverified"
    assert d["teacher"]["workspaces"][0]["id"] == "private"

    # 2. Duplicate phone cannot register again; existing Bondhu user activates teacher profile instead
    r_dup = client.post("/teacher/register", json={"name": "Dup", "phone": "01822000001", "pin": "1234"})
    assert r_dup.status_code == 409

    stu_reg = client.post("/auth/register", json={"phone": "01822000002", "pin": "1234", "name": "Existing User"})
    assert stu_reg.status_code == 201
    u_tok = stu_reg.json()["token"]
    act = client.post("/teacher/activate", headers=_h(u_tok), json={"subjects": ["chemistry"], "qualifications": "B.Sc."})
    assert act.status_code == 201
    assert act.json()["teacher"]["teacher_code"].startswith("BND-TCH-")

    # 3. Teacher login
    lg = client.post("/teacher/login", json={"phone": "01822000001", "pin": "1234"})
    assert lg.status_code == 200
    assert lg.json()["teacher"]["name"] == "Karim Sir"

    # 4. Student cannot access teacher endpoints without TeacherProfile
    s_only = client.post("/auth/register", json={"phone": "01822000003", "pin": "1234", "name": "Pure Student"})
    assert s_only.status_code == 201
    assert client.get("/teacher/me", headers=_h(s_only.json()["token"])).status_code == 403


def test_bidirectional_connections_batches_privacy_and_entitlements(client):
    t = client.post("/teacher/register", json={"name": "Batch Teacher", "phone": "01833000001", "pin": "1234", "subjects": ["math"]}).json()
    t_tok = t["token"]

    s1 = client.post("/auth/register", json={"phone": "01833000002", "pin": "1234", "name": "Student One"}).json()
    s1_tok = s1["token"]
    s1_info = client.get("/student/teachers", headers=_h(s1_tok)).json()
    s1_code = s1_info["student_code"]
    assert s1_code.startswith("BND-STU-")

    # Method A: Teacher invites student by Bondhu Student ID -> Student accepts
    inv = client.post("/teacher/invite-student", headers=_h(t_tok), json={"student_code": s1_code, "subjects": ["math"]})
    assert inv.status_code == 201
    conn_id = inv.json()["connection_id"]
    # Duplicate invitation blocked
    assert client.post("/teacher/invite-student", headers=_h(t_tok), json={"student_code": s1_code, "subjects": ["math"]}).status_code == 409

    # Student accepts with sharing prefs
    dec = client.post(
        f"/student/teachers/connections/{conn_id}/decide",
        headers=_h(s1_tok),
        json={"accept": True, "sharing_prefs": {"subject_perf": True, "personal_mock": False, "personal_practice": False, "institutional_results": False}},
    )
    assert dec.status_code == 200

    # Student revokes/updates sharing preference
    patch = client.patch(f"/student/teachers/connections/{conn_id}/sharing", headers=_h(s1_tok), json={"sharing_prefs": {"personal_mock": True}})
    assert patch.status_code == 200
    assert patch.json()["sharing_prefs"]["personal_mock"] is True

    # Student requests the teacher by username. The teacher chooses a batch on approval.
    bat = client.post("/teacher/batches", headers=_h(t_tok), json={"name": "SSC Math 2027", "subject": "math", "level": "SSC"}).json()
    assert "invite_code" not in bat
    s2 = client.post("/auth/register", json={"phone": "01833000003", "pin": "1234", "name": "Student Two"}).json()
    s2_tok = s2["token"]
    join = client.post("/student/teachers/request", headers=_h(s2_tok), json={
        "teacher_handle": t["teacher"]["teacher_handle"], "guardian_consent": True})
    assert join.status_code == 200
    c2_id = join.json()["connection_id"]
    assert join.json()["status"] == "pending_teacher"

    app_r = client.post(f"/teacher/connections/{c2_id}/decide", headers=_h(t_tok),
                        json={"accept": True, "batch_id": bat["id"]})
    assert app_r.status_code == 200

    # Verify batch membership
    batches = client.get("/teacher/batches", headers=_h(t_tok)).json()["batches"]
    assert batches[0]["student_count"] == 1

    # A private code cannot be issued or used to bypass approval.
    assert client.post("/teacher/invite-codes", headers=_h(t_tok), json={}).status_code == 404
    assert client.post("/student/teachers/join-code", headers=_h(s2_tok), json={"code": "BAT-OLD"}).status_code == 404
    client.delete(f"/student/teachers/connections/{c2_id}", headers=_h(s2_tok))
    assert client.get("/teacher/batches", headers=_h(t_tok)).json()["batches"][0]["student_count"] == 0


def test_full_intervention_lifecycle_exam_weakness_inbox_consultation_reassessment(client):
    # Register independent teacher + student
    t = client.post("/teacher/register", json={"name": "Intervention Sir", "phone": "01844000001", "pin": "1234", "subjects": ["physics"]}).json()
    t_tok = t["token"]
    s = client.post("/auth/register", json={"phone": "01844000002", "pin": "1234", "name": "Tanvir"}).json()
    s_tok = s["token"]
    s_code = client.get("/student/teachers", headers=_h(s_tok)).json()["student_code"]

    conn_id = client.post("/teacher/invite-student", headers=_h(t_tok), json={"student_code": s_code, "subjects": ["physics"]}).json()["connection_id"]
    client.post(f"/student/teachers/connections/{conn_id}/decide", headers=_h(s_tok), json={"accept": True})
    stu_id = client.get("/teacher/connections", headers=_h(t_tok)).json()["connections"][0]["student_id"]

    # Teacher creates a question in their bank + creates a mixed MCQ+CQ exam
    q_res = client.post(
        "/teacher/questions",
        headers=_h(t_tok),
        json={
            "kind": "mcq",
            "subject": "physics",
            "chapter": "চল বিদ্যুৎ",
            "topic": "সমান্তরাল সমবায়",
            "text": "৬ ও ৩ ওহম সমান্তরালে কত?",
            "options": ["২ Ω", "৯ Ω", "৩ Ω", "১ Ω"],
            "correct": 0,
            "marks": 1,
        },
    )
    assert q_res.status_code == 201

    ex = client.post(
        "/teacher/exams",
        headers=_h(t_tok),
        json={
            "title": "Parallel Resistance Check",
            "exam_type": "mixed",
            "subject": "physics",
            "topic": "সমান্তরাল সমবায়",
            "duration_minutes": 20,
            "release_after": "submit",
            "student_ids": [stu_id],
            "questions": [
                {"kind": "mcq", "subject": "physics", "topic": "সমান্তরাল সমবায়", "text": "Q1", "options": ["A", "B"], "correct": 0, "marks": 1, "distractors": {"1": "concept"}},
                {"kind": "mcq", "subject": "physics", "topic": "সমান্তরাল সমবায়", "text": "Q2", "options": ["A", "B"], "correct": 0, "marks": 1, "distractors": {"1": "concept"}},
                {"kind": "mcq", "subject": "physics", "topic": "সমান্তরাল সমবায়", "text": "Q3", "options": ["A", "B"], "correct": 0, "marks": 1, "distractors": {"1": "concept"}},
                {"kind": "cq", "subject": "physics", "topic": "সমান্তরাল সমবায়", "text": "CQ Stem", "marks": 3, "parts": [{"label": "ক", "text": "সংজ্ঞা দাও", "marks": 1}, {"label": "খ", "text": "ব্যাখ্যা করো", "marks": 2}]},
            ],
        },
    ).json()
    exam_id = ex["id"]

    # Student sees exam & notification, starts, autosaves wrong MCQs + CQ text, submits
    st_exams = client.get("/student/teacher-exams", headers=_h(s_tok)).json()["exams"]
    assert any(e["id"] == exam_id and e["source"] == "independent_teacher" for e in st_exams)

    sit = client.post(f"/student/teacher-exams/{exam_id}/start", headers=_h(s_tok)).json()
    sid = sit["sitting_id"]
    assert "correct" not in str(sit["questions"])  # answer keys never leaked

    client.put(
        f"/student/teacher-sittings/{sid}/answers",
        headers=_h(s_tok),
        json={"answers": {"0": 1, "1": 1, "2": 1}, "cq_texts": {"3:ক": "তুল্যরোধ হলো..."}},
    )
    sub = client.post(f"/student/teacher-sittings/{sid}/submit", headers=_h(s_tok)).json()
    assert sub["status"] == "awaiting_evaluation"  # CQ not marked as incorrect!

    # Teacher grades CQ subpart
    mark = client.post(f"/teacher/sittings/{sid}/mark-cq", headers=_h(t_tok), json={"question_index": 3, "part": "ক", "marks": 1, "feedback": "সঠিক"})
    assert mark.status_code == 200
    assert mark.json()["status"] == "evaluated"

    # Proactive weakness detection automatically flags the student (0/3 on MCQs)
    att = client.get("/teacher/attention", headers=_h(t_tok)).json()["items"]
    assert any(a["student_id"] == stu_id and a["status"] == "intervention" for a in att)

    # Student sends personal note -> Teacher receives in inbox -> Teacher adds private note (hidden from student) & public reply
    req = client.post("/student/teacher-help", headers=_h(s_tok), json={"teacher_id": t["teacher"]["user_id"], "subject": "physics", "topic": "সমান্তরাল সমবায়", "note": "স্যার আমি বুঝতে পারছি না"}).json()
    inbox = client.get("/teacher/inbox", headers=_h(t_tok)).json()["requests"]
    assert any(r["id"] == req["id"] and "বুঝতে পারছি না" in r["note"] for r in inbox)

    client.post(f"/teacher/inbox/{req['id']}/reply", headers=_h(t_tok), json={"body": "Internal observation", "private": True})
    client.post(f"/teacher/inbox/{req['id']}/reply", headers=_h(t_tok), json={"body": "আগামীকাল বুঝিয়ে দেব", "private": False, "status": "in_progress"})

    stu_help = client.get("/student/teacher-help", headers=_h(s_tok)).json()["requests"]
    msgs = stu_help[0]["messages"]
    assert all("Internal observation" not in m["body"] for m in msgs)
    assert any("আগামীকাল বুঝিয়ে দেব" in m["body"] for m in msgs)

    # Teacher schedules consultation -> Student confirms
    cons = client.post(
        "/teacher/consultations",
        headers=_h(t_tok),
        json={"student_ids": [stu_id], "subject": "physics", "topic": "সমান্তরাল সমবায়", "starts_at": time.time() + 3600, "private_note": "Secret note"},
    ).json()
    s_cons = client.get("/student/teacher-consultations", headers=_h(s_tok)).json()["consultations"]
    assert "private_note" not in s_cons[0]
    assert client.post(f"/student/teacher-consultations/{cons['id']}/ack", headers=_h(s_tok), json={"ack": "confirmed"}).status_code == 200

    # Teacher assigns reassessment -> Student completes -> Improvement measured
    re_a = client.post(
        "/teacher/reassessments",
        headers=_h(t_tok),
        json={
            "student_id": stu_id,
            "kind": "reassessment",
            "title": "Parallel Retry",
            "subject": "physics",
            "topic": "সমান্তরাল সমবায়",
            "questions": [{"text": "Q", "options": ["Yes", "No"], "correct": 0}],
        },
    ).json()
    sub_re = client.post(f"/student/teacher-assignments/{re_a['id']}/submit", headers=_h(s_tok), json={"answers": {"0": 0}}).json()
    assert sub_re["after_mastery"] == 100
    assert sub_re["before_mastery"] is not None

    # Homework, Routine, Attendance
    hw = client.post("/teacher/homework", headers=_h(t_tok), json={"title": "HW 1", "subject": "physics", "student_id": stu_id}).json()
    assert client.post(f"/student/teacher-homework/{hw['id']}/submit", headers=_h(s_tok), json={"content": "Done"}).status_code == 200
    assert client.post("/teacher/routine", headers=_h(t_tok), json={"title": "Class 1", "subject": "physics"}).status_code == 201
    assert client.post("/teacher/attendance", headers=_h(t_tok), json={"day": "2026-12-15", "batch_id": 0, "records": [{"student_id": stu_id, "status": "present"}]}).status_code == 200


def test_institutional_teacher_invite_and_workspace_separation(client):
    adm = client.post("/auth/register", json={"phone": "01855000001", "pin": "1234", "name": "School Admin"}).json()
    camp = client.post("/campus", headers=_h(adm["token"]), json={"name": "Test High", "kind": "school"}).json()
    sec = client.post(f"/campus/{camp['id']}/sections", headers=_h(adm["token"]), json={"klass": "Class 10", "group": "Science", "section": "A"}).json()

    t = client.post("/teacher/register", json={"name": "Dual Sir", "phone": "01855000002", "pin": "1234", "subjects": ["math"]}).json()
    t_code = t["teacher"]["teacher_code"]

    inv = client.post(
        f"/campus/{camp['id']}/invite-teacher",
        headers=_h(adm["token"]),
        json={"teacher_code": t_code, "assignments": [{"section_id": sec["id"], "subject": "math", "paper": "", "is_class_teacher": True}]},
    )
    assert inv.status_code == 201

    my_invs = client.get("/teacher/institution-invites", headers=_h(t["token"])).json()["invites"]
    assert len(my_invs) == 1
    dec = client.post(f"/teacher/institution-invites/{my_invs[0]['id']}/decide", headers=_h(t["token"]), json={"accept": True}).json()
    assert any(w["kind"] == "institution" and w["campus_id"] == camp["id"] for w in dec["workspaces"])

def test_signup_code_scope_and_reuse(client):
    admin = client.post('/auth/register', json=dict(phone='01855123450',pin='1234',name='Admin')).json()
    h = _h(admin['token'])
    campus = client.post('/campus', headers=h,json=dict(name='Sample School',kind='school')).json()['id']
    sec = client.post(f'/campus/{campus}/sections',headers=h,json=dict(klass='10',group='Science',section='A')).json()['id']
    def code():
        return client.post(f'/campus/{campus}/invite-teacher', headers=h,
            json=dict(assignments=[dict(section_id=sec,subject='math')])).json()['invite_code']
    data=dict(phone='01855123451',pin='1234',name='New Teacher',teacher_type='both',
              subjects=['math'],institution_name='Sample School',institution_code=code())
    from app.db import SessionLocal
    from app.teacher_models import InstitutionTeacherInvite
    assert client.get('/teacher/signup-options').json()['invite_days'] is None
    with SessionLocal() as db:
        invite = db.query(InstitutionTeacherInvite).filter_by(invite_code=data['institution_code']).one()
        invite.created_at -= 365 * 86400
        db.commit()
    for change in [dict(institution_code=''),dict(institution_name='Wrong'),dict(subjects=['physics'])]:
        assert client.post('/teacher/register',json={**data,**change}).status_code==422
    result=client.post('/teacher/register',json=data)
    assert result.status_code==201,result.text
    teacher=result.json()['teacher']
    assert teacher['teacher_type']=='both' and teacher['workspaces'][1]['sections'][0]['section_id']==sec
    data['phone']='01855123452'
    assert client.post('/teacher/register',json=data).status_code==422
    existing=client.post('/auth/register',json=dict(phone=data['phone'],pin='1234',name='Existing')).json()
    data.update(teacher_type='institutional',institution_code=code())
    activated=client.post('/teacher/activate',headers=_h(existing['token']),json=data)
    assert activated.status_code==201 and activated.json()['teacher']['workspaces'][1]['campus_id']==campus
