# Demo Day runsheet: Tasnim's story (6 minutes)

One story, one student. A teacher gives an exam in Class 10 Section A at X School. Tasnim takes it and gets
two questions wrong on purpose. Her mistakes appear in the teacher's data as a weak topic, the teacher calls a
consultation, Tasnim asks for help herself, and the school dashboard shows Class 10, Section A, Tasnim and the
follow-up.

## Before every rehearsal and on Demo Day morning

1. Close the app if it is running (Ctrl+C in its window).
2. Double-click **`reset-demo.cmd`** in the project folder (or run it in PowerShell):

   ```powershell
   & "D:\Bondhu Final\reset-demo.cmd"
   ```

   It must end with `lean demo ready`, `class 10 A: 50 students`, one open exam
   (`চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ (ডেমো)`), `তাসনিম আক্তার (ডেমো): 0 X School exam sittings`.
3. Start the app: double-click `start-bondhu.cmd`, then open http://127.0.0.1:8000.
4. Open two browser tabs: **http://127.0.0.1:8000/student** and **http://127.0.0.1:8000/college**. The two
   portals keep separate logins, so both can stay signed in side by side.

Do not run the older seed scripts (`seed_teacher_demo`, `seed_demo_students --refresh`, `seed_support_demo`,
`seed_connected_demo`) on Demo Day: they add the 1,000-student filler back. `reset-demo.cmd` is the only step.
`reset-demo.cmd --full` puts the full demo back if you ever need it.

## Logins (local demo accounts, all have 1-tap buttons on the login page)

| Who | Portal | 1-tap button | Phone / PIN |
|---|---|---|---|
| তাসনিম আক্তার, Class 10 Section A, roll 2 | /student | 🎓 তাসনিম (ডেমো) | 01999000001 / 2468 |
| রহমান স্যার, physics teacher of 10 A | /college | 🧑‍🏫 Demo Teacher | 01700000002 / 2222 |
| X School admin (organisation dashboard) | /college | 🏫 Demo Admin | 01700000001 / 1111 |

Or open **http://127.0.0.1:8000/demo**: it has exactly these three cards (Tasnim, রহমান স্যার, Demo Admin), each
opens its portal already signed in, in its own tab.

## What the reset gives you

- X School only: one section, Class 10 Section A with 50 students (Tasnim is one), one teacher (রহমান স্যার,
  physics and math of 10 A) and one admin. The 1,000-student filler, the other sections, teachers, private tutors
  and the coaching centre are deleted (52 users in the db). No help requests, consultations or notifications to
  start with. Trial runs 45 days from the reset.
- The live exam (8 questions, 25 minutes) is the only open X School exam. 38 of the other 49 students have already
  sat it: their answers are simulated and every one of those names ends in "(ডেমো)".
- Tasnim starts clean at X School: no old exams, requests or consultations. Only one student is called তাসনিম.
- No smart alerts at X School: the bell gets Tasnim's alert only when she submits live.
- Old consultations and follow-ups are moved to the next few days, so nothing shows as scheduled in the past.

## The 6 minutes

**0:00 · Teacher gives the exam** (/college, Demo Teacher, left menu **পরীক্ষা**)
- Open `চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ (ডেমো) · Class 10 · Science · Section A`. It shows 38 students
  have submitted.
- Say: "রহমান স্যার Class 10 Section A-তে পঞ্চাশ জনের জন্য একটা পরীক্ষা দিয়েছেন। বেশিরভাগ জমা দিয়েছে, তাসনিম এখন দেবে।"

**0:45 · Tasnim takes it** (/student, তাসনিম button)
- Home shows `পরবর্তী পরীক্ষা: চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ (ডেমো)`. Press **শুরু করো**.
- Wrong on purpose: Q1 (সমান্তরাল সংযোগে কোন রাশিটি প্রতিটি রোধে একই থাকে?) pick **প্রবাহ**, and
  Q7 (শ্রেণি সংযোগে কোন রাশিটি সব রোধে একই থাকে?) pick **বিভব পার্থক্য**.
- Right on the rest: Q2 **৩ Ω**, Q3 **০.২৫ kg**, Q4 **১০,০০০**, Q5 **(x − 3)(x − 4)**, Q6 **√৩/২**.
  Leave the CQ (Q8) empty.
- **জমা দাও**, then **নিশ্চিত, জমা দাও**. She sees ৫ / ৭ MCQ and the two রোধের সমবায় rows marked ভুল.
- Say: "তাসনিম দুটো ভুল করল, দুটোই রোধের সমবায়ে। কেউ কিছু টাইপ করেনি।"

**1:45 · The teacher is told at once: স্মার্ট সতর্কতা** (/college, Demo Teacher, reload **সারসংক্ষেপ**)
- The bell (top right) shows a red **১**. Open it: `স্মার্ট সতর্কতা · স্বয়ংক্রিয়` ·
  `তাসনিম আক্তার (ডেমো)-এর রোধের সমবায় টপিকে সাহায্য দরকার` · `দক্ষতা ০% · সর্বশেষ পরীক্ষায় ১ ও ৭ নম্বর প্রশ্ন ভুল,
  ৮ নম্বর সৃজনশীলের উত্তর নেই · ধারণাগত ভুল ২ বার`. Press it: the alert shows **কেন** and **যে উত্তরগুলো থেকে**
  (Q1 প্রবাহ → সঠিক বিভব পার্থক্য, Q7 বিভব পার্থক্য → সঠিক প্রবাহ).
