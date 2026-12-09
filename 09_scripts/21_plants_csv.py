"""Samples the final rasters at the 469 utility-scale PV plants (EPE) and writes docs/validacao_UFV.csv
(also archived on Zenodo as outputs/pv_plants_vs_index.csv). Run from the repository root after 16_exclusoes.py."""
import numpy as np, pandas as pd, geopandas as gpd, rasterio

P = "./"
g = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
layers = {"S": "06_indice/S_gamma05_excl.tif", "muA": "05_grupos/muA.tif", "muB": "05_grupos/muB.tif",
          "C1": "04_fuzzy/C1_mu.tif", "C2": "04_fuzzy/C2_mu.tif", "C3": "04_fuzzy/C3_mu.tif"}
with rasterio.open(P + layers["S"]) as r:
    gg = g.to_crs(r.crs)
xy = [(p.x, p.y) for p in gg.geometry]
out = g.drop(columns="geometry").copy()
out["MW"] = pd.to_numeric(out["Potencia"], errors="coerce") / 1000.0
for k, f in layers.items():
    with rasterio.open(P + f) as r:
        out[k] = np.array([v[0] for v in r.sample(xy)], dtype="float64")
out.insert(out.columns.get_loc("S") + 1, "cls", np.clip(np.floor(out["S"] / 0.2), 0, 4) + 1)  # 1..5 = very low .. very high
out.to_csv(P + "docs/validacao_UFV.csv", index=False)
print(f"plants {len(out)} | S>=0.5 {(out.S >= 0.5).sum()} ({100*(out.S >= 0.5).mean():.1f}%) | very high {(out.cls == 5).sum()} ({100*(out.cls == 5).mean():.1f}%)")
