"""Fill thin coastal/border gaps of A.2 by nearest neighbour (within the GHI footprint),
then group A: muA = (20*muA1 + 7*muA2) / 27  (IRENA Table IV-1 weights, weighted sum)."""
import sys, numpy as np, rasterio
from scipy import ndimage
sys.path.insert(0, "./09_scripts")
from grid import PROFILE

P = "./"
with rasterio.open(P + "03_notas/A2_nota.tif") as r:
    s2 = r.read(1)
with rasterio.open(P + "04_fuzzy/A1_mu.tif") as r:
    mu1 = r.read(1)
brazil = np.isfinite(mu1)
gap = brazil & (s2 == 255)
idx = ndimage.distance_transform_edt(s2 == 255, return_distances=False, return_indices=True)
s2f = s2.copy()
s2f[gap] = s2[idx[0][gap], idx[1][gap]]
s2f[~brazil] = 255
print("A.2 cells filled by nearest neighbour:", int(gap.sum()), f"({100 * gap.sum() / brazil.sum():.2f}% of Brazil)")

with rasterio.open(P + "03_notas/A2_nota_filled.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as d:
    d.write(s2f, 1)
mu2 = np.where(s2f != 255, s2f / 4.0, np.nan).astype("float32")
with rasterio.open(P + "04_fuzzy/A2_mu.tif", "w", **dict(PROFILE, dtype="float32", nodata=np.nan)) as d:
    d.write(mu2, 1)

muA = ((20 * mu1 + 7 * mu2) / 27).astype("float32")
with rasterio.open(P + "05_grupos/muA.tif", "w", **dict(PROFILE, dtype="float32", nodata=np.nan)) as d:
    d.write(muA, 1)

v = muA[np.isfinite(muA)]
print("muA cells:", v.size, " min %.3f mean %.3f max %.3f" % (v.min(), v.mean(), v.max()))
print("distinct values:", np.unique(np.round(v, 4)).size)
for lo, hi, n in [(0, .2, "0.0-0.2"), (.2, .4, "0.2-0.4"), (.4, .6, "0.4-0.6"), (.6, .8, "0.6-0.8"), (.8, 1.01, "0.8-1.0")]:
    sel = (v >= lo) & (v < hi) if lo > 0 else (v <= hi)
    print(f"  {n}: {100 * sel.mean():5.2f}%")
