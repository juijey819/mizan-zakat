# Status tugas Mizan v2.1.0 (Integrasi KBR v2.1.0)

- [x] **Sisa Audit Fase 1 (27 Des 2026):** Hilangkan kontradiksi `(100,00%)` di batas nisab (`Rp127.499.999`), bedakan status `entity_zakat_settled` `TRUE` / `PLANNED` (`→ FALSE`) / `FALSE` / `UNKNOWN` + luruskan pesan `ISSUER_COVERED_FIXTURE`, tombol **"Tinjau entri fitrah #1 / #2"** untuk `FITRAH_SCOPE_OVERLAP`, serta deduplikasi pesan & tombol tunggal gaji kosong (`INCOME_AMOUNT_REQUIRED`).

## Audit MZ-01..MZ-12 & Bug Baru UI/UX · 27 Desember 2026

- [x] **Prioritas kritis & tinggi (`MZ-01`..`MZ-04`, `MZ-08`):** Nisab efektif per kelompok dibedakan dari harga pasar umum (`Basis` + `ObligationSummary`), satuan asli `.totals-box` didahulukan sebelum taksiran `≈ Rp` (duplikasi IDR murni dihilangkan, proyeksi 7 hari dilipat), tumpang tindih PT+Saham dikonsolidasikan tanpa frasa `"sudah/akan"`, efek bukti emiten (`ISSUER_COVERAGE_REVIEW`) diperjelas, dan menu keyboard mobile `390px` (`aria-expanded`, `Escape`, fokus) + target tab `44×44px` diperbaiki.
- [x] **Prioritas sedang, rendah & bug baru (`MZ-05`..`MZ-07`, `MZ-09`..`MZ-12`, `NEW-1`..`NEW-5`, `NEW-7`):** CTA hero `"Mulai dari kondisi saya"`, kesiapan/asumsi sidebar, validasi inline `custody_amount > amount`, tautan `#evidence-<id>` + ringkasan `Penalaran`, penanda contoh sintetis persisten, judul pembeda `#riwayat`, status progres ramah awam, placeholder kg Fitrah, `padding-right` `<select>`, judul modal satu baris, paginasi `/v1/runs` + `DELETE` tanpa race, `period_mode` `MONTH`/`YEAR` pada `INC`, pemisahan aturan CSS `::-ms-expand` / `::picker-icon` + wrapper `.select` `Karat lainnya`.
- [x] **Verifikasi terarah:** `npm test && npm run build`, `scripts.export`, [evaluation/test_mz_audit.py](evaluation/test_mz_audit.py), `evaluation.test_web`, `evaluation.test_qa_round`, `tests/test_proxy.mjs`, dan `evaluation.test_final_round` lulus penuh (OWL & `zakat/rules.py` tidak berubah).
- [x] **Konversi resmi Beras (`P41` / `AGR-RICE-01`):** Diverifikasi dari [PMA_52_2014.pdf](baseline/evidence/PMA_52_2014.pdf) *(Pasal 14(1) & 26(1))*, BAZNAS `S61`, dan BPS SKGB 2018. `RICE` memakai bawaan `PMA_52_2014_524` (`524 kg = 653 kg gabah`), opsi `BPS_SKGB_6402` (`64,02%`), dan `MANUAL_REVIEW` di *Rincian lanjutan* (`test_qa_round`, `test_education`, `test_web`, dan guard `COFFEE` `AT33` lulus).
- [ ] **Menunggu kebijakan transisi (`NEW-5` 2026 & `COFFEE`/`OTHER`):** Periode tahunan penuh 2026 (`INC`) tetap jujur menampilkan `CROSS_VERSION_PERIOD_APPLICABILITY_UNRESOLVED` karena SK 13/2025 berakhir `20 Feb 2026` dan SK 15/2026 berlaku mulai `21 Feb 2026`; komoditas `COFFEE`/`OTHER` tetap memerlukan dokumen konversi `P41`.

## QA Bugfix Round · B1–B7 & U1–U5 · 27 Desember 2026

