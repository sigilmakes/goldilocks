from __future__ import annotations

from fastapi import FastAPI

from goldilocks import GoldilocksRecommendation, GoldilocksRequest, recommend

app = FastAPI(title="Goldilocks API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "goldilocks-api"}


@app.post("/v1/recommend", response_model=GoldilocksRecommendation)
def recommend_endpoint(request: GoldilocksRequest) -> GoldilocksRecommendation:
    return recommend(request)
