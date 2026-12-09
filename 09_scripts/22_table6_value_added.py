"""Table 6 and the substation timing check (Section 3.4): share of the 469 plants captured by the best-rated
5, 10 and 25% of the study area under alternative models, with the area actually selected (ties in discrete layers).
Run from the repository root after 16_exclusoes.py."""
import gc
import numpy as np, pandas as pd, geopandas as gpd, rasterio

P = "./"
def rd(f):
    with rasterio.open(P + f) as r: return r.read(1), r.nodata
S, _ = rd("06_indice/S_gamma05_excl.tif")
with rasterio.open(P + "06_indice/S_gamma05_excl.tif") as r: t, crs, (h, w) = r.transform, r.crs, r.shape
valid = np.isfinite(S)
files = {"muA": "05_grupos/muA.tif", "muB": "05_grupos/muB.tif", "dSE": "02_grade/C_dist_SE_km_x10.tif",
         "A1": "04_fuzzy/A1_mu.tif", "A2": "04_fuzzy/A2_mu.tif", "C1": "04_fuzzy/C1_mu.tif", "C2": "04_fuzzy/C2_mu.tif", "C3": "04_fuzzy/C3_mu.tif"}
for f in files.values():
    a, nd = rd(f); m = np.isfinite(a) if a.dtype.kind == "f" else np.ones(a.shape, bool)
    if nd is not None: m &= a != nd
    valid &= m; del a; gc.collect()
idx = np.flatnonzero(valid)
lat = t.f + t.e * (np.arange(h) + 0.5); R = 6371.0088
row_area = np.radians(t.a) * R**2 * np.abs(np.sin(np.radians(lat + abs(t.e) / 2)) - np.sin(np.radians(lat - abs(t.e) / 2)))
A = row_area[idx // w]
v = {"S": S.ravel()[idx]}; del S; gc.collect()
for k, f in files.items():
    a, _ = rd(f); v[k] = a.ravel()[idx].astype("float32"); del a; gc.collect()
v["dSE"] = -v["dSE"]                                   # closer is better
v["WS"] = (20 * v["A1"] + 7 * v["A2"] + 10 * v["C1"] + 10 * v["C2"] + 5 * v["C3"]) / 52
g = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp").to_crs(crs)
r_, c_ = rasterio.transform.rowcol(t, g.geometry.x.values, g.geometry.y.values)
flat = np.array(r_) * w + np.array(c_); pos = np.searchsorted(idx, flat)
pidx = pos[(pos < len(idx)) & (idx[np.minimum(pos, len(idx) - 1)] == flat)]
print(f"plants in study area: {len(pidx)}")
rows = []
for lab, k in [("Meteorology only (muA)", "muA"), ("Distance to substation", "dSE"), ("Infrastructure group (muB)", "muB"),
               ("Weighted sum of the five criteria", "WS"), ("Full index S (Gamma 0.5)", "S")]:
    x = v[k]; o = np.argsort(-x, kind="stable"); cum = np.cumsum(A[o]) / A.sum(); row = {"model": lab}
    for f in (0.05, 0.10, 0.25):
        thr = x[o][np.searchsorted(cum, f)]
        row[f"plants_top{int(f*100)}"] = round(100 * (x[pidx] >= thr).mean(), 1)
        row[f"area_top{int(f*100)}"] = round(100 * A[x >= thr].sum() / A.sum(), 1)
    rows.append(row)
T = pd.DataFrame(rows); T.to_csv(P + "docs/table6_value_added.csv", index=False); print(T.to_string(index=False))
# substation timing check
u = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp").to_crs(5880)
s = gpd.read_file(P + "01_brutos/C1C2_rede_subestacoes_EPE/SE_base_existente.shp").to_crs(5880)
u["py"] = pd.to_datetime(u["ini_oper"], errors="coerce").dt.year; s["sy"] = pd.to_numeric(s["Ano_Opera"], errors="coerce")
j = gpd.sjoin_nearest(u, s[["sy", "geometry"]], distance_col="d"); j = j[~j.index.duplicated()]
near = j[j.d <= 10000]; both = near.dropna(subset=["py", "sy"]); both = both[both.sy > 0]
print(f"within 10 km: {len(near)} | with both dates: {len(both)} | substation older: {(both.sy < both.py).sum()} ({100*(both.sy < both.py).mean():.1f}%)")
