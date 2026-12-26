# Laporan UAT Akhir (Final UAT Report) — Mizan Zakat Expert System

**Tanggal evaluasi:** 14 Desember 2026  
**Ontologi aktif:** `ontology/zakat-integrated.owl` (`v2.0.0`, `SHA-256 72919430522651c68b4f2c5a3aa3b727eeccd3c8d0941084caaf04c0e47965f7`, **22.135** aksioma inti OWL 2 DL, **45** aturan SWRL)  
**Mesin penalaran:** Pellet **2.2.0** (`OWL API 4.2.8`, JDK **`1.8.0_514`**) · Python **3.12** / FastAPI · React / TypeScript (`web/dist/`)

---

## 1. Perbandingan Baseline vs Pasca-Perbaikan (Sebelum → Sesudah)

| Suite / Lapisan Verifikasi | Hasil Baseline | Hasil Final Pasca-Perbaikan | Bukti Berkas Aktual |
|---|---|---|---|
| **UAT Browser Playwright (`tests/e2e/test_uat_browser.py`)** | **2 / 12 PASS, 10 FAIL** | **13 / 13 PASS, 0 FAIL** | `reports/uat_browser_baseline.json` → `reports/uat_browser_final.json` |
| **UAT Penalaran & Form-to-Pellet (`tests/reasoning/test_uat_reasoning.py`)** | **15 / 21 PASS, 6 FAIL** | **21 / 21 PASS, 0 FAIL** | `reports/uat_reasoning_baseline.json` → `reports/uat_reasoning_final.json` |
| **Regresi Browser Rilis (`evaluation.browser_e2e`)** | Lulus hanya pada jalur lama / gagal saat UI `INC` digeser | **PASS** (`1366px` & `390px`, T3/T4, Master Case, SK 15/2026, Peternakan, Matriks) | `evaluation/browser-replay/report.json` |
| **Suite Regresi Penuh (`.\test.cmd`)** | Lulus contoh sintetis (cacat formulir & input Indonesia belum teruji) | **PASS** (exit code `0`: M0, 45 SWRL / 549 triple, 6/6 ablasi, 63 regresi, overlap, guided, API, policy, extended, Master+37 AT, `Coverage 45 71 []`, build & paritas web) | `evaluation/coverage.json`, `evaluation/profile.json` |

---

## 2. Rincian Status Uji UAT Final (`UAT-01` s.d. `UAT-20` + Pellet)

### A. Lapisan Browser End-to-End (`tests/e2e/test_uat_browser.py`, `UAT_PHASE=final`)

| ID Uji | Skenario Muzakki | Status Final | Bukti Teramati di Browser & Tangkapan Layar |
|---|---|---|---|
| **UAT-01** | Gaji `Rp10.000.000` diketik dengan pemisah ribuan titik (`10.000.000`) per 14 Des 2026 | **PASS** | `Rp250.000`, tanpa `basis-times-rate` / `INC_BAZNAS_2026_GROSS` / `Total unit sejenis lengkap` terbuka (`uat01-salary-result.jpg`) |
| **UAT-02** | Gaji `Rp6.000.000` + tombol inline `"+ Tambah komponen penghasilan"` bonus `Rp2.000.000` | **PASS** | Terjumlah `Rp8.000.000` dalam satu alur penghasilan → `Rp200.000` (`uat02-salary-bonus.jpg`) |
| **UAT-03** | Dua penerimaan `Freelance` (`Rp4.000.000` + `Rp2.000.000`) | **PASS** | Opsi `FREELANCE` tersedia langsung; hasil `UNDETERMINED` + pertanyaan/panduan akumulasi tahunan |
| **UAT-05 & UAT-06** | Emas simpanan `60 g` vs emas tujuan jual (`RESALE`) `40 g` | **PASS** | Label `Jenis logam mulia` bebas bentrok, preset `24K/22K/18K` tersedia, klasifikasi terpecah `gold` + `trade` (`uat05-gold-form.jpg`, `uat06-gold-split-result.jpg`) |
| **UAT-07** | Tabungan `Rp150.000.000` + harga emas `Rp1.500.000/g` + stabilitas saldo haul | **PASS** | Input tidak dibuang saat `Rujukan bukti` tak diisi manual → `ESTABLISHED` `Rp3.750.000` (`uat07-savings-result.jpg`) |
| **UAT-08 & UAT-09** | Tabungan `Rp150.000.000` berisi titipan `Rp20.000.000` + Saham `TRADING` `Rp200.000.000` | **PASS** | Dana titipan dieksklusi menjadi `Rp130.000.000`; saham trading terhitung `Rp5.000.000` |
| **UAT-10** | Perniagaan mode komponen neraca (`Persediaan 150M + Kas 60M + Piutang 40M − Utang 50M`, aset tetap `120M` dieksklusi) | **PASS** | Aset tetap operasional dicatat di `excluded_operational_components` → neto `Rp200.000.000` → `Rp5.000.000` (`uat10-trade-form.jpg`, `uat10-trade-result.jpg`) |
| **UAT-11 & UAT-12** | Pertanian `653 kg` padi tadah hujan & Peternakan `40` ekor kambing gembala | **PASS** | `65,3 kg gabah` & `1 ekor kambing` (`HEAD`) langsung tanpa error pengosongan field default |
| **UAT-13** | Zakat Fitrah (`diri sendiri + 2 tanggungan`, satuan `KG_FOOD`) | **PASS** | Crash HTTP 422 hilang; hasil `7,5 kg makanan pokok`, rincian **`3 jiwa × 2,5 kg makanan pokok/jiwa`** (`uat13-fitrah-form.jpg`, `uat13-fitrah-result.jpg`) |
| **UAT-14, 15, 16** | Perikanan (`Rp200 jt`), Pertambangan izin sah (`Rp300 jt`), Industri manufaktur (`Rp300 jt`) | **PASS** | Ketiganya menghasilkan `ESTABLISHED` lewat input pengguna biasa |
| **UAT-17** | Rikaz & Barang Temuan (distingsi mineral tambang, lahan orang lain/negara, *luqatah*) | **PASS** | Opsi `MINING_OUTPUT`, `Status lahan`, dan `ciri pemilik modern` tampil (`uat17-rikaz-form.jpg`); mineral alami ditahan `MINING_RECLASSIFICATION_REQUIRED` tanpa tarif 20% |
| **UAT-18 & UAT-19** | Studi Kasus Utama (8 harta) + Counterfactual T4 (`bonus diterima`) pada `1366px` & `390px` | **PASS** | Tidak ada horizontal overflow; kartu `ESTABLISHED` (`Rp250.000`) tampil paling atas (`uat18-master-1366.jpg`); simulasi bonus → delta `Rp750.000` (`Rp1.000.000`, `uat19-counterfactual.jpg`) |
| **UAT-20** | Validasi input negatif (`-5000000`) | **PASS** | Ditolak bersih di antarmuka dengan `role="alert"` |

