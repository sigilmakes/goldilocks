# Architecture

Goldilocks is backend-first. The core package owns scientific behaviour; entrypoints are intentionally thin.

## Layering

```text
src/goldilocks/
  schemas.py             Pydantic request/response contracts
  core.py                recommend() and generate() orchestration
  structures.py          structure loading and summarisation
  kpoints.py             k-point recommendation facade
  pseudos.py             SSSP family, pseudo, and cutoff selection
  bundles.py             output bundle writer
  generators/qe.py       Quantum ESPRESSO input generation
  api/app.py             FastAPI wrapper
  cli/main.py            YAML CLI wrapper
  databases.py           optional database lookup helpers
  models/                RF/ALIGNN/CGCNN support modules
  predictors/            ML prediction adapters
  data/                  packaged SSSP data, embeddings, local model support files
```

## Core boundary

The central functions are:

```python
recommend(request: GoldilocksRequest) -> GoldilocksRecommendation
generate(request: GoldilocksRequest, output_dir: str | Path) -> GoldilocksGenerateResponse
```

Everything else calls these functions.

```text
CLI       ┐
HTTP API  ├──> goldilocks.core
Notebook  │
MCP later ┘
```

This keeps behaviour consistent across all interfaces.

## Request flow

```text
GoldilocksRequest
  ↓
load_structure()
  ↓
summarize_structure()
  ↓
recommend_kpoints()
  ↓
select_pseudopotentials() + select_cutoffs()
  ↓
GoldilocksRecommendation
```

For generation:

```text
GoldilocksRecommendation
  ↓
generate_qe_scf_input()
  ↓
write_bundle()
  ↓
GoldilocksGenerateResponse
```

## Output bundle

A generated bundle is a portable directory:

```text
run/
  inputs/
    qe.in
  pseudos/
    *.UPF
  manifest.json
  explanation.md
```

The bundle is the handoff point to other systems. A runner can consume it later, but Goldilocks itself does not submit jobs.

## API boundary

The HTTP API is a service boundary, not a second implementation.

Good API responsibilities:

- receive JSON
- validate with Pydantic
- call core functions
- return structured responses
- expose OpenAPI docs

Bad API responsibilities:

- duplicated scientific logic
- HPC credential handling
- job submission
- LLM orchestration

## CLI boundary

The CLI is the local user/developer frontend. It is also the easiest interface for agents to use safely.

The CLI reads YAML, calls core functions, writes bundles, and exits.

## Runner boundary

A future runner should be a separate system.

Goldilocks:

```text
safe-ish setup generation
pure/local reproducibility
no credentials
```

Runner:

```text
remote file transfer
scheduler scripts
SSH/HPC credentials
job monitoring
result collection
```

Keeping that split prevents the parameter predictor from becoming a queue-submission hydra. The dead have seen enough hydras.

## LLM boundary

Goldilocks core does not call LLMs.

LLMs and agents can use Goldilocks as a tool through:

- CLI commands
- HTTP API calls
- direct Python calls
- future MCP tools

Goldilocks returns structured advice, explanations, warnings, and provenance. Natural-language dialogue belongs outside the core.
