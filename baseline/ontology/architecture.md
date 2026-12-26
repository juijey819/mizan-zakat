# Spesifikasi ontology dan mesin reasoning — baseline implementasi 1.0

## 1. Keputusan arsitektur

Ontology menjadi bagian yang menentukan hasil: tipe aset diturunkan melalui hierarki OWL; kategori kandidat diturunkan dari fakta, tujuan dan profil melalui SWRL; evaluasi nisab serta kombinasi syarat menghasilkan keputusan; relasi sumber menghasilkan penelusuran bukti. Backend menangani pekerjaan yang memang memerlukan data tertutup, agregasi, kalender, pembulatan dan pengelolaan eksekusi. Backend tidak boleh menghitung `wajib=true` lalu meminta ontology sekadar memberi label yang sama.

Target formal adalah **OWL 2 DL dengan konstruksi SROIQ(D) yang berguna untuk model**, ditambah lapisan aturan SWRL yang dibatasi. Hasil gabungan OWL+SWRL tidak dinamai “ontology SROIQ(D) murni”. Standar OWL menjelaskan hubungan Direct Semantics dengan SROIQ dan memisahkan struktur ontology dari datatype. SWRL adalah W3C Member Submission, sedangkan spesifikasi OWL 2 merupakan Recommendation. [T01, T02, T03]

Paket ini mengunci makna, kontrak dan pembagian fungsi. Versi library harus dikunci setelah uji integrasi awal pada lingkungan Codex. Tidak ada klaim bahwa daftar dependency yang belum dicoba pasti kompatibel. Berkas referensi `.owl` berisi vocabulary dan aksioma struktural yang dipilih, bukan seluruh knowledge base zakat yang siap digunakan publik.

Namespace: `https://example.org/ahaf/zakat#`. Ontology IRI: `https://example.org/ahaf/zakat/core`. Nama domain contoh sengaja dipakai tanpa klaim kepemilikan situs. Pemetaan IRI ke berkas lokal wajib tersedia agar import tidak bergantung jaringan. Profil utama menggunakan individual `profile_ID_MAIN_v1`. Perubahan namespace untuk publik dilakukan sebagai migrasi berversi.

## 2. Perbaikan atas inventory v0.2

| Temuan | Keputusan spesifikasi | Alasan |
|---|---|---|
| `candidateCategory` pada snapshot | `ClassificationResult` menyimpan `proposedCategory`, `selectedCategory`, `resultContext` | Satu aset dapat dinilai menurut profil/tanggal berbeda tanpa mencampur hasil. |
| `requiresCriterion` pada kategori global | Domain menjadi `CategoryPolicy`; kebijakan memiliki `policyOfProfile` dan `policyCategory` | Nisab, haul dan metode tidak ditetapkan tanpa konteks standar. |
| Satu `AssessmentStatus` mencampur berbagai keadaan | Pisahkan keputusan, input, dukungan metode, eksekusi, cakupan laporan, klasifikasi dan cakupan perusahaan | Data kurang bukan tidak wajib; sudah dicakup perusahaan bukan bebas zakat untuk seluruh aset. |
| Kepemilikan global `hasAsset/ownedBy` | Dihapus dari model kanonik; pakai record dan snapshot bertanggal | Record historis atau pemegang gadai tidak menjadi pemilik saat ini secara otomatis. |
| `PledgeRecord` subclass `OwnershipRecord` | Jadikan catatan akad yang terpisah; hubungkan record hak yang relevan | Akad gadai dan hak milik mempunyai makna berbeda. |
| `BalanceObservation` subclass `AssetSnapshot` | Lepaskan dari snapshot satu aset | Saldo kelompok dapat mencakup banyak aset, sehingga syarat `snapshotOf exactly1 Asset` salah untuk observasi kelompok. |
| `InventoryAsset/FixedAsset` sebagai jenis fisik permanen | `InventorySnapshot/FixedUseSnapshot` sebagai peran pada snapshot | Emas dapat tetap berjenis emas ketika tujuan berubah menjadi persediaan dagang. |
| Pengairan pada hasil pertanian permanen | Metode berada pada `HarvestEvent` | Kondisi satu panen tidak boleh menimpa panen lain. |
| Agama/kemandirian pada subjek global | Fakta konteks pada `SubjectSnapshot` | Asesmen historis harus menggunakan keadaan yang berlaku pada waktunya. |
| Hubungan tanggungan global | `ResponsibilityRecord` dengan pihak, periode dan bukti | Relasi keluarga sendiri tidak membuktikan kewajiban nafkah pada konteks fitrah. |
| `haulMonthsConfirmed` berupa integer | Evaluasi kalender, interval dan kontinuitas menghasilkan kode temporal dengan bukti | Angka bulan sendiri tidak menunjukkan metode atau data yang digunakan. |
| Paket ternak berupa teks bebas | `AnimalDueItem` terstruktur | Spesies, jumlah, umur dan kualitas harus dapat diperiksa, bukan hanya dijumlah sebagai uang. |

