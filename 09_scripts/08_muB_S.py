"""Group C aggregation (muB), fuzzy Gamma between groups (S), semantic classes. C.3 provisional (federal SNV only)."""
import sys, numpy as np, rasterio
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH
P = "./"
rd = lambda f: rasterio.open(P + f).read(1)
c1, c2, c3, muA = rd("04_fuzzy/C1_mu.tif"), rd("04_fuzzy/C2_mu.tif"), rd("04_fuzzy/C3_mu.tif"), rd("05_grupos/muA.tif")
muB = (10 * c1 + 10 * c2 + 5 * c3) / 25
G = 0.5
prod = muA * muB
fsum = 1 - (1 - muA) * (1 - muB)
S = (prod ** (1 - G)) * (fsum ** G)
f32 = dict(PROFILE, dtype="float32", nodata=np.nan)
with rasterio.open(P + "05_grupos/muB.tif", "w", **f32) as o: o.write(muB.astype("float32"), 1)
with rasterio.open(P + "06_indice/S_gamma05.tif", "w", **f32) as o: o.write(S.astype("float32"), 1)
cls = np.full(S.shape, 255, "uint8"); v = np.isfinite(S)
cls[v] = np.clip(np.floor(S[v] / 0.2), 0, 4).astype("uint8") + 1   # 1..5 = very low .. very high
with rasterio.open(P + "07_classes/S_classes.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(cls, 1)
# cell area (km2) by latitude, GRS80 approx via spherical cos(lat) on authalic radius
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
R = 6371.0072
area = (np.deg2rad(0.004) * R) ** 2 * np.cos(np.deg2rad(lat))
A = np.broadcast_to(area[:, None], S.shape)
tot = A[v].sum()
print("valid cells", v.sum(), "| area %.0f km2" % tot)
print("muB mean %.3f | distinct %d" % (np.nanmean(muB), len(np.unique(muB[np.isfinite(muB)]))))
print("S mean %.3f median %.3f | S=0: %.2f%% | S>=0.5: %.2f%%" % (np.nanmean(S), np.nanmedian(S), 100*A[v & (S == 0)].sum()/tot, 100*A[v & (S >= 0.5)].sum()/tot))
names = ["very low (0-0.2)", "low (0.2-0.4)", "moderate (0.4-0.6)", "high (0.6-0.8)", "very high (0.8-1)"]
for k in range(1, 6):
    a = A[cls == k].sum(); print(f"  {names[k-1]:20s} {a/1e3:10.1f} thousand km2  {100*a/tot:6.2f}%")
