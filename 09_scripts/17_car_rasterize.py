"""Rasterize CAR property polygons (SICAR AREA_IMOVEL; only .shp received, CRS assumed SIRGAS 2000) to the common grid: 1 = inside a property."""
import os, sys, glob, numpy as np, rasterio, pyogrio
os.environ["SHAPE_RESTORE_SHX"] = "YES"
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH
P = "./"
UFS = sys.argv[1:] or None
for f in sorted(glob.glob(P + "01_brutos/CAR_shp/CAR_*.shp")):
    if UFS and os.path.basename(f)[4:6] not in UFS: continue
    uf = os.path.basename(f)[4:6]
    g = pyogrio.read_dataframe(f, columns=[])
    g = g[g.geometry.notna()]
    b = g.geometry.bounds; ok = (b.minx >= -75) & (b.maxx <= -28) & (b.miny >= -35) & (b.maxy <= 6)
    if (~ok).sum(): print(uf, "dropped", int((~ok).sum()), "polygons with coordinates outside Brazil (not in SIRGAS 2000 degrees)")
    g = g[ok]
    m = rasterize(((x, 1) for x in g.geometry), out_shape=(HEIGHT, WIDTH), transform=TRANSFORM, fill=0, dtype="uint8")
    with rasterio.open(P + f"02_grade/CAR_{uf}.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(m, 1)
    print(uf, len(g), "polygons,", int(m.sum()), "cells")