- [x] **Perhitungan, Konten & Boundary (`B1`–`B7`):** Desimal eksak `BigInt` di ringkasan total (`Rp24.999.999.999.999,975`), fallback `livePrices` instan pada `Result` & `MarketReference`, label/unit/banner Beras (`KG_FOOD`, `"Panen beras"`, `"500 kg beras"`, batas `P41` jujur), pembersihan pesan internal `TRACE_INCOMPLETE`, perbaikan label `FSH` / placeholder `fraction` / opsi `CORP`, filter huruf non-IDR + `aria-invalid` + catatan bruto/tahunan `INC`, serta catatan dinamis perbedaan nisab Penghasilan vs Maal.
- [x] **Mobile, Select, A11y & Latensi Pellet (`U1`–`U5`):** Perbaikan wrap `Emas` mobile `375×812`, CSS `select` lintas browser (`-webkit-`, `-moz-`, `::-ms-expand`, `::picker-icon`, `nowrap`), `.tabs` wrap tanpa scrollbar horizontal di `#referensi` & `#panduan`, label aksesibel mode JSON, serta penggabungan fase `reportedCriterion` + `T2_decision` di [zakat/rules.py](zakat/rules.py) (menghemat 1 sesi JVM per lingkup).
- [x] **Verifikasi penuh & suite regresi ([evaluation/test_qa_round.py](evaluation/test_qa_round.py)):** `test_qa_round`, `m0`, `55` SWRL / `651` probe triples, `6/6` ablasi, `14` suite backend, `test_final_round`, `npm test && npm run build`, `test_web`, `Coverage 55 71 []`, `browser_e2e`, `35/35` `browser_reasoning`, `22/22` `test_uat_reasoning`, `20/20` `test_uat_browser`, dan `tests/test_proxy.mjs` lulus penuh.

## Final Round · Audit Produk, Desain Editorial & Perbaikan Logika · 27 Desember 2026

- [x] **Checkpoint Git & Audit Baseline Nyata:** Tag & cabang `checkpoint/pre-final-round-20261226` dibuat di `6dc509f34754acdc5a57868d298d75ad6fdcadb5` dan dipush; dogfooding 16 tangkapan layar pada situs produksi dilakukan sebelum suntingan (`DEF-21`..`DEF-27`).
- [x] **Perbaikan Logika `CUSTODY`, Bahasa Hasil & Default `CORP` (`zakat/methods.py`, `zakat/explanations.py`, `zakat/forms.py`, `web/app.tsx`):** Basis pribadi `CUSTODY`/`BORROWED` diset `0` (saran `shortfall` dihapus), narasi pembayaran berlebih pada kasus baru disederhanakan, `CORP` memakai default tahun buku Masehi `GREGORIAN` (`2,575%`) tanpa bias teks `%` di dropdown, dan false-positive *dhammul-amwal* pada titipan diperbaiki.
- [x] **Redesain Editorial, Viewport CTA & Performa (`web/app.tsx`, `web/style.css`, `web/client.ts`, `web/index.html`, `web/build.mjs`, `PRODUCT.md`):** `/knowledge.json` dimuat statis lebih dulu, hero WebP (`126 KB`), **Ruang operator** dipindah ke footer, Hero/Triage/Mode akademik ditenangkan, `.summary` memakai inner scroll agar CTA selalu dalam viewport `1366×860`, partial total `Rp250.000` muncul saat ada blokir overlap terpisah, `#riwayat` menampilkan status muat, serta 0 peringatan `impeccable detect` + dukungan `prefers-reduced-motion` & `overscroll-behavior`.
- [x] **Suite Regresi & Deployment Akhir (`evaluation/test_final_round.py`, `tests/e2e/test_uat_browser.py`):** Penambahan uji TDD terpadu di `scripts/test_native.py` (`test.ps1` + `tests/test_proxy.mjs`).

## Revisi Terpadu UX Awam, Peternakan BAZNAS & Zakat Perusahaan (`S58`) · 26 Desember 2026

