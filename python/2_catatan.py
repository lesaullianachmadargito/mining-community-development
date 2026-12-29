"""Buat catatan proses: tahap tiap bidang, pemantauan 6 bulan, dan buku kontak warga. Pola dalam data sengaja dibuat supaya cara membacanya bisa diuji."""
import datetime as dt, json
from pathlib import Path
import numpy as np, pandas as pd
from daftar import *
R = Path(__file__).resolve().parents[1]; D = R / "data"; g = np.random.default_rng(77); L = pd.read_csv(D / "lahan.csv"); T = pd.read_csv(D / "tumpang_tindih.csv"); d0 = dt.date.fromisoformat(TGL)
def nilai(r):
    ph = sum(r[f"{j}_{u}"] * h for j, H in HARGA.items() for u, h in zip(("muda", "panen", "tua"), H)) * 1000
    return ph, r.kena_m2 * (HUTAN if r.status == "Kawasan hutan" else LAHAN[r.surat]), r.pondok_m2 * PONDOK
L[["n_pohon", "n_lahan", "n_pondok"]] = [nilai(r) for r in L.itertuples(index=False) for r in [pd.Series(r._asdict())]]; L["nilai"] = L.n_pohon + L.n_lahan + L.n_pondok
# Tahap tiap bidang
selesai = {"T02", "T05", "T07", "T09"}; tahan = {k for t in T.itertuples() if t.no not in selesai for k in (t.a, t.b)}; T["status"] = ["Batas disepakati" if n in selesai else "Belum sepakat" for n in T.no]
thp, bayar = [], []
for r in L.itertuples():
    if r.kode in tahan: thp.append(3); bayar.append(""); continue
    u = g.random(); t = 7 if u < (.66 if r.surat == "Tanpa surat" else .8) else int(g.choice([2, 4, 5, 6], p=[.25, .25, .35, .15])); thp.append(t); bayar.append(str(dt.date(2025, 11, 10) + dt.timedelta(days=int(g.integers(0, 135)))) if t == 7 else "")
L["tahap"], L["tgl_bayar"] = thp, bayar
# Pemantauan 6 bulan pada keluarga yang sudah dibayar
P = L[L.tahap == 7].copy().reset_index(drop=True); hil = (P.kena_m2 / P.luas_m2).clip(.05, .95); pan = P[[f"{j}_panen" for j in HARGA]].sum(axis=1); rel = pan.rank(pct=True)
P["dusun_jauh"] = ["ya" if x < (.72 if q > .4 else .3) else "tidak" for x, q in zip(g.random(len(P)), rel)]; awal = np.clip(g.normal(3.5, .65, len(P)), 2.1, 5.4); kebun = np.clip(.36 + .5 * rel + g.normal(0, .06, len(P)), .15, .85)
turun = kebun * np.clip(hil * 1.15 + .18, .15, .85) * np.where(rel > .42, 1, .3); baru = np.where(g.random(len(P)) < .22, g.uniform(.2, .6, len(P)), 0)
P["hasil_awal"], P["hasil_kini"] = awal.round(1), np.clip(awal * (1 - turun) + baru, .8, None).round(1); P["ubah"] = P.hasil_kini / P.hasil_awal - 1; P["perlu"] = P.ubah <= -.2
P["sisa_uang"] = np.clip(g.beta(1.5, 4.5, len(P)), .02, .8).round(2); P["pakai"] = [g.choice(["Rumah", "Motor dan barang", "Utang", "Sekolah", "Usaha", "Beli kebun"], p=[.32, .24, .16, .1, .1, .08]) for _ in range(len(P))]
ikut = []; nb = 0
for r in P.itertuples():
    if r.perlu: s = r.dusun_jauh == "tidak" and nb < 3; nb += s
    else: s = g.random() < .42
    ikut.append("ya" if s else "tidak")
P["ikut_ppm"] = ikut; P["bersama"] = ["ya" if x < .34 else "tidak" for x in g.random(len(P))]
# Buku kontak Januari sampai September 2026
TOP = {"BM": [("Batas dan tali asih", .3), ("Penghasilan sesudah tali asih", .14), ("Program PPM", .2), ("Kerja lokal", .1), ("Debu jalan", .08), ("Silaturahmi", .18)], "KP": [("Program PPM", .5), ("Silaturahmi", .3), ("Kerja lokal", .12), ("Air sungai keruh", .08)], "TS": [("Kerja lokal", .24), ("Program PPM", .26), ("Air laut keruh", .14), ("Silaturahmi", .24), ("Batas dan tali asih", .12)], "ML": [("Debu jalan", .3), ("Program PPM", .22), ("Silaturahmi", .2), ("Batas dan tali asih", .18), ("Kerja lokal", .1)], "Luar desa": [("Laporan dan izin", .55), ("Silaturahmi", .3), ("Program PPM", .15)]}
AK = {k: [a[0] for a in AKTOR if a[2] == k] for k in TOP}; C = []; m0 = dt.date(2026, 1, 5)
def tambah(tg, ds, tp, ak=None, janji=None, lama=None):
    if tg.weekday() == 6: tg += dt.timedelta(days=1)
    j = janji if janji is not None else (tp != "Silaturahmi" and g.random() < .55); bt = tg + dt.timedelta(days=int(g.choice([7, 10, 14]))) if j else None; lm = lama if lama is not None else int(max(1, g.normal(6, 2.5))) if g.random() < .8 else int(g.integers(15, 34))
    sl = tg + dt.timedelta(days=lm) if j else None; C.append(dict(tanggal=tg, desa=ds, pihak=ak or str(g.choice(AK[ds])), topik=tp, janji="ya" if j else "tidak", batas=bt, selesai=sl if sl and sl <= d0 else None))
