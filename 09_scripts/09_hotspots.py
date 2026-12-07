"""Hotspots (high and very high classes): consolidated (<= R km from an existing utility-scale PV plant) vs vacant (opportunity)."""
import sys, numpy as np, rasterio, geopandas as gpd
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT
from dist import distance_km
P = "./"; R = 10.0
with rasterio.open(P + "07_classes/S_classes.tif") as r: C = r.read(1)
g = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
d = distance_km(g, P + "02_grade/dist_UFV_km.tif")
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], C.shape)
near = d <= R
for k, nm in [(5, "very high"), (4, "high")]:
    m = C == k; tot = A[m].sum(); c = A[m & near].sum()
    print(f"{nm:10s}: {tot:9,.0f} km2 | consolidated (<= {R:.0f} km of a plant) {c:8,.0f} km2 ({100*c/tot:4.1f}%) | vacant {tot-c:9,.0f} km2 ({100*(tot-c)/tot:4.1f}%)")
o = np.full(C.shape, 255, "uint8"); v = C != 255
o[v] = 0
o[v & (C >= 4) & ~near] = 1   # vacant hotspot = opportunity
o[v & (C >= 4) & near] = 2    # consolidated hotspot
with rasterio.open(P + "07_classes/hotspots_ocupacao.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as f: f.write(o, 1)
