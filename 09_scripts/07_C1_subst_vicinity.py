"""C.1 availability of substation (IRENA, binary): 4 if an existing substation lies within R km, else 0."""
import sys, numpy as np, rasterio
sys.path.insert(0, "./09_scripts")
from dist import read_km
from grid import PROFILE
R = 10.0
P = "./"
d = read_km(P + "02_grade/C_dist_SE_km.tif")
with rasterio.open(P + "04_fuzzy/A1_mu.tif") as r: br = np.isfinite(r.read(1))
s = np.full(d.shape, 255, "uint8"); s[br] = np.where(d[br] < R, 4, 0)
with rasterio.open(P + "03_notas/C1_nota.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(s, 1)
mu = np.where(s == 255, np.nan, s / 4).astype("float32")
with rasterio.open(P + "04_fuzzy/C1_mu.tif", "w", **dict(PROFILE, dtype="float32", nodata=np.nan)) as o: o.write(mu, 1)
print(f"C.1 (R = {R} km): score 4 = {100*(s[br]==4).mean():.2f}%  score 0 = {100*(s[br]==0).mean():.2f}%")
