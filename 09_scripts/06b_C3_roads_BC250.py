"""C.3 distance to roads: IBGE BC250 (rod_trecho_rodoviario_l; federal, state and municipal).
Kept: built/operational roads (Rodovia, Autoestrada) with paved or primary (gravel) surface.
Dropped: abandoned/planned/destroyed/non-operational segments and natural-bed (dirt) tracks."""
import sys, numpy as np, geopandas as gpd, rasterio
sys.path.insert(0, "./09_scripts")
from dist import distance_km, read_km
from grid import PROFILE
P = "./"
g = gpd.read_file(P + "01_brutos/C3_rodovias_BR/Estradas_BR.gpkg")
keep = (g.tipovia.isin(["Rodovia", "Autoestrada"]) & ~g.situacaofisica.isin(["Abandonada", "Planejada", "Destruída", "Em construção"])
        & (g.operacional != "Não") & g.revestimento.isin(["Pavimentado", "Revestimento primário (solto)"]))
gk = g[keep]
print(f"segments kept {keep.sum():,} of {len(g):,} | {gk.to_crs(5880).length.sum()/1000:,.0f} km | surface {gk.revestimento.value_counts().to_dict()}")
print("jurisdiction:", gk.jurisdicao.value_counts().to_dict())
distance_km(gk, P + "02_grade/C3_dist_rod_km.tif")
d = read_km(P + "02_grade/C3_dist_rod_km.tif")
with rasterio.open(P + "04_fuzzy/A1_mu.tif") as r: br = np.isfinite(r.read(1))
s = np.full(d.shape, 255, "uint8")
s[br & (d > 6)] = 0; s[br & (d > 4) & (d <= 6)] = 1; s[br & (d > 2) & (d <= 4)] = 2
s[br & (d >= 1) & (d <= 2)] = 3; s[br & (d < 1)] = 4
with rasterio.open(P + "03_notas/C3_nota.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(s, 1)
mu = np.where(s == 255, np.nan, s / 4).astype("float32")
with rasterio.open(P + "04_fuzzy/C3_mu.tif", "w", **dict(PROFILE, dtype="float32", nodata=np.nan)) as o: o.write(mu, 1)
v = d[br]; print("roads km: p10 %.1f median %.1f p90 %.1f max %.1f" % tuple(np.nanpercentile(v, [10, 50, 90, 100])))
v = s[br]; print("C.3 score shares:", {k: round(100 * (v == k).mean(), 2) for k in range(5)})
