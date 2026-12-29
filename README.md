# Lahan, tali asih, dan program PPM

Contoh kerja community development untuk satu tambang nikel fiktif: jalan angkut 8,3 km, empat desa, 81 klaim lahan, dan 15 kegiatan PPM. Semua lokasi, warga, harga, dan catatan adalah simulasi.

Situs: https://lesaullianachmadargito.github.io/mining-community-development/

## Pertanyaan yang dijawab

1. Bidang mana yang belum boleh dibayar, dan mengapa?
2. Berapa tali asih satu bidang, dan apakah pemiliknya bisa menghitung ulang?
3. Siapa yang penghasilannya turun sesudah dibayar, dan apakah mereka ikut program PPM?
4. Bagaimana dana 2027 dipindahkan tanpa menambah total?
5. Keluhan mana yang akan menjadi penutupan jalan?

Jawaban singkatnya: 22 dari 45 keluarga penerima kehilangan sedikitnya 20% penghasilan, dan 19 di antaranya tidak ikut program ekonomi. Dana 2027 diusulkan tetap Rp2.400 juta, tetapi Rp430 juta dipindah ke keluarga terdampak.

## Isi

| Berkas | Isi |
| --- | --- |
| `files/laporan-ppm-triwulan-3` | Laporan triwulan dalam Word dan PDF |
| `files/paparan-pimpinan.pptx` | Enam slide dengan grafik yang bisa disunting |
| `files/lahan-tali-asih-ppm.xlsx` | 15 lembar, 1.265 rumus, lembar Cek mencocokkan 21 ukuran dengan Python |
| `files/pendataan-lahan-xlsform.xlsx` | Formulir lapangan untuk KoboToolbox atau ODK Collect |
| `files/lahan-dan-program.qgz` dan `.gpkg` | Proyek QGIS dengan 9 lapisan |
| `files/peta-lahan-a3.pdf` | Dua peta A3 |

## Menjalankan ulang

`python/1_lahan.py`, `python/7a_grafik.py`, dan `qgis/2_peta.py` memakai Python bawaan QGIS 3.44. Berkas lain memakai Python 3.12 dengan pandas, openpyxl, pyxform, python-docx, dan python-pptx. `4_hitung.ps1` menghitung ulang rumus lewat Excel.

## Batas

Harga pohon dan lahan hanya contoh. Pakai keputusan bupati atau hasil penilai publik (KJPP) yang berlaku. Asumsi nilai sosial (SROI) ditulis di lembar SROI dan bisa diubah.

Dibuat oleh Les' Aullian Achmad Argito, S.T.P.
