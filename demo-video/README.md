# Bondhu feature showcase video

`out/bondhu-features.mp4`: one animated, illustrative story (about 2 min 34 s, 1920×1080, 30 fps, Bangla captions with
English subtitles, background music). It follows one demo student, তাসনিম, through every Bondhu feature:

| # | Time | Scene | Real screens used (`assets/screens/`) |
|---|------|-------|------|
| – | 0:00 | Night, stuck on a physics sum (drawn scene) | – |
| – | 0:09 | Title: বন্ধু — বোঝে তোমাকে | `bondhu-logo.png` |
| 1 | 0:14 | Ask Bondhu: hint first, NCTB page, steps checked in code (SymPy) | `chat-answer`, `chat-steps` |
| 2 | 0:31 | Photo question read on the computer (local OCR), same-type question, board importance | `photo-read`, `photo-answer`, `photo-answer-end` |
| 3 | 0:45 | Simulation lab: the slider changes the result | `sim-incline-1/2/3`, `sim-height-2` |
| 4 | 0:56 | Board-question importance in today's plan and "what next" | `app-home`, `practice-after` |
| 5 | 1:06 | Mock exam with worked steps, progress bar, question bank (open to all) | `mock-running`, `mock-result`, `practice-after`, `qbank` |
| 6 | 1:21 | School and college portal for the student | `student-home`, `student-institution` |
| 7 | 1:33 | Teacher: heatmap, "needs attention" list, consultation, reassessment before/after | `college-heatmap`, `tutor-home`, `college-consult-done` |
| 8 | 1:52 | Parent report, sent through the school or college (no Family pack) | `parent-report` |
| 9 | 2:01 | Connected educators (school, coaching, private tutors, Bondhu AI) and the Learning Passport | `student-passport` |
| – | 2:19 | Recap of all features, honesty card, credits | – |

## Honesty on screen

* A "Illustrative story · demo data" tag opens the film, and the end card says story, names and numbers are
  illustrative demo data and that no pilot results are shown.
* All numbers in the screens come from the seeded demo data (`tools/seed_demo_students.py`, `seed_support_demo.py`,
  `seed_connected_demo.py`): X School, ABC Coaching Centre, রহমান স্যার, আহমেদ স্যার, নুসরাত ম্যাম, করিম স্যার and
  তাসনিম আক্তার (ডেমো) are fictional.
* The Learning Passport scene carries a "নতুন · তৈরি হচ্ছে · In development" tag (it works in the local build but is
  still being finished).
* The parent report is shown only as a school and college feature.
* The photo in scene 2 (`assets/sample-question-photo.jpg`) was drawn by `tools/make-photo.cjs`, not taken from a
  student. The app really read it with its local OCR during capture.
* The matched YouTube lessons visible in two screens are links the app shows; their thumbnails belong to their channels.

## AI disclosure (AetherMIND rule §7.2)

This video was **made with AI assistance**: Claude Code (Anthropic) wrote the scene code, the capture and render
scripts and the music generator under Team DaruChini's direction. No AI image, video or voice generator was used:
the people and room are simple shapes drawn in SVG code, the app screens are real screenshots of the Bondhu
prototype, and the music is synthesized from sine waves by `tools/music.py`. Fonts: Hind Siliguri and Plus Jakarta
Sans (SIL OFL, in `../fonts`).

## Re-render

Needs Node 18+, Google Chrome, ffmpeg and Python 3 (all already on this PC).

```powershell
cd "D:\Bondhu Final\demo-video"
npm install                       # once: playwright-core (drives the installed Chrome)
```

1. Optional, only to refresh the app screens (the UI is still changing). Start a backend on a **copy** of the
   database so the capture never touches the real demo data:

   ```powershell
   Copy-Item ..\backend\bondhu.db $env:TEMP\video.db
   cd ..\backend; $env:DATABASE_URL="sqlite:///$($env:TEMP -replace '\\','/')/video.db"; $env:PORT="8044"; .\.venv\Scripts\python.exe run_local.py
   ```

   then in another window:

   ```powershell
   cd "D:\Bondhu Final\demo-video"
   node tools/make-photo.cjs
   node tools/capture.cjs http://127.0.0.1:8044          # or a subset: ... http://127.0.0.1:8044 student,college
   ```

2. Render the frames, make the music and join them:

   ```powershell
   node tools/render.cjs
   python tools/music.py out/timeline.json out/music.wav
   ffmpeg -y -i out/video-silent.mp4 -i out/music.wav -filter:a "volume=0.6" -c:v copy -c:a aac -b:a 192k -shortest out/bondhu-features.mp4
   ```

   `node tools/render.cjs --stills 20,95,140` saves single frames to `out/stills/` for a quick look, and
   opening `video.html?play` through any local web server plays the film live in a browser.

Captions, timing and callouts are all in `video.html` (`CAPS`, `SCENES` and the `DRAW` functions); screen zooms use
the 1600×1000 page coordinates of the captured screens.

## Screens that may be out of date

Captured on 16 Dec 2026 from the local build while other work was still changing the UI. Most likely to change:
the student portal home ("আমার শেখার জগৎ"), the Learning Passport, the teacher portal home and the `/college`
pages (simplified portals). The landing page and `/showcase` are not used. Re-run step 1 and 2 to refresh.
