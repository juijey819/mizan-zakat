# Hasil pengujian Mizan · Zakat Expert System

## Verifikasi Terpadu Pasca-Revisi UX, Peternakan BAZNAS & Zakat Perusahaan `S58` · 26 Desember 2026

Seluruh suite dijalankan ulang pada `c:\Users\Ahaf\Downloads\Mizan-Zakat-v1.3.2-handoff\Mizan` (Windows, Python 3.12 `.venv-win`, JDK `1.8.0_514`, OWL API 4.2.8, Pellet 2.2.0, Edge/Chromium Playwright) dengan SQLite uji sementara setelah suntingan kode dan build frontend terakhir (`npm test`, `npm run build`, `scripts.export`), tanpa mengubah berkas ontologi `v2.1.0` (`SHA-256 7d03be856d0257b85da2c2ac2a3641709ac5327df6a4d94a0f95d7a9d53019c7`).

- **Ontologi & Reasoner (`evaluation.m0`):** **PASS** (`coreAxioms: 22327`, `coreDL: True`, `consistent: True`, `violations: []`, `rules: 55`, `unsatisfiable: '[]'`).
- **Backend, Kebijakan, Ablasi & Penalaran (`15/15` modul Python):** **PASS** — `evaluation.test_v21_features` (termasuk subjek kosong `INC`/`MET`/`LIV` Sapi 45 ekor, `CORP` komponen BAZNAS `GREGORIAN` `2,575%` = `Rp7.210.000`, dan rugi perusahaan `NOT_ESTABLISHED`), `test_education`, `test_transport`, `test_guided`, `test_api`, `test_policy`, `test_explanations`, `test_overlap`, `test_consultation`, `test_trace_consultation`, `test_extended`, `test_ablation` (6 ablasi SWRL), `test_master_and_acceptance` (Studi Kasus Utama + 10 counterfactual + 37 AT IDs), `test_system`, serta `tests/reasoning/test_uat_reasoning.py` (**22/22 PASS, 0 FAIL**).
- **Web Paritas & Browser Playwright:**
  - `evaluation.test_web`: **PASS** (paritas aset, katalog, `knowledge.json`, contoh uji, CORS).
  - `evaluation.browser_e2e`: **PASS** (desktop `1366px` & ponsel `390px` tanpa overflow, saham `TRADING`/`UNKNOWN`, SK 15/2026 & perbaikan tombol kartu, `LIV` tanpa dropdown subjek, Studi Kasus Utama T3/T4 & matriks kompetensi).
  - `evaluation.browser_reasoning`: **35/35 PASS** (seluruh kasus wajib, belum wajib, dan menunggu kelengkapan memverifikasi narasi serta isi `<details>Syarat yang diperiksa</details>`).
  - `tests/e2e/test_uat_browser.py` (`UAT_PHASE=final`): **19/19 PASS, 0 FAIL** (`UAT-01..UAT-20`, `REV-BENCHMARK`, `REV-TRIAGE`, `REV-EDUCATION`, `REV-V21-FEATURES`, `REV-CORP-S58`, `REV-V21-MONEY`).
- **Inspeksi Visual Tangkapan Layar (`reports/screenshots/final/`, `evaluation/browser-replay/`):** Terverifikasi langsung pada `uat05-gold-form.jpg`, `v21-liv-baznas-result.jpg`, `v21-money-total-desktop.jpg`, `390-beranda.jpg`, dan `corp-s58-gregorian.jpg` (kolom tabel rekonsiliasi rata kanan utuh tanpa pecah angka).
- **Optimasi Kecepatan Engine, Determinisme `ContinuousRulesStrategy` & Benchmark HTTP Langsung:**
  - `evaluation.test_transport` (`2/2 OK`, termasuk uji paralel `WorkerPool` dan fallback `patch.object(PELLET, "call")`) serta seluruh `15/15` modul backend (`test_master_and_acceptance`, `test_system` + `m0`, `test_ablation` 6/6, `test_uat_reasoning` `22/22 PASS`, dst.), `scripts.export`, `evaluation.test_web`, `evaluation.browser_e2e`, `evaluation.browser_reasoning` (`35/35 PASS`), dan `tests/e2e/test_uat_browser.py` (`19/19 PASS`) lulus setelah optimasi `WorkerPool` + paralelisasi `T2`/`T4` + kanonikalisasi `assessment-1`.
  - Benchmark HTTP langsung ke `http://127.0.0.1:8000` (`ZAKAT_PREWARM=1`, 2 worker `-Xmx768m`): 1 harta (`T3`) **3,041 dtk** → **1,864 dtk** hangat; Studi Kasus Utama 6 lingkup (`T3`) **8,517 dtk** (dari sebelumnya 17,924 dtk); perbandingan `T4` **17,701 dtk**.
- **NOT_RUN / Batas:** Verifikasi GUI Protégé Desktop 5.2.0 manual, validasi langsung ahli syariah/BAZNAS, pembaruan manifest checksum rilis distribusi akhir, dan deployment publik terpisah backend JVM/Python.

---

## Pemeriksaan lokal v2.1.0 · 26 Desember 2026 (arsip putaran sebelumnya)

