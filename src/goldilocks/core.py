from __future__ import annotations

from pathlib import Path
from typing import overload

from pymatgen.core import Structure

from goldilocks.bundles import write_bundle
from goldilocks.generators.qe import generate_qe_scf_input
from goldilocks.kpoints import recommend_kpoints
from goldilocks.pseudos import select_cutoffs, select_pseudopotentials
from goldilocks.schemas import (
    CalculationSpec,
    CutoffRecommendation,
    GeneratedFile,
    GoldilocksGenerateResponse,
    GoldilocksRecommendation,
    GoldilocksRequest,
    GoldilocksRequest as _GoldilocksRequest,
    GenerationOptions,
    StructureInput,
)
from goldilocks.structures import load_structure, summarize_structure


# ---------------------------------------------------------------------------
# Ergonomic public API — users pass a path or raw content, not a Pydantic model
# ---------------------------------------------------------------------------


@overload
def recommend(
    structure: str | Path,
    *,
    functional: str = ...,  # noqa: ARG001
    pseudopotential_mode: str = ...,  # noqa: ARG001
    model: str = ...,  # noqa: ARG001
    kspacing: float | None = ...,  # noqa: ARG001
    metadata: dict[str, object] | None = ...,  # noqa: ARG001
) -> GoldilocksRecommendation: ...


@overload
def recommend(
    structure: str | Path | None = None,
    *,
    content: str,
    format: str | None = None,  # noqa: A002
    functional: str = ...,  # noqa: ARG001
    pseudopotential_mode: str = ...,  # noqa: ARG001
    model: str = ...,  # noqa: ARG001
    kspacing: float | None = ...,  # noqa: ARG001
    metadata: dict[str, object] | None = ...,  # noqa: ARG001
) -> GoldilocksRecommendation: ...


@overload
def recommend(
    structure: _GoldilocksRequest,
) -> GoldilocksRecommendation: ...


def recommend(
    structure: str | Path | _GoldilocksRequest | None = None,
    *,
    content: str | None = None,
    format: str | None = None,  # noqa: A002
    functional: str = "PBEsol",
    pseudopotential_mode: str = "efficiency",
    model: str = "heuristic",
    kspacing: float | None = None,
    metadata: dict[str, object] | None = None,
) -> GoldilocksRecommendation:
    """Recommend DFT input parameters for a crystal structure.

    The simplest call is ``recommend("Si.cif")`` — everything else defaults
    to Quantum ESPRESSO SCF with PBEsol/efficiency.

    Args:
        structure: Path to a structure file (CIF, POSCAR, JSON, etc.),
            or a fully-formed :class:`GoldilocksRequest` for power users.
        content: Raw structure content (used with *format* when no path).
        format: Structure file format (cif, poscar, vasp, json). Inferred
            from the file extension when *structure* is a path.
        functional: Exchange-correlation functional (e.g. ``PBEsol``, ``PBE``).
        pseudopotential_mode: ``"efficiency"`` or ``"precision"`` SSSP set.
        model: K-point spacing model — ``"heuristic"`` (default), ``"RF``,
            or ``"ALIGNN"`` (requires ``uv sync --extra ml``).
        kspacing: Explicit k-point spacing in Å⁻¹. Overrides *model*.
        metadata: Free-form dict passed through to the response.

    Returns:
        :class:`GoldilocksRecommendation` with k-point grid, pseudopotentials,
        and cutoff values.

    Examples:
        >>> recommend("Si.cif")                                    # doctest: +SKIP
        >>> recommend("Si.cif", functional="HSE06")                # doctest: +SKIP
        >>> recommend(content=cif_text, format="cif")              # doctest: +SKIP
        >>> recommend(GoldilocksRequest(...))  # full control        # doctest: +SKIP
    """

    # --- Build a GoldilocksRequest from ergonomic inputs -----------------
    if isinstance(structure, _GoldilocksRequest):
        # Power-user path: pass the request through as-is
        request = structure
    else:
        # Convert path or content to a StructureInput, then wrap everything
        if content is not None:
            struct_input = StructureInput(content=content, format=format)
        else:
            struct_input = StructureInput(path=str(structure) if structure is not None else None, format=format)

        request = _GoldilocksRequest(
            structure=struct_input,
            calculation=CalculationSpec(
                code="quantum_espresso",
                task="scf",
                functional=functional,
                pseudopotential_mode=pseudopotential_mode,
            ),
            options=GenerationOptions(model=model, kspacing=kspacing),
            metadata=metadata or {},
        )

    return _recommend_for_structure(request, load_structure(request.structure))


