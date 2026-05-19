# Python API

Use the Python API directly from notebooks, scripts, or tests when Goldilocks is running in the same Python environment as the caller.

## Recommend

```python
from goldilocks import GoldilocksRequest, recommend

request = GoldilocksRequest.model_validate({
    "structure": {"path": "examples/Si.cif"},
    "calculation": {
        "code": "quantum_espresso",
        "task": "scf",
        "functional": "PBEsol",
        "pseudopotential_mode": "efficiency",
    },
    "options": {
        "model": "heuristic",
        "kspacing": 0.25,
    },
})

advice = recommend(request)
print(advice.explanation)
print(advice.kpoints.grid)
```

## Generate

```python
from goldilocks import generate

bundle = generate(request, "run/")

for file in bundle.files:
    print(file.path, file.role)
```

This writes:

```text
run/
  inputs/qe.in
  pseudos/*.UPF
  manifest.json
  explanation.md
```

## Inline structures

The API can also accept structure content directly:

```python
from pathlib import Path
from goldilocks import GoldilocksRequest, recommend

request = GoldilocksRequest.model_validate({
    "structure": {
        "name": "Si.cif",
        "format": "cif",
        "content": Path("examples/Si.cif").read_text(),
    }
})

advice = recommend(request)
```

## Important objects

### `GoldilocksRequest`

Canonical input model shared by CLI, HTTP API, Python callers, and future MCP wrappers.

Main fields:

- `structure`
- `calculation`
- `options`
- `metadata`

### `GoldilocksRecommendation`

Structured setup advice.

Main fields:

- `structure`
- `code`
- `task`
- `functional`
- `pseudopotential_mode`
- `kpoints`
- `pseudo_family`
- `pseudopotentials`
- `cutoffs`
- `warnings`
- `explanation`
- `provenance`

### `GoldilocksGenerateResponse`

Generation result with recommendation plus generated file metadata/content.

Main fields:

- `recommendation`
- `files`
- `output_dir`

## ML prediction

Default use is dependency-light and deterministic:

```python
"options": {"model": "heuristic"}
```

RF and ALIGNN require optional dependencies:

```bash
uv sync --extra ml
```

Then request:

```python
"options": {
    "model": "RF",
    "confidence_level": 0.95
}
```

or:

```python
"options": {
    "model": "ALIGNN",
    "confidence_level": 0.95
}
```

The ML path downloads model files from Hugging Face Hub on first use.
