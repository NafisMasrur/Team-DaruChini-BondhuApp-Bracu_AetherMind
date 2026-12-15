# Bondhu Teacher Ecosystem — Test Report

## 1. Backend Test Suite (`pytest`)
- **Full non-photo suite** (`cd backend; .\.venv\Scripts\python.exe -m pytest -q --ignore=tests/test_photo.py`):
  - **Result:** **613 passed, 0 failed** (58.74s)
  - Includes `tests/test_teacher_ecosystem.py` (**4 passed**, covering independent teacher registration, existing-user activation, login, role isolation, Method A/B/C invitations, code revocation, sharing prefs, private batches, MCQ+CQ exam delivery, autosave, CQ partial marking, proactive weakness detection, real teacher-student inbox with private notes hidden from students, consultation ack, reassessment before/after improvement, homework, routine, attendance, and institutional teacher invites).
- **Photo OCR suite (`tests/test_photo.py`):**
  - Previously run: 1 failure in `test_same_photo_at_other_sizes[0.75-PNG]` (`bn_simplify.png` downscaled to `395×43` px misread by Tesseract/pix2tex).

## 2. Frontend Verification Scripts (`node verify-*.cjs`)
- `verify-bank-review.cjs`: **PASS** (7 reviews, 54 local paper links, 402 CQ reviews)
- `verify-live-values.cjs`: **PASS** (8 solver kinds, live recompute, redrawn diagrams)
- `verify-papers.cjs`: **PASS** (`50` HSC chapters with videos, `103` lessons, `243` segments)
- `verify-reactions.cjs`: **PASS** (18 presets, custom equations, reactant-only prediction, redox)
- `verify-videos.cjs`: **PASS** (`133 true`)
- `portal-screens/demo-data-check.cjs`: **Not run** (`playwright-core` not installed in environment).

## 3. Local Server & Demo Seeder Verification
- `backend/tools/seed_teacher_demo.py`: Executed twice idempotently; preserved all **41** active X School enrollments and seeded **5** teachers, **3** private batches, **26** teacher-student connections, and **2** teacher exams.
- `run_local.py` (`TestClient` probe with `BONDHU_DEMO_CENTRE=1`):
  - `GET /health` -> `200 OK` (`{"ok": true, "ai_provider": "none"}`)
  - `GET /teacher` -> `200 OK`
  - `GET /demo` -> `200 OK`
  - `GET /api/demo/accounts` -> `200 OK` (`1` admin, `5` teachers, `41` students)
