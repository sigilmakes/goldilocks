# Installation

Goldilocks uses [`uv`](https://docs.astral.sh/uv/) for environment and dependency management.

## Requirements

- Python `>=3.10,<3.13`
- `uv`

Install `uv` using the official instructions, then clone the repository:

```bash
git clone https://github.com/stfc/goldilocks.git
cd goldilocks
```

If you are working from a fork, replace the URL with your fork URL.

## Core install

The default install is intentionally lightweight. It includes the backend, CLI, FastAPI service, structure handling, ASE, and pymatgen.

```bash
uv sync
```

Run the CLI:

```bash
uv run goldilocks --help
```

## Development install

```bash
uv sync --extra test
```

Run tests:

```bash
uv run --extra test pytest
```

## Documentation install

```bash
uv sync --extra docs
uv run --extra docs mkdocs build
```

To serve docs locally:

```bash
uv run --extra docs mkdocs serve
```

## Optional ML install

The RF and ALIGNN k-spacing predictors require heavier optional dependencies, including PyTorch, torch-geometric, matminer, dscribe, joblib, and Hugging Face Hub support.

```bash
uv sync --extra ml
```

The ML adapter downloads trained model files from Hugging Face Hub on first use. Use the default heuristic model if you want to avoid heavy dependencies and remote model downloads.

## Optional database install

Structure database utilities require the `database` extra:

```bash
uv sync --extra database
```

This includes optional clients and parsers for Materials Project, JARVIS, OQMD, and related lookup helpers.

## Build package artifacts

```bash
uv build
```

This creates:

```text
dist/goldilocks-0.1.0.tar.gz
dist/goldilocks-0.1.0-py3-none-any.whl
```

The wheel includes packaged SSSP pseudopotentials, cutoff tables, embeddings, and local model support files needed by the default bundle generator.
