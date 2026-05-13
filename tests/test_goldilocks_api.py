from __future__ import annotations

from fastapi.testclient import TestClient
from pymatgen.core import Structure

from goldilocks.api.app import app


def sample_cif() -> str:
    structure = Structure(
        [[5, 0, 0], [0, 5, 0], [0, 0, 5]],
        ["Si", "O", "O"],
        [[0, 0, 0], [0.5, 0.5, 0.5], [0.5, 0.5, 0]],
    )
    return structure.to(fmt="cif")


def test_health():
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_recommend_endpoint():
    client = TestClient(app)
    response = client.post(
        "/v1/recommend",
        json={"structure": {"content": sample_cif(), "format": "cif", "name": "sio2.cif"}},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["structure"]["reduced_formula"] == "SiO2"
    assert payload["kpoints"]["grid"] == [6, 6, 6]


def test_generate_endpoint():
    client = TestClient(app)
    response = client.post(
        "/v1/generate",
        json={"structure": {"content": sample_cif(), "format": "cif", "name": "sio2.cif"}},
    )

    assert response.status_code == 200
    payload = response.json()
    paths = {file["path"] for file in payload["files"]}
    assert "inputs/qe.in" in paths
    assert "manifest.json" in paths
    assert "explanation.md" in paths
    qe_input = next(file for file in payload["files"] if file["path"] == "inputs/qe.in")
    assert "K_POINTS" in qe_input["content"]
