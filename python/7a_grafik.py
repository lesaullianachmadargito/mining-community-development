"""Grafik titik 45 keluarga untuk laporan. Jalankan dengan Python bawaan QGIS (ada matplotlib)."""
import csv
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[1]; P = sorted(csv.DictReader(open(R / "data" / "pemantauan.csv", encoding="utf-8")), key=lambda r: float(r["hasil_kini"]) / float(r["hasil_awal"])); u = [(float(r["hasil_kini"]) / float(r["hasil_awal"]) - 1) * 100 for r in P]
plt.rcParams["font.family"] = "Calibri"; f, a = plt.subplots(figsize=(10, 3.5), dpi=170); a.axhline(-20, color="#231b17", lw=1.8, zorder=1); a.axhline(0, color="#b9aea4", lw=1, zorder=1)
for i, (r, y) in enumerate(zip(P, u)): ik = r["ikut_ppm"] == "ya"; a.scatter(i, y, s=95, zorder=3, facecolor="#2f7f86" if ik else "white", edgecolor="#b23a1e" if r["perlu"] == "True" and not ik else "#2f7f86", linewidth=2.2)
for x, c, e, t in ((0, "#2f7f86", "#2f7f86", "Ikut program ekonomi"), (1, "white", "#b23a1e", "Turun 20% atau lebih, belum ikut (19 keluarga)"), (2, "white", "#2f7f86", "Belum ikut, tidak turun sebesar itu")): a.scatter([], [], s=95, facecolor=c, edgecolor=e, linewidth=2.2, label=t)
a.legend(frameon=False, loc="upper left", fontsize=12.5, handletextpad=.3); a.set_ylabel("Perubahan penghasilan, %", fontsize=12.5); a.set_xticks([]); a.tick_params(labelsize=12); [a.spines[k].set_visible(False) for k in ("top", "right", "bottom")]; a.text(44.6, -23.4, "Batas turun 20%", ha="right", fontsize=12.5, fontweight="bold"); a.set_xlabel("45 keluarga, diurutkan dari yang paling turun", fontsize=12.5); f.tight_layout(); f.savefig(R / "img" / "grafik-keluarga.png"); print("grafik")
