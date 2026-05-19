from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class StructureInput(BaseModel):
    """Structure supplied either by path or inline text content."""

    path: str | None = None
    content: str | None = None
    format: str | None = None
    name: str | None = None

    @model_validator(mode="after")
    def require_path_or_content(self) -> "StructureInput":
        if not self.path and not self.content:
            raise ValueError("structure.path or structure.content is required")
        return self


class CalculationSpec(BaseModel):
    """User intent for the DFT calculation Goldilocks should prepare."""

    code: Literal["quantum_espresso"] = "quantum_espresso"
    task: Literal["scf"] = "scf"
    functional: str = "PBEsol"
    pseudopotential_mode: Literal["efficiency", "precision"] = "efficiency"


class GenerationOptions(BaseModel):
    """Recommendation knobs that do not change the physical calculation intent."""

    kspacing: float | None = Field(
        default=None,
        description="Explicit k-point spacing in inverse angstrom. Uses heuristic default when omitted.",
    )
    kspacing_source: Literal["heuristic", "explicit", "ml"] = "heuristic"
    confidence_level: float = 0.95
    model: Literal["heuristic", "RF", "ALIGNN"] = "heuristic"


class GoldilocksRequest(BaseModel):
    """Canonical request shared by CLI, API, notebooks, MCP, and future GUIs."""

    structure: StructureInput
    calculation: CalculationSpec = Field(default_factory=CalculationSpec)
    options: GenerationOptions = Field(default_factory=GenerationOptions)
    metadata: dict[str, Any] = Field(default_factory=dict)


class StructureSummary(BaseModel):
    formula: str
    reduced_formula: str
    nsites: int
    elements: list[str]


class KPointRecommendation(BaseModel):
    spacing: float
    grid: tuple[int, int, int]
    source: str
    confidence_level: float | None = None
    lower_bound: float | None = None
    upper_bound: float | None = None


class CutoffRecommendation(BaseModel):
    ecutwfc: float | None = None
    ecutrho: float | None = None
    source: str = "not_selected"


class GoldilocksRecommendation(BaseModel):
    structure: StructureSummary
    code: str
    task: str
    functional: str
    pseudopotential_mode: str
    kpoints: KPointRecommendation
    pseudo_family: str | None = None
    pseudopotentials: dict[str, str] = Field(default_factory=dict)
    cutoffs: CutoffRecommendation = Field(default_factory=CutoffRecommendation)
    warnings: list[str] = Field(default_factory=list)
    explanation: str
    provenance: dict[str, str] = Field(default_factory=dict)


class GeneratedFile(BaseModel):
    path: str
    role: str
    content: str | None = None


class GoldilocksGenerateResponse(BaseModel):
    recommendation: GoldilocksRecommendation
    files: list[GeneratedFile]
    output_dir: str
