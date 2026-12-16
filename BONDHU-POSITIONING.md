## বর্তমান প্রতিষ্ঠানকেন্দ্রিক পরিকল্পনা

স্কুল ও কলেজের সঙ্গে পার্টনারশিপ, শিক্ষকের মাধ্যমে নিয়মিত ব্যবহার, এরপর শিক্ষার্থীর ঐচ্ছিক ব্যক্তিগত AI। পাইলট এক মাসের বেশি নয়। নিচের পুরোনো নোটের সঙ্গে অমিল হলে [বর্তমান নির্দেশিকা](SCHOOL-FIRST.md) দেখুন। [স্কুলকে দেখানোর এক পাতার পরিচিতি](school.html)।

---

# Bondhu: assessment থেকে বোঝাপড়া, তারপর উন্নতির প্রমাণ

১২ ডিসেম্বর ২০২৬ — product positioning ও implementation audit

## Pitch-এ বলার মূল কথা

**বন্ধু প্রতিটি শিক্ষার্থীর পরীক্ষার ভুলকে নির্দিষ্ট শেখার পথে বদলে দেয়—কোন topic ও question type-এ সাহায্য দরকার তা শিক্ষককে জানায়, আর শিক্ষার্থীকে concept, উপযুক্ত ভিডিও ও simulation দিয়ে বুঝতে সাহায্য করে। পরবর্তী লক্ষ্য: নতুন প্রশ্নে আবার যাচাই করে শেখার অগ্রগতি দেখানো।**

আমাদের প্রস্তাবিত category: **স্কুল-কলেজের জন্য assessment-informed learning support platform**।

শুধু AI, question bank, school portal বা topic practice-কে unique বলা যাবে না। এগুলো বাজারে আগে থেকেই আছে। আমাদের জোর হবে এই অংশগুলোর সংযোগ, শিক্ষক কী পদক্ষেপ নিতে পারবেন এবং শিক্ষার্থী আসলে কতটা উন্নতি করছে তার evidence-এ।

## প্রতিযোগীদের documented scope

| Product | Publicly documented features | তুলনায় কী বলা নিরাপদ |
|---|---|---|
| Chorcha | Question banks, topic/chapter practice, MCQ/CQ, mock/model tests, AI explanations, progress, badges/points/leaderboards, bookmark, mistake review | Practice ও exam preparation-এ প্রতিষ্ঠিত বিস্তৃত feature set আছে। AI বা topic practice আমাদের একক বৈশিষ্ট্য নয়। |
| Our School | Attendance, marks entry, class routine, homework, notices, teacher feedback, guardian visibility | Daily classroom records এবং teacher–guardian coordination তাদের স্পষ্ট public positioning। |
| Bondhu | Existing learning engine plus a new institution assessment pilot | Exact topic/type evidence থেকে teacher support plan এবং targeted recovery এক flow-তে আনার কাজ চলছে। পুরো loop এখনো complete নয়। |

Public feature listing-এ কোনো functionality উল্লেখ না থাকলে তা **তাদের নেই** প্রমাণ হয় না। Competitor account/demo audit ছাড়া exclusivity claim নয়। “Bangladesh's first”, “only”, “best”, “guaranteed improvement” ব্যবহার নয়।

## যে জায়গাগুলো স্পষ্টভাবে তুলে ধরব

| পার্থক্যের প্রস্তাব | শিক্ষার্থীর জন্য | প্রতিষ্ঠানের জন্য | এখনকার বাস্তব অবস্থা |
|---|---|---|---|
| Question-type level evidence | শুধু “Math দুর্বল” নয়: “height-distance-এর single-angle সমস্যায় সাহায্য দরকার” | Student × topic × type evidence; incorrect ও unanswered আলাদা | নতুন local MCQ pilot-এ আছে; tags teacher দেন |
| Teacher intervention | প্রয়োজনের জায়গায় consultation | Evidence দেখে support plan, scheduled/resolved status, note | নতুন pilot-এ আছে; auto appointment/SMS নেই |
| Exact-type recovery | নির্দিষ্ট concept, reviewed video timestamp, matching simulation | Teacher learning resource নির্দিষ্ট করতে পারেন | Manual teacher mapping আছে; automatic reviewed video library অসম্পূর্ণ |
| Concept-first interaction | Bangla/English explanation; slider দিয়ে সম্পর্ক বোঝা | শুধু solution memorisation-এর বদলে conceptual support | Existing solver/simulations + 2 নতুন lab; সব topic covered নয় |
| Improvement verification | শেখার পরে নতুন প্রশ্নে আবার পরীক্ষা | Before/after evidence দিয়ে intervention ফল দেখা | পরিকল্পিত; automatic transfer retest ও validated mastery gain এখনো নেই |
| Institution + optional personal learning | স্কুলের exam দিতে দ্বিতীয়বার subscription লাগে না | School access ও individual support আলাদা | Access checks আছে; billing ও production entitlement lifecycle নেই |
| Low-pressure entry | App browse করতে বাধ্যতামূলক quiz নয় | Assessment institution assignment বা student choice অনুযায়ী | Welcome flow-এর নীতি; institution exam-এর নিজস্ব নিয়ম আছে |