- On **সারসংক্ষেপ** the panel **কার সাহায্য সবচেয়ে বেশি দরকার** has Tasnim first with `নতুন সতর্কতা` and `জরুরি`.
- Say: "শিক্ষককে খুঁজতে হয়নি। পরীক্ষা জমা হতেই Bondhu-র ইঞ্জিন হিসাব করে বলে দিয়েছে কে, কোন টপিকে, কেন, কোন প্রশ্ন থেকে।
  এটা AI-এর লেখা নয়, পরীক্ষার উত্তর থেকে হিসাব, তাই প্রতিটি কারণ যাচাই করা যায়।"
- Do not call it "AI": the screen itself says `Bondhu ইঞ্জিনের হিসাব, AI-এর লেখা নয়`. Only the physics teacher of 10 A
  gets it (the lean demo has no other teacher).

**2:00 · The mistakes reach the teacher** (/college, Demo Teacher, reload, **একাডেমিক বিশ্লেষণ**)
- Top card: `★★★★★ রোধের সমবায়` with **তাসনিম আক্তার (ডেমো) · রোল 2 · দক্ষতা ০%** first in the list.
- Say: "পরীক্ষা জমা হওয়ার সাথে সাথে তাসনিমের ভুল টপিক-ভিত্তিক দুর্বলতা হয়ে শিক্ষকের কাছে এসেছে, পুরো সেকশনের সাথে।"

**2:45 · Teacher opens a consultation**
- On that card press **পরামর্শ**. The form is filled with topic রোধের সমবায় and the students who need help.
  Type a place (`রুম ২০৪`) and press **নির্ধারণ করুন ও জানান**. Toast: `সেশন নির্ধারিত হয়েছে`.
- Say: "এক ক্লিকে যাদের দরকার তাদের নিয়ে পরামর্শ সেশন, সবাই নোটিফিকেশন পাবে।"

**3:30 · Tasnim sees her roadmap and asks for help herself** (/student, reload)
- Home **আজকের কাজ** shows `পরামর্শ সেশন: রোধের সমবায়` with the date, and `২টি ভুল প্রশ্নের ব্যাখ্যা দেখো`.
  **আমার শেখার ঘাটতি** shows `রোধের সমবায় · X School ০%`.
- Left menu **পরীক্ষা** → **ফলাফল ও বিশ্লেষণ** → **এই টপিকে সাহায্য চাই**. Tick **সামনাসামনি কথা বলতে চাই** and
  **একক পরামর্শ**, press **অনুরোধ পাঠাও**.
- Say: "ক্লাসে জিজ্ঞেস করতে সংকোচ হলেও তাসনিম নিজে থেকে শিক্ষকের সাহায্য চাইতে পারে।"

**4:30 · The school sees it** (/college, sign out, **Demo Admin**)
- **সারসংক্ষেপ**: `সবচেয়ে বেশি সহায়তা দরকার: পদার্থবিজ্ঞান · রোধের সমবায়`. In the table, press the
  **Class 10 · Science · Section A / রোধের সমবায়** cell (`২৩ / ৪১ সহায়তা দরকার` after Tasnim submits).
- Tasnim is first in the list. Press **প্রোফাইল**: রোধের সমবায় ০%, the consultation (`নির্ধারিত`, রহমান স্যার)
  and her own request (`নতুন রোধের সমবায়`).
- Further down, **পরামর্শ ও ফলো-আপ** shows `পরামর্শ নির্ধারিত · তাসনিম আক্তার (ডেমো) · রোধের সমবায় · রহমান স্যার`,
  and the admin's bell has `পরামর্শ নির্ধারিত: রহমান স্যার (Demo Teacher) · তাসনিম আক্তার (ডেমো)`. If the teacher
  books nothing, the panel says no consultation is scheduled yet, and Tasnim's mistakes still show above.
- Say: "প্রিন্সিপাল দেখছেন কোন ক্লাস, কোন সেকশন, কোন শিক্ষার্থী কোথায় পিছিয়ে, আর শিক্ষক কী ফলো-আপ নিয়েছেন।"

**5:30 · Close**
- Say: "পরীক্ষা থেকে দুর্বলতা, দুর্বলতা থেকে পরামর্শ, আর পুরো স্কুলের ছবি, সব আপনা আপনি।"

## If something goes wrong

- Tasnim's exam already shows as submitted: the reset was not run. Stop the app, run `reset-demo.cmd`, start again.
- Tasnim cannot log in: log in at /student as Demo Student 01700000003 / 3333 (also in 10 A, exam left open).
- The teacher page shows old numbers: reload the page (F5).
- No bell alert after Tasnim submits: reload /college (the bell also refreshes itself every minute). The alert needs
  the reset run with this version of the app (it creates the alert table).
