# ML models

Goldilocks supports optional machine-learning k-spacing prediction. The default backend path does not require ML dependencies; it uses deterministic k-spacing behaviour so the CLI/API remain lightweight and reliable.

## Default heuristic path

The default request uses:

```yaml
options:
  model: heuristic
```

If `kspacing` is supplied, Goldilocks uses it directly:

```yaml
options:
  model: heuristic
  kspacing: 0.25
```

The k-point grid is computed from reciprocal lattice vector lengths:

```text
nᵢ = ceil(|bᵢ| / kspacing)
```

with a minimum of one k-point along each direction.

## Optional ML path

Install optional dependencies:

```bash
uv sync --extra ml
```

Then request a model:

```yaml
options:
  model: RF
  confidence_level: 0.95
```

or:

```yaml
options:
  model: ALIGNN
  confidence_level: 0.95
```

Supported confidence levels are currently:

- `0.95`
- `0.90`
- `0.85`

## Random Forest model

The Random Forest path uses composition and structure descriptors with quantile regression to estimate:

- median k-spacing
- lower confidence bound
- upper confidence bound

The model files are downloaded from Hugging Face Hub on first use:

```text
STFC-SCD/kpoints-goldilocks-QRF
```

## ALIGNN model

The ALIGNN path uses graph and line-graph representations to capture atom environments and bond-angle information.

The model files are downloaded from Hugging Face Hub on first use:

```text
STFC-SCD/kpoints-goldilocks-ALIGNNd
```

## Metallic feature model

Both ML paths use a CGCNN metallicity representation as part of the feature stack. The local support checkpoint is packaged under:

```text
goldilocks/data/trained_models/CGCNN/is_metal.ckpt
```

## Conservative grid selection

When ML prediction returns a confidence interval, Goldilocks uses the lower k-spacing bound to build the grid. Smaller k-spacing gives denser k-point sampling, so this is the conservative choice.

The response records:

```json
{
  "spacing": 0.23,
  "lower_bound": 0.19,
  "upper_bound": 0.27,
  "grid": [7, 7, 7],
  "source": "ml:RF",
  "confidence_level": 0.95
}
```

## Dependency boundary

ML dependencies are intentionally optional because they are heavy and platform-sensitive. The default CLI/API should work without PyTorch, torch-geometric, dscribe, matminer, or model downloads.

If ML dependencies are unavailable and an ML model is requested, Goldilocks raises a clear runtime error telling the user to install the `ml` extra or use `model: heuristic`.

## Caveats

The ML model predicts a useful starting point for k-point sampling. It is not a proof of convergence for every property or material class.

Run convergence checks for high-stakes production work, especially for metallic, magnetic, low-dimensional, defect, surface, or narrow-gap systems.
