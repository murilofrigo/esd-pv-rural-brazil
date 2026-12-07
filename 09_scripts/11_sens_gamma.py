"""Sensitivity of S to gamma (0.3, 0.5, 0.7). Convention: S = (fuzzy sum)^g * (fuzzy product)^(1-g) (Bonham-Carter, 1994): g -> 1 compensatory, g -> 0 restrictive."""
import sys, numpy as np, rasterio, geopandas as gpd
from rasterio.warp import reproject, Resampling
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH, CRS
P = "./"
rd = lambda f: rasterio.open(P + f).read(1)
muA, muB = rd("05_grupos/muA.tif"), rd("05_grupos/muB.tif")
v = np.isfinite(muA) & np.isfinite(muB)
prod = muA * muB; fsum = 1 - (1 - muA) * (1 - muB)
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], muA.shape)
g = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
rr, cc = rasterio.transform.rowcol(TRANSFORM, g.geometry.x.values, g.geometry.y.values)
regs = {}
for nm, f in [("Southeast", "4bb13b01-sudeste_area"), ("South", "6d0e890a-Sul_R"), ("Centre-West", "9a7d7e02-Centro_oeste_R")]:
    with rasterio.open(P + f"01_brutos/CAR_regioes/{f}.tif") as r:
        m = np.zeros((HEIGHT, WIDTH), "uint8")
        reproject((r.read(1) > 0).astype("uint8"), m, src_transform=r.transform, src_crs=r.crs, dst_transform=TRANSFORM, dst_crs=CRS, resampling=Resampling.nearest)
    regs[nm] = (m == 1) & v
tot = A[v].sum()
for G in (0.3, 0.5, 0.7):
    S = (fsum ** G) * (prod ** (1 - G))
    if G != 0.5:
        with rasterio.open(P + f"06_indice/S_gamma{int(G*10):02d}.tif", "w", **dict(PROFILE, dtype="float32", nodata=np.nan)) as o: o.write(np.where(v, S, np.nan).astype("float32"), 1)
    cls = np.clip(np.floor(S / 0.2), 0, 4) + 1
    sh = [100 * A[v & (cls == k)].sum() / tot for k in range(1, 6)]
    sp = S[np.array(rr), np.array(cc)]; cp = cls[np.array(rr), np.array(cc)]
    print(f"\ngamma {G}: mean S {np.average(S[v], weights=A[v]):.3f} | classes VL/L/M/H/VH % = " + " / ".join(f"{x:.1f}" for x in sh) + f" | H+VH {sh[3]+sh[4]:.1f}%")
    print(f"  plants: S>=0.5 {100*(sp>=0.5).mean():.1f}% (territory {100*A[v&(S>=0.5)].sum()/tot:.1f}%) | in VH {100*(cp==5).mean():.1f}% -> ratio {100*(cp==5).mean()/sh[4]:.1f}x | in H+VH {100*(cp>=4).mean():.1f}%")
    out = []
    for nm, m in regs.items():
        t = A[m].sum(); hv = 100 * A[m & (cls >= 4)].sum() / t; out.append((nm, hv, np.average(S[m], weights=A[m])))
    print("  CAR regions (H+VH %, mean S): " + "; ".join(f"{n} {h:.1f}% / {s:.3f}" for n, h, s in sorted(out, key=lambda x: -x[1])))
print(f"\nS = 0 (mu B = 0, any gamma < 1): {100*A[v&(prod==0)].sum()/tot:.1f}% of territory")
