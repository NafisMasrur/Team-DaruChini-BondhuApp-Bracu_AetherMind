import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import features, llm, teacher_models  # noqa: F401
from .config import settings
from .db import Base, engine
from .campus_models import upgrade_schema
from .routers import operations, account, ask, check, math, plan, practice, report
from .routers import academic, alerts, campus, demo, misread, teacher_auth, teacher_support, teacher_work, tutor, passport

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)  # also creates the optional features' own tables (never alters old ones)
    upgrade_schema(engine)
    features.startup(engine)
    yield


app = FastAPI(title="Bondhu API", version="0.1.0", lifespan=lifespan,
              description="Backend for Bondhu, a Bangla-first study friend for class 9 to 12 students.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])
for r in (account, check, plan, practice, ask, math, report, campus, academic, alerts, misread, teacher_auth, teacher_work, teacher_support, demo, tutor, passport):
    app.include_router(r.router)
app.include_router(academic.notes_router)
app.include_router(operations.router)
# Optional features (spaced review, XP, heatmap, custom exam): mounted if their module exists,
# answering only while their FEATURE_<NAME> switch is on.
for _mod in features.installed().values():
    for _r in getattr(_mod, "routers", [getattr(_mod, "router", None)]):
        if _r is not None:
            app.include_router(_r)


@app.get("/features", tags=["meta"])
def feature_status():
    """Which optional features are installed and switched on (the app hides the rest)."""
    return features.status()


@app.get("/health", tags=["meta"])
def health():
    from .ai_config import ai_config
    return {
        "ok": True,
        **llm.provider_status(),
        "ai_helper": ai_config.enabled,
        "ai_model": ai_config.model if ai_config.enabled else None,
    }
