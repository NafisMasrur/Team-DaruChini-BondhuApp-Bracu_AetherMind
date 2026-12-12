# Bondhu review fix list: status

Work folder: `D:\Bondhu Final` (nothing committed, pushed or deployed).
Backup before changes: `D:\New folder (8)\bondhu-final-backup-review-20261212`.
Original folder `D:\New folder (8)\bondhu` not touched (files last changed 6 Dec).
Backend tests: **477 passed**.
Checked in the browser at desktop width and at 375 px phone width, in Bangla and English. No console errors from the app.

Status key: **Done**, **Partly**, **Needs your decision**.

## P0

| # | Item | Status | Notes |
|---|------|--------|-------|
| 1 | Clean first impression | Done | Opens on Welcome. Seeded 'Hi', 'x*x' and the garbled OCR line are gone. Closing or skipping the intro goes to Welcome (or Home once the quick check is done), scrolled to the top. Every screen change scrolls to the top. |
| 2 | Quick-check results screen | Done | New 'বন্ধু যা খুঁজে পেল' screen: weakest chapter first, explains what each 'জানি না' told Bondhu, CTA 'আমার ডেইলি প্ল্যান দেখি →'. |
| 3 | Daily Plan as Home hero | Done | 'আজকের ডেইলি প্ল্যান' / 'Today's Daily Plan' is the first block on Home. Uses the 3 weakest chapters, 15/12/8/5 min by mastery (+3 min each when the exam is 7 days away or less), so the total changes. Each item says why it was picked. Start opens practice on that chapter; finished items get ticked. |
| 4 | Evening check-in | Done | New 'সন্ধ্যার চেক-ইন' screen: plan completion, mistakes to retry with fresh numbers, streak, a short summary, and what parents will and won't see. Reached from Home, the sidebar, and key 7. |
| 5 | Subject coherence | Done | Two tracks. Science: Trigonometry, Current Electricity (Ohm), Force, Algebra. Business Studies: Accounting Equation, Trigonometry, ICT Number Systems, Algebra. The quick check, projects, CQs, chips, mock test and samples all follow the student's group. The CQ in a Trigonometry project is always a trig CQ. |
| 6 | Practice integrity | Done | Practice MCQs have 'জানি না' (gives a hint, saves the mistake). Clear ✓ correct / ✗ wrong messages, with a 'show the answer' button. Check-answer buttons no longer show the answer ('একটা ভুল নমুনা পাঠাও' / 'একটা সঠিক নমুনা পাঠাও'). The highlighted tab now matches what is on screen. |

## P1

| Item | Status | Notes |
|------|--------|-------|
| Bangla for mock modal, Coaching, Pricing | Done | Mock modal, the Family card, the whole Coaching panel (tables, chart, doubt box) and all pricing cards switch with the language. Bangla digits are used there. Product names (Bondhu Private, Bondhu Family) stay as they are. |
| Replace 'BKT PRIORITY QUEUE' | Done | Now reads 'আগে যেগুলোতে মন দিলে লাভ বেশি'. BKT is gone from student-facing copy. |
| Reconcile numbers | Done | One source for chapter mastery, so Trigonometry shows the same % everywhere, including the coaching table. Bangla digits in Bangla mode (plan, check-in, practice, mock, CQ stems, Family chart). Predicted GPA has a one-line explanation and is labelled an estimate. The countdown comes from an exam-date field (Welcome and Home), labelled 'ডেমো তারিখ' until the student sets one. |
| Vary the Family weekly chart | Done | Different, uneven week per student; the total is calculated (no fixed '175 min'); title now says what it shows. |
| Mock: countdown, one question at a time | Done | The timer counts down from 3:00 (it was stuck before) and turns red under 30 s. One question per screen with dots and Prev/Next. Mistakes go to the mistakes list. |
| Contrast, chip overflow, sidebar, '/yr' wrap, Phone App scroll | Done | Darker small captions. Chips wrap. The sidebar scrolls, with names on up to 2 lines. Prices don't wrap. Switching to Phone App scrolls to the top. No element overflows at 375 px. |
| Onboarding: grade, exam date, Arts | Done (my recommendation) | Class 9/10/11/12 and an exam date added. Humanities is shown as 'শীঘ্রই আসছে' and the pitch is scoped to Science + Business Studies. Say if you want Humanities content instead. |
| Banglish | Done (my recommendation) | No toggle. The claim now says Bondhu understands questions typed in Banglish. Say if you want a toggle instead. |

## P2

| Item | Status | Notes |
|------|--------|-------|
| Bigger tap targets | Done | At least 44 px on phone width. |
| One icon set | Partly | Sidebar uses one SVG icon set. Some emoji remain in chat and cards. |
| Distinct intro illustrations | Not done | Needs new artwork. |
| Mistakes in main nav | Done | 'ভুল থেকে শিখি' in the sidebar and the phone bottom nav, with a count. Retry gives a fresh-number question; a correct answer moves it to 'ঠিক হয়ে গেছে'. |
| Tappable NCTB citation chips | Partly | Chips in practice and mock results open the source. Chips inside live engine answers were not changed. |
| One-tap demo reset | Done | '↺ Reset Demo' in the top bar returns to a clean Welcome. |

## Still to test before Demo Day

- Voice/Live, photo OCR and the NCTB buttons against the live engine (the local engine token returned 401 once on an early load).
- A real phone, not just a 375 px browser.
