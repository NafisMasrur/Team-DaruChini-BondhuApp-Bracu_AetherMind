# Bondhu Teacher Management & Academic Intervention System

## Architecture Overview

Bondhu operates as one connected educational ecosystem linking **Students**, **Independent Teachers**, **Institutional Teachers**, and **Institution Administrators** under a single `users` identity table with context-based authorization.

### 1. Core Identity & Workspaces
- Each account has one unique, editable `@username` in `account_handles`. Student and teacher portals use the same handle. Account IDs keep existing connections intact across edits. Older permanent IDs remain available for compatibility.
- A teacher profile records subjects, qualifications, experience, levels, medium, bio, verification status and plan.
- **Workspace Switcher:** Teachers switch between `আমার প্রাইভেট শিক্ষার্থী / My Private Students` and any authorized institutional workspace (`CampusStaff` + `SectionTeacher`). Private tuition data never leaks into institutions, and institutional data never leaks into private tuition.

### 2. Secure Bidirectional Connections (`teacher_auth.py`)
- In **আমার শিক্ষকবৃন্দ** or the teacher's **আমার শিক্ষার্থী** page, copy or edit the account ID. Use 3–24 characters with at least one Bangla or English letter. Digits, underscores and dots are allowed. Leading, trailing and consecutive dots are invalid.
- Enter the complete ID to preview the recipient. Only a teacher can look up a student. The app checks the recipient again when sending the request.
- A teacher can invite a student to a subject or batch. A student can request a teacher with guardian consent. The recipient can approve or decline. A teacher can select a batch at approval or add a connected student later.
- Private tuition no longer issues or accepts teacher and batch codes. School section enrollment and institutional signup codes are separate.
- **Privacy & Sharing Controls:** Students control `subject_perf`, `personal_mock`, `personal_practice`, and `institutional_results` per teacher connection; sensitive actions are recorded in `audit_logs`.

### 3. Coursework & Evaluation (`teacher_work.py`)
- **Question Bank (`teacher_questions`):** MCQ, CQ (`ক/খ/গ/ঘ` with rubrics), Numeric, Short, plus import from Bondhu's curated `topic_bank`. Versioned on edit.
- **Examinations (`teacher_exams`, `teacher_sittings`, `teacher_cq_answers`):** Assigned to individual students or private batches; autosaves answers, auto-grades MCQs, and supports partial CQ marking by teachers without marking ungraded CQs wrong.
- **Homework, Routines & Attendance:** `teacher_homework`, `teacher_homework_submissions`, `teacher_routines`, `teacher_attendance`.

### 4. Proactive Weakness Detection & Intervention (`teacher_weakness.py`, `teacher_support.py`)
- **Silent Student Detection (`/teacher/attention`):** Reuses `weakness.py` (`MIN_EVIDENCE=3`, Strong ≥75%, Practice 50–74%, Intervention <50%) across actual stored exam + assignment data to flag struggling students even when they never ask for help.
- **Real Teacher Inbox (`teacher_help_requests`, `teacher_help_messages`):** Bidirectional messaging with `private=True` teacher-only observations that are stripped from student endpoints.
- **Consultations & Reassessment (`teacher_consultations`, `teacher_assignments`):** Schedule individual/group/online/physical consultations, assign targeted practice or reassessments, and measure `before_mastery` vs `after_mastery`.

### 5. Local Portal URLs
- `/` — Main Bondhu learning app
- `/student` — Student portal (with **আমার শিক্ষকবৃন্দ / My Teachers**)
- `/teacher`, `/teacher-login`, `/teacher-register` — Dedicated Teacher Dashboard & auth
- `/college`, `/organization-login` — Institution Administrator & Staff portal
- `/demo` — Local-only Demo Access Centre (`BONDHU_DEMO_CENTRE=1`)
