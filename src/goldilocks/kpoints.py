from __future__ import annotations

import math

import numpy as np
from pymatgen.core import Structure

from goldilocks.schemas import GenerationOptions, KPointRecommendation


DEFAULT_KSPACING = 0.25


def recommend_kpoints(structure: Structure, options: GenerationOptions) -> KPointRecommendation:
    """Recommend a Monkhorst-Pack grid.

    The first implementation is intentionally deterministic. The old RF/ALIGNN
    model will be reintroduced behind this interface, but the public contract
    should not depend on model-loading details.
    """

    spacing = options.kspacing or DEFAULT_KSPACING
    source = "explicit" if options.kspacing is not None else "heuristic"
    grid = kspacing_to_grid(structure, spacing)
    return KPointRecommendation(
        spacing=spacing,
        grid=grid,
        source=source,
        confidence_level=options.confidence_level if options.model != "heuristic" else None,
    )


def kspacing_to_grid(structure: Structure, spacing: float) -> tuple[int, int, int]:
    if spacing <= 0:
        raise ValueError("k-point spacing must be positive")

    reciprocal_vectors = structure.lattice.reciprocal_lattice.matrix
    norms = np.linalg.norm(reciprocal_vectors, axis=1)
    return tuple(max(1, int(math.ceil(norm / spacing))) for norm in norms)
