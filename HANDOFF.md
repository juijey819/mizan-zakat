# Handoff pengembangan Mizan · Zakat Expert System v2.1.0

## Pembersihan Disclaimer, `CardPrice` & Penyesuaian Label Perikanan (`FSH`) · 27 Desember 2026

- Menghapus disclaimer `"Untuk penilaian pribadi, konteks bawaan adalah Muslim dewasa."` di [web/app.tsx](web/app.tsx) dan hint `"Standar BAZNAS & Hadis 30/40..."` di [zakat/forms.py](zakat/forms.py) (`LIV`), serta merapikan subjudul halaman form.
- Menyederhanakan `CardPrice` menjadi format `"Acuan harga hari ini: Rp 2.442.000/g untuk emas 24K"` (serupa untuk komoditas lain; `AGR → RICE` mempertahankan ringkasan pendek `Konversi P41`).
- Mengganti catatan atas kartu **Perikanan (`FSH`)** menjadi *"Zakat perikanan dibayarkan dari keuntungan bersih saat panen (setelah ikan terjual), bukan saat ikan masih dipelihara/diternak, dengan nisab setara 85 gram emas."* dan memperjelas label nominal `FSH` menjadi `"Keuntungan bersih saat panen (Rp)"` (opsi `Biaya produksi` tetap tersedia di *Rincian lanjutan* untuk menjaga guard `PRODUCTION_COST_REVIEW`).

## Penyempurnaan Sisa Audit Fase 1 · 27 Desember 2026

- **`zakat/explanations.py` (batas nisab tanpa `100,00%`):** Bila `diff != 0` namun pembulatan persentase menjadi `100.00`, narasi kini langsung menyebut selisih (mis. *"Dasar Rp127.499.999 masih Rp1 di bawah nisab Rp127.500.000."*).
- **`zakat/forms.py` & `zakat/reasoner.py` (`CORP` `PLANNED` & `ISSUER_COVERED_FIXTURE`):** Dropdown `entity_zakat_settled` membedakan **`TRUE` (Sudah dibayar)**, **`PLANNED` (Direncanakan / belum dibayar)**, **`FALSE`**, dan **`UNKNOWN`**; `PLANNED` dipetakan jujur ke `"FALSE"` sehingga tidak diklaim sebagai pembayaran selesai, dan pesan `ISSUER_COVERED_FIXTURE` diluruskan menjadi deklarasi yang perlu verifikasi bukti.
- **`zakat/reasoner.py` & `web/app.tsx` (`FITRAH_SCOPE_OVERLAP` & `NextSteps`):** Konflik fitrah ganda mencatat `overlapping_fitrah_ids` dan menampilkan tombol **"Tinjau entri fitrah #1 / #2"** (tidak lagi membuka dropdown satuan `kg/liter`); `INCOME_AMOUNT_REQUIRED` dideduplikasi menjadi satu pesan ringkas dan **1 tombol** `"Perbaiki Penerimaan bruto"`.
- **Verifikasi:** `npm test && npm run build`, `scripts.export`, `evaluation.test_web`, `evaluation.test_mz_audit`, cek batas nisab `Rp127.499.999`, `CORP PLANNED -> FALSE`, `FITRAH_SCOPE_OVERLAP` UI buttons, dan deduplikasi gaji kosong lulus penuh.

## Audit MZ-01..MZ-12 & Bug Baru UI/UX · 27 Desember 2026

- **Ringkasan & Bukti Keputusan ([web/app.tsx](web/app.tsx), [zakat/forms.py](zakat/forms.py), [zakat/reasoner.py](zakat/reasoner.py), [zakat/explanations.py](zakat/explanations.py)):**
  - **`MZ-01` (Nisab manual vs acuan pasar):** `Basis` dan `ObligationSummary` menampilkan nisab efektif tiap kelompok langsung dari `audit.scopes` (`threshold_conversion` + `price_source`), mis. harga manual `Rp1.500.000/g` → `"Nisab uang dan tabungan ini Rp127.500.000, berdasarkan harga emas Rp1.500.000/g yang Anda isi."`, dan melabeli harga spot aktif (`Rp207.570.000`) sebagai pembanding umum.
  - **`MZ-02` (Satuan asli lebih dahulu):** `.totals-box` (`satuan asli`) selalu dirender sebelum `.money-total-card` (`≈ Rp` konversi); duplikasi `.money-total-card` dihilangkan untuk total IDR murni tunggal; proyeksi 7 hari dilipat dalam `<details>`.
  - **`MZ-03` (Konsolidasi PT + Saham):** `relationships` dideduplikasi per pasangan, tombol diarahkan ke `link` / `entity_zakat_settled`, serta label dan narasi `entity_zakat_settled` tidak lagi mencampur `"sudah/akan"`.
  - **`MZ-04` (Status bukti emiten):** Kartu saham menjelaskan apakah `ISSUER_COVERAGE_REVIEW` bersifat memblokir atau non-blocking, serta menyembunyikan flag `"Perlu penelaahan khusus"` dan item duplikat di `NextSteps` ketika keputusan `NOT_ESTABLISHED`.
  - **`MZ-09` & `MZ-10`:** Tautan `"Lihat fakta & sumber bukti kelompok ini →"` membuka `#evidence-<id>`, `<summary>` langkah `Penalaran` memuat ringkasan singkat, dan contoh tersimpan/sintetis mempertahankan judul `"Contoh hasil penilaian"` serta `"Berdasarkan data contoh"`.
- **Formulir, Aksesibilitas & Riwayat ([web/app.tsx](web/app.tsx), [web/style.css](web/style.css), [zakat/api.py](zakat/api.py)):**
  - **`MZ-05`–`MZ-07`, `MZ-12`:** Tombol hero utama `"Mulai dari kondisi saya"` langsung menuju `#mulai-kondisi`; sidebar `.summary-items` menampilkan kesiapan & asumsi kunci per entri; `custody_amount > amount` memunculkan peringatan inline `role="alert"` (`aria-invalid`/`aria-describedby`) sebelum submit; pesan progres diganti `"Sedang menilai N entri harta…"` (`aria-live="polite"`) tanpa istilah `"Pellet"` + konfirmasi lanjutan setelah 8 detik.
  - **`MZ-08` (Navigasi keyboard mobile `390px` & target tekan):** `aria-expanded`, `aria-controls="main-nav"`, urutan DOM `nav` setelah `.topTools`, fokus otomatis ke `#beranda` saat dibuka, `Escape` menutup dan mengembalikan fokus ke tombol `Menu`, serta `.tabs button` minimum `44×44px`.
  - **Bug baru (`NEW-1`..`NEW-7`):** Placeholder `stock`/`needs` Fitrah diubah ke contoh kg (`"Misal: 20"` / `"Misal: 10"`); `select` diberi `padding-right: 2.75rem`; judul modal `"Tambahkan harta"` dijaga satu baris pada `1280×900`; `DELETE /v1/cases/...` memperbarui state lokal tanpa race `reload()` dan `GET /v1/runs` mendukung `limit`/`offset` (`"Muat lebih banyak riwayat"`); opsi `period_mode` (`MONTH`/`YEAR`) ditambahkan di *Rincian lanjutan* `INC` (tahun penuh 2026 tetap jujur memicu `CROSS_VERSION_PERIOD_APPLICABILITY_UNRESOLVED` karena SK 15/2026 berlaku mulai 21 Feb 2026); `select::-ms-expand` dan `select::picker-icon` dipisah serta `Karat lainnya` dibungkus `<span className="select">...<ChevronDown /></span>`.
  - **Batas jujur `Beras` (`NEW-6` / `P41` — diperbarui 27 Des 2026):** Berdasarkan verifikasi primer [PMA_52_2014.pdf](baseline/evidence/PMA_52_2014.pdf) *(Pasal 14(1) hanya menyebut `653 kg gabah`; Pasal 26(1) mencatat `653 kg gabah = 524 kg beras`)*, artikel BAZNAS RI `S61` (`±520 kg beras`), dan BPS SKGB 2018 (`64,02%` GKG→beras), komoditas **Beras (`AGR → RICE`)** kini otomatis memakai `conversion_record` resmi `P41` bawaan **`PMA_52_2014_524`** (`factor=1.246183206107`), dengan opsi **`BPS_SKGB_6402`** (`1.562011871291`) dan **`MANUAL_REVIEW`** di *Rincian lanjutan* ([DECISIONS.md](DECISIONS.md) `AGR-RICE-01`). `COFFEE`/`OTHER` tetap di `PADDY_CONVERSION_REVIEW` (`AT33`).
- **Verifikasi Terarah:** `npm test` (`tsc`), `npm run build`, `scripts.export`, `evaluation.test_mz_audit`, `evaluation.test_web`, `evaluation.test_qa_round` (disesuaikan ke `.totals-box`), `tests/test_proxy.mjs`, dan `evaluation.test_final_round` (disesuaikan ke `**/v1/runs*`) lulus penuh. Tidak ada perubahan pada berkas OWL atau `zakat/rules.py`.

## QA Bugfix Round · B1–B7 & U1–U5 · 27 Desember 2026

