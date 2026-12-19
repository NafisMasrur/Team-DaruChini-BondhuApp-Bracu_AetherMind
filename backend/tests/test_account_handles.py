"""The public @identity only finds an account. A connection still needs both parties."""
import pytest


@pytest.fixture(scope="module")
def people(client):
    def register(path, phone, name):
        r = client.post(path, json={"name": name, "phone": phone, "pin": "1234", "subjects": ["math"]})
        assert r.status_code == 201, r.text
        return {"Authorization": "Bearer " + r.json()["token"]}
    return (register("/teacher/register", "01832109201", "Rahman Sir"),
            register("/auth/register", "01832109202", "তাসনিম"),
            register("/auth/register", "01832109203", "সামিয়া"))


def test_shared_id_edit_unique_and_private(client, people):
    teacher, student, other = people
    uid = client.get("/me", headers=student).json()["handle"]
    assert uid.startswith("@তাসনিম.") and "018321" not in uid
    assert client.get("/student/teachers", headers=student).json()["student_handle"] == uid
    assert client.patch("/me/handle", headers=student, json={"handle": " @Tasnim.10 "}).json() == {"handle": "@tasnim.10"}
    assert client.patch("/me/handle", headers=other, json={"handle": "tasNim.10"}).status_code == 409
    assert client.get("/campus/mine", headers=student).json()["user"]["handle"] == "@tasnim.10"
    for value in ("a", "@@tasnim", "a..b", "a.", "12345", "a b", "a<script>", "a" * 25, "x%y"):
        assert client.patch("/me/handle", headers=student, json={"handle": value}).status_code == 422
    lookup = {"handle": "TASNIM.10", "role": "student"}
    assert client.post("/connections/lookup", headers=other, json=lookup).status_code == 403
    assert client.post("/connections/lookup", headers=teacher, json={**lookup, "handle": "tasnim"}).status_code == 404
    got = client.post("/connections/lookup", headers=teacher, json=lookup).json()
    assert set(got) == {"user_id", "handle", "name"}
    assert got["name"] == "তাসনিম"
    assert client.post("/connections/lookup", headers=teacher, json={**lookup, "handle": uid}).status_code == 404


def test_approval_identity_and_reassignment(client, people):
    teacher, student, other = people
    h = client.patch("/me/handle", headers=teacher, json={"handle": "রহমান.স্যার"}).json()["handle"]
    assert client.get("/teacher/me", headers=teacher).json()["teacher_handle"] == h
    body = {"teacher_handle": h, "guardian_consent": True}
    assert client.post("/student/teachers/request", headers=teacher, json=body).status_code == 400
    assert client.post("/student/teachers/request", headers=student, json={**body, "guardian_consent": False}).status_code == 422
    result = client.post("/student/teachers/request", headers=student, json=body).json()
    assert result["status"] == "pending_teacher"
    assert client.post("/student/teachers/request", headers=student, json=body).status_code == 409
    cid = result["connection_id"]
    approve = f"/teacher/connections/{cid}/decide"
    assert client.post(approve, headers=other, json={"accept": True}).status_code == 403
    assert client.post(approve, headers=teacher, json={"accept": True, "batch_id": 9876543}).status_code == 404
    assert client.post(approve, headers=teacher, json={"accept": True}).json()["status"] == "active"
    client.patch("/me/handle", headers=student, json={"handle": "student.101"})
    lookup = {"role": "student", "handle": "@student.101"}
    preview = client.post("/connections/lookup", headers=teacher, json=lookup).json()
    rows = client.get("/teacher/connections", headers=teacher).json()["connections"]
    assert rows[0]["student_handle"] == preview["handle"] and rows[0]["status"] == "active"
    client.delete(f"/student/teachers/connections/{cid}", headers=student)
    client.patch("/me/handle", headers=student, json={"handle": "student.102"})
    client.patch("/me/handle", headers=other, json={"handle": "student.101"})
    invite = {"student_handle": preview["handle"], "subjects": ["math"], "expected_user_id": preview["user_id"]}
    assert client.post("/teacher/invite-student", headers=teacher, json=invite).status_code == 409
    assert not client.get("/student/teachers", headers=other).json()["connections"]
    invite["student_handle"] = "student.102"
    assert client.post("/teacher/invite-student", headers=teacher, json=invite).json()["status"] == "pending_student"
    accept = f"/student/teachers/connections/{cid}/decide"
    assert client.post(accept, headers=other, json={"accept": True}).status_code == 404
    assert client.post(accept, headers=student, json={"accept": True, "guardian_consent": True}).json()["status"] == "active"
    assert client.get("/student/teachers", headers=student).json()["connections"][0]["teacher_handle"] == h


def test_custom_handle_on_signup_activation_and_live_check(client):
    # Live check before signup (unauthenticated)
    c0 = client.get("/handles/check", params={"handle": "@physics.kabir"}).json()
    assert c0 == {"valid": True, "available": True, "own": False, "handle": "@physics.kabir", "reason": "available"}

    # Teacher sets custom unique ID during registration
    r = client.post("/teacher/register", json={
        "name": "Kabir Sir", "phone": "01832109301", "pin": "1234",
        "handle": "@Physics.Kabir", "subjects": ["physics"],
    })
    assert r.status_code == 201, r.text
    assert r.json()["teacher"]["teacher_handle"] == "@physics.kabir"
    t_hdr = {"Authorization": "Bearer " + r.json()["token"]}

    # Live check sees it taken for strangers, but 'own' for the teacher themselves
    assert client.get("/handles/check", params={"handle": "physics.kabir"}).json()["available"] is False
    own = client.get("/handles/check", params={"handle": "physics.kabir"}, headers=t_hdr).json()
    assert own["available"] is True and own["own"] is True

    # Duplicate handle on teacher signup fails cleanly (409) and does NOT create a stray phone account
    dup = client.post("/teacher/register", json={
        "name": "Other Teacher", "phone": "01832109302", "pin": "1234",
        "handle": "physics.kabir", "subjects": ["math"],
    })
    assert dup.status_code == 409
    assert client.post("/auth/login", json={"phone": "01832109302", "pin": "1234"}).status_code == 401

    # Main user sets custom unique ID on /auth/register and can later customize it via PATCH /me/handle
    u = client.post("/auth/register", json={
        "name": "Nafis", "phone": "01832109303", "pin": "1234", "handle": "@Nafis.HSC",
    })
    assert u.status_code == 201, u.text
    assert u.json()["user"]["handle"] == "@nafis.hsc"
    u_hdr = {"Authorization": "Bearer " + u.json()["token"]}
    assert client.patch("/me/handle", headers=u_hdr, json={"handle": "@nafis.bd"}).json() == {"handle": "@nafis.bd"}
    assert client.get("/me", headers=u_hdr).json()["handle"] == "@nafis.bd"

    # Existing user activates teacher profile and customizes teacher ID in one step
    act = client.post("/teacher/activate", headers=u_hdr, json={
        "handle": "@nafis.sir", "subjects": ["physics"],
    })
    assert act.status_code == 201, act.text
    assert act.json()["teacher"]["teacher_handle"] == "@nafis.sir"

    # Invalid handle format rejected cleanly by live check
    bad = client.get("/handles/check", params={"handle": "a..b"}).json()
    assert bad["valid"] is False and bad["available"] is False
