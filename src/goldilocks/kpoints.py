from __future__ import annotations

import math

import numpy as np
from pymatgen.core import Structure

from goldilocks.schemas import GenerationOptions, KPointRecommendation


DEFAULT_KSPACING = 0.25


def recommend_kpoints(structure: Structure, options: GenerationOptions) -> KPointRecommendation:
    """Recommend a Monkhorst-Pack grid.

    `heuristic` is deterministic and dependency-light. `RF` and `ALIGNN` use the
    legacy Goldilocks ML models behind the same public contract. For ML models,
    the conservative lower confidence bound is used to build the grid.
    """

    if options.kspacing is not None:
        grid = kspacing_to_grid(structure, options.kspacing)
        return KPointRecommendation(
            spacing=options.kspacing,
            grid=grid,
            source="explicit",
            confidence_level=None,
        )

    if options.model in {"RF", "ALIGNN"}:
        return _recommend_ml_kpoints(structure, options)

    spacing = DEFAULT_KSPACING
    grid = kspacing_to_grid(structure, spacing)
    return KPointRecommendation(
        spacing=spacing,
        grid=grid,
        source="heuristic",
        confidence_level=None,
    )


def kspacing_to_grid(structure: Structure, spacing: float) -> tuple[int, int, int]:
    if spacing <= 0:
        raise ValueError("k-point spacing must be positive")

    reciprocal_vectors = structure.lattice.reciprocal_lattice.matrix
    norms = np.linalg.norm(reciprocal_vectors, axis=1)
    return tuple(max(1, int(math.ceil(norm / spacing))) for norm in norms)


def _recommend_ml_kpoints(structure: Structure, options: GenerationOptions) -> KPointRecommendation:
    try:
        from goldilocks.predictors.kspacing_model import predict_kspacing
    except ImportError as exc:
        raise RuntimeError(
            "ML k-point prediction requires the 'ml' optional dependencies. "
            "Install with `uv sync --extra ml` or use options.model: heuristic."
        ) from exc

    spacing, upper, lower = predict_kspacing(
        structure,
        model_name=options.model,
        confidence_level=options.confidence_level,
    )
    grid_spacing = lower if lower > 0 else spacing
    return KPointRecommendation(
        spacing=float(spacing),
        lower_bound=float(lower),
        upper_bound=float(upper),
        grid=kspacing_to_grid(structure, float(grid_spacing)),
        source=f"ml:{options.model}",
        confidence_level=options.confidence_level,
    )
