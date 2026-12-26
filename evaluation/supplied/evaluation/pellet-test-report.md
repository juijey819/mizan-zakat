# Hasil uji Pellet untuk Zakat Expert System v1.3.2

**13 Desember 2026 · PASS pada konfigurasi yang diuji.** Kedua dokumen RDF/XML dibuka secara terpisah dalam Protégé Desktop 5.2.0 di Linux x64 dengan Java 1.8.0_40-b26, OWL API 4.2.8.20170104-2310 dan Pellet Reasoner Plug-in 2.2.0. Kedua sesi mencapai status INITIALIZED. Pellet menyatakan konsisten dan tidak menemukan kelas bernama yang unsatisfiable. Tidak ada galat parsing, datatype atau reasoning dalam sesi akhir.

## Hasil utama

| Uji dalam GUI | Nilai awal applicableRate | Harapan | Hasil aktual dari Pellet | Status |
|---|---|---|---|---|
| CASE_AGR_RAINFED_001 · SW_R035 | kosong | P10 | P10 saja | PASS |
| CASE_AGR_COSTIRRIGATION_001 · SW_R036 | kosong | P11 | P11 saja | PASS |
| CASE_AGR_UNKNOWN_001 | kosong | kosong | kosong | PASS |

Ketiga assessment hadir bersamaan. Sesi GUI dijalankan di layar virtual Xvfb. Agen otomasi memilih **Reasoner → Pellet → Start reasoner**, menunggu klasifikasi, lalu memanggil `getObjectPropertyValues` pada reasoner aktif milik Protégé dan membuka tab individu. Hasil tersebut cocok dengan eksekusi kedua lewat OWL API menggunakan JAR dari plugin yang sama. File uji tidak memuat satu pun assertion awal `applicableRate`. Hanya dua kepala SWRL yang menulis properti ini.

| Pemeriksaan ulang | Utama | Uji |
|---|---:|---:|
| Triple RDF | 25.719 | 25.787 |
| Aksioma OWL API | 21.983 | 22.051 |
| Kelas bernama | 165 | 165 |
| Individu bernama | 1.305 | 1.320 |
| Impor eksternal | 0 | 0 |
| SWRL dimuat Pellet | 40 | 40 |
| Kelas bernama unsatisfiable | 0 | 0 |
| Waktu Pellet pada log GUI | 25,945 detik | 27,833 detik |

## Perubahan terhadap unggahan

Basis satu-satunya adalah file v1.3.2 Pellet Fix yang diunggah. Pemeriksaan awal Pellet pada sumber sudah konsisten. Perubahan difokuskan pada identitas variabel, keterlacakan bukti dan kesiapan uji. Tidak ada revisi kadar, syarat fikih, isi kebijakan, isi sumber atau logika body/head SWRL.

- Empat IRI variabel relatif pada dua aturan pertanian ditulis absolut sesuai resolusi xml:base. Identitas IRI tetap sama, termasuk perbedaan antara jalur /var_a dan fragmen #var_a pada aturan lain.
- Tipe KnowledgeRule ditulis eksplisit bagi 27 individu versi aturan. Tipe itu sudah mengikuti domain ruleEnabled. Tidak ada individu versi baru.
- Ada 40 anotasi kb:knowledgeRuleReference pada simpul anonim yang semula terpisah dari aturan. Setiap referensi dipindahkan ke swrl:Imp dengan label unik yang cocok dengan IRI dan label rekaman KnowledgeRule. Semua 40 body dan head dibandingkan menggunakan OWL API tanpa anotasi. Semua cocok. Anotasi bukti diperiksa langsung pada RDF/XML hasil.
- Dokumen uji menambah 68 aksioma untuk 15 individu sintetis, yaitu tiga kelompok assessment, panen, konteks, subjek dan periode. Perbedaan identitas tiap kelompok sejenis ditegaskan dengan owl:differentFrom. Dokumen utama bebas dari individu uji. Tidak ada salinan baru kebijakan, parameter, metode atau profil.
- Biner hasil pembangunan ulang dari file masukan identik dengan kedua berkas yang diuji. Hash ada di JSON dan SHA256SUMS.

## PASS

| Bidang | Pemeriksaan dan bukti |
|---|---|
| Parsing dan integritas | XML, RDFLib, OWL API dan Protégé membaca dua dokumen. Seluruh 141 LogicalKnowledgeRule, P01–P41, 98 KnowledgeSource, 433 SourcePassage dan empat AssessmentTask dipertahankan. |
| Bukti | Ada 94 tautan citesPassage pada 40 rekaman SWRL ke 52 bagian unik dari 25 sumber. Setiap bagian memiliki locator dan passageOf. SW_R035 serta SW_R036 merujuk S02-a71cdc69c4 dan S23-a71cdc69c4, dengan locator AGR03. P10 dan P11 memiliki parameterEvidence terpisah. |
| Domain, range, tipe | Audit 155 properti objek dan 233 properti data. Pada dokumen utama ada 4.491 assertion objek dan 9.096 assertion data. Semua subjek dan objek individu terdaftar. Tipe literal sesuai range yang dideklarasikan. Pellet memeriksa konsistensi domain dan range dengan semantik OWL. Detail tiap properti ada dalam audit.json. |
| Variabel dan built-in | 40/40 aturan mempunyai variabel kepala yang terikat. Variabel data dan individu tidak tertukar. Semua masukan built-in terikat melalui atom data. greaterThan diuji pada SW_R002_LAWFUL dan SW_R002_OWNERSHIP dengan 1 > 0. greaterThanOrEqual pada SW_R004 diuji di batas 10 = 10. lessThan pada SW_R005 diuji dengan 9 < 10. |
| Inferensi | Pellet memuat dan menormalisasi 40 aturan. Sebanyak 40/40 skenario positif dari struktur aturan menghasilkan nilai kepala yang diharapkan. Semua aturan tetap aktif bersamaan. |
| Isolasi | Kueri memverifikasi himpunan tarif, metode, panen, konteks, periode dan subjek yang tepat serta tidak adanya penggabungan identitas sameAs pada semua 15 individu uji. |
| Kontrol tambahan | Empat skenario sementara menghasilkan himpunan tarif kosong. Kontrol mencakup allDataValid false untuk tiap metode, kebijakan nonpertanian dan mixedIrrigation. |

