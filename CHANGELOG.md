# teMatDb metadata changes

## v1.1.6b · 2026-12-29

The [revised workbook](./_tematdb_v1.1.6b_metadata-20261229.xlsx) corrects four
values in the `list` sheet for three samples. The other sheets retain their
historical values. The viewer and the [teMatDb272 sample table](./teMatDb_publication/teMatDb272_dataset_20261229/teMatDb_samples.csv)
use the corrected values.

| Sample ID | Field | Previous value | Corrected value | Source |
|---|---|---|---|---|
| 15 | `Composition_by_element` | `MgSiSb` | `MgSiSnSb` | [Liu et al., Table I](https://doi.org/10.1103/PhysRevLett.108.166601) |
| 15 | `Composition_detailed` | `Mg2Si0.3Sb0.7` | `Mg2Si0.3Sn0.7` | [Liu et al., Fig. 1(d)](https://doi.org/10.1103/PhysRevLett.108.166601) |
| 55 | `Composition_by_element` | `BiSeTeFe` | `BiSbTeFe` | [Mun et al., Fig. 4(b)](https://doi.org/10.3390/ma8030959) |
| 115 | `label_of_targetZT_in_figure` | `2.5% K-doped PbTe0.7Se0.3` | `2.5% K-doped PbTe0.7S0.3` | [Wu et al., Fig. 2](https://doi.org/10.1038/ncomms5515) |

For sample 15, Sn is part of the host and Sb is the dopant. For sample 115,
the corrected label now agrees with the existing sulfur-containing composition.

The sample IDs, DOIs, raw and interpolated property values, and Sc-ZT filtering
results are unchanged. Both versions of teMatDb272 contain 272 samples from
262 papers.

We thank Devon Merancio (Open Question Register) for identifying and reporting the composition-related metadata errors in samples 15, 55, and 115.

## v1.1.6 · Original data

[Metadata workbook (2025-05-14)](./_tematdb_v1.1.6_metadata-20250514.xlsx) · [teMatDb272 (2025-05-15)](./teMatDb_publication/teMatDb272_dataset_20250515/)
