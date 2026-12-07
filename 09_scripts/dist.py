"""Euclidean distance (km) from vector features, computed in a metric CRS and brought back to the common grid.
Metric CRS: SIRGAS 2000 / Brazil Polyconic (EPSG:5880), 500 m cells."""
import sys, numpy as np, geopandas as gpd, rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from scipy import ndimage
sys.path.insert(0, "./09_scripts")
from grid import PROFILE, TRANSFORM, WIDTH, HEIGHT, CRS

MCRS, MRES = "EPSG:5880", 500.0

def metric_grid():
    import pyproj
    t = pyproj.Transformer.from_crs(CRS, MCRS, always_xy=True)
    lon = np.linspace(-74.0, -34.688, 200); lat = np.linspace(-33.752, 5.352, 200)
    LO, LA = np.meshgrid(lon, lat)
    x, y = t.transform(LO, LA)
    x0, x1 = np.floor(x.min() / MRES) * MRES - 50000, np.ceil(x.max() / MRES) * MRES + 50000
    y0, y1 = np.floor(y.min() / MRES) * MRES - 50000, np.ceil(y.max() / MRES) * MRES + 50000
    w, h = int((x1 - x0) / MRES), int((y1 - y0) / MRES)
    return from_origin(x0, y1, MRES, MRES), w, h

def distance_km(gdf, out_path):
    tr, w, h = metric_grid()
    g = gdf.to_crs(MCRS)
    feat = rasterize(((geom, 1) for geom in g.geometry), out_shape=(h, w), transform=tr,
                     fill=0, all_touched=True, dtype="uint8")
    d = ndimage.distance_transform_edt(feat == 0, sampling=MRES).astype("float32") / 1000.0
    out = np.full((HEIGHT, WIDTH), np.nan, dtype="float32")
    reproject(d, out, src_transform=tr, src_crs=MCRS, dst_transform=TRANSFORM, dst_crs=CRS,
              resampling=Resampling.bilinear, dst_nodata=np.nan)
    out_path = out_path.replace(".tif", "_x10.tif")
    b = np.where(np.isnan(out), 65535, np.round(out * 10)).astype("uint16")
    with rasterio.open(out_path, "w", **dict(PROFILE, dtype="uint16", nodata=65535, predictor=2)) as dst:
        dst.write(b, 1); dst.update_tags(1, units="km x 10 (divide by 10)")
    print(out_path, "metric grid", w, "x", h, "| features rasterized:", int(feat.sum()))
    return out

def read_km(path):
    """Read a distance raster stored as uint16 km x 10; returns float32 km (nan = nodata)."""
    path = path if path.endswith("_x10.tif") else path.replace(".tif", "_x10.tif")
    with rasterio.open(path) as r:
        a = r.read(1).astype("float32")
    a[a == 65535] = np.nan
    return a / 10.0
