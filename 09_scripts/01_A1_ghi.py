"""A.1 Annual solar irradiation (GHI) -> IRENA score 0-4 -> fuzzy membership.

Source: LABREN/INPE, Atlas Brasileiro de Energia Solar (2nd ed.), global_horizontal_means.shp
Field ANNUAL = mean daily GHI in Wh/m2.day (0.1 deg polygons).
IRENA (2016) Table IV-2, A.1: <1650 -> 0; 1650-1700 -> 1; 1700-1750 -> 2; 1750-1800 -> 3; >1800 -> 4 (kWh/m2.yr).
"""
import sys, numpy as np, geopandas as gpd, rasterio
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, WIDTH, HEIGHT, CRS

P = "./"
g = gpd.read_file(P + "01_brutos/A1_GHI_LABREN/global_horizontal_means.shp").to_crs(CRS)
g["GHI_kWh"] = g["ANNUAL"] * 365 / 1000.0
print("countries:", g["COUNTRY"].value_counts().to_dict())
print("GHI kWh/m2.yr: min %.0f  mean %.0f  max %.0f" % (g.GHI_kWh.min(), g.GHI_kWh.mean(), g.GHI_kWh.max()))

ghi = rasterize(((geom, v) for geom, v in zip(g.geometry, g.GHI_kWh)), out_shape=(HEIGHT, WIDTH),
                transform=TRANSFORM, fill=np.nan, dtype="float32")
valid = np.isfinite(ghi)

score = np.full(ghi.shape, 255, dtype="uint8")
score[valid & (ghi < 1650)] = 0
score[valid & (ghi >= 1650) & (ghi < 1700)] = 1
score[valid & (ghi >= 1700) & (ghi < 1750)] = 2
score[valid & (ghi >= 1750) & (ghi <= 1800)] = 3
score[valid & (ghi > 1800)] = 4
mu = np.where(valid, score / 4.0, np.nan).astype("float32")

for path, arr, dtype, nd in [("02_grade/A1_GHI_kWh.tif", ghi, "float32", np.nan),
                             ("03_notas/A1_nota.tif", score, "uint8", 255),
                             ("04_fuzzy/A1_mu.tif", mu, "float32", np.nan)]:
    prof = dict(PROFILE, dtype=dtype, nodata=nd)
    with rasterio.open(P + path, "w", **prof) as dst:
        dst.write(arr, 1)

n = valid.sum()
print("valid cells:", n)
for s in range(5):
    print(f"  score {s}: {100 * (score == s).sum() / n:5.2f}%")