# ---------------------------------------------------------------------------
# Ergonomic generate API
# ---------------------------------------------------------------------------


@overload
def generate(
    structure: str | Path,
    out: str | Path,
    *,
    functional: str = ...,  # noqa: ARG001
    pseudopotential_mode: str = ...,  # noqa: ARG001
    model: str = ...,  # noqa: ARG001
    kspacing: float | None = ...,  # noqa: ARG001
) -> GoldilocksGenerateResponse: ...


@overload
def generate(
    structure: str | Path | None = None,
    out: str | Path = ...,  # noqa: ARG001
    *,
    content: str,
    format: str | None = None,  # noqa: A002
    functional: str = ...,  # noqa: ARG001
    pseudopotential_mode: str = ...,  # noqa: ARG001
    model: str = ...,  # noqa: ARG001
    kspacing: float | None = ...,  # noqa: ARG001
) -> GoldilocksGenerateResponse: ...


@overload
def generate(
    structure: _GoldilocksRequest,
    output_dir: str | Path,
) -> GoldilocksGenerateResponse: ...


def generate(
    structure: str | Path | _GoldilocksRequest | None = None,
    output_dir: str | Path | None = None,
    *,
    out: str | Path | None = None,
    content: str | None = None,
    format: str | None = None,  # noqa: A002
    functional: str = "PBEsol",
    pseudopotential_mode: str = "efficiency",
    model: str = "heuristic",
    kspacing: float | None = None,
) -> GoldilocksGenerateResponse:
    """Generate a DFT input bundle for a crystal structure.

    The simplest call is ``generate("Si.cif", out="run/")`` — everything
    else defaults to Quantum ESPRESSO SCF with PBEsol/efficiency.

    Args:
        structure: Path to a structure file, or a fully-formed
            :class:`GoldilocksRequest` for power users.
        out: / output_dir: Output directory for the generated bundle.
        content: Raw structure content (used with *format* when no path).
        format: Structure file format. Inferred from extension for paths.
        functional: Exchange-correlation functional.
        pseudopotential_mode: SSSP set — ``"efficiency"`` or ``"precision"``.
        model: K-point model — ``"heuristic"``, ``"RF"``, or ``"ALIGNN"``.
        kspacing: Explicit k-point spacing in Å⁻¹.

    Returns:
        :class:`GoldilocksGenerateResponse` with files, manifest, and metadata.

    Examples:
        >>> generate("Si.cif", out="run/")                    # doctest: +SKIP
        >>> generate("Si.cif", out="run/", functional="PBE")  # doctest: +SKIP
    """

    target_dir: str | Path
    if output_dir is not None:
        target_dir = output_dir
    elif out is not None:
        target_dir = out
    else:
        raise TypeError("generate() missing required positional argument: 'out'")

    # --- Build a GoldilocksRequest from ergonomic inputs -----------------
    if isinstance(structure, _GoldilocksRequest):
        request = structure
    else:
        if content is not None:
            struct_input = StructureInput(content=content, format=format)
        else:
            struct_input = StructureInput(path=str(structure) if structure is not None else None, format=format)

        request = _GoldilocksRequest(
            structure=struct_input,
            calculation=CalculationSpec(
                code="quantum_espresso",
                task="scf",
                functional=functional,
                pseudopotential_mode=pseudopotential_mode,
            ),
            options=GenerationOptions(model=model, kspacing=kspacing),
        )

    # --- Existing generate logic -----------------------------------------
    structure_obj = load_structure(request.structure)
    output_path = Path(target_dir)
    pseudo_dir = output_path / "pseudos"
    recommendation = _recommend_for_structure(request, structure_obj, target_pseudo_dir=pseudo_dir)

    if recommendation.code != "quantum_espresso" or recommendation.task != "scf":
        raise ValueError("Only Quantum ESPRESSO SCF generation is supported in the current MVP.")

    qe_input = generate_qe_scf_input(
        structure=structure_obj,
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
