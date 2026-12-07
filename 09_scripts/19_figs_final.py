"""Submission figures at final print size (Elsevier): 140 mm (single maps) or 190 mm (multi-panel), 300 dpi, fonts >= 7-8 pt, no titles (captions in the text)."""
import sys, numpy as np, rasterio, geopandas as gpd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch, Rectangle
P = "./"; O = P + "08_figuras/final/"
import os; os.makedirs(O, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5, "legend.fontsize": 7.5, "legend.title_fontsize": 7.5,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6})
MM = 1 / 25.4; XL, YL = (-74, -34.5), (-34, 5.5)
CLS = ["#d7191c", "#fdae61", "#ffffbf", "#a6d96a", "#1a9641"]; EXG = "#bdbdbd"
def read(f, step):
    with rasterio.open(P + f) as r:
        a = r.read(1)[::step, ::step].astype("float32"); b = r.bounds; nd = r.nodata
    if nd is not None and not np.isnan(nd): a[a == nd] = np.nan
    return a, [b.left, b.right, b.bottom, b.top]
def axfmt(ax, lab=None):
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.grid(alpha=.2, lw=.4)
    ax.set_xticks(range(-70, -34, 10)); ax.set_yticks(range(-30, 6, 10))
    ax.xaxis.set_major_formatter(lambda v, p: f"{abs(int(v))}°W"); ax.yaxis.set_major_formatter(lambda v, p: f"{abs(int(v))}°{'S' if v < 0 else ('N' if v > 0 else '')}")
    ax.set_xlabel(""); ax.set_ylabel("")
    if lab: ax.text(0.02, 0.97, lab, transform=ax.transAxes, fontsize=8.5, fontweight="bold", va="top", bbox=dict(fc="white", ec="none", alpha=.85, pad=1.5), zorder=5)
def save(fig, name):
    fig.savefig(O + name + ".tif", dpi=300, pil_kwargs={"compression": "tiff_lzw"}); fig.savefig(O + name + ".png", dpi=300); plt.close(fig)
X, e = read("02_grade/EXC_total.tif", 3); XM = X == 1
mask = np.isnan(read("05_grupos/muA.tif", 3)[0])
grey = lambda ax, m: ax.imshow(np.where(m, 1.0, np.nan), cmap=ListedColormap([EXG]), extent=e, interpolation="nearest")
plants = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
amzl = gpd.read_file(P + "01_brutos/limites_IBGE/amazonia_legal.shp")

# Fig. 2 – muA and muB (190 mm, two panels, shared colour bar)
fig, axs = plt.subplots(1, 2, figsize=(190 * MM, 100 * MM), constrained_layout=True)
for ax, (f, lab) in zip(axs, [("05_grupos/muA.tif", "(a) μA – meteorology"), ("05_grupos/muB.tif", "(b) μB – infrastructure")]):
    a, _ = read(f, 3); a[mask] = np.nan
    im = ax.imshow(a, cmap="viridis", vmin=0, vmax=1, extent=e, interpolation="nearest"); axfmt(ax, lab)
fig.colorbar(im, ax=axs, shrink=.75, label="Fuzzy membership")
save(fig, "Fig2")

# Fig. 3 – S (140 mm)
fig, ax = plt.subplots(figsize=(140 * MM, 130 * MM), constrained_layout=True)
a, _ = read("06_indice/S_gamma05_excl.tif", 3); a[mask] = np.nan
im = ax.imshow(a, cmap="viridis", vmin=0, vmax=1, extent=e, interpolation="nearest"); grey(ax, XM & ~mask); axfmt(ax)
fig.colorbar(im, ax=ax, shrink=.7, label="Suitability index S (γ = 0.5)")
ax.legend(handles=[Patch(color=EXG, label="Excluded areas")], loc="lower left")
save(fig, "Fig3")

# Fig. 4 – classes within CAR (140 mm) and Fig. 5 – classes, whole study area (140 mm)
C, _ = read("07_classes/S_classes_excl.tif", 3)
car = read("02_grade/CAR_Brasil.tif", 3)[0] == 1
for name, CC, title, labs in [("Fig4", np.where(car, C, np.nan), "Suitability in CAR properties", ["Very low · 39.6%", "Low · 26.2%", "Moderate · 18.6%", "High · 14.0%", "Very high · 1.6%"]),
                              ("Fig5", C, "Suitability (S, γ = 0.5)", ["Very low (0–0.2) · 42.6%", "Low (0.2–0.4) · 24.8%", "Moderate (0.4–0.6) · 17.8%", "High (0.6–0.8) · 13.1%", "Very high (0.8–1) · 1.7%"])]:
    fig, ax = plt.subplots(figsize=(140 * MM, 140 * MM), constrained_layout=True)
    grey(ax, XM & ~mask)
    ax.imshow(CC, cmap=ListedColormap(CLS), vmin=.5, vmax=5.5, extent=e, interpolation="nearest")
    h = [Patch(color=c, label=l) for c, l in zip(CLS, labs)] + [Patch(color=EXG, label="Excluded areas")]
    if name == "Fig4":
        amzl.boundary.plot(ax=ax, color="k", lw=.8, ls="--"); h.append(plt.Line2D([], [], color="k", ls="--", lw=.8, label="Legal Amazon"))
    ax.legend(handles=h, loc="lower left", title=title); axfmt(ax)
    save(fig, name)
del C, car

