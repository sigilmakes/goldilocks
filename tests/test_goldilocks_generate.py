from __future__ import annotations

from pathlib import Path

import yaml
from pymatgen.core import Structure

from goldilocks import GoldilocksRequest, generate
from goldilocks.cli.main import main


def sample_structure() -> Structure:
    lattice = [[5, 0, 0], [0, 5, 0], [0, 0, 5]]
    species = ["Si", "O", "O"]
    coords = [[0, 0, 0], [0.5, 0.5, 0.5], [0.5, 0.5, 0]]
    return Structure(lattice=lattice, species=species, coords=coords)


def write_request(tmp_path: Path) -> tuple[Path, GoldilocksRequest]:
    structure_path = tmp_path / "sio2.cif"
    structure_path.write_text(sample_structure().to(fmt="cif"))
    config = {
        "structure": {"path": str(structure_path)},
        "calculation": {
            "code": "quantum_espresso",
            "task": "scf",
            "functional": "PBEsol",
            "pseudopotential_mode": "efficiency",
        },
    }
    config_path = tmp_path / "goldilocks.yaml"
    config_path.write_text(yaml.safe_dump(config))
    return config_path, GoldilocksRequest.model_validate(config)


def test_generate_qe_bundle(tmp_path: Path):
    _, request = write_request(tmp_path)
    response = generate(request, tmp_path / "run")

    assert (tmp_path / "run" / "inputs" / "qe.in").exists()
    assert (tmp_path / "run" / "manifest.json").exists()
    assert (tmp_path / "run" / "explanation.md").exists()
    assert response.recommendation.pseudopotentials
    assert response.recommendation.cutoffs.ecutwfc is not None


def test_cli_generate_yaml(tmp_path: Path):
    config_path, _ = write_request(tmp_path)
    output_dir = tmp_path / "cli-run"

    exit_code = main(["generate", str(config_path), "--out", str(output_dir)])

    assert exit_code == 0
    assert (output_dir / "inputs" / "qe.in").exists()
    assert (output_dir / "pseudos").exists()
