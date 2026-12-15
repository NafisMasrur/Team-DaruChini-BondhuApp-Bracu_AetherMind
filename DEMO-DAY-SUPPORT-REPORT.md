# Bondhu teacher-support platform: final report (local only, 15 Dec 2026)

Nothing was pushed or deployed and no paid or external AI is used. Everything runs from `D:\Bondhu Final` against `backend\bondhu.db`.

## 1. What existed before
- **X School** (campus 1) had an admin, a teacher, three sections (10 Science A, 10 Science B, 9 Science A) and the 40 fictional demo students (01999000001–040).
- There were 18 demo MCQ exams, 173 sittings, attendance and the old topic "follow-up" consultations.
- Exams were MCQ only, with a topic and question type. There was no CQ, no per-subpart marks, no help requests, no inbox, no heatmap and no notifications.
- Personal mock exams lived only in the browser's localStorage.

## 2. What was implemented
- **A. Photo misread report:** "ভুল বুঝেছে? জানাও" saves the misread text and the student's fix. Students can see their own reports, and the team review list is at `/misreads`.
- **B. CQ marks-wise self-check:**
  - CQ questions have ক/খ/গ/ঘ parts, each with a rubric.
  - After results are released, students tick the steps they wrote and see their own marks step by step.
  - The self-check never changes the teacher's marks, and there is no AI marking.
- **Exams and marking:**
  - Exams support CQ.
  - Teachers mark each subpart and can leave feedback (new "সৃজনশীল মূল্যায়ন" page).
  - Questions carry metadata: level, paper, chapter, subtopic, difficulty, concept, marks, book reference, and distractor tags.
- **Weakness detection** (`app/weakness.py`):
  - Covers MCQ and CQ subparts.
  - A topic needs at least 3 answers before it gets a verdict. With fewer, it shows "তথ্য কম" (not enough data).
  - Every verdict shows its answer counts and a confidence level.
  - A concept, calculation, unit or reading mistake is named only when the student picked a distractor written to catch that mistake, and only when it happened twice.
- **Student result dashboard:**
  - Totals plus subject, chapter and topic tables.
  - For each question: the student's answer, the correct answer, the steps, the book reference, and the existing video matching (no invented timestamps).
  - A simulation link, similar practice questions and recommended topics.
  - A "শিক্ষকের সাহায্য চাই" button on the whole exam, on each question and on each CQ part.
- **Help requests:**
  - A request can cover the whole exam, a subject, a chapter, a topic, a question or a CQ part.
  - It has 8 reasons, 4 ways to help, and a Bangla or English note.
  - Students can also ask from their exam history.
  - Each request goes to the teacher of that section and subject. If there is none, it goes to the admin, who can reassign it.
- **Teacher Inbox:**
  - Uses the 7 statuses.
  - Shows the question context, the student's answer, the evidence and trend, and the conversation with timestamps.
  - Teachers can add private notes and links to materials.
- **Dashboards and profile:**
  - Institution dashboard with KPIs, filters, the student × topic heatmap (green / yellow / red / grey with text labels; clicking a cell shows the evidence), difficult topics, the most-missed questions, and subject and section comparison.
  - Student profile with timeline, attendance, strengths and weaknesses, repeated mistakes, requests, feedback, consultations and assignments.
- **Consultations and reassessment:**
  - Consultations can be individual or group, online or in person.
  - Teachers can reschedule, complete or cancel a session and record attendance.
  - Practice and reassessment are generated from the topic question bank, and each shows its before and after scores.
- **Other:**
  - Notification bell with unread counts in both portals.
  - Students can choose to share a personal mock result with their institution.

## 3. Files changed
- **Backend:**
  - `app/academic_models.py`, `app/weakness.py`, `app/topic_bank.py`, `app/routers/academic.py`, `app/routers/misread.py` (new)
  - `app/routers/campus.py`, `app/campus_models.py`, `app/main.py`, `run_local.py`
  - `tools/seed_support_demo.py` (new)
  - `tests/test_academic.py` and `tests/test_misread.py` (new); `tests/conftest.py`
- **Frontend:**
  - `support.js`, `support.css`, `student-support.js`, `college-support.js`, `misreads.html`, `misreads.js` (new)
  - `student.js`, `student.html`, `college.js`, `college.html`, `app.js`
- **Commits on main (not pushed):** 5dcd1b2, f1e0cde, 23761a7, f383fbb

## 4. Database changes
- **Backups:**
  - `backend/bondhu.db.bak-2026-12-15-pre-misread`
  - `backend/bondhu.db.bak-2026-12-15-pre-support`