- **Perhitungan & Konten ([web/app.tsx](web/app.tsx), [zakat/forms.py](zakat/forms.py), [zakat/reasoner.py](zakat/reasoner.py)):**
  - **Pembulatan angka besar (`B1`):** Menambahkan penjumlahan desimal eksak `BigInt` (`addDecimalStrings`) di `buildMonetarySummary` / `ObligationSummary` sehingga nominal IDR murni (mis. `999.999.999.999.999 × 2,5%`) identik antara total dan rincian kartu: `Rp24.999.999.999.999,975`.
  - **Estimasi Rupiah instan & `#referensi` tanpa kedip muat (`B2`):** `Result` memakai fallback `livePrices` yang cocok tanggal/wilayah sambil tetap menyegarkan `/v1/prices/current`, sehingga taksiran Emas/Gabah langsung muncul sejak frame pertama; `MarketReference` juga menginisialisasi `quote` dari `livePrices`.
  - **Pertanian Beras (`B3`):** Memperbaiki satuan `AGR` non-gabah (`KG_FOOD` alih-alih `KG_PADDY`), memetakan nama komoditas ke Bahasa Indonesia (`"Panen beras"`, `"500 kg beras"`), dan memperjelas `CardPrice` bahwa `653 kg gabah` adalah acuan nisab yang memerlukan konversi `P41` (batas `PADDY_CONVERSION_REVIEW` tetap jujur, tidak mengarang faktor konversi tanpa sumber).
  - **Pesan `TRACE_INCOMPLETE` (`B4`):** Kasus `IND` tidak mereproduksi `TRACE_INCOMPLETE` pada 24 varian uji lokal & live; pesan `TRACE_INCOMPLETE` di [zakat/reasoner.py](zakat/reasoner.py) dibersihkan dari istilah internal (`"di engine Pellet"`) sambil mempertahankan kode & kontrak bukti.
  - **Label, placeholder & validasi input (`B5`–`B7`):** Label `FSH` menjadi `"Jenis usaha perikanan"`, placeholder `fraction`/`share_fraction` menjadi `"Misal: 1 atau 0,7"`, opsi `CORP` dipersingkat agar tidak terpotong; kolom angka non-IDR menyaring huruf, kolom IDR menandai `aria-invalid` sambil tetap menerima singkatan `"10 jt"` / `"-10.000.000"`, catatan bruto/akumulasi tahunan (`Rp91.681.728`) ditambahkan di *Rincian lanjutan (penghasilan)*, serta penjelasan dinamis perbedaan nisab Penghasilan (`SK BAZNAS 15/2026`) vs Maal (`85 g emas` pasar aktif) ditambahkan di `ObligationSummary`.
- **UI/UX, Responsivitas, Aksesibilitas & Latensi (`U1`–`U5`, [web/style.css](web/style.css), [web/app.tsx](web/app.tsx), [zakat/rules.py](zakat/rules.py)):**
  - `U1`: `.sheet .split h3` diberi `flex-wrap: wrap` + `svg { flex: none; }` agar judul `"Emas"` pada mobile `375×812` tetap 1 baris.
  - `U2`: `select` diperkuat dengan `-webkit-appearance: none; -moz-appearance: none; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;` serta `select::-ms-expand, select::picker-icon { display: none; }`.
  - `U3`: `.tabs` membungkus rapi (`flex-wrap: wrap; overflow-x: visible;`) tanpa scrollbar horizontal pada `#referensi` dan `#panduan` di `375×812`.
  - `U4`: `<textarea>` dan `<input type="file">` mode JSON diberi `<label>` & `aria-label` aksesibel.
  - `U5`: Menggabungkan fase resolusi `reportedCriterion` (`notRequired`) dan `T2_decision` dalam satu sesi Pellet di [zakat/rules.py](zakat/rules.py) (tetap menjaga fase 1 `T2_criteria_swrl` murni untuk keamanan `swrlb` numerik Pellet 2.2.0), memangkas 1 putaran JVM penuh (`~420–700 ms`) per lingkup non-fitrah (terbukti `55/55` probe, `6/6` ablasi, `22/22` reasoning, `20/20` browser, dan `test_qa_round` lulus penuh). Host dengan RAM ≥4 GB dapat menyetel `ZAKAT_PELLET_WORKERS=4` secara opsional.
- **Regresi Baru:** [evaluation/test_qa_round.py](evaluation/test_qa_round.py) terintegrasi ke [scripts/test_native.py](scripts/test_native.py).

## Final Round · Audit Produk, Desain Editorial & Perbaikan Logika · 27 Desember 2026

- **Checkpoint & Rollback Aman:** Tag dan cabang Git `checkpoint/pre-final-round-20261226` dibuat pada commit `6dc509f34754acdc5a57868d298d75ad6fdcadb5` (tag sudah dipush ke `origin`) sebelum perubahan Final Round. Rollback kapan saja: `git reset --hard checkpoint/pre-final-round-20261226` (atau buat branch dari tag tersebut).
- **Perbaikan Pengetahuan & Logika Backend ([zakat/methods.py](zakat/methods.py), [zakat/explanations.py](zakat/explanations.py), [zakat/forms.py](zakat/forms.py)):**
  - **Dana titipan / pinjaman (`CUSTODY` / `BORROWED`):** `money()` kini menetapkan basis wajib pribadi `0 IDR` (sambil menyimpan nilai terpisah di `custody_excluded_amount` dan saksi `SW_CUSTODY_OWNERSHIP_FAIL`), dan `threshold()` + `actions()` pada [zakat/explanations.py](zakat/explanations.py) meniadakan saran keliru *"Nilai kelompok masih kurang Rp..."* untuk dana bukan milik penuh.
  - **Bahasa hasil & default tahun buku perusahaan:** Menghapus frasa janggal *"sebelum pengurang pembayaran"* / *"Cocokkan hasil..."* saat pengguna tidak melaporkan pembayaran sebelumnya; menyetel default `CORP` `calendar_basis` menjadi `GREGORIAN` (tutup buku Masehi `2,575%`, selaras `cycle` 31 Desember), memindahkannya ke *Rincian lanjutan*, serta menghapus label angka `%` yang memicu bias pemilihan tarif pada dropdown opsi.
- **Performa Boot & Aset Hero ([web/client.ts](web/client.ts), [web/index.html](web/index.html), [web/build.mjs](web/build.mjs), [web/landscape.webp](web/landscape.webp)):**
  - `load()` membaca `/knowledge.json` statis lebih dahulu (fallback ke `/v1/knowledge`) sehingga aplikasi langsung siap tanpa menunggu unduhan `590 KB` dari terowongan backend; ilustrasi hero `landscape.png` (3,33 MB) dikompresi ke `landscape.webp` (**126 KB**, ter-preload + cache-bust hash, cadangan `landscape-islamic.png` & `landscape-pertanian.png` tetap terjaga).
- **Desain Editorial & Kebergunaan Antarmuka ([web/app.tsx](web/app.tsx), [web/style.css](web/style.css), [PRODUCT.md](PRODUCT.md)):**
  - Memindahkan tombol **Ruang operator** ke footer publik, merapikan Hero menjadi 2 CTA utama + tautan contoh ringan, menghapus strip pengulang *"Baru mengenal zakat?"*, mengganti label teknis *"Triage situasi awam"* → **"Mulai dari kondisi Anda"**, dan menenangkan gaya *Mode akademik*.
  - Memperbaiki panel lengket `.summary` agar daftar `.summary-items` menggulir mandiri sehingga tombol **"Jalankan penilaian"** selalu terlihat di viewport `1366×860` tanpa perlu scroll ke bawah, menjaga kelipatan *Rincian lanjutan* tetap tertutup saat `INC.month` sesuai tanggal terima, serta menekan tombol simulasi `Rp1.500.000/g` ketika harga resmi aktif (Antam `24K`) sudah termuat.
  - Pada `#hasil` & `#riwayat`: `buildMonetarySummary` tetap menampilkan pos kewajiban yang sudah sah (mis. `Rp250.000` pada Studi Kasus Utama) terpisah dari kelompok tumpang tindih tanpa menjumlahkannya menjadi satu total akhir; memperbaiki false-positive *dhammul-amwal* agar tidak dipicu oleh dana titipan `CUSTODY`; menghilangkan pengulangan nominal; menambah status loading di `#riwayat`; menghapus seluruh peringatan `side-tab` (`border-left` tebal) dari `impeccable detect` dan menambah `overscroll-behavior: contain` + `prefers-reduced-motion`.
- **Regresi Baru:** [evaluation/test_final_round.py](evaluation/test_final_round.py) terintegrasi ke [scripts/test_native.py](scripts/test_native.py) (reproduksi lengkap Windows: `test.ps1` + `node --test tests/test_proxy.mjs`).

## Revisi Terpadu UX Awam, Peternakan BAZNAS & Zakat Perusahaan (`S58`) · 26 Desember 2026

- **Penghapusan Pertanyaan Subjek Berulang & Perbaikan Label ([zakat/forms.py](zakat/forms.py), [zakat/explanations.py](zakat/explanations.py), [web/app.tsx](web/app.tsx)):**
  - Menghapus bagian *Kondisi khusus, anak atau perwalian* (`Pemilik beragama Islam` & `Status pemilik`) dari formulir publik `COMMON` sehingga alur pribadi memakai konteks otomatis `muslim="TRUE", age="ADULT"` (sementara JSON/API tetap menjaga aksioma `subjectCriterion` & cabang perwalian di ontologi/reasoner), serta menormalkan teks `"Awal kepemilikan terakhir"` menjadi `"Mulai dimiliki sejak tanggal"` (`"Saldo stabil di atas nisab sejak tanggal"` untuk tabungan).
- **Standar Aktif Indonesia/BAZNAS & Peternakan Sapi/Kerbau/Domba Otomatis ([zakat/forms.py](zakat/forms.py), [zakat/reasoner.py](zakat/reasoner.py), [zakat/service.py](zakat/service.py)):**
  - Menyembunyikan dropdown pemilih profil dari formulir utama (pembanding seperti MUI 65/2022 & Historis 2025 tetap tersedia di *Mode akademik*).
  - Mengaktifkan standar BAZNAS & Hadis 30/40 secara otomatis untuk modul `LIV` melalui `policy_table_version="BAZNAS-FIQH-2026"` per lingkup ternak ([zakat/reasoner.py](zakat/reasoner.py)), sehingga Sapi (`30–129`), Kerbau (`30–89`), Domba (`40–400`), Kambing (`40+`), dan Unta (`5–129`) langsung terhitung di formulir utama sekaligus tetap menjaga portofolio campuran dan klasifikasi jual-beli (`STALL_FED + RESALE` → `trade`).
