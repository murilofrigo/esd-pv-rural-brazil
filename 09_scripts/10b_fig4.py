import sys, numpy as np, geopandas as gpd
sys.path.insert(0, "./09_scripts")
from figstyle import *
import rasterio as _rio2
P = "./"; O = P + "08_figuras/"
C, e = read(P + "07_classes/S_classes_excl.tif")
X, _ = read(P + "02_grade/EXC_total.tif"); XM = (X == 1)
_gpd = gpd

# Fig. 4 – classes within CAR rural properties, Legal Amazon outline
car = _rio2.open(P + "02_grade/CAR_Brasil.tif").read(1)[::2, ::2] == 1
C4 = C.copy(); C4[~car] = np.nan
fig, ax = frame("Fig. 4 – Suitability classes within CAR rural properties")
ax.imshow(np.where(XM, 1.0, np.nan), cmap=ListedColormap(["#d9d9d9"]), extent=e, interpolation="nearest")
ax.imshow(C4, cmap=ListedColormap(CLS), vmin=.5, vmax=5.5, extent=e, interpolation="nearest")
_gpd.read_file(P + "01_brutos/limites_IBGE/amazonia_legal.shp").boundary.plot(ax=ax, color="k", linewidth=1.2, linestyle="--")
lab4 = ["Very low · 39.6%", "Low · 26.2%", "Moderate · 18.6%", "High · 14.0%", "Very high · 1.6%"]
legend(ax, [Patch(color=c, label=l) for c, l in zip(CLS, lab4)] + [Patch(color="#d9d9d9", label="Excluded areas"),
       plt.Line2D([], [], color="k", ls="--", lw=1.2, label="Legal Amazon")], "PV suitability in CAR properties")
ax.set_xlim(*XL); ax.set_ylim(*YL)
save(fig, O + "fig4_CAR.png")
