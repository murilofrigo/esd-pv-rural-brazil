Suitability of Brazilian rural properties for utility-scale PV plants
Code and data for the article Where can land in Brazilian rural properties host utility-scale photovoltaic plants? An IRENA-based GIS–fuzzy screening with open data (submitted to Energy for Sustainable Development).
Authors: Murilo Miceno Frigo (IFMS), Luis Roberto Almeida Gabriel Filho (UNESP), Jair Antônio Cruz Siqueira (Unioeste), André Luiz Veiga Gimenes (USP), Fernando de Lima Caneppele (USP). Contact: murilo.frigo@ifms.edu.br
What the model does
Scores five criteria of the IRENA Project Navigator matrix for utility-scale solar PV (IRENA, 2016) on a 0–4 scale:
A.1 global horizontal irradiation, A.2 mean air temperature, C.1 substation within 10 km, C.2 distance to the transmission network, C.3 distance to paved roads.
Converts scores to fuzzy membership (μ = score / 4).
Aggregates within groups by the IRENA weights: μA = (20 μA1 + 7 μA2) / 27; μB = (10 μC1 + 10 μC2 + 5 μC3) / 25.
Combines the two groups with the fuzzy Gamma operator (γ = 0.5; 0.3 and 0.7 as sensitivity test).
Removes legally protected land (federal conservation units except APA, indigenous lands, quilombola territories).
Classifies S into five equal-interval classes and summarises them within the rural properties of the Rural Environmental Registry (CAR), by region and state.
Compares the result with the 469 utility-scale PV plants in operation (EPE), including a comparison with simpler layers (meteorology only, distance to substations, infrastructure group, weighted sum; Table 6 of the article).
Common grid: SIRGAS 2000 (EPSG:4674), 0.004° (about 440 m), 9828 × 9776 cells. Distances are computed in EPSG:5880 at 500 m. Areas use the true area of each cell.
Folders
Folder	Content
`09\_scripts/`	Python scripts, run in numeric order from the repository root
`docs/`	`fontes.csv` (every input dataset, source and access), `tabela4\_CAR.csv` (Table 4), `validacao\_UFV.csv` (final rasters sampled at the 469 plants; written by `21\_plants\_csv.py`), `table6\_value\_added.csv` (Table 6; written by `22\_table6\_value\_added.py`)
`figures/`	Graphviz source of the workflow figure
`01\_brutos/` (Zenodo only)	Input layers as downloaded
`02\_grade/`, `05\_grupos/`, `06\_indice/`, `07\_classes/` (Zenodo only)	Intermediate and final rasters (GeoTIFF)
The large data folders are not on GitHub. Download them from Zenodo (DOI below). The Zenodo input package uses English folder names; `09\_scripts/00\_setup\_inputs.py` copies them into the layout expected by the scripts:
Zenodo `inputs/`	Expected by the scripts
`A1\_GHI\_LABREN\_INPE/`	`01\_brutos/A1\_GHI\_LABREN/`
`A2\_temperature\_IPEF/`	`01\_brutos/A2\_temperatura\_IPEF/`
`C1C2\_grid\_substations\_EPE/`	`01\_brutos/C1C2\_rede\_subestacoes\_EPE/`
`C3\_roads\_IBGE\_BC250/`	`01\_brutos/C3\_rodovias\_BR/`
`exclusions/`	`01\_brutos/exclusoes/`
`boundaries\_IBGE/`	`01\_brutos/limites\_IBGE/`
`PV\_plants\_EPE/`	`01\_brutos/validacao\_UFV\_EPE/`
`CAR/CAR\_region\_\*.tif`	`01\_brutos/CAR\_regioes/` (Southeast, South, Centre-West)
`CAR/CAR\_BA\_raster\_author.tif`	`01\_brutos/CAR\_shp/CAR\_BA\_raster.tif`
`CAR/states\_rasterized\_0004deg/CAR\_\*.tif`	`02\_grade/CAR\_\*.tif`
The original SICAR polygons are not archived; with the CAR rasters copied by `00\_setup\_inputs.py`, skip `17\_car\_rasterize.py`. `13\_assent\_amzl.py` refers to an analysis of settlements that is not part of the article and can be skipped.
Running
```bash
pip install -r requirements.txt
python 09\_scripts/00\_setup\_inputs.py path/to/inputs
python 09\_scripts/01\_A1\_ghi.py
python 09\_scripts/02\_A2\_temp.py
# ... continue in numeric order up to 19\_figs\_final.py
python 09\_scripts/21\_plants\_csv.py
python 09\_scripts/22\_table6\_value\_added.py
```
`17\_car\_rasterize.py` takes state codes as arguments (for example `python 09\_scripts/17\_car\_rasterize.py PA AM`).
Main outputs
File	Meaning
`05\_grupos/muA.tif`, `muB.tif`	Group memberships (0–1)
`06\_indice/S\_gamma05\_excl.tif`	Suitability index S, γ = 0.5, protected land removed
`06\_indice/S\_gamma03.tif`, `S\_gamma07.tif`	Sensitivity runs
`07\_classes/S\_classes\_excl.tif`	Classes 1 (very low) to 5 (very high)
`07\_classes/hotspots\_ocupacao\_excl.tif`	Classes ≥ 4 split into areas within 10 km of a plant and more than 10 km from operating plants
Input data
All inputs are public. Brazilian government portals are sometimes unreachable from abroad, so the Zenodo deposit keeps a copy of each layer as used, unchanged and under its original licence. The solar atlas data (Pereira et al., 2017, INPE) are CC BY-NC-ND.
Use of generative AI
The scripts were written with the assistance of Claude Opus 5.5 (Anthropic) and were reviewed, run and checked by the author.
Licence
Code: MIT. Derived data (rasters, tables): CC BY 4.0. Input layers keep the licences of their original providers.
How to cite
Frigo, M. M., Gabriel Filho, L. R. A., Siqueira, J. A. C., Gimenes, A. L. V., & Caneppele, F. de L. (2026). Suitability of Brazilian rural properties for utility-scale photovoltaic plants: Output rasters and input layers [dataset]. Zenodo. https://doi.org/10.5281/zenodo.24957108
Code: https://doi.org/10.5281/zenodo.24956988
