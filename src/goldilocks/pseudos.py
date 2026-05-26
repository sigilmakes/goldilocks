from __future__ import annotations

import json
import shutil
from pathlib import Path

from pymatgen.core import Composition, Structure


DEFAULT_DATA_ROOT = Path(__file__).resolve().parent / "data"


def default_pseudo_root() -> Path:
    return DEFAULT_DATA_ROOT / "pseudos"


def default_cutoff_root() -> Path:
    return DEFAULT_DATA_ROOT / "pseudo_cutoffs"


def select_pseudopotentials(
    structure: Structure,
    functional: str,
    mode: str,
    target_dir: Path | None = None,
    pseudo_root: Path | None = None,
) -> tuple[str, dict[str, str]]:
    """Select one SSSP pseudopotential file per element.

    This is a cleaned version of the old deterministic selection rule: choose
    the first pseudo file whose name starts with the element symbol from the
    matching functional/mode SSSP folder.
    """

    root = pseudo_root or default_pseudo_root()
    family_dir = _find_family_dir(root, functional, mode)
    elements = _structure_elements(structure)
    selected: dict[str, str] = {}

    for element in elements:
        pseudo_file = _find_element_pseudo(family_dir, element)
        selected[element] = pseudo_file.name
        if target_dir is not None:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pseudo_file, target_dir / pseudo_file.name)

    return family_dir.name, selected


def select_cutoffs(
    structure: Structure,
    functional: str,
    mode: str,
    cutoff_root: Path | None = None,
) -> dict[str, float]:
    root = cutoff_root or default_cutoff_root()
    cutoff_path = _find_cutoff_file(root, functional, mode)
    cutoffs = json.loads(cutoff_path.read_text())
    elements = _structure_elements(structure)

    missing = [element for element in elements if element not in cutoffs]
    if missing:
        raise ValueError(f"Missing cutoff data for element(s): {', '.join(missing)}")

    return {
        "max_ecutwfc": max(float(cutoffs[element]["cutoff_wfc"]) for element in elements),
        "max_ecutrho": max(float(cutoffs[element]["cutoff_rho"]) for element in elements),
    }


def _structure_elements(structure: Structure) -> list[str]:
    """Return sorted plain element symbols (e.g. 'Nd' not 'Nd3+')."""
    return sorted(str(el.symbol) for el in Composition(structure.composition).elements)


def _find_family_dir(root: Path, functional: str, mode: str) -> Path:
    if not root.exists():
        raise FileNotFoundError(f"Pseudopotential root does not exist: {root}")

    functional_l = functional.lower()
    mode_l = mode.lower()
    for child in sorted(root.iterdir()):
        if child.is_dir() and functional_l in child.name.lower() and mode_l in child.name.lower():
            return child
    raise FileNotFoundError(f"No pseudopotential family for functional={functional!r}, mode={mode!r}")


def _find_cutoff_file(root: Path, functional: str, mode: str) -> Path:
    if not root.exists():
        raise FileNotFoundError(f"Cutoff root does not exist: {root}")

    functional_l = functional.lower()
    mode_l = mode.lower()
    for child in sorted(root.iterdir()):
        if child.is_file() and functional_l in child.name.lower() and mode_l in child.name.lower():
            return child
    raise FileNotFoundError(f"No cutoff file for functional={functional!r}, mode={mode!r}")


def _find_element_pseudo(family_dir: Path, element: str) -> Path:
    element_l = element.lower()
    for pseudo_file in sorted(family_dir.iterdir()):
        name_l = pseudo_file.name.lower()
        if name_l.startswith(element_l) and _has_element_boundary(name_l, len(element_l)):
            return pseudo_file
    raise FileNotFoundError(f"No pseudopotential found for {element} in {family_dir}")


def _has_element_boundary(name: str, index: int) -> bool:
    return index >= len(name) or not name[index].isalpha()
