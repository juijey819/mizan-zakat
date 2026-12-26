# Audit perjalanan pengguna Mizan

14 Desember 2026 · konsultasi Indonesia di Windows · evaluasi oleh pengembang melalui Chromium dan hasil API. Tidak melibatkan panel pengguna, amil, atau pakar independen.

## Pengalaman umum

Halaman awal menawarkan **Periksa satu jenis harta** dan **Periksa seluruh harta saya**. Keduanya menyusun satu kumpulan fakta. Penilaian biasa menjalankan klasifikasi, pemeriksaan syarat, perhitungan dan analisis relasi. Tugas individual ada di Mode akademik. Perbandingan tersedia setelah hasil. Pengguna bisa kembali ke isian yang relevan, mengoreksi angka, atau menghapus catatan di penilaian awal. Menghapus baris lama di pembanding dibatasi karena kontrak lama menggunakan nomor urut sebagai identitas.

Konteks pribadi Muslim dewasa, pemilikan biasa dan perolehan sah dijelaskan sebagai asumsi yang dapat diubah. Ringkasan isian menampilkan kondisi awal lainnya. Antarmuka tidak meminta pengguna mengulang agama atau usia pada setiap kartu. Kondisi yang diragukan dapat dipilih sebagai belum diketahui. Input terpandu tetap berupa laporan mandiri. Rujukan tertulis hanya membuktikan bahwa pengguna menyediakan rujukan. Aplikasi tidak mengautentikasi dokumen.

## Tinjauan tiap formulir dan hasil

Kolom kedua menilai relevansi, kejelasan dan kewajaran pertanyaan. Kolom ketiga membahas ketepatan domain dan kedalaman inferensi. Kolom terakhir menilai penjelasan, manfaat praktis dan batasnya. Rujukan ke UAT mengacu pada pengujian bernomor di [hasil](FINAL_UAT.md).

