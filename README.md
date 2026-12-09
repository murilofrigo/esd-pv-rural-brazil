# Suitability of Brazilian rural properties for utility-scale PV plants

Code and data for the article *Where can land in Brazilian rural properties host utility-scale photovoltaic plants? An IRENA-based GIS–fuzzy screening with open data* (submitted to *Energy for Sustainable Development*).

Authors: Murilo Miceno Frigo (IFMS), Luis Roberto Almeida Gabriel Filho (UNESP), Jair Antônio Cruz Siqueira (Unioeste), André Luiz Veiga Gimenes (USP), Fernando de Lima Caneppele (USP). Contact: murilo.frigo@ifms.edu.br

## What the model does

1. Scores five criteria of the IRENA Project Navigator matrix for utility-scale solar PV (IRENA, 2016) on a 0–4 scale:
   A.1 global horizontal irradiation, A.2 mean air temperature, C.1 substation within 10 km, C.2 distance to the transmission network, C.3 distance to paved roads.
2. Converts scores to fuzzy membership (μ = score / 4).
3. Aggregates within groups by the IRENA weights: μA = (20 μA1 + 7 μA2) / 27; μB = (10 μC1 + 10 μC2 + 5 μC3) / 25.
4. Combines the two groups with the fuzzy Gamma operator (γ = 0.5; 0.3 and 0.7 as sensitivity test).
5. Removes legally protected land (federal conservation units except APA, indigenous lands, quilombola territories).
6. Classifies S into five equal-interval classes and summarises them within the rural properties of the Rural Environmental Registry (CAR), by region and state.
7. Compares the result with the 469 utility-scale PV plants in operation (EPE), including a comparison with simpler layers (meteorology only, distance to substations, infrastructure group, weighted sum; Table 6 of the article).

Common grid: SIRGAS 2000 (EPSG:4674), 0.004° (about 440 m), 9828 × 9776 cells. Distances are computed in EPSG:5880 at 500 m. Areas use the true area of each cell.

## Folders

| Folder | Content |
|---|---|
| `09_scripts/` | Python scripts, run in numeric order from the repository root |
| `docs/` | `fontes.csv` (every input dataset, source and access), `tabela4_CAR.csv` (Table 4), `validacao_UFV.csv` (final rasters sampled at the 469 plants; written by `21_plants_csv.py`), `table6_value_added.csv` (Table 6; written by `22_table6_value_added.py`) |
| `figures/` | Graphviz source of the workflow figure |
| `01_brutos/` (Zenodo only) | Input layers as downloaded |
| `02_grade/`, `05_grupos/`, `06_indice/`, `07_classes/` (Zenodo only) | Intermediate and final rasters (GeoTIFF) |

The large data folders are not on GitHub. Download them from Zenodo (DOI below). The Zenodo input package uses English folder names; `09_scripts/00_setup_inputs.py` copies them into the layout expected by the scripts:

| Zenodo `inputs/` | Expected by the scripts |
|---|---|
| `A1_GHI_LABREN_INPE/` | `01_brutos/A1_GHI_LABREN/` |
| `A2_temperature_IPEF/` | `01_brutos/A2_temperatura_IPEF/` |
| `C1C2_grid_substations_EPE/` | `01_brutos/C1C2_rede_subestacoes_EPE/` |
| `C3_roads_IBGE_BC250/` | `01_brutos/C3_rodovias_BR/` |
| `exclusions/` | `01_brutos/exclusoes/` |
| `boundaries_IBGE/` | `01_brutos/limites_IBGE/` |
| `PV_plants_EPE/` | `01_brutos/validacao_UFV_EPE/` |
| `CAR/CAR_region_*.tif` | `01_brutos/CAR_regioes/` (Southeast, South, Centre-West) |
| `CAR/CAR_BA_raster_author.tif` | `01_brutos/CAR_shp/CAR_BA_raster.tif` |
| `CAR/states_rasterized_0004deg/CAR_*.tif` | `02_grade/CAR_*.tif` |

The original SICAR polygons are not archived; with the CAR rasters copied by `00_setup_inputs.py`, skip `17_car_rasterize.py`. `13_assent_amzl.py` refers to an analysis of settlements that is not part of the article and can be skipped.

## Running

```bash
pip install -r requirements.txt
python 09_scripts/00_setup_inputs.py path/to/inputs
python 09_scripts/01_A1_ghi.py
python 09_scripts/02_A2_temp.py
# ... continue in numeric order up to 19_figs_final.py
python 09_scripts/21_plants_csv.py
python 09_scripts/22_table6_value_added.py
```

`17_car_rasterize.py` takes state codes as arguments (for example `python 09_scripts/17_car_rasterize.py PA AM`).

## Main outputs

| File | Meaning |
|---|---|
| `05_grupos/muA.tif`, `muB.tif` | Group memberships (0–1) |
| `06_indice/S_gamma05_excl.tif` | Suitability index S, γ = 0.5, protected land removed |
| `06_indice/S_gamma03.tif`, `S_gamma07.tif` | Sensitivity runs |
| `07_classes/S_classes_excl.tif` | Classes 1 (very low) to 5 (very high) |
| `07_classes/hotspots_ocupacao_excl.tif` | Classes ≥ 4 split into areas within 10 km of a plant and more than 10 km from operating plants |

## Input data

All inputs are public. Brazilian government portals are sometimes unreachable from abroad, so the Zenodo deposit keeps a copy of each layer as used, unchanged and under its original licence. The solar atlas data (Pereira et al., 2017, INPE) are CC BY-NC-ND.

## Use of generative AI

The scripts were written with the assistance of Claude Opus 5.5 (Anthropic) and were reviewed, run and checked by the author.

## Licence

Code: MIT. Derived data (rasters, tables): CC BY 4.0. Input layers keep the licences of their original providers.

## How to cite

Frigo, M. M., Gabriel Filho, L. R. A., Siqueira, J. A. C., Gimenes, A. L. V., & Caneppele, F. de L. (2026). *Suitability of Brazilian rural properties for utility-scale photovoltaic plants: Output rasters and input layers* [dataset]. Zenodo. https://doi.org/10.5281/zenodo.24957108

Code: https://doi.org/10.5281/zenodo.24956988
