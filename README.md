## 👋 I am Byungki Ryu  
From the **ThermoElectric Physics and Science (TES)** Team at **KERI**, Changwon, Korea.

**teMatDb on Zenodo (all versions)** [![All versions of teMatDb on Zenodo, DOI 10.5281/zenodo.15518035](https://zenodo.org/badge/DOI/10.5281/zenodo.15518035.svg)](https://doi.org/10.5281/zenodo.15518035)

[How to cite](#how-to-cite) · [License](#license) · [Streamlit viewer](https://tematdb.streamlit.app/)

> **teMatDb v1.1.6b · Metadata corrections on GitHub · 2026-12-29**
>
> We corrected four metadata values for samples 15, 55 and 115. The thermoelectric
> property data, Sc-ZT results and selection of 272 samples are unchanged.
>
> [Corrected dataset](./teMatDb_publication/teMatDb272_dataset_20261229/) · [ZIP](./teMatDb_publication/teMatDb272_dataset_20261229.zip) · [Corrections](./CHANGELOG.md) · [Original dataset](./teMatDb_publication/teMatDb272_dataset_20250515/)

Although many papers have reported thermoelectric properties, the material space remains highly fragmented,  
making it difficult to develop a unified understanding of **thermoelectric transport**.

As a theoretical physicist, I have been deeply motivated by this challenge.

Over the past decade, I have worked to develop an **ultra-high-quality database for thermoelectric materials**.

This effort led to the creation of:

- 🧪 **teMatDb v1.1.6** — a full digitized TE database system  
- 🔎 **Self-consistent ZT filtering protocol** — to check ZT–TEP consistency  
- 🧪 **teMatDb272** — a curated, high-quality thermoelectric dataset

These tools have also been applied to the world's largest thermoelectric database, **Starrydata2**.

The [preprint](https://doi.org/10.48550/arXiv.2505.19150) describes the original
teMatDb272 dataset and the self-consistent ZT (Sc-ZT) filtering method.

---

## 📁 Key data directories (internal file map)

### 🔸 teMatDb v1.1.6 data and v1.1.6b metadata

Use the `list` sheet of the [v1.1.6b workbook](./_tematdb_v1.1.6b_metadata-20261229.xlsx)
for current metadata. The other sheets retain their original values.

- [Original workbook](./_tematdb_v1.1.6_metadata-20250514.xlsx)

- Raw Excel (digitized):  
  `./data_000_tematdb_raw_excel/_tematdb_tep_excel_v1.1.6_{:05d}-{:05d}.xlsx`

- Raw CSV converted in a single file:  
  `./data_100_tematdb_csv_converted/tematdb_v1.1.6_completeTEPset.csv`

- Extended TEP (2 K spacing), it is also called as collocatedTEP:  
  `./data_300_tematdb_extTEP_csv/tematdb_v1.1.6_extendedTEPset_dT2K.csv`

- ZT error curves:  
  `./data_400_tematdb_ZT_error/ZT_error_table.csv`

- Human digitization error test:  
  `./data_080_human_digital_error_measure/digitized.xlsx`

- [teMatDb272 downloads and version history](./teMatDb_publication/)

---


### 🔸 Starrydata2 subset (processed version: 20250501)

Located in:  
`./postprocessed_Starrydata2_20250501/`

- Raw TEPs (feather):  
  `100_teps/20250501_rawdata_{TEPS}.feather`

- Extended TEPs (4 K grid) (owing to size limit, only ZT shown):  
  `300_extended_teps/extendedZTset_4K.feather`

- ZT error:  
  `400_ZT_error/ZT_error_table.csv`

- Filter results (Classical and Sc-ZT):  
  `500_filter_table_classical_and_scZT/crieria_02_02_02_02_04_04_results_filtered_scZT.csv`

- Metadata:  
  `999_Starrydata2_rawdata_meta/starrydata_dataset_250501-0300_meta_samples-scZT_clas_filteres-20250515_232713.xlsx`

---

## 📦 Files in each teMatDb272 dataset

| File                          | Description |
|-------------------------------|-------------|
| `teMatDb_samples.csv`         | Sample metadata: `sample_id`, year, DOI, composition, group, dimension, etc. |
| `teMatDb_rawTEPs.csv`         | Raw digitized TEP values (`α`, `ρ`, `κ`, `ZT`) with temperature |
| `teMatDb_collocatedTEPs.csv`  | Interpolated TEPs at 2 K intervals for Sc-ZT error evaluation |
| `z_teMatDb_report.txt`        | DB statistics and filtering criteria |

---

### 🧠 What is Sc-ZT Filtering?

The **Self-consistent ZT filtering protocol** compares:

- `ZT_fig` (from original figure)  
- `ZT_TEP` (recalculated from digitized α(T), ρ(T), κ(T))

This enables detection of:

- Digitization noise  
- Fitting-induced bias  
- Publication or extrapolation error

> 💡 ZT error is computed as:  
> `δ(ZT) = ZT_fig − ZT_TEP`

---

### 📊 Included Datasets

| Dataset         | Samples | Description | Location |
|-----------------|---------|-------------|----------|
| `teMatDb272`     | 272     | Final filtered dataset (default criteria: `0.1, 0.1, 0.1, 0.1, 0.2, 0.2`) | Here |
| `starryz10840`   | 10,840  | Sc-ZT filtered Starrydata2 | figshare.com |
| `starryz15053`   | 15,053  | Classical filtered version | figshare.com |
| `starryz15532`   | 15,532  | Unfiltered raw subset | figshare.com |


📎 [Download the starryz datasets from Figshare](https://figshare.com/s/50a78a58d6a84a5b6302)

📎 See Table 3 and Supporting Table S3 in the manuscript for full statistics.

---

### 🧭 What’s Next?

We are currently developing **`teMatDb_expt`**,  
a structured repository for experimental thermoelectric data,  
designed to support multi-lab, multi-device integration and benchmarking.

---

## How to cite

**Corrected metadata (v1.1.6b).** This GitHub revision has no separate Zenodo DOI yet.
Cite the original dataset and identify the sample table as
[teMatDb272, metadata revision v1.1.6b (29 December 2026)](https://github.com/byungkiryu/teMatDb/tree/b0f8a1080013ec2ec00b5cf39c136398084e2d62/teMatDb_publication/teMatDb272_dataset_20261229).
The [changelog](./CHANGELOG.md) lists the corrections and their sources.

**Original dataset (v1.1.6).** Byungki Ryu (2025).
*teMatDb v1.1.6: Thermoelectric Material Database*. Zenodo.
[10.5281/zenodo.15518036](https://doi.org/10.5281/zenodo.15518036).
The archive corresponds to [GitHub tag `v1.1.6a`](https://github.com/byungkiryu/teMatDb/releases/tag/v1.1.6a).

The [all-versions DOI](https://doi.org/10.5281/zenodo.15518035) points to the
latest version archived on Zenodo. Use it when referring to teMatDb as a whole.

**Database construction and Sc-ZT filtering.** Cite the accompanying preprint.

> **Byungki Ryu, Ji Hui Son, Sungjin Park, Jaywan Chung, Hye-Jin Lim, SuJi Park, Yujeong Do, SuDong Park**,  
> *A High-Quality Thermoelectric Material Database with Self-Consistent ZT Filtering*,  
> arXiv:2505.19150 [cond-mat.mtrl-sci] (2025).  
> [10.48550/arXiv.2505.19150](https://doi.org/10.48550/arXiv.2505.19150)

---

## License

| Component | License and attribution |
|---|---|
| teMatDb data, including teMatDb272 | © 2025 Byungki Ryu. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the source, link to the license and indicate any changes. |
| teMatDb code, excluding `pykeri/` | © 2025 Byungki Ryu. [MIT License](./LICENSE). |
| [`pykeri/`](./pykeri/) solver | Separate terms apply. [pykeri 2019](./pykeri/README.md) © 2019 Korea Electrotechnology Research Institute (KERI), registration C-2019-043852. |
| Starrydata2 measurements and metadata used in starryz | [CC BY 4.0](https://starrydata.github.io/hp/license/). Credit the Starrydata project and the relevant source papers. The teMatDb team aligned temperatures and applied classical and Sc-ZT filters to the 2025-05-01 snapshot. |

**pykeri licensing.** Neither the teMatDb code license nor the data license
grants permission to use `pykeri/`. The [interim research license draft](./pykeri/pykeri_Interim_Research_License_Draft_KO_EN.docx)
is for review only and has no legal effect.