Kebijakan pertanian adalah `policy_AGR_PMA_PADDY_EXPLICIT_IRRIGATION_agriculture_v1`. Kondisi `ruleEnabled` diperiksa pada R035_v1 dan R036_v1. Peran parameter berupa string. Ketiga assessment diberi fakta allDataValid true untuk mengisolasi pengaruh metode. Pada kasus negatif tidak ada hasIrrigationMethod. Individu unknown adalah CriterionStatus. Hasil kosong berarti Pellet tidak menyimpulkan tarif dari fakta ini.

## Catatan audit

Sebelas properti sumber tidak mempunyai domain dan range eksplisit. Dua properti objeknya adalah classifiedFitrah dan reportedCriterion. Sembilan properti datanya adalah passageClaimScope, passageEvidenceClassification, passageInterpretationBoundary, passageKnowledgeID, passagePageNumber, passageSummary, passageTextStatus, sourceAuthorityNote dan sourceVerificationNote. Ini diperbolehkan OWL. Batasan tambahan dapat mengubah tipe hasil inferensi atau berbenturan dengan literal berbahasa Indonesia, sehingga tidak ditambahkan. Dua individu catatan pengayaan ONTOLOGY_KNOWLEDGE_ENRICHMENT_1_3 dan ONTOLOGY_KNOWLEDGE_ENRICHMENT_1_3_1 hanya dideklarasikan sebagai NamedIndividual.

Skenario tambahan dibuat sementara dari atom body dan memakai kebijakan yang sudah ada. Kueri memeriksa kesimpulan yang sebelumnya tidak diassert. Jika dua aturan dapat menghasilkan kesimpulan sama, misalnya SW_R047 dan SW_MIN_CANDIDATE, hasil ini tidak mengidentifikasi satu-satunya jalur pembuktian. Pengujian 40 skenario dilakukan lewat pustaka plugin. Tiga assessment pertanian juga diperiksa dalam GUI. Hasil tersebut tidak membuktikan seluruh dokumen dengan ekstensi SWRL masuk profil OWL 2 DL.

## FAIL

Tidak ada kegagalan tersisa pada pengujian yang dijalankan. Pada iterasi awal, pembanding membedakan ID simpul anonim yang berubah antarparsing, otomasi sempat memanggil menu sebelum jendela siap, dan input sementara belum mendeklarasikan predikat saat diparse terpisah. Ketiganya diperbaiki di perangkat uji dan dijalankan kembali. Log GUI akhir memuat peringatan preferensi profil sementara dan gagalnya pemeriksaan pembaruan plugin daring. Plugin lokal berhasil dimuat, kedua ontology terbuka tanpa impor dan reasoning selesai.

## NOT_RUN

- GUI Windows dan macOS, versi Java atau plugin lain, serta konfigurasi heap bawaan 500 MiB.
- Langkah manual DL Query, penyimpanan ulang oleh editor, regresi React/FastAPI dan sertifikasi fikih oleh pakar. Pengujian ini khusus artefak OWL dan eksekusi Pellet.

## Bukti dan pengulangan

Folder proof memuat log kedua sesi GUI, keluaran retest.log, tangkapan layar utama dan tiga tangkapan layar individu. File swrl-inference-results.json memuat expected dan actual. Folder tools berisi skrip pembangunan, audit, kueri Pellet dan kode otomasi GUI. Jalankan perintah berikut dari akar paket pada Linux dengan Python 3.12, RDFLib 7.6.0, JDK 8 di PATH, unzip, distribusi Linux Protégé 5.2.0 beserta JRE bawaannya dan JAR plugin dalam plugins.

```bash
sha256sum -c SHA256SUMS
bash tools/retest.sh /path/to/input-v1.3.2.owl /path/to/Protege-5.2.0
```

Argumen pertama adalah unggahan asli dengan SHA-256 `cc293abafb4e0bd12d4ab59d84d1fceda55e4a35363c50eed63a1bdebc87e5e1`. Skrip ini membangun ulang dalam direktori sementara, membandingkan byte dan menjalankan uji tanpa GUI. Untuk pemeriksaan interaktif ikuti protege-test-guide.md. File utama dan uji dapat dibuka mandiri tanpa skrip atau unggahan asli.
