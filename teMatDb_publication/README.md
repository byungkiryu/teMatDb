# teMatDb272: High-Quality Thermoelectric Material Dataset with Self-Consistent ZT Filtering

This repository contains curated temperature-dependent thermoelectric property data (TEPs) including Seebeck coefficient (α), electrical resistivity (ρ), thermal conductivity (κ), and figure of merit (ZT), collected and digitized from the literature.

The Sc-ZT filtering protocol is applied to remove inconsistencies between reported ZT values and those recalculated from digitized TEPs.

[Streamlit viewer](https://tematdb.streamlit.app/) · [Preprint](https://doi.org/10.48550/arXiv.2505.19150) · [Citation and license](../README.md)

## Choose a dataset

| Date | Metadata | Files |
|---|---|---|
| 2026-12-29 | v1.1.6b · [Four corrections across three samples](../CHANGELOG.md) | [Folder](./teMatDb272_dataset_20261229/) · [ZIP](./teMatDb272_dataset_20261229.zip) |
| 2025-05-15 | v1.1.6 · Original | [Folder](./teMatDb272_dataset_20250515/) · [ZIP](./teMatDb272_dataset_20250515.zip) |

Both datasets contain the same 272 samples from 262 papers. The two GitHub folders contain
byte-identical raw and interpolated CSVs. The 2025 ZIP uses Windows line endings
(CRLF). The 2026 ZIP matches the files in its GitHub folder (LF).

If you already use the 2025 data, replace only the sample table. Join it to
either property table using `sample_id`.

## Files in the corrected dataset

| File | Contents |
|---|---|
| [teMatDb_samples.csv](./teMatDb272_dataset_20261229/teMatDb_samples.csv) | One row per sample with DOI, figure label, composition and other metadata |
| [teMatDb_rawTEPs.csv](./teMatDb272_dataset_20261229/teMatDb_rawTEPs.csv) | 14,717 digitized data points |
| [teMatDb_collocatedTEPs.csv](./teMatDb272_dataset_20261229/teMatDb_collocatedTEPs.csv) | 56,641 rows on a 2 K grid |
| [z_teMatDb_report.txt](./teMatDb272_dataset_20261229/z_teMatDb_report.txt) | Original calculation date, filtering criteria, statistics and revision history |

## Original Sc-ZT selection

| DB Publication ID | # of TEP Sets | Mother DB       | Timestamp           | Sc-ZT filter thresholds       |
|-------------------|---------------|------------------|----------------------|-----------------------------|
| teMatDb272        | 272           | teMatDb v1.1.6   | 20250515_134730      | `0.1, 0.1, 0.1, 0.1, 0.2, 0.2`  |

## Verify the metadata revision

With Python 3.12 and `openpyxl` installed, run this read-only check from the repository root.

```sh
python teMatDb_publication/update_teMatDb_metadata.py --check
```

To check a local copy of [teMatDb_no_solver](https://github.com/byungkiryu/teMatDb_no_solver)
at the same time, add `--viewer-root ../teMatDb_no_solver`. Adjust the path
to match your checkout.

The [metadata script](./update_teMatDb_metadata.py) also supports `--build`
to create missing files. It checks the workbook checksum, compares the
`list` sheet with the original by `sample_id`, and updates the approved fields
in the public table. With `--viewer-root`, it also copies the workbook and
dataset to the viewer checkout and updates the 25-column viewer CSV. Existing
files must match the expected contents. The script stops on a conflict and
leaves both 2025 datasets intact.
