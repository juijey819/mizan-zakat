# Audit Pengalaman Pengguna (UX Audit) — Perspektif Muzakki Awam

Audit dilakukan pada antarmuka `v2.0.0` awal sebelum perbaikan Fase G–H (`reports/screenshots/baseline/uat10-trade-form.jpg`, `uat13-fitrah-form.jpg`, `1366-master-hasil.jpg`).

## 1. Masalah Kritis yang Menghentikan Pengguna

1. **Crash 422 pada Modul Zakat Fitrah (`FIT`):** Membuka `#penilaian/FIT` lalu langsung mengisi jumlah tanggungan dan satuan memicu HTTP 422 `"Kolom di luar formulir."` karena state bawaan menambahkan `lawful: "LAWFUL"` yang tidak dikenali oleh skema `FIT`.
2. **Pemblokiran Angka Format Indonesia (`10.000.000`):** Pengguna mengetik titik pemisah ribuan Indonesia (`10.000.000`, `150.000.000`) namun backend menolak dengan `SCHEMA_INVALID` — bahkan angka seperti `10.000` berisiko terbaca sepuluh rupiah.
3. **Jebakan Input Hilang Akibat `Rujukan bukti` Tersembunyi (`forms.py:495`):** Pada 6 modul (`MON`, `MET` jualan, `TRD`, `FSH`, `MIN`, `IND`), pengguna mengisi `Harga emas acuan` dan `Riwayat kestabilan saldo`, tetapi formulir menyembunyikan `Rujukan bukti` di `<details>` yang tertutup sementara backend membuang harga & riwayat bila `Rujukan bukti` kosong. Pengguna menerima hasil `UNDETERMINED` seakan-akan belum mengisi harga.
4. **Layar Kosong Saat Memuat Awal:** Ketika `/knowledge.json` sedang diambil, `<App>` belum merender placeholder pemuatan, menghasilkan kilas layar kosong.

## 2. Masalah Kejelasan Formulir & Kompleksitas yang Membebani User

- **Penghasilan (`INC`):** Tidak ada tombol kontekstual *"Tambah komponen penghasilan lain"* (Gaji, Bonus, THR, Komisi, Tunjangan, Freelance) di dalam kartu Penghasilan; juga tidak ada jenis `COMMISSION`, `ALLOWANCE`, dan `FREELANCE`.
- **Fitrah (`FIT`):** Pengguna awam langsung disodori `Akhir Ramadan setempat (WIB)` (`dd/mm/yyyy --:--`), `Beras tersedia (kg)`, `Kebutuhan pokok keluarga (kg)`, dan pertanyaan panjang tanggungan sebelum melihat pilihan sederhana diri/keluarga dan konfirmasi kecukupan makanan pokok hari raya.
- **Perniagaan & Industri (`TRD` / `IND`):** Medan paling atas bertuliskan *"Fraksi kepemilikan Muslim"* (`0–1`) yang asing bagi pemilik toko Muslim tunggal, dan tidak memiliki input komponen neraca (persediaan, kas usaha, piutang, dikurangi aset operasional yang dikecualikan).
- **Rikaz (`RIK`):** Hanya bertanya `"Simpanan lama / Barang hilang modern"`, tanpa menggali lokasi tanah (milik sendiri vs orang lain/negara), ada tidaknya ciri pemilik (*luqatah*), atau mineral tambang alami.
- **Pertanian (`AGR`) & Perikanan (`FSH`):** Memaksa pengguna awam memilih opsi teknis `quality`, `costs`, dan `complete` yang kosong secara bawaan tanpa penjelasan apa yang terjadi bila dibiarkan kosong vs bila diisi eksplisit.
- **Emas (`MET`):** Medan `Logam` dan `Berat (gram) atau nilai rupiah untuk logam lain` sama-sama berlabel mirip; `Fraksi kemurnian` tidak punya pintasan kadar `24K / 22K / 18K`; tidak menjelaskan mengapa harga emas hanya diperlukan jika emas dijual (`niaga`).

## 3. Masalah Tampilan Hasil & Penjelasan (Section 10)

- **Label Teknis Terbuka di Halaman Hasil Utama:** Halaman hasil tetap menampilkan string kode/internal mentah kepada user biasa:
  - `Metode: basis-times-rate` (dilarang eksplisit oleh Section 10)
  - `Cabang: INC_BAZNAS_2026_GROSS` (dan `MON_PMA_COMPATIBLE_CAPITAL`, dll.)
  - `Total unit sejenis lengkap`
  - Judul kartu `Wajib menurut profil` yang terlalu generik dan kaku.
- **Urutan & Kepadatan Informasi:** Pada portofolio multi-harta (Master Case), **kewajiban yang sudah pasti (`Gaji = Rp250.000`) berada di paling bawah halaman**, terkubur di bawah 4 kotak alert kuning teknis dan 5 kartu `UNDETERMINED`/`NOT_ESTABLISHED`. User harus scroll beberapa layar untuk menemukan jawaban utama.
- **Penjelasan Kriteria Dangkal:** Baris syarat hanya menulis `"Kepemilikan: Terpenuhi"`, `"Asal harta: Terpenuhi"` tanpa menjelaskan *mengapa* berdasarkan fakta konkret milik user (mis. mengapa titipan Rp20 juta dikecualikan atau mengapa transfer internal tidak menambah penghasilan).
- **Ringkasan Sidebar Kanan Formulir:** Hanya menulis angka mentah tanpa satuan (`60` alih-alih `60 g`, `5.000` alih-alih `5.000 lembar` / `Rp10.000.000`).