`migration_map.json` mencakup seluruh 117 class, 68 object property, 68 data property, dan 46 individual lama. Perubahan makna diberi penanda; entri lama tidak dibuang diam-diam. `schema_catalog.json` merupakan kamus kanonik yang menentukan jumlah aktual. Penambahan merupakan konsekuensi kebutuhan konteks, bukti dan kontrak, bukan target jumlah untuk tugas kuliah.

## 3. Identitas dan konteks kasus

`Subject` mewakili orang atau badan usaha. `Asset` mewakili objek/hak yang sama dari waktu ke waktu. `IncomeEvent` adalah kejadian penerimaan; ia tidak disamakan dengan saldo aset. `AssetSnapshot` menggambarkan keadaan aset pada tanggal tertentu, untuk pemilik dan tujuan yang diketahui. Transfer internal dicatat sebagai kejadian yang menghubungkan dua aset; ia tidak otomatis menjadi pendapatan baru.

`AssessmentContext` memuat tepat satu subjek, profil dan periode. Ia menunjuk versi fakta masukan yang immutable. Konteks boleh menyediakan beberapa aset dan kategori; assessment kewajiban/perhitungan atomik mempunyai satu kategori, satu kelompok basis, dan satu `CategoryPolicy`. Aktivitas klasifikasi belum harus memiliki kategori terpilih: keluaran yang sah dapat berupa beberapa kandidat atau belum terklasifikasi.

`ReasoningRun` adalah satu eksekusi pada context tersebut dengan hash input, ontology, aturan, parameter dan manifest perangkat lunak. Menjalankan ulang data yang sama boleh menghasilkan run baru yang setara; mengubah input, profil, periode atau parameter harus membuat konteks/versi baru. Baseline tidak dimutasi oleh skenario.

Individual `profile_ID_MAIN_v1` beserta instance `CategoryPolicy` merupakan konfigurasi runtime yang dimaterialisasi dari `profile_manifest.json` dan `policy_rule_bindings.json`. Mereka sengaja tidak dihitung sebagai 69 individual vocabulary dalam schema referensi. `demoProfile` pada ABox pengujian adalah profil sintetis yang terpisah. Identitas konfigurasi harus cocok secara persis pada semua binding; ketiadaan instance runtime dari TBox/vocabulary bukan izin membuat profil baru secara otomatis.

Class `ClassificationAssessment`, `ObligationAssessment`, `CalculationAssessment` dan `ScenarioAssessment` menyatakan peran kegiatan empat task. Tidak ada class `WajibPerson` atau properti kewajiban yang melekat global pada orang/aset. `CalculationAssessment` terhubung pada hasil kewajiban yang menjadi dasarnya melalui `basedOnObligation`; konteks, kategori, kelompok dan profil keduanya harus cocok.

## 4. Status yang tidak boleh dicampur

