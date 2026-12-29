"""Buang jejak folder dari Excel, lalu kumpulkan data menjadi satu berkas data.js untuk halaman web."""
import json, re, shutil, zipfile
from pathlib import Path
import openpyxl, pandas as pd
from daftar import *
R = Path(__file__).resolve().parents[1]; D = R / "data"; X = R / "files" / "lahan-tali-asih-ppm.xlsx"; t = X.with_suffix(".tmp"); rd = lambda f: pd.read_csv(D / f, keep_default_na=False)
with zipfile.ZipFile(X) as z, zipfile.ZipFile(t, "w", zipfile.ZIP_DEFLATED) as o:
    for n in z.infolist(): b = z.read(n); o.writestr(n.filename, re.sub(rb"<mc:AlternateContent.*?</mc:AlternateContent>", b"", b, flags=re.S) if n.filename == "xl/workbook.xml" else b)
shutil.move(t, X); w = openpyxl.load_workbook(X, data_only=True); L, T, P, C, W = map(rd, ("lahan_proses.csv", "tumpang_tindih.csv", "pemantauan.csv", "kontak.csv", "tutup_jalan.csv")); peta = json.load(open(D / "peta.json", encoding="utf-8"))
kol = [f"{j}_{u}" for j in HARGA for u in ("muda", "panen", "tua")]; pm = P.set_index("kode"); tahan = {k for r in T.itertuples() if r.status == "Belum sepakat" for k in (r.a, r.b)}
def bid(r):
    o = dict(k=r.kode, kk=r.kk, d=r.desa, st=r.status, su=r.surat, l=int(r.luas_m2), m=int(r.kena_m2), p=int(r.pondok_m2), n=int(r.nilai), t=int(r.tahap), g=int(r.kode in tahan), b=str(r.tgl_bayar), h=[int(getattr(r, k)) for k in kol])
    if r.kode in pm.index: q = pm.loc[r.kode]; o["i"] = [float(q.hasil_awal), float(q.hasil_kini), int(str(q.perlu) == "True"), int(q.ikut_ppm == "ya"), float(q.sisa_uang), q.pakai, int(q.dusun_jauh == "ya")]
    return o
s = w["SROI"]; lap = {r[0]: r[1] for r in w["Laporan"].iter_rows(min_row=5, max_row=25, max_col=2, values_only=True)}
O = dict(tgl=TGL, desa=DESA, kk=KK, harga=HARGA, lahan=LAHAN, hutan=HUTAN, pondok=PONDOK, tahap=TAHAP, bidang=BIDANG, ppm=PPM, baru=BARU, aktor=AKTOR, tutup=TUTUP, jsa=JSA, p5m=P5M, peta=peta, b=[bid(r) for r in L.itertuples()], tt=[[r.no, r.a, r.b, int(r.luas_m2), int(r.kena_m2), r.jenis, r.status] for r in T.itertuples()], c=[[r.tanggal, r.desa, r.pihak, r.topik, int(r.janji == "ya"), r.batas, r.selesai] for r in C.itertuples()], sroi=dict(SROI, pulih=PULIH, olah=OLAH, kk=s["B5"].value, naik=round(s["B6"].value, 6), bagian=s["B7"].value, kwt=s["B8"].value, hasil=s["B9"].value, utang=s["B10"].value), lap={k: round(v, 4) if isinstance(v, float) else v for k, v in lap.items()}, cek=w["Cek"]["E26"].value)
(R / "data.js").write_text("const D=" + json.dumps(O, ensure_ascii=False, separators=(",", ":"), default=str) + ";", encoding="utf-8"); print("data.js", (R / "data.js").stat().st_size, "cek", O["cek"]); print(json.dumps(O["lap"], ensure_ascii=False, indent=0))