# Fig. 6 – hotspots: (a) Brazil + (b), (c) true-scale zooms (190 mm)
with rasterio.open(P + "07_classes/hotspots_ocupacao_excl.tif") as r: Hf = r.read(1); hb = r.bounds
with rasterio.open(P + "07_classes/S_classes_excl.tif") as r: Cf = r.read(1)
code = np.zeros(Hf.shape, "uint8"); code[Hf == 0] = 1; code[Hf == 1] = 2; code[(Hf == 1) & (Cf == 5)] = 3; code[Hf == 2] = 4
del Hf, Cf
Xf = rasterio.open(P + "02_grade/EXC_total.tif").read(1) == 1
def blockmax(a, f):
    h, w = (a.shape[0] // f) * f, (a.shape[1] // f) * f
    return a[:h, :w].reshape(h // f, f, w // f, f).max(axis=(1, 3))
Hb = blockmax(code, 3).astype("float32"); Xb = blockmax(Xf.astype("uint8"), 3) == 1
Hb[(Hb == 0) & ~Xb] = np.nan
he = [hb.left, hb.left + Hb.shape[1] * 0.012, hb.top - Hb.shape[0] * 0.012, hb.top]
hc = ["#bdbdbd", "#f4f4f2", "#74c476", "#00441b", "#e6550d"]; cm6 = ListedColormap(hc)
fig = plt.figure(figsize=(190 * MM, 120 * MM))
ax = fig.add_axes([0.06, 0.07, 0.56, 0.9])
ax.imshow(Hb, cmap=cm6, vmin=-.5, vmax=4.5, extent=he, interpolation="nearest")
ax.scatter(plants.geometry.x, plants.geometry.y, s=1.5, c="k", lw=0, zorder=3); axfmt(ax, "(a)")
zooms = [("(b)", (-40.5, -34.8, -9.5, -4.5)), ("(c)", (-51.5, -43.5, -23.5, -15.5))]
for k, (lab, (x0, x1, y0, y1)) in enumerate(zooms):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="k", lw=.8, zorder=4)); ax.text(x0, y1 + .4, lab[1], fontsize=7.5, fontweight="bold")
    z = fig.add_axes([0.67, 0.54 - k * 0.47, 0.31, 0.43])
    r0 = int((hb.top - y1) / 0.004); r1 = int((hb.top - y0) / 0.004); c0 = int((x0 - hb.left) / 0.004); c1 = int((x1 - hb.left) / 0.004)
    sub = code[r0:r1, c0:c1].astype("float32"); sub[(sub == 0) & ~Xf[r0:r1, c0:c1]] = np.nan
    z.imshow(sub, cmap=cm6, vmin=-.5, vmax=4.5, extent=[x0, x1, y0, y1], interpolation="nearest")
    z.scatter(plants.geometry.x, plants.geometry.y, s=4, c="k", edgecolor="white", lw=.3, zorder=3)
    z.set_xlim(x0, x1); z.set_ylim(y0, y1); z.tick_params(labelsize=6); z.grid(alpha=.2, lw=.4)
    z.xaxis.set_major_formatter(lambda v, p: f"{abs(v):.0f}°W"); z.yaxis.set_major_formatter(lambda v, p: f"{abs(v):.0f}°S")
    z.text(0.03, 0.96, lab, transform=z.transAxes, fontsize=9, fontweight="bold", va="top", bbox=dict(fc="white", ec="none", pad=1))
ax.legend(handles=[Patch(color=hc[3], label="Vacant – very high"), Patch(color=hc[2], label="Vacant – high"), Patch(color=hc[4], label="Consolidated (≤ 10 km of a plant)"),
                   Patch(color=hc[1], ec="#999", lw=.4, label="Below high suitability"), Patch(color=hc[0], label="Excluded areas"),
                   plt.Line2D([], [], marker="o", ls="", ms=2.5, color="k", label="Existing PV plants (n = 469)")], loc="lower left", title="Hotspots (S ≥ 0.6)")
fig.savefig(O + "Fig6.tif", dpi=300, pil_kwargs={"compression": "tiff_lzw"}); fig.savefig(O + "Fig6.png", dpi=300); plt.close(fig)
del code, Xf

# Fig. A.1 – gamma sensitivity (190 mm, three panels)
muA, _ = read("05_grupos/muA.tif", 4); muB, e4 = read("05_grupos/muB.tif", 4); X4 = read("02_grade/EXC_total.tif", 4)[0] == 1
fig, axs = plt.subplots(1, 3, figsize=(190 * MM, 78 * MM), constrained_layout=True)
for ax, G, lab in zip(axs, (0.3, 0.5, 0.7), ["(a) γ = 0.3", "(b) γ = 0.5", "(c) γ = 0.7"]):
    S = ((1 - (1 - muA) * (1 - muB)) ** G) * ((muA * muB) ** (1 - G)); c = np.clip(np.floor(S / 0.2), 0, 4) + 1; c[X4] = np.nan
    ax.imshow(np.where(X4 & np.isfinite(muA), 1.0, np.nan), cmap=ListedColormap([EXG]), extent=e4, interpolation="nearest")
    ax.imshow(c, cmap=ListedColormap(CLS), vmin=.5, vmax=5.5, extent=e4, interpolation="nearest"); axfmt(ax, lab)
fig.legend(handles=[Patch(color=c, label=l) for c, l in zip(CLS, ["Very low", "Low", "Moderate", "High", "Very high"])] + [Patch(color=EXG, label="Excluded")],
           loc="lower center", ncol=6, bbox_to_anchor=(0.5, -0.07), frameon=False)
fig.savefig(O + "FigA1.tif", dpi=300, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"}); fig.savefig(O + "FigA1.png", dpi=300, bbox_inches="tight"); plt.close(fig)
print("done")
