from __future__ import annotations

from pathlib import Path

import yaml
from pymatgen.core import Structure

from goldilocks import GoldilocksRequest, recommend
from goldilocks.cli.main import main


def sample_structure() -> Structure:
    lattice = [[5, 0, 0], [0, 5, 0], [0, 0, 5]]
    species = ["Si", "O", "O"]
    coords = [[0, 0, 0], [0.5, 0.5, 0.5], [0.5, 0.5, 0]]
    return Structure(lattice=lattice, species=species, coords=coords)


def test_recommend_from_structure_path(tmp_path: Path):
    structure_path = tmp_path / "sio2.cif"
    structure_path.write_text(sample_structure().to(fmt="cif"))

    request = GoldilocksRequest.model_validate({"structure": {"path": str(structure_path)}})
    response = recommend(request)

    assert response.structure.reduced_formula == "SiO2"
    assert response.code == "quantum_espresso"
    assert response.task == "scf"
    assert response.kpoints.grid == (6, 6, 6)
    assert response.kpoints.source == "heuristic"


def test_cli_recommend_yaml(tmp_path: Path, capsys):
    structure_path = tmp_path / "sio2.cif"
    config_path = tmp_path / "goldilocks.yaml"
    structure_path.write_text(sample_structure().to(fmt="cif"))
    config_path.write_text(yaml.safe_dump({"structure": {"path": str(structure_path)}}))

    exit_code = main(["recommend", str(config_path)])

    assert exit_code == 0
    assert "SiO2" in capsys.readouterr().out
