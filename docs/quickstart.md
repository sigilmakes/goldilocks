# Quick start

This guide generates a Quantum ESPRESSO SCF input bundle from the included silicon example.

## Install

From the repository root:

```bash
uv sync
```

For development and tests:

```bash
uv sync --extra test
```

For optional ML/database components:

```bash
uv sync --extra ml --extra database --extra test
```

## Generate a recommendation

Goldilocks reads YAML request files. The repository includes:

```text
examples/qe-scf.yaml
examples/Si.cif
```

Run:

```bash
uv run goldilocks recommend examples/qe-scf.yaml
```

For machine-readable output:

```bash
uv run goldilocks recommend examples/qe-scf.yaml --json
```

## Generate a bundle

```bash
uv run goldilocks generate examples/qe-scf.yaml --out run/
```

The output directory contains:

```text
run/
  inputs/
    qe.in
  pseudos/
    Si.pbesol-n-rrkjus_psl.1.0.0.UPF
  manifest.json
  explanation.md
```

## Serve the API

```bash
uv run goldilocks serve --host 127.0.0.1 --port 8000
```

Then visit:

```text
http://127.0.0.1:8000/docs
```

FastAPI exposes interactive OpenAPI documentation there.

## Minimal YAML

```yaml
structure:
  path: examples/Si.cif
```

Missing calculation options use defaults:

```yaml
calculation:
  code: quantum_espresso
  task: scf
  functional: PBEsol
  pseudopotential_mode: efficiency
options:
  model: heuristic
```
