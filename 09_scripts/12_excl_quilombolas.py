"""Exclusion layer: quilombola territories (INCRA). Rasterized on the common grid (1 = excluded). Annulled titles dropped."""
import sys, numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH
P = "./"
g = gpd.read_file(P + "01_brutos/exclusoes/quilombolas.shp")
g = g[g.fase.fillna("") != "TITULO ANULADO"]
print("polygons kept:", len(g), "| phases:", g.fase.value_counts(dropna=False).to_dict())
m = rasterize(((geom, 1) for geom in g.geometry), out_shape=(HEIGHT, WIDTH), transform=TRANSFORM, fill=0, dtype="uint8")
with rasterio.open(P + "02_grade/EXC_quilombolas.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(m, 1)
with rasterio.open(P + "07_classes/S_classes.tif") as r: C = r.read(1)
with rasterio.open(P + "07_classes/hotspots_ocupacao.tif") as r: H = r.read(1)
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], C.shape)
x = (m == 1) & (C != 255)
print(f"excluded area: {A[x].sum():,.0f} km2")
for k, nm in [(5, "very high"), (4, "high")]:
    t = A[C == k].sum(); e = A[x & (C == k)].sum(); print(f"  {nm}: {e:,.0f} km2 of {t:,.0f} ({100*e/t:.2f}%)")
for k, nm in [(1, "vacant hotspots"), (2, "consolidated hotspots")]:
    t = A[H == k].sum(); e = A[x & (H == k)].sum(); print(f"  {nm}: {e:,.0f} km2 of {t:,.0f} ({100*e/t:.2f}%)")
u = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
rr, cc = rasterio.transform.rowcol(TRANSFORM, u.geometry.x.values, u.geometry.y.values)
print("existing plants inside quilombola areas:", int(m[np.array(rr), np.array(cc)].sum()))
