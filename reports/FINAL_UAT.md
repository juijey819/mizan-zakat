# Laporan UAT Akhir (Final UAT Report) — Mizan Zakat Expert System

## Final Round — Audit Produk, Redesain UX/UI & Deployment · 27 Desember 2026

- **Pra-kondisi & Checkpoint:** Baseline didogfood langsung pada `https://mizan-zakat-id.vercel.app` (16 tangkapan layar) dan seluruh perubahan diawali checkpoint Git `checkpoint/pre-final-round-20261226` (`6dc509f`).
- **Uji Regresi Baru (`evaluation.test_final_round`):** **PASS** — memverifikasi `CUSTODY` basis `0` tanpa shortfall, teks natural Gaji Rp250.000 tanpa klausa pembayaran terdahulu, Hero WebP `< 250 KB` (126 KB), `load()` membaca `/knowledge.json`, `0` warning `side-tab` dari `impeccable detect`, `Ruang operator` tidak menonjol di header publik, CTA `Jalankan penilaian` di dalam viewport `1366×860` pada Studi Kasus Utama 8 entri, ringkasan parsial `Rp250.000` tetap tampil tanpa false-positive *dhammul-amwal*, loading state `#riwayat`, serta default `CORP` `GREGORIAN` & penyembunyian chip simulasi ketika harga Admin aktif.
- **UAT Browser Playwright (`tests/e2e/test_uat_browser.py`):** **20 / 20 PASS, 0 FAIL** (`UAT-01`..`UAT-20` + `REV-BENCHMARK`, `REV-TRIAGE`, `REV-EDUCATION`, `REV-V21-FEATURES`, `REV-CORP-S58`, `REV-V21-MONEY`, `REV-UI-GUARDS`).
- **Uji Proxy Vercel (`tests/test_proxy.mjs`):** **1 / 1 PASS**; seluruh suite backend, `evaluation.m0`, `probes_native`, `test_education`, `test_v21_features`, `evaluation.test_web`, `scripts.coverage`, `evaluation.browser_e2e`, `evaluation.browser_reasoning`, dan `test_uat_reasoning` dijalankan dalam satu eksekusi akhir `test.ps1` sebelum push & sinkronisasi server backend.
- **NOT_RUN / Batas Tersisa:** Validasi resmi pakar fikih/BAZNAS/MUI secara langsung terhadap cabang khilafiyah, peninjauan GUI manual Protégé Desktop 5.2.0 terhadap OWL `7d03be85...`, serta uji pengguna akhir eksternal skala luas belum dilakukan.

---

## Pusat Pengetahuan Zakat, Bantuan Kontekstual & Perbaikan `DEF-14`/`DEF-15` · 15 Desember 2026

**PASS (`cmd /c test.cmd` exit `0` pasca-suntingan akhir kode/UI/CSS).**
- **UAT Browser Playwright (`tests/e2e/test_uat_browser.py`):** **16 / 16 PASS, 0 FAIL** (termasuk `REV-EDUCATION`: FAQ beranda *"Pahami Zakat Sebelum Menunaikannya"*, halaman `#panduan`, pencarian langsung, kategori 15 bagian + CTA `#penilaian/MON_SHARE`, bantuan kolom formulir, bantuan kriteria unmet di `#hasil` + deep link `#panduan/...`, dan `390px` mobile tanpa horizontal overflow pada [education-panduan-390.jpg](screenshots/final/education-panduan-390.jpg)).
- **Regresi Form Web (`evaluation.browser_reasoning`):** **35 / 35 PASS** (termasuk `logam-harga` tanpa fallback `nisab Rp85`, `logam-ribu` `#1 · Rp160.000`, dan `emas-kadar` follow-up kemurnian).
- **Uji Edukasi Dinamis & Kontrak (`evaluation.test_education`):** **PASS** (16 konsep, 12 kategori, 9 simulasi hipotetis, 14 field helps, 7 criterion helps, dan verifikasi mutasi parameter dinamis tanpa angka hardcode frontend).
- **UAT Penalaran (`tests/reasoning/test_uat_reasoning.py`):** **22 / 22 PASS, 0 FAIL**.
- **Suite Penuh (`cmd /c test.cmd`):** **PASS** (`M0` 22.139 DL, 45 SWRL / 549 triple / 52 probe, 6/6 ablasi, 35/35 penjelasan, `npm ci && tsc && build`, `test_web`, **`Coverage 45 71 []`**, `browser_e2e`).
- **NOT_RUN:** Telaah langsung pakar fikih/BAZNAS, GUI manual Protégé Desktop 5.2.0 pada `1673407f...`, uji pengguna awam nyata, deployment publik backend FastAPI + JDK 8, dan regenerasi manifest ZIP distribusi.

---

## Revisi sinkronisasi OWL, domain & triage awam · 15 Desember 2026 (riwayat sebelumnya)

