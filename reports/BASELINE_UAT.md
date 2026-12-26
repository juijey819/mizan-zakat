# Laporan Baseline UAT (Sebelum Perbaikan Fase F–H)

## Baseline sesi konsultasi · 14 Desember 2026

[UAT browser sebelum perubahan](uat_browser_revamp_before.json) lulus 13 dari 13 kelompok. [Tangkapan layar](screenshots/revamp_before/) dan [bukti rilis awal](revamp/before/) disimpan terpisah. Uji awal belum mendeteksi tanggal dan riwayat buatan maupun kelemahan subtotal. [Audit perjalanan](USER_JOURNEY_AUDIT.md) menjelaskan kasus reproduksi.

**Integritas arsip · FAIL.** Berkas yang tercantum di manifest diekstrak dari ZIP induk Mizan.zip ke direktori sementara terisolasi. Perintah Git for Windows `sha256sum -c SHA256SUMS` pada akar salinan memberi 177 cocok dan 138 tidak cocok dari 315 entri. [Log](revamp/before/zip-sha256.log). Manifest di dalam ZIP juga tidak cocok dengan OWL dan Worker.java di dalam ZIP. Hash OWL yang diekstrak identik dengan berkas aktif, `72919430522651c68b4f2c5a3aa3b727eeccd3c8d0941084caaf04c0e47965f7`. Manifest asli dipertahankan. Angka checksum pada sesi lama perlu dibaca sesuai paket saat itu.

---

## Catatan historis sebelum revisi konsultasi

Dieksekusi **sebelum mengubah kode aplikasi atau antarmuka** dari sudut pandang muzakki biasa yang tidak memahami ontologi, SWRL, Pellet, maupun kode internal kebijakan.

## 1. Status Suite Baseline Teknis Awal

- `.\test.cmd` & `evaluation.browser_e2e` pada konfigurasi sebelumnya lolos pada skenario yang diisi contoh sintetis pra-revisi.
- **Namun**, uji UAT pengguna biasa (`UAT_PHASE=baseline`) mengungkap tingkat kegagalan nyata yang tinggi ketika pengguna memasukkan fakta normal lewat UI maupun formulir terpandu tanpa mengetahui trik internal.

## 2. Ringkasan Hasil Eksekusi Baseline

- **Browser Playwright UAT (`tests/e2e/test_uat_browser.py`):** **2 / 12 PASS, 10 FAIL** (`reports/uat_browser_baseline.json`)
- **Reasoning & Form-to-Pellet Baseline (`tests/reasoning/test_uat_reasoning.py`):** **15 / 21 PASS, 6 FAIL** (`reports/uat_reasoning_baseline.json`, dengan `REASONING-PELLET` & 6 ablasi SWRL `PASS`)

## 3. Rincian Kegagalan Baseline Teramati

