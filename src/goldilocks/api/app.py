from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI

from goldilocks import (
    GoldilocksGenerateResponse,
    GoldilocksRecommendation,
    GoldilocksRequest,
    generate,
    recommend,
)

app = FastAPI(title="Goldilocks API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "goldilocks-api"}


@app.post("/v1/recommend", response_model=GoldilocksRecommendation)
def recommend_endpoint(request: GoldilocksRequest) -> GoldilocksRecommendation:
    return recommend(request)


@app.post("/v1/generate", response_model=GoldilocksGenerateResponse)
def generate_endpoint(request: GoldilocksRequest) -> GoldilocksGenerateResponse:
    output_dir = Path(tempfile.mkdtemp(prefix="goldilocks-bundle-"))
    return generate(request, output_dir)
