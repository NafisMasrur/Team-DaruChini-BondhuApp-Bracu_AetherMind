# Bondhu API (backend)

Backend for **Bondhu**, a Bangla-first study friend for class 9 to 12 students in Bangladesh.
FastAPI + SQLAlchemy (SQLite locally, PostgreSQL in production) + SymPy. Works fully offline; an AI provider is optional.

## What it does

| Area | Endpoints | How it works |
| --- | --- | --- |
| Sign-in | `POST /auth/register`, `POST /auth/login`, `GET /me` | Bangladeshi phone number + 4-6 digit PIN (bcrypt), JWT token, study streak |
| Quick check | `POST /check/start`, `POST /check/{id}/answer` | Picks the next question where Bondhu is least sure; "জানি না" is a real answer; mastery per topic by Bayesian Knowledge Tracing (`app/bkt.py`) |
| Today's plan | `GET /mastery`, `GET /plan/today`, `GET /plan/today/{i}/questions`, `POST /plan/today/{i}/complete` | Score = (1 − mastery) × marks weight × exam urgency; 25 minutes; review of recent mistakes |
| Practice | `POST /practice/answer`, `GET /practice/variation/{id}` | Hint on the first wrong try, answer + steps + the likely mistake on the second; fresh numbers for the same question |
| Ask Bondhu | `POST /ask`, `POST /ask/creative`, `POST /ask/photo`, `POST /ask/{id}/report` | Math, Physics and Chemistry numericals → problem-type solvers (SymPy) with steps and units. Ideas → NCTB book search with chapter and page. Creative questions (stem + ক/খ/গ/ঘ) are split and solved part by part. Otherwise an honest "ask your teacher" reply, never a guess |
| Problem library | `GET /math/types?subject=math\|physics\|chemistry`, `POST /math/solve`, `POST /math/check-steps` | 59 Math types (TYPES.md), 39 Physics and 16 Chemistry types (SCIENCE_TYPES.md) |
| Drawings | inside `/ask` and `/math/solve` answers, as `figure` | Graphs of equations (with the meeting point), histogram, frequency polygon, ogive, pie chart and velocity-time graphs, as SVG plus the table of points; dot-and-cross diagrams of bonds |
| Reports | `GET /report/weekly`, `GET /report/parent` | Bangla + English weekly summary; WhatsApp share link on the Family plan; private questions are never shown to parents |

Interactive docs: run the server and open `http://127.0.0.1:8000/docs`. The full spec is in `openapi.json`.

## Math problem types (NCTB General Math, class 9-10)

Every type: rule-based recognizer (Bangla, Banglish, English) → SymPy solves → hint + guided steps in both languages + a check.

59 types across all 17 chapters. The full list by chapter, with what each covers and what is not covered, is in **[TYPES.md](TYPES.md)**.

Graphs (chapter 12) and statistics charts (chapter 17) come back as an SVG drawing plus the table of points.

**Not solvable by code:** geometry proofs and constructions (chapters 7 and 15, and the proof parts of 6, 8 and 14). Bondhu shows the matching book page for those.

**Wording the rules can't read:** with `LLM_PROVIDER=gemini`, the model only classifies the problem and copies its numbers into the solver's parameters (`app/solvers/__init__.py`). It never computes the answer.

## Physics and Chemistry (NCTB class 9-10)

All four books (Bangla and English) were OCR'd into 3,672 passages, so idea questions get the book's own answer with chapter and page. Numericals use small formula topics (`app/solvers/physics.py`, `app/solvers/chemistry.py`, engine in `app/solvers/science.py`): read the quantities and units, change to SI, find what is asked, chain the formulas. Coverage by chapter is in **[SCIENCE_TYPES.md](SCIENCE_TYPES.md)**.

### Add a new problem type

1. Write `recognize(text) -> params | None` and `solve(params) -> Result` in `app/solvers/<file>.py` (copy an existing one).
2. `register(Solver(...))` with its chapter, names, params description and examples.
3. Add its id to `ORDER` in `app/solvers/__init__.py` (more specific types first).
4. Add cases to `tests/test_solvers.py`, including wording that isn't from the book.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed                                   # loads topics, questions and the book passages
uvicorn app.main:app --reload                        # http://127.0.0.1:8000/docs
pytest -q                                            # 572 tests
```

## Deploy (free tiers)

1. **Database:** create a project on Neon, copy the connection string.
2. **API:** on Render, "New → Blueprint" with this repo (`render.yaml`), then set `DATABASE_URL` and `CORS_ORIGINS` (your frontend URL).
3. **Frontend:** copy `frontend-api.js` into the app, set `window.BONDHU_API` to the Render URL, and replace the sample data with these calls. `revealSteps()` shows the hint, then one step per tap.
4. Free Render services sleep after ~15 minutes idle. Before a demo, open `/health` once, or use a paid instance for demo week.

## Demo organization "X School" (demo data, kept on purpose)

The local database holds a demo organization named **X School** to show the institution features in `/college` and `/student`: 3 sections, 40 demo students (phones 01999000001 to 01999000040, PIN 2468), demo class tests with their answers and reports, attendance and consultations. It is demo data, built by `tools/seed_demo_students.py`, and it stays: nothing in the app deletes it, the trial runs to 31 Jan 2027, and the open demo exam stays open until then. To keep it current without rebuilding, run `python -m tools.seed_demo_students --refresh` from `backend`. Deleting it needs `--remove --yes-delete-demo-data`.

## Content to replace before a real launch

- `data/nctb_math_bn.json` (831 passages) and `data/nctb_math_en.json` (944 passages) hold text OCR'd from the 2026 NCTB General Math books (Bangla and English versions) with tesseract, each with chapter and printed page. OCR text has some errors, so they are marked `verified: false`; Ask only answers from a passage when its match confidence is at least `SEARCH_MIN_SCORE` (0.3), and says so when it can't find one. Get NCTB permission before scaling.
- `data/nctb_demo.json` still holds short team-written notes for physics, chemistry and biology.
- See `TYPES.md` for every math problem type, by chapter, and what is not covered.
- `data/questions.json`: 26 demo questions. Grow it chapter by chapter.
- Chapter names in `app/solvers/__init__.py` (`CHAPTERS`): check against the printed edition you use.

## AI and third-party disclosure

- AI coding assistance (Claude) was used to write parts of this code.
- Optional: Google Gemini API, only to rewrite checked facts as friendly sentences, read photographed questions, make embeddings, and classify problem wording. Off by default.
- Libraries: FastAPI, SQLAlchemy, SymPy, bcrypt, PyJWT, httpx (all open source).

## License

MIT
