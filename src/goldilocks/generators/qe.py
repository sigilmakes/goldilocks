from __future__ import annotations

import tempfile
import warnings
from pathlib import Path

from ase.io.espresso import write_espresso_in
from pymatgen.core import Structure
from pymatgen.io.ase import AseAtomsAdaptor


def generate_qe_scf_input(
    structure: Structure,
    pseudos: dict[str, str],
    cutoffs: dict[str, float],
    kpoint_grid: tuple[int, int, int],
    pseudo_dir: str = "./pseudos",
) -> str:
    """Generate a Quantum ESPRESSO SCF input file.

    Disordered structures (partial occupancies) are resolved to an ordered
    approximation by selecting the highest-occupancy species at each site,
    with a warning emitted. QE itself cannot represent partial occupancies
    in a single SCF calculation.
    """

    if not structure.is_ordered:
        warnings.warn(
            "Structure has partial occupancies. "
            "QE does not support disordered sites in SCF; "
            "each site is resolved to its highest-occupancy species. "
            "Verify the resulting input before running.",
            stacklevel=2,
        )
        structure = _resolve_disorder(structure)

    atoms = AseAtomsAdaptor().get_atoms(structure)
    input_data = {
        "calculation": "scf",
        "restart_mode": "from_scratch",
        "tprnfor": True,
        "tstress": True,
        "etot_conv_thr": 1e-5,
        "forc_conv_thr": 1e-4,
        "ecutwfc": int(cutoffs["max_ecutwfc"]),
        "ecutrho": int(cutoffs["max_ecutrho"]),
        "occupations": "smearing",
        "degauss": 0.01,
        "smearing": "cold",
        "conv_thr": 1e-10,
        "electron_maxstep": 80,
        "mixing_mode": "plain",
        "mixing_beta": 0.4,
    }

    with tempfile.NamedTemporaryFile("w+", suffix=".in", delete=False) as handle:
        path = Path(handle.name)

    try:
        write_espresso_in(
            str(path),
            atoms,
            input_data=input_data,
            pseudopotentials=pseudos,
            kpts=[*kpoint_grid, 0, 0, 0],
            format="espresso-in",
        )
        content = path.read_text()
    finally:
        path.unlink(missing_ok=True)

    return _inject_pseudo_dir(content, pseudo_dir)


def _inject_pseudo_dir(content: str, pseudo_dir: str) -> str:
    lines = content.splitlines()
    output: list[str] = []
    injected = False
    for line in lines:
        output.append(line)
        if not injected and "&CONTROL" in line:
            output.append(f"   {'pseudo_dir':16} = '{pseudo_dir}'")
            injected = True
    return "\n".join(output) + "\n"


def _resolve_disorder(structure: Structure) -> Structure:
    """Return an ordered copy by selecting the highest-occupancy species at each site."""
    ordered = structure.copy()
    ordered.remove_species([])  # no-op to trigger internal cleanup
    for i, site in enumerate(ordered):
        if not site.is_ordered:
            dominant = max(site.species, key=site.species.get)  # type: ignore[arg-type]
            ordered[i] = dominant
    return ordered
