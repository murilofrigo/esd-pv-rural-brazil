"""CAR masks by region on the common grid and Table 4 (class shares within CAR properties, with exclusions)."""
import sys, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH, CRS
P = "./"
def regrid(path, thr=0):
    m = np.zeros((HEIGHT, WIDTH), "uint8")
    with rasterio.open(path) as r:
        reproject((r.read(1) > thr).astype("uint8"), m, src_transform=r.transform, src_crs=r.crs, dst_transform=TRANSFORM, dst_crs=CRS, resampling=Resampling.nearest)
    return m == 1
uf = lambda u: rasterio.open(P + f"02_grade/CAR_{u}.tif").read(1) == 1
BA = regrid(P + "01_brutos/CAR_shp/CAR_BA_raster.tif")
with rasterio.open(P + "02_grade/CAR_BA.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(BA.astype("uint8"), 1)
R = {"North": uf("AC") | uf("AM") | uf("AP") | uf("PA") | uf("RO") | uf("RR") | uf("TO"),
     "Northeast": BA | uf("MA") | uf("PI") | uf("CE") | uf("RN") | uf("PB") | uf("PE") | uf("AL") | uf("SE"),
     "Southeast": regrid(P + "01_brutos/CAR_regioes/4bb13b01-sudeste_area.tif"),
     "South": regrid(P + "01_brutos/CAR_regioes/6d0e890a-Sul_R.tif") | uf("PR"),
     "Centre-West": regrid(P + "01_brutos/CAR_regioes/9a7d7e02-Centro_oeste_R.tif")}
L = rasterio.open(P + "02_grade/amazonia_legal.tif").read(1) == 1
allcar = np.zeros((HEIGHT, WIDTH), bool)
for k in ["North", "Northeast", "Southeast", "South", "Centre-West"]: R[k] = R[k] & ~allcar if k != "North" else R[k]; allcar |= R[k]
R["Legal Amazon"] = allcar & L; R["Brazil"] = allcar
with rasterio.open(P + "02_grade/CAR_Brasil.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(allcar.astype("uint8"), 1)
C = rasterio.open(P + "07_classes/S_classes_excl.tif").read(1); S = rasterio.open(P + "06_indice/S_gamma05_excl.tif").read(1)
H = rasterio.open(P + "07_classes/hotspots_ocupacao_excl.tif").read(1)
muA = rasterio.open(P + "05_grupos/muA.tif").read(1); muB = rasterio.open(P + "05_grupos/muB.tif").read(1)
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], C.shape)
rows = []
for k, m in R.items():
    raw = A[m].sum(); m = m & (C != 255); t = A[m].sum()
    sh = [100 * A[m & (C == c)].sum() / t for c in range(1, 6)]
    rows.append([k, raw, t, *sh, sh[3] + sh[4], 100 * A[m & (S == 0)].sum() / t, np.average(muA[m], weights=A[m]), np.average(muB[m], weights=A[m]), A[m & (H == 1)].sum()])
import pandas as pd
df = pd.DataFrame(rows, columns=["region", "CAR_km2", "CAR_after_excl_km2", "very_low", "low", "moderate", "high", "very_high", "high_plus_very_high", "S0_pct", "muA", "muB", "vacant_hotspot_km2"])
pd.set_option("display.width", 250); print(df.round(2).to_string(index=False))
df.round(3).to_csv(P + "00_docs/tabela4_CAR.csv", index=False)
