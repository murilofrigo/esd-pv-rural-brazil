"""Common grid for all layers of the ESD article (SIRGAS 2000, 0.004 deg)."""
from rasterio.transform import from_origin

CRS = "EPSG:4674"          # SIRGAS 2000, geographic
RES = 0.004                # degrees (~440 m at the equator)
LEFT, TOP = -74.0, 5.352
WIDTH, HEIGHT = 9828, 9776  # right = -34.688, bottom = -33.752
TRANSFORM = from_origin(LEFT, TOP, RES, RES)

PROFILE = dict(driver="GTiff", crs=CRS, transform=TRANSFORM, width=WIDTH, height=HEIGHT,
               count=1, compress="deflate", tiled=True, blockxsize=512, blockysize=512)