- [x] **Penghapusan form subjek berulang & perbaikan label (`zakat/forms.py`, `web/app.tsx`):** Form *Kondisi khusus, anak atau perwalian* dihapus dari antarmuka publik (default aman `TRUE`/`ADULT`), label `"Awal kepemilikan terakhir"` diubah menjadi `"Mulai dimiliki sejak tanggal"` / `"Saldo stabil di atas nisab sejak tanggal"`, placeholder `MET`/`AGR`/`LIV` & whitespace grid kemurnian diperbaiki, serta dinding teks 8 komoditas diganti `CardPrice` kontekstual per kartu.
- [x] **Aktivasi bawaan Peternakan Indonesia BAZNAS & Hadis 30/40 (`zakat/forms.py`, `zakat/reasoner.py`, `web/app.tsx`):** Standar BAZNAS (`policy_table_version="BAZNAS-FIQH-2026"`) aktif langsung per lingkup di formulir `LIV` sehingga Sapi (`30–129`), Kerbau (`30–89`), dan Domba (`40–400`) terhitung otomatis tanpa merusak portofolio campuran atau cabang niaga `STALL_FED + RESALE`.
- [x] **Zakat Perusahaan BAZNAS `S58` & desain ulang `#hasil` (`zakat/contracts.py`, `zakat/methods.py`, `zakat/trace.py`, `web/app.tsx`, `web/style.css`):** Mendukung kadar Masehi `2,575%` vs Hijriah `2,5%`, pajak terutang, investasi jangka pendek, pemisahan bunga non-halal, pengecualian lunak aset tetap/piutang diragukan, pemisahan ringkasan **Badan Usaha** vs **Pribadi**, tabel `.corporate-reconciliation` bebas potong angka di `390px`, dan pelacakan `assessment_id` agar `REVIEW_REQUIRED` punya tombol perbaikan langsung di kartu.
- [x] **Verifikasi penuh pasca-penggabungan:** `evaluation.m0`, 14 suite backend `evaluation.*` + `22/22` `tests/reasoning/test_uat_reasoning.py`, `npm test && npm run build`, `scripts.export`, `evaluation.test_web`, `evaluation.browser_e2e`, `35/35` `evaluation.browser_reasoning`, dan `19/19` `tests/e2e/test_uat_browser.py` (`REV-CORP-S58`, `REV-V21-FEATURES`, `REV-V21-MONEY`).

## Pemeriksaan lokal · 26 Desember 2026

- [x] Periksa penjelasan di browser pada 39 kasus yang mencakup 12 modul dan 16 kategori. [Rekaman penilaian](reports/v21-review/README.md).
- [x] Perbaiki rincian pengurangan utang dan penerapan porsi kepemilikan di hasil Perusahaan. Uji browser memeriksa kedua persamaan dan nominal akhir. [Tangkapan layar](reports/v21-review/after/perusahaan-rincian.jpg).
- [ ] Buat manifest baru saat mengemas distribusi v2.1.0. Manifest historis berbeda pada 147 dari 315 entri terhadap folder aktif.

## Integrasi Ontologi v2.1.0, Harga Admin, Fitrah Daerah, Perusahaan & Ternak Indonesia · 25 Desember 2026

