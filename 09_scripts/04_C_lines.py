"""Distance to high-voltage transmission lines (EPE, Linhas de Transmissao - Base Existente, >=230 kV)."""
import sys, numpy as np, geopandas as gpd, rasterio
sys.path.insert(0, "./09_scripts")
from dist import distance_km

P = "./"
g = gpd.read_file(P + "01_brutos/C1C2_rede_subestacoes_EPE/LT_base_existente.shp")
print("lines:", len(g), " voltages (kV):", sorted(g.Tensao.unique()))
d = distance_km(g, P + "02_grade/C_dist_LT_km.tif")
with rasterio.open(P + "04_fuzzy/A1_mu.tif") as r:
    br = np.isfinite(r.read(1))
v = d[br]
print("distance to lines within Brazil (km): p10 %.1f  median %.1f  p90 %.1f  max %.1f" % tuple(np.percentile(v, [10, 50, 90, 100])))
for lo, hi in [(0, 10), (10, 15), (15, 20), (20, 25), (25, 1e9)]:
    print(f"  {lo}-{hi if hi < 1e9 else 'inf'} km: {100 * ((v >= lo) & (v < hi)).mean():5.2f}%")
