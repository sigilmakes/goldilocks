# Data and packaged resources

Goldilocks ships the data needed for the default Quantum ESPRESSO SCF bundle generator.

## Packaged data

Packaged under `src/goldilocks/data/`:

```text
data/
  pseudos/
    SSSP_1.3.0_PBE_efficiency/
    SSSP_1.3.0_PBE_precision/
    SSSP_1.3.0_PBEsol_efficiency/
    SSSP_1.3.0_PBEsol_precision/
  pseudo_cutoffs/
    SSSP_1.3.0_PBE_efficiency.json
    SSSP_1.3.0_PBE_precision.json
    SSSP_1.3.0_PBEsol_efficiency.json
    SSSP_1.3.0_PBEsol_precision.json
  embeddings/
    atom_init_original.json
    atom_init_with_sssp_cutoffs.json
  trained_models/
    CGCNN/is_metal.ckpt
  Jarvis.pkl
```

The built wheel includes these resources.

## SSSP pseudopotentials

Goldilocks currently selects pseudopotentials from SSSP 1.3 families:

- PBE efficiency
- PBE precision
- PBEsol efficiency
- PBEsol precision

Selection is deterministic: for each element in the structure, Goldilocks chooses the matching pseudo file from the selected family.

## Cutoff tables

Cutoffs are read from SSSP JSON tables. For a multi-element structure, Goldilocks uses:

- maximum `cutoff_wfc` across all elements
- maximum `cutoff_rho` across all elements

These are written to the generated Quantum ESPRESSO input as `ecutwfc` and `ecutrho`.

## K-point training data

The k-point ML models were trained from convergence data generated for single-point Quantum ESPRESSO calculations. The public data collection is available at:

[https://data-collections.psdi.ac.uk/records/75959-bwa52](https://data-collections.psdi.ac.uk/records/75959-bwa52)

## Data generation protocol summary

The training data used these assumptions:

1. Valence electrons represented with SSSP 1.3 PBEsol efficiency pseudopotentials.
2. Plane-wave cutoffs followed SSSP efficiency recommendations.
3. Marzari–Vanderbilt cold smearing with width `0.01 Ry`.
4. Structures sampled from the MC3D PBEsol-v1 dataset.
5. No additional structural relaxation.
6. Spin-averaged calculations; magnetic configurations were not included.
7. K-mesh convergence identified when three consecutive k-point distances gave total-energy differences below `1 meV/atom`.
8. K-distance followed the AiiDA–QuantumESPRESSO convention: number of k-points along reciprocal vector `bᵢ` is `ceil(|bᵢ| / kdist)`.

## Caveats

The training protocol is designed for scalable data generation, not for proving universal convergence. Users should still perform convergence checks for production calculations, especially for:

- metals with complex Fermi surfaces
- narrow-gap systems
- magnetic systems
- defect/surface/supercell workflows
- properties more sensitive than total SCF energy

Goldilocks gives a good starting point. It does not abolish judgement. A shame, really — judgement is expensive and never parallelises cleanly.

## References

1. G. de Miranda Nascimento, F. J. dos Santos, M. Bercx, D. Grassano, G. Pizzi and N. Marzari, *Accurate and efficient protocols for high-throughput first-principles materials simulations*, 2025. [https://arxiv.org/abs/2504.03962](https://arxiv.org/abs/2504.03962)
2. S. P. Huber et al., *MC3D: The Materials Cloud computational database of experimentally known stoichiometric inorganics*, 2025. [https://arxiv.org/abs/2508.19223](https://arxiv.org/abs/2508.19223)
3. S. P. Huber et al., *AiiDA 1.0, a scalable computational infrastructure for automated reproducible workflows and data provenance*, Scientific Data 7, 300 (2020). [https://www.nature.com/articles/s41597-020-00638-4](https://www.nature.com/articles/s41597-020-00638-4)
4. M. Uhrin, S. P. Huber, J. Yu, N. Marzari and G. Pizzi, *Workflows in AiiDA*, Computational Materials Science 187, 110086 (2021). [https://doi.org/10.1016/j.commatsci.2020.110086](https://doi.org/10.1016/j.commatsci.2020.110086)
