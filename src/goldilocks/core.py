from __future__ import annotations

from goldilocks.kpoints import recommend_kpoints
from goldilocks.schemas import GoldilocksRecommendation, GoldilocksRequest
from goldilocks.structures import load_structure, summarize_structure


def recommend(request: GoldilocksRequest) -> GoldilocksRecommendation:
    """Return structured DFT setup advice for a Goldilocks request."""

    structure = load_structure(request.structure)
    summary = summarize_structure(structure)
    kpoints = recommend_kpoints(structure, request.options)

    calculation = request.calculation
    warnings: list[str] = []

    if calculation.code != "quantum_espresso":
        warnings.append("Only Quantum ESPRESSO is supported in the current MVP.")
    if calculation.task != "scf":
        warnings.append("Only SCF single-point setup is supported in the current MVP.")

    explanation = (
        f"Prepared {calculation.code} {calculation.task} advice for "
        f"{summary.reduced_formula}. The current k-point recommendation uses "
        f"a {kpoints.source} spacing of {kpoints.spacing:.3f} Å⁻¹, giving "
        f"a {kpoints.grid[0]}×{kpoints.grid[1]}×{kpoints.grid[2]} grid."
    )

    return GoldilocksRecommendation(
        structure=summary,
        code=calculation.code,
        task=calculation.task,
        functional=calculation.functional,
        pseudopotential_mode=calculation.pseudopotential_mode,
        kpoints=kpoints,
        warnings=warnings,
        explanation=explanation,
        provenance={
            "goldilocks_component": "core",
            "kpoint_method": kpoints.source,
        },
    )
