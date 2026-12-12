import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import llm
from .config import settings
from .db import Base, engine
from .campus_models import upgrade_schema
from .routers import account, ask, check, math, plan, practice, report
from .routers import campus

logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    upgrade_schema(engine)
    yield


app = FastAPI(title="Bondhu API", version="0.1.0", lifespan=lifespan,
              description="Backend for Bondhu, a Bangla-first study friend for class 9 to 12 students.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])
for r in (account, check, plan, practice, ask, math, report, campus):
    app.include_router(r.router)


@app.get("/health", tags=["meta"])
def health():
    return {"ok": True, "ai_provider": settings.llm_provider if llm.enabled() else "none"}
