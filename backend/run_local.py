"""Run the Bondhu API and the prototype frontend together on this computer (one address, no CORS).

    .venv\\Scripts\\python.exe run_local.py      ->  http://127.0.0.1:8000  (app)   /docs  (API)

Only for local use: SQLite. A Gemini key in backend/.env (with AI_LAYER=1) turns on the chatbot helper only. The frontend files are read from the folder above this one.
"""
import os
import re
from pathlib import Path



def _load_env_file(path: Path) -> None:
    """backend/.env (never committed): fills a setting that is missing or empty. LLM_PROVIDER is skipped on purpose:
    Gemini is limited to the student chatbot (AI_LAYER, app/ai_config.py); photo reading and the rest stay local."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = (x.strip() for x in line.split("=", 1))
        if key == "LLM_PROVIDER" or not key:
            continue
        if not os.environ.get(key):
            os.environ[key] = value.strip('"').strip("'")


_load_env_file(Path(__file__).resolve().parent / ".env")
os.environ.setdefault("DATABASE_URL", "sqlite:///./bondhu.db")
os.environ.setdefault("LLM_PROVIDER", "none")
os.environ.setdefault("GEMINI_API_KEY", "")
os.environ.setdefault("BONDHU_DEMO_CENTRE", "1")
# keep the last pasted photo (one file, overwritten) so a misread can be reproduced exactly
os.environ.setdefault("BONDHU_KEEP_LAST_PHOTO", str(Path(__file__).resolve().parent / "debug"))

from fastapi import HTTPException  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from app.main import app  # noqa: E402

NO_CACHE = {"Cache-Control": "no-cache"}  # the browser checks for a newer app.js on every load
FRONT = Path(__file__).resolve().parent.parent
FILES = {"reaction-lab.js", "live-values.js", "lesson-topics.js", "lessons.html", "index.html", "app.js", "styles.css", "fonts.css", "bondhu-engine.js", "intro.js", "intro.css", "bondhu-hero.jpg", "bondhu-logo.png",
         "videos.js", "related-videos.js", "sims.html", "sims.js", "sims.css", "hybrid-lab.js", "reaction-types.js",
         "practice-bank.js", "practice-picker.js", "practice-picker.css", "campus.html", "ui.css",
         "student.html", "student.js", "practice.html", "self-practice.js", "college.html", "college.js", "portal.css", "portal-common.js",
         "questions.html", "question-maker.js", "question-maker.css", "topic-sets.js",
         "misreads.html", "misreads.js", "support.js", "support.css", "student-support.js", "student-teachers.js", "college-support.js",
         "teacher.html", "teacher.js", "teacher.css", "demo.html", "demo.js",
         "board-importance.js", "study-progress.js", "connected-hub.js", "section-summary.js"}
# landing page, judge showcase and the shared judge-ready style layer
FILES |= {"school.html", "operations.html", "landing.html", "showcase.html", "showcase.js", "ux.css", "showcase-mode.js"}

app.mount("/fonts", StaticFiles(directory=FRONT / "fonts"), name="fonts")


@app.get("/", include_in_schema=False)
def home():
    # Landing page with the three entry points; /#home style links are forwarded to /app#home by the page itself
    return FileResponse(FRONT / "landing.html", headers=NO_CACHE)


@app.get("/app", include_in_schema=False)
def student_app():
    return FileResponse(FRONT / "index.html", headers=NO_CACHE)


@app.get("/showcase", include_in_schema=False)
def judge_showcase():
    # Judge mode: six one-click scenarios over the real app and the seeded demo accounts
    return FileResponse(FRONT / "showcase.html", headers=NO_CACHE)


@app.get("/organization-login", include_in_schema=False)
@app.get("/college", include_in_schema=False)
def college_portal():
    return FileResponse(FRONT / "college.html", headers=NO_CACHE)


@app.get("/misreads", include_in_schema=False)
def misread_review():
    return FileResponse(FRONT / "misreads.html", headers=NO_CACHE)


@app.get("/questions", include_in_schema=False)
def question_bank():
    return FileResponse(FRONT / "questions.html", headers=NO_CACHE)


@app.get("/practice", include_in_schema=False)
def self_practice():
    # Mock exam, question maker, past papers and question bank: open to every student, no sign-in or code
    return FileResponse(FRONT / "practice.html", headers=NO_CACHE)


@app.get("/student", include_in_schema=False)
def student_portal():
    return FileResponse(FRONT / "student.html", headers=NO_CACHE)


@app.get("/teacher", include_in_schema=False)
@app.get("/teacher-login", include_in_schema=False)
@app.get("/teacher-register", include_in_schema=False)
def teacher_portal():
    return FileResponse(FRONT / "teacher.html", headers=NO_CACHE)


@app.get("/demo", include_in_schema=False)
def demo_centre():
    return FileResponse(FRONT / "demo.html", headers=NO_CACHE)


@app.get("/papers", include_in_schema=False)
def paper_archive():
    return FileResponse(FRONT / "question-bank" / "index.html", headers=NO_CACHE)


@app.get("/question-bank/pdfs/{paper_path:path}", include_in_schema=False)
def local_paper(paper_path: str):
    root = (FRONT / "question-bank" / "pdfs").resolve()
    file = (root / paper_path).resolve()
    if not file.is_relative_to(root) or file.suffix.lower() != ".pdf" or not file.is_file():
        raise HTTPException(404, "Paper unavailable")
    return FileResponse(file, media_type="application/pdf")


@app.get("/{name}", include_in_schema=False)
def front_file(name: str):
    # feat-*.js / feat-*.css: the optional features' screens (loaded by feat-common.js when switched on)
    if name not in FILES and not re.fullmatch(r"feat-[a-z]+\.(js|css)", name):
        raise HTTPException(404, "Not found")
    return FileResponse(FRONT / name, headers=NO_CACHE)


if __name__ == "__main__":
    import uvicorn
    from app import mathocr
    mathocr.warm_up()   # load the math-reading model now, so the first photo is not slow
    # HOST=0.0.0.0 lets a phone on the same Wi-Fi open it (for real-device testing); the default stays this PC only
    uvicorn.run(app, host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))
