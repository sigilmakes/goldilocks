# CLI

The Goldilocks CLI is the simplest frontend over the backend core. It reads a YAML request, validates it with the same schemas used by the API, and calls the same `recommend()` / `generate()` functions used by Python and HTTP clients.

## Commands

```bash
goldilocks recommend CONFIG.yaml [--json]
goldilocks generate CONFIG.yaml --out OUTPUT_DIR [--json]
goldilocks serve [--host HOST] [--port PORT]
```

When running from a checkout with `uv`:

```bash
uv run goldilocks recommend examples/qe-scf.yaml
```

## YAML request format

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

### `structure`

Structure input can be a local path:

```yaml
structure:
  path: examples/Si.cif
```

or inline content when using the HTTP API/Python API:

```yaml
structure:
  name: Si.cif
  format: cif
  content: |
    data_Si
    ...
```

The CLI is primarily intended for file paths.

### `calculation`

Current supported values:

```yaml
calculation:
  code: quantum_espresso
  task: scf
  functional: PBEsol      # or PBE, if matching SSSP data exists
  pseudopotential_mode: efficiency  # or precision
```

Unsupported code/task values are rejected by the schema or returned with warnings, depending on where they enter the system. The current generator only writes Quantum ESPRESSO SCF inputs.

### `options`

```yaml
options:
  model: heuristic
  kspacing: 0.25
```

Available `model` values:

- `heuristic` — no ML dependencies; uses the default k-spacing or explicit `kspacing`.
- `RF` — optional Random Forest k-spacing predictor.
- `ALIGNN` — optional ALIGNN k-spacing predictor.

If `kspacing` is supplied, it takes precedence and the source is marked as `explicit`.

## Recommend

Human-readable:

```bash
goldilocks recommend examples/qe-scf.yaml
```

JSON:

```bash
goldilocks recommend examples/qe-scf.yaml --json
```

The response includes:

- structure summary
- code/task/functional
- selected SSSP family and pseudopotentials
- cutoff recommendation
- k-point spacing and grid
- warnings
- provenance
- explanation text

## Generate

```bash
goldilocks generate examples/qe-scf.yaml --out run/
```

The generated bundle contains:

```text
run/
  inputs/qe.in
  pseudos/*.UPF
  manifest.json
  explanation.md
```

The CLI writes files to disk. Use `--json` to also emit the structured response.

## Serve

```bash
goldilocks serve --host 127.0.0.1 --port 8000
```

This starts the FastAPI service. Interactive API documentation is available at `/docs`.
