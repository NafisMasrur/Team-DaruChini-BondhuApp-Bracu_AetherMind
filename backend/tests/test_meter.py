from types import SimpleNamespace

import pytest
from app import meter, llm
from app.db import SessionLocal
from app.models import User
from sqlalchemy import select
import asyncio


def test_budget_and_failure_refund(client, monkeypatch):
    r = client.post("/auth/register", json={"name":"Meter", "phone":"01931110100", "pin":"4321"})
    uid = r.json()["user"]["id"]
    monkeypatch.setenv("AI_INPUT_BDT_PER_M", "100")
    monkeypatch.setenv("AI_OUTPUT_BDT_PER_M", "200")
    async def simulate():
        with SessionLocal() as db:
            user = db.get(User, uid)
            async def send(ok):
                async for _ in meter.personal(SimpleNamespace(url=SimpleNamespace(path="/ask")), user):
                    meter.reserve()
                    meter.reserve()
                    if ok:
                        meter.record({"usageMetadata":{"totalTokenCount":150,"promptTokenCount":100}}, False)
            await send(False)
            for _ in range(3):
                await send(True)
            assert meter.summary(db, user)["remaining"] == 0
            row = db.scalar(select(meter.AIUse).where(meter.AIUse.user_id == uid))
            assert row.cost_bdt == pytest.approx(.02)
            with pytest.raises(llm.LLMUnavailable):
                await send(True)
            user.plan = "premium"
            assert meter.summary(db, user)["remaining"] == 100
    asyncio.run(simulate())


def test_operator_metrics_are_private(client, monkeypatch):
    key = "test" * 10
    monkeypatch.setenv("BONDHU_OPERATOR_KEY", key)
    assert client.get("/operations/summary").status_code == 403
    response = client.get("/operations/summary", headers={"X-Operator-Key": key})
    assert response.status_code == 200
    assert set(response.json()) == {"campuses", "seats", "students", "teachers", "usage"}


def test_gemini_request_meter(client, monkeypatch):
    from app.routers import ask
    response = client.post("/auth/register", json={"name":"AI User", "phone":"01931110101", "pin":"4321"})
    headers = {"Authorization": "Bearer " + response.json()["token"]}
    monkeypatch.setattr(llm.httpx, "post", lambda *a, **kw: SimpleNamespace(
        raise_for_status=lambda: None, json=lambda: {"usageMetadata":{"totalTokenCount":5,"promptTokenCount":3}}))
    def answer(*args):
        try:
            llm._post("https://mock.invalid", {})
            llm._post("https://mock.invalid", {})
            return {"remote": True}
        except llm.LLMUnavailable:
            return {"remote": False}
    monkeypatch.setattr(ask, "answer_question", answer)
    for i in range(4):
        result = client.post("/ask", headers=headers, json={"text":"What is motion?"})
        assert result.json()["remote"] == (i < 3)
    assert client.get("/campus/help-credits", headers=headers).json()["ai"]["remaining"] == 0