### B. Ringkasan Rekapitulasi Uji Keseluruhan

- **Total kelompok uji UAT baru yang dijalankan otomatis:**
  - Uji browser Playwright UAT: **13 suite kasus** (`13 PASS`, `0 FAIL`).
  - Uji penalaran & kontrak Pellet (`test_uat_reasoning.py`): **21 kasus** (`21 PASS`, `0 FAIL`), meliputi `REASONING-PELLET` (entailment langsung + 6 ablasi SWRL) serta `UAT-01` s.d. `UAT-20`.
  - Uji regresi & kontrak sistem (`.\test.cmd` + `evaluation.browser_e2e`): **0 FAIL**, mencakup 45 aturan SWRL (549 triple), 63 kasus `test_system`, 71 baseline acceptance ID (`AT01`–`AT71`), 37 extended acceptance, dan 10 counterfactual Studi Kasus Utama.
- **Cacat teridentifikasi & diperbaiki:** **9 cacat (`DEF-01` s.d. `DEF-09`)**, seluruhnya berstatus **FIXED** dengan bukti regresi dalam [DEFECT_REGISTER.md](file:///c:/Users/Ahaf/Downloads/Mizan-Zakat-v1.3.2-handoff/Mizan/reports/DEFECT_REGISTER.md).
- **Cabang domain berstatus `REVIEW_REQUIRED` / `UNSUPPORTED` (dipertahankan sengaja agar sistem tidak mengarang hukum):** Pengairan pertanian campuran, konversi non-padi tanpa `P41`, perhiasan dipakai rutin, tarif uang Fitrah lokal tanpa instrumen daerah/tahun terverifikasi, tabel sapi/unta/kuda di luar rentang baku, saham tanpa data laba/dividen bersih, `SUKUK`/`MUTUAL_FUND`, piutang sengketa, temuan cagar budaya atau di lahan pihak lain, serta penghasilan sebelum `2026-02-21` pada profil `2026`.
- **Pemeriksaan `NOT_RUN` & Asumsi Domain Belum Terverifikasi Eksternal:**
  1. Validasi langsung oleh pakar syariah / ulama / otoritas BAZNAS atau MUI (**NOT_RUN**).
  2. Eksekusi ulang GUI interaktif **Protégé Desktop 5.2.0** secara manual pada `zakat-integrated.owl` versi `45` SWRL (**NOT_RUN** — penalaran terverifikasi secara otomatis melalui **OWL API 4.2.8 + Pellet 2.2.0** pada JDK `1.8.0_514`).
  3. Deployment runtime publik FastAPI + JVM (kontainer Docker/cloud publik) serta uji beban & penetrasi keamanan publik (**NOT_RUN** — ekspor statis `web/dist/` hanya memaketkan antarmuka, katalog, 6 contoh tersimpan, dan ontologi unduhan; asesmen baru tetap memerlukan server backend FastAPI+Pellet).

---

## 3. Perintah Reproduksi Lengkap

```powershell
# 1. Jalankan suite rilis penuh (M0, probe SWRL, Pellet ablasi, API, formulir, Master Case, web build & paritas, coverage)
cmd /c test.cmd

# 2. Jalankan uji browser E2E rilis (1366px & 390px)
.venv-win\Scripts\python.exe -m evaluation.browser_e2e

# 3. Jalankan uji penalaran Pellet & domain UAT-01..UAT-20
$env:UAT_PHASE='final'; .venv-win\Scripts\python.exe -u tests/reasoning/test_uat_reasoning.py

# 4. Jalankan uji browser Playwright UAT lengkap + hasilkan tangkapan layar akhir
$env:UAT_PHASE='final'; .venv-win\Scripts\python.exe -u tests/e2e/test_uat_browser.py
```
