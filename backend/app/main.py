"""Mindly Multimodal Behavioral Intelligence Platform — FastAPI app.

Runs fully in local mock mode by default (no API keys, no camera, no watch).
On startup it auto-seeds the demo dataset if the database is empty.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db.database import Base, SessionLocal, engine
from .routes import analysis, cohort, raw, review, students, upload
from .taxonomy import (
    ASSESSMENT_DOMAINS,
    ASSESSMENT_SUBDOMAINS,
    DOMAIN_LABELS,
    DOMAINS,
    EVENT_TYPES,
    MODALITIES,
    NOT_DIAGNOSTIC_NOTE,
    OBSERVATION_CATEGORIES,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    if settings.auto_seed:
        from .db.seed import seed_if_empty

        db = SessionLocal()
        try:
            seed_if_empty(db)
        finally:
            db.close()
    yield


app = FastAPI(
    title="Mindly Multimodal Behavioral Intelligence Platform",
    version="0.1.0",
    description=(
        "Wearable-enhanced behavioral pattern analysis and adaptive-functioning context "
        "tracking prototype for autism care, special education, and therapy. "
        "NOT a diagnostic tool. Human-in-the-loop, decision-support only."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(students.router)
app.include_router(analysis.router)
app.include_router(cohort.router)
app.include_router(review.router)
app.include_router(raw.router)


@app.get("/", tags=["meta"])
def root():
    return {
        "name": "Mindly Multimodal Behavioral Intelligence Platform",
        "status": "ok",
        "mode": "mock" if settings.mock_mode else "live",
        "providers": {
            "stt": settings.stt_provider, "llm": settings.llm_provider,
            "pose": settings.pose_provider, "hands": settings.hands_provider,
            "audio": settings.audio_provider,
        },
        "disclaimer": NOT_DIAGNOSTIC_NOTE,
        "docs": "/docs",
    }


@app.get("/api/health", tags=["meta"])
def health():
    return {"ok": True, "mode": "mock" if settings.mock_mode else "live"}


@app.get("/api/meta/taxonomy", tags=["meta"])
def taxonomy():
    """Expose the shared vocabulary so the frontend can label consistently."""
    return {
        "domains": DOMAINS,
        "domain_labels": DOMAIN_LABELS,
        "modalities": MODALITIES,
        "event_types": {k: v for k, v in EVENT_TYPES.items()},
        "assessment_domains": ASSESSMENT_DOMAINS,
        "assessment_subdomains": ASSESSMENT_SUBDOMAINS,
        "observation_categories": sorted(OBSERVATION_CATEGORIES),
    }
