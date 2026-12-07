import sys, numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH
P = "./"
def ras(gdf, out):
    m = rasterize(((g, 1) for g in gdf.geometry if g is not None), out_shape=(HEIGHT, WIDTH), transform=TRANSFORM, fill=0, dtype="uint8")
    with rasterio.open(out, "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(m, 1)
    return m
a = gpd.read_file(P + "01_brutos/exclusoes/assentamentos.shp"); a = a[a.geometry.notna()]; a["geometry"] = a.geometry.make_valid()
AS = ras(a, P + "02_grade/assentamentos.tif")
L = ras(gpd.read_file(P + "01_brutos/limites_IBGE/amazonia_legal.shp"), P + "02_grade/amazonia_legal.tif")
with rasterio.open(P + "07_classes/S_classes.tif") as r: C = r.read(1)
with rasterio.open(P + "07_classes/hotspots_ocupacao.tif") as r: H = r.read(1)
with rasterio.open(P + "06_indice/S_gamma05.tif") as r: S = r.read(1)
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], C.shape)
v = C != 255
u = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
rr, cc = [np.array(x) for x in rasterio.transform.rowcol(TRANSFORM, u.geometry.x.values, u.geometry.y.values)]
for nm, m in [("Settlements", AS == 1), ("Legal Amazon", L == 1), ("Brazil outside Legal Amazon", (L == 0) & v)]:
    m = m & v; t = A[m].sum()
    sh = [100 * A[m & (C == k)].sum() / t for k in range(1, 6)]
    print(f"\n{nm}: {t:,.0f} km2 | VL/L/M/H/VH % = " + " / ".join(f"{x:.2f}" for x in sh) + f" | H+VH {sh[3]+sh[4]:.2f}% | mean S {np.average(S[m], weights=A[m]):.3f} | S=0 {100*A[m&(S==0)].sum()/t:.1f}%")
    print(f"  vacant hotspots {A[m&(H==1)].sum():,.0f} km2 | consolidated {A[m&(H==2)].sum():,.0f} km2 | plants inside {int(m[rr,cc].sum())}")