**PASS (`cmd /c test.cmd` exit `0`).** Setelah konsolidasi OWL murni (`1673407f4028d83e089bbf471d06545a0ace4e749a2f19e1431ef8bf3f306667`, **22.139** aksioma DL, **45** SWRL, tanpa monkey-patch di `zakat/registry.py`), terjemahan 25 catatan `sourceUseNote` ke Bahasa Indonesia, perbaikan `DEF-10` s.d. `DEF-13` (termasuk crash HTTP 422 `costs="LISTED"`, input `personal_debt`, *follow-up* *'urf*/biaya/Fitrah tunai, dan **Triage Situasi Awam** + bantu simulasi harga), seluruh rangkaian terpadu dijalankan ulang:
- **UAT Penalaran & Pellet (`tests/reasoning/test_uat_reasoning.py`):** **22 / 22 PASS, 0 FAIL** (`REASONING-PELLET` + `UAT-01`..`UAT-21`).
- **UAT Browser Playwright (`tests/e2e/test_uat_browser.py`):** **15 / 15 PASS, 0 FAIL** (menambahkan `REV-TRIAGE`, tangkapan layar akhir `reports/screenshots/final/triage-wizard-1366.jpg`).
- **Regresi Browser Rilis (`evaluation.browser_e2e`):** **PASS** (termasuk `1366-beranda.jpg` dengan Triage Situasi Awam, T3/T4 `1366px` & `390px`, Peternakan konteks anak/perwalian editable, Penghasilan SK 15/2026, Master Case).
- **Suite Penuh (`cmd /c test.cmd`):** **PASS** (`M0`, `52/52` probe SWRL, `6/6` ablasi, seluruh suite kebijakan/API/Master Case, `npm ci && tsc && build`, ekspor, paritas, **`Coverage 45 71 []`**).
- **NOT_RUN:** Validasi pakar fikih/BAZNAS langsung, eksekusi GUI Protégé Desktop 5.2.0 manual pada `ontology/zakat-integrated.owl` revisi (`1673407f...`), uji pengguna awam langsung, serta deployment publik backend FastAPI + JDK 8 + uji beban.

---

## Revisi konsultasi · 14 Desember 2026 (riwayat sebelumnya)

**PASS**. Rangkaian lokal Windows selesai. Katalog penerimaan 71/71, 45/45 ID aturan SWRL tercakup dalam 52 hasil probe dan kontrol yang lulus. Hasil lainnya dicatat per suite karena kasus saling beririsan.

| Pemeriksaan | Hasil | Bukti |
|---|---|---|
| Regresi Windows, M0, rilis, TypeScript, build, paritas | PASS | [Log](revamp/native.log), [cakupan](../evaluation/coverage.json) |
| UAT awal Chromium | 13/13 PASS | [Baseline](BASELINE_UAT.md) |
| UAT browser baru | 14/14 PASS | [Rekap](uat_browser_revamp_final.json), [layar](screenshots/revamp_final/) |
| Penalaran dan enam uji ablasi | 21/21 PASS | [Rekap](uat_reasoning_revamp.json), [log](revamp/reasoning-revamp.log) |
| Regresi konsultasi | 10/10 PASS | [Kasus](revamp/cases/), [log](revamp/cases.log) |
| AT45, AT48, AT55 | 3/3 PASS | [Analisis](INFERENCE_TASK_VALIDATION.md), [log](revamp/trace.log) |
| Pemeriksaan ulang 1366 px dan 390 px setelah menghapus pesan berulang | PASS | [Rekap](../evaluation/browser-replay/report.json), [log](revamp/replay.log) |

**FAIL**. Integritas manifest ZIP asli, 138 ketidakcocokan dari 315. [Bukti](revamp/before/zip-sha256.log). Tidak ada kegagalan tersisa pada pemeriksaan aplikasi di tabel. Dua putaran browser awal sempat melewati 90 detik untuk studi kasus besar. T4 terakhir selesai dalam 48,47 detik dengan batas tunggu uji 240 detik. Kecepatan dapat berubah saat mesin dibebani. Galat tanggal kosong, pengecekan urutan entri, pemilihan bukti SWRL dan pesan ganda sudah dikoreksi dan diuji ulang.

**NOT_RUN**. Penilaian pakar independen, penelitian kegunaan dengan partisipan manusia, uji beban produksi, deployment dan eksekusi Linux dalam revisi ini. Pemeriksaan UI bersifat otomatis dengan data uji.

**UNSUPPORTED atau REVIEW**. Fitrah tunai tanpa tarif yang terverifikasi, produk tanpa cabang yang cukup seperti sukuk dan reksa dana, fakta hak yang bersengketa serta lintas versi kebijakan yang belum jelas. Menguji bahwa sistem menahan hasil dapat berstatus PASS meski putusan domain tetap terbuka.

### Contoh empat catatan

[Fixture](../tests/fixtures/consultation.json) menggunakan gaji Rp6 juta, bonus Rp2 juta dan dua rekening Rp100 juta, termasuk titipan Rp20 juta pada rekening kedua. [Hasil](revamp/cases/benchmark.json) menunjukkan kewajiban penghasilan Rp200.000. Dasar saldo pribadi Rp180 juta dengan riwayat dan harga acuan belum tersedia. Hanya subtotal penghasilan yang disajikan. [Layar ponsel](screenshots/revamp_final/benchmark-390.jpg).

### Bukti HTTP

Setiap tautan memuat masukan terpandu dan hasil aktual lengkap. Durasi mencakup penantian HTTP di mesin uji. Entri yang ditolak di antarmuka dan masukan negatif diperiksa terpisah pada UAT-20. Baris T4 menampilkan sisi alternatif dan memuat kedua hasil di JSON.

| Run | Objek uji | Status dan nilai mentah | Detik |
|---|---|---|---|
| [run-01-T3](screenshots/revamp_final/run-01-T3.json) | SALARY | income ESTABLISHED 250000.000 IDR | 11.95 |
| [run-02-T3](screenshots/revamp_final/run-02-T3.json) | SALARY, SALARY | income UNDETERMINED  | 5.5 |
| [run-03-T3](screenshots/revamp_final/run-03-T3.json) | SALARY, BONUS | income ESTABLISHED 200000.000 IDR | 4.77 |
| [run-04-T3](screenshots/revamp_final/run-04-T3.json) | FREELANCE, FREELANCE | income UNDETERMINED  | 4.39 |
| [run-05-T3](screenshots/revamp_final/run-05-T3.json) | GOLD, GOLD | gold UNDETERMINED  · trade UNDETERMINED  | 7.09 |
| [run-06-T3](screenshots/revamp_final/run-06-T3.json) | BANK_BALANCE | money ESTABLISHED 3750000.000 IDR | 3.28 |
| [run-07-T3](screenshots/revamp_final/run-07-T3.json) | BANK_BALANCE | money NOT_ESTABLISHED 0 IDR | 2.97 |
| [run-08-T3](screenshots/revamp_final/run-08-T3.json) | SHARE | securities ESTABLISHED  | 2.88 |
| [run-09-T3](screenshots/revamp_final/run-09-T3.json) | TRD | trade ESTABLISHED 5000000.000 IDR | 2.69 |
| [run-10-T3](screenshots/revamp_final/run-10-T3.json) | PADDY | agriculture ESTABLISHED 65.3 KG_PADDY | 2.89 |
| [run-11-T3](screenshots/revamp_final/run-11-T3.json) | GOAT | livestock ESTABLISHED 1 HEAD | 2.73 |
| [run-12-T3](screenshots/revamp_final/run-12-T3.json) | FIT | fitrah ESTABLISHED 7.5 KG_FOOD | 1.94 |
| [run-13-T3](screenshots/revamp_final/run-13-T3.json) | CAPTURE | fishery ESTABLISHED 5000000.000 IDR | 2.59 |
| [run-14-T3](screenshots/revamp_final/run-14-T3.json) | MIN | mining ESTABLISHED 7500000.000 IDR | 2.8 |
| [run-15-T3](screenshots/revamp_final/run-15-T3.json) | MANUFACTURING | industrialGoods ESTABLISHED 7500000.000 IDR | 2.56 |
| [run-16-T3](screenshots/revamp_final/run-16-T3.json) | MINING_OUTPUT | MINING_RECLASSIFICATION_REQUIRED | 0.31 |
| [run-17-T3](screenshots/revamp_final/run-17-T3.json) | SALARY, BONUS, INTERNAL_TRANSFER, BANK_BALANCE, CASH, GOLD, GOLD, SHARE | money UNDETERMINED  · money NOT_ESTABLISHED 0 IDR · gold NOT_ESTABLISHED 0 G_GOLD · trade UNDETERMINED  · securities UNDETERMINED  · income ESTABLISHED 250000.000 IDR | 22.7 |
| [run-18-T4](screenshots/revamp_final/run-18-T4.json) | SALARY, BONUS, INTERNAL_TRANSFER, BANK_BALANCE, CASH, GOLD, GOLD, SHARE | money UNDETERMINED  · money NOT_ESTABLISHED 0 IDR · gold NOT_ESTABLISHED 0 G_GOLD · trade UNDETERMINED  · securities UNDETERMINED  · income ESTABLISHED 1000000.000 IDR | 48.47 |
| [run-19-T3](screenshots/revamp_final/run-19-T3.json) | SALARY, BONUS, INTERNAL_TRANSFER, BANK_BALANCE, CASH, GOLD, GOLD, SHARE | money UNDETERMINED  · money NOT_ESTABLISHED 0 IDR · gold NOT_ESTABLISHED 0 G_GOLD · trade UNDETERMINED  · securities UNDETERMINED  · income ESTABLISHED 250000.000 IDR | 24.06 |
| [run-20-T3](screenshots/revamp_final/run-20-T3.json) | SALARY, BONUS, BANK_BALANCE, BANK_BALANCE | money UNDETERMINED  · income ESTABLISHED 200000.000 IDR | 10.34 |

---

## Catatan historis sebelum revisi konsultasi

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
