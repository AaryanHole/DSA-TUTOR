"""FastAPI application entry point for DSA Mentor AI."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS
from app.database import init_db
from app.routers import ai_health, chat, curriculum, progress, rag


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


init_db()

app = FastAPI(
    title="DSA Mentor AI API",
    version="1.0.0",
    description="Phase 1 curriculum, progress tracking, and RAG-ready document API for DSA Mentor AI.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(curriculum.router)
app.include_router(progress.router)
app.include_router(rag.router)
app.include_router(chat.router)
app.include_router(ai_health.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "DSA Mentor AI", "phase": 1}