- [x] **Kunci Ontologi & Sinkronisasi Worker ([ontology/zakat-integrated.owl](ontology/zakat-integrated.owl), [engine/Worker.java](engine/Worker.java), [zakat/kb.py](zakat/kb.py), [evaluation/m0.py](evaluation/m0.py)):** Sinkronisasi penuh ke OWL `v2.1.0` (`SHA-256` utama `7d03be85...`, `55` aturan SWRL, `47` parameter `P01..P47`, `51` band ternak `LB01..LB51`, `39` `JurisdictionRegion`, `4` tarif Fitrah regional, `144` `LogicalKnowledgeRule`) + kompilasi `Worker.java` & pembaruan `scripts/probes_native.py` (`73/73` probe SWRL + kasus uji OWL pada Pellet 2.2.0).
- [x] **Harga Komoditas Resmi Admin & Tarif Fitrah Regional ([zakat/price_store.py](zakat/price_store.py), [zakat/api.py](zakat/api.py), [zakat/methods.py](zakat/methods.py), [zakat/reasoner.py](zakat/reasoner.py)):** Tabel SQLite *append-only* (`market_prices`, `regional_fitrah_tariffs`), API `GET /v1/prices/current`, `POST /v1/operator/prices`, `POST /v1/operator/fitrah-tariffs`, proyeksi `AdminPriceObservation` terisolasi (`SW_PRICE_ADMIN_VALID`/`EXPIRED`), dan pemilihan tarif Fitrah regional/fallback di Pellet (`SW_FITRAH_REGIONAL_MATCH` / `SW_FITRAH_NATIONAL_FALLBACK`).
- [x] **Zakat Perusahaan (`CORP`) & Anti-Double Zakat ([zakat/forms.py](zakat/forms.py), [zakat/classification.py](zakat/classification.py), [zakat/reasoner.py](zakat/reasoner.py)):** Dukungan PT/CV/Koperasi/Syirkah untuk cabang `CORP_NET_ASSETS` dan `CORP_NET_PROFIT`, kepemilikan campuran (`0 < fraction < 1` via `SW_CORP_MIXED_OWNERSHIP_SUBJECT` + 100% via `SW_SUBJECT_ENTITY`), serta pencegahan zakat ganda tingkat entitas vs pemegang saham (`SW_CORP_ANTI_DOUBLE_ZAKAT`, relasi `rel-corp-share-anti-double`).
- [x] **Peternakan Indonesia Opt-in & Antarmuka v2.1.0 ([zakat/education.py](zakat/education.py), [web/app.tsx](web/app.tsx), [evaluation/test_v21_features.py](evaluation/test_v21_features.py), [tests/e2e/test_uat_browser.py](tests/e2e/test_uat_browser.py)):** Aktivasi `LIV_BAZNAS_FIQH_ACTIVE` (`LB34..LB51` Sapi 30–129, Kerbau 30–89, Domba 40–400 via `SW_LIV_INDONESIA_BAND_MATCH`) sambil menjaga profil utama `REVIEW_REQUIRED`, tautan taksiran `STALL_FED + RESALE`, **13** panduan kategori di `#panduan`, panel harga/fitrah Admin di `#operator`, seeding 8 harga komoditas aktual Desember 2026 + proyeksi 7 hari (`scripts/seed_prices.py`, `project_prices_7d`), serta ringkasan **Total kewajiban zakat dalam uang (Rupiah)** di `#hasil`.
- [ ] **Kesenjangan & Status Belum Dijalankan (`NOT_RUN`):**
  - Verifikasi GUI interaktif manual **Protégé Desktop 5.2.0** pada OWL `v2.1.0` (`7d03be85...`).
  - Validasi langsung otoritas/ahli fikih/amil BAZNAS atau MUI atas cabang khilafiyah serta tarif regional & ketentuan zakat korporasi.
  - Uji beban produksi & deployment backend FastAPI + JDK 8 terpisah di server publik (bundel statis `web/dist/` saja tidak menjalankan Pellet di Sites).

---

## Pusat Pengetahuan Zakat, Bantuan Kontekstual & Perbaikan Logam Mulia · 15 Desember 2026 (v2.0.0)

