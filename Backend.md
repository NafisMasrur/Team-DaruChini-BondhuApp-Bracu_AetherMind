# Bondhu Backend

Backend for **Bondhu**, the Bangla-first study friend for class 9 to 12 students (Team DaruChini, BRACU AetherMIND 2026).
The code lives in [`backend/`](backend/). This file explains the backend and keeps a dated log of what was built each day.

> The live website (Vercel) is deployed from `main`. Backend work is uploaded to the **`backend-log`** branch, so the live site is never touched by these daily uploads.

## Stack

| Part | What we use |
| --- | --- |
| Language | Python 3 |
| Web API | FastAPI + Uvicorn |
| Database | SQLAlchemy 2 (SQLite on a laptop, PostgreSQL/Neon in production) |
| Math and science engine | SymPy, with problem-type solvers in `backend/app/solvers/` |
| Student model | Bayesian Knowledge Tracing (`backend/app/bkt.py`) |
| Sign-in | Bangladeshi phone number + 4-6 digit PIN (bcrypt), JWT tokens |
| Reading photos (OCR) | Tesseract 5 (Bangla + English), Windows OCR, and optional pix2tex for printed math |
| AI (optional, off by default) | Google Gemini, only to classify wording, read photos and phrase checked facts. It never computes answers. |
| Tests | pytest (347 tests) |

## API endpoints

| Area | Endpoints |
| --- | --- |
| Health | `GET /health` |
| Account | `POST /auth/register`, `POST /auth/login`, `GET /me` |
| Quick check | `POST /check/start`, `POST /check/{session_id}/answer` |
| Today's plan | `GET /mastery`, `GET /plan/today`, `GET /plan/today/{index}/questions`, `POST /plan/today/{index}/complete` |
| Practice | `POST /practice/answer`, `GET /practice/variation/{question_id}` |
| Ask Bondhu | `POST /ask`, `POST /ask/creative`, `POST /ask/photo`, `POST /ask/photo/read`, `GET /ask/photo/status`, `POST /ask/{doubt_id}/report` |
| Problem library | `GET /math/types`, `POST /math/solve`, `POST /math/check-steps` |
| Reports | `GET /report/weekly`, `GET /report/parent` |
| Photo misreads | `POST /misread`, `GET /misread/mine`, `GET /misread/can-review`, `GET /misread/review`, `PATCH /misread/{id}` (review page: `/misreads`) |

Full spec: `backend/openapi.json`, or open `http://127.0.0.1:8000/docs` while the server runs.
More detail: `backend/README.md`, `backend/TYPES.md` (math types) and `backend/SCIENCE_TYPES.md` (physics and chemistry).

## How to run it on a laptop (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File .\start-bondhu.ps1
```

Then open http://127.0.0.1:8000 (app) and http://127.0.0.1:8000/docs (API). Stop with Ctrl+C.
The first run creates `backend\.venv`, installs `requirements.txt` and fills the SQLite database. No AI key is needed.

Run the tests:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q
```

Optional photo math reading: see `backend/requirements-mathocr.txt` (about 1 GB with PyTorch).

## What is not in this repository

- `.env`, API keys and secrets (copy `backend/.env.example` to `.env` instead).
- Databases (`*.db`), `.venv`, debug photos and the Tesseract language files (`backend/tessdata`).
- The OCR'd NCTB textbook passages (`backend/data/nctb_math_*.json`, `nctb_physics_*.json`, `nctb_chemistry_*.json`). They are copyrighted book text, so they stay on our own computers. The app still runs without them; rebuild them with `backend/tools/ocr/`.

## Daily log

Times are Bangladesh time.

### 2026-12-03
- Started the project: fonts, the validation survey (`VALIDATION_SURVEY.md`).

### 2026-12-05
- Round 1 static prototype of the app (frontend only), logo and hero image. Deployed on Vercel from `main`.

### 2026-12-10
- **Backend skeleton (midnight):** FastAPI app, database models, phone + PIN sign-in with JWT, Bayesian Knowledge Tracing, quick check, today's plan, practice with hints, weekly and parent reports, optional AI layer, first math solvers and tests.
- **Morning:** 52 NCTB General Math problem types across all 17 chapters (`TYPES.md`); the NCTB Math, Physics and Chemistry books (Bangla and English) OCR'd into passages with chapter and page; book search for idea questions; creative questions split into ক/খ/গ/ঘ; graphs and statistics charts as SVG; 30 Physics and 13 Chemistry numerical types (`SCIENCE_TYPES.md`); the problem library API.
- **Afternoon:** 33 hand-checked book questions in Bangla and English ("give me a problem from the book"); API tests; the frontend connected to the real engine (`bondhu-engine.js`); one-click local start (`start-bondhu.ps1`, `run_local.py`); Tesseract Bangla language data for reading photos.

### 2026-12-11
- **Photo questions:** paste, drop or upload a photo in chat. The photo is cleaned (contrast, size, shadow, tilt), read by Tesseract and Windows OCR with a vote between them on math lines, common math misreads are fixed, and the text is shown for checking before solving. Optional pix2tex reads printed math (fractions, powers, roots). Photo tests added.
- **Late night:** first-visit intro for the app (frontend work, kept on our computer until it is ready).

### 2026-12-12
- Started this log and the `backend-log` branch for daily backend uploads.
