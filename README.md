# Goldilocks

Goldilocks is a backend toolkit for recommending and generating Density Functional Theory (DFT) input parameters.

The project is now backend-first: the Python core owns the scientific logic, while the CLI, HTTP API, notebooks, MCP wrappers, and future GUIs are thin entrypoints over the same request/response contract.

## What Goldilocks does

Goldilocks takes a crystal structure and calculation intent, then produces structured DFT setup advice and, for supported workflows, a ready-to-use input bundle.

Current MVP:

- Quantum ESPRESSO single-point SCF setup
- YAML-driven CLI
- Python `recommend()` and `generate()` API
- FastAPI `/v1/recommend` and `/v1/generate` endpoints
- SSSP 1.3 pseudopotential selection
- SSSP cutoff-table selection
- deterministic k-point grid generation from k-spacing
- optional RF/ALIGNN ML k-spacing adapter behind the `ml` extra
- output bundles containing `inputs/qe.in`, `pseudos/`, `manifest.json`, and `explanation.md`

Goldilocks does **not** submit jobs to HPC systems. Job submission belongs in a separate runner that consumes Goldilocks output bundles.

Goldilocks also does **not** call LLMs internally. Agents can call the CLI/API directly, or use a future MCP wrapper.

## Architecture

```text
User
  ↓
Entrypoint: CLI / HTTP API / Python notebook / MCP / future GUI
  ↓
goldilocks core
  - parse structures
  - recommend DFT parameters
  - generate input bundles
  - return warnings, provenance, and explanations
  ↓
Output bundle
  - DFT input files
  - pseudopotentials
  - manifest/provenance
  - explanation/checks
```

## Quick start

Install with the default lightweight backend dependencies:

```bash
uv sync
```

Run the included example:

```bash
uv run goldilocks recommend examples/qe-scf.yaml
uv run goldilocks generate examples/qe-scf.yaml --out run/
```

The generated bundle will contain:

```text
run/
  inputs/qe.in
  pseudos/*.UPF
  manifest.json
  explanation.md
```

## YAML request

```yaml
structure:
  path: examples/Si.cif
calculation:
  code: quantum_espresso
  task: scf
  functional: PBEsol
  pseudopotential_mode: efficiency
options:
  model: heuristic
  kspacing: 0.25
```

## CLI

```bash
goldilocks recommend goldilocks.yaml
goldilocks recommend goldilocks.yaml --json
goldilocks generate goldilocks.yaml --out run/
goldilocks serve --host 127.0.0.1 --port 8000
```

## Python

```python
from goldilocks import GoldilocksRequest, generate, recommend

request = GoldilocksRequest.model_validate({
    "structure": {"path": "structure.cif"},
})

advice = recommend(request)
print(advice.explanation)

bundle = generate(request, "run/")
print([file.path for file in bundle.files])
```

## HTTP API

```text
GET  /health
POST /v1/recommend
POST /v1/generate
```

Run locally:

```bash
uv run goldilocks serve
```

## Development

```bash
uv run --extra test pytest
uv build
```

For optional ML/database dependencies:

```bash
uv sync --extra ml --extra database --extra test
```

Documentation lives in `docs/` and is built with MkDocs:

```bash
uv run --extra docs mkdocs build
```

## License

Goldilocks is licensed under CC BY 4.0. See [`LICENSE`](LICENSE).
