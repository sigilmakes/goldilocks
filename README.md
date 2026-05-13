# Goldilocks

Goldilocks is a backend toolkit for recommending and generating DFT input parameters.

The core package owns the scientific logic. Interfaces such as the CLI, HTTP API, notebooks, MCP servers, and future web applications should be thin entrypoints over the same core request/response contract.

## Architecture

```text
User
  ↓
Entrypoint: CLI / HTTP API / notebook / MCP / future GUI
  ↓
goldilocks core
  - parse structures
  - recommend DFT parameters
  - generate input bundles
  - return warnings, provenance, and explanations
  ↓
Output bundle
  - DFT input files
  - manifest/provenance
  - explanation/checks
```

Job submission is intentionally out of scope for the core package. HPC execution should live in a separate runner system that consumes Goldilocks output bundles.

## Current MVP

The first backend refactor supports:

- YAML-driven CLI requests
- a Python `recommend()` API
- a FastAPI `/v1/recommend` endpoint
- deterministic k-point grid recommendation for Quantum ESPRESSO SCF setup

The old Streamlit web application has been removed from the package surface. LLM/chat behaviour also does not live in Goldilocks core; agents can call the CLI/API or use a future MCP wrapper.

## YAML request example

```yaml
structure:
  path: examples/Si.cif
calculation:
  code: quantum_espresso
  task: scf
  functional: PBEsol
  pseudopotential_mode: efficiency
options:
  kspacing: 0.25
```

## CLI

```bash
goldilocks recommend goldilocks.yaml
goldilocks recommend goldilocks.yaml --json
goldilocks serve --host 127.0.0.1 --port 8000
```

## Python

```python
from goldilocks import GoldilocksRequest, recommend

request = GoldilocksRequest.model_validate({
    "structure": {"path": "structure.cif"},
})

advice = recommend(request)
print(advice.explanation)
```

## HTTP API

```text
GET  /health
POST /v1/recommend
```

The API is deliberately thin: it validates network requests and delegates to `goldilocks.core.recommend()`.

## Development

For lightweight local checks without installing the package:

```bash
PYTHONPATH=src uv run --with pytest --with pyyaml --with fastapi --with 'uvicorn[standard]' --with pydantic --with pymatgen pytest tests/test_goldilocks_core.py
```
