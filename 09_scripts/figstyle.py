"""Common map style (reference: Fig. 5 classes map)."""
import numpy as np, rasterio, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
XL, YL = (-74, -34.5), (-34, 5.5)
CLS = ["#d7191c", "#fdae61", "#ffffbf", "#a6d96a", "#1a9641"]
NOTE = "SIRGAS 2000 (EPSG:4674). Data: LABREN/INPE, IPEF, EPE, IBGE, ICMBio, FUNAI, INCRA, SICAR. Only federal conservation units excluded."
def read(f, step=2):
    with rasterio.open(f) as r:
        a = r.read(1)[::step, ::step].astype(float); b = r.bounds; nd = r.nodata
    if nd is not None and not np.isnan(nd): a[a == nd] = np.nan
    return a, [b.left, b.right, b.bottom, b.top]
def frame(title):
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_title(title, fontsize=11)
    ax.set_xlim(*XL); ax.set_ylim(*YL)
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); ax.grid(alpha=.25)
    ax.text(1.0, -0.075, NOTE, transform=ax.transAxes, fontsize=7, ha="right", color="#555")
    return fig, ax
def legend(ax, handles, title):
    ax.legend(handles=handles, loc="lower left", fontsize=10, title=title, title_fontsize=10, frameon=True)
def colorbar(fig, ax, im, label):
    cax = ax.inset_axes([0.04, 0.06, 0.32, 0.025])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_label(label, fontsize=10); cax.xaxis.set_label_position("top")
    cax.set_facecolor("white")
def save(fig, path): fig.savefig(path, dpi=200, bbox_inches="tight"); plt.close(fig)
