# Mobile-first readability release: test report (16 Dec 2026)

Everything below was run on this Windows PC with Chrome 375-px-and-up emulation through Playwright, against
`backend/run_local.py` on **copies** of the local demo database (port 8056). No production data, no push, no deploy,
nothing committed.

## How to re-run

```
node --test tests/mobile/                       # section summary model, 8 tests
cd backend; $env:BONDHU_TEST_DB="<scratch>\pytest.db"; .venv\Scripts\python -m pytest -q tests/test_overview_semantics.py tests/test_academic.py
node tests/mobile/flows.cjs  http://127.0.0.1:8056 <outDir>          # 16 phone journeys (submits an exam: use a DB copy)
node tests/mobile/audit.cjs  http://127.0.0.1:8056 <outDir> "" 320,360,375,390,412,768,1024,1366
```

## Results

| Check | Result |
|---|---|
| node --test tests/mobile/ | 8 / 8 pass |
| pytest test_overview_semantics + test_academic | 5 passed, 1 xfailed (known leak, see below) |
| flows.cjs on a fresh DB copy | 16 / 16 pass |
| audit.cjs, 19 pages × 8 widths (152 runs) | no page-level sideways scroll anywhere; no unplanned nested scroll |

## Measured before → after (375 px)

| Page | Text under 14 px (before) | After | Smallest text before → after | Nested sideways scroll before → after |
|---|---|---|---|---|
| Institution overview | 458 of 505 | 0 | 10.4 → 14 px | heat table 2096 px in a 305 px box → none (phone list) |
| Academic view | many, min 10 px | 0 | 10 → 14 px | 1378 in 303 → table kept, marked as a labelled optional scroll region |
| Main study app | 195 of 279 | 1* | 8.5 → 14 px rendered* | none → none |
| Self practice | min 10.5 px | 0 | 10.5 → 14 px | none |
| Teacher portal (tutor) | sidebar 2474 in 350 | 0 | → 14 px | sidebar → menu sheet + bottom bar |
| Attendance | table 497 in 303 | 0 | → 14 px | → one card per learner, 44 px buttons |
| school.html, operations.html | rendered in Nirmala UI / Segoe UI | Hind Siliguri | | |

\* The readiness ring label is SVG text at 11 user units inside a 112 px ring scaled from 88: it renders at 14 px,
the audit reads the unscaled 11. The one remaining "<14 px" hit is a whitespace-only node.

## Pass / fail / untested

| Requirement | Status |
|---|---|
| Widths 320/360/375/390/412/768/1024/1366 | PASS (audit) |
| Phone landscape 812×375 | PASS (flows) |
| 200% text, 683 px reflow (1366 at 200%) | PASS (flows, overview) |
| Long labels / formulas | PARTIAL: demo data only; no synthetic long-label fixture in the browser |
| Keyboard: menu open, Escape closes, focus returns | PASS |
| Back / forward | PASS |
| Slow network loading state | PASS (overview) |
| Double tap submit → one POST | PASS (student exam) |
| Paper entry: A–F / ক–চ, review before save, duplicate blocked | PASS |
| Regression fixture 9 A (6 / 10 / 2, math topic separate, all 12 listed, class change clears section) | PASS (pytest + node + flows) |
| Restricted teacher blocked from other sections, including API | PASS; **known leak**: `filters.sections` still lists other section labels when `?klass=` is given (xfail, backend change, not fixed: API contracts were out of scope) |
| Empty / error / retry states for every page | UNTESTED beyond the overview and exam |
| Colour contrast, WCAG 2.2 AA audit | UNTESTED (no automated contrast run) |
| Consultations, exports, grading, student private help / slots / passport / AI limits on phone | PARTIAL: pages audited for size and overflow only, journeys not scripted |
| Real Android Chrome (budget phone) | PENDING real device |
| Real iPhone Safari | PENDING real device |

## Device QA steps (for the pending real-device runs)

1. Open `/college` as the teacher demo on the phone, check the section list, tap "কারা আটকে আছে?", press the phone's Back.
2. Choose learners, tap অনুশীলন দিন, confirm the assignment appears for the student.
3. Take attendance for one section; turn data off mid-way and confirm an error shows, not a false success.
4. As the student, start the live exam, leave one unanswered, submit, use the review, submit again, double-tap.
5. Enter one paper sheet with ক–চ letters; review; save; try the same student again.
6. Set the phone font size to largest and repeat step 1.