| Dimensi API | Vocabulary RDF | Makna |
|---|---|---|
| `decision_status` | `DecisionStatus`: `decisionEstablished`, `decisionNotEstablished`, `decisionUndetermined` | Putusan kewajiban dalam scope tertentu. |
| `input_status` | `InputStatus`: `inputValid`, `inputIncomplete`, `inputInvalid` | Kualitas fakta yang diberikan. |
| `readiness` | `ReadinessStatus`: `readinessExecutable`, `readinessReviewRequired`, `readinessUnsupported` | Dukungan metode untuk kasus tersebut. |
| `execution_status` | `ExecutionStatus`: `executionSuccess`, `executionFailed`, `executionNotRun` | Apakah komputasi dijalankan dan selesai. |
| `completeness` | `CompletenessStatus`: `completenessComplete`, `completenessPartial` | Cakupan laporan terhadap permintaan. |
| `coverage_status` | `CoverageStatus` | Bukti perusahaan mencakup kewajiban saham yang sama, atau belum terverifikasi/tidak berlaku. |
| `classification.status` | `ClassificationStatus` | `UNIQUE`, `AMBIGUOUS` atau `UNCLASSIFIED`. |

`CriterionStatus` mempunyai `met`, `notMet`, `notRequired`, `unknown`, serta `criterionConflict` untuk bukti yang bertentangan. `notRequired` adalah pengecualian positif berdasarkan profil. `unknown` tidak berarti gagal. Konflik mengaktifkan blocker dan tidak dapat memenuhi aturan keputusan final. Referral legal adalah objek `LegalReferral` dan reason code, bukan salah satu nilai kewajiban.

**Blocker berlaku per task dan per assessment.** `blockingIssueCount` dan `allDataValid` pada `ObligationAssessment` hanya menghitung isu yang menghalangi T2; nilai pada `CalculationAssessment` hanya menghitung isu yang menghalangi T3. Registry isu memakai `blocks_tasks` untuk menentukan dampaknya. Kekurangan tarif uang fitrah yang hanya dibutuhkan untuk konversi nominal T3 tidak boleh membatalkan kewajiban T2 yang telah terbukti secara independen melalui fakta jiwa, waktu, tanggungan dan surplus fisik. Dalam kasus itu keluaran dapat tetap `decision_status=ESTABLISHED`, dengan `readiness=REVIEW_REQUIRED` untuk perhitungan yang diminta dan tanpa nominal final. Gunakan `UNDETERMINED` bila isu benar-benar menghalangi T2. Jika tarif yang hilang juga diperlukan untuk membuktikan kecukupan surplus pada kasus tertentu, isu tersebut memang harus mencantumkan T2 sebagai task yang diblokir. Klasifikasi dampak mengikuti kebutuhan data kasus, bukan label parameter saja.

Jangan menanam `unknown`, `undetermined` atau `notEstablished` sebagai status awal di graph lalu menambahkan `met/established` pada objek yang sama. SWRL bersifat monotonic dalam kontrak ini: penambahan status tidak menghapus status lama. Evaluasi yang belum selesai mula-mula belum memiliki status keputusan; status unresolved baru ditetapkan pada snapshot keluaran setelah tahap inferensi selesai. Jika dua status yang saling bertentangan muncul, hentikan publikasi dan laporkan kesalahan, jangan memilih salah satunya berdasarkan urutan.

## 5. Pemakaian konstruksi OWL yang memang diperlukan