Server FastAPI dimulai dengan `.\run.cmd` di Windows pada port 8015 menggunakan SQLite uji terpisah. `/v1/health` melaporkan v2.1.0 dan Pellet. Katalog API memuat 12 modul dan 55 aturan SWRL. SHA-256 OWL aktif sama dengan salinannya di `web/dist/`, yaitu `7d03be856d0257b85da2c2ac2a3641709ac5327df6a4d94a0f95d7a9d53019c7`. Versi engine proyek adalah Pellet 2.2.0 dengan OWL API 4.2.8 dan JDK 8.

### PASS

- **39/39 kasus formulir**, terdiri dari 35 kasus `evaluation.browser_reasoning` dan empat kasus tambahan untuk Perusahaan niaga, Perusahaan jasa, fitrah tunai Jawa Barat, serta sapi gembala pada profil pilihan. Hasil diuji pada semua 12 modul dan 16 kategori penilaian. [Teks yang terlihat oleh pengguna, tangkapan layar, dan data penilaian](../reports/v21-review/README.md).
- T1 mengenali panen 653 kg sebagai pertanian. T2 menetapkan kewajiban dalam kasus itu. T3 menghasilkan 65,3 kg dan Pellet mengembalikan `applicableRate` P10. T4 membandingkan dengan irigasi berbiaya, menghasilkan 32,65 kg pada alternatif dan selisih −32,65 kg. [Masukan dan hasil T1–T4](../reports/v21-review/tasks/).
- `evaluation.test_v21_features` menguji harga admin dan masa berlaku, fitrah daerah dan fallback, perusahaan termasuk kepemilikan 70% dan cakupan zakat, serta profil pilihan peternakan. [Respons pengujian](../reports/v21-review/features/).
- `npm.cmd test --prefix web` dan `npm.cmd run build --prefix web` selesai dengan exit `0`. UAT browser terarah lulus 2/2 untuk `REV-V21-FEATURES` dan `REV-V21-MONEY`. Kasus Perusahaan memeriksa dua persamaan sampai hasil Rp3.500.000. [Rekap UAT](../reports/uat_browser_v21_review.json).

### Temuan

- Tampilan Perusahaan awal menulis Rp220.000.000 − Rp20.000.000 = Rp140.000.000 pada satu baris. Setelah perbaikan di `web/app.tsx`, baris pertama menghasilkan Rp200.000.000 dan baris kedua mengalikan 0,7 menjadi Rp140.000.000. Hasil backend pada kedua run sebesar Rp3.500.000. [Hasil awal](../reports/v21-review/supplemental/perusahaan-niaga.json) · [Hasil sesudah perbaikan](../reports/v21-review/after/perusahaan-niaga.json).
- **FAIL integritas paket.** Dari 315 entri di `SHA256SUMS` historis, 147 hash berbeda terhadap folder aktif. Manifest tersebut perlu diperbarui saat pengemasan rilis.
- **NOT_RUN sesi ini.** Rangkaian `test.cmd` penuh, GUI Protégé, verifikasi pasar eksternal, validasi ahli, dan deployment publik. `coverage.json` memuat 71 acceptance berstatus PASS dan 55 aturan dengan probe positif, sedangkan `retested.log` memuat 73 hasil PASS untuk gabungan probe dan kontrol. Angka itu berasal dari artefak 25 Desember. `uat_browser_final.json` mencatat 1/1 untuk `REV-V21-MONEY` saja.

Bagian berikut memuat hasil historis v2.0.0.

## Pusat Pengetahuan Zakat & Perbaikan Logam Mulia · 15 Desember 2026

**PASS (`cmd /c test.cmd` exit `0` pasca-suntingan akhir kode/UI/CSS).** Seluruh rangkaian dijalankan pada Windows 11, Python 3.12, JDK `1.8.0_514`, OWL API 4.2.8, Pellet 2.2.0, Node/npm, dan Chromium Playwright dengan `ontology/zakat-integrated.owl` murni (`SHA-256 1673407f4028d83e089bbf471d06545a0ace4e749a2f19e1431ef8bf3f306667`, **22.139** aksioma inti DL, `consistent=true`, **45** SWRL):

- **Modul Edukasi Dinamis (`evaluation.test_education`):** **PASS** (`16` konsep dasar, `12` panduan kategori × 15 bagian, `9` simulasi perbandingan hipotetis, `6` FAQ beranda, `14` bantuan kolom formulir, `7` bantuan kriteria hasil, seluruh sumber/parameter/petikan tervalidasi, mutasi parameter `P26`/`P25`/`P01` merambat dinamis tanpa angka hardcode di React, serta verifikasi `DEF-14` & `DEF-15`).
- **Uji Ontologi, SWRL & Kebijakan (`evaluation.m0`, `scripts.probes_native`, `test_system`..`test_explanations`, `test_ablation`):** **PASS** (`45` aturan SWRL / `549` triple, `52` probe & kontrol negatif, `6/6` ablasi SWRL, `35/35` uji semantik penjelasan, studi kasus utama + `10` counterfactual, `37` extended AT).
- **Web, Paritas & Cakupan (`npm ci && tsc && build`, `scripts.export`, `evaluation.test_web`, `scripts.coverage`):** **PASS** (`0` kerentanan npm, paritas `web/dist/` dengan `catalog()` & `acceptance`, **`Coverage 45 71 []`**).
- **Browser & UAT Menyeluruh:**
  - `evaluation.browser_e2e`: **PASS** (`1366px` & `390px`, T3/T4, Master Case, SK 15/2026, Peternakan, Matriks Kompetensi).
  - `evaluation.browser_reasoning`: **35/35 PASS** (termasuk `logam`, `logam-harga` tanpa `nisab Rp85`, `logam-ribu` `#1 · Rp160.000`, `emas`, `emas-kadar`).
  - `tests/reasoning/test_uat_reasoning.py` (`UAT_PHASE=final`): **22/22 PASS, 0 FAIL**.
  - `tests/e2e/test_uat_browser.py` (`UAT_PHASE=final`): **16/16 PASS, 0 FAIL** (termasuk `REV-EDUCATION` pada beranda FAQ, `#panduan`, bantuan formulir/hasil, dan tata letak responsif `390px` yang diperiksa langsung lewat tangkapan layar).
