import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
DB = Path(os.environ.get("BONDHU_TEST_DB") or ROOT / "test.db")  # another file lets two test runs go side by side
if DB.exists():
    DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{DB}"
os.environ["LLM_PROVIDER"] = "none"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.seed import load  # noqa: E402


@pytest.fixture(scope="session")
def client():
    load()
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def token(client):
    r = client.post("/auth/register", json={"phone": "01712345678", "pin": "1234", "name": "Arad",
                                            "exam_date": "2027-02-15"})
    assert r.status_code == 201, r.text
    return r.json()["token"]


@pytest.fixture
def auth(token):
    return {"Authorization": f"Bearer {token}"}