- **Integrasi Lengkap Zakat Perusahaan BAZNAS (`S58`) ([zakat/contracts.py](zakat/contracts.py), [zakat/forms.py](zakat/forms.py), [zakat/methods.py](zakat/methods.py), [zakat/education.py](zakat/education.py)):**
  - Menambah dukungan tahun buku Masehi `GREGORIAN` (**2,575%**) vs Hijriah `HIJRI` (**2,5%**), investasi jangka pendek cair (`SHORT_TERM_INVESTMENT`), pemisahan bunga non-halal (`NON_HALAL_INTEREST`), pengurang kewajiban pajak usaha terutang (`TAX_PAYABLE`), cicilan utang jangka panjang tahun berjalan (`LONG_TERM_CURRENT_PORTION`), uang muka pelanggan (`CUSTOMER_ADVANCE`), pengecualian lunak atas aset tetap/piutang diragukan/barang rusak pada entitas korporasi, serta penanganan rugi usaha (`corporate_loss`).
  - Memasukkan key Rupiah `CORP` baru + `amount` modul `CORP` ke normalisasi singkatan Indonesia (`jt`/`juta`/`rb`) dan tabel rekonsiliasi `corporate_reconciliation`.
- **Perbaikan `REVIEW_REQUIRED` & Desain Ulang Hasil/Formulir ([zakat/trace.py](zakat/trace.py), [web/app.tsx](web/app.tsx), [web/style.css](web/style.css)):**
  - Menambahkan `assessment_id` pada setiap isu lingkup di `Trace.issue()` serta `scope.ask()` pada cabang review ternak & neraca agar tombol **"Perbaiki [kolom]"** dan penjelasan muncul langsung di kartu kelompoknya (`Decision` + `NextSteps`) untuk semua status termasuk `REVIEW_REQUIRED`.
  - Memperbaiki placeholder unit (`MET` gram, `AGR` kg/ton, `LIV` ekor), grid `Kadar kemurnian` full-width, mengganti paragraf panjang 8 komoditas dengan `CardPrice` kontekstual per kartu, memisahkan filter Beranda (`Semua · Fitrah · Harta Pribadi · Usaha & Perusahaan`), memisahkan ringkasan hasil **Zakat Badan Usaha (Perusahaan)** vs **Zakat Pribadi**, serta memperbaiki wrap tab `.seg` dan tabel angka `.corporate-reconciliation` di layar `390px`.

- **Optimasi Kecepatan & Determinisme Pellet ([zakat/engine.py](zakat/engine.py), [zakat/rules.py](zakat/rules.py), [zakat/reasoner.py](zakat/reasoner.py), [zakat/service.py](zakat/service.py), [zakat/api.py](zakat/api.py), [run.ps1](run.ps1), [web/app.tsx](web/app.tsx)):**
  - Mengganti antrean lock proses tunggal menjadi `WorkerPool` (`2` worker Java `-Xmx768m` bawaan yang ramah RAM `3,6 GB` bebas, dapat diatur lewat `ZAKAT_PELLET_WORKERS` & `ZAKAT_JAVA_XMX`) sekaligus mempertahankan kompatibilitas mock `PELLET.call` di `evaluation.test_extended`.
  - Menyalakan pre-warm worker latar belakang saat `.\run.cmd` dijalankan (`ZAKAT_PREWARM=1` di `run.ps1` + FastAPI `lifespan`), memparalelkan evaluasi lingkup independen `T2` (`_reason_scope`) serta cabang `baseline` vs `alternative` di `T4` (`execute_task`), dan menampilkan status progres penalaran di tombol UI.
  - Menemukan & mengatasi bug non-determinisme `ContinuousRulesStrategy` Pellet 2.2.0 khusus pada IRI `assessment-6` (yang sebelumnya gagal ~30–40% ketika lingkup dipecah terisolasi) dengan menjalankan setiap lingkup paralel pada nama kanonis `assessment-1` di Pellet lalu memetakan kembali seluruh session & saksi bukti ke ID lingkup aslinya (terbukti 5/5 identik di `test_trace_consultation.validate()` dan 30/30 deterministik).
  - Pengukuran HTTP langsung (`http://127.0.0.1:8000` dengan `ZAKAT_PREWARM=1`): 1 harta (`penghasilan.json` T3) **3,041 dtk** sesudah start → **1,864 dtk** saat hangat; Studi Kasus Utama 6 lingkup (`T3`) turun dari **17,924 dtk → 8,517 dtk**; perbandingan `T4` turun ke **17,701 dtk**.

[Pemeriksaan 26 Desember 2026](evaluation/REPORT.md) memuat bukti uji lengkap setelah perubahan akhir kode/UI (`m0`, `15/15` suite backend/Pellet, `test_web`, `browser_e2e`, `35/35` `browser_reasoning`, `19/19` `test_uat_browser`).

## Integrasi Ontologi v2.1.0, Harga Admin, Fitrah Daerah, Perusahaan & Ternak Indonesia · 25 Desember 2026

- **Kunci Ontologi & Worker v2.1.0 ([ontology/zakat-integrated.owl](ontology/zakat-integrated.owl), [ontology/zakat-integrated-test.owl](ontology/zakat-integrated-test.owl), [engine/Worker.java](engine/Worker.java), [zakat/kb.py](zakat/kb.py)):**
  - SHA-256 OWL utama: `7d03be856d0257b85da2c2ac2a3641709ac5327df6a4d94a0f95d7a9d53019c7` (`22.327` aksioma inti DL, `OWL2DLProfile true`, `1.303` individu bernama); SHA-256 OWL uji: `c43936e36de59f663b23310def11b9762a627bdab0df5aa5fba6ba605c341252` (`1.350` individu bernama).
  - Registri KB aktif memuat **55** aturan SWRL (`45` inti + `10` aturan v2.1.0), **47** parameter (`P01..P47`), **51** band ternak (`LB01..LB51`), **21** `CategoryPolicy`, **144** `LogicalKnowledgeRule`, **39** wilayah `JurisdictionRegion` (`ID-NASIONAL` + 38 provinsi `ID-11..ID-96`), serta **4** tarif Fitrah awal (`FitrahTariff_Nasional_1447H` Rp50.000, Jakarta Rp50.000, Bandung/Jabar Rp40.000, Pacitan/Jatim Rp44.800).
- **Harga Komoditas Resmi Admin & Tarif Fitrah Regional ([zakat/price_store.py](zakat/price_store.py), [zakat/api.py](zakat/api.py), [zakat/methods.py](zakat/methods.py), [zakat/reasoner.py](zakat/reasoner.py)):**
  - Tabel SQLite *append-only* `market_prices` dan `regional_fitrah_tariffs` pada database aktif (`ZAKAT_DB` / `data/zakat.sqlite3`); autentikasi Bearer `ZAKAT_ADMIN_TOKEN` untuk `POST /v1/operator/prices` dan `POST /v1/operator/fitrah-tariffs`, serta titik akhir publik `GET /v1/prices/current` (kini juga menyertakan proyeksi tren statistik 7 hari ke depan pada `projections`).
  - Seeding harga komoditas aktual Desember 2026 (`scripts/seed_prices.py`, dipanggil otomatis saat `.\run.cmd` / `bash run` bila tabel aktif untuk tanggal mulai masih kosong) menyediakan 8 harga acuan riil (`GOLD_MAAL` Rp2.442.000/g, `SILVER_999` Rp29.900/g, `PADDY` Rp6.500/kg, `CORN` Rp7.600/kg, `RICE_MEDIUM` Rp13.850/kg, `RICE_PREMIUM` Rp16.100/kg, `CATTLE` Rp21.000.000/ekor, `GOAT_SHEEP` Rp2.900.000/ekor) berlaku `2026-12-25` s.d. `2027-01-01` (`20261225..20270102`), sementara eksekusi tes terpadu memakai `ZAKAT_DB` sementara agar tetap terisolasi.
  - Halaman hasil (`#hasil`) tetap mempertahankan `totals` terpisah per satuan baku (`IDR`, `G_GOLD`, `KG_PADDY`, `HEAD`) sesuai kontrak akademik, sekaligus menampilkan kartu **Total kewajiban zakat dalam uang (Rupiah)** yang menggabungkan nominal IDR langsung dan estimasi *qimah* non-uang beserta proyeksi hari ke-7 (`1 Jan 2027`).
  - Harga Admin aktif diproyeksikan ke `AdminPriceObservation` pada node konteks harga terisolasi (`SW_PRICE_ADMIN_VALID` vs `SW_PRICE_ADMIN_EXPIRED` untuk `d >= valid_until_int`; tanggal sebelum `valid_from_int` ditahan bersih tanpa memicu `TRACE_INCOMPLETE`); nilai kosong tetap mempertahankan guard `MARKET_OBSERVATION_REQUIRED` (`AT16`).
  - Fitrah IDR daerah mencocokkan provinsi/kota pada Pellet (`SW_FITRAH_REGIONAL_MATCH`), fallback resmi ke Nasional (`SW_FITRAH_NATIONAL_FALLBACK`), atau override SK Admin daerah (`BP-FITRAH`), tanpa membuka Fitrah IDR tanpa rujukan wilayah (`AT70` tetap terjaga).
