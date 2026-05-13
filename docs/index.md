# Goldilocks

Goldilocks is a backend toolkit for recommending and generating DFT input parameters.

It is designed around one rule: **the scientific logic lives in the core package**. Every interface — CLI, HTTP API, Python notebooks, MCP wrappers, and future GUIs — should call the same core request/response contract.

## Current scope

The current backend MVP supports:

- Quantum ESPRESSO single-point SCF setup
- structure input from local files or inline content
- SSSP 1.3 pseudopotential selection
- SSSP cutoff-table selection
- deterministic k-point grid generation from k-spacing
- optional RF/ALIGNN ML k-spacing prediction behind the `ml` extra
- YAML-first CLI requests
- FastAPI endpoints for recommendation and generation
- output bundles containing DFT inputs, pseudos, manifest, and explanation files

## What Goldilocks is not

Goldilocks is not a Streamlit app anymore. The old web application has been removed from the package surface.

Goldilocks is also not a job runner. It does not submit to SLURM, PBS, SSH, or cloud/HPC systems. That belongs in a separate runner system that consumes Goldilocks output bundles.

Goldilocks does not call LLMs internally. Agents and LLM systems can use Goldilocks through the CLI, HTTP API, Python API, or a future MCP wrapper.

## System shape

```text
User
  ↓
Entrypoint: CLI / API / notebook / MCP / future GUI
  ↓
goldilocks core
  ↓
Output bundle
  ↓
optional external runner
```

## Main entrypoints

- [Quick start](quickstart.md) — run the example and generate a QE input bundle.
- [CLI](cli.md) — YAML request format and command reference.
- [HTTP API](api.md) — service endpoints and JSON payloads.
- [Python API](python.md) — direct use from notebooks and scripts.
- [Architecture](architecture.md) — package layout and design boundaries.
- [Development](development.md) — tests, build, and contribution workflow.
