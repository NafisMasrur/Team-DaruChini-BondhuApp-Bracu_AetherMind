# Demo Day gap fixes (17 Dec 2026)

All checks ran on this PC against `backend/run_local.py` on **copies** of `backend/bondhu.db` (ports 8057 and 8058).
The real demo database was not touched. Nothing was pushed.

## Fixed in code

| Gap | What changed | Proof |
|---|---|---|
| A restricted teacher could see other sections' names | `GET /campus/{id}/academic`: the `filters.sections` and `filters.classes` lists now hold only the sections the person may open (all of them for an admin), whatever class or section is picked. Same response shape. | `backend/tests/test_section_filter_privacy.py` fails on the old code and passes now; the old "known leak" xfail is a normal test. Full backend suite: 780 passed. |
| Colour contrast and WCAG 2.2 AA untested | axe-core WCAG 2.2 AA run on 19 main screens at 375 and 1366 px. Before: 25 of 38 runs clean. After: 38 of 38 clean. Fixed: amber/green mastery text, "তথ্য কম" heat cells and question-maker tabs (contrast); names for progress bars, attendance controls and the showcase notes; heat-map buttons now start their accessible name with the visible text; focus ring on the grouped sub-tabs; on phones a focused control is kept clear of the sticky top bar and the fixed bottom bar; the teacher phone bar no longer pushes "আরও" off screen. | `node tests/mobile/wcag.cjs <url> out.json` (needs `npm i axe-core` in tests/mobile, or `AXE_DIR`) |
| Board importance covers SSC 2025 physics and chemistry only | No maths data was added. Every screen now says where no board data exists: self practice (note under the chapter list, with the reason maths was not counted), the progress panel per subject, tutor answers, the school and tutor priority lists. The study app plan no longer says "the board asks this almost every year" from hand-set weights (it did for maths, ICT and accounting). | Search the screens for "বোর্ডে আসার হার জানা নেই" |
| Whole 6-minute story not clicked through | Every scenario and every screen inside `/showcase` at 1366 px and 390 px: 30 of 30 pass (signed in, key content shown, no script errors, no sideways scroll). Fixed: "আমার অগ্রগতি" in scenario 4 opened the sign-up form instead of the mistakes list. The existing 16 phone journeys (they submit the live exam) pass 16 of 16. | `node tests/mobile/story.cjs <url> <outDir>`, `node tests/mobile/flows.cjs <url> <outDir>` |

What automated tools cannot prove: screen-reader wording in Bangla, and full keyboard use of the simulation lab and
the chat. Those are covered by the manual steps below.

## Needs you (cannot be done in code)

### 1. Real Android and iPhone test (30 minutes)
1. On the PC, in PowerShell inside `D:\Bondhu Final\backend`:
   `$env:HOST = "0.0.0.0"; .\.venv\Scripts\python.exe run_local.py`
   Windows will ask about the firewall the first time: allow **Private networks** only.
2. Run `ipconfig` and note the Wi-Fi "IPv4 Address", for example 192.168.0.105.
3. Put the phone on the same Wi-Fi and open `http://192.168.0.105:8000/showcase` in Chrome (Android) and Safari (iPhone).
   The 1-tap demo buttons only show on the PC itself; on the phone, sign in with the PINs in DEMO_ACCOUNTS.md.
4. Do the six device steps at the end of `tests/mobile/REPORT.md` (section list, Back button, assignment,
   attendance with data off, live exam with double-tap, paper sheet, largest font).
5. Write down anything that looks wrong with a screenshot. When done, stop the server and start it normally
   (without `HOST`) so it is no longer open to the Wi-Fi.

### 2. Real pilot
The X School data is synthetic and the 30% → 80% reassessment is seeded illustrative data (both labelled so in the
app). A real pilot needs a school that agrees in writing, guardian consent for each student, one real class test
entered in Bondhu, and two weeks for one reassessment cycle. Until then, keep saying "illustrative" on stage.

### 3. Live voice and photo engine
These were only tested on this PC's local engine. On the machine and network you will use on stage:
1. Start Bondhu with `start-bondhu.cmd` and open `http://127.0.0.1:8000/app`.
2. Photo: in the chat tap the camera, photograph a handwritten physics question on lined paper, check the answer.
   Try once in hall lighting. If it misreads, use "ভুল বুঝেছে? জানাও" and use a typed question on stage instead.
3. Voice: tap the microphone, allow it in Chrome, ask one short Bangla question. Chrome voice typing needs the
   internet; if the hall Wi-Fi is weak, type the question.

### 4. Videos for four empty topics
103 of 107 chapters have a video. These four have none and need the team's choice:
`math-3` বীজগাণিতিক রাশি (used in Arif's reassessment scene), `math-7`, `higher_math-10`, `hsc-higher_math-2-1`.
Send the YouTube links (and start times if you want jump points) and they can be added to `videos.js`, then
checked with `node verify-videos.cjs`.

### 5. Business plan numbers
The 250-students-per-school assumption and the tiered pricing are the team's decision, not code. Check the
student count against BANBEIS school data and confirm the price tiers before the pitch.

### 6. GitHub
New commits are local only. Untracked files (Bondhu-School-BN.pdf, the judge kits, demo-video/out) are not on
GitHub. Say "push" when you want them pushed, and say which untracked files should be committed.

### 7. Demo Day morning
In `D:\Bondhu Final\backend` run `.\.venv\Scripts\python.exe -m tools.seed_connected_demo` (safe to run again) so the consultation (22 Dec) and
coaching exam (24 Dec) dates stay in the future.