JARANG = {"A02": 0, "A16": 1, "A13": 1, "A03": 2, "A25": 2}  # pihak yang jarang ditemui
for a in AKTOR:
    hr = int(g.integers(0, a[5])); n = 0
    while hr < 268 and n < JARANG.get(a[0], 99):
        tp = [t for t, _ in TOP[a[2]]]; w = np.array([x for _, x in TOP[a[2]]]); tambah(m0 + dt.timedelta(days=hr), a[2], str(g.choice(tp, p=w / w.sum())), a[0]); n += 1; hr += int(a[5] * g.uniform(.75, 1.25))
for (tg, ds, tp, *_), aw, ak in zip(TUTUP, ((38, 24, 11), (35, 22, 9), (33, 19), (41, 27, 13)), ("A05", "A16", "A13", "A02")):
    t = dt.date.fromisoformat(tg)
    for i, k in enumerate(aw): tambah(t - dt.timedelta(days=k), ds, tp, ak, True, k + int(g.integers(3, 9)))
C = pd.DataFrame(C).sort_values(["tanggal", "desa"]).reset_index(drop=True); C.insert(0, "no", [f"K{i + 1:03d}" for i in range(len(C))])
# Tanda dini: topik sama di desa sama muncul lagi dalam 30 hari, sementara janji sebelumnya sudah lewat batas dan belum selesai
tanda = []
for r in C.itertuples():
    q = C[(C.desa == r.desa) & (C.topik == r.topik) & (C.tanggal < r.tanggal) & (C.tanggal >= r.tanggal - dt.timedelta(days=30)) & (C.janji == "ya")]; q = q[[(s is None or pd.isna(s) or s > r.tanggal) and b < r.tanggal for s, b in zip(q.selesai, q.batas)]] if len(q) else q
    tanda.append("ya" if len(q) and r.topik != "Silaturahmi" else "tidak")
C["tanda"] = tanda; W = pd.DataFrame(TUTUP, columns=["tanggal", "desa", "topik", "jam", "selesai"]); W["tanggal"] = pd.to_datetime(W.tanggal).dt.date; ep, akhir = [], {}
for r in C[C.tanda == "ya"].itertuples():
    k = (r.desa, r.topik)
    if k not in akhir or (r.tanggal - akhir[k]).days > 45: ep.append(dict(tanggal=r.tanggal, desa=r.desa, topik=r.topik)); akhir[k] = r.tanggal
E = pd.DataFrame(ep); E["tutup"] = [next((w.tanggal for w in W.itertuples() if w.desa == e.desa and w.topik == e.topik and 0 <= (w.tanggal - e.tanggal).days <= 45), None) for e in E.itertuples()]; E["jeda"] = [(b - a).days if b and not pd.isna(b) else None for a, b in zip(E.tanggal, E.tutup)]
L.to_csv(D / "lahan_proses.csv", index=False); T.to_csv(D / "tumpang_tindih.csv", index=False); P.to_csv(D / "pemantauan.csv", index=False); C.to_csv(D / "kontak.csv", index=False); W.to_csv(D / "tutup_jalan.csv", index=False); E.to_csv(D / "tanda.csv", index=False)
q = P[P.perlu]; print("tahap", L.tahap.value_counts().sort_index().to_dict(), "| nilai M", round(L.nilai.sum() / 1e9, 2), "dibayar", round(P.nilai.sum() / 1e9, 2), "| median", round(P.nilai.median() / 1e6, 1)); print("dibayar", len(P), "perlu", len(q), "ikut ppm", (q.ikut_ppm == "ya").sum(), "| lain ikut", (P[~P.perlu].ikut_ppm == "ya").sum(), "dari", (~P.perlu).sum(), "| turun median", round(q.ubah.median(), 3), "| jauh", (q.dusun_jauh == "ya").mean().round(2), (P[~P.perlu].dusun_jauh == "ya").mean().round(2), "| sisa uang", P.sisa_uang.median(), q.sisa_uang.median(), q.desa.value_counts().to_dict(), "pakai", P.pakai.value_counts().to_dict())
tt = T[T.status == "Belum sepakat"]; H = L.set_index("kode").nilai; print("nilai ganda", round(sum(min(H[a], H[b]) * min(1, k / max(1, L.set_index("kode").kena_m2[a])) for a, b, k in zip(T.a, T.b, T.kena_m2)) / 1e6), "juta"); print(len(C), "kontak", C.desa.value_counts().to_dict(), "tanda", (C.tanda == "ya").sum()); print(E.to_string())
for a in AKTOR:
    x = C[C.pihak == a[0]].tanggal; 
    if not len(x) or (d0 - x.max()).days > a[5]: print(a[1], (d0 - x.max()).days if len(x) else "-", "batas", a[5], end=" ; ")
