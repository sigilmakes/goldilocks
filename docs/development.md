# Development

## Setup

```bash
uv sync --extra test
```

Optional extras:

```bash
uv sync --extra ml --extra database --extra docs --extra test
```

## Run tests

Default test pass:

```bash
uv run --extra test pytest
```

Some ML tests are skipped unless optional dependencies such as PyTorch, torch-geometric, and dscribe are installed.

## Build

```bash
uv build
```

Expected artifacts:

```text
dist/goldilocks-0.1.0.tar.gz
dist/goldilocks-0.1.0-py3-none-any.whl
```

The wheel should include packaged data under `goldilocks/data/`.

## Build docs

```bash
uv run --extra docs mkdocs build
```

Serve locally:

```bash
uv run --extra docs mkdocs serve
```

## Package layout

```text
src/goldilocks/
  api/           FastAPI entrypoint
  cli/           YAML CLI entrypoint
  data/          packaged SSSP data, embeddings, model support files
  generators/    DFT input writers
  models/        ML model building blocks
  predictors/    ML prediction adapters
  bundles.py     output bundle writer
  core.py        main orchestration functions
  databases.py   optional structure database helpers
  kpoints.py     k-point facade
  pseudos.py     SSSP pseudo/cutoff selection
  schemas.py     request/response models
  structures.py  structure loading helpers
```

## Design rules

1. Scientific logic belongs in `goldilocks.core` and its helper modules.
2. CLI/API/notebook/MCP interfaces must be thin wrappers.
3. Do not add LLM calls inside Goldilocks core.
4. Do not add job submission inside Goldilocks core.
5. Keep output bundles portable and reproducible.
6. Keep heavy ML dependencies optional.

## Adding a new DFT generator

For a new code or task:

1. Add/extend schema values in `schemas.py`.
2. Add a generator module under `generators/`.
3. Wire generation in `core.generate()`.
4. Add focused tests with a small structure fixture.
5. Document the new YAML options and output bundle contents.

## Adding a new predictor

For a new k-point or parameter predictor:

1. Add adapter code under `predictors/`.
2. Keep optional heavy dependencies out of the default import path.
3. Return existing schema types where possible.
4. Add tests that mock model loading where full model runtime is too heavy.
5. Record model source/provenance in the response.

## Testing philosophy

Prefer small, boring tests:

- schema validation
- deterministic k-grid behaviour
- generated bundle contents
- API response shape
- packaged data availability

Do not require network model downloads for default CI. Optional ML behaviour should be separately testable when the `ml` extra is installed.

## Release checklist

Before opening a PR or cutting a release:

```bash
uv run --extra test pytest
uv build
uv run --extra docs mkdocs build
```

Then inspect the branch diff and verify examples still run:

```bash
uv run goldilocks recommend examples/qe-scf.yaml
uv run goldilocks generate examples/qe-scf.yaml --out /tmp/goldilocks-example
```
