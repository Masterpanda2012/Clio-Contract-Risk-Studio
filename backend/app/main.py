from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.analyzer import analyze_contract
from app.models import AnalyzeRequest, AnalyzeResponse, DemoContract

app = FastAPI(title="Contract Risk Studio", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_DATA = Path(__file__).resolve().parent.parent / "data"


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/demos", response_model=list[DemoContract])
def demos() -> list[DemoContract]:
    with (_DATA / "demo_contracts.json").open(encoding="utf-8") as f:
        raw = json.load(f)
    return [DemoContract(**row) for row in raw]


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(body: AnalyzeRequest) -> AnalyzeResponse:
    return analyze_contract(body)
