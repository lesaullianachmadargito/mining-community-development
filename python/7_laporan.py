"""Tulis laporan triwulan III dalam Word. Angka diambil dari buku kerja, bukan diketik ulang."""
from pathlib import Path
import openpyxl
from PIL import Image
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from daftar import *
R = Path(__file__).resolve().parents[1]; w = openpyxl.load_workbook(R / "files" / "lahan-tali-asih-ppm.xlsx", data_only=True); lap = {r[0]: r[1] for r in w["Laporan"].iter_rows(min_row=5, max_row=25, max_col=2, values_only=True)}
nf = lambda x: f"{x:,.0f}".replace(",", "."); de = lambda x, n=1: f"{x:,.{n}f}".replace(",", "_").replace(".", ",").replace("_", "."); ps = lambda x: f"{x * 100:.0f}%"; BL = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split(); tg = lambda t: f"{t.day} {BL[t.month - 1]} {t.year}"
Image.open(R / "img" / "peta1.png").crop((50, 145, 1769, 1145)).save(R / "img" / "peta-potong.png"); d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin, s.bottom_margin = Cm(1.8), Cm(1.7); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11); st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.08; M = RGBColor(0x7A, 0x2E, 0x1D)
for n, u, a in (("Title", 25, 2), ("Heading 1", 16, 5), ("Heading 2", 12.5, 3)): h = d.styles[n]; h.font.name = "Calibri"; h.font.size = Pt(u); h.font.bold = True; h.font.color.rgb = M; h.paragraph_format.space_before = Pt(14 if n == "Heading 1" else 8 if n == "Heading 2" else 0); h.paragraph_format.space_after = Pt(a); h.paragraph_format.keep_with_next = True; h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None; [h.element.rPr.rFonts.attrib.pop(qn(f"w:{k}"), None) for k in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme")]
[b.getparent().remove(b) for b in d.styles["Title"].element.iter(qn("w:pBdr"))]
P = lambda t, **k: d.add_paragraph(t, **k)
def warna(c, h): x = OxmlElement("w:shd"); x.set(qn("w:val"), "clear"); x.set(qn("w:fill"), h); c._tc.get_or_add_tcPr().append(x)
def T(kep, isi, lebar, kanan=(), uk=9.5, tebal=False):
    t = d.add_table(rows=1, cols=len(kep)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False; b = OxmlElement("w:tblBorders")
    for e in ("top", "bottom", "insideH"): x = OxmlElement(f"w:{e}"); [x.set(qn(f"w:{k}"), v) for k, v in (("val", "single"), ("sz", "4"), ("color", "CFC6BD"))]; b.append(x)
    t._tbl.tblPr.append(b)
    for j, r in enumerate([kep, *isi]):
        c = t.rows[0].cells if j == 0 else t.add_row().cells; q = t.rows[j]._tr.get_or_add_trPr(); x = OxmlElement("w:cantSplit"); q.append(x)
        if j == 0: x = OxmlElement("w:tblHeader"); q.append(x)
        for i, v in enumerate(r):
            c[i].width = Cm(lebar[i]); p = c[i].paragraphs[0]; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2); p.paragraph_format.line_spacing = 1; z = p.add_run(str(v)); z.font.size = Pt(uk); p.alignment = AL.RIGHT if i in kanan else AL.LEFT
            if j == 0: z.bold = True; z.font.color.rgb = RGBColor(255, 255, 255); warna(c[i], "7A2E1D")
            elif tebal and j == len(isi): z.bold = True; warna(c[i], "F6E7E1")
    if len(isi) < 9: [setattr(q.paragraph_format, "keep_with_next", True) for r in t.rows[:-1] for c in r.cells for q in c.paragraphs]
    P("").paragraph_format.space_after = Pt(2); return t
d.add_paragraph("Laporan PPM dan hubungan masyarakat, triwulan III 2026", style="Title"); P("Jalan angkut dan empat desa. Periode 1 Juli sampai 30 September 2026. Lokasi, warga, dan angka fiktif, disusun sebagai contoh kerja oleh Les' Aullian Achmad Argito, S.T.P.")
d.add_heading("1. Ringkasan untuk pimpinan", 1)
P(f"Pembayaran tali asih berjalan, tetapi pemulihan penghasilannya belum. Sebanyak {lap['Keluarga yang sudah dibayar']} keluarga sudah menerima Rp{de(lap['Tali asih terbayar'] / 1e9, 2)} miliar. Enam bulan kemudian, penghasilan {lap['Keluarga yang penghasilannya turun']} keluarga turun 20% atau lebih, dan hanya {lap['Di antaranya sudah ikut program ekonomi']} di antaranya ikut program ekonomi PPM.")
P(f"Serapan dana PPM mencapai {ps(lap['Serapan sampai triwulan III'])} dari Rp2.400 juta. Jalan angkut ditutup warga dua kali pada triwulan ini, selama 17 jam. Kedua penutupan didahului keluhan berulang yang janjinya lewat batas.")
T(["Keputusan yang diminta", "Alasan", "Batas"], [["Pindahkan dana gapura 2027 ke kebun pengganti, Rp285 juta", "22 keluarga kehilangan kebun produktif. Total PPM tetap Rp2.400 juta.", "31 Oktober"], ["Tahan pembayaran 14 bidang yang klaimnya ganda", f"Bagian senilai Rp{de(lap['Uang yang bisa terbayar dua kali'] / 1e6)} juta bisa terbayar dua kali.", "Sampai batas disepakati"], ["Isi formulir PPM pada hari pembayaran", "Tahun ini keluarga baru diketahui turun penghasilan sesudah enam bulan.", "Mulai 1 November"]], (6.6, 7.6, 2.8))
d.add_heading("2. Realisasi menurut delapan program utama", 1); I = []
for i, b in enumerate(BIDANG, 1): q = [p for p in PPM if p[1] == i]; a = sum(p[6] for p in q); tw = [sum(p[7][k] for p in q) for k in range(3)]; I.append([b, nf(a), *map(nf, tw), nf(sum(tw)), ps(sum(tw) / a)])
tw = [sum(p[7][k] for p in PPM) for k in range(3)]; I.append(["Jumlah", nf(2400), *map(nf, tw), nf(sum(tw)), ps(sum(tw) / 2400)]); T(["Program utama, juta rupiah", "Anggaran", "TW I", "TW II", "TW III", "Realisasi", "Serapan"], I, (5.6, 2, 1.8, 1.8, 1.8, 2.1, 1.9), range(1, 7), tebal=True)
P("Program utama mengikuti Kepmen ESDM 1824 K/30/MEM/2018. Sosial dan budaya hampir habis karena pesta panen sudah berjalan di tiga desa. Kelembagaan komunitas paling lambat karena pengurus dua desa berganti.")
d.add_heading("3. Kendala dan tindak lanjut", 1); TL = {"P02": "Pindah jadwal ujian ke November, uang saku tetap dibayar", "P04": "Pakai mobil 4x4 dan jadwal pagi, tiga kunjungan tersisa", "P05": "Jual bersama lewat kelompok, catat harga mingguan", "P06": "Beli mete dari desa tetangga sampai kebun pengganti berbuah", "P07": "Kontrak beli dengan katering site mulai November", "P08": "Dampingi pembukuan tiap dua minggu", "P11": "Tanam 800 bibit terakhir pada pasang Oktober", "P12": "Sewa mobil tangki cadangan, laporkan jadwal siram ke warga", "P13": "Latih pengurus baru di dua desa pada Oktober", "P15": "Izin titik bor kedua diurus bersama pemerintah desa"}
T(["Kegiatan", "Desa", "Capaian", "Kendala", "Tindak lanjut"], [[p[2], DESA.get(p[3], p[3]), f"{nf(p[8])} dari {nf(p[4])} {p[5]}", p[12], TL[p[0]]] for p in PPM if p[0] in TL], (4, 2.2, 2.7, 3.9, 4.2), uk=9)
d.add_heading("4. Lahan dan tali asih", 1); h = w["Tahapan"]; T(["Tahap", "Bidang", "Nilai, juta rupiah"], [[f"{r[0]}. {r[1]}", r[5], nf(r[6] / 1e6)] for r in h.iter_rows(min_row=5, max_row=11, values_only=True)] + [["Jumlah", h["F12"].value, nf(h["G12"].value / 1e6)]], (9, 3, 5), (1, 2), tebal=True)
P("Bidang dengan klaim ganda berhenti di tahap 3. Tanah di kawasan hutan tidak dibeli. Yang dihitung hanya garapan, pohon, dan pondok, dan persetujuan penggunaan kawasan hutan tetap diurus terpisah.")
d.add_picture(str(R / "img" / "peta-potong.png"), width=Cm(13.6)); d.paragraphs[-1].alignment = AL.CENTER
d.add_heading("5. Keluarga enam bulan sesudah pembayaran", 1); d.add_picture(str(R / "img" / "grafik-keluarga.png"), width=Cm(17)); d.paragraphs[-1].alignment = AL.CENTER
P("Keluarga di dusun jauh paling banyak terlewat. Pendaftaran program dibuka di kantor desa pada hari kerja, sedangkan mereka bekerja di kebun. Uang tali asih paling sering dipakai untuk memperbaiki rumah, lalu membeli motor. Hanya tiga keluarga membeli kebun baru.")
P(f"Untuk 2027, kebun mete pengganti dan olahan mete diusulkan dengan biaya Rp725 juta selama tiga tahun. Nilai sosialnya {de(w['SROI']['B28'].value, 2)} per Rp1 dalam sepuluh tahun dan {de(w['SROI']['B29'].value, 2)} dalam lima tahun. Program ini layak karena perusahaan bertanggung jawab memulihkan penghasilan, bukan karena angkanya tinggi.")
d.add_heading("6. Hubungan dengan warga", 1); T(["Tanggal", "Desa", "Topik", "Jam", "Tanda pertama", "Penyelesaian"], [[tg(r[0]), r[1], r[2], r[3], tg(r[5]), r[4]] for r in w["Tutup jalan"].iter_rows(min_row=5, max_row=8, values_only=True)], (2.9, 2.3, 3.2, 1.1, 2.9, 4.6), (3,), 9)
P(f"Keempat penutupan tahun ini didahului tanda dini, dengan jeda tengah {de(lap['Nilai tengah jeda tanda dini, hari'])} hari. Satu tanda pada 29 Agustus di Tanjung Sero tentang kerja lokal belum berujung penutupan dan harus dijawab lebih dulu. Dari semua janji perusahaan, {ps(lap['Janji yang ditepati tepat waktu'])} ditepati tepat waktu.")
q = [r for r in w["Pemangku"].iter_rows(min_row=5, max_row=30, values_only=True) if r[8] == "Lewat jadwal"]; T(["Pihak yang lewat jadwal temu", "Wilayah", "Pengaruh", "Terakhir ditemui", "Hari", "Batas"], [[r[1], r[2], r[3], tg(r[6]), int(r[7]), r[5]] for r in sorted(q, key=lambda r: -r[7] / r[5])], (5.6, 3, 1.9, 3.4, 1.5, 1.6), (2, 4, 5), 9)
d.add_heading("7. Keselamatan kerja lapangan", 1); T(["Pekerjaan", "Pengendalian", "Skor awal", "Skor sisa"], [[j[0], j[4], j[2] * j[3], j[5] * j[6]] for j in sorted(JSA, key=lambda j: -j[2] * j[3])[:5]], (4.6, 8.8, 1.8, 1.8), (2, 3), 9)
P("P5M dilakukan setiap berangkat ke lapangan. Topik minggu pertama triwulan IV: " + P5M[0][0].lower() + P5M[0][1:] + ".")
d.add_heading("8. Rencana triwulan IV", 1); T(["Pekerjaan", "Penanggung jawab", "Selesai"], [["Temui tetua adat Bukit Mete dan kepala dusun tepi jalan angkut", "PPM Specialist, kepala desa", "9 Oktober"], ["Jawab keluhan kerja lokal di Tanjung Sero, tempel lowongan di balai desa", "PPM Specialist, HR", "16 Oktober"], ["Datangi 19 keluarga yang belum ikut program, malam hari atau hari Minggu", "Tim PPM, kepala dusun", "31 Oktober"], ["Tujuh musyawarah batas kebun", "Petugas lahan, kepala desa, tetangga batas", "30 November"], ["Konsultasi rencana PPM 2027 di empat desa, pertemuan perempuan dipisah", "PPM Specialist, camat, dinas", "20 November"], ["Pemantauan ulang keluarga yang genap 12 bulan", "Tim PPM", "31 Desember"]], (9.4, 4.8, 2.8), uk=9.5)
f = s.footer.paragraphs[0]; f.alignment = AL.CENTER; z = f.add_run("Contoh kerja dengan data simulasi. Halaman "); z.font.size = Pt(8.5)
for k, v in (("begin", None), (None, "PAGE"), ("end", None)):
    z = f.add_run(); z.font.size = Pt(8.5); x = OxmlElement("w:fldChar" if k else "w:instrText")
    if k: x.set(qn("w:fldCharType"), k)
    else: x.text = v
    z._r.append(x)
d.core_properties.author = "Les' Aullian Achmad Argito"; d.core_properties.title = "Laporan PPM triwulan III 2026 (simulasi)"; d.save(R / "files" / "laporan-ppm-triwulan-3.docx"); print("laporan ditulis")
