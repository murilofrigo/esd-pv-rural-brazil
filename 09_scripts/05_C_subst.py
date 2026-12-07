"""Distance to substations (EPE, Subestacoes - Base Existente) and C.2 = min(dist lines, dist substations), IRENA bands."""
import sys, numpy as np, geopandas as gpd, rasterio
sys.path.insert(0, "./09_scripts")
from dist import distance_km, read_km
from grid import PROFILE
P = "./"
g = gpd.read_file(P + "01_brutos/C1C2_rede_subestacoes_EPE/SE_base_existente.shp")
print("substations:", len(g))
dse = distance_km(g, P + "02_grade/C_dist_SE_km.tif")
dlt = read_km(P + "02_grade/C_dist_LT_km.tif")
with rasterio.open(P + "04_fuzzy/A1_mu.tif") as r: br = np.isfinite(r.read(1))
d = np.fmin(dlt, dse)
with rasterio.open(P + "02_grade/C2_dist_rede_km_x10.tif", "w", **dict(PROFILE, dtype="uint16", nodata=65535, predictor=2)) as o: o.write(np.where(np.isnan(d), 65535, np.round(d * 10)).astype("uint16"), 1)
s = np.full(d.shape, 255, "uint8")
s[br & (d > 25)] = 0; s[br & (d > 20) & (d <= 25)] = 1; s[br & (d > 15) & (d <= 20)] = 2
s[br & (d >= 10) & (d <= 15)] = 3; s[br & (d < 10)] = 4
with rasterio.open(P + "03_notas/C2_nota.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(s, 1)
mu = np.where(s == 255, np.nan, s / 4).astype("float32")
with rasterio.open(P + "04_fuzzy/C2_mu.tif", "w", **dict(PROFILE, dtype="float32", nodata=np.nan)) as o: o.write(mu, 1)
for name, v in [("substations", dse[br]), ("C.2 min(line, SE)", d[br])]:
    print(name, "km: p10 %.1f median %.1f p90 %.1f max %.1f" % tuple(np.percentile(v, [10, 50, 90, 100])))
v = s[br]
print("C.2 score shares:", {k: round(100 * (v == k).mean(), 2) for k in range(5)})