| Konstruksi | Penggunaan nyata |
|---|---|
| Hierarki class dan disjointness | Emas adalah logam; uang dan peristiwa penghasilan berbeda; fitrah dan maal sebagai kategori utama berbeda. |
| Role transitive | `broaderCategory` menelusuri kategori individu dari gold ke metalGroup lalu maal. |
| Property chain | `usesRule → citesPassage → passageOf` menurunkan sumber yang mendukung satu langkah. Rantai policy evidence juga dipakai. |
| Nominal | Vocabulary status merupakan himpunan individual terkontrol; `met/notRequired` mendefinisikan evaluasi yang dapat diterima. |
| Inverse | `hasSnapshot/snapshotOf`, `hasEvaluation/evaluationOfAssessment`. |
| Qualified cardinality | Satu context memiliki tepat satu subject/profile/period; satu passage menunjuk tepat satu versi sumber. |
| Datatype restriction | Berat tidak negatif, fraksi kemurnian berada pada 0–1, nilai uang menggunakan decimal. |

Batas global OWL 2 DL wajib diperiksa pada import closure. `broaderCategory` dan `hasEvidenceSource` merupakan property non-simple; jangan memakai keduanya pada cardinality, functional, asymmetric, irreflexive atau self restrictions yang mensyaratkan property simple. Domain/range adalah implikasi tipe, sehingga dua domain terpisah bermakna irisan, bukan pilihan; bila perlu alternatif gunakan union secara eksplisit. [T01 §11]

OWL tidak menggunakan unique-name assumption. Dua IRI berbeda dapat merujuk objek yang sama; `DifferentIndividuals` dipakai untuk kode vocabulary yang memang berbeda. Untuk ID kasus, gunakan validasi uniqueness dan provenance; jangan mencoba menggantikan pengelolaan identitas dengan `owl:sameAs`. Domain/range dan cardinality juga bukan pengganti validasi kelengkapan form. Ketiadaan `contextSubject` dapat tetap konsisten karena model mempunyai saksi yang belum disebutkan. SHACL memeriksa bahwa node yang dibutuhkan benar-benar terdapat pada data kasus. [T01, T02, T04]

## 6. Engine dan pembagian tanggung jawab

Pilihan implementasi: Python/FastAPI sebagai orchestrator, Decimal untuk aritmetika, validator JSON dan SHACL untuk kontrak, worker Java untuk OWLAPI/HermiT, serta worker Java SWRLAPI/Drools untuk subset SWRL yang disepakati. React/TypeScript membaca API; SQLite cukup untuk penyimpanan prototipe akademik. Detail packaging frontend/database bukan alasan mengubah aturan domain.

HermiT dipakai untuk consistency, satisfiability class dan entailment OWL DL. SWRLAPI menyediakan API aturan dan memerlukan implementasi engine; implementasi Drools resminya mencakup OWL 2 RL dan SWRL. Karena itu, hasil engine Drools tidak diperlakukan sebagai pemeriksaan lengkap SROIQ(D). Dokumentasi HermiT juga mencatat keterbatasan kombinasi aturan dengan role kompleks pada implementasi tertentu. [T05, T06, T07]

Worker dipisah agar dependency OWLAPI/HermiT dan SWRLAPI/Drools tidak dipaksakan kompatibel tanpa bukti. Pertukaran menggunakan RDF terstandardisasi atau protokol JSON yang memuat triple bertipe. Sebelum pengembangan penuh, gate M0 wajib membuktikan pembacaan ontology, class entailment, built-in perbandingan Decimal, ekspor inferensi dan dukungan bukti pada versi library yang dipilih. Manifest versi baru dianggap terkunci setelah tes itu lulus. Versi engine pada smoke test paket ini hanya membuktikan feasibility terbatas, bukan versi produksi yang diwajibkan.

### Urutan eksekusi yang ditetapkan

