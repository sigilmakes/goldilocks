from __future__ import annotations

import json
from pathlib import Path

from goldilocks.schemas import GeneratedFile, GoldilocksGenerateResponse, GoldilocksRecommendation


def write_bundle(
    output_dir: Path,
    recommendation: GoldilocksRecommendation,
    files: dict[str, str],
) -> GoldilocksGenerateResponse:
    output_dir.mkdir(parents=True, exist_ok=True)

    generated_files: list[GeneratedFile] = []
    for relative_path, content in files.items():
        target = output_dir / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
        generated_files.append(GeneratedFile(path=relative_path, role="input", content=content))

    manifest = {
        "recommendation": recommendation.model_dump(mode="json"),
        "files": [file.model_dump() for file in generated_files],
    }
    manifest_content = json.dumps(manifest, indent=2)
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(manifest_content)
    generated_files.append(GeneratedFile(path="manifest.json", role="manifest", content=manifest_content))

    explanation_content = _explanation_markdown(recommendation)
    explanation_path = output_dir / "explanation.md"
    explanation_path.write_text(explanation_content)
    generated_files.append(GeneratedFile(path="explanation.md", role="explanation", content=explanation_content))

    return GoldilocksGenerateResponse(
        recommendation=recommendation,
        files=generated_files,
        output_dir=str(output_dir),
    )


def _explanation_markdown(recommendation: GoldilocksRecommendation) -> str:
    warnings = "\n".join(f"- {warning}" for warning in recommendation.warnings) or "None."
    return f"""# Goldilocks recommendation

{recommendation.explanation}

## Structure

- Formula: {recommendation.structure.reduced_formula}
- Sites: {recommendation.structure.nsites}
- Elements: {', '.join(recommendation.structure.elements)}

## DFT setup

- Code: {recommendation.code}
- Task: {recommendation.task}
- Functional: {recommendation.functional}
- Pseudopotential mode: {recommendation.pseudopotential_mode}
- K-point grid: {recommendation.kpoints.grid[0]} {recommendation.kpoints.grid[1]} {recommendation.kpoints.grid[2]}
- K-point spacing: {recommendation.kpoints.spacing:.3f} Å⁻¹

## Warnings

{warnings}
"""
