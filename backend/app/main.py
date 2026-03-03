from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from app.routes.extract import router as extract_router
from app.routes.jobs import router as jobs_router
from app.routes.ledgers import router as ledgers_router
from app.routes.receipts import router as receipts_router
from app.routes.schemas import router as schemas_router

UPLOAD_ROOT = Path(__file__).resolve().parent / "storage" / "uploads"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

app = FastAPI(
    title="LLM OCR API",
    version="0.1.0",
    description="One-call LLM OCR extraction API powered by GPT-5.2 structured outputs.",
)

origins = [o.strip() for o in os.getenv("FRONTEND_ORIGIN", "http://localhost:3000").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(extract_router)
app.include_router(jobs_router)
app.include_router(ledgers_router)
app.include_router(receipts_router)
app.include_router(schemas_router)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.mount("/uploads", StaticFiles(directory=str(UPLOAD_ROOT)), name="uploads")