1. Validasi schema JSON, ID, tipe, unit, waktu, profile dan scope. Field turunan seperti `allDataValid`, `basisComplete`, `criterionSetKey` dan `requiredCriteriaClosed` tidak boleh diterima dari form pengguna.
2. Bentuk graph fakta bernama. Jalankan OWL untuk hierarki/tipe/inverse yang diperlukan. Semua instance baru, context dan slot evaluasi dibuat orchestrator, bukan existential head SWRL.
3. Jalankan kelompok SWRL klasifikasi pada `ClassificationResult`. Simpan semua kandidat; resolusi kategori memeriksa fakta aktivitas, tujuan dan dukungan policy. Kategori ambigu tidak dipilih dengan aturan “ambil kandidat pertama”.
4. Pilih policy yang cocok dan kelompokkan basis secara tertutup. Backend menghitung jumlah komponen, agregasi, nilai nisab yang dinormalisasi, interval temporal serta blocker untuk task assessment yang sedang dinilai. Blocker T3 tidak diwariskan sebagai blocker T2 kecuali isu yang sama memang mencantumkan T2 pada `blocks_tasks`. Setiap operasi mencatat input dan rumus. Backend belum menetapkan keputusan kewajiban.
5. Jalankan SWRL evaluasi kriteria dan pemilihan kadar yang terbatas. Contohnya, perbandingan `basis >= threshold` menghasilkan `nisab met`; `basis < threshold` menghasilkan `notMet`. Hasil periode yang dihitung melalui kalender dipetakan ke kriteria haul.
6. Jalankan OWL pada hasil kriteria untuk memperoleh `AcceptableCriterionEvaluation` dan `FailedCriterionEvaluation`. Ekspor hasil yang diperlukan ke working graph SWRL berikutnya.
7. Jalankan SWRL keputusan. Empat kombinasi kriteria positif mencakup 14 cabang kebijakan; satu rule kegagalan mencari kriteria wajib yang secara eksplisit gagal. Hash daftar kriteria diperiksa, tetapi masing-masing status `met` tetap harus muncul sebagai premis; hash bukan pengganti reasoning.
8. Jalankan perhitungan Decimal/paket ternak hanya bila hasil T2, parameter, metode dan gate relevan mengizinkan. Hasil ditulis sebagai `CalculationResult` beserta satuan. Cakupan perusahaan ditangani sebagai dimensi tersendiri.
9. Bentuk bukti dan jalankan pemeriksaan OWL akhir serta SHACL output. Query SPARQL membaca graph asserted+inferred yang telah dipilih, bukan mengasumsikan query engine selalu melakukan entailment.
10. Bekukan run. Skenario mengulang urutan pada context baru; tidak menghapus/menambah fakta untuk mengubah baseline secara diam-diam.

Alur ini adalah DAG bertahap yang dibatasi oleh kontrak. Fakta keputusan/perhitungan tidak menjadi input ke klasifikasi yang sudah selesai pada run yang sama. Tidak ada klaim bahwa menjalankan dua engine tersebut otomatis memberikan seluruh konsekuensi dari sembarang gabungan OWL+SWRL. Jika aturan baru melanggar dependency tahap, ubah dependency manifest dan tesnya sebelum diaktifkan.

## 7. Aturan SWRL dan kontrol yang ditahan

`rule_layer_map.json` memetakan seluruh 141 ID logika lama ke satu lapisan utama serta predikat kanonik. `swrl_rule_spec.json` dan `swrl_rules_complete.txt` menyediakan aturan konkret dan hasil compiler kombinasi kriteria. Definisi mempunyai ID/versi; alias logika lama tetap ditelusuri meskipun memakai implementasi bersama.

Aturan dibatasi pada named individuals dalam run tervalidasi, head variable yang telah terikat pada body, atom positif, dan built-in pembanding yang diuji. Tidak ada pemanggilan web dari rule, negation-as-failure, pembuatan orang/aset baru, atau penjumlahan tak terbatas. Pembatasan operasional ini tidak boleh dijelaskan seolah menambahkan class OWL `NamedEntity` saja membuktikan DL-safety formal untuk aturan sembarang. [T03, T07]