- **NOT_RUN / Batas Rilis:** Validasi langsung ahli syariah/BAZNAS/MUI, eksekusi GUI interaktif Protégé Desktop 5.2.0 secara manual, deployment backend FastAPI + JVM publik (paket statis `web/dist/` tidak menjalankan Pellet sendiri), uji pengguna awam nyata, dan regenerasi manifest checksum paket rilis ZIP akhir.

## Rekonstruksi penjelasan · 15 Desember 2026 (riwayat sebelumnya)

Pengujian lokal Windows dengan Python 3.12, JDK 8, Pellet 2.2.0, OWL API 4.2.8, dan Chromium Playwright. SHA-256 OWL aktif tetap `1673407f4028d83e089bbf471d06545a0ace4e749a2f19e1431ef8bf3f306667`. Data sintetis hanya berada dalam masukan uji dan rekaman hasil.

### PASS

- **35/35 uji semantik** dengan [indeks masukan dan hasil](../reports/explanations/README.md), [status per kasus](../reports/explanations/summary.json), [log](../reports/explanations/final.log) dan [pemeriksaan ulang tautan](../reports/explanations/replay.json). Dari 280 pemeriksaan kriteria, 137 terpenuhi, 6 gagal, 7 belum genap waktu, 14 belum diketahui, 114 tidak berlaku dan 2 konflik. Keberhasilan uji berarti hasil sesuai ekspektasi kasus, termasuk jika kewajiban tetap belum dapat ditentukan.
- **61/61 uji sistem** di [pellet-suite.json](pellet-suite.json). [Pemeriksaan ulang terarah](retest-report.json) meliputi 15/15 kasus fitrah, uang, saham, konflik identitas dan perbandingan kebijakan. [Uji terpandu](guided.json) meliputi sebelas modul dan saham. [Log regresi](../reports/explanations/engine.log) mencakup uji tumpang tindih, penerimaan, skenario utama dan sepuluh perubahan fakta, serta 37 ID penerimaan lanjutan. Himpunan kasus saling beririsan.
- **AT45** menilai tiga jiwa di Jakarta tanggal 21 Maret 2026. Hasil awal 7,5 kg dan skenario tunai tanpa tarif lokal yang dapat dipakai. Tidak ada delta. [Masukan dan hasil AT45](../reports/revamp/acceptance/AT45.json).
- **AT48** memeriksa dukungan langkah, premis, kepala dan identitas run. [Bukti 16 hasil dan 3 kontrol negatif](../reports/revamp/acceptance/AT48.json) mencakup juga bukti T1/T2 tersimpan. Uji semantik menjalankan T1 dan T2 baru secara terpisah serta memeriksa jejak masing-masing hasil. [Contoh T1](../reports/explanations/classification.json), [contoh T2](../reports/explanations/criteria.json) dan [saksi P10 untuk 653 kg menjadi 65,3 kg](../reports/explanations/AGR.json).
- **AT55** memasangkan gabah 653 kg beririgasi berbiaya dengan saham yang belum dapat dinilai. Hanya 32,65 kg masuk `KNOWN_SUBTOTAL` berstatus `PARTIAL`. Asesmen saham tercantum sebagai pengecualian. [Masukan dan hasil AT55](../reports/revamp/acceptance/AT55.json).
- **22/22 UAT penalaran** termasuk enam ablasi terkendali di [laporan UAT](../reports/uat_reasoning_explanations.json). [Cakupan gabungan](coverage.json) berisi 71/71 acceptance dan 45 probe SWRL. Angka probe berasal dari artefak pengujian yang telah tersedia.
- **Web** lulus TypeScript, build, pemeriksaan aset, katalog, CORS dan [alur browser 1366 dan 390 piksel](browser-replay/report.json). Lihat [teks dan respons trading](../reports/explanations/stock-TRADING.json) dan [tujuan belum diketahui](../reports/explanations/stock-UNKNOWN.json). [Log browser](../reports/explanations/web-release.log).

### Contoh saham