- **Zakat Perusahaan (`CORP`) & Anti-Zakat Ganda ([zakat/forms.py](zakat/forms.py), [zakat/classification.py](zakat/classification.py), [zakat/methods.py](zakat/methods.py)):**
  - Modul `CORP` ("Perusahaan") mendukung PT/CV/Koperasi/Syirkah untuk cabang `CORP_NET_ASSETS` (dagang/manufaktur: aktiva lancar − utang pendek, mengecualikan aset tetap operasional) dan `CORP_NET_PROFIT` (jasa/digital Al-Mustaghallat: laba bersih sebelum pajak), fraksi kepemilikan campuran Muslim (`0 < fraction < 1` via `SW_CORP_MIXED_OWNERSHIP_SUBJECT` vs 100% via `SW_SUBJECT_ENTITY`), serta penanda `entity_zakat_settled` (`SW_CORP_ANTI_DOUBLE_ZAKAT`, tautan T4 `rel-corp-share-anti-double`).
- **Peternakan Indonesia Opt-in (`LIV_BAZNAS_FIQH_ACTIVE`) & Panduan 13 Kategori ([zakat/methods.py](zakat/methods.py), [zakat/education.py](zakat/education.py), [web/app.tsx](web/app.tsx)):**
  - Profil utama tetap menjaga pembatasan tabel PMA 69/2015 (`AT36` Sapi 120 / Kerbau 50 berstatus `REVIEW_REQUIRED`), sedangkan pilihan `profile_ID_BAZNAS_LIVESTOCK_v1` / `"BAZNAS_FIQH"` di formulir mengaktifkan penetapan Pellet (`SW_LIV_INDONESIA_BAND_MATCH`) pada `LB34..LB51` untuk **Sapi (30–129)**, **Kerbau (30–89)**, dan **Domba (40–400)**; ternak kandang jual-beli (`STALL_FED + RESALE`) terhubung dengan taksiran harga pasar ternak Admin.
  - Pusat Pengetahuan (`zakat/education.py` v2.1.0) mencakup **13** panduan kategori (termasuk `perusahaan`) dan Ruang Operator (`#operator`) menampilkan form pencatatan harga komoditas dan tarif fitrah daerah serta ringkasan aktif.
- **Cara Menjalankan & Menguji:**
  - Lokal: `.\run.cmd` (atau `bash run`), buka `http://127.0.0.1:8000/`. Untuk fitur admin `#operator`, set `$env:ZAKAT_ADMIN_TOKEN='<token>'` sebelum menjalankan `.\run.cmd`.
  - Uji penuh: `.\test.cmd` (termasuk `m0`, `probes_native` 73 probe Pellet/OWL, `test_v21_features`, `test_education`, build UI + `scripts.export`, `test_web`, `coverage`, `browser_e2e`, `browser_reasoning`, `test_uat_reasoning`, `test_uat_browser`).

---

## Pusat Pengetahuan Zakat, Bantuan Kontekstual & Perbaikan Logam Mulia · 15 Desember 2026 (v2.0.0)

- **Pusat Pengetahuan Dinamis ([zakat/education.py](zakat/education.py) -> `/knowledge.json` / `web/dist/knowledge.json`):** `catalog()["education"]` membangkitkan **16** konsep fundamental (termasuk *apa itu zakat*, perbedaan fitrah vs maal, nisab, haul, Hijriah vs Masehi, milik penuh, pengaruh utang, penggabungan, tabungan dari gaji, perbedaan *belum wajib* vs *belum dapat ditentukan*), **12** panduan kategori lengkap dengan **15** bagian dan tombol CTA `#penilaian/<MOD>` (`MON_SHARE` untuk saham), **9** contoh simulasi hipotetis berlabel, bantuan kontekstual formulir (`contextual_help.fields`) dan hasil (`contextual_help.criteria`), seluruhnya membaca parameter/tabel/rujukan aktif backend tanpa hardcode angka di React.
- **Antarmuka Beranda & `#panduan` ([web/app.tsx](web/app.tsx), [web/style.css](web/style.css)):** Beranda menampilkan **Pahami Zakat Sebelum Menunaikannya** (6 FAQ utama + tautan `#panduan`) dan ilustrasi hero Islami/Zakat *Mizan* (`web/landscape.png` dari `web/landscape-islamic.png`, dengan cadangan rollback persawahan tersimpan utuh di `web/landscape-pertanian.png`); halaman `#panduan` menyediakan pencarian langsung, tab **Konsep Dasar**, **Panduan Kategori**, **Tabel Perbandingan**, dan **Simulasi & Contoh** dengan deep-link `#panduan/<topik>` dari bantuan formulir maupun kriteria gagal/belum cukup pada `#hasil`.
- **Perbaikan `DEF-14` & `DEF-15` ([zakat/methods.py](zakat/methods.py), [zakat/forms.py](zakat/forms.py), [web/app.tsx](web/app.tsx)):** Mengecualikan `otherMetal` dari fallback nisab unitless `Rp85` saat harga emas kosong, membetulkan parsing ribuan `Rp160.000` & label ringkasan `OTHER_PRECIOUS_METAL` (`#1 · Rp160.000.000`), serta menambah `fq-...-purity` saat kemurnian emas/perak kosong.
- **Suite terpadu `.\test.cmd` ([scripts/test_native.py](scripts/test_native.py), [test](test)):** Kini juga menjalankan `evaluation.test_education`, `evaluation.browser_reasoning`, dan `REV-EDUCATION` (`16/16` di `tests/e2e/test_uat_browser.py`).

## Penjelasan keputusan · 15 Desember 2026

