"""Exclusion mask = federal conservation units except APAs (ICMBio) + indigenous lands (FUNAI) + quilombola territories (INCRA).
Excluded cells are removed from the study area (set to nodata). Recomputes classes, validation, hotspots, Legal Amazon and gamma checks."""
import sys, numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
sys.path.insert(0, "./09_scripts")
from dist import read_km
from grid import PROFILE, TRANSFORM, HEIGHT, WIDTH
P = "./"
uc = gpd.read_file(P + "01_brutos/exclusoes/ucs_federais.shp")
uc = uc[uc.categoria != "Área de Proteção Ambiental"]
U = rasterize(((g, 1) for g in uc.geometry), out_shape=(HEIGHT, WIDTH), transform=TRANSFORM, fill=0, dtype="uint8")
with rasterio.open(P + "02_grade/EXC_ucs_federais.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(U, 1)
T = rasterio.open(P + "02_grade/EXC_tis.tif").read(1); Q = rasterio.open(P + "02_grade/EXC_quilombolas.tif").read(1)
X = (U == 1) | (T == 1) | (Q == 1)
with rasterio.open(P + "02_grade/EXC_total.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(X.astype("uint8"), 1)
muA = rasterio.open(P + "05_grupos/muA.tif").read(1); muB = rasterio.open(P + "05_grupos/muB.tif").read(1)
v0 = np.isfinite(muA) & np.isfinite(muB); v = v0 & ~X
lat = TRANSFORM.f - (np.arange(HEIGHT) + 0.5) * 0.004
A = np.broadcast_to(((np.deg2rad(0.004) * 6371.0072) ** 2 * np.cos(np.deg2rad(lat)))[:, None], muA.shape)
L = rasterio.open(P + "02_grade/amazonia_legal.tif").read(1) == 1
print(f"excluded: UC (no APA) {A[v0&(U==1)].sum():,.0f} km2 | TI {A[v0&(T==1)].sum():,.0f} | QUI {A[v0&(Q==1)].sum():,.0f} | union {A[v0&X].sum():,.0f} km2 ({100*A[v0&X].sum()/A[v0].sum():.1f}%) | remaining {A[v].sum():,.0f} km2")
u = gpd.read_file(P + "01_brutos/validacao_UFV_EPE/UFV_base_existente.shp")
rr, cc = [np.array(x) for x in rasterio.transform.rowcol(TRANSFORM, u.geometry.x.values, u.geometry.y.values)]
print("plants inside exclusions:", int(X[rr, cc].sum()))
d = read_km(P + "02_grade/dist_UFV_km.tif")
prod = muA * muB; fsum = 1 - (1 - muA) * (1 - muB); tot = A[v].sum()
for G in (0.3, 0.5, 0.7):
    S = np.where(v, (fsum ** G) * (prod ** (1 - G)), np.nan); cls = np.where(v, np.clip(np.floor(np.nan_to_num(S) / 0.2), 0, 4) + 1, 255).astype("uint8")
    sh = [100 * A[cls == k].sum() / tot for k in range(1, 6)]
    ok = v[rr, cc]; sp = S[rr, cc][ok]; cp = cls[rr, cc][ok]
    print(f"\ngamma {G}: VL/L/M/H/VH % = " + " / ".join(f"{x:.1f}" for x in sh) + f" | H+VH {sh[3]+sh[4]:.1f}% | plants S>=0.5 {100*(sp>=0.5).mean():.1f}% (territory {100*A[v&(S>=0.5)].sum()/tot:.1f}%) | VH ratio {100*(cp==5).mean()/sh[4]:.1f}x")
    if G == 0.5:
        f32 = dict(PROFILE, dtype="float32", nodata=np.nan)
        with rasterio.open(P + "06_indice/S_gamma05_excl.tif", "w", **f32) as o: o.write(S.astype("float32"), 1)
        with rasterio.open(P + "07_classes/S_classes_excl.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(cls, 1)
        print("  plants: in VH %.1f%%, in H+VH %.1f%%, mean S %.3f; S=0 share of territory %.1f%%" % (100*(cp==5).mean(), 100*(cp>=4).mean(), sp.mean(), 100*A[v&(S==0)].sum()/tot))
        for nm, m in [("Legal Amazon", v & L), ("Rest of Brazil", v & ~L)]:
            t = A[m].sum(); print(f"  {nm}: {t:,.0f} km2 | H+VH {100*A[m&(cls>=4)].sum()/t:.2f}% | VH {100*A[m&(cls==5)].sum()/t:.2f}% | S=0 {100*A[m&(S==0)].sum()/t:.1f}% | mean S {np.average(np.nan_to_num(S[m]),weights=A[m]):.3f}")
        H = np.full(cls.shape, 255, "uint8"); H[v] = 0; H[v & (cls >= 4) & (d > 10)] = 1; H[v & (cls >= 4) & (d <= 10)] = 2
        with rasterio.open(P + "07_classes/hotspots_ocupacao_excl.tif", "w", **dict(PROFILE, dtype="uint8", nodata=255)) as o: o.write(H, 1)
        for k, nm in [(5, "very high"), (4, "high")]:
            m = cls == k; t = A[m].sum(); c = A[m & (d <= 10)].sum()
            print(f"  hotspots {nm}: {t:,.0f} km2 | consolidated {c:,.0f} | vacant {t-c:,.0f} km2")