| Lingkup | Pengalaman pengisian | Keputusan dan pengendalian | Yang terlihat dan tindakan berikutnya |
|---|---|---|---|
| Penghasilan · 01–04 | Gaji, bonus, THR dan honor berulang dalam satu konsultasi. Jumlah berjalan mengikuti tanggal aktual. | Pemisahan transfer dan perkiraan, pengelompokan bruto, ambang dan pembayaran terdahulu. | Lihat setiap penerimaan serta sisa pembayaran. Bulan rendah tetap memerlukan akumulasi tahunan. Formulir menilai satu bulan penerimaan aktual tiap kali. |
| Logam · 05–06 | Berat, karat atau kadar, tujuan dan tanggal kepemilikan. | Simpanan dan barang dagangan berbeda kelompok. Perhiasan tertentu perlu telaah. | Pengguna dapat mengubah tujuan di simulasi. Pilihan karat mengasumsikan kadar nominal k/24. Utamakan kadar sertifikat. |
| Kas · 07–08 | Nama rekening, saldo yang mencakup titipan, lama kepemilikan dan riwayat. | Kurangi titipan satu kali. Catatan historis perlu harga pada tanggal yang sesuai. Tanggal pembukaan tidak cukup membuktikan kontinuitas. | Saldo pribadi terlihat walau haul terbuka. Untuk beberapa rekening berikan minimum gabungan, periode dan harga emas maksimum. |
| Saham · 09 | Maksud investasi, sektor, nilai, hasil, identitas dan rujukan. | Cabang perdagangan berbeda dari laba produktif. Klaim pembayaran emiten perlu kecocokan bukti. | Isian laba muncul untuk investasi jangka panjang. Metode yang belum didukung tetap terbuka. |
| Niaga · 10 | Pilihan total atau komponen, utang dan jatuh tempo. | Neraca lancar memisahkan alat kerja. Utang kosong dibedakan dari utang nol. | Rincian aktiva dan utang dapat diperiksa. Stok yang dicatat dua kali tetap memerlukan koreksi pengguna. |
| Pertanian · 11 | Bagian panen, tanggal, kg atau ton dan cara pengairan. | Normalisasi satuan dan batas kualitas mendahului penentuan kadar oleh Pellet. | Hasil dalam kg gabah dan penjelasan waktu panen. Panen dengan kondisi tak sepadan perlu telaah. |
| Ternak · 12 | Jumlah, spesies, tujuan dan cara pemeliharaan. | Tabel sesuai spesies dan ambang. Ternak untuk dijual perlu pemeriksaan cabang niaga. | Hasil dalam ekor dengan batas tabel. Kekosongan rincian tabel tidak diisi dengan tebakan. |
| Fitrah · 13 | Diri, jumlah tanggungan biasa, kelebihan kebutuhan dan lokasi. | Jadwal Jakarta 1447 H ditautkan pada rujukan. Cabang lain perlu waktu lokal dan sumber. | Keluarga biasa dapat melihat jumlah jiwa dan berat. Kasus berbeda per anggota memakai data terstruktur. Tarif uang belum terverifikasi. |
| Perikanan · 14 | Tangkapan atau budidaya, nilai bagian, biaya dan harga. | Penilaian per kejadian. Biaya yang meragukan perlu telaah. | Terlihat dasar dan hasil, tanpa pemotongan biaya otomatis. |
| Tambang · 15 | Jenis mineral, perolehan, hak, harga dan riwayat tanpa tanggal buatan. | Hak yang disengketakan atau tanpa rujukan menahan proses. | Pengguna perlu menyertakan rujukan izin. Keterangan mineral adalah konteks bagi penelaah. |
| Industri · 16 | Barang atau jasa, bahan baku dan hasil jadi di luar stok yang telah dihitung. | Cabang dan ambang mengikuti jenis usaha. Mesin tetap dikeluarkan. | Rincian memungkinkan rekonsiliasi dengan neraca. Segmen campuran perlu laporan terpisah. |
| Temuan · 17 | Asal penemuan, ciri pemilik, hak atas lahan, cagar budaya dan deskripsi. | Mineral, benda hilang modern dan dugaan warisan budaya memiliki pengaman terpisah. | Deskripsi membantu penelaahan. Aplikasi tidak membaca teks bebas sebagai putusan hak. |
| Lintas harta · 18–20 | Hubungan muncul saat ada calon pasangan, perubahan skenario menargetkan satu catatan. | Skenario dihitung ulang. Anggota, konteks, metode dan satuan diperiksa sebelum menghitung selisih. | Hasil yang diketahui tetap tersedia. Kelompok tak sebanding, belum lengkap atau bertumpang tindih tidak disajikan sebagai total final. |

## Masalah yang dapat direproduksi

* REV-01. Kata “juta” sebelumnya diterjemahkan sebagai ribuan di pratinjau. Kasus gaji dan bonus menguji kesesuaian dengan backend.
* REV-02. Formulir membuat observasi riwayat rekayasa dan harga masa lalu. Pernyataan kini disimpan terpisah. Bukti [tanggal belum diketahui](revamp/cases/recovery-unknown.json) dan [haul setelah pulih](revamp/cases/recovery-recent.json).
* REV-03. Input harga tanpa rujukan sebelumnya mendapatkan identitas dokumen. Sekarang tetap laporan mandiri dan memicu permintaan rujukan bila diperlukan. [Regresi](revamp/cases/no-document.json).
* REV-04. Anggota belum terklasifikasi bisa membuat ringkasan tampak lengkap. [Penghasilan dengan emas belum jelas](revamp/cases/missing-purpose.json).
* REV-05. Tanggal penghasilan yang dihapus kembali menjadi hari penilaian. [Regresi tanggal kosong](revamp/cases/missing-date.json).
* REV-06. Perbandingan kg dengan rupiah kehilangan alasan beda satuan ketika tarif lokal ditahan. [Perbandingan](revamp/acceptance/AT45.json).
* REV-07. Dua pengujian browser melewati batas 90 detik saat skenario delapan entri berjalan bersama proses Pellet lain. Durasi skenario dicatat terpisah dalam bukti browser. Batas tunggu pengujian T4 diperpanjang menjadi 240 detik. Ini tidak meningkatkan kecepatan mesin.
