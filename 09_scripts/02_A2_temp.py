"""A.2 Annual mean ambient temperature -> IRENA score 0-4 -> fuzzy membership.

Source: IPEF geodatabase, Temp_Med_BR.shp (polygons, field DN = annual mean temperature, integer deg C, WGS84).
IRENA (2016) Table IV-2, A.2: >26 -> 0; 25-26 -> 1; 24-24.9 -> 2; 23-23.9 -> 3; <23 -> 4.
With integer values: DN>=27 -> 0; DN 25-26 -> 1; DN 24 -> 2; DN 23 -> 3; DN<=22 -> 4.
"""
import sys, numpy as np, geopandas as gpd, rasterio
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, WIDTH, HEIGHT, CRS

P = "./"
g = gpd.read_file(P + "01_brutos/A2_temperatura_IPEF/Temp_Med_BR.shp").to_crs(CRS)
print("DN values:", sorted(g.DN.unique()))

t = rasterize(((geom, float(v)) for geom, v in zip(g.geometry, g.DN)), out_shape=(HEIGHT, WIDTH),
              transform=TRANSFORM, fill=np.nan, dtype="float32")
valid = np.isfinite(t)

score = np.full(t.shape, 255, dtype="uint8")
score[valid & (t >= 27)] = 0
score[valid & (t >= 25) & (t <= 26)] = 1
score[valid & (t == 24)] = 2
score[valid & (t == 23)] = 3
score[valid & (t <= 22)] = 4
mu = np.where(valid, score / 4.0, np.nan).astype("float32")

for path, arr, dtype, nd in [("02_grade/A2_temp_C.tif", t, "float32", np.nan),
                             ("03_notas/A2_nota.tif", score, "uint8", 255),
                             ("04_fuzzy/A2_mu.tif", mu, "float32", np.nan)]:
    with rasterio.open(P + path, "w", **dict(PROFILE, dtype=dtype, nodata=nd)) as dst:
        dst.write(arr, 1)

n = valid.sum()
print("valid cells:", n)
for s in range(5):
    print(f"  score {s}: {100 * (score == s).sum() / n:5.2f}%")

with rasterio.open(P + "04_fuzzy/A1_mu.tif") as r:
    a1 = np.isfinite(r.read(1))
print("cells with GHI but no temperature:", int((a1 & ~valid).sum()),
      " temperature but no GHI:", int((valid & ~a1).sum()))