Label lama `Tahan` sering menandai kondisi yang harus menghasilkan review. **Guard tersebut harus diimplementasikan.** Yang ditahan adalah formula/putusan yang tidak didukung, bukan deteksi ketidakpastian. Jika seluruh rule “tahan” dimatikan, kasus justru dapat lolos ke perhitungan normal. Perbedaan pendapat yang sudah mempunyai standar utama terdokumentasi juga tidak otomatis memblokir semua kasus; blocker dipakai hanya bila metode yang diperlukan belum terselesaikan atau fakta berada di luar scope yang didukung.

SWRL dan kode perhitungan tidak boleh menjadi dua versi hukum yang bersaing. Registry aturan menjadi sumber makna tunggal; implementasi aritmetika menggunakan formula-ID, parameter dan scope yang sama. Tes parity membandingkan output antar adapter untuk fixture yang sama. Perubahan formula atau kebijakan wajib mengubah versi semantik dan hasil expected case yang terdampak.

## 8. Bukti reasoning

PROV-O memberi vocabulary untuk merepresentasikan asal-usul dan aktivitas, tetapi tidak mengumpulkan log eksekusi secara otomatis. [T08] Implementasi proyek memakai `ReasoningStep`, `FactAssertion`, `KnowledgeRule`, `CategoryPolicy`, `ZakatParameter`, `SourcePassage` dan `KnowledgeSource` sebagai struktur penjelasan. Setiap hasil harus menunjukkan fakta relevan, nilai yang dibandingkan, aturan/policy aktual, hasil antara, versi dan bagian sumber.

| `stepKind` | Bukti yang disyaratkan | Klaim yang dilarang |
|---|---|---|
| `RULE_FIRING` | Event engine nyata dengan rule ID dan binding yang tercatat | Menamai daftar rule potensial sebagai log firing. |
| `SWRL_SUPPORT_WITNESS` | Grounding body benar pada run yang sama dan head benar-benar terdapat/terentail pada hasilnya | Mengaku urutan firing atau proses internal engine diketahui. |
| `OWL_ENTAILMENT` | Aksioma pendukung/justification atau pemeriksaan entailment yang direproduksi | Mengutip label class tanpa alasan entailment. |
| `CALCULATION` | Operand, rumus-ID, Decimal result, pembulatan dan unit aktual | Menghasilkan alasan dari nominal akhir tanpa operasi yang tercatat. |
| `VALIDATION` | Constraint-ID, path/node, hasil dan koreksi yang diminta | Menyebut tidak wajib hanya karena form tidak lengkap. |

Jika dukungan yang diperlukan tidak dapat diperoleh, keluarkan `TRACE_INCOMPLETE`; jangan membuat fakta, kutipan, nomor pasal atau bindings. Source passage untuk policy yang benar-benar dipilih ikut ditampilkan; seluruh sumber dari alternatif tidak ditempel sebagai bukti keputusan utama. Anotasi ontology yang menyimpan URL bukan bukti bahwa rule telah dipakai.

## 9. SPARQL, SHACL dan penyimpanan

SPARQL digunakan untuk retrieval hasil, audit sumber kosong, pemeriksaan orphan ID, relasi kelompok/transfer, dan perbandingan skenario. `FILTER NOT EXISTS` boleh digunakan pada audit data tertutup, tetapi bukan pengganti negasi logis dalam OWL. Query harus menyebut graph/run yang sedang dibaca. Agregasi SPARQL boleh untuk laporan teknis yang unit/scope-nya telah cocok; perhitungan hukum utama tetap mengikuti evaluator yang teruji. [T09]

JSON masukan asli yang immutable adalah sumber fakta pengguna. RDF adalah proyeksi deterministiknya; perubahan manual graph hasil tidak menulis balik fakta pengguna. Simpan asserted, inferred, validation dan provenance secara terpisah dengan run ID. Harga/standar di registry tidak diubah retroaktif; run lama tetap mengacu pada versi lamanya. Penghapusan data pribadi mengikuti kebijakan produk dan tidak mengharuskan membuat sumber agama menjadi data pribadi.

