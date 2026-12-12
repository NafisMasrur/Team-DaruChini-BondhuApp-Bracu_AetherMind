"""Run the Bondhu API and the prototype frontend together on this computer (one address, no CORS).

    .venv\\Scripts\\python.exe run_local.py      ->  http://127.0.0.1:8000  (app)   /docs  (API)

Only for local use: SQLite, no AI key. The frontend files are read from the folder above this one.
"""
import os
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///./bondhu.db")
os.environ.setdefault("LLM_PROVIDER", "none")
os.environ.setdefault("GEMINI_API_KEY", "")
# keep the last pasted photo (one file, overwritten) so a misread can be reproduced exactly
os.environ.setdefault("BONDHU_KEEP_LAST_PHOTO", str(Path(__file__).resolve().parent / "debug"))

from fastapi import HTTPException  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from app.main import app  # noqa: E402

NO_CACHE = {"Cache-Control": "no-cache"}  # the browser checks for a newer app.js on every load
FRONT = Path(__file__).resolve().parent.parent
FILES = {"index.html", "app.js", "styles.css", "fonts.css", "bondhu-engine.js", "intro.js", "intro.css", "bondhu-hero.jpg", "bondhu-logo.png",
         "videos.js", "related-videos.js", "sims.html", "sims.js", "sims.css",
         "practice-bank.js", "practice-picker.js", "practice-picker.css", "campus.html",
         "student.html", "student.js", "college.html", "college.js", "portal.css", "portal-common.js",
         "questions.html", "question-maker.js", "question-maker.css", "topic-sets.js"}

app.mount("/fonts", StaticFiles(directory=FRONT / "fonts"), name="fonts")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONT / "index.html", headers=NO_CACHE)


@app.get("/college", include_in_schema=False)
def college_portal():
    return FileResponse(FRONT / "college.html", headers=NO_CACHE)


@app.get("/questions", include_in_schema=False)
def question_bank():
    return FileResponse(FRONT / "questions.html", headers=NO_CACHE)


@app.get("/student", include_in_schema=False)
def student_portal():
    return FileResponse(FRONT / "student.html", headers=NO_CACHE)


@app.get("/{name}", include_in_schema=False)
def front_file(name: str):
    if name not in FILES:
        raise HTTPException(404, "Not found")
    return FileResponse(FRONT / name, headers=NO_CACHE)


if __name__ == "__main__":
    import uvicorn
    from app import mathocr
    mathocr.warm_up()   # load the math-reading model now, so the first photo is not slow
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