Pada [15 Desember 2026](../reports/explanations/both.json) harga masukan Rp1.500.000 per gram menghasilkan nisab 85 × Rp1.500.000 = Rp127.500.000. Nilai pasar Rp100.000.000 mencapai 78,43% ambang, kurang Rp27.500.000. Perolehan tanggal 1 Desember baru berusia 14 hari. Nisab gagal dan waktu belum genap. Kedua alasan muncul tanpa pernyataan bahwa saldo pernah turun. Tidak ada pertanyaan tujuan yang berulang atau permintaan laba untuk trading. [Tujuan belum diketahui](../reports/explanations/purpose.json) menghasilkan satu pertanyaan tujuan dan tidak memilih metode. [Investasi jasa](../reports/explanations/profit.json) memakai hak laba Rp160.000.000 dengan hasil Rp4.000.000. [Skenario T4](../reports/explanations/comparison.json) membandingkan dua asesmen pada run berbeda. [Telaah sumber dan batas otomatisasi](../DECISIONS.md) mencatat EX-SHARE-01 sampai EX-SHARE-04 dan EX-MON-01.

### FAIL akhir

Tidak ada kegagalan yang tersisa pada pemeriksaan yang dijalankan. [UAT web terakhir](../reports/uat_browser_explanations_final.json) lulus **15/15** termasuk REV-TRIAGE. Lihat [tangkapan layar](../reports/screenshots/explanations_final/triage-wizard-1366.jpg) serta [masukan dan respons](../reports/screenshots/explanations_final/run-21-T3.json).

### Riwayat FAIL saat pengembangan

- Saksi P10 teramati dalam jejak namun belum ikut ke proyeksi asesmen. Penelusuran pendahulu perhitungan memperbaikinya. Uji observasi awal memakai dua rekening dengan riwayat satu rekening saja. Kasus tersebut kini menjadi kontrol negatif terpisah dari kasus penurunan sah.
- Pengambilan gambar Chromium sempat gagal dan berhasil saat diulang. Masalah pesan tanggal penerimaan yang muncul tiga kali diperbaiki di penjelasan, tanpa melonggarkan pencarian teks di tes.
- [UAT web awal](../reports/uat_browser_explanations.json) 14/15. Keterangan pernyataan mandiri berada dalam rincian tertutup. Keterangan kini terlihat di dekat konversi nisab.

### NOT_RUN pada putaran ini

Runner terpadu dari awal sampai akhir, M0 dan semua probe positif baru tidak dijalankan ulang. OWL, worker, nisab, kadar dan kalender tidak berubah. GUI Protégé, verifikasi pasar eksternal, telaah pakar dan publikasi backend tidak dilakukan.

### Perintah yang dijalankan

- `.\run.cmd` untuk server lokal. Port 8015 dipakai saat port standar masih terpakai. Versi terbaru diuji kembali di port 8000.
- `npm.cmd test --prefix web`, `npm.cmd run build --prefix web` lalu `.\.venv-win\Scripts\python.exe -m scripts.export`.
- Dengan JDK 8 di PATH, `PYTHONUTF8=1`, basis uji terpisah, dan `ZAKAT_SKIP_M0=1`, jalankan tiap modul sebagai `.\.venv-win\Scripts\python.exe -u -m <modul>`. Modul yang dijalankan meliputi `evaluation.test_guided`, `evaluation.test_system`, `evaluation.test_overlap`, `evaluation.test_extended`, `evaluation.test_master_and_acceptance`, `evaluation.test_explanations`, `evaluation.test_consultation`, `evaluation.test_trace_consultation`, `scripts.coverage`, `evaluation.test_web`, `evaluation.browser_e2e`. Seleksi ulang sistem memakai `ZAKAT_TEST_MATCH=fit-,mon-,issuer-coverage,policy-comparison,duplicates`.
- `.\.venv-win\Scripts\python.exe -u tests/reasoning/test_uat_reasoning.py` dengan `UAT_PHASE=explanations`. `.\.venv-win\Scripts\python.exe -u tests/e2e/test_uat_browser.py` dengan fase `explanations` dan `explanations_final`.

Bagian selanjutnya memuat hasil historis rilis sebelumnya.

---

## Hasil suite terpadu pasca-revisi · 15 Desember 2026

**PASS (exit `0`).** Satu perintah `cmd /c test.cmd` menjalankan seluruh verifikasi secara berurutan pasca-suntingan akhir pada Windows 11, Python 3.12, JDK `1.8.0_514`, OWL API 4.2.8, Pellet 2.2.0, Node/npm, dan Chromium Playwright:

