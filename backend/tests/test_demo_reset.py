"""Tests for the 1-click local Demo Reset API (/api/demo/status, /api/demo/reset) and textbook preservation."""
import shutil
import sqlite3
from pathlib import Path

from tools import demo_lean


def test_demo_reset_requires_demo_mode(client, monkeypatch):
    monkeypatch.delenv("BONDHU_DEMO_CENTRE", raising=False)
    assert client.get("/api/demo/status").status_code == 404
    assert client.post("/api/demo/reset").status_code == 404


def test_demo_status_enabled_in_demo_mode(client, monkeypatch):
    monkeypatch.setenv("BONDHU_DEMO_CENTRE", "1")
    r = client.get("/api/demo/status")
    assert r.status_code == 200
    assert r.json()["demo"] is True


def test_reset_lean_wipes_demo_edits_and_preserves_textbooks(tmp_path):
    """Simulate teacher creating an exam + Tasnim taking it on a temp copy, then reset_lean must wipe them
    while preserving every single SSC + HSC textbook chunk."""
    real_db = demo_lean.DEFAULT_DB
    real_snap = demo_lean.snapshot_path(real_db)
    if not (real_db.exists() and real_snap.exists()):
        return

    db_copy = tmp_path / "bondhu.db"
    snap_copy = tmp_path / "bondhu.db.bak-demo-full"
    shutil.copyfile(real_db, db_copy)
    shutil.copyfile(real_snap, snap_copy)

    c = sqlite3.connect(db_copy)
    chunks_before = c.execute("select count(*) from nctb_chunks").fetchone()[0]
    # Simulate teacher creating an extra exam (cloned from existing schema) and Tasnim submitting a sitting
    exam_cols = [r[1] for r in c.execute("pragma table_info(campus_exams)") if r[1] != "id"]
    sel_cols = ["'Temp Demo Exam'" if col == "title" else col for col in exam_cols]
    c.execute(f"insert into campus_exams ({','.join(exam_cols)}) select {','.join(sel_cols)} from campus_exams limit 1")
    extra_exam_id = c.execute("select last_insert_rowid()").fetchone()[0]
    tasnim_id = c.execute("select id from users where phone=?", (demo_lean.TASNIM_PHONE,)).fetchone()[0]
    c.execute(
        "insert into campus_sittings (exam_id, user_id, deadline, submitted_at, answers, result) values (?,?,0,1,'{}','[]')",
        (extra_exam_id, tasnim_id),
    )
    c.commit()
    c.close()

    meta = demo_lean.reset_lean(db_copy)
    assert meta["tasnim_sittings"] == 0
    assert meta["open_exams"] == 1
    assert meta["textbook_chunks"] == chunks_before

    c = sqlite3.connect(db_copy)
    try:
        assert c.execute("select count(*) from campus_exams where title='Temp Demo Exam'").fetchone()[0] == 0
        assert c.execute(
            "select count(*) from campus_sittings s join campus_exams e on e.id=s.exam_id where s.user_id=? and e.campus_id=1",
            (tasnim_id,),
        ).fetchone()[0] == 0
        assert c.execute("select count(*) from nctb_chunks").fetchone()[0] == chunks_before
    finally:
        c.close()
