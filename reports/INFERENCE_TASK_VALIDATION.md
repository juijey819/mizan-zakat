# Validasi inferensi T1–T4

Pellet 2.2.0 dan OWL API 4.2.8, Java 1.8.0_514. Inti DL konsisten dengan 22.135 aksioma inti, nol pelanggaran profil, tanpa impor dan tanpa kelas tak terpenuhi pada uji M0. Ekstensi 45 aturan SWRL diuji terpisah. Snapshot OWL yang dipakai layanan tercatat pada [health.json](revamp/health.json).

| Tugas | Fakta awal | Kontribusi yang dibuktikan | Bukti dan hasil |
|---|---|---|---|
| T1 | Objek gabah dilaporkan | Pellet membuktikan tipe dan mendukung pemilihan kategori pertanian. Eksekusi T1 tidak menghasilkan tagihan. | [T1](../evaluation/acceptance/T1.json) · PASS |
| T2 | Fakta pemilik dan panen memenuhi syarat | Keputusan wajib tersedia tanpa kalkulasi. | [T2](../evaluation/acceptance/T2.json) · PASS |
| T3 | Bagian panen 0,653 ton, tadah hujan | Normalisasi menjadi 653 kg. Kepala Pellet untuk SW_R035 ialah assessment-1 → applicableRate → P10. Mesin desimal menghasilkan 65,3 kg. | [Ton](revamp/cases/harvest-ton.json), [kg di browser](screenshots/revamp_final/run-10-T3.json) · PASS |
| T4 | Gaji Rp10 juta dan bonus Rp30 juta yang belum diterima, aset serta transfer terkait | Dua run terpisah. Perubahan ke bonus diterima menghasilkan Rp1 juta untuk penghasilan dengan selisih Rp750 ribu. Total seluruh portofolio tidak diberikan. | [Dua skenario](screenshots/revamp_final/run-18-T4.json) · PASS |

## Jejak dan pemeriksaan negatif

[AT48](revamp/acceptance/AT48.json) mencatat 16 run, 258 kesimpulan terstruktur, 425 langkah, dan 210 witness dengan 30 ID aturan berbeda. Angka 45 adalah jumlah aturan terdaftar yang diuji oleh probe terpisah. Daftar aturan katalog tidak diperlakukan sebagai kejadian eksekusi.

Pemeriksa di evaluation/test_trace_consultation.py memeriksa referensi klasifikasi, asesmen, kriteria, kalkulasi, subtotal, relasi dan perbandingan. Pointer dibaca kembali dari fakta mentah. Langkah hanya boleh merujuk langkah sebelumnya. Versi kebijakan berasal dari objek kebijakan, versi SWRL dari ruleset run. Setiap rujukan harus mempunyai sumber dan locator. Untuk setiap witness, pemeriksa mencocokkan binding, sidik jari premis dan kepala yang dikembalikan Pellet pada run yang sama. Pemeriksa memakai parser dan pencocok aturan proyek. Tiga kontrol negatif mengganti ID run, premis atau kepala dan semuanya ditolak. Bukti dukungan tidak menunjukkan urutan firing kronologis.

[Jejak browser](revamp/acceptance/browser-steps.json) memeriksa 21 hasil dari 20 permintaan HTTP sukses termasuk kedua sisi T4. [Ablasi](revamp/reasoning-revamp.log) memuat enam perbandingan terkontrol pada fixture terpisah. Masing-masing kepala tersedia saat aturan pendukung dimuat dan hilang ketika dukungan diuji tanpa aturan tersebut. Ontologi produksi tidak diedit.

| ID | Fakta dan ekspektasi | Hasil | Artefak |
|---|---|---|---|
| AT45 | Tiga jiwa, Jakarta 1447 H. Alternatif pembayaran rupiah tanpa konversi resmi dari beras. | PASS · 7,5 kg pada kondisi awal. Tarif uang tertahan. comparable=false, delta=null, INCOMPARABLE_UNITS. | [kg dan IDR](revamp/acceptance/AT45.json), [kg dan liter](../evaluation/extended/AT45.json) |
| AT48 | Fakta mentah, dukungan tiap kesimpulan, sumber, locator, versi dan klaim SWRL. | PASS pada 16 run yang tercantum di atas. | [Indeks](revamp/acceptance/AT48.json), [kasus utama](revamp/acceptance/master.json), [kasus tambahan](revamp/cases/) |
| AT55 | Panen 653 kg irigasi berbiaya dan saham dengan data metode belum cukup. | PASS · 32,65 kg gabah. Saham belum dapat diputuskan dan tidak punya kalkulasi. Satu subtotal KNOWN_SUBTOTAL berstatus PARTIAL hanya memuat kalkulasi panen dan mengecualikan ID saham. | [Input dan hasil](revamp/acceptance/AT55.json) |

Contoh lama AT55 memberi tujuan penjualan kembali sehingga memasuki perniagaan. Kasus tambahan memakai tujuan objek belum diketahui, jenis saham dan sektor yang belum diketahui. Pemeriksa mengharuskan ada asesmen surat berharga. Untuk AT45 pengaman tarif uang tetap aktif. Tidak ada nilai rupiah buatan.