- **New tables:**
  - `photo_misreads`
  - `campus_cq_answers`
  - `campus_help_requests` and `help_messages`
  - `campus_consultations` and `consultation_students`
  - `campus_assignments`
  - `notifications`
  - `campus_shared_practice`
- **New column:** `campus_exams.release_after` (added automatically at startup).
- **What the seed did:** it added demo rows only. Nothing was deleted. There are still exactly 40 demo students (plus Demo Student), and no duplicate students or institutions were created.

## 5. Test results
- **Automated tests:** the full suite passes (663 tests). `test_academic.py` covers the whole flow:
  - CQ marking, the self-check, and the weakness verdict versus "তথ্য কম"
  - routing, including admin fallback
  - privacy: 404 or 403 for another teacher, a classmate and another institution, and private notes hidden from students
  - consultations, reassessment and measured improvement
  - opt-in sharing
  - persistence after a restart
- **Browser test** (on a copy of the database, desktop and phone width), with separate teacher and student sessions:
  - Tasnim's result dashboard and self-check
  - a CQ-part request routed to Demo Teacher, who replied, scheduled a consultation and saw the status change
  - the heatmap cell evidence and the student profile
  - CQ marking and the consultations page
  - Demo Student sitting the live exam with CQ answers on a phone, submitting and getting an instant result
- **Console:** no errors.

## 6. Local URLs
- Start the server: `cd backend` then `.venv\Scripts\python.exe run_local.py`
- Student portal: http://127.0.0.1:8000/student
- Institution portal: http://127.0.0.1:8000/college
- Misread review: http://127.0.0.1:8000/misreads

## 7. Fictional demo credentials (1-tap buttons appear on localhost)
| Who | Phone | PIN |
|---|---|---|
| Admin (X School) | 01700000001 | 1111 |
| Demo Teacher (10A maths + physics, 10B physics) | 01700000002 | 2222 |
| নাসরিন সুলতানা, chemistry 10A/10B | 01700000005 | 5555 |
| মাহবুব আলম, maths 10B/9A, physics 9A | 01700000006 | 6666 |
| তাসনিম আক্তার (student, 10A) | 01999000001 | 2468 |
| Demo Student (live exam not yet taken) | 01700000003 | 3333 |
| The other 39 demo students | 01999000002–040 | 2468 |

## 8. Demo Day walkthrough (about 8 minutes)
1. **/college as Demo Admin → দুর্বলতা বিশ্লেষণ.** Show the KPIs and the heatmap. Click তাসনিম × রোধের সমবায় to show the evidence: 0% → 70% → 100% across three exams, with the "ধারণাগত ভুল ×5" tag.
2. **Open her profile.** Show strong maths and weak electricity. The consultation card reads "আগে ০% → পরে ৮০%", and the reassessment 4/4.
3. **Switch to Demo Teacher → সাহায্যের অনুরোধ.**
   - Open a new request (for example, the "MCQ পারি কিন্তু সৃজনশীলের ঘ অংশ…" one) and reply with an explanation.
   - Click "পরামর্শ সেশন নির্ধারণ". The status changes on its own.
4. **Open সৃজনশীল মূল্যায়ন.** Mark a ক/খ/গ/ঘ part against the rubric.
5. **/student as Demo Student (live exam button).**
   - Take "চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ", writing MCQ and CQ answers, then submit.
   - Open "ফলাফল ও বিশ্লেষণ". Tick the rubric steps to show the self-check.
   - Press "এই প্রশ্নে শিক্ষকের সাহায্য চাই".
6. **Back as Demo Teacher.** The bell shows the new request. Open it and reply.
7. **Student bell.** The student's bell shows the reply, under আমার প্রতিষ্ঠান → শিক্ষকের সহায়তা.
8. **Admin view.** Requests from 9A chemistry go to the admin because no teacher is assigned, and the admin can reassign them.

## 9. Remaining limitations
- **Exam builder:** the builder in /college creates MCQ only, with the new chapter, subtopic and difficulty fields. CQ exams come from the seed or the API. A CQ builder with a rubric editor is the next step.
- **Notifications:** they are in-app only (no SMS or email). The bell refreshes every 60 seconds.
- **"Needs help" KPI:** it counts any student with at least one red topic, so with 17 topics most students qualify. A stricter threshold may read better.
- **Question bank:** reassessment and practice questions come from a small hand-written bank (about 40 MCQs on the demo topics). Other topics fall back to the institution's own exam questions.
- **Videos:** a question without its own YouTube ID uses the existing chapter matching, so some questions show general chapter videos.
- **Sharing:** a personal mock can be shared, but teachers see shared results only on the student profile.
