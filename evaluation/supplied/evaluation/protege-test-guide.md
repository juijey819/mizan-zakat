# Menguji inferensi pertanian di Protégé 5.2.0

Gunakan **zakat-integrated-test.owl** untuk membuktikan inferensi. Untuk memeriksa basis pengetahuan tanpa data kasus, buka **zakat-integrated.owl** secara terpisah. Kedua dokumen memakai ontology IRI dan version IRI yang sama agar salinan uji tetap mewakili rilis yang sama. Tutup sesi pertama sebelum membuka yang lain. Tidak ada impor yang perlu dicari.

## 1. Siapkan sesi lokal

1. Ekstrak paket ke direktori kerja. Buka salinan file dari direktori tersebut. Protégé dapat membuat katalog lokal secara otomatis.
2. Gunakan Protégé Desktop 5.2.0 dan Java 8. Periksa log awal untuk versi Java, OWL API dan baris `Plugin: Pellet Reasoner Plug-in (2.2.0)`. Versi yang diuji adalah distribusi Linux x64 dengan Java 1.8.0_40-b26. Ini perangkat lunak lama. Gunakan lingkungan uji terisolasi untuk berkas tepercaya.
3. Bila Pellet belum tersedia, tutup Protégé. Tempatkan JAR [Pellet Plugin dari Complexible](https://raw.githubusercontent.com/Complexible/pellet/master/protege/plugin/com.clarkparsia.protege.plugin.pellet.jar) di folder `plugins` pada instalasi [Protégé 5.2.0](https://github.com/protegeproject/protege-distribution/releases/tag/v5.2.0). Pastikan hanya ada satu versi plugin tersebut. Cocokkan SHA-256 dengan `eece39453d69ee12c23bb463882dff72471869a7bcb6374f89d992b82d044f25`. Jalankan kembali dan periksa menu **Reasoner**.
4. Sesi uji menggunakan heap maksimum 1.600 MiB (`-Xmx1600M`). Bila muncul kesalahan kehabisan memori, sesuaikan argumen tersebut pada launcher yang digunakan. Tidak perlu memasang SWRLTab untuk menjalankan Pellet.

## 2. Periksa sebelum menyalakan Pellet

1. Pilih **File → Open** dan buka file uji. Pastikan **Active Ontology** menampilkan 1.320 individu. Jika muncul 1.305, Anda membuka file utama.
2. Pada **Individuals by class**, pilih kelas `ZakatAssessment` atau cari nama lengkap assessment melalui pencarian. Pilih individu yang namanya berakhir dengan `_001`, bukan individu panen dengan akhiran `_HARVEST`.
3. Periksa **Property assertions**. Ada `assessmentHarvest`, `assessmentContext`, `selectedCategoryPolicy` dan `allDataValid = true`. Tidak ada fakta awal `applicableRate`. Ikuti tautan panen untuk melihat `hasIrrigationMethod`. Pada kasus negatif properti itu sengaja kosong.
4. Periksa `policy_AGR_PMA_PADDY_EXPLICIT_IRRIGATION_agriculture_v1`. Kebijakan mengizinkan `R035_v1` dan `R036_v1`, yang keduanya mempunyai `ruleEnabled = true`. Kebijakan menggunakan P10 dan P11 bertipe `RateParameter`. Peran parameter berupa literal teks `rate_rainFed` dan `rate_costIrrigation`.

## 3. Jalankan dan bandingkan

Pilih **Reasoner → Pellet** lalu **Reasoner → Start reasoner**. Tunggu sampai status **Reasoner active**. Aktifkan **Show Inferences** di kanan bawah. Pilih setiap assessment lagi. Periksa baris kuning pada **Property assertions → Object property assertions**.

| Assessment | Metode pada panen | Nilai inferred yang diterima |
|---|---|---|
| CASE_AGR_RAINFED_001 | rainFed | Hanya P10, berlabel Kadar tadah hujan |
| CASE_AGR_COSTIRRIGATION_001 | costIrrigation | Hanya P11, berlabel Kadar irigasi/perawatan |
| CASE_AGR_UNKNOWN_001 | Tidak diisi | Tidak ada applicableRate |

Klik individu parameter untuk memeriksa IRI yang berakhir dengan `#P10` atau `#P11`. Protégé dapat menampilkan label Indonesia sebagai pengganti potongan IRI. Jika hasil muncul sebelum reasoner aktif, periksa apakah Anda membuka salinan yang pernah diekspor bersama inferred axioms. Jika kedua parameter muncul pada satu kasus, periksa tautan panen dan jumlah metode pada panen tersebut. Status konsisten saja tidak membuktikan hasil tabel.

**Uji ulang.** Hentikan reasoner, tutup tanpa menyimpan hasil inferensi, lalu buka kembali salinan bersih. Di tab **DL Query**, bila menggunakan tampilan nama singkat IRI, coba `applicableRate value P10` dan `applicableRate value P11` dengan opsi **Instances**. Bila memakai label, gunakan pelengkapan otomatis untuk memilih nama parameter. Langkah DL Query ini opsional. Bukti otomatis menggunakan pembacaan langsung OWLReasoner dan tampilan individu.

## 4. Batas interpretasi

Kasus negatif menguji ketiadaan kesimpulan pada fakta yang tersedia. OWL menggunakan asumsi dunia terbuka. Jangan gunakan `unknown` sebagai nilai metode karena individu itu adalah `CriterionStatus`. Jangan mengisi pengairan campuran untuk mewakili pengairan yang tidak diketahui. Semua kasus sengaja memakai `allDataValid = true` agar hanya fakta metode yang membedakan pengujian. Nilai ini merupakan fakta pengujian lapisan SWRL, tanpa mengesahkan kelengkapan masukan aplikasi atau kewajiban membayar zakat.

Untuk memeriksa bukti, cari individu `SW_R035` atau `SW_R036`, lalu ikuti `citesPassage` dan `passageOf`. Periksa `parameterEvidence` pada P10 dan P11. Di RDF/XML, periksa `kb:knowledgeRuleReference` di dalam simpul `swrl:Imp`. Simpan hasil penyuntingan di berkas baru jika diperlukan. Ekspor ulang dari editor lama perlu diaudit kembali untuk memastikan anotasi khusus tetap menempel pada rule.
