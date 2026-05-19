"""Goldilocks DFT input recommendation backend."""

from goldilocks.core import generate, recommend
from goldilocks.schemas import (
    CalculationSpec,
    CutoffRecommendation,
    GeneratedFile,
    GenerationOptions,
    GoldilocksGenerateResponse,
    GoldilocksRecommendation,
    GoldilocksRequest,
    KPointRecommendation,
    StructureInput,
)

__all__ = [
    # High-level API
    "generate",
    "recommend",
    # Schemas (for power users and the HTTP API)
    "CalculationSpec",
    "CutoffRecommendation",
    "GeneratedFile",
    "GenerationOptions",
    "GoldilocksGenerateResponse",
    "GoldilocksRecommendation",
    "GoldilocksRequest",
    "KPointRecommendation",
    "StructureInput",
]

__all__ = [
    "CalculationSpec",
    "CutoffRecommendation",
    "GeneratedFile",
    "GenerationOptions",
    "GoldilocksGenerateResponse",
    "GoldilocksRecommendation",
    "GoldilocksRequest",
    "KPointRecommendation",
    "StructureInput",
    "generate",
    "recommend",
]
