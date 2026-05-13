from __future__ import annotations

import tempfile
from pathlib import Path

from pymatgen.core import Structure

from goldilocks.schemas import StructureInput, StructureSummary


_FORMAT_SUFFIXES = {
    "cif": ".cif",
    "poscar": ".vasp",
    "vasp": ".vasp",
    "json": ".json",
}


def load_structure(input_spec: StructureInput) -> Structure:
    """Load a pymatgen structure from a Goldilocks structure input spec."""

    if input_spec.path:
        return Structure.from_file(input_spec.path)

    if input_spec.content is None:
        raise ValueError("structure.path or structure.content is required")

    suffix = _suffix_for(input_spec)
    with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False) as handle:
        handle.write(input_spec.content)
        temp_path = Path(handle.name)

    try:
        return Structure.from_file(str(temp_path))
    finally:
        temp_path.unlink(missing_ok=True)


def summarize_structure(structure: Structure) -> StructureSummary:
    composition = structure.composition
    return StructureSummary(
        formula=composition.alphabetical_formula,
        reduced_formula=composition.reduced_formula,
        nsites=len(structure.sites),
        elements=sorted(str(element) for element in composition.elements),
    )


def _suffix_for(input_spec: StructureInput) -> str:
    if input_spec.format:
        return _FORMAT_SUFFIXES.get(input_spec.format.lower(), f".{input_spec.format.lower()}")
    if input_spec.name:
        suffix = Path(input_spec.name).suffix
        if suffix:
            return suffix
    return ".cif"
