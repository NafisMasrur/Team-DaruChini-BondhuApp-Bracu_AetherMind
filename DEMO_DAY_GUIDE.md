# Bondhu Demo Day Guide

## Starting the Application Locally
```powershell
powershell -ExecutionPolicy Bypass -File .\start-bondhu.ps1
```
Or directly:
```powershell
cd backend
.\.venv\Scripts\python.exe run_local.py
```
Open:
- Demo Access Centre: `http://127.0.0.1:8000/demo`
- Teacher Dashboard: `http://127.0.0.1:8000/teacher`
- Student Portal: `http://127.0.0.1:8000/student`
- Institution Portal: `http://127.0.0.1:8000/college`

## Safely Refreshing Demo Scenarios
- Database backup before teacher expansion: `backend/bondhu.db.bak-2026-12-15-pre-teacher`
- Re-run the idempotent seeder (never deletes X School students or duplicates rows):
```powershell
cd backend
.\.venv\Scripts\python.exe tools\seed_teacher_demo.py
```

## 5-Minute Live Demonstration Walkthrough
1. **Open `/demo`**: Show the Institution Admin, Independent Teachers, Dual-Role Teacher, and 40+ X School demo students.
2. **Open `আহমেদ স্যার (পদার্থ)` in a Teacher Tab**: Show the Overview counts, Private Batch `SSC Physics 2027`, and **মনোযোগ প্রয়োজন (Students Needing Attention)** flagging the silent struggling student at 25% in Parallel Resistance.
3. **Switch to `Demo Student` (`01700000003`) in a Student Tab**: Open **আমার শিক্ষকবৃন্দ**, take the active exam `লাইভ ডেমো: ওহমের সূত্র ও রোধ`, intentionally pick a wrong answer, submit, and send a personal note via **শিক্ষকের সাহায্য চাই**.
4. **Return to Teacher Tab**: Refresh **শিক্ষার্থীর বার্তা (Inbox)** to show the real message arrived, reply to the student, and schedule a consultation.
5. **Show Workspace Separation**: Switch the Dual-Role Teacher (`01700000002`) between `আমার প্রাইভেট শিক্ষার্থী` and `X School` in the top workspace switcher.

## 10-Minute Judging Presentation Walkthrough
- **0:00–2:00 Problem & Ecosystem Vision:** Why private tutors, students, and schools need one connected system ("বন্ধু বোঝে তোমাকে").
- **2:00–4:00 Independent Teacher Onboarding & Secret Codes:** Live registration/Teacher ID (`BND-TCH-...`), batch creation, and bidirectional student connection (`BND-STU-...` & secret `BAT-` codes) with student sharing privacy toggles.
- **4:00–6:30 Automatic Evaluation & Silent Struggle Detection:** MCQ + CQ partial marking, Topic Mastery Heatmap (Green/Yellow/Red/Grey with evidence), and proactive detection of students who never ask for help.
- **6:30–8:30 Real Communication, Consultation & Reassessment:** Student personal note → Teacher inbox (with private teacher-only notes hidden from students) → Consultation → Reassessment showing measured Before/After improvement (30% → 80%).
- **8:30–10:00 Multi-Workspace & Institution Privacy:** Teacher working across private tuition + X School + ABC Coaching without data leakage, plus X School Admin overview.
