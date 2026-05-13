from __future__ import annotations

from pathlib import Path

from pymatgen.core import Structure

from goldilocks.bundles import write_bundle
from goldilocks.generators.qe import generate_qe_scf_input
from goldilocks.kpoints import recommend_kpoints
from goldilocks.pseudos import select_cutoffs, select_pseudopotentials
from goldilocks.schemas import (
    CutoffRecommendation,
    GoldilocksGenerateResponse,
    GoldilocksRecommendation,
    GoldilocksRequest,
)
from goldilocks.structures import load_structure, summarize_structure


def recommend(request: GoldilocksRequest) -> GoldilocksRecommendation:
    """Return structured DFT setup advice for a Goldilocks request."""

    structure = load_structure(request.structure)
    return _recommend_for_structure(request, structure)


def generate(request: GoldilocksRequest, output_dir: str | Path) -> GoldilocksGenerateResponse:
    """Generate an output bundle for a Goldilocks request."""

    structure = load_structure(request.structure)
    output_path = Path(output_dir)
    pseudo_dir = output_path / "pseudos"
    recommendation = _recommend_for_structure(request, structure, target_pseudo_dir=pseudo_dir)

    if recommendation.code != "quantum_espresso" or recommendation.task != "scf":
        raise ValueError("Only Quantum ESPRESSO SCF generation is supported in the current MVP.")

    qe_input = generate_qe_scf_input(
        structure=structure,
        pseudos=recommendation.pseudopotentials,
        cutoffs={
            "max_ecutwfc": recommendation.cutoffs.ecutwfc or 0,
            "max_ecutrho": recommendation.cutoffs.ecutrho or 0,
        },
        kpoint_grid=recommendation.kpoints.grid,
        pseudo_dir="./pseudos",
    )

    return write_bundle(
        output_path,
        recommendation,
        {"inputs/qe.in": qe_input},
    )


def _recommend_for_structure(
    request: GoldilocksRequest,
    structure: Structure,
    target_pseudo_dir: Path | None = None,
) -> GoldilocksRecommendation:
    summary = summarize_structure(structure)
    kpoints = recommend_kpoints(structure, request.options)
    calculation = request.calculation
    warnings: list[str] = []

    if calculation.code != "quantum_espresso":
        warnings.append("Only Quantum ESPRESSO is supported in the current MVP.")
    if calculation.task != "scf":
        warnings.append("Only SCF single-point setup is supported in the current MVP.")

    pseudo_family: str | None = None
    pseudos: dict[str, str] = {}
    cutoffs = CutoffRecommendation()

    try:
        pseudo_family, pseudos = select_pseudopotentials(
            structure,
            calculation.functional,
            calculation.pseudopotential_mode,
            target_dir=target_pseudo_dir,
        )
        cutoff_values = select_cutoffs(
            structure,
            calculation.functional,
            calculation.pseudopotential_mode,
        )
        cutoffs = CutoffRecommendation(
            ecutwfc=cutoff_values["max_ecutwfc"],
            ecutrho=cutoff_values["max_ecutrho"],
            source="SSSP cutoff table",
        )
    except (FileNotFoundError, ValueError) as exc:
        warnings.append(str(exc))

    explanation = (
        f"Prepared {calculation.code} {calculation.task} advice for "
        f"{summary.reduced_formula}. The current k-point recommendation uses "
        f"a {kpoints.source} spacing of {kpoints.spacing:.3f} Å⁻¹, giving "
        f"a {kpoints.grid[0]}×{kpoints.grid[1]}×{kpoints.grid[2]} grid."
    )
    if pseudo_family:
        explanation += f" Pseudopotentials are selected from {pseudo_family}."
    if cutoffs.ecutwfc is not None and cutoffs.ecutrho is not None:
        explanation += f" Cutoffs are {cutoffs.ecutwfc:g}/{cutoffs.ecutrho:g} Ry for wavefunction/density."

    return GoldilocksRecommendation(
        structure=summary,
        code=calculation.code,
        task=calculation.task,
        functional=calculation.functional,
        pseudopotential_mode=calculation.pseudopotential_mode,
        kpoints=kpoints,
        pseudo_family=pseudo_family,
        pseudopotentials=pseudos,
        cutoffs=cutoffs,
        warnings=warnings,
        explanation=explanation,
        provenance={
            "goldilocks_component": "core",
            "kpoint_method": kpoints.source,
        },
    )