Shape output wajib memeriksa context yang sama, cardinality data eksplisit, enum status, unit nominal, versi parameter, tepat satu kebijakan kategori, satu evaluasi per kriteria/run, bukti untuk hasil dan tidak adanya dua keputusan bertentangan. Shape input tidak memaksa semua field setiap modul muncul: ia mengikuti cabang metode yang relevan.

## 10. Kriteria penerimaan teknis

Gate implementasi berikut terpisah; keberhasilan satu tidak membuktikan yang lain:

1. **Parse:** semua RDF/OWL/query/rule berhasil diparse dengan tool yang dilaporkan.
2. **OWL 2 DL profile:** seluruh core import closure lolos pemeriksaan OWLAPI, tanpa mengabaikan datatype atau aksioma bermasalah. Berkas SWRL diperiksa sebagai lapisan terpisah.
3. **Consistency dan class satisfiability:** core+fixtures konsisten; tidak ada class bernama yang tidak dapat memiliki instance secara tak sengaja.
4. **Entailment positif dan negatif:** class, inverse, nominal, property chain dan kategori menghasilkan konsekuensi yang diharapkan; kasus lawan tidak menghasilkan konsekuensi itu.
5. **SWRL:** seluruh aturan konkret dapat diparse dan subset fixture aktual dijalankan; built-in Decimal dan constant typing diuji. Spesifikasi teks saja bukan PASS.
6. **Kasus batas dan input kurang:** tepat nisab, sedikit di bawah, data unknown, konflik ID, parameter salah wilayah/tanggal, serta dua status bertentangan ditangani sesuai kontrak.
7. **Ablation:** menghapus rule klasifikasi yang relevan harus menghilangkan kategori turunannya; menghapus rule nisab harus menahan keputusan; menghapus aksioma acceptable criterion harus memengaruhi jalur yang mengandalkannya pada worker bridge minimal. Hasil tidak boleh tetap sama karena Python sudah menetapkan seluruh keputusan sebelumnya.
8. **Isolation:** dua profil atau skenario pada aset yang sama tidak saling menambah kandidat, status atau nilai. Mengubah harga skenario tidak mengubah baseline.
9. **Trace:** setiap hasil terbit mempunyai dukungan yang diverifikasi dan locator sumber. Kasus dukungan sengaja dihapus harus gagal gate, bukan kembali ke bibliografi generik.
10. **Protégé parity:** berkas yang sama dapat dibuka dengan import lokal dan menghasilkan entailment OWL yang sejalan dengan worker. Operasi GUI ini tetap memerlukan pemeriksaan aktual pada instalasi yang dipakai mahasiswa.

`ontology_validation_report.json` membedakan apa yang benar-benar telah dijalankan pada paket desain ini dari gate yang masih NOT_RUN. Smoke test struktural tidak memvalidasi seluruh pengetahuan zakat, ketepatan semua sumber, SWRLAPI/Drools, atau kesiapan publik.

## Referensi teknis

- **T01** W3C, [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/), terutama §8–11.
- **T02** W3C, [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/), §1, §2.3–2.5.
- **T03** W3C Member Submission, [SWRL](https://www.w3.org/submissions/SWRL/), §2, §7–8.
- **T04** W3C, [SHACL](https://www.w3.org/TR/shacl/), §3–4.
- **T05** Protégé Project, [SWRLAPI](https://github.com/protegeproject/swrlapi), README Getting Started.
- **T06** Protégé Project, [SWRLAPI Drools Engine](https://github.com/protegeproject/swrlapi-drools-engine), README.
- **T07** Glimm et al., [HermiT: An OWL 2 Reasoner](https://www.cs.ox.ac.uk/boris.motik/pubs/ghmsw14HermiT.pdf), khususnya §5.1.
- **T08** W3C, [PROV-O](https://www.w3.org/TR/prov-o/), §3–4.
- **T09** W3C, [SPARQL 1.1 Query](https://www.w3.org/TR/sparql11-query/), query forms, datasets dan negation.