## Example: presentation-এ দেখানোর scenario

একজন শিক্ষার্থী trigonometry-এর একটি class test দিল। তিনটি “single-angle height” প্রশ্নে দুটিতে ভুল, একটিতে উত্তর নেই। Teacher dashboard-এ দেখাবে:

- Topic: height and distance; type: single-angle height
- Evidence: 2 incorrect, 1 unanswered; support needed
- Suggested teacher action: tangent ratio এবং opposite/adjacent চিহ্নিত করা নিয়ে consultation
- Personal learning access থাকলে: concept explanation → ওই type-এর teacher-reviewed video → height-angle simulation
- **পরিকল্পিত পরের ধাপ:** নতুন সংখ্যার সমজাতীয় ও transfer question → আগে/পরে তুলনা

এটি illustrative scenario, বাস্তব শিক্ষার্থীর ফল বা clinical/cognitive diagnosis নয়। একটি MCQ ভুল দিয়ে ভুলের “কারণ” নিশ্চিত করা যায় না; reasoning/steps ও follow-up questions সংগ্রহ করে তা যাচাই করতে হবে।

## Revenue model

Institution subscription: classes, assigned assessments, marking/results, student/topic/type evidence, teacher support workflow. Student pays nothing extra to sit those assessments or see basic results.

Optional personal learning subscription: guided concept explanations, AI assistance, curated type-wise videos, recovery practice and progress verification. Payment should add support, not conceal the student's own basic result or block teacher consultation.

Institution-sponsored personal learning seats can be a later option. Prices and billing terms have not been set. The local institution pilot starts a clearly labelled 7-day trial; it does not charge money. Personal recovery currently checks existing server-side private/family plans. The older /ask flow remains unchanged; do not present this as a complete platform-wide paywall.

## Feature gap audit and build order

| Feature | Bondhu status | Next work |
|---|---|---|
| Subject/chapter practice | Existing frontend picker and backend practice | Expand verified SSC/HSC bilingual content |
| Full board/institute bank | Partial source catalog and limited question data | Download/OCR/license/review/normalize; never claim complete years |
| Concept solving / AI doubt help | Existing solver and optional LLM integration | Quality evaluation and reviewed explanations |
| MCQ institution exams | Added local pilot: timed, server scored, saved answers | Exam editing/versioning, staff roles, enrollment approval |
| CQ institution assessment | Not implemented | Rubrics, step marks, teacher moderation, diagrams |
| Topic/type weakness dashboard | Added pilot | Canonical curriculum taxonomy; reviewed item tagging |
| Consultation workflow | Added status/notes | Assignment to subject teachers, calendar, reminders |
| Type-matched video/simulation | Added teacher mapping; existing chapter video infrastructure | Curated exact-type library, coverage indicators |
| Concept simulations | Existing 5 + new trig-height and mole-mass labs | Optics, waves, chemistry and additional math types |
| Mistake revision | Existing personal mistake flow | Institution recovery variants and delayed retest |
| Planner | Existing backend daily plan | Feed institution evidence into daily plan |
| Bookmark/history | Not audited as complete | Persistent per-user question bookmarks |
| Question reporting | Existing AI doubt reporting | Item-level review queue and correction history |
| Streak/progress | Backend streak + existing demo UI | Remove demo-only metrics from production views |
| Leaderboards/battles | Not implemented as verified live features | Opt-in rankings; anti-cheat; real participants only |
| Attendance/routines/homework/notices | Not implemented | Add as institution operations phase, not a uniqueness claim |
| Guardian portal | Existing prototype reports | Verified guardian–student links and scoped real data |
| Payments/subscriptions | Not connected | Provider verification, expiry, seat limits, refunds, signed webhook events |
| Production multi-tenancy | Owner/student checks in pilot | Admin provisioning, teacher assignments, audit trail, backups and migrations |

First product milestone: teacher creates exam → student submits → teacher identifies evidence → teacher records consultation → student opens matched recovery → new assessment verifies improvement. Build this reliably before broad administrative ERP features or national leaderboards.

## Sources checked

- https://play.google.com/store/apps/details?id=com.chorcha.otot
- https://play.google.com/store/apps/details?id=com.chorcha.ai
- https://chorcha.net/faq
- https://chorcha.net/blog/chorcha-feature
- https://ourschool.io/

Official public descriptions, not a paid-feature hands-on audit. Older blog prices were not used.

## Local validation

12 tests passed across the institution integration test and existing API suite. Coverage includes teacher/student separation, cross-institution and class isolation, answer-key hiding, scoring, skipped answers, persistent consultation notes, server deadline enforcement, duplicate submit, solution release timing, personal recovery access and trial expiry. JS syntax checked. Browser connection to the new preview port timed out; automatic approval review subsequently rejected the server action because it detected an outbound connection to dc.services.visualstudio.com with an unverified telemetry payload. The server was not retried. Responsive visual verification remains outstanding. The test process also printed a Windows pyreadline console cleanup warning after passing.
