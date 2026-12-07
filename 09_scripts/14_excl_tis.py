import sys, numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH
P = "./"
g = gpd.read_file(P + "01_brutos/exclusoes/tis.shp", encoding="latin1")
m = rasterize(((x, 1) for x in g.geometry), out_shape=(HEIGHT, WIDTH), transform=TRANSFORM, fill=0, dtype="uint8")
with rasterio.open(P + "02_grade/EXC_tis.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(m, 1)
Q = rasterio.open(P + "02_grade/EXC_quilombolas.tif").read(1)
C = rasterio.open(P + "07_classes/S_classes.tif").read(1); H = rasterio.open(P + "07_classes/hotspots_ocupacao.tif").read(1)
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], C.shape)
u = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
rr, cc = [np.array(x) for x in rasterio.transform.rowcol(TRANSFORM, u.geometry.x.values, u.geometry.y.values)]
for nm, x in [("Indigenous lands", m == 1), ("Quilombola + indigenous", (m == 1) | (Q == 1))]:
    x = x & (C != 255)
    print(f"\n{nm}: {A[x].sum():,.0f} km2 ({100*A[x].sum()/A[C!=255].sum():.1f}% of territory) | plants inside {int(x[rr,cc].sum())}")
    for k, n in [(5, "very high"), (4, "high")]:
        t = A[C == k].sum(); e = A[x & (C == k)].sum(); print(f"  {n}: {e:,.0f} of {t:,.0f} km2 ({100*e/t:.2f}%)")
    t = A[H == 1].sum(); e = A[x & (H == 1)].sum(); print(f"  vacant hotspots: {e:,.0f} of {t:,.0f} km2 ({100*e/t:.2f}%)")