Di PowerShell dari akar Mizan, jalankan `.\run.cmd` dan buka [aplikasi lokal](http://127.0.0.1:8000/). Bila server dari sesi lama masih aktif, hentikan dari terminalnya dengan Ctrl+C sebelum menjalankan ulang. Lakukan penilaian baru agar bukti turut dihasilkan. Riwayat tersimpan sebelum revisi tidak dihitung ulang.

- Jalankan seluruh suite Windows dengan `.\test.cmd`. Untuk uji semantik saja, setelah bootstrap JDK 8 dan venv, jalankan `. .\scripts\bootstrap.ps1 -Test` lalu `& $Python -m evaluation.test_explanations`. Runner Bash `bash test` juga mencakup modul ini. Setelah mengubah UI gunakan `npm.cmd run build --prefix web` lalu `.\.venv-win\Scripts\python.exe -m scripts.export`.
- Untuk mereproduksi uji antarmuka jalankan `& $Python -m evaluation.browser_e2e` dengan Chromium Playwright. Tanpa `ZAKAT_URL` modul menjalankan server sementara. Untuk memeriksa server yang sudah aktif, set `$env:ZAKAT_URL='http://127.0.0.1:8000'` di terminal pengujian.
- Lihat [indeks uji](reports/explanations/summary.json), [laporan](evaluation/REPORT.md) dan [catatan telaah](DECISIONS.md). Setiap berkas pengujian semantik menyimpan `request`, `task`, `result` dan `status`. Periksa `result.audit.raw`, langkah, hasil kueri Pellet dan `result.passages` untuk menelusuri bukti. Data kasus disimpan terpisah dari OWL.

### Kontrak penjelasan

1. T1 membedakan kategori instrumen dan pemilihan metode. `classifications[].evidence` menyimpan penunjuk fakta, kesimpulan teramati, status konflik, sumber, dan pertanyaan. Lihat [tujuan belum diketahui](reports/explanations/classification.json) dan [dua catatan berbeda](reports/explanations/ambiguous.json).
2. T2 mengembalikan semua pemeriksaan kelompok di `assessments[].criteria[].evidence`. Status lama tetap tersedia di `criteria[].status`. Gunakan `evidence.status` untuk membedakan belum genap waktu dari gagal, belum diketahui, konflik, terpenuhi, dan tidak berlaku. `applicable=null` menandakan penentuan metode masih diperlukan. [Contoh tanpa kalkulasi](reports/explanations/criteria.json).
3. T3 menambahkan perhitungan. `assessments[].evidence` menghubungkan asumsi, dasar, parameter berversi, sumber per topik, hasil, rekomendasi dan dependensi T1. [Saham Rp100 juta](reports/explanations/both.json) dan [panen 653 kg](reports/explanations/AGR.json). Nilai penilaian dan sisa sesudah pembayaran yang dilaporkan dibedakan.
4. T4 menyimpan pasangan run dan keputusan di `comparisons[].evidence`. [Simulasi perubahan nilai dan periode kepemilikan](reports/explanations/comparison.json) dan [perbedaan satuan](reports/revamp/acceptance/AT45.json). Untuk lingkup yang belum terselesaikan, lihat anggota yang dikecualikan dari [subtotal](reports/explanations/groups.json).

`zakat/explanations.py` menyusun penjelasan dari hasil dan jejak aktif. Mesin keputusan tetap Pellet. Penunjuk fakta merujuk ke JSON `audit.raw`. Saksi SWRL menunjukkan kecocokan premis dan kepala teramati pada run tersebut. Urutan langkah menjelaskan dependensi. Aplikasi tidak menyediakan rekaman waktu aktivasi aturan. Saat metode saham belum terpilih, `category_policy_id` dapat bernilai null dan graf hasil tidak memuat `selectedCategoryPolicy` untuk asesmen itu.

Bagian selanjutnya merupakan catatan pekerjaan sebelumnya.

## Revisi sinkronisasi OWL, domain awam & runner terpadu · 15 Desember 2026

Gunakan PowerShell di folder Mizan pada Windows (`v2.0.0`; nama direktori arsip lama masih menyebut `v1.3.2`).
- **Menjalankan aplikasi lokal:** `.\run.cmd`, lalu buka `http://127.0.0.1:8000` (Ctrl+C untuk berhenti). Memakai Python 3.12 (`.venv-win`), JDK 8 (`1.8.0_514`), FastAPI, Pellet 2.2.0 (`OWL API 4.2.8`), dan bundle statis `web/dist/`.
- **Menjalankan seluruh rangkaian tes dengan satu perintah:** `.\test.cmd` ([scripts/test_native.py](scripts/test_native.py)) kini mengeksekusi **secara menyeluruh**: bootstrap venv/Pellet, `evaluation.test_transport`, `evaluation.m0`, `scripts.probes_native`, `test_system`, `test_overlap`, `test_guided`, `test_api`, `test_policy`, `test_extended`, `test_ablation`, `test_master_and_acceptance`, `test_consultation`, `test_trace_consultation`, `npm ci && npm test && npm run build`, `scripts.export`, `evaluation.test_web`, `scripts.coverage`, `evaluation.browser_e2e`, `tests/reasoning/test_uat_reasoning.py` (`UAT_PHASE=final`), serta `tests/e2e/test_uat_browser.py` (`UAT_PHASE=final`).
- **Menyegarkan aset web saja sesudah mengubah UI:** `npm.cmd run build --prefix web` diikuti `.\.venv-win\Scripts\python.exe -m scripts.export`.

### Perubahan material sejak rilis 14 Desember 2026
1. **Ontologi bersih tanpa monkey-patch (`ontology/zakat-integrated.owl`, `ontology/zakat-integrated-test.owl`, `zakat/kb.py`, `zakat/registry.py`):**
   - Cabang `INC_BAZNAS_2025_GROSS` (`P24`) dan `SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE` (`P05`, `P06`, `P34`) serta terjemahan Bahasa Indonesia atas 25 catatan `sourceUseNote` / `v1_evidence_audit.use_note` kini tersimpan langsung di kedua berkas OWL (`SHA-256` utama `1673407f4028d83e089bbf471d06545a0ace4e749a2f19e1431ef8bf3f306667`, `22.139` aksioma inti DL, `45` aturan SWRL; `SHA-256` OWL uji sintetis `0275977d10ae09d281c0ba2e818d34f406cc5140adb93e63592ce3600107fcab`).
   - Monkey-patch import-time di `zakat/registry.py` dihapus karena tidak lagi diperlukan.
2. **Perbaikan celah domain & kontrak (`zakat/forms.py`, `zakat/methods.py`):**
   - Opsi `costs` pada formulir terpandu diperbaiki dari `PARTIAL` (yang sebelumnya gagal validasi `SCHEMA_INVALID` HTTP 422 pada `FSH`/`MIN`/`AGR`) menjadi `LISTED`, disertai penyelarasan `paddy` (`costs.declaration != "NONE"`).
   - Field opsional `personal_debt` ditambahkan ke formulir `MON` dan `MET` (terpeta ke `personal_debts` untuk `PERSONAL_DEBT_REVIEW` dan pertanyaan lanjutan jatuh tempo).
   - Pertanyaan lanjutan terarah (`follow_up_questions`) ditambahkan untuk perhiasan dipakai sehari-hari (`'urf` vs simpanan `kanz`), biaya produksi `FSH`/`MIN`, serta rujukan SK BAZNAS tarif uang tunai Fitrah `IDR`; `FITRAH_CUTOFF_PRESETS` dipisahkan sebagai tabel terstruktur di `zakat/forms.py`.
3. **UX muzakki awam & transparansi bukti (`web/app.tsx`, `web/style.css`):**
   - Penambahan **Triage Situasi Awam** di `#beranda`, tombol prasetel simulasi harga emas/gabah berlabel eksplisit (*simulasi; cek harga pasar tanggal penilaian*), pengaktifan kembali rincian tersembunyi *Kondisi khusus, anak atau perwalian* (`muslim`, `age`) untuk T2–T4 serta `lawful` di *Rincian lanjutan*, dan catatan bukti saat harga/rujukan berasal dari pernyataan mandiri pengguna (`SELF_REPORT` / `declared-*`).
4. **Status akademik vs publikasi frontend statis (`web/dist/`) vs backend publik & `NOT_RUN`:**
   - Rangkaian terpadu `cmd /c test.cmd` lulus dengan exit code `0` (`M0` DL `22.139` aksioma, `52/52` probe SWRL, `6/6` ablasi, `Coverage 45 71 []`, `22/22` penalaran UAT, `15/15` browser Playwright UAT).
   - Paket statis `web/dist/` hanya menyajikan UI, katalog `v2.0.0`, 6 contoh uji, dan ontologi unduhan; **penilaian baru di Sites tetap memerlukan server FastAPI + JDK 8 + Pellet**.
   - **NOT_RUN:** validasi langsung pakar fikih/mufti/BAZNAS/MUI, eksekusi ulang GUI interaktif Protégé Desktop 5.2.0 secara manual pada `1673407f...`, serta deployment kontainer & uji beban publik.

---

## Konsultasi terpadu · 14 Desember 2026 (riwayat sebelumnya)

Gunakan PowerShell di folder Mizan pada Windows. Rilis yang ditemukan di sumber bernomor v2.0.0. Nama direktori lama masih menyebut v1.3.2. Jalankan aplikasi dengan `.\run.cmd` dan buka http://127.0.0.1:8000. Hentikan dengan Ctrl+C pada terminal peluncur. Python 3.12 dan JDK 8 digunakan langsung. Node dan npm diperlukan untuk membangun ulang UI. Ubuntu tidak diperlukan.

Untuk pengujian Windows jalankan `.\test.cmd`. Perintah tersebut menjalankan bootstrap, suite penerimaan dan build. Dua modul baru dimasukkan ke skrip sesudah eksekusi suite utama dimulai dan dijalankan mandiri dalam sesi ini. Untuk mereproduksi pemeriksaan tambahan dari PowerShell pada mesin ini setelah bootstrap gunakan perintah berikut.

~~~powershell
$env:PYTHONUTF8 = '1'
$env:PATH = 'C:\Program Files\Eclipse Adoptium\jdk-8.0.514.1-hotspot\bin;' + $env:PATH
$env:ZAKAT_DB = Join-Path $PWD 'data/revamp-test.sqlite3'
.\.venv-win\Scripts\python.exe -m evaluation.test_consultation
.\.venv-win\Scripts\python.exe -m evaluation.test_trace_consultation
$env:UAT_PHASE = 'revamp'
.\.venv-win\Scripts\python.exe -u tests/reasoning/test_uat_reasoning.py
$env:UAT_PHASE = 'revamp_final'
.\.venv-win\Scripts\python.exe -u tests/e2e/test_uat_browser.py
.\.venv-win\Scripts\python.exe -m evaluation.browser_e2e
~~~

Bila lokasi Java berbeda, sesuaikan direktori bin. Uji browser menggunakan Playwright dan Chromium, dengan Chrome atau Edge sebagai cadangan. Biarkan ZAKAT_URL kosong agar tes menyalakan server sementara. Untuk menyegarkan aset saja gunakan `npm.cmd run build --prefix web` diikuti `.\.venv-win\Scripts\python.exe -m scripts.export`.

Dua jalur utama memakai formulir terpandu dan T3. T1 dan T2 tetap terpisah pada Mode akademik. T4 menjalankan ulang penilaian saat membandingkan skenario. Lihat [hasil](reports/FINAL_UAT.md), [jejak](reports/INFERENCE_TASK_VALIDATION.md), [audit UX](reports/USER_JOURNEY_AUDIT.md), [alasan tiap isian](reports/QUESTION_JUSTIFICATION_MATRIX.md) dan [pemetaan kompetensi](reports/COMPETENCY_COVERAGE.md).

Jangan gunakan manifest lama sebagai bukti integritas revisi. Verifikasi arsip induk gagal 138 dari 315 entri. OWL aktif identik dengan OWL di arsip. Lihat [catatan baseline](reports/BASELINE_UAT.md). Pekerjaan terbatas pada aplikasi akademik lokal.

---

## Catatan historis sebelum revisi konsultasi

## Siklus UAT Otonom, Audit Pengetahuan & Perbaikan UX/Sistem — 14 Desember 2026

Pasca rilis KBR `v2.0.0`, seluruh sistem diaudit dan diuji ulang dari sudut pandang muzakki awam melalui baseline-first UAT (`tests/e2e/test_uat_browser.py`, `tests/reasoning/test_uat_reasoning.py`, `tests/fixtures/uat_cases.json`). Sembilan cacat nyata (`DEF-01` s.d. `DEF-09` pada [reports/DEFECT_REGISTER.md](reports/DEFECT_REGISTER.md)) diperbaiki tanpa melemahkan guard domain:

- **Perbaikan Kritis Input & Kontrak Terpandu (`zakat/forms.py`, `zakat/contracts.py`, `zakat/classification.py`, `zakat/methods.py`, `zakat/backend_policies.py`):**
  - Fix HTTP 422 pada Zakat Fitrah (`lawful` tidak lagi disuntikkan ke modul tanpa field `lawful`), tambah opsi `surplus_declared` pada Fitrah.
  - Normalisasi angka pemisah ribuan Indonesia (`10.000.000`, `Rp 150.000.000`, koma desimal `2,5`) lewat `_normalize_number()` di formulir terpandu sambil tetap menolak literal integer JSON pada API ketat (`test_system:json-number`).
  - Mencegah hilangnya diam-diam input acuan eksplisit (`price`, `paddy`, `balance_reset`, `cutoff`, `rights="DOCUMENTED"`, profil `SHARE`) saat `Rujukan bukti` tidak diisi manual (menyematkan referensi deklarasi formulir eksplisit), sambil tetap menahan bila medan acuan benar-benar kosong.
  - Perluasan jenis penghasilan (`COMMISSION`, `ALLOWANCE`, `FREELANCE`), mode komponen neraca `TRD`/`IND` (`balance_mode="COMPONENTS"`: persediaan + kas + piutang lancar − utang jatuh tempo, mengecualikan mesin/aset tetap operasional ke `excluded_operational_components`), dan taksonomi temuan `RIK` (`MINING_OUTPUT` → `MINING_RECLASSIFICATION_REQUIRED`, `land_ownership`, `identifiable_owner` → `LUQATAH_NO_RIKAZ` / `RIKAZ_LAND_OWNERSHIP_REVIEW`).
- **Perbaikan UX & Kejelasan Penjelasan Hasil (`web/app.tsx`, `web/style.css`, `web/index.html`, `web/dist/`):**
  - Placeholder pemuatan awal di `web/index.html`; preset karat emas (`24K`, `22K`, `18K`) dan tombol inline `"+ Tambah komponen penghasilan"` di kartu `INC` (dengan *"Semua penerimaan bulan ini sudah dicatat"* tetap terlihat utama); `MON.balance_reset` terlihat langsung; satuan tampil di sidebar ringkasan; prioritas urutan kartu hasil **`ESTABLISHED` paling atas**.
  - Menghapus kode mentah (`basis-times-rate`, `INC_BAZNAS_2026_GROSS`, `Total unit sejenis lengkap`, `LB30/...`) dari tampilan hasil utama dan memindahkannya ke `<details>Diagnostik & kode kebijakan teknis</details>`, serta memperbaiki satuan Fitrah menjadi `3 jiwa × 2,5 kg makanan pokok/jiwa` (`DEF-09`, terverifikasi visual pada `reports/screenshots/final/uat13-fitrah-result.jpg`).
- **Laporan & Suite Uji Baru (`reports/`, `tests/`):**
  - `tests/fixtures/uat_cases.json`, `tests/reasoning/test_uat_reasoning.py` (`21/21 PASS` dari baseline `15/21 PASS`), `tests/e2e/test_uat_browser.py` (`13/13 PASS` dari baseline `2/12 PASS`), serta laporan lengkap [BASELINE_UAT.md](reports/BASELINE_UAT.md), [FINAL_UAT.md](reports/FINAL_UAT.md), [DOMAIN_VALIDATION.md](reports/DOMAIN_VALIDATION.md), [UX_AUDIT.md](reports/UX_AUDIT.md), [REASONING_COVERAGE.md](reports/REASONING_COVERAGE.md), dan [DEFECT_REGISTER.md](reports/DEFECT_REGISTER.md).

## Rilis terbaru KBR v2.0.0 — 14 Desember 2026

Rilis ini menyelesaikan perancangan ulang berbasis kompetensi (T1–T4, Studi Kasus Utama 8 entri + 10 counterfactual wajib, SK Ketua BAZNAS No. 15 Tahun 2026, perbaikan determinisme Pellet 2.2.0, matriks kompetensi 13 domain, konsultasi terpandu 2 jalur, serta desain hasil 12 bagian).

- **Ontologi & Profil Reasoner:**
  - Ontologi aktif: `ontology/zakat-integrated.owl` (`SHA-256 72919430522651c68b4f2c5a3aa3b727eeccd3c8d0941084caaf04c0e47965f7`), inti OWL 2 DL memiliki **22.135 aksioma** dengan `0` pelanggaran profil (`0` impor), konsisten di Pellet 2.2.0 (`OWL API 4.2.8`, JDK `1.8.0_514`), `0` kelas bernama unsatisfiable, dan memverifikasi `CashAsset ⊑ MoneyAsset`.
  - Ontologi uji sintetis terpisah: `ontology/zakat-integrated-test.owl` (`SHA-256 26e4e0ad126f29984a065e4a9ab3c4fe78f6cd804f3c575e1da98800a82c8a0d`).
  - Inventaris terverifikasi katalog `v2.0.0`: **45 aturan SWRL**, **22 kebijakan kategori**, **91 guard/kebijakan prosedural backend** (`zakat/backend_policies.py`), **43 parameter**, **33 baris tabel ternak**, **141 rekaman logis**, **98 sumber**, **434 passage**, **3 profil acuan** (`Standar 2026 SK 15/2026`, `Historis Penghasilan 2025 SK 13/2025`, `Alternatif Fitrah MUI 65/2022`), serta `evaluation/competency_matrix_v2.json` (**13 domain**, **14 CQ inti**).
- **Perbaikan penghasilan & T4 multi-aset:**
  - Gaji berjalan `2026-12-14` Rp10.000.000 dinilai seketika menjadi `Rp250.000` (`ESTABLISHED`, SK 15/2026 bulanan `Rp7.640.144`, tarif `2,5%`) tanpa memblokir menunggu Januari 2027. Tambahan bonus diterima Rp30.000.000 menghasilkan `Rp1.000.000` bruto dengan `previously_accounted` dan `remaining_payable` terpisah eksplisit.
  - `engine/Worker.java` menyortir `baseNonRules` (`Declaration` → TBox → static ABox) dan memisahkan `baseRules` (`SWRLRule` di `LinkedHashSet` paling akhir) agar inferensi numerik Pellet deterministik. `zakat/rules.py` menjalankan aturan SWRL kriteria sebelum menyuntikkan `reportedCriterion`, dan `zakat/policy.py` mengunci `BRANCH_IDS` menurut `(category, branch)`.
- **UX konsultasi & frontend (`web/app.tsx`, `web/style.css`, `web/dist/`):**
  - Dua jalur masuk: **Penilaian Menyeluruh** (mendukung tombol 1-klik **Muat Studi Kasus Utama** 8 entri) dan **Penilaian Kategori Langsung** untuk semua 11 modul / 12 domain Zakat Maal + Fitrah.
  - Hasil 12 bagian (ringkasan total aman tanpa mencampur unit/menganggap kosong menjadi nol, pertanyaan lanjutan interaktif, interaksi T4 antarharta, bilah perbandingan nisab visual, simulasi cepat T4 Bagaimana Jika, tab **Klasifikasi & Aset**, serta tab **Matriks kompetensi** pada `#referensi`).
- **Cara menjalankan & menguji (Windows native / Linux POSIX):**
  - Jalankan aplikasi lokal (FastAPI + Pellet + frontend): Windows `.\run.cmd` (atau `powershell -NoProfile -ExecutionPolicy Bypass -File run.ps1`), Linux/WSL `bash run`, lalu buka `http://127.0.0.1:8000`.
  - Jalankan rangkaian tes lengkap: Windows `.\test.cmd` (menjalankan `evaluation.m0`, `scripts.probes_native`, `test_system`, `test_overlap`, `test_guided`, `test_api`, `test_policy`, `test_extended`, `test_ablation`, `test_master_and_acceptance`, `npm ci && npm test && npm run build`, `scripts.export`, `test_web`, dan `scripts.coverage`), Linux `bash test`.
  - Uji E2E browser Playwright (`1366px` & `390px`): `.venv-win\Scripts\python.exe -m evaluation.browser_e2e` (otomatis menjalankan uvicorn uji lokal jika `ZAKAT_URL` belum diatur).
- **Keterbatasan, pembedaan publikasi & NOT_RUN:**
  - **Akademik vs distribusi frontend statis (`web/dist/`) vs backend publik:** Ekspor `web/dist/` memaketkan HTML/JS/CSS, katalog `v2.0.0`, enam rekaman uji, dan `zakat-integrated.owl` yang siap dihosting ke CDN/Sites statis; namun **penilaian kasus baru di mode statis tetap membutuhkan koneksi ke backend FastAPI yang menjalankan JDK 8 + Pellet 2.2.0**, dan belum ada deployment kontainer publik atau gateway auth pengguna pada sesi ini.
  - **NOT_RUN:** Wawancara/validasi langsung pakar syariah / BAZNAS / MUI, GUI interaktif Protégé Desktop 5.2.0 pada ontologi revisi 45 SWRL, pengujian Docker kontainer produksi, serta uji beban/keamanan publik tetap berstatus **NOT_RUN**.

## Pembaruan Windows native — 14 Desember 2026 (baseline sebelumnya)

Pembaruan penghasilan. Formulir menyediakan satu konfirmasi untuk penilaian Muslim dewasa, dengan rincian terpisah untuk kondisi lain. Label laporan penghasilan menjelaskan bulan yang sudah selesai dan kelengkapan semua penerimaan. Hasil menampilkan penyebab konkretnya, tombol untuk memperbaiki data, nama entri dan jejak klasifikasi. Kode teknis tersedia dalam rincian hasil. Guard periode, nisab, tarif dan penanganan perwalian tetap memakai kebijakan yang sama.

Agama dan usia tersedia dalam "Rincian pihak yang dinilai" jika ada entri pribadi. Fitrah tidak menampilkan usia, dan perniagaan serta industri menggunakan fakta kepemilikan usaha masing-masing. Keterangan sumber harta berada dalam "Rincian asal perolehan" per entri. Kedua jenis rincian tertutup saat formulir dibuka dan tidak ditampilkan pada T1. Hak atas harta tetap menjadi isian tersendiri untuk mencatat pemilikan penuh, milik bersama, pinjaman atau titipan. Isian yang dibiarkan kosong tetap UNKNOWN sesuai kontrak backend.

Build dan tes browser lokal lulus, termasuk contoh peternakan 40 kambing yang menghasilkan 1 ekor saat fakta tersedia, serta status UNDETERMINED tanpa nominal saat ketiga rincian dikosongkan. Bukti di `evaluation/browser-replay/peternakan-rincian.json`.

## Pembaruan Windows native — 14 Desember 2026

Suite lengkap `.\test.cmd` sudah selesai dengan exit 0: 47 probe, 61 regresi utama, overlap, formulir/API/kebijakan, tujuh acceptance tambahan, build dan paritas. Ringkasan mesin: `evaluation/windows-native/suite-summary.json`; tidak ada FAIL tersisa pada cakupan yang dijalankan.

Hambatan platform pada catatan pemulihan berikut sudah ditangani. Windows kini memakai `.\run.cmd` (PowerShell `run.ps1`) dan `.\test.cmd` (`test.ps1`), tanpa Ubuntu/WSL. Python 3.12.3 dan JDK Temurin 8u514 sudah dipakai pada mesin ini. Bootstrap memilih JDK 8 dari JAVA_HOME/instalasi Temurin dan membuat `.venv-win`; dependensi zona waktu Windows disediakan tzdata. Komunikasi Python–Java memakai thread/queue, bukan select pipe POSIX. Ontology dan aturan zakat tidak diubah.

Server, HTTP T3 (65,3 kg dan P10 dari Pellet), serta browser desktop/viewport ponsel untuk T3/T4 telah dijalankan dan lulus. Bukti lengkap, status suite, versi dan batas terdapat di `evaluation/windows-native/REPORT.md`; input/hasil HTTP aktual di `evaluation/windows-native/T3-http.json`. Jalankan `run.cmd`, buka http://127.0.0.1:8000; Ctrl+C untuk berhenti. Untuk Linux, `bash run` dan `bash test` tetap tersedia. Catatan Linux-only dan hambatan di bawah adalah sejarah rilis/pemulihan sebelumnya, bukan persyaratan Windows terbaru.

## Pemulihan 14 Desember 2026 pada Windows

Checksum awal seluruh 315 entri paket cocok sebelum perubahan kode; log lengkap ada di `evaluation/recovery-2026-12-14/checksum-original.log`. Reproduksi runtime belum berhasil: WSL hanya memiliki distro docker-desktop dan pemanggilan Bash bawaan gagal karena `/bin/bash` tidak tersedia. Git Bash menjalankan `bash run` dan `bash test`, tetapi keduanya berhenti saat aktivasi venv POSIX dengan Python Windows. Python teramati 3.11.9, java/javac 17.0.12; JDK 8 belum tersedia pada PATH. Docker CLI tersedia tetapi daemon tidak dapat dihubungi.

`scripts/bootstrap` kini menolak Python Windows sebelum membuat venv. Regresi `python -m evaluation.test_bootstrap_windows` lulus untuk kedua entry point; ini hanya menguji pesan kegagalan platform, bukan aplikasi. Gunakan distro Linux/WSL umum dengan Bash, Python 3.12 dan JDK 8 untuk melanjutkan smoke T3 serta `bash test`. Jangan menggunakan `.venv` Windows yang terbuat pada percobaan awal sebagai venv Linux; gunakan checkout bersih di filesystem Linux. Tidak ada perubahan ontology, worker, kebijakan atau tarif.

AT48, AT45, AT55 dan smoke T3 tetap NOT_RUN pada sesi pemulihan ini. Bukti rilis di bawah tetap historis. Lihat `evaluation/recovery-2026-12-14/REPORT.md`. Manifest SHA256SUMS asli dipertahankan sebagai bukti paket masuk; berkas yang diedit setelah verifikasi akan berbeda darinya.

Diperbarui 14 Desember 2026 WIB. Lingkup rilis adalah sistem pakar akademik Indonesia. Aplikasi React/FastAPI terhubung ke Pellet untuk penilaian lokal. Situs privat menyajikan frontend, katalog, unduhan paket, dan enam contoh keluaran uji. Penilaian baru dari situs memerlukan FastAPI dengan JVM.

## Mulai dari versi yang tepat

- Akar kode aktif di workspace awal adalah `/workspace/scratch/a7fc5ba630f6/app`. Folder ini tidak memiliki metadata Git saat handoff diperiksa. Gunakan root yang memuat `zakat/api.py`, `engine/Worker.java`, `web/app.tsx`, dan `ontology/zakat-integrated.owl`. Folder lain bernama `Zakat_Expert_System` adalah implementasi lama. `baseline/` menyimpan kontrak, spesifikasi, SHACL, dan bukti historis.
- Paket **Mizan-Zakat-v1.3.2-handoff.zip** dapat diekstrak sebagai proyek mandiri. Jika paket itu tidak tersedia, pulihkan **Mizan-Zakat-v1.3.2.zip** dari Library dengan ID `libfile_b8e53818cfdc8191b0c04cac61538322`, ekstrak direktori `Mizan/`, jalankan `sha256sum -c SHA256SUMS` dari sana, lalu tambahkan tiga dokumen handoff. SHA-256 ZIP asli adalah `025380232315c33b4d9fd322c9bc20e1229020b1f13545637dbbb021424e6566`. Berikan agen penerus akses ke paket melalui proyek atau repositori bersama.
- Sumber pengguna adalah **Zakat_v1.3.2_Pellet_Protege_5.2.0(1).zip** dengan ID `libfile_9b46e728a9b081918572b4ff3893ff81`. Salinan lengkap ada di `evaluation/supplied/`. `evaluation/input-v1.3.2.owl` dipakai untuk mereproduksi artefak perbaikan lewat `scripts/probes`.
- Publikasi terakhir tercatat sukses pada 13 Desember 2026 di https://zakat-ahaf-132.ahaf-co-6219.chatgpt.site. ID proyek `appgprj_6b1e864040808191a8d0a8ba66661365`, commit frontend `abc5cd91624ede28681e0a80f09be45410fac771`, deployment `appgdep_6b1e8eaba6ec819193250de9cc258a66`. Checkout Sites sebelumnya berada di `/workspace/sites/zakat-ahaf` dan tidak tersedia di workspace handoff. Jika perlu perubahan situs, pulihkan proyek yang sama melalui Sites dengan akses yang sesuai. Commit tersebut hanya untuk distribusi situs. Gunakan paket aplikasi untuk pengembangan backend.

## Tujuan, cakupan, dan otoritas pengetahuan

Empat tugas tetap adalah T1 klasifikasi harta dan penghasilan, T2 penilaian kewajiban, T3 perhitungan, dan T4 penalaran banyak aset serta skenario. Mustahik Assessment dan Payment Validation di luar cakupan. Sebelas modul formulir adalah fitrah, penghasilan, logam mulia, uang dan investasi termasuk surat berharga, perniagaan, pertanian, peternakan, perikanan, pertambangan, industri, dan rikaz. Keberadaan kategori belum menjamin seluruh variannya dapat dihitung otomatis.

OWL terintegrasi adalah sumber pengetahuan aktif. SHA-256 dokumen utama `dd4573cfd1f59d31f893419fac9cceab41a556c55c52b72ac4364fb15a72afcc`. SHA-256 dokumen uji `2dc1130d6a5d3412380ee5cd301c65c3760798309c3416ea515651f4e137bbb1`. Keduanya self-contained. Ontology uji memiliki tiga kasus pertanian sintetis terpisah dari produksi. Pertahankan 141 rekaman logis, 40 SWRL, 22 kebijakan backend, 41 parameter, 33 baris tabel ternak, 98 sumber, dan 433 passage. Pembaruan domain memerlukan sumber, locator, versi, periode berlaku, kondisi, pengecualian, kesimpulan, aturan atau kebijakan ber-ID, dan tes.

## Status implementasi M0–M8

| Tahap | Hasil saat diserahkan |
|---|---|
| M0 audit | Integritas 18 file sumber, parsing RDF/XML, profil inti OWL 2 DL, inventaris aturan dan bukti direkam |
| M1 Pellet | Worker Java dengan Pellet Plugin 2.2.0 dan OWL API 4.2.8. Uji konsistensi, entailment, dan SWRL dijalankan |
| M2 hybrid | Kebijakan dan parameter dari OWL, Decimal, haul Hijriah, histori saldo, agregasi, hubungan aset, batas periode, bukti dan jejak |
| M3 API | POST `/v1/tasks/T1` sampai `T4`, kontrak input, riwayat, kasus dan run berversi, sumber, ekspor dan SPARQL |
| M4 frontend | Formulir multi-aset dinamis, JSON terstruktur, bahasa Indonesia, desain Islamic Editorial, tampilan desktop dan ponsel |
| M5 hasil | Kriteria, nominal saat layak, penjelasan, sumber, perbandingan skenario, dan katalog pengetahuan |
| M6 operator | Antrean, telaah, proposal, audit, token operator, dan isolasi sesi. Proposal dicatat tanpa mengubah aturan aktif |
| M7 pengujian | Regresi inti dan browser lulus pada cakupan di bawah. Sebagian persyaratan historis berstatus NOT_RUN |
| M8 distribusi | Paket lokal, petunjuk deployment, Dockerfile, dan situs privat tersedia. Eksekusi kontainer serta backend hosted belum diverifikasi |

## Arsitektur dan peta berkas

| Bagian yang dikerjakan | Berkas dan tanggung jawab |
|---|---|
| Pengetahuan | `ontology/zakat-integrated.owl` dan `ontology/zakat-integrated-test.owl` mempertahankan byte rilis sumber. `zakat/kb.py` memverifikasi hash dan mengekstrak aturan, kebijakan, parameter, tabel dan locator. `registry.py`, `policy.py` dan `backend_policies.py` mengekspos data dan pengaman aktif |
| Kontrak dan komposisi | `zakat/contracts.py`, `forms.py`, `service.py`. Normalisasi input terpandu menjadi fakta mentah yang sesuai schema. `classification.py` memproyeksikan fakta untuk T1 |
| Mesin | `zakat/engine.py`, `rules.py`, `engine/Worker.java`, `Profile.java`, `logback.xml`. Java worker persisten melalui pipa JSON dan ABox/instance reasoner segar per permintaan worker. Pellet satu-satunya reasoner |
| Penalaran aplikasi | `zakat/reasoner.py` dan `methods.py`. Kriteria, cakupan dan skenario, seleksi parameter, Decimal dan histori. `trace.py` dan `graph.py` merekam sumber, assertion, entailment, SPARQL dan validasi SHACL |
| HTTP dan penyimpanan | `zakat/api.py`. FastAPI, SQLite, sesi perangkat, hasil/revisi, review dan proposal. T4 menerima perubahan fakta terpandu atau skenario terstruktur dengan profil eksplisit |
| UI | `web/app.tsx`, `client.ts`, `style.css`, `index.html`, `build.mjs`, aset dan lockfile. Warna forest/ivory/botanical/brass, Plus Jakarta Sans, Source Serif 4, ikon Lucide. `web/dist/` adalah artefak build |
| Bootstrap dan deployment | `run`, `test`, `scripts/bootstrap`, `scripts/prepare.py`, `scripts/probes`, `scripts/export.py`, `scripts/coverage.py`, `requirements*.txt`, `constraints.txt`, `Dockerfile`. Lihat `README.md`, `DEPLOYMENT.md`, `DECISIONS.md` |
| Bukti dan uji | `evaluation/m0.py`, `evaluation/test_*.py`, `browser_e2e.py`, `fixtures/`, `acceptance/`, `runs/`, `extended/`, `screenshots/`. `evaluation/REPORT.md` merangkum hasil |

Alur runtime adalah input → validasi kontrak → fakta ABox → entailment Pellet → cek kebijakan dan kalkulasi → hasil beserta bukti. Fase Pellet menilai nisab numerik sebelum kriteria gabungan dan keputusan. Hanya kepala yang sudah teramati pada kasus yang sama dapat diproyeksikan ke fase berikutnya. Tarif pertanian berasal dari `applicableRate` yang benar-benar teramati. Kandidat dibaca dari `policyUsesParameter` dan versi/periode diverifikasi sebelum kalkulasi. `SWRL_SUPPORT_WITNESS` berarti premis yang cocok dan kepala yang teramati, tanpa jaminan urutan aktivasi atau atribusi eksklusif.

Untuk penelusuran, lihat `audit.submitted_form`, `audit.raw`, `audit.normalized`, `audit.scopes`, `audit.pellet`, `reasoning_steps`, `parameters` dan `audit.references` pada `evaluation/acceptance/T1.json` sampai `T4.json`. Pertahankan keputusan dan kelayakan hitung sebagai dua hal berbeda. Nilai hilang tetap UNKNOWN atau ditahan sesuai kebijakan. Skenario menggunakan fakta dan konteks baru. Nilai antarunit atau antarkebijakan yang tidak sebanding tetap terpisah.

## Menjalankan dan memverifikasi

Linux x64 adalah platform teruji. Di Windows, ikuti petunjuk WSL 2 di README. Siapkan Bash, Python 3.12 dengan venv, JDK 8 dengan java dan javac di PATH, sekitar 4 GB RAM, dan akses ke dependensi pada penyiapan pertama. Tes rilis memakai Python 3.12.16, Java 8u514, Pellet Plugin 2.2.0, OWL API 4.2.8, Node 24.24.0 dan npm 11.21.3. Node/npm diperlukan untuk build dan tes, dengan versi tepat library di `constraints.txt` dan `web/package-lock.json`. JVM worker memakai batas heap 1.400 MiB.

```bash
java -version
javac -version
python3 --version
bash run
```

Buka http://127.0.0.1:8000 dan http://127.0.0.1:8000/docs. Pada terminal kedua, ambil input sintetis dari fixture uji dan periksa nominal aktual.

```bash
python3 -c 'import json; print(json.dumps(json.load(open("evaluation/acceptance/T3.json"))["input"]))' |
  curl -fsS -H 'Content-Type: application/json' --data-binary @- http://127.0.0.1:8000/v1/tasks/T3 |
  python3 -c 'import json,sys; x=json.load(sys.stdin); a=x["assessments"][0]; print(a["calculations"][0]["raw_result"]); assert a["calculations"][0]["raw_result"]["value"]=="65.3"'
```

Jalankan `bash test` dari akar proyek untuk regresi. Skrip mengompilasi Java, menjalankan pemeriksaan DL/Pellet/SWRL dan aplikasi, membangun frontend, menulis ulang bukti, lalu memverifikasi paritas. Salin bukti sebelumnya terlebih dahulu bila perlu membandingkan keluaran. `scripts/prepare.py` memverifikasi SHA-256 unduhan. `ZAKAT_PROTEGE_ARCHIVE` dan `ZAKAT_PELLET_PLUGIN` dapat menunjuk salinan resmi ber-hash sama. `ZAKAT_DB` memilih file SQLite, `HOST` dan `PORT` mengatur bind lokal, `ZAKAT_ORIGINS` mengatur origin, dan `ZAKAT_ADMIN_TOKEN` mengaktifkan operator. Jangan menyimpan token atau DB sesi dalam repo atau paket distribusi. Gunakan salinan OWL uji saat memeriksa tiga individu kasus di Protégé. Panduan dan bukti GUI historis ada di `evaluation/supplied/evaluation/`.

## Hasil terakhir, batas, dan masalah yang diketahui

- Log rilis 13 Desember 2026 berakhir dengan DONE dan paritas PASS. Inti berisi 21.943 aksioma setelah SWRL disisihkan, tanpa pelanggaran profil. Pellet konsisten, tanpa kelas bernama unsatisfiable, dan membuktikan subclass CashAsset → MoneyAsset. Profil DL tidak mencakup ekstensi SWRL.
- 47 pemeriksaan langsung lulus, terdiri dari 40 probe positif, tiga kasus pertanian utama, dan empat kontrol negatif. 61 regresi utama dan dua uji overlap lulus. 12 contoh formulir, empat task API, skenario dan tujuh uji penerimaan tambahan lulus. Kelompok tes saling beririsan. 41 dari 71 ID historis dipetakan ke uji yang lulus. Rincian sisanya di TASKS.md dan `evaluation/coverage.json`.
- T3 menghasilkan 65,3 kg dari 653 kg tadah hujan lewat SW_R035/P10. Irigasi berbiaya menghasilkan 32,65 kg lewat SW_R036/P11. Pengairan tak diketahui menghasilkan REVIEW_REQUIRED tanpa tarif. T4 menguji 653 → 652 kg dengan perubahan 65,3 → 0 kg, sementara emas 85 g tetap memberi 2,125 g pada lingkup terpisah.
- Tidak ada bug terbuka yang terkonfirmasi oleh suite terakhir. Bug perbandingan numerik negatif Pellet di kueri gabungan sudah ditangani lewat fase terpisah. Jaga regresi 652/653 dan kasus tiga assessment. Audit juga sudah mencakup LivestockBand. Sebelas properti belum memiliki domain/range eksplisit dan dua marker bertipe NamedIndividual saja. Ini batas pemodelan sumber yang dipertahankan.
- Dampak operasional yang terbuka adalah sesi perangkat tanpa pemulihan akun, satu JVM serial serta SQLite lokal. Penerbitan situs owner-only terverifikasi, sedangkan sesi browser pada URL publikasi mencapai gerbang login. Mode situs dan alur React–FastAPI diuji di pratinjau lokal. Koneksi silang origin dari URL terbit ke backend aktual belum diuji.
- Protégé Desktop 5.2.0, Java 8u40, plugin 2.2.0 memiliki log dan screenshot dari paket sumber. Rilis terakhir mengulang uji menggunakan pustaka plugin dengan Java 8u514. GUI belum diulang pada siklus itu. Docker, Windows native, perangkat ponsel fisik, Playwright opsional, beban publik dan validasi ahli masih NOT_RUN. Tidak ada pengujian runtime ulang khusus ketika menulis handoff ini.

## Urutan kerja berikutnya

1. Pulihkan paket jika diperlukan, cek checksum, jalankan smoke T3 dan `bash test`. Periksa jumlah aturan, paritas katalog dan status historis sebelum membuat perubahan. Jangan memakai checkout frontend sebagai akar backend.
2. Pilih satu persyaratan NOT_RUN dari TASKS.md. Baca kriteria lengkap di `baseline/product/acceptance_tests.json`, lacak source passage dan kebijakan, lalu buat uji dari fakta mentah. Dahulukan integritas bukti AT48, pemisahan satuan AT45, scope campuran AT55 dan penerapan periode AT62/AT63. Perbarui pemetaan hasil hanya setelah tiap kriteria diuji.
3. Jika target berikutnya adalah bukti Protégé, ikuti `evaluation/supplied/evaluation/protege-test-guide.md`. Buka file utama dan file uji dalam sesi terpisah. Mulai Pellet dan cek `applicableRate` P10, P11, serta himpunan kosong lewat hasil reasoner. Catat OS, versi, log dan screenshot.
4. Jika diminta deploy backend, siapkan host yang menjalankan Python/JVM dan volume SQLite. Uji Dockerfile, jalankan smoke T3, tetapkan origin tepat, dan verifikasi koneksi situs serta isolasi riwayat dari browser. Ikuti DEPLOYMENT.md. Publikasi frontend baru memakai build baru dan hasil sintetis yang dihasilkan API.
5. Perbarui laporan, TASKS.md dan bagian handoff yang terdampak setelah perubahan teruji. Untuk rilis pengetahuan baru, catat perubahan sumber dan buat ulang artefak gabungan, hash, uji paritas dan bukti inferensi.