- [x] **Modul edukasi dinamis berbasis registri KB ([zakat/education.py](zakat/education.py), [zakat/service.py](zakat/service.py)):** Menghasilkan **16** konsep dasar fikih/regulasi, **12** panduan kategori berstruktur **15 poin**, **9** skenario perbandingan hipotetis, **6** FAQ beranda, **14** bantuan kolom formulir, dan **7** bantuan kriteria hasil secara langsung dari `PARAMETERS`, `LIVESTOCK`, `METHODS`, `SOURCES`, dan `PASSAGES` (memisahkan ketetapan syar'i tetap, parameter periode otoritas, parameter wilayah/harga pasar, dan opini alternatif).
- [x] **Antarmuka Pusat Pengetahuan & Bantuan Kontekstual ([web/app.tsx](web/app.tsx), [web/style.css](web/style.css)):** Menambahkan bagian **Pahami Zakat Sebelum Menunaikannya** di beranda, halaman **Panduan Zakat** (`#panduan` & deep link `#panduan/<topik>`) dengan pencarian real-time, tabel perbandingan dinamis, akordion responsif, serta bantuan kontekstual di samping kolom formulir (`<details className="field-guide">`) dan langsung pada kriteria yang belum terpenuhi di hasil penilaian (`#hasil`).
- [x] **Perbaikan bug logam mulia & paritas uji (`DEF-14`, `DEF-15`):** Memperbaiki nisab palsu `Rp85` pada `otherMetal` tanpa harga emas di [zakat/methods.py](zakat/methods.py), memperbaiki parsing ribuan `"160.000"` dan tampilan ringkasan `#1 · Rp160.000.000` untuk `OTHER_PRECIOUS_METAL` di [zakat/forms.py](zakat/forms.py) & [web/app.tsx](web/app.tsx), serta menambah follow-up kadar kemurnian (`fq-...-purity`).
- [x] **Suite uji edukasi & E2E terintegrasi ([evaluation/test_education.py](evaluation/test_education.py), [tests/e2e/test_uat_browser.py](tests/e2e/test_uat_browser.py), [scripts/test_native.py](scripts/test_native.py)):** Verifikasi mutasi parameter dinamis, `16/16` browser UAT (termasuk `REV-EDUCATION` pada desktop `1366px` & mobile `390px`), `35` kasus `evaluation.browser_reasoning`, dan integrasi penuh ke `.\test.cmd`.

## Penjelasan keputusan dan rekomendasi · 15 Desember 2026

- [x] Hubungkan kriteria dengan fakta, sumber, kebijakan operasional, perhitungan dan asesmen asal untuk T1–T4 di sebelas modul. Bedakan gagal, belum genap waktu, belum diketahui, tidak berlaku, konflik dan terpenuhi.
- [x] Periksa pemilihan metode saham MUI dengan saksi Pellet. Tujuan kosong tidak menghasilkan kebijakan trading. Tanya laba hanya untuk investasi jangka panjang dengan sektor yang mendukung.
- [x] Uji perbedaan waktu kepemilikan dan awal haul yang dapat dibuktikan. Pisahkan penurunan teramati dari riwayat parsial dan konflik harga.
- [x] Sambungkan uji semantik ke runner Windows dan Bash. Lihat [hasil aktual](evaluation/REPORT.md), [kasus](reports/explanations/summary.json) dan [keputusan](DECISIONS.md).
- [x] Verifikasi lokal 35/35 semantik, 22/22 UAT penalaran, 15/15 UAT web dan AT45/AT48/AT55. Tidak ada FAIL tersisa pada pemeriksaan yang dijalankan. Rincian NOT_RUN ada di [laporan](evaluation/REPORT.md).
- [ ] **REVIEW_REQUIRED** untuk EX-SHARE-03 dan EX-SHARE-04. Sebelum membuka cabang tambahan, pastikan dasar perhitungan profil BAZNAS terpisah dan prioritas ketentuan untuk saham jual beli emiten pertanian. Diperlukan pula dasar untuk memakai tanggal akuisisi sebagai awal haul yang sah secara definitif (EX-SHARE-02).

Catatan rilis sebelumnya di bawah tetap menjadi riwayat pemeriksaan.

## Pembaruan revisi fundamental, KB & UX awam · 15 Desember 2026

- [x] **Konsolidasi KB ke OWL (`ontology/zakat-integrated.owl` & `ontology/zakat-integrated-test.owl`):** Memindahkan cabang kebijakan `INC_BAZNAS_2025_GROSS` (`P24`) dan `SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE` (`P05`, `P06`, `P34`) langsung ke RDF & `<kb:registryRecord>` OWL serta menghapus monkey-patch import-time di [zakat/registry.py](zakat/registry.py). Hash aktif terverifikasi: `1673407f4028d83e089bbf471d06545a0ace4e749a2f19e1431ef8bf3f306667` (`22.139` aksioma inti DL).
- [x] **Pembersihan bahasa catatan sumber di OWL:** Menerjemahkan 25 `sourceUseNote` & `v1_evidence_audit.use_note` berbahasa Inggris/salah ketik (`KA_BALIGH`..`S63`, termasuk `S02`, `S06`, `S10`, `S41`, `S47`) ke Bahasa Indonesia baku.
- [x] **Perbaikan celah domain & kontrak (`zakat/contracts.py` ← formulir [zakat/forms.py](zakat/forms.py), [zakat/methods.py](zakat/methods.py)):**
  - Memperbaiki HTTP 422 `SCHEMA_INVALID` saat memilih `"Ada biaya yang perlu ditelaah"` pada `FSH`/`MIN`/`AGR` (`PARTIAL` → `LISTED`, dan menyelaraskan `paddy`).
  - Menambahkan field opsional `personal_debt` ke `MON` & `MET` (tersambung ke `case["personal_debts"]`), serta mengekstrak `FITRAH_CUTOFF_PRESETS` terstruktur.
  - Menambahkan pertanyaan lanjutan terarah (`follow_up_questions`) untuk perhiasan dipakai harian (`'urf` vs `kanz`), biaya produksi `FSH`/`MIN`, tarif uang tunai Fitrah (`P30`), dan utang pribadi mendesak tanpa membuka cabang `REVIEW_REQUIRED` secara paksa.
- [x] **UX awam & transparansi bukti ([web/app.tsx](web/app.tsx), [web/style.css](web/style.css)):** Menambahkan **Triage Situasi Awam** di `#beranda`, tombol bantu prasetel harga acuan simulasi bertanda eksplisit (`Rp1.500.000/g` & `Rp8.000/kg`), pemulihan konteks khusus anak/perwalian (`muslim`, `age`) dan `lawful` di `<details>`, serta keterangan bukti pernyataan mandiri (`declared-*` / `SELF_REPORT`) di `Basis`.
- [x] **Penyatuan runner tunggal & sinkronisasi Playwright (`scripts/test_native.py`, `evaluation/browser_e2e.py`, `tests/`):** Memperbaiki [evaluation/browser_e2e.py](evaluation/browser_e2e.py) agar selaras dengan label formulir terkini, menambah regresi `UAT-21` & `REV-TRIAGE`, serta menyatukan `evaluation.browser_e2e`, `test_uat_reasoning`, dan `test_uat_browser` ke dalam `.\test.cmd`. Lulus penuh dengan exit `0` (`Coverage 45 71 []`, `22/22` penalaran, `15/15` browser UAT, desktop `1366px` & ponsel `390px`).
- [ ] **Integritas manifest rilis induk:** Arsip induk historis berbeda 138/315 entri plus revisi baru ini; buat manifest rilis final baru sebelum distribusi paket.
- [ ] **Perluas jadwal fitrah daerah terverifikasi:** Tambahkan registri tarif uang/beras per wilayah dengan SK resmi BAZNAS daerah serta dukungan variasi kondisi tiap tanggungan pada UI (alur terstruktur API sudah mendukung kontrak per anggota).
- [ ] **Uji kinerja & validasi eksternal (`NOT_RUN`):** Evaluasi latensi asesmen T4 multi-catatan (`48,47` detik tercatat sebelumnya), eksekusi ulang GUI **Protégé Desktop 5.2.0** pada `ontology/zakat-integrated.owl` revisi (`1673407f...`), telaah pakar fikih/BAZNAS langsung, uji pengguna awam nyata, dan deployment publik terpisah untuk backend FastAPI + JDK 8.

---

## Catatan konsolidasi sebelum revisi 15 Desember 2026 (arsip historis)

- Audit UX, `DEF-01`..`DEF-09`, AT45/AT48/AT55 (`3/3` di laporan konsultasi), Studi Kasus Utama 8 entri + 10 counterfactual, SK 15/2026, determinisme Pellet 2.2.0 (`worker`), dan migrasi Windows native sudah disatukan ke suite `.\test.cmd`.
- Seluruh backlog historis `AT45`, `AT48`, `AT55` dari sesi 13–14 Desember telah tereksekusi pada [evaluation/coverage.json](evaluation/coverage.json) (`71/71` baseline AT, `45/45` probe SWRL).

## Status rinci yang belum dijalankan (`NOT_RUN`)

| Prioritas | Pekerjaan | Kriteria penutupan |
|---|---|---|
| Menjelang rilis paket | Regenerasi manifest & checksum paket rilis | Daftar SHA-256 resmi untuk kode, OWL `1673407f...`, dan `web/dist/` |
| Akademik manual | Buka & jalankan reasoner pada GUI Protégé Desktop 5.2.0 | Verifikasi interaktif `ontology/zakat-integrated.owl` (`22.139` aksioma DL, `45` SWRL) dan `ontology/zakat-integrated-test.owl` |
| Sebelum penggunaan publik luas | Validasi ahli syariah / BAZNAS, uji pengguna nyata, & deploy JVM/Python | Peninjauan khilafiyah/tarif lokal oleh pakar resmi serta uji beban origin publik terpisah dari host statis `web/dist/` |