- **Ontologi & Pellet (`evaluation.m0`, `scripts.probes_native`, `evaluation.test_ablation`):** `ontology/zakat-integrated.owl` (`SHA-256 1673407f4028d83e089bbf471d06545a0ace4e749a2f19e1431ef8bf3f306667`, **22.139** aksioma inti DL, `0` pelanggaran, `0` impor, `consistent=true`, **45** aturan SWRL, `unsatisfiable=[]`), **52/52** probe SWRL & kontrol negatif + `compare(main, test, 68)` exact pada `ontology/zakat-integrated-test.owl` (`0275977d10ae09d281c0ba2e818d34f406cc5140adb93e63592ce3600107fcab`), dan **6/6 ablasi SWRL PASS**.
- **Suite Inti, Kebijakan, Master Case & Web (`test_system`..`scripts.coverage`):** Seluruh suite backend, SK 15/2026 & SK 13/2025, Studi Kasus Utama + 10 counterfactual, 37 extended AT, 10 regresi konsultasi, `AT45`/`AT48`/`AT55`, `npm ci && tsc && build`, `scripts.export`, `evaluation.test_web`, dan **`Coverage 45 71 []`** (**45/45** SWRL, **71/71** baseline AT, `0` policy yatim).
- **Browser & UAT Otonom (`evaluation.browser_e2e`, `tests/reasoning/test_uat_reasoning.py`, `tests/e2e/test_uat_browser.py`):** `evaluation.browser_e2e` **PASS** (`1366px` & `390px` desktop/mobile, T3/T4, Master Case, SK 15/2026, Peternakan dengan konteks editable, Matriks Kompetensi); `test_uat_reasoning.py` **`22/22 PASS, 0 FAIL`** (termasuk `UAT-21` OWL murni, catatan Bahasa Indonesia, `personal_debt`, *'urf* perhiasan, biaya `FSH`, Fitrah `IDR`); `test_uat_browser.py` **`15/15 PASS, 0 FAIL`** (termasuk `REV-BENCHMARK` & `REV-TRIAGE` situasi awam).
- **FAIL:** Ketidakcocokan manifest arsip induk historis (`138/315` di [BASELINE_UAT.md](../reports/BASELINE_UAT.md)) belum dibuat ulang untuk paket revisi terbaru.
- **NOT_RUN / Batas rilis:** Penilaian pakar fikih/BAZNAS langsung, eksekusi GUI Protégé Desktop 5.2.0 manual pada OWL revisi (`1673407f...`), eksekusi Linux pada revisi terbaru, serta deployment publik origin FastAPI + JDK 8 dan uji beban (mode statis `web/dist/` hanya menampilkan UI, katalog, contoh uji, dan ontologi unduhan).

---

## Hasil lokal terbaru · 14 Desember 2026 (catatan sebelumnya)

**PASS**. Windows native, M0, 45 aturan pada probe SWRL, 71 dari 71 ID penerimaan pada [coverage.json](coverage.json), 21 pemeriksaan penalaran, 10 regresi konsultasi, 14 kelompok browser dan [pemeriksaan ulang desktop serta ponsel](browser-replay/report.json). Hasil dari rangkaian yang beririsan tidak dijumlahkan. Dua modul regresi baru dieksekusi terpisah dan dimasukkan dalam perintah tes. [Log utama](../reports/revamp/native.log) dan [rekap beserta request dan respons](../reports/FINAL_UAT.md).

**FAIL**. Manifest arsip induk tidak sesuai untuk 138 berkas, termasuk Worker.java dan OWL. Hash OWL di arsip dan di layanan aktif sama. [Rincian](../reports/BASELINE_UAT.md).

**NOT_RUN**. Verifikasi pakar independen, uji pengguna eksternal, Linux dan deployment pada revisi ini. **UNSUPPORTED atau REVIEW** tetap dipertahankan untuk tarif lokal dan cabang domain tanpa dukungan. [Jejak per tugas dan AT45, AT48, AT55](../reports/INFERENCE_TASK_VALIDATION.md).

Berkas implementasi utama meliputi web/app.tsx, web/style.css, zakat/contracts.py, zakat/forms.py, zakat/methods.py dan zakat/reasoner.py. Pengujian meliputi evaluasi konsultasi, verifikasi jejak, fixture harga sesuai tanggal, UAT Playwright dan Pellet, skrip cakupan serta entry point tes. Tidak ada perubahan pada Worker.java atau ontology/zakat-integrated.owl.

---

## Catatan historis sebelum revisi konsultasi

## Verifikasi UAT Otonom & Perbaikan Akhir (`DEF-01`..`DEF-09`) — 14 Desember 2026

Seluruh perbaikan pasca-baseline (`tests/fixtures/uat_cases.json`, `tests/reasoning/test_uat_reasoning.py`, `tests/e2e/test_uat_browser.py`, `reports/FINAL_UAT.md`) telah diverifikasi ulang bersama suite rilis utama:

| Lapisan | Perintah | Hasil Baseline → Akhir | Status |
|---|---|---|---|
| **UAT Penalaran & Pellet** | `$env:UAT_PHASE='final'; .venv-win\Scripts\python.exe -u tests/reasoning/test_uat_reasoning.py` | `15/21 PASS, 6 FAIL` → **`21/21 PASS, 0 FAIL`** | **PASS** |
| **UAT Browser Playwright** | `$env:UAT_PHASE='final'; .venv-win\Scripts\python.exe -u tests/e2e/test_uat_browser.py` | `2/12 PASS, 10 FAIL` → **`13/13 PASS, 0 FAIL`** | **PASS** |
| **Regresi Browser Rilis** | `.venv-win\Scripts\python.exe -m evaluation.browser_e2e` | `1366px` & `390px` desktop/mobile T3/T4, `INC` SK 15/2026, `LIV`, Master Case + counterfactual bonus, Matriks kompetensi | **PASS** |
| **Suite Rilis Lengkap** | `cmd /c test.cmd` + `.venv-win\Scripts\python.exe -m evaluation.test_web` | Exit `0` (M0 22.135 aksioma DL, 45 SWRL / 549 triple, 6 ablasi, `Coverage 45 71 []`, build & paritas `web/dist/`) | **PASS** |

Rincian lengkap cacat, tangkapan layar, dan ketertelusuran kompetensi terdokumentasi pada [reports/FINAL_UAT.md](../reports/FINAL_UAT.md), [reports/REASONING_COVERAGE.md](../reports/REASONING_COVERAGE.md), [reports/DOMAIN_VALIDATION.md](../reports/DOMAIN_VALIDATION.md), dan [reports/DEFECT_REGISTER.md](../reports/DEFECT_REGISTER.md).

## Verifikasi lengkap KBR v2.0.0 — 14 Desember 2026

**PASS** — Seluruh rangkaian verifikasi (`.\test.cmd` + `python -m evaluation.browser_e2e`) dieksekusi pada Windows 11, Python 3.12, JDK `1.8.0_514`, OWL API 4.2.8, Pellet 2.2.0, Node/npm, dan Chromium Playwright sesudah suntingan akhir:

| Lapisan pengujian | Perintah / Modul | Bukti aktual terukur | Status |
|---|---|---|---|
| Audit OWL & Profil DL | `evaluation.m0` (`evaluation/profile.json`) | `zakat-integrated.owl` (`SHA-256 72919430522651c68b4f2c5a3aa3b727eeccd3c8d0941084caaf04c0e47965f7`), **22.135** aksioma inti DL (`0` pelanggaran, `0` impor), **45** aturan SWRL, Pellet konsisten, `0` kelas unsatisfiable, `CashAsset ⊑ MoneyAsset` | **PASS** |
| Probe & Ablasi SWRL | `scripts.probes_native`, `evaluation.test_ablation` | `PASS 45 rules 549 fixture triples` (52 probe SWRL + kontrol negatif); `PASS ALL ABLATIONS (6 rules)` memastikan hilangnya inferensi saat aturan dimatikan terisolasi | **PASS** |
| Mesin & Kebijakan | `evaluation.test_system`, `test_overlap`, `test_policy`, `test_extended`, `test_guided`, `test_api` | Regresi inti, transport worker, isolasi sesi/duplikat/overlap, validasi field turunan, 12 alur formulir terpandu, API T1–T4 + SPARQL operator history, plus `AT12/AT13/AT23/AT35/AT46/AT49/AT66` | **PASS** |
| Studi Kasus Utama & Matriks AT | `evaluation.test_master_and_acceptance`, `scripts.coverage` | Regresi SK BAZNAS 15/2026 (`2026-12-14` Rp10 jt → Rp250.000; +bonus Rp30 jt → Rp1.000.000; historis SK 13/2025), Studi Kasus Utama 8 entri + **10 counterfactual wajib**, **37** acceptance extended tambahan, dan cakupan penuh **`Coverage 45 71 []`** (45/45 SWRL, 71/71 baseline AT, 0 policy yatim) | **PASS** |
| Build & Paritas Web/API | `npm ci && npm test && npm run build`, `scripts.export`, `evaluation.test_web` | Kompilasi TypeScript (`tsc`), bundling `esbuild` (`web/dist/`), paritas exact katalog `v2.0.0`, 6 rekaman API, hash OWL, 43 parameter, 33 baris ternak, header CORS | **PASS** |
| End-to-End Browser & Tangkapan Layar | `evaluation.browser_e2e` (`evaluation/browser-replay/`) | Viewport **1366px** & **390px** tanpa horizontal overflow: beranda 2 jalur, Pertanian `65,3 kg gabah` + `SW_R035` + T4 `652` kg (`Selisih -65,3 kg`), Peternakan (`1 ekor` & override Muslim dewasa menjadi `UNDETERMINED`), Penghasilan SK 15/2026 (`Rp250.000` & mismatch periode), **Studi Kasus Utama 8 entri → Rp250.000 parsial → counterfactual bonus `Selisih Rp750.000` (`Rp1.000.000`)**, dan tab **Matriks kompetensi** (`CQ-MET-01`) | **PASS** |

**NOT_RUN / Batas rilis:** Validasi pakar/ulama/BAZNAS eksternal, GUI Protégé Desktop 5.2.0 interaktif untuk versi 45 SWRL, deployment backend FastAPI+JVM di hosting cloud publik, serta uji beban/keamanan publik belum dilaksanakan pada sesi ini.

## Regresi terdahulu (baseline sebelumnya)

**PASS** — build, paritas web/API, tiga regresi penghasilan (`inc-2026-month`, `inc-jan-unavailable`, `inc-digital`) dan browser. Contoh sintetis Gaji mendapat rincian bahwa periode November 2026 belum selesai pada 27 November dan daftar belum lengkap. Hasil menyebut "Gaji · Entri 1", menampilkan tautan ke jejak klasifikasi, dan membuka kembali data semula untuk diedit. Setelah tanggal diubah ke 1 Desember dan semua penerimaan dinyatakan lengkap, hasil menjadi Rp250.000. Bukti input dan hasil ada di `browser-replay/penghasilan-periode.json`. Perubahan backend terbatas pada pesan guard periode.

## Regresi penyederhanaan formulir

**PASS** — `npm.cmd run build --prefix web`, `python -m evaluation.test_web`, dan `python -m evaluation.browser_e2e` pada Windows lokal dengan Pellet. T3 pertanian dan skenario T4 lulus ulang pada desktop dan viewport ponsel. Pada peternakan, rinciannya tertutup saat dimuat. Contoh 40 kambing menghasilkan 1 ekor. Setelah agama, usia, dan asal harta dikosongkan, audit mentah mencatat ketiganya sebagai UNKNOWN dan penilaian tetap UNDETERMINED tanpa nominal. Hash dua OWL serta berkas aturan metode dan normalisasi formulir cocok dengan paket masuk. Bukti: [laporan browser](browser-replay/report.json), [input dan hasil peternakan](browser-replay/peternakan-rincian.json).

## Pembaruan Windows native — 14 Desember 2026

**PASS:** `.\test.cmd` selesai exit 0, termasuk profil/Pellet, 47 probe, 61 regresi utama, overlap, formulir/API, kebijakan, tujuh acceptance tambahan, build dan paritas. **FAIL tersisa:** tidak ada pada suite yang dijalankan. **NOT_RUN:** AT48/AT45/AT55 kriteria lengkap baru, GUI Protégé, perangkat fisik, deployment dan validasi ahli. Ringkasan: `windows-native/suite-summary.json`.

Startup `run.cmd`, smoke HTTP 65,3 kg/P10 Pellet, dan browser T3/T4 desktop serta viewport ponsel sudah lulus pada Windows 11, Python 3.12.3, JDK 8u514. Dukungan native menggantikan hambatan lingkungan dalam catatan sebelumnya. Ontology tetap identik. Hasil suite, perintah dan bukti terbaru: [laporan Windows native](windows-native/REPORT.md). AT48/AT45/AT55 belum diberi status PASS baru; deployment dan validasi ahli tetap di luar pengujian sesi ini.

## Sesi pemulihan 14 Desember 2026 — Windows

**PASS:** checksum paket masuk 315/315; sintaks Bash; satu regresi guard platform yang menjalankan kedua entry point. **FAIL:** startup `bash run` dan `bash test` pada lingkungan saat ini (sebelum tes aplikasi); Bash WSL bawaan juga tidak tersedia. **NOT_RUN:** smoke HTTP T3, runtime Pellet, suite aplikasi, AT48, AT45 dan AT55 pada sesi ini. Tidak ada versi engine yang dieksekusi; target tetap Pellet Plugin 2.2.0 / OWL API 4.2.8 / JDK 8. Bukti dan langkah pemulihan ada di [laporan sesi](recovery-2026-12-14/REPORT.md). Seluruh hasil 13 Desember berikut merupakan bukti historis, bukan hasil ulang sesi ini.

**13 Desember 2026 · Linux x64 · profil akademik Indonesia.** Kesimpulan teknis berlaku untuk berkas dan konfigurasi yang dicantumkan di bawah. Penerapan kepada pengguna nyata masih memerlukan telaah sumber dan validasi ahli.

## PASS

| Kelompok | Bukti aktual | Berkas relatif terhadap evaluation |
|---|---|---|
| Integritas ZIP | 18 entri checksum cocok. Kedua OWL dibangun ulang dari masukan praperbaikan dan identik byte demi byte dengan berkas terlampir | supplied/SHA256SUMS, retested.log |
| Inti OWL 2 DL | 21.943 aksioma setelah SWRL dipisahkan di memori, 0 pelanggaran profil, 0 impor | profile.json |
| Pellet atas OWL + SWRL | Konsisten, 0 kelas bernama unsatisfiable. CashAsset merupakan subclass MoneyAsset. Tidak ditemukan inconsistency datatype | profile.json |
| RDF/XML dan referensi | 25.719 triple, 165 kelas, 155 properti objek, 233 properti data, 1.305 individu, 141 rekaman logis, 98 sumber, 433 passage dan 4 task | supplied/evaluation/audit.json |
| SWRL | 40 aturan termuat. 40 kasus positif menghasilkan kepala yang diharapkan. Variabel kepala dan built-in terikat. greaterThan, greaterThanOrEqual dan lessThan dijalankan | swrl.json, retested.log |
| Kontrol | Tiga asesmen pertanian serentak dan empat kontrol negatif tambahan lulus. Tidak ada tarif fisik pada input | acceptance/three-harvests.json, retested.log |
| Regresi | 61 kasus utama lulus. Dua tes tambahan menahan penggabungan metode moneter dan duplikasi hak ekonomi | pellet-suite.json, overlap-report.json |
| Formulir | 12 contoh menghasilkan keputusan dan nominal yang tersedia pada 11 modul, termasuk jalur surat berharga | guided.json |
| API | T1–T4, fakta belum lengkap, konflik, riwayat, isolasi sesi, penolakan field turunan, telaah operator, proposal dan SPARQL | acceptance/status.json |
| Skenario tambahan | Tiga panen, umur pemilik tak diketahui, perubahan tujuan, perubahan pemilikan dan tautan penghasilan ke simpanan | acceptance/guards.json |
| Regresi tambahan | AT12, AT13, AT23, AT35, AT46, AT49, AT66. AT49 menyuntikkan kegagalan worker untuk memeriksa respons 503 | extended/report.json |
| Build dan paritas | Pemeriksaan TypeScript, build esbuild, aset HTTP, katalog yang diekspor, enam rekaman API, hash OWL dan tautan sumber 41 parameter serta 33 baris ternak | parity.json, coverage.json |
| Browser | React terhubung ke FastAPI. Pemeriksaan desktop dan tampilan 390 × 844 di iframe Chromium, pengubahan fakta, hasil, sumber, jejak, riwayat dan katalog. Mode situs diuji terpisah | screenshots/ |
| Instalasi | Lingkungan Python baru, pip check, unduh dua dependensi Java dengan verifikasi hash, kompilasi dan eksekusi worker nyata | versions.txt, run.log |

Kelompok di tabel saling beririsan. Tidak ada penjumlahan lintas kelompok. Pada regresi aplikasi utama, 29 ID SWRL memiliki saksi tercatat. Sebelas lainnya tidak teramati pada rangkaian itu. Uji langsung 40 kepala dilakukan terpisah dengan seluruh aturan tetap dimuat. Hasil ini tidak menetapkan bahwa satu aturan tertentu menjadi satu-satunya penyebab suatu kesimpulan.

## Bukti empat tugas

Gunakan JSON dalam acceptance. Setiap berkas contoh menyertakan permintaan input dan respons result. Kueri, assertion, dan jawaban aktual terdapat di audit.pellet. Periksa langkah, parameter dan locator di reasoning_steps, parameters, audit.references dan passages.

| Tugas | Fakta uji dan penalaran yang diamati | Hasil |
|---|---|---|
| T1.json | Padi 653 kg, kepemilikan penuh. Entailment OwnershipRecord, AgriculturalOutput dan proposedCategory melalui dukungan SW_R033 | agriculture. Tanpa penilaian nominal |
| T2.json | Kriteria kepemilikan, agama, asal dan batas 653 kg. SW_R004 mendukung perbandingan pada batas, kemudian SW_R009_SET_3 | ESTABLISHED. Haul NOT_APPLICABLE. Kalkulasi tidak diminta |
| T3.json | SW_R035 mendukung applicableRate untuk P10. BP-AGRICULTURE dan BP-DECIMAL. S02 dan S23 dengan locator AGR03 dan bukti parameter | 653 × 0,1 = 65,3 kg gabah |
| T4.json | Panen berubah dari 653 menjadi 652 kg, emas murni tetap 85 g. BP-SCENARIO dan dua konteks terpisah | Gabah 65,3 menjadi 0 kg, delta −65,3 kg. Emas tetap 2,125 g. Tidak dijumlahkan |

## Kontrol tarif

| Input 653 kg | Ekspektasi | Jawaban Pellet | Keluaran |
|---|---|---|---|
| Tadah hujan | P10 saja | P10 | 65,3 kg |
| Irigasi berbiaya | P11 saja | P11 | 32,65 kg |
| Pengairan tidak diketahui | Himpunan kosong | Himpunan kosong | REVIEW_REQUIRED, tanpa nominal |

Kontrol tambahan menolak kedua tarif saat validitas data salah, kebijakan berbeda atau pengairan campuran. Uji pada acceptance/incomplete.json menahan hasil ketika jumlah panen belum diketahui. Pada acceptance/conflict.json dua nilai untuk identitas panen yang sama memicu CONFLICT dan tidak menghasilkan nominal.

## FAIL

Tidak ada kegagalan yang tersisa pada pengujian yang tercantum lulus. Dua masalah yang ditemukan saat pengembangan telah diperbaiki. Kueri numerik dan kriteria dilaksanakan bertahap untuk menjaga bukti perbandingan negatif Pellet. Audit parameter kini juga memeriksa baris LivestockBand yang dirujuk policyUsesParameter.

## NOT_RUN dan batas bukti

- Dari 71 ID penerimaan lama, 41 memiliki pemetaan ke uji yang dijalankan dan 30 belum dipetakan sebagai lulus. Rincian per ID terdapat di coverage.json. Sebagian memiliki uji serupa dengan kriteria berbeda. Pemetaan ini tidak membuktikan seluruh spesifikasi lama.
- Protégé Desktop 5.2.0 dengan Java 8u40 dan plugin Pellet 2.2.0 memiliki tangkapan layar dan log bawaan paket di supplied/evaluation/proof. GUI tersebut tidak dijalankan ulang pada siklus ini. Validasi ulang di sini memakai pustaka plugin melalui OWL API dan JDK 8u514.
- Docker, Windows asli, perangkat ponsel fisik, skrip Playwright opsional, koneksi lintas origin dari domain privat ke server pengguna, ketahanan beban, uji penetrasi, dan validasi ahli belum dijalankan.
- Cabang tanpa dasar aktif ditahan. Contohnya tarif fitrah uang tanpa bukti tarif lokal, pengairan campuran, tabel sapi di batas ambigu, emas dengan tujuan pemakaian yang memerlukan telaah dan penghasilan lintas tanggal pemberlakuan kebijakan. Harga dan waktu setempat bergantung pada bukti yang disediakan.
- Definisi 11 properti tanpa domain atau range eksplisit dijelaskan di DECISIONS.md. Status OWL 2 DL hanya untuk inti. Tidak ada klaim bahwa dokumen dengan ekstensi SWRL secara keseluruhan berada di profil DL.
