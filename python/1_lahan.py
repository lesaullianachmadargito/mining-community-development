"""Buat lokasi fiktif, bidang klaim di koridor jalan angkut, dan pohon di tiap bidang. Jalankan dengan python-qgis.bat."""
import json
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union
R = Path(__file__).resolve().parents[1]; GP = R / "files" / "lahan-dan-program.gpkg"; g = np.random.default_rng(20260930)
X0, Y0, CRS = 500000, 9500000, "EPSG:32751"  # titik nol fiktif
K = lambda p: [(X0 + a * 1000, Y0 + b * 1000) for a, b in p]
def kurva(p, n=240):
    p = np.array(p, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.linspace(0, t[-1], n); out = np.c_[np.interp(q, t, p[:, 0]), np.interp(q, t, p[:, 1])]
    for _ in range(26): out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return out
pantai = kurva([(-.6, 1.5), (1, 1.15), (2.6, 1.7), (4.2, 1.2), (5.6, .75), (7, 1.35), (8.3, 1.0), (9.3, 1.45), (10.5, 2.3), (11.2, 3.6), (12.6, 4.3)])
darat = Polygon(K([*pantai.tolist(), (12.6, 9.2), (-.6, 9.2)])); bingkai = Polygon(K([(0, 0), (12, 0), (12, 8.6), (0, 8.6)])); darat = darat.intersection(bingkai); laut = bingkai.difference(darat)
jalan = LineString(K(kurva([(3.0, 6.75), (3.7, 6.0), (4.9, 5.75), (5.5, 4.9), (6.6, 4.5), (7.0, 3.6), (8.1, 3.1), (8.5, 2.2), (9.05, 1.62)]).tolist())); sungai = LineString(K(kurva([(1.6, 8.6), (2.0, 7.1), (1.7, 5.6), (2.6, 4.2), (2.5, 2.8), (3.1, 1.5)]).tolist())).intersection(darat)
tambang = Point(*K([(2.95, 7.35)])[0]).buffer(1, 12); tambang = Polygon([(X0 + 2950 + (x - tambang.centroid.x) * 980 * (1 + .16 * np.sin(5 * np.arctan2(y - tambang.centroid.y, x - tambang.centroid.x))), Y0 + 7450 + (y - tambang.centroid.y) * 690) for x, y in tambang.exterior.coords])
dermaga = Polygon(K([(8.85, 1.2), (9.3, 1.38), (9.2, 1.8), (8.8, 1.72)])).intersection(darat)
hutan = Polygon(K([(0, 8.6), (0, 6.1), (1.6, 5.3), (3.4, 5.25), (4.75, 5.15), (5.9, 6.0), (7.4, 6.6), (9.4, 7.7), (9.6, 8.6)])).intersection(darat)
pusat = {"BM": (5.2, 6.7), "KP": (2.3, 3.4), "TS": (9.6, 3.5), "ML": (5.9, 2.7)}; NAMA = {"BM": "Bukit Mete", "KP": "Kali Pandan", "TS": "Tanjung Sero", "ML": "Muara Lepa"}
xs, ys = np.meshgrid(np.arange(0, 12, .1) + .05, np.arange(0, 8.6, .1) + .05); wig = .5 * np.sin(xs * 1.7 + ys) + .35 * np.cos(ys * 2.1 - xs * .6)
bobot = {"BM": 1.0, "KP": 1.0, "TS": 1.08, "ML": .92}; lab = np.argmin(np.stack([np.hypot(xs + wig * .5 - a, (ys - wig * .4 - b) * 1.05) / bobot[k] for k, (a, b) in pusat.items()]), 0); desa = {}
for i, k in enumerate(pusat):
    p = unary_union([box(X0 + a * 1000 - 50, Y0 + b * 1000 - 50, X0 + a * 1000 + 50, Y0 + b * 1000 + 50) for a, b, c in zip(xs.ravel(), ys.ravel(), lab.ravel()) if c == i]); p = max(getattr(p, "geoms", [p]), key=lambda q: q.area)
    desa[k] = p.simplify(90).buffer(180).buffer(-360).buffer(230)
pakai = None
for k in desa: desa[k] = desa[k].intersection(darat) if pakai is None else desa[k].intersection(darat).difference(pakai); pakai = desa[k] if pakai is None else pakai.union(desa[k])
sisa = darat.difference(pakai)
for q in getattr(sisa, "geoms", [sisa]):
    if q.area > 1: k = max(desa, key=lambda a: desa[a].buffer(30).intersection(q).area); desa[k] = desa[k].union(q.buffer(2)).intersection(darat)
desa = {k: max(getattr(p, "geoms", [p]), key=lambda q: q.area) for k, p in desa.items()}
koridor = jalan.buffer(30, cap_style=2).difference(tambang)

# Bidang klaim: dipotong menurut jarak di sepanjang jalan, di kiri dan kanan
def titik(s, d):
    a, b = jalan.interpolate(s), jalan.interpolate(min(jalan.length, s + 5)); u = np.array([b.x - a.x, b.y - a.y]); u /= np.hypot(*u); return (a.x - u[1] * d, a.y + u[0] * d)
def petak(s0, s1, sisi, d0, d1): return Polygon([titik(s, 0) for s in np.linspace(s0, s1, 6)] + [titik(s1, sisi * d1), titik(s0, sisi * d0)]).buffer(0)
awal = next(s for s in np.arange(0, jalan.length, 10) if not jalan.interpolate(s).within(tambang)) + 40; bid = []
for sisi in (1, -1):
    s = awal + g.uniform(0, 60); d = g.uniform(110, 210)
    while s < jalan.length - 190:
        w = float(g.uniform(130, 268)); d2 = float(g.uniform(95, 235))
        if g.random() > .055: bid.append([s, s + w, sisi, d, d2])
        s += w; d = d2
urut = sorted(range(len(bid)), key=lambda i: (bid[i][0], bid[i][2])); bid = [bid[i] for i in urut]; n = len(bid)
tumpang = []; calon = [(i, j) for i in range(n) for j in range(n) if bid[i][2] == bid[j][2] and abs(bid[i][1] - bid[j][0]) < 1]; dipakai = set()
for i, j in [calon[k] for k in g.permutation(len(calon))]:
    if len(tumpang) == 9: break
    if {i, j} & dipakai: continue
    geser = (bid[j][1] - bid[j][0]) * float(g.uniform(.22, .46)); bid[i][1] += geser; tumpang.append((i, j)); dipakai |= {i, j}
geo = [petak(*b).intersection(darat) for b in bid]; dobel = [i for i in range(n) if i not in dipakai][7::23][:2]
for i in dobel: geo.append(geo[i].buffer(-4).buffer(3)); bid.append(bid[i][:]); tumpang.append((i, len(geo) - 1))
rows = []
JENIS = {"mete": (.62, 78), "kelapa": (.26, 42), "merica": (.17, 210), "kakao": (.2, 95), "sagu": (.10, 14)}
for i, (b, p) in enumerate(zip(bid, geo)):
    kena = p.intersection(koridor).area; c = p.intersection(koridor).representative_point(); ds = min(desa, key=lambda k: desa[k].distance(c)); hut = c.within(hutan); per = g.random() < .19
    surat = g.choice(["Surat garapan", "Tanpa surat"], p=[.62, .38]) if hut else g.choice(["SHM", "SKT", "Surat garapan", "Tanpa surat"], p=[.2, .47, .22, .11]); r = dict(kode=f"L{i + 1:03d}", kk=f"KK{i + 1:03d}", kelamin="P" if per else "L", desa=ds, status="Kawasan hutan" if hut else "APL", surat=surat, luas_m2=round(p.area), kena_m2=round(kena), pondok_m2=int(g.choice([0, 0, 0, 0, 12, 16, 24])))
    for j, (pel, per_ha) in JENIS.items():
        m = pel * (1.15 if j == "mete" and ds in ("BM", "ML") else 1) * (1.8 if j == "sagu" and ds == "KP" else 1); t = int(g.poisson(per_ha * kena / 1e4 * g.uniform(.7, 1.3))) if g.random() < m else 0
        a = g.dirichlet([1.1, 5, 1.2]) if t else (0, 0, 0); q = [int(t * a[0]), 0, int(t * a[2])]; q[1] = t - q[0] - q[2]
        for lbl, v in zip(("muda", "panen", "tua"), q): r[f"{j}_{lbl}"] = v
    rows.append(r)
L = pd.DataFrame(rows); pas = []
for i, j in tumpang: x = geo[i].intersection(geo[j]); pas.append(dict(no=f"T{len(pas) + 1:02d}", a=L.kode[i], b=L.kode[j], luas_m2=round(x.area), kena_m2=round(x.intersection(koridor).area), jenis="Satu bidang diklaim dua orang" if i in dobel and j >= n else "Batas kebun bergeser"))
T = pd.DataFrame(pas); L.to_csv(R / "data" / "lahan.csv", index=False); T.to_csv(R / "data" / "tumpang_tindih.csv", index=False)
if GP.exists(): GP.unlink()
gpd.GeoDataFrame(L[["kode", "desa", "status", "surat", "luas_m2", "kena_m2"]], geometry=geo, crs=CRS).to_file(GP, layer="bidang")
gpd.GeoDataFrame(T, geometry=[geo[i].intersection(geo[j]) for i, j in tumpang], crs=CRS).to_file(GP, layer="tumpang_tindih")
for l, d in (("desa", [dict(kode=k, desa=NAMA[k], geometry=p) for k, p in desa.items()]), ("jalan_angkut", [dict(nama="Jalan angkut rencana", geometry=jalan)]), ("koridor", [dict(nama="Koridor 60 m", geometry=koridor)]), ("area", [dict(nama="Area tambang", geometry=tambang), dict(nama="Dermaga", geometry=dermaga)]), ("kawasan_hutan", [dict(nama="Kawasan hutan", geometry=hutan)]), ("sungai", [dict(nama="Kali Pandan", geometry=sungai)]), ("laut", [dict(nama="Laut", geometry=laut)])): gpd.GeoDataFrame(d, crs=CRS).to_file(GP, layer=l)
sv = lambda x, y: (round((x - X0) / 10, 1), round((8600 - (y - Y0)) / 10, 1))
def jl(q, s=0):
    q = q.simplify(s) if s else q
    if q.geom_type.startswith("Multi") or q.geom_type == "GeometryCollection": return "".join(jl(z) for z in q.geoms if z.geom_type in ("Polygon", "LineString"))
    if q.geom_type == "LineString": return "M" + "L".join(f"{a} {b}" for a, b in (sv(*c) for c in q.coords))
    return "".join("M" + "L".join(f"{a} {b}" for a, b in (sv(*c) for c in r.coords)) + "Z" for r in [q.exterior, *q.interiors])
json.dump(dict(w=1200, h=860, laut=jl(laut, 12), hutan=jl(hutan, 8), sungai=jl(sungai, 8), jalan=jl(jalan, 3), tambang=jl(tambang, 5), dermaga=jl(dermaga, 2), desa={k: dict(nama=NAMA[k], d=jl(p, 15), c=sv(p.representative_point().x, p.representative_point().y)) for k, p in desa.items()}, bidang={L.kode[i]: jl(p, .5) for i, p in enumerate(geo)}, tt={t["no"]: jl(geo[i].intersection(geo[j]), .5) for t, (i, j) in zip(pas, tumpang)}), open(R / "data" / "peta.json", "w"))
print(len(L), "bidang | km", round(jalan.length / 1000, 2), "| koridor ha", round(koridor.area / 1e4, 1), "| kena ha", round(L.kena_m2.sum() / 1e4, 1), "|", L.desa.value_counts().to_dict(), L.status.value_counts().to_dict(), L.surat.value_counts().to_dict(), "| perempuan", (L.kelamin == "P").sum()); print(T.to_string()); print({k: round(p.area / 1e6, 1) for k, p in desa.items()}, L.filter(like="mete").sum().to_dict())
