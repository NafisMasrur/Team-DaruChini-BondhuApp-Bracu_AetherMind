# Bondhu Teacher Ecosystem — Implementation Status

## Completed
- **Database Backup:** `backend/bondhu.db.bak-2026-12-15-pre-teacher` created before schema changes.
- **Schema & Entitlements:** `backend/app/teacher_models.py`, `backend/app/entitlements.py`, `User.student_code`, `SectionTeacher.paper`, `SectionTeacher.is_class_teacher`, and `upgrade_schema` migrations.
- **Backend APIs:**
  - `backend/app/routers/teacher_auth.py` — Independent teacher registration, existing-user activation, login, Bondhu IDs, cryptographic invite codes, Method A/B/C connections, private batches, student sharing controls, institutional teacher invites.
  - `backend/app/routers/teacher_work.py` — Question bank (+ Bondhu bank import), private/batch MCQ & CQ exams, autosave, auto-eval, CQ partial marking, homework, routines, attendance.
  - `backend/app/routers/teacher_support.py` — Overview, proactive silent-student detection (`teacher_weakness.py`), individual student academic profiles, topic mastery heatmap, real inbox (with private notes hidden from students), consultations, targeted practice & reassessment improvement tracking.
  - `backend/app/routers/demo.py` — Local-only `/api/demo/accounts` & `/api/demo/token` gated by `BONDHU_DEMO_CENTRE=1`.
- **Frontend Portals:**
  - Dedicated Teacher Dashboard (`teacher.html`, `teacher.css`, `teacher.js`) for `/teacher`, `/teacher-login`, `/teacher-register`.
  - Student Portal **"আমার শিক্ষকবৃন্দ / My Teachers"** (`student-teachers.js` integrated in `student.html` & `student.js`).
  - Institution Admin Teacher Invitation UI in `college.js`.
  - Local Demo Access Centre (`demo.html`, `demo.js`) at `/demo`.
  - Tab-isolated session support in `portal-common.js` (`sessionStorage` per-tab override + separate `bondhu_teacher_token`, `bondhu_institution_token`, `bondhu_token`).
- **Demo Data:** `backend/tools/seed_teacher_demo.py` (idempotent; preserves all 41 X School enrollments).

## Remaining Limitations
- Payment integration is intentionally disabled (`entitlements.py` enforces plan limits locally).
- `test_same_photo_at_other_sizes[0.75-PNG]` in `backend/tests/test_photo.py` remains sensitive to downscaling `bn_simplify.png` to `395×43` px (pre-existing OCR resolution floor).
- `portal-screens/demo-data-check.cjs` requires `playwright-core` to be installed locally before running browser Playwright scripts.
