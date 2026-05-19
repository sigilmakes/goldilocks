# HTTP API

The HTTP API is a thin FastAPI wrapper over the Goldilocks core. It should not contain scientific logic; it validates network requests, calls the core, and returns structured responses.

Run locally:

```bash
uv run goldilocks serve --host 127.0.0.1 --port 8000
```

Interactive OpenAPI docs are available at:

```text
http://127.0.0.1:8000/docs
```

## Endpoints

```text
GET  /health
POST /v1/recommend
POST /v1/generate
```

## Health

```bash
curl http://127.0.0.1:8000/health
```

Response:

```json
{
  "status": "ok",
  "service": "goldilocks-api"
}
```

## Recommend

`POST /v1/recommend` returns structured DFT setup advice.

Example request using inline CIF content:

```json
{
  "structure": {
    "name": "Si.cif",
    "format": "cif",
    "content": "data_Si\n..."
  },
  "calculation": {
    "code": "quantum_espresso",
    "task": "scf",
    "functional": "PBEsol",
    "pseudopotential_mode": "efficiency"
  },
  "options": {
    "model": "heuristic",
    "kspacing": 0.25
  }
}
```

Example response shape:

```json
{
  "structure": {
    "formula": "Si2",
    "reduced_formula": "Si",
    "nsites": 2,
    "elements": ["Si"]
  },
  "code": "quantum_espresso",
  "task": "scf",
  "functional": "PBEsol",
  "pseudopotential_mode": "efficiency",
  "kpoints": {
    "spacing": 0.25,
    "grid": [5, 5, 5],
    "source": "explicit",
    "confidence_level": null,
    "lower_bound": null,
    "upper_bound": null
  },
  "pseudo_family": "SSSP_1.3.0_PBEsol_efficiency",
  "pseudopotentials": {
    "Si": "Si.pbesol-n-rrkjus_psl.1.0.0.UPF"
  },
  "cutoffs": {
    "ecutwfc": 30.0,
    "ecutrho": 240.0,
    "source": "SSSP cutoff table"
  },
  "warnings": [],
  "explanation": "Prepared quantum_espresso scf advice for Si...",
  "provenance": {
    "goldilocks_component": "core",
    "kpoint_method": "explicit"
  }
}
```

## Generate

`POST /v1/generate` returns a generated output bundle. The API writes the bundle to a temporary server-side directory and returns file metadata and text content for generated text files.

Response shape:

```json
{
  "recommendation": { "...": "same shape as /v1/recommend" },
  "files": [
    {
      "path": "inputs/qe.in",
      "role": "input",
      "content": "&CONTROL\n..."
    },
    {
      "path": "manifest.json",
      "role": "manifest",
      "content": "{...}"
    },
    {
      "path": "explanation.md",
      "role": "explanation",
      "content": "# Goldilocks recommendation\n..."
    }
  ],
  "output_dir": "/tmp/goldilocks-bundle-..."
}
```

The API is suitable for GUI and service integration. The CLI is usually better for local file workflows.

## API boundary

The API does not:

- call LLMs
- submit jobs
- own prediction logic
- manage HPC credentials

Those behaviours belong in external agents, MCP wrappers, or a separate runner service.