| ID UAT | Jalur | Hasil Aktual Baseline | Akar Masalah yang Teramati |
|---|---|---|---|
| **UAT-01** | Browser + Form Penghasilan (`10.000.000`) | **FAIL** (`HTTP 422 SCHEMA_INVALID`) | Format angka pemisah ribuan titik khas Indonesia (`10.000.000`) ditolak oleh validator kontrak/decimal (`/income_events/0/amount_gross/value`). |
| **UAT-02** | Browser Gaji 6 jt + Bonus 2 jt | **FAIL** (`TimeoutError`) | Formulir Penghasilan tidak menyediakan cara langsung untuk menambah komponen penghasilan kedua (Bonus/THR/Komisi/Freelance) dalam satu konsultasi pendapatan; user dipaksa keluar ke picker aset umum. |
| **UAT-03** | Browser Freelance 4 jt + 2 jt | **FAIL** | Tidak ada opsi jenis `Freelance` eksplisit pada dropdown jenis penerimaan, dan alur penambahan multi-kejadian tidak ergonomis. |
| **UAT-05 / UAT-06** | Browser Emas Simpanan vs Jual Kembali | **FAIL** | Dua medan berlabel mengandung kata `"Logam"` (`Logam` dan `Berat (gram) atau nilai rupiah untuk logam lain`) bentrok serta membingungkan; `price` terancam diabaikan jika `document` kosong. |
| **UAT-07** | Browser & Reasoning Tabungan Rp150 jt | **FAIL** (`MARKET_OBSERVATION_REQUIRED`) | Medan `Riwayat kestabilan saldo 1 tahun Hijriah` tersembunyi di `<details>` tertutup, DAN [forms.py](file:///c:/Users/Ahaf/Downloads/Mizan-Zakat-v1.3.2-handoff/Mizan/zakat/forms.py) baris 495 membuang diam-diam `Harga emas acuan` & `balance_reset` bila kotak tersembunyi `Rujukan bukti` kosong. |
| **UAT-09** | Reasoning Saham Trading | **FAIL** (`SECURITY_PROFILE_REVIEW`) | `sharia_evidence_ids` tetap kosong walaupun tujuan `TRADING` & sektor `TRADE` sudah diisi, karena `Rujukan bukti` tidak muncul saat dibutuhkan. |
| **UAT-10** | Browser & Reasoning Perniagaan (`TRD`) | **FAIL** (`OPERATING_CYCLE_REQUIRED` / `MARKET_OBSERVATION_REQUIRED`) | Medan pertama yang dilihat user adalah `"Fraksi kepemilikan Muslim"` (membingungkan); `Akhir siklus operasi` tidak berpenjelas bawaan; `Harga emas` yang sudah diketik dibuang jika `Rujukan bukti` kosong; tidak ada perincian komponen aktiva/aset operasional. |
| **UAT-11 / UAT-12** | Browser Pertanian & Peternakan | **FAIL** (`IndexError` kalkulasi kosong) | Nilai bawaan `quality` / `costs` / `complete` pada `AGR` kosong (`Pilih jawaban`), membuat user biasa yang mengisi komoditas, berat, dan pengairan tidak mendapat angka kecuali mengisi konfirmasi teknis. |
| **UAT-13** | Browser Zakat Fitrah (`#penilaian/FIT`) | **FAIL CRITICAL** (`HTTP 422: Kolom di luar formulir.`) | Frontend menyuntikkan `lawful: "LAWFUL"` pada seluruh entri termasuk `FIT`, padahal skema modul `FIT` tidak memiliki field `lawful`. Selain itu, `Akhir Ramadan (WIB)`, `Beras tersedia (kg)`, dan `Kebutuhan pokok (kg)` membebani pengguna awam. |
| **UAT-14 / 15 / 16** | Browser & Reasoning Perikanan, Pertambangan, Perindustrian | **FAIL** (`PRODUCTION_COST_REVIEW`, `MARKET_OBSERVATION_REQUIRED`) | `price` dibuang diam-diam tanpa `document`; pilihan `costs` pada `FSH`/`MIN` tidak jelas untuk pengguna tanpa biaya pengurang. |
| **UAT-17** | Browser Rikaz & Barang Temuan | **FAIL** | Dropdown `Asal benda` hanya memuat `Simpanan lama`, `Barang hilang modern`, dan `Belum diketahui`; tidak membedakan **mineral alami**, **kepemilikan lahan (milik sendiri vs orang lain vs umum)**, dan **barang dengan ciri pemilik** (`luqatah`). |
| **UAT-18 / UAT-19** | Browser Studi Kasus Utama & T4 | **PASS** teknis, **CACAT UX** | Halaman hasil Master Case terlalu panjang ke bawah, menempatkan 4 kotak kuning peringatan teknis & kelompok `UNDETERMINED` di atas kelompok `ESTABLISHED` (`Rp250.000` baru terlihat setelah scroll panjang), serta tetap menampilkan token teknis (`basis-times-rate`, `INC_BAZNAS_2026_GROSS`, `Total unit sejenis lengkap`). |

Tangkapan layar baseline tersimpan di [reports/screenshots/baseline](file:///c:/Users/Ahaf/Downloads/Mizan-Zakat-v1.3.2-handoff/Mizan/reports/screenshots/baseline).
