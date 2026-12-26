---
title: "Zakat Expert System"
subtitle: "Baseline pengetahuan, ontology, reasoning, dan sistem informasi — handoff 1.0"
author: "Proyek Knowledge-Based Reasoning • ahaf co"
date: "13 Desember 2026"
lang: id-ID
toc-title: "Daftar isi"
---

# Ringkasan keputusan dan cara menggunakan paket

Tujuan dokumen ini adalah menghilangkan keputusan desain yang masih harus ditebak ketika implementasi dimulai. Empat task dipertahankan: klasifikasi, asesmen kewajiban, perhitungan/asesmen, dan multi-aset/skenario. Sistem menggunakan standar operasional proyek berbasis ketentuan Indonesia dengan sumber dan perbedaan pendapat yang eksplisit.

Dokumen ini merupakan baseline spesifikasi. Ia dilengkapi ontology referensi yang sudah diuji secara struktural, kontrak data, spesifikasi aturan, sumber primer, dan perangkat pemeriksaan. Ia belum merupakan aplikasi yang selesai atau hasil verifikasi ahli. Keputusan engineering dan interpretasi operasional ditandai; sumber agama, regulasi, pedoman lembaga, dan penelitian teknis mempunyai fungsi yang berbeda.

Bagian awal menjelaskan tujuan dan kompetensi expert; bagian pengetahuan memberi SOP sebelas modul; bagian ontology menjelaskan representasi dan engine; bagian produk menjelaskan fakta yang diminta dan hasil untuk pengguna. Bagian sumber, implementasi, dan evaluasi menentukan bukti yang harus disediakan Codex. Katalog lengkap berada pada workbook dan JSON; tidak perlu menyalin nama class dari PDF secara manual.

## Isi yang sudah konkret

| Komponen | Jumlah dan makna |
|---|---|
| Class | 146; 56 langsung di bawah owl:Thing, sisanya mempunyai parent yang lebih khusus |
| Object property | 132 |
| Data property | 138 |
| Annotation property | 5 |
| Individual kosakata tetap | 69; instance profil, aturan, kasus dan parameter runtime dihitung terpisah |
| Logika asal yang dipetakan | 141 ID; bukan semuanya SWRL |
| SWRL konkret | 33 spesifikasi: 28 langsung, 4 konjungsi syarat, 1 kegagalan eksplisit |
| Kebijakan dan syarat | 21 keputusan; 14 cabang operasional; 8 tipe kriteria |
| Parameter | 41 record bertipe, berversi, dan berbatas scope |
| Ternak | 33 record; yang aktif, interpretatif, dan tertahan dibedakan |
| Input | 75 field asal + 4 pertanyaan kondisional tambahan; tidak ditampilkan sekaligus |
| Pengujian yang direncanakan | 21 competency questions; 71 acceptance specifications; 114 kasus legacy |
| Gap | 23 record dengan perilaku sistem; tidak semuanya tertutup secara keilmuan |
| Sumber | 83 record registry, termasuk alias/teknis; 5 dokumen primer diarsipkan |
| SPARQL | 6 query kanonik dengan guard context |

Jumlah tersebut dihitung dari artefak akhir. Jumlah rule tidak dipakai sebagai ukuran tunggal kedalaman. Sebuah rule generik dapat berlaku pada banyak cabang tanpa menggandakan teks; kalkulasi, validasi dan kalender yang ditempatkan pada lapisan lain tetap mempunyai ID dan kontrak yang dapat diuji.

## Aliran kerja sistem

![Aliran reasoning dan hasil pada satu konteks asesmen. Jalur data kurang dan metode tertahan berbeda dari putusan tidak wajib.](architecture.png)

## Contoh kasus untuk memahami empat task

Fixture sintetis yang disertakan mempunyai seorang subjek Muslim, hak atas seluruh satu hasil panen gabah 653 kg, pengairan alami, kepemilikan dan sumber yang dinyatakan sah, kelompok lengkap, serta unit yang sudah cocok dengan acuan. Identitas profil fixture dipisahkan dari default publik.

T1 menghasilkan kandidat pertanian. T2 menilai kriteria yang berlaku dan tidak memaksakan haul. Untuk batas tepat 653 kg, profil proyek memilih arti minimum dari Pasal 1 angka 6 dan Pasal 14(1); perbedaan kata “melebihi” pada Pasal 14(3) tetap dicatat sebagai interpretasi operasional. T3 memakai kadar 10% pada cabang ini sehingga expected amount = 65,3 kg. Waktu panen dirujuk ke Pasal 15, bukan keliru ditautkan ke Pasal 14. T4 membuat konteks baru dengan 652 kg; dengan kelompok yang tetap lengkap dan parameter sama, expected decision menjadi tidak memenuhi nisab. Laporan perbandingan menyebut fakta yang berubah dan alasan perubahan hasil.

Contoh ini adalah **expected-output fixture**, bukan klaim mesin zakat sudah menghasilkan angka tersebut. File contoh menyimpan NOT_RUN. Kebenaran schema dan penghitungan manual tidak menggantikan eksekusi T1–T4 pada engine.

## Tiga batas kesiapan

1. **Spesifikasi:** makna, kontrak, sumber, batas dan pengujian ditetapkan dalam paket ini.
2. **Implementasi akademik:** Codex masih harus mengeksekusi seluruh lapisan, menjalankan kasus bisnis, membuat UI dan menyediakan reproduksi M0–M5.
3. **Layanan publik:** M6 menambahkan review ahli pada cakupan aktif, pemeliharaan sumber, keamanan dan pengelolaan operasional. Label publik tidak diperoleh hanya karena prototype berjalan.



# Zakat Expert System — baseline spesifikasi implementasi 1.0

Tanggal penyusunan: 13 Desember 2026, Asia/Jakarta. Pemilik proyek: ahaf co. Tujuan: proyek kuliah Knowledge-Based Reasoning yang dapat dikembangkan menjadi layanan masyarakat. Dokumen ini menetapkan kontrak implementasi, bukan sertifikat kebenaran fikih atau laporan aplikasi yang sudah berjalan.

## Keputusan utama dan batas janji

Baseline ini mengubah inventory pengetahuan menjadi keputusan implementasi yang dapat diperiksa. Codex harus menerima kontrak fakta, model semantik, pembagian kerja mesin reasoning, status keputusan, batas otomatisasi, bukti sumber, dan uji penerimaan yang jelas. Janji bahwa pengembangan tidak akan memerlukan revisi sama sekali tidak dapat dipertahankan: pengujian kompatibilitas mesin, kontradiksi yang muncul dari data, atau perubahan sumber dapat menuntut perbaikan. Sasaran yang dipakai adalah menghilangkan keputusan domain yang harus ditebak programmer, serta membuat perubahan yang diperlukan dapat dilacak.

Ada tiga tingkat penyelesaian yang harus selalu dibedakan:

1. **Spesifikasi lengkap untuk perilaku dalam cakupan:** semua jenis masukan mempunyai cara diproses, ditanyakan kembali, atau dirujuk dengan alasan tertentu.
2. **Implementasi teruji:** berkas OWL, aturan, perhitungan, dan aplikasi telah dieksekusi serta memenuhi kasus uji.
3. **Kelayakan layanan publik:** keluaran untuk cakupan yang diluncurkan telah ditelaah ahli, sumber dan parameter dapat dipelihara, serta aplikasi memenuhi pengujian operasional.

Menyelesaikan tingkat pertama tidak membuktikan tingkat kedua atau ketiga. Menetapkan keluaran `REVIEW_REQUIRED` untuk cabang pengetahuan yang belum terselesaikan adalah keputusan perilaku sistem; itu tidak dihitung sebagai penutupan masalah fikihnya.

## Empat task yang tetap

| ID | Task | Kemampuan yang harus diberikan | Bukti penerimaan |
|---|---|---|---|
| T1 | Asset and Income Classification | Menentukan kategori kandidat dari sifat objek, tujuan kepemilikan, jenis aktivitas, dan subjek; meminta fakta pembeda bila ambigu | Fakta mentah menghasilkan klasifikasi beserta alasan; pengguna tidak harus memilih hukum zakat yang benar terlebih dahulu |
| T2 | Zakat Obligation Assessment | Menilai syarat yang relevan pada kategori, profil, kelompok aset, dan periode tertentu | Kriteria terpenuhi, tidak terpenuhi, tidak diperlukan, dan belum diketahui dibedakan; kegagalan eksplisit tidak disamakan dengan data hilang |
| T3 | Zakat Calculation and Assessment | Menyusun basis, nisab, kadar atau paket ternak, lalu menghitung keluaran yang sah dalam cakupan | Angka, unit, formula, parameter, pembulatan, dan sumber dapat direproduksi |
| T4 | Multi-Asset and Scenario Reasoning | Membentuk kelompok yang dibolehkan, mencegah duplikasi basis, memeriksa hubungan antarobjek, serta membandingkan skenario | Tidak ada penggabungan tanpa kebijakan; skenario tidak mencemari kasus awal; perbedaan hasil dijelaskan melalui perubahan fakta atau profil |

Validasi pelaksanaan pembayaran tetap tidak termasuk task. Demikian pula penyaluran kepada mustahik, pemilihan delapan asnaf, payment gateway, kuitansi, akuntansi penerimaan amil, fidyah, waris, dan penetapan kepemilikan sengketa. Informasi cakupan zakat emiten hanya digunakan untuk mencegah pengenaan kembali pada kewajiban saham yang sama, sesuai dasar yang relevan; bukan fitur pemeriksaan sah atau tidaknya pembayaran masyarakat.

## Siapa expert yang direpresentasikan?

Peran yang direpresentasikan adalah **penasihat penilaian zakat yang bekerja dengan pedoman operasional Indonesia yang dinyatakan secara eksplisit**. Sistem bukan pengganti seluruh kewenangan seorang mufti, auditor, pejabat pertanahan, atau amil. Representasi kepakarannya mencakup memilih fakta yang relevan, membedakan kasus serupa, menguji syarat, menentukan basis, menerapkan pengecualian, mengakui kekurangan data, dan memberi alasan bersumber.

| Kompetensi | Pengetahuan yang direpresentasikan | Cara dibuktikan |
|---|---|---|
| Mengidentifikasi objek | Taksonomi, tujuan simpan/jual/pakai, aktivitas usaha, hubungan hak | T1 pada emas simpanan versus stok niaga; uang pribadi versus titipan |
| Menentukan konteks | Subjek ekonomi, periode, wilayah, profil, versi parameter | Kasus sama dengan konteks berbeda tidak berbagi kesimpulan otomatis |
| Menguji kewajiban | Syarat per kategori, nisab, haul, pengecualian | Kasus batas, data tidak diketahui, dan syarat tidak diperlukan |
| Menghitung secara tepat | Basis yang benar, pengurang yang dibolehkan, kadar, tabel, satuan | Oracle kasus yang dapat dihitung manual dan diperiksa sumbernya |
| Menggabungkan secara sah | Keanggotaan kelompok, identitas aset, transfer internal, cakupan emiten | Aset duplikat tidak menggandakan kewajiban; arus pendapatan tidak otomatis menghapus zakat stok tabungan |
| Mengelola perbedaan | Profil utama dan alternatif, sumber berbeda, konflik material | Tidak mengambil nisab dari satu profil dan basis dari profil lain secara diam-diam |
| Menjelaskan keputusan | Fakta → kriteria/aturan → hasil → bagian sumber | Penjelasan yang disajikan sesuai bukti inferensi atau perhitungan yang benar-benar tersedia |
| Mengetahui batas | Data kurang, hak ambigu, kebijakan belum tersedia | Pertanyaan lanjutan atau rujukan yang spesifik; nominal final tidak diciptakan |

Wawancara ahli tidak menjadi prasyarat penyusunan atau implementasi prototype akademik ini. Ketika dosen menilai prototype layak diteruskan, penelaahan ahli dapat memeriksa matriks kasus, aturan, sumber, dan batas otomatisasi yang sudah konkret.

## Cakupan pengetahuan

Taksonomi hukum menggunakan fitrah dan sembilan kelompok zakat maal sebagaimana struktur regulasi Indonesia. Implementasi memisahkan peternakan dan perikanan karena input serta pola perhitungannya berbeda. Dengan demikian terdapat sebelas modul domain spesifik: FIT, MET, MON, TRD, AGR, LIV, FSH, MIN, IND, INC, dan RIK; GEN dan XAS merupakan pengetahuan lintas modul. Rujukan taksonomi: UU 23/2011 Pasal 4 dan PMA 52/2014.

Setiap modul mempunyai tiga lapisan cakupan: identifikasi kategori; penilaian/hitungan pada kasus yang telah didefinisikan; dan penanganan cabang yang belum dapat diputuskan. Daftar seluruh kategori tidak boleh dipakai sebagai klaim bahwa seluruh kemungkinan kasus fikih telah otomatis diselesaikan. Batas per cabang terdapat pada keputusan pengetahuan dan register gap.

**Kriteria luas cakupan:** setiap modul mempunyai jalur T1–T3 dan sedikitnya satu skenario relevan T4 atau alasan khusus mengapa hasilnya harus ditahan. **Kriteria kedalaman:** satu perubahan fakta penting dapat mengubah klasifikasi, syarat yang diminta, status, atau jumlah dengan alasan yang terlacak. Menambah sinonim kelas atau menggandakan rules tanpa memperluas kemampuan tersebut tidak menambah kedalaman.

## Standar utama, sumber, dan perbedaan pendapat

Profil utama diberi nama sebagai **profil operasional proyek berbasis pedoman Indonesia**, bukan “seluruh ulama sepakat” atau “resmi disahkan BAZNAS”. PMA 52/2014 dibaca bersama perubahan PMA 69/2015 dan PMA 31/2019. Ketentuan BAZNAS yang spesifik periode dan fatwa MUI yang spesifik objek menjadi keputusan per lingkup, dengan konflik yang tetap terlihat. Pemilihan default adalah keputusan proyek yang harus dapat ditelusuri, bukan klaim bahwa peraturan negara menghapus seluruh perbedaan fikih.

Setiap pengetahuan mempunyai jenis: ketentuan eksplisit; interpretasi operasional; derivasi teknis; atau pendapat alternatif. Sumber dibedakan menjadi ayat/hadis sebagai dasar keilmuan, fatwa/ketentuan operasional untuk rincian kasus, peraturan/keputusan untuk lingkup Indonesia, dan penelitian teknis untuk desain/metode evaluasi. Sebuah paper informatika tidak menetapkan kadar zakat; ayat tentang kewajiban zakat tidak dengan sendirinya menjadi sumber semua angka dalam kalkulasi modern.

Urutan pemilihan parameter: cocok jenis objek → cocok profil dan metode basis → cocok tanggal berlaku serta periode penilaian → cocok wilayah/lembaga → cocok unit dan spesifikasi komoditas → versi yang diterbitkan untuk lingkup itu. Lebih dari satu kandidat yang masih sama kuat menimbulkan konflik, bukan pemilihan baris pertama. Tidak ada parameter cocok berarti masukan referensi belum tersedia, bukan angka nol.

## Keputusan representasi yang dibakukan

1. Subjek ekonomi dibedakan dari pengguna aplikasi. Amil atau wali dapat mengoperasikan sistem untuk subjek lain tanpa menjadi pemilik hartanya.
2. Aset sebagai identitas dibedakan dari keadaan aset pada waktu tertentu. Tujuan kepemilikan dan nilai berada pada snapshot/observasi yang relevan.
3. Klasifikasi dan kewajiban melekat pada konteks asesmen, profil, periode, dan kelompok. Seseorang tidak diberi label global “selalu wajib”; suatu aset tidak diberi label global yang bertentangan ketika tujuan atau profil berubah.
4. Kategori hukum dibedakan dari objeknya. Kelas kategori, individual kosakata kategori, dan aset emas adalah jenis entitas yang berbeda; tidak dicampur tanpa desain semantik eksplisit.
5. Syarat wajib dipilih melalui kebijakan kategori yang terkait profil. `haul` tidak dipaksakan pada seluruh zakat.
6. Data tidak diketahui disimpan sebagai tidak diketahui. Tidak adanya triple tidak berarti syarat salah. Identitas lokal yang berbeda juga tidak otomatis berarti dua individu berbeda dalam OWL; validasi identitas dan pernyataan perbedaan yang diperlukan harus eksplisit.
7. Nilai uang/berat dihitung dengan desimal dan unit eksplisit. Persentase disimpan sebagai rasio, misalnya 0.025. Angka tampilan lokal tidak menjadi format API.
8. Harga, nisab rupiah, kalender, dan tarif fitrah lokal adalah data referensi berversi, bukan konstanta yang ditanam di kode tampilan.
9. Bukti, keputusan kebijakan, aksioma, rule, eksekusi, dan hasil mempunyai ID stabil; ID yang hanya terkait topik tidak boleh dilabel sebagai bukti penyebab hasil.
10. Setiap skenario membentuk konteks dan graph kerja baru. Hasil inferensi lama dibuang dari pekerjaan baru, bukan diwariskan sebagai fakta input.

Dasar teknis keputusan 3–6 dan pemisahan validasi: W3C OWL 2 Direct Semantics, OWL 2 Structural Specification, dan SHACL. Rincian serta contoh aksioma ada pada bab arsitektur ontology.

## Perilaku hasil yang tidak boleh ambigu

Status kualitas input, kemampuan otomatisasi, keputusan kewajiban, dan cakupan emiten adalah dimensi berbeda. Contoh: bukti emiten belum lengkap bukan berarti kewajiban saham tidak ada; batas nisab tidak tercapai bukan berarti data rusak; rule belum tersedia bukan berarti zakat nol.

Kelengkapan dinilai pada jalur keputusan yang aktif. Jika total kelompok sudah terbukti lengkap dan di bawah nisab, data histori haul yang tidak memengaruhi kesimpulan itu tidak perlu dipaksakan. Namun, jika satu aset atau sumber pendapatan belum dimasukkan dan dapat membuat ambang terlampaui, sistem tidak boleh mengeluarkan putusan negatif untuk kelompok tersebut.

Hasil dapat parsial. Modul yang dapat diselesaikan tetap ditampilkan, sedangkan modul tertahan menyebut fakta atau kebijakan yang diperlukan. Total keseluruhan tidak disajikan sebagai kewajiban final ketika masih ada scope yang belum terselesaikan, unit berbeda, periode tidak sebanding, atau kemungkinan duplikasi belum selesai. Alternatif profil ditampilkan sebagai hasil pembanding, tidak dijumlahkan dengan hasil utama.

Penjelasan untuk pengguna harus menjawab: apa objeknya, fakta apa yang dipakai, syarat mana yang terpenuhi atau tidak, bagaimana basis dan hasil diperoleh, standar mana yang digunakan, dan apa yang perlu dilakukan jika data belum cukup. Teks pengguna memakai bahasa Indonesia. Nama kelas, SWRL, dan error internal tersedia di rincian teknis untuk dosen/pengembang, bukan memenuhi layar konsultasi masyarakat.

## Mengapa ini mempunyai fungsi expert system

Informasi umum seperti “tarif kategori tertentu” memang mudah dicari. Nilai sistem ada pada pengaitan fakta sebuah kasus dengan beberapa ketentuan sekaligus: menentukan kategori sebelum menghitung, mengelompokkan aset yang tepat, membedakan pemilik dan penanggung nafkah, memeriksa kecocokan parameter, menjaga hubungan pendapatan dengan tabungan, serta menjelaskan perubahan hasil ketika fakta berubah. Kemampuan tersebut harus dibuktikan dengan kasus, bukan dengan klaim promosi.

Prototype akan dinilai gagal sebagai KBR apabila keputusan substansial seluruhnya ditulis sebagai percabangan tersembunyi di aplikasi dan ontology hanya menyimpan label hasil. Uji penerimaan harus menunjukkan kontribusi aksioma dan aturan: penghilangan aturan klasifikasi yang relevan mengubah inferensi yang diharapkan; penghilangan kriteria kebijakan menghalangi atau mengubah asesmen; dan pengembalian aturan memulihkan hasil tanpa mengubah kode formula. Uji semacam ini disebut ablation dalam paket pengujian.

## Keputusan yang dapat dilanjutkan tanpa menunggu pengguna

Codex boleh memperbaiki kesalahan sintaks, memilih versi patch dependensi yang kompatibel, merapikan kode, menambah tes untuk kegagalan konkret, dan memperbaiki bug sambil menjaga kontrak. Codex harus mencatat perubahan yang memengaruhi makna: basis bruto/neto, nisab, haul, prioritas sumber, status domain yang tadinya tertahan, serta penafsiran alternatif. Jika sumber tidak mendukung keputusan baru, perilaku rujukan yang sudah ditetapkan tetap berlaku. Mengganti makna agar sebuah tes lulus dilarang.

Nomor versi 1.0 adalah versi **baseline spesifikasi**. Label ini tidak berarti aplikasi sudah selesai, semua aturan sudah dapat dieksekusi, hasil telah disetujui ahli, atau boleh langsung dipublikasikan.


# Spesifikasi pengetahuan zakat — baseline implementasi 1.0

Tanggal audit: 13 Desember 2026. Dokumen ini menetapkan bagaimana pengetahuan yang sudah ditemukan diterjemahkan menjadi keputusan sistem. Statusnya **spesifikasi implementasi berbasis sumber dengan batas eksplisit**, belum validasi langsung ahli dan belum hasil uji reasoner.

## Temuan terpenting

Inventory v0.2 sudah mencakup kelompok zakat yang luas, tetapi tidak sama dengan kemampuan memutuskan seluruh variasi kasus. Kekurangan paling berpengaruh adalah sumber yang tampak sejalan ternyata dapat memberi metode berbeda, dan sebagian kondisi yang ditulis sebagai aturan belum mempunyai arti komputasional yang cukup tepat.

Audit ini memperjelas seluruh 141 identitas aturan lama, 20 pilihan kebijakan lama, dan 23 gap lama. Aturan yang dahulu berstatus `Tahan` tetapi menghasilkan `NeedsReview` tetap harus diimplementasikan sebagai kontrol aktif. Menonaktifkannya justru dapat membuat kasus bermasalah lolos ke perhitungan. Sebelas kelompok aturan yang berulang dapat memakai implementasi bersama tanpa kehilangan identitas pengetahuan asal. Jumlah ini merupakan hasil pemeriksaan katalog, bukan target jumlah SWRL.

Dokumen asli SK Ketua BAZNAS 15/2026 sudah ditemukan dan dibaca. Diktum Kesatu sampai Keenam memastikan parameter penghasilan tahunan/bulanan, emas 14 karat, dasar bruto, kadar 2,5%, dan waktu penerimaan. Diktum Kedelapan serta tanggal penetapan menetapkan mulai berlakunya pada **21 Februari 2026**. Karena itu, label periode 2026 harus dipisahkan dari tanggal mulai berlaku; data Januari tidak otomatis boleh diputuskan dengan klaim bahwa keputusan tersebut sudah berlaku saat itu. [KA_SK15_2026]

Sumber institusional tetap harus diperiksa isinya. Artikel ternak BAZNAS `/240` mempunyai salah ketik `2001–300` dan beberapa angka/tabel yang tidak cocok dengan sumber lain. Artikel perikanan `/2017` juga menggunakan beberapa analogi yang berbeda. Keduanya berguna untuk mengenali konflik, tetapi tidak cukup untuk memperbaiki lampiran peraturan atau menetapkan metode baru tanpa keputusan kebijakan yang eksplisit. [S10][S53]

## Profil utama dan fungsi sumber

Label manusia profil proyek: `ID-ACADEMIC-2026-v1`. Identitas RDF kanonisnya `https://example.org/ahaf/zakat#profile_ID_MAIN_v1`; ID eksternal API harus mengikuti registry produk dan dipetakan satu-ke-satu ke IRI ini. Label manusia tidak diperlakukan sebagai profil kedua. Nama ini sengaja tidak mengesankan sertifikasi resmi BAZNAS atau MUI.

Pilihan utama proyek adalah ketentuan kategori yang eksplisit dalam PMA 52/2014, lampiran ternak yang diganti PMA 69/2015, serta perubahan nisab penghasilan oleh PMA 31/2019. Penjelasan khusus MUI dan parameter BAZNAS dipasang pada lingkup yang dinyatakan. Pilihan ini adalah keputusan operasional proyek, bukan pernyataan bahwa peraturan menteri selalu mengesampingkan seluruh pandangan fikih. [S02–S04]

Sumber disimpan menurut fungsinya:

| Fungsi | Isi | Penggunaan |
|---|---|---|
| Dasar umum syariat | Ayat dan hadis tentang kewajiban/objek zakat | Menjelaskan landasan; tidak dipaksa menjadi sumber angka modern yang tidak disebutkan |
| Ketentuan khusus | Pasal regulasi, diktum fatwa, keputusan parameter | Mendukung kondisi dan nilai aturan secara langsung |
| Penjelasan institusi | Pedoman atau artikel resmi | Membantu interpretasi dan menemukan variasi; kualitas artikel tetap diperiksa |
| Kajian penelitian | Paper, tesis, penelitian sistem | Dasar metode representasi/evaluasi; bukan pengganti ketetapan fikih |
| Keputusan implementasi | Deduplikasi, tipe data, pembulatan, status | Dicatat sebagai keputusan teknik, tidak diberi label fatwa |

Setiap sumber memiliki `document_id`, judul, penerbit, tanggal, URL, versi/digest jika diarsipkan, jenis sumber, status akses, dan **lokasi bagian**. Setiap ketentuan memiliki cakupan subjek, objek, waktu, wilayah/lembaga, satuan, serta sumber yang mendukung dan yang berbeda.

Jangan menggabungkan dua profil untuk mengambil ambang yang paling rendah tetapi pengurang yang paling besar. Satu assessment mempunyai satu profil utama yang sudah ditentukan. Perbandingan profil membuat assessment skenario terpisah; hasilnya tidak dijumlahkan.

## Struktur keputusan dan kontrak API kanonis

Empat dimensi hasil harus mengikuti kontrak API proyek:

| Dimensi | Nilai | Arti |
|---|---|---|
| `input_status` | `VALID`, `INCOMPLETE`, `INVALID` | Kecukupan dan konsistensi fakta untuk jalur keputusan yang dipilih |
| `readiness` | `EXECUTABLE`, `REVIEW_REQUIRED`, `UNSUPPORTED` | Ketersediaan metode dan adanya hambatan pengetahuan |
| `decision_status` | `ESTABLISHED`, `NOT_ESTABLISHED`, `UNDETERMINED` | Hasil substantif kewajiban pada assessment tersebut |
| `coverage_status` | Mengikuti enum dalam kontrak API | Apakah hak/periode/objek yang sama telah tercakup pada asesmen lain atau bukti emiten |

`NOT_APPLICABLE` berlaku pada **kriteria yang tidak dipersyaratkan**, misalnya haul untuk pertanian, dan pada `coverage_status` sesuai kontrak API; nilai itu bukan anggota enum `decision_status`. Coverage emiten tidak mengubah pemilik menjadi orang yang secara global tidak wajib zakat.

Beberapa registry audit mempertahankan nama routing internal `ACCEPT`, `NEEDS_INPUT`, `REVIEW_REQUIRED`, `UNSUPPORTED`, `INVALID_INPUT`. Nama itu bukan field tambahan pada API. Pemetaan wajibnya:

| Routing internal | Pemetaan kanonis |
|---|---|
| `ACCEPT` | Jalur/task yang diterima memiliki input valid dan metode executable; status agregat tetap memperhitungkan isu relevan lain. Hasil kewajiban ditentukan oleh reasoning T2. |
| `NEEDS_INPUT` | `input_status=INCOMPLETE` pada data yang diperlukan; `decision_status=UNDETERMINED` hanya jika kekurangan itu menghalangi pembuktian T2. Kekurangan T3 saja tidak menghapus hasil T2 yang independen. |
| `REVIEW_REQUIRED` | `readiness=REVIEW_REQUIRED`; dampak pada `decision_status` mengikuti `blocks_tasks`. Jika hanya T3 tertahan, hasil T2 yang sudah terbukti tetap berlaku. |
| `UNSUPPORTED` | `readiness=UNSUPPORTED` pada cabang terkait; hanya ketidakdukungan yang menghalangi pembuktian T2 membuat kesimpulannya belum dapat ditentukan. |
| `INVALID_INPUT` | Payload akhir yang tidak valid ditolak sesuai kontrak API. Jangan menyimpulkan T2 baru dari fakta invalid; hasil sebelumnya hanya berlaku pada snapshot validnya sendiri. |

**Dampak isu mengikuti `blocks_tasks` dan jalur pembuktian.** Isu yang menghalangi T2 menghasilkan `UNDETERMINED`, kecuali keputusan negatif sudah mempunyai pembuktian cukup yang independen. Isu yang hanya menghalangi T3 tidak menghapus `ESTABLISHED` atau `NOT_ESTABLISHED` yang telah dibuktikan tanpa isu tersebut. Karena itu `ESTABLISHED` dapat berdampingan dengan `readiness=REVIEW_REQUIRED` saat konversi nominal belum tersedia. Angka final tetap memerlukan gate T3 untuk keluaran yang dipilih.

Nominal yang belum dapat ditentukan tidak diisi nol. API meniadakan perhitungan final tersebut: `calculations=[]` bila tidak ada perhitungan lain, atau hanya item `CONDITIONAL_ESTIMATE` yang jelas bersyarat bila estimasi disediakan. `measure.value` tidak boleh `null`; hanya field seperti basis/threshold yang dinyatakan nullable oleh schema boleh memuat `null`. Nol hanya diberikan ketika evaluasi yang sah membuktikan tidak ada kewajiban nominal pada lingkup itu. Basis neto usaha negatif merupakan hasil matematika yang sah dan perlu dijelaskan; jangan menyamakannya dengan input berat emas negatif.

Kegagalan satu syarat yang perlu dapat cukup untuk keputusan negatif terbatas **jika validator menyatakan fakta yang diperlukan untuk jalur pembuktian negatif itu VALID**. Field lain yang memang tidak relevan tidak lagi menjadi pertanyaan wajib pada jalur itu. Namun, “di bawah nisab” tidak dapat dibuktikan dari satu rekening ketika rekening lain yang seharusnya digabung belum diketahui. Input yang masih INCOMPLETE untuk pembuktian T2 tetap menghasilkan UNDETERMINED; input yang kurang hanya untuk T3 mengikuti aturan cakupan task di atas. Keputusan ESTABLISHED harus menunggu seluruh syarat yang diperlukan terpenuhi atau secara eksplisit tidak dipersyaratkan.

## Kriteria per cabang

Daftar yang dapat dipakai pembangkit SWRL berada dalam `category_policy_requirements.json`.

| Cabang | Kriteria yang perlu dipenuhi | Kriteria yang tidak dipersyaratkan pada cabang ini |
|---|---|---|
| Fitrah | Muslim, waktu hidup, tanggung jawab diri/nafkah, surplus | Nisab, haul, kepemilikan harta maal |
| Logam; uang; niaga; ternak yang didukung; tambang; industri | Subjek, milik penuh, halal, nisab, haul | Waktu/nafkah/surplus fitrah |
| Pertanian; perikanan; penghasilan utama PMA/BAZNAS | Subjek, milik penuh, halal, nisab | Haul dan kriteria khusus fitrah |
| Rikaz dengan asal dan hak sudah jelas | Subjek, milik penuh, halal | Nisab, haul, dan kriteria khusus fitrah |

Penghasilan selama setahun adalah periode agregasi, bukan kewajiban menahan setiap gaji selama setahun. Sumber MUI 2024 untuk ekonomi digital mempunyai ketentuan waktu khusus, sehingga tidak boleh diberi semua pengecualian profil penghasilan umum secara diam-diam. [S02][S44]

Validitas parameter, daftar anggota kelompok yang lengkap, dan ketiadaan konflik yang belum terselesaikan merupakan **syarat pelaksanaan algoritme**, bukan syarat agama tambahan. Daftar semua kriteria wajib berlaku untuk pembuktian positif dan perhitungan lengkap. Untuk pembuktian negatif, validator hanya mewajibkan fakta yang diperlukan oleh jalur pembuktian tersebut; contoh kelompok uang lengkap di bawah nisab tidak memerlukan bukti haul untuk membuktikan kegagalan nisab.

## SOP per modul

### FIT — zakat fitrah

**Fakta yang ditanyakan:** daftar jiwa dengan ID lokal, agama pada waktu penilaian yang dilaporkan, fakta lahir/meninggal atau masih hidup, waktu acuan lokal Ramadan/Syawal, hubungan tanggung jawab nafkah, sumber yang tersedia dan kebutuhan pokok malam/hari raya, pilihan satuan, mutu makanan pokok, serta tarif lokal/lembaga jika memilih uang. Tidak meminta pengguna memilih sendiri “wajib”.

**Urutan keputusan:** bentuk assessment setiap jiwa; periksa fakta Muslim dan keberadaan pada batas waktu; bedakan diri sendiri dari tanggungan; hapus duplikasi orang dalam lingkup nafkah yang sama; evaluasi surplus; baru hitung jumlah jiwa yang memenuhi syarat. Hubungan serumah dan hubungan keluarga saja tidak membuktikan nafkah. Kasus sebelum cutoff menghasilkan skenario prospektif dengan syarat tetap hidup sampai cutoff.

**Perhitungan utama:** `n × 2,5 kg` **atau** `n × 3,5 liter`. Jika uang dipilih, `n × tarif yang cocok` atau valuasi makanan yang ditentukan profil. Alternatif MUI adalah `n × 2,7 kg`; tampilkan terpisah. Massa dan volume tersebut adalah pilihan normatif dalam dokumen, bukan hasil pengukuran bahwa semua beras mempunyai densitas sama. [S02 Pasal 30; S40 Kedua 3–6]

**Batas:** jika surplus positif tetapi tidak mencukupi seluruh tanggungan, jangan memilih anggota keluarga berdasarkan `floor(surplus/tarif)`. Keluarkan `REVIEW_REQUIRED` untuk prioritas nafkah. Tarif BAZNAS RI tidak otomatis tarif semua kabupaten. Khusus P30 Rp50.000, dokumen asli dan tanggal berlaku SK14/2026 belum diverifikasi: cabang uang profil utama menahan perhitungan final sampai instrumen lokal/BAZNAS yang cocok benar-benar diverifikasi. Untuk permintaan uang saja, keluarkan `calculations=[]`, atau item `CONDITIONAL_ESTIMATE` yang menyebut asumsi dan dikeluarkan dari total final. Jika jiwa, cutoff, tanggung jawab dan surplus fisik sudah membuktikan T2 secara independen, pertahankan `decision_status=ESTABLISHED` dengan `readiness=REVIEW_REQUIRED` untuk keluaran uang. Jika tarif justru diperlukan untuk membuktikan surplus, isu itu menghalangi T2 dan T3 sehingga T2 masih `UNDETERMINED`. Cabang massa/volume tetap dapat dievaluasi apabila syaratnya sendiri lengkap. Parameter dipilih menurut metode keluaran: P28 untuk massa utama, P29 untuk volume, dan tarif terverifikasi untuk uang; tidak mewajibkan ketiganya aktif bersamaan. P37 hanya untuk alternatif massa MUI yang dipilih secara eksplisit. Tidak ada evaluasi apakah pembayaran yang sudah terjadi sah, cukup, atau tepat waktu karena task pembayaran memang dikeluarkan.

**Skenario:** kelahiran/kematian di sekitar cutoff, perubahan tanggungan, perubahan sumber yang tersedia, pilihan massa/volume/uang. Skenario tidak mengubah identitas orang atau fakta awal.

### MET — emas, perak, dan logam mulia

**Fakta:** pemilik, tujuan simpanan/perhiasan/stok niaga, jenis logam, berat dan satuan, bukti kemurnian jika relevan, asal, waktu kepemilikan, gadai, serta valuasi bila basis uang dipakai.

**Keputusan:** emas untuk simpanan/investasi menjadi kandidat logam; emas stok toko diselesaikan sebagai niaga pada lingkup usaha, meskipun sifat materialnya tetap emas. Emas simpanan murni tunggal memakai 85 gram; perak tunggal 595 gram. Logam lainnya atau kelompok beberapa jenis logam dinilai dengan nilai yang kompatibel dan nisab senilai 85 gram emas sesuai Pasal 7(2). Haul tetap diperiksa. [S02 Pasal 4–7]

**Nominal/kuantitas:** 2,5% atas seluruh basis yang layak, bukan hanya bagian di atas nisab. Kelompok 100 gram emas murni dengan syarat lain terpenuhi menghasilkan 2,5 gram, bukan 0,375 gram. Ini contoh sintetis.

**Gadai:** gadai syariah tidak memindahkan pemilik; sertakan barang sekali dalam kelompok harta sejenis pemiliknya. Utang gadai tidak otomatis mengurangi gram emas. [S41 Kedua 1–3]

**Batas:** `berat_kotor × fraksi_emas` boleh menjadi fakta normalisasi fisik. Hal itu tidak menyelesaikan khilaf pemakaian perhiasan atau kebijakan zakat paduan. Perhiasan harian, kualitas campuran yang tidak jelas, dan hak bersama tanpa alokasi memerlukan masukan atau review.

### MON — uang, tabungan, dan surat berharga

**Fakta:** daftar rekening/kas/dompet/deposito yang haknya dimiliki subjek, mata uang, saldo pada tanggal yang sama, riwayat kelompok, komponen nonhalal yang diketahui, utang yang relevan, jenis instrumen, tujuan saham, sektor emiten, dan bukti cakupan zakat emiten bila diklaim.

**Uang sederhana:** kumpulkan komponen unik yang sesuai; ambang `85 × harga emas yang cocok untuk maal`; nilai 2,5% dari basis setelah syarat terpenuhi. Angka nisab penghasilan 2026 tidak ditempatkan sebagai ambang semua saldo. [S02 Pasal 8–10; S18]

**Haul tabungan:** baseline memilih profil kontinuitas secara eksplisit. Bukti dapat berupa riwayat lengkap pada titik perubahan saldo/nilai, atau bukti konservatif bahwa saldo minimum sepanjang interval tidak kurang dari ambang maksimum yang relevan sepanjang interval. Bila `minimum saldo < maksimum ambang`, kesimpulannya **belum terbukti**, bukan otomatis putus, karena kedua ekstrem mungkin terjadi pada tanggal berbeda. Haul tidak dihitung dari tanggal pembukaan rekening. [S47 sebagai penjelasan pilihan; implementasi envelope adalah keputusan matematika proyek]

**Saham:** trading memakai nilai pasar pada haul. Saham jangka panjang industri/jasa/ekstraktif mengarah ke basis keuntungan bersih; sektor pertanian/perdagangan mengarah ke aturan sektornya. Jangan menjumlahkan modal saham dan laba yang dipakai oleh metode berbeda sebagai satu basis tanpa keputusan kompatibilitas. Bukti emiten sudah menunaikan zakat harus menunjuk hak pemegang, periode, dan objek yang sama; status cakupan dipisahkan dari hasil penilaian kewajiban. [S42 C 1–4]

**Batas:** saham sektor campuran, alokasi keuntungan yang tidak jelas, efek yang belum mempunyai metode terpilih, dan utang pribadi material mendapat penanganan eksplisit. Sukuk/reksa dana generik dikenali tetapi belum diberi nominal final. Sistem juga bukan alat pemeringkat kehalalan emiten berdasarkan rasio lama; bukti kelayakan produk harus sesuai waktunya.

### TRD — perniagaan

**Fakta:** pemilik usaha, kegiatan dan tujuan stok, tanggal laporan, siklus operasi (`normal_operating_cycle_end` jika lebih panjang atau relevan), kas usaha, stok untuk dijual, piutang lancar yang dapat ditagih, serta kewajiban jangka pendek usaha.

**Basis:** API menerima tepat satu mode, `TOTAL` **atau** `COMPONENTS`. Jika pengguna menyiapkan keduanya, rekonsiliasi dilakukan di UI/staging, lalu pengguna memilih satu mode sebelum pengiriman. Payload final yang ambigu memuat kedua basis ditolak dengan HTTP 422 dan petunjuk perbaikan; server tidak menjumlahkannya. `basis = aktiva_lancar − kewajiban_jangka_pendek_yang_layak`; bandingkan dengan `85 × harga emas`; cek haul; jika terpenuhi, `zakat = basis × 0,025`. [S02 Pasal 11–13]

Aset tetap operasional, seperti mesin produksi yang tidak dimaksudkan dijual, tidak diberi label stok hanya karena bernilai jual. Utang pribadi tidak diselundupkan ke utang usaha. Piutang yang diragukan dan kewajiban campuran memerlukan kebijakan yang jelas.

**Konflik:** MUI perusahaan 2021 menggunakan keuntungan bersih sebelum pajak dan pembagian keuntungan. Itu tidak sama dengan aktiva lancar neto. Default proyek tetap PMA untuk cabang niaga; perbandingan MUI disimpan sebagai hasil alternatif dengan input yang tepat, tidak dirata-rata. [S43 C 5]

### AGR — pertanian, perkebunan, dan kehutanan

**Fakta:** ID panen, `harvest_group_event_id`, `season_id` bila pengelompokan memengaruhi hasil, tanggal/musim, hasil milik siapa, komoditas dan bentuknya, kuantitas, metode pengairan, sifat biaya pengairan/perawatan, serta parameter konversi jika bukan gabah.

**Cabang yang siap ditentukan:** gabah yang unit dan kondisinya kompatibel; ambang 653 kg; kadar 10% pada tadah hujan eksklusif, 5% pada irigasi berbiaya yang jelas; keluaran saat panen dan tanpa haul. Basis fisik profil ini adalah hasil panen yang layak, tanpa pengurang biaya produksi tambahan yang tidak ditetapkan. [S02 Pasal 14–15]

**Batas nisab tepat sama:** operator `>=` dipilih dari definisi batas minimal pada Pasal 1 angka 6 dan angka nisab Pasal 14(1). Pasal 14(3) memakai kata “melebihi”; karena itu kesetaraan 653 kg ditandai sebagai interpretasi operasional yang perlu dikonfirmasi pada review ahli, bukan kutipan literal operator dari ayat tersebut.

**Batas:** gabah, beras, dan komoditas lain bukan unit semantik yang dapat saling menggantikan. Tidak ada default 653 kg untuk kopi atau sawit. Tidak ada default 7,5% untuk pengairan campuran. Pengairan gratis/campuran dan konversi komoditas yang belum ada dasarnya membutuhkan review. Panen yang dipecah menjadi banyak baris tidak boleh menghindari nisab; identitas musim/kelompok harus ditetapkan. Dua hasil panen berbeda juga tidak boleh digabung otomatis hanya karena tahun sama.

### LIV — peternakan

**Fakta:** spesies, jumlah dalam satu kelompok pemilik, cara pemeliharaan, tujuan, riwayat jumlah/kepemilikan, tanggal penilaian, dan profil tabel.

**Routing:** penggembalaan umum menjadi kandidat ternak; ternak kandang dalam konteks usaha diarahkan ke niaga menurut PMA 16(2). Routing ini belum menyatakan kewajiban. Hewan peliharaan pribadi tidak otomatis menjadi stok usaha karena berada di kandang. [S02 Pasal 16–18]

**Cabang tabel:** kambing 40–120: satu; 121–200: dua; 201–300: tiga. Untuk di atas 300, baseline mempertahankan interpretasi akademik `floor(jumlah/100)`, sehingga 301/399 menghasilkan tiga dan 400 menghasilkan empat; tampilkan bahwa ini hasil interpretasi klausul, bukan baris eksplisit per angka. Unta 5–129 memakai band pada lampiran 2015; spesies, umur dan jenis keluaran harus menjadi data terstruktur. [S03 lampiran; S24]

**Batas penting:** tabel sapi PMA menyatukan 30–59, berbeda dari dasar hadis per 30/40; titik tepat 120 tidak tercakup oleh baris `<120` dan `>120`. Kuda mempunyai perbedaan pendapat. Tidak boleh memperbaiki PDF secara diam-diam, memasukkan sapi 120 ke baris berikutnya, atau menebak paket unta di atas 129. Sistem tetap dapat menjelaskan klasifikasi, syarat dan lokasi masalah; nominal/paket yang terpengaruh berstatus `REVIEW_REQUIRED`. [S03][S57]

### FSH — perikanan

**Fakta:** budidaya atau tangkapan, ID kejadian/siklus, hak atas hasil, kuantitas/nilai hasil, tanggal valuasi, komponen biaya, serta apakah kejadian berulang membentuk satu usaha.

**Ketentuan jelas:** objek budidaya dan tangkapan, nisab senilai 85 gram emas, kadar 2,5%, saat panen, tanpa haul. [S02 Pasal 19–20 dan 2(3)]

**Cabang nominal baseline:** satu kejadian dengan dasar hasil yang tidak ambigu, misalnya kasus yang memang tidak mempunyai perbedaan material bruto-neto. Sistem menghitung 2,5% setelah pemeriksaan nisab dan syarat. Pengguna tidak boleh diarahkan menyatakan biaya nol agar sistem dapat menghitung.

**Batas:** artikel BAZNAS membahas keuntungan bersih, sedangkan PMA tidak merinci seluruh pengurang. Biaya material dan tangkapan kontinu tanpa kelompok periode yang ditetapkan memerlukan `REVIEW_REQUIRED`; boleh memberi estimasi bersyarat per metode yang diberi label jelas. Ini pembatas nyata kemampuan nominal, bukan kekurangan yang disembunyikan dengan satu formula generik. [S53]

### MIN — pertambangan

**Fakta:** kegiatan ekstraksi, hak atau konsesi/porsi hasil, nilai hasil, tanggal/periode, biaya relevan, dan bukti haul.

**Cabang:** hasil tambang yang sah, nisab senilai 85 gram emas, kadar 2,5%, serta haul menurut PMA 22. Hitung dari basis hasil yang metode dan haknya tidak ambigu. Benda berharga yang ditemukan bukan otomatis hasil ekstraksi, dan hasil ekstraksi bukan otomatis rikaz. [S02 Pasal 21–22]

**Batas:** izin usaha tidak dengan sendirinya membuktikan seluruh hasil milik pengguna. Biaya produksi/pengolahan, konsesi bersama, dan distribusi hak yang belum jelas memerlukan review. Profil lain yang tidak mensyaratkan haul tidak boleh diam-diam mengganti profil PMA.

### IND — perindustrian barang dan jasa

**Fakta:** penerima pendapatan individu/badan usaha, jenis produksi, segmen barang/jasa, neraca, kewajiban lancar, dan haul.

**Barang:** nisab senilai 85 gram emas. **Badan usaha jasa:** nisab senilai 653 kg gabah. Keduanya memakai kadar 2,5%, dasar penghitungan yang merujuk perniagaan, serta haul. PMA 31/2019 hanya mengubah Pasal 26(1), sehingga tidak boleh digunakan untuk mengganti Pasal 23(2) secara diam-diam. [S02 Pasal 23–25; S04 Pasal I]

**Batas:** usaha campuran tanpa segmentasi keuangan mempunyai ambang yang belum dapat ditetapkan secara andal. Jasa profesional perorangan diarahkan ke penghasilan; badan usaha jasa tidak disamakan dengan gaji pegawai. Tidak ada penjumlahan kewajiban TRD dan IND untuk basis usaha yang sama.

### INC — pendapatan dan jasa

**Fakta:** ledger penerimaan dengan ID, tanggal, penerima, jenis gaji/honor/bonus/THR, nilai bruto yang definisinya jelas, sumber kehalalan yang dilaporkan, periode, dan cakupan kelengkapan data.

**Default penghasilan 2026:** SK BAZNAS 15/2026 mengatur nisab Rp91.681.728 per tahun atau Rp7.640.144 per bulan, 2,5%, objek bruto, dan penunaian saat penerimaan. Parameter ini memakai jenis emas yang ditetapkan untuk penghasilan. Jangan memakainya untuk semua emas/tabungan. Tanggal mulai berlaku 21 Februari 2026 harus dicatat terpisah dari label tahun 2026. [KA_SK15_2026 Diktum Kesatu–Kedelapan]

Jumlahkan penerimaan unik; jika THR sudah termasuk ringkasan bulan, jangan tambahkan lagi. Bulan di bawah nisab tidak membuktikan satu tahun bebas zakat. Bila satu tahun belum lengkap, hasil tahunan harus dinyatakan terbatas/prospektif atau meminta data yang diperlukan. Hasil tahunan dan hasil setiap bulan yang tercakup tidak dijumlahkan sebagai kewajiban terpisah. Proyek ini tidak melakukan audit pembayaran ataupun menghitung kekurangan pembayaran historis.

**Perbedaan yang tetap dicatat:** MUI 2018 menetapkan penghasilan bersih setelah kebutuhan pokok dengan KHM/PTKZ yang ditetapkan pemerintah. Jangan mengganti parameter ini dengan PTKP pajak atau UMR atas inisiatif pengembang. Berita resmi MUI 2 Maret 2026 menyatakan pada waktu itu MUI belum memberikan rekomendasi kadar karat yang dipakai BAZNAS; sistem tidak boleh menyebut seluruh pilihan sebagai konsensus MUI. [S39 C 3–8; KA_MUI2026]

**Ekonomi digital:** tetap dikenali. MUI 2024 memuat syarat objek/konten, nisab dan waktu, serta 2,57% pada konteks tahun buku syamsiyah bisnis ketika kesulitan memakai qamariyah. Persentase ini bukan tarif baru untuk semua penghasilan. Ketika profil waktu/basis khusus belum dipilih, sistem menahan nominal final tetapi memberikan penjelasan dan data lanjutan yang diperlukan. [S44 C 1–2]

### RIK — rikaz

**Fakta:** jenis temuan, indikasi pemilik lama, asal/karakter rikaz, kemungkinan cagar budaya, bukti hak atau pembagian yang sah, dan nilai bagian pengguna.

**Cabang:** hanya ketika asal sebagai rikaz dan hak atas porsi yang sah sudah ditetapkan, keluaran 20% dari bagian tersebut tanpa nisab dan haul. [S02 Pasal 28–29]

**Batas:** dompet/benda modern yang mungkin kembali kepada pemilik bukan otomatis rikaz. Dugaan cagar budaya mengaktifkan rujukan kepada otoritas sesuai UU 11/2010; sistem tidak menetapkan bahwa penemu otomatis memiliki barang. Penyelesaian hak adalah fakta eksternal yang diperlukan, bukan sesuatu yang diciptakan oleh SWRL. [S55 Pasal 23–24]

## Reasoning multi-aset dan skenario

Ini task yang membuat proyek mempunyai manfaat di atas pencarian informasi umum. Sistem harus mengerjakan hubungan antar-fakta, bukan sekadar menampilkan halaman formula.

1. **Gabungkan yang memang kompatibel.** Beberapa rekening pemilik yang sama, tanggal sama, basis sama dapat membentuk satu kelompok. Aset dua pemilik tidak digabung karena tinggal serumah.
2. **Bedakan pengulangan data dari peristiwa berbeda.** Transfer rekening A ke B bukan penghasilan baru. Tetapi saldo sah di dua rekening tetap dapat dimiliki bersamaan. Jangan menghapus semua data yang mempunyai sumber uang sama.
3. **Pisahkan pendapatan dan saldo.** Gaji merupakan arus; saldo tabungan merupakan kondisi kepemilikan pada waktu lain. Hubungannya dicatat, tetapi bukan bukti otomatis pembebasan, pemotongan, atau kewajiban ganda. Jika cakupan belum terselesaikan, hasil per-scope tetap ditampilkan dengan total gabungan yang ditahan.
4. **Jangan hitung saham yang sudah tercakup dua kali.** Hanya jika ada bukti emiten mencakup kewajiban atas hak/periode/objek yang sama. Ini bukan mengembalikan task validasi pembayaran.
5. **Buat skenario independen.** Perubahan harga, jumlah, tujuan, atau tanggal menghasilkan snapshot dan assessment baru. Perubahan tujuan simpanan menjadi niaga juga mengubah metode periode yang perlu dinilai; status haul lama tidak dibawa otomatis.
6. **Bandingkan hasil yang sebanding.** Delta nominal mempunyai mata uang, periode, cakupan dan profil yang jelas. Hasil `null` tidak menjadi nol ketika menghitung delta. Kilogram, ekor, dan rupiah tidak digabung dalam satu angka total.

## Pemilik, pengguna, wali, dan perusahaan

Pengisi form (`actor`) bisa pemilik sendiri, amil yang membantu, atau wali. Identitas aktor tidak boleh otomatis menjadi pemilik semua harta yang diinput. Harta titipan tidak masuk basis orang yang memegangnya; harta gadai tetap dikaitkan dengan pemberi gadai jika akad dan hak jelas.

Kasus fitrah anak termasuk cabang normal sesuai syarat. Untuk maal milik anak atau orang yang diwakili wali, sumber institusional yang ditemukan menyampaikan pandangan berbeda tentang baligh. Baseline tidak menambahkan syarat dewasa universal dan tidak menyatakan anak otomatis bebas zakat. Gunakan `REVIEW_REQUIRED` sampai profil perwalian dipilih dengan sumber yang memadai. [KA_GUARDIAN][KA_BALIGH]

Kepemilikan bersama Muslim/non-Muslim tidak diselesaikan hanya dengan persentase matematika bila dasar alokasi kewajiban belum ditetapkan. Persentase milik adalah fakta; metode membebankan kewajiban merupakan keputusan pengetahuan. Keduanya harus ada sebelum nominal final.

## Bukti minimal setiap keluaran

Satu keluaran harus memuat:

- fakta yang digunakan, termasuk identitas snapshot dan siapa yang melaporkan;
- normalisasi atau penjumlahan yang dijalankan;
- aturan dan parameter yang benar-benar dipakai;
- hasil setiap kriteria yang diperlukan dan alasan kriteria tidak berlaku;
- formula dengan substitusi nilai, unit, hasil presisi, dan aturan pembulatan tampilan;
- sumber ketentuan khusus beserta pasal/diktum/halaman dan versi;
- dasar umum atau alternatif yang relevan dengan label fungsinya;
- data yang kurang, konflik, atau batas dukungan jika belum ada keputusan.

Contoh: untuk tabungan, jangan menampilkan QS At-Taubah 103 seolah ayat itu sendiri menetapkan harga emas pada tanggal tertentu. Tautkan ayat sebagai landasan umum, PMA Pasal 8–10 sebagai ketentuan kategori, dokumen harga sebagai nilai parameter, dan hasil penjumlahan rekening sebagai fakta turunan.

## Acceptance knowledge yang harus dibuktikan implementer

Setiap aturan perlu kasus positif, kasus kebalikan/batas, kasus fakta hilang, dan kasus profil/cakupan tidak cocok. Pengujian boleh memakai harga sintetis yang diberi label. Harga sintetis tidak boleh menjadi default data publik.

Kasus wajib lintas modul mencakup:

- nilai tepat nisab dan sedikit di bawahnya;
- 12 bulan qamariyah versus angka tetap 365 hari;
- nilai normalisasi berbeda unit atau mutu;
- kasus belum lengkap yang tidak boleh menghasilkan `NOT_ESTABLISHED`;
- satu aset/THR tercatat dua kali;
- nilai total neraca disediakan bersama rinciannya;
- saldo minimum lebih besar dari ambang maksimum: bukti konservatif berhasil;
- saldo minimum lebih kecil dari ambang maksimum tetapi waktu berbeda: tetap belum terbukti, bukan otomatis gagal;
- 120 sapi, 301/399/400 kambing, dan unta di luar band yang didukung;
- laba MUI dan aset lancar PMA menghasilkan hasil berbeda;
- hasil alternatif tidak menambah total;
- nominal kosong tetap kosong pada delta skenario;
- perubahan tujuan aset tidak memakai inferred status lama;
- kasus tidak didukung tetap mempunyai alasan dan sumber.

Self-evaluation struktural memastikan semua 141 rule ID dan 23 gap punya penanganan. Itu tidak membuktikan kebenaran fikih, tidak menggantikan pengujian ontology, dan bukan persetujuan ahli.

## Rujukan yang benar-benar diperiksa pada audit ini

`evidence_sources.json` menyimpan lokasi, URL, status akses, dan fungsi setiap sumber. Rujukan regulasi/fatwa yang paling menentukan:

- S02: [PMA 52/2014, naskah JDIH Kemenag](https://jdih.kemenag.go.id/regulation-download/peraturan-menteri-agama-nomor-52-tahun-2014-tentang-syarat-dan-tata-cara-penghitungan-zakat-mal-dan-zakat-fitrah-serta-pendayagunaan-zakat-untuk-usaha-produktif).
- S03: [PMA 69/2015, penggantian lampiran ternak](https://peraturan.bpk.go.id/Download/121723/Permenag%20Nomor%2069%20Tahun%202015.pdf).
- S04: [PMA 31/2019, perubahan Pasal 26(1)](https://peraturan.bpk.go.id/Download/121485/Permenag%20Nomor%2031%20Tahun%202019.pdf).
- S39: [Ijtima MUI 2018, Objek Zakat Penghasilan](https://fatwamui.com/storage/459/Ijtima%27-Ulama-Tahun-2018-tentang-OBYEK-ZAKAT-PENGHASILAN.pdf).
- S40: [Fatwa MUI 65/2022 tentang fitrah](https://fatwamui.com/storage/320/Fatwa-MUI-Nomor-65-Tahun-2022-tentang-Hukum-Masalah-masalah-terkait-Zakat-Fitrah.pdf).
- S41: [Fatwa MUI 67/2022 tentang barang gadai](https://fatwamui.com/storage/322/Fatwa-MUI-Nomor-67-Tahun-2022-tentang-Hukum-Zakat-Atas-Barang-yang-DIgadaikan.pdf).
- S42: [Ijtima MUI 2021, Zakat Saham](https://fatwamui.com/storage/539/HUKUM-ZAKAT-SAHAM.pdf).
- S43: [Ijtima MUI 2021, Zakat Perusahaan](https://fatwamui.com/storage/537/HUKUM-ZAKAT-PERUSAHAAN.pdf).
- S44: [Ijtima MUI 2024 tentang ekonomi kreatif digital](https://fatwamui.com/storage/644/ZAKAT-YOUTUBER%2C-SELEBGRAM-DAN-PELAKU-EKONOMI-KREATIF-DIGITAL-LAINNYA.pdf).
- S63: [Fatwa MUI 13/2011 tentang harta haram](https://fatwamui.com/storage/75/No.-13-Hk-Zakat-atas-Harta-Haram.pdf).
- KA_SK15_2026: [SK Ketua BAZNAS 15/2026, dokumen asli](https://bucket-api.baznas.go.id/bucket-api/file?bucket=bzn-fdr-smb-p5739641&file=attachments/pemberitahuan/1772167046400425849_743-015---2026---SK-Ketua---Nilai-Zakat-Pendapatan-dan-Jasa-Tahun-2026.pdf).
- KA_MUI2026: [MUI, status kajian kadar emas pada 2 Maret 2026](https://mui.or.id/baca/berita/komisi-fatwa-mui-masih-kaji-nisab-zakat-pendapatan-versi-baznas). Pernyataan ini dicatat sesuai tanggalnya, bukan klaim tidak ada perkembangan setelahnya.

## Hal yang masih memerlukan keputusan pengetahuan baru

Batas dukungan nominal saat ini meliputi perhiasan/paduan tertentu, perwalian maal, saham investasi dengan basis/alokasi yang belum jelas, sukuk/reksa dana generik, utang pribadi material, irigasi campuran dan konversi komoditas, band ternak yang berkonflik, basis biaya perikanan/tambang kompleks, segmen bisnis campuran, surplus fitrah parsial, dan hak atas temuan.

Semua ini **sudah mempunyai perilaku sistem yang ditetapkan**. Menangani kasus dengan status review dan alasan bersumber adalah hasil reasoning yang sah, tetapi tidak boleh dipasarkan seolah sistem telah mampu memberi nominal final untuk seluruh variasi tersebut. Sebelum rilis publik, pilihan substantif dan kasus batas perlu diverifikasi langsung oleh ahli sesuai rencana proyek.


# Spesifikasi ontology dan mesin reasoning — baseline implementasi 1.0

## Keputusan arsitektur

Ontology menjadi bagian yang menentukan hasil: tipe aset diturunkan melalui hierarki OWL; kategori kandidat diturunkan dari fakta, tujuan dan profil melalui SWRL; evaluasi nisab serta kombinasi syarat menghasilkan keputusan; relasi sumber menghasilkan penelusuran bukti. Backend menangani pekerjaan yang memang memerlukan data tertutup, agregasi, kalender, pembulatan dan pengelolaan eksekusi. Backend tidak boleh menghitung `wajib=true` lalu meminta ontology sekadar memberi label yang sama.

Target formal adalah **OWL 2 DL dengan konstruksi SROIQ(D) yang berguna untuk model**, ditambah lapisan aturan SWRL yang dibatasi. Hasil gabungan OWL+SWRL tidak dinamai “ontology SROIQ(D) murni”. Standar OWL menjelaskan hubungan Direct Semantics dengan SROIQ dan memisahkan struktur ontology dari datatype. SWRL adalah W3C Member Submission, sedangkan spesifikasi OWL 2 merupakan Recommendation. [T01, T02, T03]

Paket ini mengunci makna, kontrak dan pembagian fungsi. Versi library harus dikunci setelah uji integrasi awal pada lingkungan Codex. Tidak ada klaim bahwa daftar dependency yang belum dicoba pasti kompatibel. Berkas referensi `.owl` berisi vocabulary dan aksioma struktural yang dipilih, bukan seluruh knowledge base zakat yang siap digunakan publik.

Namespace: `https://example.org/ahaf/zakat#`. Ontology IRI: `https://example.org/ahaf/zakat/core`. Nama domain contoh sengaja dipakai tanpa klaim kepemilikan situs. Pemetaan IRI ke berkas lokal wajib tersedia agar import tidak bergantung jaringan. Profil utama menggunakan individual `profile_ID_MAIN_v1`. Perubahan namespace untuk publik dilakukan sebagai migrasi berversi.

## Perbaikan atas inventory v0.2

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

## Identitas dan konteks kasus

`Subject` mewakili orang atau badan usaha. `Asset` mewakili objek/hak yang sama dari waktu ke waktu. `IncomeEvent` adalah kejadian penerimaan; ia tidak disamakan dengan saldo aset. `AssetSnapshot` menggambarkan keadaan aset pada tanggal tertentu, untuk pemilik dan tujuan yang diketahui. Transfer internal dicatat sebagai kejadian yang menghubungkan dua aset; ia tidak otomatis menjadi pendapatan baru.

`AssessmentContext` memuat tepat satu subjek, profil dan periode. Ia menunjuk versi fakta masukan yang immutable. Konteks boleh menyediakan beberapa aset dan kategori; assessment kewajiban/perhitungan atomik mempunyai satu kategori, satu kelompok basis, dan satu `CategoryPolicy`. Aktivitas klasifikasi belum harus memiliki kategori terpilih: keluaran yang sah dapat berupa beberapa kandidat atau belum terklasifikasi.

`ReasoningRun` adalah satu eksekusi pada context tersebut dengan hash input, ontology, aturan, parameter dan manifest perangkat lunak. Menjalankan ulang data yang sama boleh menghasilkan run baru yang setara; mengubah input, profil, periode atau parameter harus membuat konteks/versi baru. Baseline tidak dimutasi oleh skenario.

Individual `profile_ID_MAIN_v1` beserta instance `CategoryPolicy` merupakan konfigurasi runtime yang dimaterialisasi dari `profile_manifest.json` dan `policy_rule_bindings.json`. Mereka sengaja tidak dihitung sebagai 69 individual vocabulary dalam schema referensi. `demoProfile` pada ABox pengujian adalah profil sintetis yang terpisah. Identitas konfigurasi harus cocok secara persis pada semua binding; ketiadaan instance runtime dari TBox/vocabulary bukan izin membuat profil baru secara otomatis.

Class `ClassificationAssessment`, `ObligationAssessment`, `CalculationAssessment` dan `ScenarioAssessment` menyatakan peran kegiatan empat task. Tidak ada class `WajibPerson` atau properti kewajiban yang melekat global pada orang/aset. `CalculationAssessment` terhubung pada hasil kewajiban yang menjadi dasarnya melalui `basedOnObligation`; konteks, kategori, kelompok dan profil keduanya harus cocok.

## Status yang tidak boleh dicampur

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

## Pemakaian konstruksi OWL yang memang diperlukan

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

## Engine dan pembagian tanggung jawab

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

## Aturan SWRL dan kontrol yang ditahan

`rule_layer_map.json` memetakan seluruh 141 ID logika lama ke satu lapisan utama serta predikat kanonik. `swrl_rule_spec.json` dan `swrl_rules_complete.txt` menyediakan aturan konkret dan hasil compiler kombinasi kriteria. Definisi mempunyai ID/versi; alias logika lama tetap ditelusuri meskipun memakai implementasi bersama.

Aturan dibatasi pada named individuals dalam run tervalidasi, head variable yang telah terikat pada body, atom positif, dan built-in pembanding yang diuji. Tidak ada pemanggilan web dari rule, negation-as-failure, pembuatan orang/aset baru, atau penjumlahan tak terbatas. Pembatasan operasional ini tidak boleh dijelaskan seolah menambahkan class OWL `NamedEntity` saja membuktikan DL-safety formal untuk aturan sembarang. [T03, T07]

Label lama `Tahan` sering menandai kondisi yang harus menghasilkan review. **Guard tersebut harus diimplementasikan.** Yang ditahan adalah formula/putusan yang tidak didukung, bukan deteksi ketidakpastian. Jika seluruh rule “tahan” dimatikan, kasus justru dapat lolos ke perhitungan normal. Perbedaan pendapat yang sudah mempunyai standar utama terdokumentasi juga tidak otomatis memblokir semua kasus; blocker dipakai hanya bila metode yang diperlukan belum terselesaikan atau fakta berada di luar scope yang didukung.

SWRL dan kode perhitungan tidak boleh menjadi dua versi hukum yang bersaing. Registry aturan menjadi sumber makna tunggal; implementasi aritmetika menggunakan formula-ID, parameter dan scope yang sama. Tes parity membandingkan output antar adapter untuk fixture yang sama. Perubahan formula atau kebijakan wajib mengubah versi semantik dan hasil expected case yang terdampak.

## Bukti reasoning

PROV-O memberi vocabulary untuk merepresentasikan asal-usul dan aktivitas, tetapi tidak mengumpulkan log eksekusi secara otomatis. [T08] Implementasi proyek memakai `ReasoningStep`, `FactAssertion`, `KnowledgeRule`, `CategoryPolicy`, `ZakatParameter`, `SourcePassage` dan `KnowledgeSource` sebagai struktur penjelasan. Setiap hasil harus menunjukkan fakta relevan, nilai yang dibandingkan, aturan/policy aktual, hasil antara, versi dan bagian sumber.

| `stepKind` | Bukti yang disyaratkan | Klaim yang dilarang |
|---|---|---|
| `RULE_FIRING` | Event engine nyata dengan rule ID dan binding yang tercatat | Menamai daftar rule potensial sebagai log firing. |
| `SWRL_SUPPORT_WITNESS` | Grounding body benar pada run yang sama dan head benar-benar terdapat/terentail pada hasilnya | Mengaku urutan firing atau proses internal engine diketahui. |
| `OWL_ENTAILMENT` | Aksioma pendukung/justification atau pemeriksaan entailment yang direproduksi | Mengutip label class tanpa alasan entailment. |
| `CALCULATION` | Operand, rumus-ID, Decimal result, pembulatan dan unit aktual | Menghasilkan alasan dari nominal akhir tanpa operasi yang tercatat. |
| `VALIDATION` | Constraint-ID, path/node, hasil dan koreksi yang diminta | Menyebut tidak wajib hanya karena form tidak lengkap. |

Jika dukungan yang diperlukan tidak dapat diperoleh, keluarkan `TRACE_INCOMPLETE`; jangan membuat fakta, kutipan, nomor pasal atau bindings. Source passage untuk policy yang benar-benar dipilih ikut ditampilkan; seluruh sumber dari alternatif tidak ditempel sebagai bukti keputusan utama. Anotasi ontology yang menyimpan URL bukan bukti bahwa rule telah dipakai.

## SPARQL, SHACL dan penyimpanan

SPARQL digunakan untuk retrieval hasil, audit sumber kosong, pemeriksaan orphan ID, relasi kelompok/transfer, dan perbandingan skenario. `FILTER NOT EXISTS` boleh digunakan pada audit data tertutup, tetapi bukan pengganti negasi logis dalam OWL. Query harus menyebut graph/run yang sedang dibaca. Agregasi SPARQL boleh untuk laporan teknis yang unit/scope-nya telah cocok; perhitungan hukum utama tetap mengikuti evaluator yang teruji. [T09]

JSON masukan asli yang immutable adalah sumber fakta pengguna. RDF adalah proyeksi deterministiknya; perubahan manual graph hasil tidak menulis balik fakta pengguna. Simpan asserted, inferred, validation dan provenance secara terpisah dengan run ID. Harga/standar di registry tidak diubah retroaktif; run lama tetap mengacu pada versi lamanya. Penghapusan data pribadi mengikuti kebijakan produk dan tidak mengharuskan membuat sumber agama menjadi data pribadi.

Shape output wajib memeriksa context yang sama, cardinality data eksplisit, enum status, unit nominal, versi parameter, tepat satu kebijakan kategori, satu evaluasi per kriteria/run, bukti untuk hasil dan tidak adanya dua keputusan bertentangan. Shape input tidak memaksa semua field setiap modul muncul: ia mengikuti cabang metode yang relevan.

## Kriteria penerimaan teknis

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


# Spesifikasi produk, kontrak data, dan penerimaan Zakat KBR

Versi: **1.0 — baseline implementasi akademik**. Tanggal penyusunan: 13 Desember 2026. Dokumen ini menetapkan perilaku yang harus dibangun; tidak menyatakan mesin ontology sudah berjalan atau hasilnya sudah diverifikasi ahli.

## Batas keputusan dan manfaat pengguna

Produk membantu pengguna menyusun fakta yang tersebar, mengenali kategori yang tepat, menilai syarat pada konteks tertentu, menghitung hasil yang memang didukung pengetahuan, dan membandingkan perubahan fakta. Nilai tambah utamanya adalah keputusan yang menggabungkan beberapa fakta beserta alasan dan sumber spesifiknya. Hasil berlaku terhadap fakta yang diberikan, periode, wilayah, profil, dan versi pengetahuan yang dicantumkan.

Empat task tetap: **T1 klasifikasi aset/penghasilan; T2 penilaian kewajiban; T3 perhitungan/asesmen; T4 reasoning multi-aset dan skenario.** Validasi pelaksanaan pembayaran tidak ditambahkan. Tidak ada transfer uang, penerimaan donasi, kuitansi pembayaran, atau penetapan mustahik dalam baseline ini. Cakupan zakat mencakup fitrah dan seluruh kelompok maal yang telah ditetapkan proyek; cabang dengan pengetahuan tidak cukup menghasilkan pertanyaan lanjutan atau rujukan yang spesifik.

Risiko paling besar adalah tampilan angka yang tampak pasti meskipun data, sumber, atau pilihan standar belum lengkap. Karena itu, status input, status keputusan, kesiapan aturan, dan status eksekusi dipisahkan. Sistem dilarang memakai nol sebagai pengganti data yang hilang.

## Pengguna, hak akses, dan alur kerja

| Peran | Tujuan | Hak yang tersedia | Batas |
|---|---|---|---|
| Pengguna umum | Menilai keadaan sendiri/keluarga dan memahami sebab hasil | Membuat kasus miliknya, mengisi fakta, melihat sumber, membuat skenario, mengekspor hasil | Tidak mengubah aturan, harga resmi, atau status verifikasi sumber |
| Amil/operator | Membantu pencatatan kasus dan menjelaskan keluaran | Semua kemampuan kasus yang ditugaskan; melihat rincian fakta dan jejak aturan | Tidak dapat mengesahkan pengetahuan hanya dengan mengubah hasil kasus |
| Pengelola pengetahuan | Memelihara versi ontology, aturan, profil dan parameter | Mengusulkan versi, menjalankan gate, mempublikasikan paket yang lolos prosedur proyek | Perubahan tidak menimpa hasil lama; bukan kewenangan otomatis untuk mengesahkan fikih |
| Reviewer/dosen | Menilai representasi pakar dan bukti kerja | Mengakses kasus sintetis, schema, ontology, laporan pengujian, dan sumber | Akses kasus nyata mengikuti izin pemilik |

Baseline akademik berjalan lokal. Kasus demo memakai data sintetis dan tidak perlu nama/NIK/nomor rekening. Mode publik merupakan target kelanjutan dengan gate tambahan. Tidak ada kewajiban wawancara ahli sebelum prototype akademik dapat dikerjakan.

### Alur pengguna umum

1. **Mulai asesmen.** Pilih kasus individu/badan usaha, tanggal/periode, wilayah, dan tujuan. Profil utama yang dipakai terlihat dengan penjelasan singkat; pengguna tidak perlu memahami istilah ontology.
2. **Daftar fakta awal.** Pilih bentuk yang dimiliki atau aktivitas: uang, emas/perak, usaha, panen, ternak, perikanan, tambang, penghasilan, benda temuan, atau kebutuhan fitrah. Ini input bentuk/aktivitas, bukan kesimpulan kategori zakat.
3. **Pertanyaan menyesuaikan.** Setelah T1 membentuk kandidat, sistem hanya meminta fakta yang diperlukan cabang tersebut. Tujuan emas untuk dijual dapat membuka formulir niaga. Jawaban “belum tahu” tetap tersedia.
4. **Tinjau fakta dan cakupan.** Tampilkan aset/penerimaan unik, pemilik, periode, dan pertanyaan apakah masih ada komponen relevan. Deklarasi kelengkapan dicatat sebagai pernyataan pengguna, bukan bukti independen.
5. **Lihat hasil per asesmen.** Pengguna melihat klasifikasi, status kewajiban, hasil yang dapat dihitung, fakta yang belum ada, alasan, dan sumber. Bagian yang sudah dapat diputuskan tetap berguna ketika bagian lain tertahan.
6. **Bandingkan skenario.** Pengguna mengubah satu atau beberapa fakta dalam salinan kasus. Sistem menjalankan ulang dan membandingkan hasil yang satuan serta konteksnya kompatibel. Baseline tetap utuh.

Form menjadi antarmuka utama. Kolom narasi dapat menampung penjelasan tambahan. Narasi tidak langsung menjadi fakta pasti atau perintah untuk mesin. Jika ekstraksi bahasa alami ditambahkan kemudian, hasil ekstraksinya harus dikonfirmasi dan disimpan sebagai fakta terstruktur; itu tidak mengubah aturan zakat.

## Kontrak empat task

| Task | Fakta utama | Keluaran wajib | Kapan tidak boleh menyimpulkan |
|---|---|---|---|
| T1 | Bentuk objek, kegiatan, tujuan, hubungan kepemilikan, konteks waktu | `ClassificationResult` per `AssessmentContext`; kandidat; kategori terpilih jika unik; alasan | Tujuan campuran/tidak diketahui, instrumen belum jelas, benda temuan tanpa konteks cukup |
| T2 | Kategori terpilih, `CategoryPolicy`, kriteria relevan, basis/grup, bukti temporal | Evaluasi setiap syarat, status keputusan dan alasan, kebutuhan fakta tambahan | Data kritis belum ada, basis belum lengkap untuk kesimpulan di bawah nisab, konflik kebijakan belum memiliki default yang sah dalam scope |
| T3 | Basis yang disepakati, ambang/kadar/tabel terpilih, keputusan T2, unit | Formula, substitusi nilai, angka mentah, tampilan pembulatan, parameter dan sumber | Unit tidak kompatibel, parameter tidak berlaku, formula belum disahkan, keputusan masih tidak diketahui |
| T4 | Beberapa objek/kejadian, hubungan ekonomi, identitas, pemilik/periode, skenario | Grup yang diizinkan, deteksi duplikasi/overlap, hasil per scope, perubahan status/nominal jika sebanding | Penggabungan lintas kategori tanpa dasar, profil campur, baseline dan alternatif berbeda satuan tanpa konversi |

T1 tidak menetapkan semua pemilik emas sebagai wajib zakat. T2 menilai hubungan objek dan pemilik pada satu asesmen. T3 tidak boleh berjalan hanya karena sebuah objek termasuk kategori zakat. T4 tidak berarti menjumlah semua angka yang terlihat.

## Kontrak input dan kamus field

`input_schema.json` memakai JSON Schema Draft 2020-12. Schema memeriksa struktur, tipe, dan field yang diperbolehkan; kelengkapan semantik memerlukan pemeriksaan domain terpisah. Untuk `format` seperti tanggal, validator harus mengaktifkan pemeriksaan format, bukan menganggap anotasi sudah memvalidasi. Pemeriksaan paket ini menemukan bahwa checker tanggal opsional tidak aktif pada runtime awal; `validate_contracts.py` sekarang memasang pemeriksaan ISO date-time dengan offset dan tanggal kalender sah secara eksplisit. [TECH-JSONSCHEMA]

`field_registry.json` memetakan seluruh **75 field inventory**, ditambah empat pertanyaan kondisional tentang identitas kejadian panen, musim, siklus operasi, dan anggota scope kelengkapan ke lokasi kanonis, pertanyaan pengguna, kondisi tampil, kebutuhan keputusan, tipe sumber, dan referensi lama. Tanda `*` pada `pointer_templates` berarti elemen array; itu template yang diperluas UI, bukan JSON Pointer literal ke satu elemen. `row_selector` menyeleksi jenis komponen. Field registri resmi dipisahkan dari payload pengguna.

### Konvensi data yang ditetapkan

- Uang dan kuantitas desimal menggunakan string kanonis, misalnya `"150000000.25"`; backend menghitung dengan Decimal. Pemisah ribuan/lokal hanya pada tampilan. JSON angka pecahan tidak diterima untuk nilai finansial.
- Ketidaktahuan menggunakan `null` untuk nilai atau `UNKNOWN` pada enum. Angka `"0"` berarti nol yang benar-benar dilaporkan. Kerugian/laba bersih dan basis neto turunan boleh bertanda negatif melalui tipe signed; nilai aset, gross income dan nominal zakat tetap nonnegatif. Boolean epistemik memakai `TRUE/FALSE/UNKNOWN`, bukan `false` sebagai default.
- Jumlah ekor/lembar saham berupa integer nonnegatif. Fraksi kepemilikan dan kemurnian diverifikasi berada pada 0..1 dengan Decimal; pola string schema saja belum memeriksa rentang numeriknya.
- Setiap objek mempunyai ID; aset ekonomis dan snapshot dibedakan. Perubahan nilai/waktu menghasilkan snapshot baru. ID tidak boleh berisi nomor rekening atau identitas negara.
- Semua referensi ID harus terselesaikan dalam kasus yang diizinkan atau registri versi yang dipilih. User tidak dapat menunjuk sembarang file/URL agar backend membacanya.
- Setiap kuantitas menyertakan unit. Jenis logam, harga per lembar, bentuk gabah/beras, dan jumlah hasil yang sudah menjadi bagian pemilik harus eksplisit.
- Tanggal memakai ISO 8601 dengan offset. Zona Indonesia tersedia `Asia/Jakarta`, `Asia/Makassar`, `Asia/Jayapura`. Batas waktu lokal tidak dipukul rata menjadi tengah malam Jakarta.
- User tidak mengisi `nisabMet`, `haulSatisfied`, `wajib`, `rate`, atau `amountDue`. Field ini tidak ada pada schema publik; tambahan tersebut ditolak.
- `source_facts` mencatat aktivitas dan sifat pernyataan tentang kehalalan. Pernyataan user bukan penetapan hukum independen. Aktivitas bercampur atau disengketakan memerlukan pemisahan komponen atau review sesuai aturan.
- Histori boleh berupa rangkaian perubahan lengkap atau bukti saldo minimum interval yang cukup. Jangan meminta transaksi detail jika bukti interval dapat memenuhi kebutuhan dengan lebih sedikit data.

### Cabang formulir per modul

| Modul | Pertanyaan awal yang memicu cabang | Kelanjutan yang diperlukan | Hasil berguna jika masih tertahan |
|---|---|---|---|
| FIT | Jiwa yang dinilai dan hubungan nafkah | Agama, lahir/meninggal sekitar cutoff jika relevan, mandiri/tanggungan, sumber tersedia/kebutuhan, satuan hasil dan acuan lokal | Jiwa mana yang perlu diperjelas, kekurangan data surplus/cutoff, alternatif satuan/standar terpisah |
| MET | Jenis logam dan tujuan penggunaan | Berat, kemurnian, kepemilikan/gadai, histori, valuasi bila digabung | Klasifikasi simpanan/niaga/perhiasan, alasan belum dapat memakai nisab tertentu |
| MON | Saldo/instrumen dan pemilik | Snapshot per aset, histori grup, utang relevan; untuk saham tambah tujuan, sektor, bukti syariah dan cakupan emiten | Kelompok uang yang jelas, pertanyaan khusus instrumen, alasan basis investasi belum dipilih |
| TRD | Kegiatan usaha dan tujuan aset | Pilih total atau komponen neraca, siklus operasi bila relevan, aktiva lancar, kewajiban pendek, piutang diragukan, aset tetap | Komponen layak/tidak layak/meragukan beserta basis sementara yang diberi label |
| AGR | Panen, komoditas, kuantitas dan hak hasil | Bentuk/unit gabah, irigasi, biaya, konversi jika non-gabah, scope event | Kebutuhan konversi atau kebijakan irigasi, klasifikasi dan sumber kategori |
| LIV | Spesies, jumlah, pemeliharaan dan tujuan | Histori hak/jumlah, kelompok, umur/kualitas hewan keluaran dari tabel resmi | Re-klasifikasi niaga, band yang belum aman, penjelasan konflik tabel |
| FSH | Budidaya/tangkapan, satu event/berkelanjutan | Nilai hasil, pemilik, biaya dan waktu panen | Identifikasi konflik bruto/neto atau cakupan periode |
| MIN | Kegiatan ekstraksi dan hak atas hasil | Bukti hak/izin, nilai hasil, biaya dan histori | Pembedaan dari rikaz, kebutuhan bukti hak atau definisi basis |
| IND | Produksi barang/jasa badan usaha/campuran | Neraca, segmen, histori dan harga acuan yang sesuai | Segmen yang perlu dipisah dan sebab perbedaan nisab |
| INC | Setiap penerimaan unik dan periode | Tanggal, bruto, sumber, gaji/bonus/THR/honor; detail digital bila relevan | Rekap penerimaan, kelengkapan periode, konsekuensi standar bruto/neto |
| RIK | Konteks benda ditemukan | Dugaan cagar budaya, hak yang sudah ditetapkan, nilai bagian sah | Kandidat luqatah/temuan budaya/tambang, alasan rujukan tanpa nominal rekayasa |

## Status keputusan dan pertanyaan lanjutan

API memakai enum bahasa Inggris yang stabil; UI menggunakan kalimat Indonesia. Tidak ada satu label “valid” yang mewakili seluruh proses.

| Dimensi | Nilai | Arti |
|---|---|---|
| `input_status` | VALID, INCOMPLETE, INVALID | Kecukupan/kebenaran bentuk fakta yang relevan untuk keluaran scope; bukan status syariah |
| `decision_status` | ESTABLISHED, NOT_ESTABLISHED, UNDETERMINED | Kewajiban ditetapkan, tidak ditetapkan pada scope tersebut berdasarkan syarat gagal yang terbukti, atau belum bisa diputuskan |
| `readiness` | EXECUTABLE, REVIEW_REQUIRED, UNSUPPORTED | Cabang pengetahuan dapat dieksekusi, butuh keputusan pengetahuan, atau belum didukung |
| `execution_status` | SUCCESS, FAILED, NOT_RUN | Mesin berhasil, gagal, atau artefak belum dieksekusi |
| `completeness` | COMPLETE, PARTIAL | Cakupan data/hasil dalam asesmen atau total |
| `coverage_status` | NONE, CONFIRMED_SAME_OBLIGATION, UNVERIFIED, NOT_APPLICABLE | Cakupan kewajiban saham oleh emiten; terpisah dari keberadaan kewajiban |
| Status T1 | UNIQUE, AMBIGUOUS, UNCLASSIFIED | Kategori terpilih unik, beberapa kandidat, atau belum ditemukan |
| Status syarat | SATISFIED, NOT_SATISFIED, UNKNOWN, NOT_APPLICABLE, CONFLICT | Hasil masing-masing kriteria |

### Tabel keputusan wajib

| Keadaan | Status yang benar | Perilaku angka/pertanyaan |
|---|---|---|
| Nilai negatif pada aset atau dua snapshot ID sama bernilai berbeda | INVALID + UNDETERMINED | Tidak menghitung scope itu; minta koreksi, jangan ambil salah satu |
| Fakta kritis tidak diketahui dan dapat mengubah keputusan | INCOMPLETE + UNDETERMINED | Tidak menampilkan nominal final; tanyakan fakta yang benar-benar mengubah keputusan |
| Basis grup lengkap terbukti di bawah nisab, haul tidak diketahui | VALID + NOT_ESTABLISHED untuk scope negatif itu | Tidak mewajibkan pengisian haul yang tidak relevan untuk bukti negatif; nol opsional dengan alasan eksplisit |
| Satu komponen di bawah nisab, daftar grup belum lengkap | INCOMPLETE + UNDETERMINED | Tidak menyatakan seluruh grup tidak wajib; minta komponen yang mungkin menaikkan basis |
| Nisab tercapai tetapi histori yang diperlukan belum cukup | INCOMPLETE + UNDETERMINED | Tampilkan syarat nisab yang sudah terbukti; minta histori/interval yang cukup |
| Fakta cukup dan semua syarat relevan terpenuhi | VALID + ESTABLISHED + EXECUTABLE | Formula final boleh dihitung bila basis exact dan parameter sah |
| Data lengkap tetapi metode/sumber belum terselesaikan dan dapat mengubah T2 | REVIEW_REQUIRED + UNDETERMINED | Jelaskan isu pengetahuan; meminta ulang data yang sama tidak menyelesaikannya |
| T2 sudah terbukti secara independen; hanya konversi/nominal T3 yang tertahan | ESTABLISHED + REVIEW_REQUIRED | Pertahankan kesimpulan kewajiban; tidak ada perhitungan final pada keluaran T3 yang tertahan; jelaskan nominal/satuan mana yang belum tersedia |
| Cabang T2 tidak tersedia dalam pengetahuan aktif | UNSUPPORTED + UNDETERMINED | Klasifikasi umum/rujukan boleh muncul; jangan membuat formula cadangan |
| Mesin gagal atau timeout | execution FAILED | Jangan mengubah kegagalan teknis menjadi “tidak wajib” |

**Dampak isu mengikuti `blocks_tasks`.** Isu yang menghalangi T2 membuat `decision_status=UNDETERMINED`, kecuali jalur negatif lain sudah terbukti tanpa bergantung pada isu tersebut. Isu yang hanya menghalangi T3 tidak membatalkan kesimpulan T2 yang telah dibuktikan secara independen. Karena itu `decision_status=ESTABLISHED` dapat berdampingan dengan `readiness=REVIEW_REQUIRED` ketika nominal yang diminta belum tersedia. Contoh fitrah: jiwa, cutoff, tanggung jawab dan surplus fisik sudah terbukti; tarif konversi uang belum sah. UI menyatakan “Syarat kewajiban terpenuhi; nominal uang belum dapat ditetapkan.” Tidak ada perhitungan final uang, sedangkan keluaran massa yang memenuhi gate sendiri dapat tetap ditampilkan. Jika nilai tarif justru diperlukan untuk membuktikan surplus sehingga T2 belum terbukti, isu tersebut menghalangi T2 dan T3; sistem tidak boleh menganggap syarat telah terpenuhi.

Validitas serta jumlah blocker yang dikirim ke aturan keputusan T2 harus dihitung dari kebutuhan T2 pada jalur itu. Blocker T3/T4 tidak disamarkan sebagai kegagalan syarat agama T2. Semua blocker tetap terlihat pada daftar issues, dan gate perhitungan memeriksa blocker T3 secara terpisah.

Kriteria `NOT_APPLICABLE` harus didukung `CategoryPolicy`, bukan akibat field tidak diisi. Baseline awal tidak wajib mengoptimalkan semua pembuktian dengan lower bound; jika optimasi itu ditambahkan, buktinya diuji dan nominal exact tetap ditahan saat belum lengkap.

**Angka final** hanya boleh keluar ketika input yang dibutuhkan untuk perhitungan valid, cabang executable, T2 established, dan tidak ada blocker. `NOT_ESTABLISHED` dapat memakai `NO_AMOUNT_DUE` bernilai nol hanya setelah syarat gagal dibuktikan; jika tidak diperlukan, cukup tampilkan status tanpa nominal. `UNDETERMINED` tidak boleh memiliki nominal final. `CONDITIONAL_ESTIMATE` ditampilkan sebagai simulasi bersyarat, menyebut asumsi, dan tidak masuk total kewajiban pasti.

### Bentuk JSON untuk hasil yang belum diketahui

Kontrak output **tidak mempunyai field `due_amount` atau `amount_due`**. Istilah itu dalam pseudocode hanya berarti apakah nominal final dapat disediakan. Representasi kanonis untuk asesmen `UNDETERMINED` adalah `calculations: []`. Bila simulasi bersyarat secara eksplisit diizinkan, daftar tersebut hanya boleh berisi `kind: CONDITIONAL_ESTIMATE`, dengan asumsi dan sumbernya; estimasi tidak masuk `COMPLETE_COMPATIBLE_TOTAL`.

Field `criterion.basis`, `criterion.threshold`, atau `calculation.basis` yang nullable dapat berisi `null`. Sebuah objek measure yang sudah disediakan wajib mempunyai `value` string desimal sah; `measure.value: null` ditolak. Hasil final berada pada `calculation.raw_result.value` dan `display_result.value`, disertai unit. Nilai `"0"` hanya sah untuk konvensi `NO_AMOUNT_DUE` setelah keputusan negatif yang terbukti, bukan pengganti data yang belum diketahui.

## Desain hasil dan penjelasan

Satu kartu hasil mewakili satu asesmen: pemilik, kategori, periode, profil, daftar objek/grup, status, nominal dan unit bila tersedia. Tampilkan bahasa langsung, misalnya “Belum dapat diputuskan: riwayat kelompok uang belum cukup untuk menilai haul.” Hindari persentase keyakinan yang tidak memiliki dasar statistik.

Urutan penjelasan:

1. **Kesimpulan dan cakupan.** Apa yang diputuskan, untuk siapa, periode apa, dan menurut profil mana.
2. **Fakta yang dipakai.** Nilai/kuantitas, tujuan, hak dan fakta pembeda; tautkan ke input asal.
3. **Syarat yang diperiksa.** Syarat terpenuhi, gagal, tidak diketahui, atau tidak berlaku. Tampilkan mengapa.
4. **Perhitungan.** Basis, formula, parameter, nilai mentah dan pembulatan, disertai unit.
5. **Sumber per langkah.** Judul, penerbit, locator pasal/bagian/nomor hadis, versi/berlaku, URL, status verifikasi dan peran sumber.
6. **Keterbatasan dan tindak lanjut.** Fakta berikut yang perlu diisi, pilihan standar alternatif yang memang relevan, atau alasan rujukan.

`reasoning_steps` tidak berisi daftar semua rule yang mungkin berkaitan. Untuk hasil nyata, setiap klaim rule dieksekusi memerlukan peristiwa engine atau log operasi terinstrumentasi. Inferensi OWL dapat berupa entailment yang diverifikasi beserta aksioma pendukung; jangan menamainya “SWRL fired”. Kontrak membedakan `RULE_FIRING` yang membutuhkan peristiwa engine dan `SWRL_SUPPORT_WITNESS` yang menyimpan rule, binding, antecedent, head serta pemeriksaan pendukung. Witness tidak menyatakan urutan pemicuan aktual. Artefak harapan memakai `EXPECTED_NOT_RUN` dan tidak dapat disamakan dengan log nyata.

PROV-O menyediakan konsep untuk menghubungkan entitas fakta, aktivitas proses, dan hasil. Penamaan jejak dengan PROV tidak membuktikan bahwa aturan tertentu benar-benar dipicu; bukti eksekusi tetap harus dicatat oleh adapter mesin. [TECH-PROV]

Sumber ayat/hadis untuk dasar umum dan regulasi untuk angka operasional mempunyai peran berbeda. Jangan mencantumkan ayat umum seolah-olah teksnya langsung menetapkan seluruh konversi modern. Sumber yang belum tersedia lengkap diberi status yang jujur. Hasil versi lama menyimpan sumber/parameter versi lama.

## Multi-aset, overlap dan skenario

Identitas ekonomi dibedakan dari baris input. Duplikat identik pada ID dan snapshot yang sama dapat dinormalisasi menjadi satu dengan catatan audit. Dua nilai berbeda pada identitas yang sama adalah konflik, bukan alasan mengambil nilai pertama. Transfer rekening milik subjek yang sama tidak menjadi penerimaan baru. Hubungan penerimaan gaji dan stok tabungan dicatat tanpa otomatis membebaskan salah satunya atau melakukan offset.

Penggabungan mengikuti aturan kategori, pemilik, periode, basis dan unit yang disetujui. Grup tidak dibentuk hanya karena semua nilai dapat ditulis dalam rupiah. Pembagian hak diterapkan sekali: jika user sudah memberikan jumlah miliknya melalui `quantity_scope=OWNED_SHARE`, sistem tidak mengalikannya lagi dengan fraksi hak.

Bila satu kejadian panen dipecah menjadi beberapa baris, `harvest_group_event_id` mempertahankan identitas event tersebut. `season_id` memberi fakta musim; musim yang sama tidak otomatis membolehkan agregasi. Deklarasi kelengkapan memuat anggota yang dicakup ketika scope multi-item atau ambigu.

Untuk saham, cakupan zakat oleh perusahaan membutuhkan kesesuaian saham/pemegang/periode/jenis kewajiban dan bukti yang memadai. `CONFIRMED_SAME_OBLIGATION` membatasi penghitungan ulang pada scope yang sama. Status itu tidak berarti seluruh aset pemegang bebas zakat, dan bukan fitur memeriksa kesesuaian pembayaran pengguna.

### Tiga jenis skenario

- `FACT_CHANGE`: jumlah, tujuan, komponen biaya, atau fakta lain berubah dalam kasus salinan.
- `PARAMETER_SENSITIVITY`: harga atau parameter hipotetis berubah dengan label simulasi. Dataset resmi tidak ditimpa. Histori yang ditahan tetap harus disebutkan sebagai asumsi.
- `POLICY_COMPARISON`: profil alternatif yang sudah dicatat dibandingkan. Hasil utama tetap menggunakan profil default; alternatif tidak digabung.

Setiap skenario mempunyai context, snapshot, dan graph inferensi baru. Perubahan tujuan emas menjadi persediaan niaga memicu klasifikasi dan pemeriksaan kelengkapan ulang. Nilai delta hanya dihitung bila satuan, scope kewajiban dan tujuan perbandingan kompatibel. Jika tidak, tampilkan perubahan kategori/status dan `delta=null`.

**Total portfolio** hanya boleh disebut lengkap bila semua scope relevan selesai, unit kompatibel, tidak ada overlap yang belum terselesaikan, dan kewajiban yang sudah tercakup emiten tidak dihitung lagi. Hasil lain bernama subtotal yang diketahui, dengan daftar asesmen yang tidak termasuk. Baseline dan alternatif tidak pernah dijumlahkan.

## Histori, waktu, parameter dan pembulatan

Satu tanggal pembelian atau buka rekening tidak membuktikan semua syarat haul. Data minimal yang dibutuhkan bergantung pada profil. Untuk profil kontinuitas tabungan, dua bentuk bukti dapat dipakai:

- Histori kejadian lengkap dengan identitas grup dan ambang historis yang relevan.
- Interval lengkap dengan nilai saldo minimum serta maksimum ambang resmi dalam interval yang persis sama. Bila `minBalance >= maxThreshold`, kontinuitas nisab pada interval terbukti cukup. Bila pertidaksamaan gagal, itu **belum membuktikan** saldo benar-benar berada di bawah ambang pada saat yang sama; sistem meminta histori lebih rinci. Interval yang berlubang tetap tidak lengkap.

Perhitungan periode Hijriah memakai dataset/algoritma kalender yang diversikan dan diuji. Mengganti satu tahun Hijriah secara universal dengan 354 atau 365 hari tidak disetujui. Birth/death di sekitar cutoff membutuhkan presisi yang sesuai dan acuan batas lokal; tidak memaksa user memasukkan tanggal lahir lengkap bila tidak diperlukan.

Parameter dipilih dengan kunci kategori, profil, valid-from/to, wilayah/institusi, unit dan sifat acuan. Dua kecocokan sama kuat dengan nilai berbeda menjadi konflik. Fallback wilayah hanya boleh berlaku bila registri menyatakan cakupan induk memang berlaku, bukan sekadar mengambil nilai nasional yang tersedia.

Pisahkan tanggal sumber diterbitkan, mulai berlaku, periode yang diatur, waktu asesmen, waktu harga, dan tanggal akses. Temuan audit utama: sumber SK BAZNAS15/2026 mulai berlaku 21 Februari2026; judul tahun2026 tidak mengizinkan sistem mengganti tanggal itu menjadi1Januari. Periode tahunan yang melintasi tanggal perubahan memerlukan kebijakan cakupan periode yang terdokumentasi; sistem tidak mengarang prorata atau penerapan surut.

Angka mentah disimpan dengan Decimal. Pengujian nisab memakai angka sebelum pembulatan. Kebijakan tampilan IDR harus bernama dan terdokumentasi; jika belum ada pedoman pembulatan zakat yang dipilih, tampilkan hasil exact desimal dan penjelasan konversi tampilan tanpa mengubah kewajiban. Kuantitas hewan memakai jumlah integer yang ditentukan tabel, bukan pembulatan persen.

### Keputusan spesifik tarif uang fitrah pada baseline

Parameter `P30` bernilai Rp50.000 **berstatus `CONDITIONAL_REVIEW`** karena tanggal efektif sumber asli dan kecocokan lokal belum lengkap. Parameter itu tidak menjadi tarif final default untuk semua pengguna. Jika kewajiban telah terbukti tanpa memakai tarif uang, T2 tetap ESTABLISHED meskipun keluaran uang T3 berstatus REVIEW_REQUIRED; jika tarif diperlukan untuk membuktikan surplus, T2 masih UNDETERMINED. Hasil massa memakai P28/P29 tetap dapat dijalankan jika syaratnya sendiri cukup. Proyeksi uang boleh tampil sebagai `CONDITIONAL_ESTIMATE` dengan asumsi tarif/scope yang jelas, tanpa nominal wajib uang final dan tanpa dimasukkan ke total lengkap. Kegagalan konversi uang tidak boleh menghapus hasil massa yang telah terdukung. Kasus lamaTC03/TC59 telah diberi koreksi finalitas pada registry migrasi.

Snapshot parameter dalam output menyimpan nilai desimal, datetime, seri atau rujukan sesuai jenisnya. Pertahankan unit registri, komoditas dan per-unit, status aktivasi serta presisi tanggal asal. Tanggal mulai berlaku yang hanya diketahui pada tingkat hari tidak boleh diberi jam00.00 fiktif; gunakan `valid_from_date` dan `date_precision`, sementara `valid_from` tetapnull jika instant tidak diketahui. Metadata parameter tertahan boleh ditampilkan untuk menjelaskan sebab, tetapi itu tidak mengaktifkan perhitungannya.

## Arsitektur produk dan pembagian tanggung jawab

Keputusan stack proyek: **React/TypeScript** untuk form/hasil; **Python FastAPI** untuk API, kontrak, Decimal, orkestrasi dan validasi; **worker Java** untuk OWLAPI/HermiT dan adapter aturan yang telah diuji kompatibilitasnya; SHACL untuk pemeriksaan graph tertutup yang dipilih. SQLite mendukung prototype lokal; migrasi PostgreSQL dibuktikan terpisah sebelum klaim kesiapan produksi. Versi dependensi dipin setelah uji kompatibilitas nyata, bukan berdasarkan tebakan.

FastAPI mendukung validasi request body dari model dan dokumentasi schema. Implementasi wajib memeriksa kesetaraan model Pydantic dengan JSON Schema yang disertakan agar schema publik dan perilaku server tidak berbeda diam-diam. [TECH-FASTAPI]

Alur satu run:

1. Validasi struktur request, authorization, identitas, referensi dan tipe desimal.
2. Bekukan case revision, profil, ontology, rule set, parameter, dan manifest sumber.
3. Normalisasi/deduplikasi dan buat context, snapshot serta resource asesmen bernama.
4. Jalankan klasifikasi OWL yang didukung; buat kandidat kategori per context.
5. Pilih CategoryPolicy dan kelengkapan lokal; bila perlu ajukan pertanyaan lanjutan.
6. Bentuk grup/basis dan fakta temporal menggunakan operasi deterministik yang tercatat.
7. Jalankan reasoning OWL/SWRL melalui kontrak adapter; periksa status konsistensi pada scope yang dipilih.
8. Hitung formula/tabel yang telah diizinkan; rekam angka mentah dan langkah pendukung.
9. Validasi invariant keluaran dan provenance; buat hasil, subtotal yang aman, dan penjelasan dari template.
10. Simpan hasil immutable dan kembalikan ke pengguna.

Tidak ada LLM yang bebas mengganti hukum atau angka di tengah proses ini. Jika LLM dipakai untuk bantuan bahasa kemudian, sumber kesimpulannya tetap hasil engine terstruktur yang sudah diverifikasi.

## API dan state machine

Prefix API `/v1`. Body JSON menggunakan schema versi. Endpoint publik tidak menerima kode aturan, query SPARQL bebas, harga resmi baru, atau URL untuk diunduh server.

| Metode dan rute | Tujuan | Respons utama |
|---|---|---|
| POST `/cases` | Membuat draft kasus dari raw facts | 201, case ID, revision, ETag |
| GET `/cases/{id}` | Membaca kasus milik sesi/peran yang berhak | 200 + ETag;404 jika tidak dapat diakses |
| PUT `/cases/{id}` | Mengganti snapshot draft secara utuh | `If-Match` wajib;200 revision baru atau412 jika stale |
| POST `/cases/{id}/validate` | Validasi schema dan kebutuhan cabang tanpa nominal final | 200 issues/questions;422 untuk struktur tidak sah |
| POST `/runs` | Menilai case revision dan paket versi yang tepat | 202 run ID + job status QUEUED |
| GET `/runs/{id}` | Memeriksa job | 200 QUEUED/RUNNING/SUCCEEDED/FAILED/CANCELLED |
| GET `/runs/{id}/result` | Membaca hasil immutable | 200 ENGINE_RESULT;409 jika belum selesai |
| POST `/scenarios` | Membentuk salinan dari baseline dan perubahan yang dibatasi | 201 scenario/case revision baru;409 jika old value tidak cocok |
| POST `/comparisons` | Membandingkan dua hasil yang diizinkan | 200 perbandingan atau alasan tidak sebanding |
| GET `/profiles` | Profil yang boleh dipilih pada mode ini | 200 versi, cakupan, status |
| GET `/parameters` | Parameter publik yang telah diterbitkan | 200 metadata sumber/cakupan; tidak berisi fakta kasus |
| GET `/sources/{id}` | Metadata/passage publik yang direferensikan | 200 locator, versi, status, URL |
| GET `/runs/{id}/explanation` | Penjelasan dari trace hasil tersimpan | 200; tidak menjalankan ulang secara diam-diam |
| GET `/runs/{id}/export` | Ekspor JSON/PDF hasil dan sumber | 200 file; semua keterbatasan tetap tercantum |
| DELETE `/cases/{id}` | Menghapus data kasus sesuai kebijakan retensi lokal | 204 setelah sukses; hasil terkait mengikuti kebijakan yang diumumkan |

Status job asinkron berbeda dari `execution_status` dalam artefak hasil. Job RUNNING belum memiliki kesimpulan. ENGINE_RESULT selalu SUCCESS atau FAILED; fixture harapan memakai NOT_RUN. Kegagalan worker dicatat sebagai FAILED dengan issue teknis, bukan keluaran fikih.

### Idempotensi, concurrency, dan kegagalan

`Idempotency-Key` merupakan kontrak aplikasi proyek. Untuk POST run/scenario, kunci yang sama dalam sesi dan payload kanonis sama mengembalikan resource yang sama. Kunci sama dengan hash payload berbeda menghasilkan409. Simpan kunci setidaknya selama masa hidup job dan jendela retry yang diumumkan; baseline lokal memilih24jam. Ini tidak diklaim sebagai kewajiban RFC9110.

ETag dan `If-Match` melindungi perubahan kasus dari overwrite versi lama. `If-Match` hilang pada operasi edit menghasilkan428; kondisi tidak cocok412. Semantik conditional request mengikuti RFC9110. [TECH-HTTP]

Gunakan422 untuk request bertipe/nilai tak sah,409 untuk konflik state/dataset/duplicate yang dapat diperbaiki,401 untuk operator belum terautentikasi,403 untuk perubahan sumber yang dilarang,404 untuk resource yang tidak dapat diakses tanpa membocorkan keberadaannya,429 untuk batas request, dan503 jika layanan reasoning belum tersedia. Domain yang belum diketahui tetap respons hasil normal dengan status UNDETERMINED; bukan error server.

Error body memuat `error_id`, `code`, `message`, `field_pointers`, `retryable`, `current_revision` bila aman, dan tindakan berikut. Log tidak menuliskan seluruh fakta finansial untuk menjelaskan kesalahan.

### Penyimpanan minimal

Tabel/record logis: Case, CaseRevision, Run, RunAttempt, Scenario, Comparison, PublishedKnowledgeBundle, SourceVersion, ParameterDataset, IdempotencyRecord, AuditEvent. Graph RDF fakta/hasil dapat disimpan sebagai artefak per run dengan checksum dan manifest. Pemilihan DB tidak mengubah IRI atau identitas logis.

Run memuat hash input kanonis, versi ontology, ruleset, profile, dataset parameter, manifest sumber, konfigurasi/versi mesin, waktu, dan status. Perubahan ruleset tidak mengedit hasil lama. “Hitung dengan versi terbaru” selalu membuat run baru dan menampilkan perubahan versi.

## Privasi dan akses yang proporsional

Fakta keuangan dan agama tidak dikumpulkan di luar kebutuhan asesmen. Pseudonim cukup. Jangan meminta NIK, foto KTP, kata sandi, nomor kartu, nomor rekening, atau lokasi presisi. Bukti dapat berupa metadata/rujukan; unggahan dokumen nyata bukan syarat demo.

Baseline publik yang kelak dibangun harus memilih retensi yang eksplisit. Untuk prototype lokal: data demo tersedia sebagai fixture; kasus baru berada pada sesi sampai pengguna memilih simpan/ekspor. Operator tidak dapat melihat semua kasus hanya karena mengetahui ID. Data kasus tidak dimasukkan ke analitik atau log secara default. Ekspor hanya atas tindakan pengguna yang berhak.

Akses sumber umum dan akses fakta privat dipisah. Tautan sumber publik tidak boleh membawa query yang berisi nilai harta/user ID. Stack trace/internal path tidak tampil pada UI. Penghapusan kasus menghapus raw facts dan artefak turunannya sesuai kebijakan yang terlihat; audit yang tersisa tidak menyimpan detail finansial.

## Pengujian dan bukti kelulusan

Paket produk menyertakan:

- `competency_questions.json`:21 competency questions dari inventory sebagai jejak asal.
- `legacy_test_migration.json`: seluruh114 rancangan kasus lama, termasuk catatan jika input masih mengasumsikan “haul sah” atau “semua syarat sah”. Kasus tersebut bukan pengganti pengujian raw facts.
- `acceptance_tests.json`:71 spesifikasi penerimaan terarah, seluruhnya berstatus NOT_RUN untuk engine.
- `semantic_invariants.json`:35 invariant lintaslapisan yang harus dipenuhi.
- Contoh raw input, skenario, hasil harapan dan perbandingan berlabel sintetis/NOT_RUN.
- `contract_validation_report.json`: hanya pemeriksaan schema, bentuk contoh, referensi internal yang diperiksa, dan mutasi struktur yang benar-benar dijalankan.

Angka ini hasil jumlah artefak yang tersedia, bukan ukuran mutu atau target penambahan rule. Kelulusan schema tidak membuktikan ontology konsisten, SWRL berjalan, atau keputusan zakat benar.

### Gate implementasi

| Gate | Bukti wajib | Bukan bukti yang cukup |
|---|---|---|
| Kontrak | Schema meta-valid; contoh/invalid cases diuji; UI/API setara | JSON bisa dibaca saja |
| Ontology | Profil OWL2DL, konsistensi, satisfiability kelas relevan, entailment/non-entailment yang diharapkan | File berhasil dibuka saja |
| Aturan | Adapter benar-benar menjalankan subset yang didukung; konflik dan built-in diuji | Daftar SWRL di dokumen |
| Perhitungan | Boundary, Decimal, unit, source scope, negatif neto dan pembulatan diuji | Rumus contoh menghasilkan satu angka |
| Temporal | Kalender, cutoff, perubahan saldo dan bukti interval diuji | Tanggal pembelian diisi |
| Provenance | Setiap klaim hasil memiliki langkah, input, rule/axiom dan passage yang tepat | Bibliografi global |
| Produk | Pengguna bisa mengisi fakta, mendapat pertanyaan tepat, memahami hasil parsial dan skenario | Screenshot dashboard |
| Akademik | Empat task terbukti pada kasus raw facts, seluruh modul dikenali, cabang tertahan bekerja benar | Banyak class/rules |
| Publik | Semua gate yang relevan serta review substantif ahli dan operasional sesuai cakupan rilis | Label “profesional” pada UI |

Tes numerik wajib memiliki expected value yang ditetapkan dari sumber/fixture sebelum membandingkan implementasi. Jangan menyalin rumus dari implementasi untuk menghasilkan expected secara otomatis lalu mengklaim validasi independen. Uji teknik schema yang dijalankan saat penulisan paket ini memang memeriksa kontrak sendiri; laporan membatasinya secara eksplisit.

## Milestone Codex dengan keluaran terukur

1. **Bangun fondasi kontrak dan ontology.** Repository dengan schema, import inventory, katalog/manifest, ontology inti, konfigurasi build, dan laporan check dasar. Keputusan domain dari paket tidak boleh diganti tanpa catatan perubahan.
2. **Buktikan satu jalur lengkap.** Kasus panen sederhana dari fakta mentah→T1→T2→T3→skenario T4, dengan trace nyata dan hasil JSON sesuai kontrak. Ini vertical slice pembuktian teknis, bukan pembatasan cakupan akhir.
3. **Implementasikan semua cabang yang disetujui.** Tambahkan modul sesuai policy/rule readiness; setiap cabang tertahan tetap mempunyai perilaku pertanyaan/rujukan yang diuji. Jangan diam-diam menghapus modul dari UI.
4. **Lengkapi reasoning multi-aset dan temporal.** Grup, duplikasi, coverage saham, histori/interval, isolasi skenario, dan total parsial.
5. **Bangun alur pengguna dan operator.** Form adaptif, ringkasan fakta, hasil beralasan, sumber, skenario, ekspor, authorization sesuai mode.
6. **Jalankan gate dan perbaiki cacat.** Laporkan tes yang benar-benar dijalankan, gagal, dan belum dijalankan. Perubahan desain yang diperlukan dicatat dengan alasan, dampak source/policy, dan tes regresi.

Tidak ada janji nol revisi setelah paket diserahkan. Codex harus mengajukan perubahan spesifikasi hanya ketika menemukan konflik nyata, source yang berubah, atau bukti uji yang menyangkal asumsi. Koreksi teknis yang tidak mengubah makna domain dapat dikerjakan langsung dan dicatat. Perubahan metode zakat atau default tidak boleh dilakukan diam-diam demi membuat tes lulus.

## Contoh end-to-end yang disertakan

`sample_case.json` berisi subjek sintetis dan satu panen gabah653kg dengan hak yang jelas, irigasi alami, tanpa biaya yang hendak dikurangkan, unit yang sudah sesuai fixture, dan grup lengkap. Dengan parameter fixture653kg dan0,10, hasil yang diharapkan65,3kg. `sample_scenario.json` mengubah jumlah menjadi652kg sehingga hasil alternatif tidak mencapai nisab. Perbandingan expected bernilai−65,3kg jika semua konteks lainnya tetap kompatibel.

Semua contoh hasil menggunakan `artifact_kind=EXPECTED_OUTPUT_FIXTURE`, `execution_status=NOT_RUN`, dan `EXPECTED_NOT_RUN` pada langkah. Angka parameter fixture dipakai untuk memeriksa kontrak dan menjadi target pengujian implementasi. Batas `>=653` dinyatakan sebagai pilihan interpretasi profil dari definisi minimum pada Pasal1(6) bersama Pasal14(1); redaksi Pasal14(3) memakai “melebihi”, sehingga perbedaan redaksi ini harus terlihat dalam dossier dan tidak dianggap kutipan literal ambang inklusif. Waktu panen bersumber dari Pasal15, bukan Pasal14. File ini tidak boleh disajikan kepada user publik sebagai hasil yang telah dijalankan atau bukti ahli.

## Referensi teknis

- **TECH-JSONSCHEMA:** [JSON Schema Validation Draft2020-12](https://json-schema.org/draft/2020-12/json-schema-validation), bagian6 untuk assertion struktur dan bagian7 untuk format. Diakses13Desember2026.
- **TECH-HTTP:** [RFC9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), conditional requests/If-Match dan status412/422. Diakses13Desember2026.
- **TECH-FASTAPI:** [FastAPI — Request Body](https://fastapi.tiangolo.com/tutorial/body/), Results dan Automatic docs. Diakses13Desember2026.
- **TECH-PROV:** [W3C PROV-O](https://www.w3.org/TR/prov-o/), konsep Entity/Activity/Agent dan relasi provenance. Diakses13Desember2026.

Dasar zakat dan keputusan per kategori mengikuti dossier pengetahuan utama paket. Product spec tidak menjadi sumber baru untuk mengesahkan rumus atau memperbarui fatwa/regulasi.


# Sumber, keterlacakan, dan posisi penelitian

## Temuan baru yang mengubah inventory

Naskah asli SK Ketua BAZNAS Nomor 15 Tahun 2026 berhasil diambil dari host BAZNAS dan dibaca. Halaman 4 memuat nilai tahunan/bulanan, spesifikasi emas, dasar harga, kadar, basis bruto, serta waktu penunaian. Halaman 5 menetapkan berlakunya keputusan sejak tanggal ditetapkan, 21 Februari 2026. Halaman 4 dan 5 juga diperiksa secara visual. Angka dalam registry harus menunjuk diktum yang sesuai, bukan sekadar artikel yang menyebut nomor SK. URL, ukuran byte, dan SHA-256 naskah berada pada manifest sumber primer.

Pemakaian label “2026” sebagai satu-satunya kunci parameter dinyatakan tidak cukup. Sistem memisahkan tanggal penilaian hukum, periode pelaporan, tanggal penerimaan, tanggal observasi harga, tanggal penerbitan, dan interval berlakunya sumber. Penilaian bertanggal sebelum 21 Februari tidak otomatis memakai SK ini. Perhitungan tahunan menurut profil yang dipilih harus menyebut profilnya; paket tidak menyatakan perubahan berlaku surut atau menentukan pembagian periode secara sepihak.

BAZNAS menjelaskan dasar 14 karat pada publikasi resminya tanggal 24 Februari 2026. Berita resmi MUI tanggal 2 Maret 2026 mencatat bahwa Komisi Fatwa masih mengkaji kadar karat dan saat itu belum memberi rekomendasi kepada pihak luar. Kedua pernyataan ini dipertahankan sebagai catatan bertanggal. Penelusuran ini tidak membuktikan bahwa tidak pernah ada perkembangan sesudahnya. Keputusan sistem harus diberi atribusi kepada profil BAZNAS, tanpa menyatakannya sebagai kesepakatan seluruh pihak. Sumber: [BAZNAS, 24 Februari 2026](https://baznas.go.id/news-show/BAZNAS_RI_Tetapkan_Nisab_Zakat_Penghasilan_dan_Jasa_2026_Rp7.640.144_per_bulan/3777) dan [MUI, 2 Maret 2026](https://mui.or.id/baca/berita/komisi-fatwa-mui-masih-kaji-nisab-zakat-pendapatan-versi-baznas).

Untuk fitrah 2026, siaran resmi BAZNAS 3 Februari mengaitkan angka Rp50.000 dengan layanan BAZNAS dan memberi ruang penyesuaian lembaga daerah/LAZ. Karena itu angka tersebut tidak diubah menjadi tarif tunggal wajib bagi semua wilayah. Naskah asli SK 14/2026 belum dipastikan dalam paket; status buktinya berbeda dari SK 15/2026 yang sudah diperoleh. Sumber: [siaran BAZNAS fitrah 2026](https://baznas.go.id/news-show/Ramadan_2026__BAZNAS_RI_Tetapkan_Zakat_Fitrah_Rp50_Ribu/3708).

## Kualitas sumber: penerbit saja belum cukup

Penilaian sumber mencakup jenis dokumen, objek yang diatur, versi, locator, dan kesesuaian proposisi. Domain resmi membantu asal-usul, tetapi tidak menjamin semua artikel populer bebas salah ketik atau penyederhanaan. Naskah peraturan/fatwa yang asli, publikasi resmi sebuah keputusan, dan artikel penjelas harus dibedakan. Ketentuan spesifik tidak boleh diturunkan hanya dari judul halaman.

Registry harus menyimpan: ID sumber; judul; penerbit; jenis; tanggal terbit; versi; URL asal; tanggal akses; status akses; locator pasal/diktum/halaman/nomor hadis; ringkasan proposisi yang dipakai; peran sumber; scope; hubungan amandemen; hash berkas jika arsip lokal ada; serta status penelaahan. Hash tidak boleh dibuat untuk dokumen yang belum diambil. Tanggal akses bukan tanggal berlaku. Tautan yang dapat dibuka bukan bukti bahwa klaim tertentu terdapat di dalamnya.

Status penelaahan dibedakan menjadi `DISCOVERED`, `PASSAGE_READ`, `PRIMARY_DOCUMENT_ARCHIVED`, `TECHNICALLY_MAPPED`, dan `EXPERT_REVIEWED`. Sebuah sumber boleh memiliki lebih dari satu penanda yang terpisah. Sistem tidak mengubah `TECHNICALLY_MAPPED` menjadi `EXPERT_REVIEWED` karena tes berhasil.

## Kontrak penjelasan

Setiap kesimpulan mempunyai graph dukungan yang dapat diperiksa. Rantai minimal adalah identitas fakta/input yang dipakai → normalisasi/agregasi jika ada → evaluasi kriteria atau inferensi → keputusan → perhitungan → sumber serta parameter yang relevan. Urutan ini adalah struktur dukungan; tidak boleh diklaim sebagai urutan eksekusi mesin jika rekamannya tidak tersedia.

Empat jenis bukti eksekusi utama:

| Jenis | Bukti yang harus ada | Klaim yang dilarang |
|---|---|---|
| RULE_FIRING | Event mesin yang benar-benar tertangkap, ID aturan dan binding pada run yang sama | Mengisi log ini dari daftar aturan yang mungkin terkait |
| SWRL_SUPPORT_WITNESS | Seluruh atom badan dengan binding yang benar dan head yang teramati pada run tersebut; provenance premis disertakan | Menyebut witness sebagai catatan urutan rule firing |
| OWL_ENTAILMENT | Entailment yang diperiksa beserta aksioma/justifikasi yang tersedia | Menyatakan sebab tunggal jika ada beberapa justifikasi atau belum ada justifikasi |
| CALCULATION | Operand, unit, formula ID, versi, nilai sebelum pembulatan, keluaran dan log eksekusi | Menyebut hitungan manual fixture sebagai hasil mesin yang sudah berjalan |

Tautan rule ke sumber adalah bagian desain. Bukti bahwa rule itu mendukung hasil tertentu adalah bagian runtime. Kedua hal ini harus hadir. Jika dukungan suatu klaim tidak dapat dibangun, keluaran menandai `TRACE_INCOMPLETE`; aplikasi tidak boleh mengarang alasan yang terdengar masuk akal.

PROV-O menyediakan kosakata untuk entitas, aktivitas, dan agen asal-usul. Kosakata tersebut tidak otomatis menghasilkan pembuktian reasoning. Implementasi harus mencatat dan menghubungkan aktivitas yang nyata. Sumber: [PROV-O](https://www.w3.org/TR/prov-o/). SWRLAPI menyediakan API aturan dan engine terpisah; jaminan lengkap tentang firing trace tidak diasumsikan dari dokumentasi API. Sumber: [SWRLAPI](https://github.com/protegeproject/swrlapi).

## Posisi terhadap penelitian terdahulu

Penelusuran berikut adalah pembandingan terarah untuk perancangan, bukan tinjauan sistematis seluruh publikasi. Kesimpulan “belum pernah ada” tidak dibuat.

| Penelitian | Yang benar-benar dibaca | Temuan relevan dan implikasi proyek |
|---|---|---|
| Harun, Nordin, Hussain, Ontology of Zakat Management System, KMICe 2008 | Full text enam halaman; bagian metodologi, model dan kesimpulan | Menggunakan METHONTOLOGY dan OWL untuk istilah/manajemen zakat, dengan lingkup pengumpulan dan penyaluran. Proyek ini dapat memakai pola dokumentasi konsep, tetapi harus membuktikan asesmen kewajiban kasus, aturan operasional Indonesia, dan skenario secara terpisah. [Naskah](https://repo.uum.edu.my/11364/1/353-358-CR155.pdf) |
| Dharmawan dan Meidia, Analisis Perbandingan Performa Sistem Pakar Zakat menggunakan Algoritma Rule-Based dan Algoritma Rete Berbasis Web | Full text tujuh halaman; khusus desain dan pengujian | Sudah membahas kalkulasi zakat berbasis aturan dan penjelasan, sehingga menghitung banyak jenis zakat saja bukan klaim kebaruan. Untuk proyek ini perlu evaluasi entailment, provenance, kasus data tidak lengkap, dan isolasi skenario. Tahun terbit harus dicatat dengan cermat: edisi PDF Juni 2015, metadata halaman jurnal 22 Agustus 2016. [Naskah](https://ejournals.umn.ac.id/index.php/SK/article/download/447/398) |
| Alhakim, Wulaningrum, Utomo, Desain Ontologi Fikih Zakat Kitab Al-Ghayah Wa At-Taqrib Menggunakan Protégé | Metadata dan abstrak halaman penerbit; full text belum berhasil diambil | Menunjukkan topik ontology fikih zakat telah diteliti. Tidak ada klaim mengenai hasil uji reasoner atau kualitas implementasinya di luar isi yang berhasil dibaca. [Penerbit](https://proceeding.unpkediri.ac.id/index.php/stains/article/view/9048) |

Kontribusi yang **ditargetkan**, bukan hasil penelitian yang sudah terbukti: model asesmen berprofil dan berbatas waktu; penjelasan berbasis dukungan aktual; pengelolaan ketidakpastian yang eksplisit; dan reasoning lintas aset/skenario. Klaim tersebut diterima hanya jika artefak dan evaluasinya menunjukkan kemampuan itu.

## Desain evaluasi akademik

Pertanyaan penelitian yang layak diuji: apakah representasi ini menjawab competency questions yang dipilih dengan hasil yang konsisten, alasan yang dapat diaudit, dan penanganan data kurang yang tepat? Pembanding sederhana dapat berupa kalkulator kategori tanpa ontology. Bandingkan kemampuan, bukan hanya waktu eksekusi.

Ukuran evaluasi: proporsi competency questions yang memiliki jalur uji; proporsi kasus dalam scope yang menghasilkan keputusan sesuai oracle; ketepatan abstention pada kasus tidak lengkap/konflik; kelengkapan keterlacakan per kesimpulan; ketahanan terhadap duplikasi/perubahan skenario; serta waktu dan memori pada dataset yang dinyatakan. Jangan menghitung kasus yang sengaja di luar scope sebagai “benar” hanya karena semuanya ditolak. Laporkan decision coverage dan decision correctness secara terpisah. Tidak menggunakan persentase keyakinan fikih yang tidak mempunyai metode kalibrasi.

Oracle awal bersumber pada ketentuan yang eksplisit, kasus sintetis dengan asumsi tercatat, serta hitungan manual yang dapat direproduksi. Oracle mandiri ahli tetap ditunda sesuai tahap proyek. Pengembang tidak boleh menulis nilai harapan dari output program yang sedang diuji lalu menyebutnya verifikasi independen. Periksa batas bawah/tepat/atas nisab, perubahan satu fakta, kasus salah sumber, serta hilangnya rule kritis. Daftar uji dapat diperluas untuk bug konkret tanpa menargetkan jumlah tertentu.

## Pemutakhiran sumber dan kebijakan

Sumber baru melalui tahap ditemukan → dibaca locator relevannya → dibandingkan dengan versi sebelumnya → dampak ke aturan/parameter diuji → profil baru dirilis. Profil lama tetap tersedia untuk reproduksi laporan. Hasil lama tidak ditulis ulang diam-diam. Jika sumber lama dicabut, tambahkan hubungan `supersededBy` dan batas penerapannya; laporan historis tetap menyatakan versi yang digunakan.

Lampiran sumber primer pada paket dibatasi pada dokumen peraturan/keputusan yang menjadi bukti implementasi. Artikel, fatwa, dan penelitian ditelusuri melalui registry serta locator; keberadaan tautan tidak dinyatakan sebagai izin menggandakan seluruh isinya. Penilaian PDF pemerintah di paket adalah pembacaan dokumen pada host penerbit, bukan autentikasi tanda tangan digital secara kriptografis.


# Kontrak pelaksanaan untuk Codex

## Arsitektur yang dipilih

Baseline menggunakan antarmuka React/TypeScript; API dan orkestrasi Python/FastAPI; kalkulasi uang dan besaran dengan Decimal; validasi JSON Schema serta SHACL; worker Java untuk OWLAPI/HermiT dan worker aturan SWRLAPI/Drools; penyimpanan lokal SQLite untuk prototype. PostgreSQL merupakan target saat multiuser publik, dengan migrasi dan pengujian tersendiri. Ini keputusan rekayasa proyek, bukan klaim bahwa kombinasi tersebut satu-satunya pilihan yang benar.

Pemilihan beberapa runtime memiliki biaya: instalasi, kontrak serialisasi, dan kompatibilitas dependensi lebih rumit. Pemisahan dipilih agar komponen OWL DL dan engine SWRL tidak diasumsikan mempunyai kemampuan yang sama. Untuk mengendalikan beban, seluruhnya berada di satu repository, dijalankan melalui satu perintah lokal; worker awal boleh berupa proses baris-perintah JSON, tanpa message broker atau sistem layanan terdistribusi. Kubernetes, microservices publik, pencarian vektor, LLM pembuat putusan, dan payment gateway tidak menjadi prasyarat prototype.

Versi dependensi tidak dikarang dalam spesifikasi. Langkah pertama implementasi adalah membuktikan pasangan versi yang kompatibel untuk model mini, lalu mengunci versi, file lock, dan lingkungan eksekusinya. Ini pekerjaan teknik terukur, bukan izin mengubah kontrak domain. Bila dependency tree OWLAPI/HermiT dan SWRLAPI berbenturan, proses worker terpisah mempertahankan kontrak yang sama; tidak boleh diam-diam menurunkan ontology ke OWL RL lalu mengklaim pengujian SROIQ(D).

Dasar teknis: [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/); [SWRLAPI/Drools](https://github.com/protegeproject/swrlapi-drools-engine) mendeskripsikan engine OWL 2 RL dan SWRL. Berkas ontology core untuk pemeriksaan OWL 2 DL dipisahkan dari serialisasi rules. Persyaratan SROIQ(D) berarti penggunaan konstruk yang sah dan bermakna; bukan menambah role chain atau nominal tanpa kebutuhan hanya agar semua huruf muncul.

## Aliran pemrosesan wajib

1. Bekukan input kasus, versi schema, profil, dan permintaan task dalam case snapshot.
2. Validasi tipe, rentang, identitas, serta struktur. Tolak kesalahan sintaks/nilai; pertahankan ketidaktahuan yang sah.
3. Bekukan profil dan versi registry referensi yang diminta. Seleksi parameter per kategori dilakukan setelah kategori kandidat diketahui; pada tahap ini jangan menebak kategori dari angka yang tersedia.
4. Bentuk individu bernama yang dibutuhkan untuk konteks, hasil klasifikasi, kriteria, kelompok, dan aktivitas. Jangan mengandalkan SWRL standar untuk membuat individu baru.
5. Lakukan klasifikasi semantik OWL dan aturan T1 yang sesuai. Ambiguitas menghasilkan pertanyaan pembeda atau jalur review.
6. Pilih kebijakan kategori serta parameter yang cocok, lalu bentuk kelompok dengan keanggotaan eksplisit; lakukan normalisasi, deduplikasi, agregasi, dan evaluasi waktu sesuai kontrak. Rekam alasan pemilihan parameter dan kandidat yang ditolak. Semua operasi menghasilkan provenance.
7. Evaluasi kriteria kategori, lalu aturan kewajiban melalui bridge yang didefinisikan. Kriteria gagal, tidak perlu, dan belum diketahui diperlakukan berbeda.
8. Jalankan kalkulasi hanya pada jalur yang diizinkan. Buat alternatif bersyarat secara terpisah jika kontrak mengizinkannya.
9. Jalankan pemeriksaan konsistensi akhir dan validasi keluaran. Kontradiksi atau trace tidak lengkap menjadi kegagalan terkontrol.
10. Ambil hasil dan dukungannya melalui query yang terikat run/context. Format penjelasan pengguna tanpa menambah klaim di luar graph dukungan.

Urutan rinci dan aturan pertukaran fakta ada pada spesifikasi ontology. Tidak ada loop tak terbatas antarworker; dependensi fase harus berarah. Hasil hilir tidak dipakai kembali sebagai fakta mentah hulu. Sebuah run mencatat tahapan yang benar-benar dilakukan, termasuk fase yang dilewati.

## Integrasi Protégé

Paket implementasi harus menyediakan ontology core dan modul impor lokal dengan namespace serta version IRI konsisten. Pengguna dapat membukanya di Protégé tanpa mengambil sumber remote yang tidak terkendali. Protégé digunakan untuk melihat hierarki, aksioma, individual kasus, dan hasil reasoner; tidak dianggap sebagai bahasa ontology atau backend aplikasi.

Hasil yang perlu disediakan: screenshot atau rekaman pembukaan ontology pada lingkungan yang benar-benar tersedia; laporan OWL 2 DL profile check; daftar kelas unsatisfiable; status konsistensi; dan uji entailment positif/negatif. Parsing RDF/XML/Turtle saja tidak memenuhi syarat tersebut. Jika GUI Protégé belum dijalankan, laporan harus menyebutnya walaupun OWLAPI berhasil membuka berkas.

Untuk SWRL, laporan terpisah memuat engine dan versi, rule yang dimuat, built-in yang didukung, keluaran yang teramati, serta batas pencatatan provenance. Rule tidak boleh diberi status executable karena teksnya tampak seperti SWRL. Semua variabel harus terikat pada individu/data yang sesuai dan rule dalam scope kebijakan yang benar.

## Milestone dengan keluaran konkret

| Tahap | Keluaran | Gerbang lulus |
|---|---|---|
| M0 — Bootstrap teknik | Lingkungan terkunci, pemuatan model mini, satu inferensi OWL dan satu inferensi SWRL, bridge fakta | Perintah dapat diulang; kedua engine menghasilkan fakta yang diharapkan; batas trace dinyatakan |
| M1 — Core dan validasi | TBox/ABox, katalog aturan, bentuk input dan sumber | Profile check serta uji konsistensi; unknown tidak menjadi false; kategori terikat konteks |
| M2 — Jalur lengkap awal | Kasus fitrah dan pertanian, dari fakta mentah ke sumber dan hasil | Satu kasus positif, negatif, data kurang, dan skenario per jalur; antarmuka belum diperlukan |
| M3 — Seluruh domain | Seluruh sebelas modul dan guard cabang yang ditahan; uang, logam, niaga, pendapatan, ternak dan lainnya | Setiap task/domain mempunyai bukti uji; aturan yang ditahan tidak menghasilkan nominal final |
| M4 — Aplikasi | Form adaptif, hasil, sumber, skenario, ekspor | Pengguna dapat menyelesaikan kasus tanpa mengisi kesimpulan hukum; hasil API sama dengan tampilan |
| M5 — Paket akademik | Demo, laporan, cara reproduksi, keterbatasan dan data uji | Semua gate akademik terpenuhi; status pengujian dan dukungan sumber tidak dilebihkan |
| M6 — Persiapan publik | Review ahli pada cakupan aktif, operasional parameter, uji keamanan dan akses, pemeliharaan | Gate publik dipenuhi untuk cakupan yang benar-benar dirilis |

Tahap awal bukan pengurangan tujuan empat task atau sebelas modul. Ia merupakan urutan implementasi agar kesalahan fondasi ditemukan sebelum seluruh sistem bergantung padanya. Codex harus melanjutkan pekerjaan yang sudah diotorisasi sampai kriteria tahap yang diminta terpenuhi, tanpa meminta persetujuan untuk setiap perbaikan rutin.

## Kriteria kualitas dan pengujian

**Semantik:** ontology berada dalam profil yang diminta; tidak ada kontradiksi yang tak dijelaskan; kelas bernama yang seharusnya dapat diisi tidak unsatisfiable; entailment sesuai kasus; tidak ada kebocoran antarcontext/profil/skenario. Keberhasilan konsistensi saja tidak membuktikan klasifikasi benar.

**Pengetahuan:** semua rule terhubung ke proposisi dan locator; pilihan default serta alternatif eksplisit; sumber bertanggal serta parameter sepadan; contoh sintetis tidak dilabel harga aktual. Cakupan aturan yang menghasilkan keputusan dihitung terpisah dari aturan yang mengarahkan review.

**Perhitungan:** batas nisab menggunakan perbandingan yang ditetapkan; konversi tidak dilakukan tanpa dasar; angka presisi dan pembulatan tercatat; unit ternak/berat/liter/uang tidak dijumlahkan bersama; basis negatif tidak diam-diam menghasilkan zakat negatif. Rumus tidak diulang di frontend.

**Produk:** label input dapat dipahami; pertanyaan hanya muncul jika relevan; pengguna mendapat alasan mengapa fakta diminta; total parsial ditandai; status error berbeda dari putusan belum wajib. Navigasi keyboard, pembacaan label, dan tampilan seluler diuji pada alur utama.

**Reproduksi:** input, profil, parameter dan artefak versi sama menghasilkan hasil substantif yang sama. Urutan rule firing boleh berbeda tanpa mengubah kesimpulan; ID aktivitas/waktu eksekusi yang baru tidak dihitung sebagai perubahan substantif. Cache harus memasukkan versi profil, rules, ontology, parameter, input, serta mode evaluasi dalam kuncinya.

**Target kinerja rekayasa awal, belum terukur:** satu kasus interaktif hingga 50 objek dan 1.000 peristiwa ditargetkan selesai dalam 5 detik pada lingkungan benchmark yang dicatat, setelah worker siap. Batas sementara 2 MiB per request dan timeout run 30 detik mencegah pekerjaan tidak terkendali. Angka ini target konfigurasi, bukan hasil benchmark; sesuaikan berdasarkan pengukuran tanpa mengurangi ketepatan reasoning. Run yang timeout berstatus kegagalan eksekusi, tidak dianggap tidak wajib.

## Data dan akses

Mode akademik memakai data sintetis dan ID pseudonim. Nama lengkap, NIK, nomor rekening, login bank, alamat lengkap, dan foto identitas tidak diperlukan untuk empat task. Nilai, waktu, status hak, dan informasi agama yang relevan tetap harus diperlakukan sebagai data sensitif ketika dipakai pada kasus nyata.

Mode konsultasi tanpa akun adalah pilihan awal. Kasus disimpan hanya sepanjang sesi atau diekspor atas tindakan pengguna. Jika penyimpanan lintas sesi dibuat, persetujuan, masa simpan, penghapusan, serta kontrol akses harus jelas. Log operasional tidak berisi ledger/identitas lengkap; log keputusan disimpan terpisah dari log diagnostik dan aksesnya dibatasi.

Pengguna umum boleh mengubah fakta dan membuat skenario. Operator boleh membantu memasukkan kasus dengan kewenangan yang diberikan pengguna. Pengelola pengetahuan boleh menyiapkan versi profil/parameter, tetapi publikasi versi membutuhkan hasil pemeriksaan yang tercatat. Role aplikasi bukan gelar ahli dan tidak membuat seseorang otomatis berwenang menetapkan hukum baru.

Pengujian keamanan publik mencakup isolasi kasus antar pengguna, autentikasi operator, pembatasan request, pelindungan ekspor, sanitasi masukan, penggunaan HTTPS, pengelolaan rahasia, cadangan dan pemulihan, serta kebijakan retensi. Ini syarat teknis proyek, bukan klaim kepatuhan hukum lengkap. Review kewajiban perlindungan data dilakukan sebelum layanan publik menerima data pribadi.

## Aturan perubahan dan sumber kebenaran

Dalam handoff ini, katalog, kontrak, dan keputusan baseline merupakan spesifikasi; workbook v0.2 disertakan sebagai rekam jejak. Penjelasan lama yang bertentangan dengan koreksi eksplisit baseline tidak digunakan. Pada implementasi, artefak OWL/aturan/parameter yang ditetapkan sebagai sumber kebenaran harus mempunyai satu arah sinkronisasi ke katalog dan dokumentasi; spreadsheet hasil ekspor bukan salinan paralel yang boleh diubah bebas tanpa migrasi.

Setiap perubahan makna mencatat ID keputusan, alasan, sumber, objek terdampak, migrasi, dan tes regresi. Perbaikan editorial atau nama tidak boleh mengubah hasil hukum tanpa catatan. Update sumber tidak mengubah laporan historis yang sudah dibekukan. Branch eksperimen atau profil alternatif tidak langsung menjadi default.

Jika Codex menemukan konflik antarfile, prioritaskan kontrak status/API yang konsisten, keputusan domain yang mempunyai sumber spesifik, dan catatan koreksi terakhir. Buat issue desain yang menunjukkan konflik konkret; jangan mengisi kekosongan dengan asumsi hukum. Perbaikan kompatibilitas teknis boleh dilakukan dan didokumentasikan tanpa menunggu konfirmasi, selama makna dan persyaratan pengguna tetap terjaga.

## Definisi selesai

Pekerjaan implementasi akademik selesai ketika seluruh empat task berjalan untuk cakupan kasus yang didefinisikan; seluruh modul mempunyai perilaku yang benar termasuk abstention spesifik; ontology dan rules diuji dengan engine nyata; hasil mempunyai dukungan dan sumber; skenario terisolasi; dan langkah reproduksi berhasil dari lingkungan bersih. Tidak ada syarat jumlah 200 SWRL, jumlah class tertentu, atau klaim bahwa semua perbedaan pendapat telah selesai.

Laporan akhir Codex harus memisahkan: file yang dibuat; pemeriksaan yang benar-benar dijalankan; tes yang lulus/gagal; tes yang belum dapat dijalankan; dan masalah pengetahuan yang tetap terbuka. Uji kontrak dalam handoff ini tidak boleh disalin sebagai laporan keberhasilan aplikasi. Kesiapan publik baru dinyatakan pada tahap M6 untuk scope yang telah divalidasi.


# Self-evaluation dan batas bukti

Evaluasi dilakukan pada baseline spesifikasi 13 Desember 2026. Hasil di bawah adalah pemeriksaan artefak yang disertakan, bukan janji bahwa implementasi nanti bebas revisi.

## Hasil aktual

| Pemeriksaan | Hasil aktual | Yang dibuktikan | Yang tidak dibuktikan |
|---|---|---|---|
| Kontrak produk | 44 PASS, 0 FAIL | Schema, payload contoh, mutasi input salah, tanggal, ID, metadata parameter, dan batas klaim bukti | Kebenaran seluruh fikih atau eksekusi server/UI |
| Ontology referensi | 40 PASS, 0 FAIL | OWL 2 DL profile, konsistensi HermiT, satisfiability, entailment/kontra kasus, aksioma ablation, dan query pada fixture | Seluruh aturan SWRL atau aplikasi telah berjalan |
| Integritas lintas artefak | 45 PASS, 0 FAIL | Kesesuaian ID, migrasi, sumber, parameter, vocabulary bridge, hash, dan padanan serialisasi | Validasi independen seorang ahli |
| Spesifikasi pengetahuan | PASS pada pemeriksaan struktur yang dicatat | Kelengkapan ID aturan/policy/gap, 14 cabang kriteria, 41 parameter, 33 record ternak, tanggal dan band | Seluruh 23 gap ilmiah telah ditutup |
| Skenario penerimaan bisnis | 71 spesifikasi, NOT_RUN | Kasus dan perilaku yang harus diperiksa sudah ditulis | 71 kasus engine telah lulus |
| Kasus lama | 114 kasus dipertahankan, engine NOT_RUN | Jejak migrasi dan perubahan oracle dapat diaudit | Output lama merupakan otoritas kebenaran baru |

Angka pemeriksaan dari kelompok berbeda tidak dijumlahkan menjadi skor akurasi. Sebagian memeriksa artefak yang sama dari sudut berbeda. Keberhasilan struktur tidak membuktikan seluruh keilmuan benar.

## Masalah yang ditemukan dan diperbaiki sebelum handoff

1. **Keputusan berpotensi bocor antar konteks.** Kategori hasil dipindahkan ke ClassificationResult; syarat kategori ditempatkan pada CategoryPolicy milik profil. Snapshot historis tidak menerima putusan hukum global.
2. **Status berbeda tercampur.** Keputusan, input, kesiapan metode, eksekusi, kelengkapan dan cakupan emiten dipisahkan. Konflik kriteria mempunyai vocabulary sendiri dan memblokir keputusan final.
3. **Asumsi tanggal berlaku dari judul tahun.** SK 15/2026 ditautkan ke naskah asli dan mulai berlaku 21 Februari; tidak dianggap otomatis retroaktif sejak 1 Januari.
4. **Parametrisasi uang fitrah terlalu cepat menjadi final.** P30 tetap review-only sampai dokumen dan scope cukup. Keputusan ini tidak mematikan jalur massa yang memakai P28/P29. Oracle lama terkait diubah statusnya melalui disposition, bukan dihapus.
5. **Validator tanggal tidak aktif pada percobaan awal.** Pemeriksa format dikonfigurasi eksplisit; tanggal 30 Februari dan waktu tanpa offset kini ditolak.
6. **Semua besaran sempat dianggap nonnegatif.** Aset dan zakat tetap nonnegatif, tetapi kerugian atau basis neto negatif dapat direpresentasikan. Hasil tidak otomatis berubah menjadi zakat negatif.
7. **Kewajiban belum menjadi premis kalkulasi pada contoh.** Dukungan R009/R010 ditambahkan sebelum kalkulasi; jumlah tidak menjadi sumber balik untuk mengarang keputusan.
8. **Bukti aturan berisiko disebut firing tanpa event.** RULE_FIRING dibatasi pada event nyata; witness dan entailment dibedakan dari event engine.
9. **Metadata parameter dipaksa selalu angka dan timestamp.** Kontrak kini menyimpan nilai decimal, datetime, seri, atau referensi, termasuk tanggal dengan presisi aslinya dan null. Tidak ada timestamp atau nilai nol buatan.
10. **Input kelompok belum cukup untuk beberapa cabang.** Identitas event panen, musim, siklus usaha dan anggota scope kelengkapan ditambahkan sebagai pertanyaan kondisional. API total/rincian menggunakan XOR setelah rekonsiliasi di UI.
11. **Uji serialisasi terlalu ketat pada lexical form decimal.** Turtle dapat menulis nilai setara sebagai 0.0 sementara RDF/XML menulis 0. Pemeriksaan lintas format kini menormalisasi lexical form xsd:decimal saja, lalu memeriksa graph isomorphism; perbedaan node, tipe atau properti tidak diabaikan.
12. **Profil operasional belum menjadi konfigurasi yang eksplisit.** profile_manifest.json mengunci identitas, 21 keputusan dan 14 cabang untuk materialisasi runtime. Profil ini dibedakan dari 69 individual kosakata tetap pada schema referensi.
13. **Hambatan nominal sempat menghapus kesimpulan kewajiban.** Blocker kini mengikuti task. Jika T2 terbukti independen tetapi tarif konversi uang hanya menghalangi T3, sistem mempertahankan ESTABLISHED dan menahan nominal. Jika tarif juga diperlukan untuk membuktikan surplus, hambatan mencakup T2 dan T3. Representasi output diperjelas: perhitungan final yang belum tersedia tidak diterbitkan; array kosong atau estimasi bersyarat tidak diganti dengan angka nol maupun field API semu.

## Ruang yang belum diuji

Belum dijalankan: parser/eksekusi 33 rule pada SWRLAPI/Drools, parity worker produksi, rule ablation SWRL, seluruh acceptance bisnis, SHACL secara semantik, GUI Protégé, API server dan UI, benchmark target kinerja, keamanan publik, serta review ahli independen. Laporan reasoner menyebut versi yang benar-benar dipakai untuk smoke test; versi tersebut belum dipilih sebagai dependency produksi.

## Keputusan kelayakan

Baseline ini **layak menjadi input implementasi akademik yang terarah**: empat task, model, status, kontrak, sumber, batas otomatisasi dan kriteria pengujian sudah konkret. Tidak layak diberi label aplikasi selesai, validasi fikih menyeluruh, bebas revisi, atau siap publik. Langkah berikutnya adalah membuktikan bridge dan aturan pada M0, kemudian menyelesaikan M1–M5 sesuai kontrak. Uji implementasi yang mengungkap bug harus menghasilkan perbaikan, bukan dipaksa cocok dengan klaim finalitas desain.

Register gap menyelesaikan pertanyaan **apa yang dilakukan sistem ketika pengetahuan belum cukup**. Ia tidak menyelesaikan seluruh perbedaan fikih itu sendiri. Kemampuan untuk menahan putusan disertai alasan merupakan bagian desain expert system, tetapi tetap harus dilaporkan bersama decision coverage agar sistem tidak terlihat akurat hanya karena menolak banyak kasus.


# Lampiran: competency questions

Pertanyaan ini diwarisi dari inventory dan harus dibuktikan pada model kanonik melalui pemetaan migrasi. Nama lama pada berkas detail tidak boleh digunakan untuk menciptakan properti global yang sudah dikoreksi.

| ID | Task | Pertanyaan kemampuan |
|---|---|---|
| CQ01 | T1 | Kategori apa yang sesuai dengan aset, aktivitas dan tujuan kepemilikan? |
| CQ02 | T1 | Apa beda arus penghasilan dan stok tabungan yang terkait? |
| CQ03 | T1 | Apakah suatu temuan benar-benar kandidat rikaz? |
| CQ04 | T2 | Syarat apa yang berlaku pada kategori dan periode ini? |
| CQ05 | T2 | Apakah basis memenuhi nisab dengan unit yang tepat? |
| CQ06 | T2 | Apa yang terjadi jika haul belum tercapai atau datanya kosong? |
| CQ07 | T2 | Mengapa satu kasus belum dapat diputuskan? |
| CQ08 | T3 | Bagaimana memilih metode, kadar, parameter yang berlaku? |
| CQ09 | T3 | Bagaimana basis niaga atau industri dihitung? |
| CQ10 | T3 | Apa keluaran ternak dalam satuan ekor dan jenis? |
| CQ11 | T4 | Aset mana yang memang diatur untuk digabung? |
| CQ12 | T4 | Adakah tumpang tindih data atau potensi kewajiban ganda? |
| CQ13 | T4 | Apa dampak perubahan nilai, kuantitas, atau waktu? |
| CQ14 | T1,T2,T3,T4 | Sumber dan rule apa yang benar-benar mendukung hasil? |
| CQ15 | T2,T3 | Apakah parameter berasal dari versi yang berlaku? |
| CQ16 | T1,T2,T4 | Apakah harta gadai tetap masuk kelompok milik pemberi gadai? |
| CQ17 | T2,T3 | Bagaimana sistem menetapkan ulang haul jika saldo grup sempat turun di bawah nisab? |
| CQ18 | T1,T3,T4 | Bagaimana tujuan saham, sektor emiten dan cakupan zakat perusahaan memengaruhi hasil? |
| CQ19 | T2,T3 | Apakah biaya dan kewajiban telah masuk dalam basis atau dihitung ulang? |
| CQ20 | T2,T3 | Apa yang terjadi jika bruto dan neto penghasilan atau basis perusahaan berbeda hasil? |
| CQ21 | T1,T2 | Bagaimana membedakan luqatah, dugaan cagar budaya dan rikaz sah? |


# Lampiran: keputusan kebijakan

Ini ringkasan untuk review. Scope, alternatif, dan boundary behavior lengkap ada pada policy_decisions.json dan SOP domain.

## POL01 — GEN

PMA 52/2014 + lampiran pengganti69/2015 + perubahan26(1)31/2019; daftar ekstensi MUI/BAZNAS per kategori ditetapkan eksplisit.

Batas: Jangan menilai prioritas sumber secara otomatis hanya dari tahun atau domain situs.

Sumber: S01, S02, S03, S04, S28.

## POL02 — FIT

Nilai per jiwa; hidup pada cutoff lokal akhir Ramadan serta memenuhi kebutuhan dasar. Orang satu rumah tidak otomatis satu tanggungan.

Batas: Cutoff belum diketahui→NEEDS_INPUT; lahir/meninggal tepat cutoff atau penanggung bertumpuk→REVIEW_REQUIRED; sebelum cutoff hasil prospektif.

Sumber: S02, S40, S49, S50.

## POL03 — FIT

Default2,5kg ATAU3,5liter; uang memakai nilai yang sesuai mutu/lokasi/tahun/lembaga. MUI2,7kg dicatat terpisah.

Batas: PMA mass/volume outputs remain executable under their own guards. P30 cash Rp50,000 is CONDITIONAL_REVIEW because its original instrument, effectivity and scope are unverified. Withhold the affected final cash calculation; calculations=[] if no other calculation is returned, or explicitly use CONDITIONAL_ESTIMATE excluded from final totals. If T2 is independently proven from persons, cutoff, responsibility and physical surplus, retain decision_status=ESTABLISHED with readiness=REVIEW_REQUIRED for cash T3. If cash conversion is necessary to prove surplus, blocks_tasks includes T2 and T3 and decision_status remains UNDETERMINED. Choose parameters per output: P28 mass, P29 volume, verified matching tariff cash, P37 explicit MUI mass alternative; never require all simultaneously. Differences of 2.5/2.7 kg remain explicit.

Sumber: S02, S07, S40.

## POL04 — MET

Emas simpanan murni85g; perak595g; logam campuran kategori berbeda dengan valuasi sejenis memakai nilai85g emas menurut7(2).

Batas: Kemurnian campuran fisik dan perhiasan pemakaian perlu metode khusus; normalisasi berat×fraksi adalah matematika, belum cukup menjadi keputusan fikih.

Sumber: S02, S08, S15, S62, S64.

## POL05 — GEN

Pemilik tetap rahin jika gadai syariah, sertakan sekali dengan komoditas sejenis; syarat kategori tetap berlaku.

Batas: Akad atau pemilik tidak jelas→NEEDS_INPUT/REVIEW_REQUIRED; nilai utang tidak otomatis mengurangi gram emas.

Sumber: S41, S02, S47.

## POL06 — MON

Pakai kontinuitas nisab untuk tabungan sebagai pilihan akademik eksplisit; putus ketika riwayat berpasangan membuktikan nilai di bawah ambang lalu mulai ulang saat pulih.

Batas: Bukti cukup: event history lengkap atau saldo-minimum≥threshold-maksimum sepanjang interval. Kegagalan inequality konservatif bukan bukti putus; histori diperlukan.

Sumber: S47, S48, S62.

## POL07 — MON

Agregasi uang/surat berharga hanya basis modal/nilai yang kompatibel, pemilik dan periode sama, ID unik; saham metode keuntungan dipisah dari kumpulan modal.

Batas: Jangan menjumlahkan nilai saham, dividen yang telah masuk kas, dan total rekening dua kali.

Sumber: S02, S42, S47.

## POL08 — MON

Trading mengikuti nilai pasar pada haul. Investasi jangka panjang industri/jasa/ekstraktif mengikuti keuntungan bersih; sektor pertanian/perdagangan diarahkan ke aturan sektor.

Batas: Plain trading bisa final sesuai profil. Sektor campuran, data keuntungan bersih/coverage emiten tidak lengkap→NEEDS_INPUT/REVIEW_REQUIRED. Tabel rasio2021 bukan screener investasi terkini.

Sumber: S42, S65, S02.

## POL09 — MON

Uang sederhana tanpa isu utang material dihitung. Utang jatuh tempo yang memengaruhi hasil diperlakukan sebagai isu metode, bukan semua utang dipotong. Sukuk/reksa dana dikenali tetapi metode produk belum dibakukan.

Batas: Utang pribadi material→REVIEW_REQUIRED; sukuk/reksa dana tanpa metode terpilih→UNSUPPORTED untuk keputusan nominal, tetap berikan klasifikasi dan alasan.

Sumber: S47, S52, S59, S13.

## POL10 — TRD

DefaultPMA: aktiva lancar minus kewajiban jangka pendek usaha; aset tetap operasional dikeluarkan dari stok. LabaMUI2021 sebagai pembanding terpisah.

Batas: Basis yang sama tidak boleh diberi dua algoritme sekaligus. Bisnis campur pemilik perlu alokasi sah; perbedaan laba/aset dicatat sebagai policy conflict.

Sumber: S02, S43, S51, S58.

## POL11 — AGR

Gabah langsung653kg; hujan eksklusif10%, irigasi berbiaya yang jelas5%; hasil panen bruto fisik pada profil ini tanpa pengurang biaya produksi tambahan.

Batas: Gabah/beras/komoditas tidak disamakan. Campuran/gratis atau konversi yang tidak bersumber→REVIEW_REQUIRED. Panen per musim dengan batas tidak jelas tidak digabung otomatis.

Sumber: S02, S23, S61, S11.

## POL12 — LIV

Kambing40–120:1,121–200:2,201–300:3; di atas300 gunakan floor(n/100) sebagai interpretasi akademik eksplisit. Unta5–129 memakai lampiran.

Batas: Cattle and horses preserve recognition/threshold explanation; conflicting due-animal packages require review. No fill of missing120. Unta>129 review. Caged business stock routesTRD with ownership/business prerequisites.

Sumber: S03, S24, S57, S10.

## POL13 — FSH

Budidaya/tangkapan per kejadian;85g emas,2,5%,tanpa haul. Basis sederhana ketika nilai bruto=neto atau basis telah ditetapkan dalam policy extension.

Batas: Biaya material/basis bruto-neto bertentangan/peristiwa kontinu→REVIEW_REQUIRED. Jangan memaksa user menyatakan biaya0 agar lolos.

Sumber: S02, S53, S54.

## POL14 — MIN

Hasil ekstraksi dengan hak hasil jelas;85g emas,2,5%,haulPMA22. Basis nilai hasil sederhana tanpa sengketa biaya.

Batas: Hak konsesi/alokasi/biaya material→REVIEW_REQUIRED; jangan campur hasil ekstraksi dan temuanrikaz.

Sumber: S02, S43.

## POL15 — IND

Barang85g emas; badanusaha jasa653kg gabah; basisPMA12;2,5%;haul. Perubahan2019 hanyaPMA26(1), tidak menulis ulang23(2).

Batas: Jasa profesional individu→INC; badanusaha→IND-service; segmen campuran tanpa neraca→REVIEW_REQUIRED.

Sumber: S02, S04, S43.

## POL16 — INC

Profil utama penghasilan 2026 memakai bruto halal menurut SK BAZNAS 15/2026: Rp91.681.728 per tahun atau Rp7.640.144 per bulan, kadar 2,5%. Ledger mencatat penerimaan rutin dan tidak rutin tanpa duplikasi.

Batas: SK mulai berlaku 21 Februari 2026. Pisahkan tanggal berlaku dan label periode2026. Penilaian peristiwa sebelum tanggal itu memerlukan policy yang sesuai atau REVIEW_REQUIRED; jangan menganggap retroaktif. Perbedaan neto/KHM MUI2018 dicatat; jangan menyatakan14karat sudah disepakatiMUI.

Sumber: S04, S05, S39, S45, S46, S60, KA_SK15_2026, KA_MUI2026.

## POL17 — INC

Klasifikasi konten halal sebagai digitalincome; ketentuan khususMUI2024 dicatat lengkap. Rate2,57% hanya tahun syamsiyah bisnis yang memenuhi kondisi keputusan.

Batas: PMA pengecualianhaul vsMUI2024 perlu metode waktu eksplisit; nominal finaldigital belum diaktifkan jika profil ini belum terpilih dan data tidak memenuhi.

Sumber: S44, S45, S39.

## POL18 — RIK

Rikaz teridentifikasi, hak porsi sah sudah ditetapkan;20%,tanpa nisab/haul.

Batas: Dompet hilang→luqatah; dugaan cagarbudaya→rujukan; sistem tidak menetapkan hak milik atas temuan.

Sumber: S02, S25, S55, S56.

## POL19 — XAS

Gabung hanya jenis yang basis/periode/haknya kompatibel dan memiliki dasar. Deduplikasi aset/event teknis. Coverage saham dariemiten hanya untuk hak/periode/objek yang terbukti.

Batas: Pendapatan yang menjadi tabungan tidak otomatis bebas/terpotong; waktu dan dasar kewajiban berbeda; bila interaksi belum terselesaikan tampilkan terpisah.

Sumber: S02, S41, S42, S05.

## POL20 — XAS

Skenario baru memakai snapshot dan run baru; compare hanya hasil lengkap dengan unit dan cakupan kompatibel. Setiap keluaran termasuk alasan non-keputusan menaut fakta-rule-passage.

Batas: Tidak menyalin inferred status lama ke scenario; total campuranRp/kg/ekor dilarang.

Sumber: S28, S31, S32, S33.

## POL21 — GEN

Pisahkan actor dari subjectowner. Usia tidak otomatis menjadi alasan nolzakat. Fitrah anak ditangani profilFIT; harta anak/ketidakcakapan pada maal membutuhkan profileperwalian yang diverifikasi sebelum keputusan otomatis.

Batas: Anak/wali pada maal→REVIEW_REQUIRED, tidak NOT_ESTABLISHED; alokasi kepemilikan bersama tidak dikenal→NEEDS_INPUT laluREVIEW_REQUIRED jika hukum kepemilikan sengketa.

Sumber: S02, KA_GUARDIAN, KA_BALIGH.



# Lampiran: sumber terdaftar

Registry terstruktur menyimpan locator, status pembacaan, dan salinan primer bila tersedia. Berikut indeks tautan agar ID pada SOP dapat ditelusuri. Baris yang diwarisi dari inventory tidak otomatis berarti dibaca ulang secara lengkap. Satu publikasi dapat memiliki lebih dari satu ID lama; jumlah baris bukan jumlah publikasi unik.

- **S01** — [UU 23/2011 Pengelolaan Zakat](https://peraturan.bpk.go.id/details/39267/uu-no-23-tahun-2011). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S02** — [PMA 52/2014](https://jdih.kemenag.go.id/regulation-download/peraturan-menteri-agama-nomor-52-tahun-2014-tentang-syarat-dan-tata-cara-penghitungan-zakat-mal-dan-zakat-fitrah-serta-pendayagunaan-zakat-untuk-usaha-produktif). Status audit: `PRIMARY_DOCUMENT_ARCHIVED_RELEVANT_PASSAGES_READ`.
- **S03** — [PMA 69/2015](https://peraturan.bpk.go.id/Download/121723/Permenag%20Nomor%2069%20Tahun%202015.pdf). Status audit: `PRIMARY_DOCUMENT_ARCHIVED_RELEVANT_PASSAGES_READ`.
- **S04** — [PMA 31/2019](https://peraturan.bpk.go.id/Download/121485/Permenag%20Nomor%2031%20Tahun%202019.pdf). Status audit: `PRIMARY_DOCUMENT_ARCHIVED_RELEVANT_PASSAGES_READ`.
- **S05** — [Fatwa MUI 3/2003 Zakat Penghasilan](https://mui.or.id/storage/fatwa/cd196f609fae4e2b01ffd16c70aabc32-lampiran.pdf). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S06** — [Nisab Zakat Penghasilan dan Jasa 2026](https://baznas.go.id/news-show/BAZNAS_RI_Tetapkan_Nisab_Zakat_Penghasilan_dan_Jasa_2026_Rp7.640.144_per_bulan/3777). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S07** — [Zakat Fitrah, Niat, dan Cara Pembayarannya](https://baznas.go.id/zakatfitrah). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S08** — [Zakat Emas, Perak dan Cara Menghitungnya](https://baznas.go.id/zakatemas). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S09** — [Zakat Perdagangan](https://www.baznas.go.id/zakatperdagangan). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S10** — [Nisab dan Kadar Zakat Ternak Kambing dan Sapi](https://baznas.go.id/artikel-show/Nisab-dan-Kadar-Zakat-Ternak-Kambing-dan-Sapi/240). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S11** — [Pengertian Wasaq dalam Zakat Pertanian](https://baznas.go.id/artikel-show/Pengertian-Wasaq-dalam-Zakat-Pertanian/242). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S12** — [Zakat Saham](https://baznas.go.id/zakatsaham). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S13** — [Zakat Reksadana](https://www.baznas.go.id/zakatreksadana). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S14** — [Harta Rikaz: Pengertian, Hukum, dan Ketentuan Zakatnya](https://baznas.go.id/artikel-show/Harta-Rikaz%3A-Pengertian%2C-Hukum%2C-dan-Ketentuan-Zakatnya/2104). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S15** — [Menghitung Zakat Emas dan Perak dengan Mudah](https://baznas.go.id/artikel-show/Menghitung-Zakat-Emas-dan-Perak-dengan-Mudah/2242). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S16** — [Cara Menghitung Zakat Emas yang Disimpan atau Dipakai](https://baznas.go.id/artikel-show/Cara-Menghitung-Zakat-Emas-yang-Disimpan-atau-Dipakai/2499). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S17** — [Jenis harta yang wajib dizakati](https://baznas.go.id/artikel-show/Apa-Saja-Harta-yang-Wajib-Dizakati-dalam-Zakat-Maal/2543). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S18** — [Dari Nisab hingga Perhitungan, Panduan Menunaikan Zakat Mal](https://baznas.go.id/artikel-show/Dari-Nisab-hingga-Perhitungan%2C-Panduan-Menunaikan-Zakat-Mal/2746). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S19** — [Ijtima Ulama VIII: zakat pelaku ekonomi kreatif digital](https://mui.or.id/public/index.php/baca/berita/hasil-ijtima-ulama-komisi-fatwa-ke-viii-di-bangka-belitung-youtuber-dan-selebgram-wajib-mengeluarkan-zakat). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S20** — [QS At-Taubah 9:103](https://quran.kemenag.go.id/quran/per-ayat/surah/9?from=103). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S21** — [Sahih al-Bukhari 1503](https://sunnah.com/bukhari:1503). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S22** — [Sunan Abi Dawud 1573](https://sunnah.com/abudawud:1573). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S23** — [Sahih al-Bukhari 1483](https://sunnah.com/bukhari:1483). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S24** — [Sahih al-Bukhari 1454](https://sunnah.com/bukhari:1454). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S25** — [Sahih al-Bukhari 1499](https://sunnah.com/bukhari:1499). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S26** — [Building the Knowledge Graph for Zakat (KGZ) in Indonesian Language](https://repository.uinjkt.ac.id/dspace/handle/123456789/60531). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S27** — [Desain Ontologi Fikih Zakat Kitab Al-Ghayah Wa At-Taqrib Menggunakan Protege](https://doi.org/10.29407/9hj3yj17). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S28** — [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S29** — [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S30** — [SWRL](https://www.w3.org/submissions/SWRL/). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S31** — [SHACL](https://www.w3.org/TR/shacl/). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S32** — [PROV-O](https://www.w3.org/TR/prov-o/). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S33** — [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S34** — [UU 27/2022 Pelindungan Data Pribadi](https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang%2Bnomor%2B27%2Btahun%2B2022). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S35** — [Zakat Penghasilan bagi Pegawai dan Tenaga Profesional](https://mui.or.id/baca/bimbingan/zakat-penghasilan-bagi-pegawai-dan-tenaga-profesional-dalam-fatwa-mui-nomor-3-tahun-2003-tentang-zakat-profesi-6a618674237e0). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S36** — [Cara Menghitung Zakat Penghasilan dari Gaji, Tunjangan, dan Bonus](https://baznas.go.id/artikel-show/Cara-Menghitung-Zakat-Penghasilan-dari-Gaji%2C-Tunjangan%2C-dan-Bonus/2739). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S37** — [Tentang Zakat, Jenis Zakat dan Asnaf Penerima Zakat](https://baznas.go.id/zakat). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S38** — [Kajian Nisab Zakat Pendapatan dan Jasa 2026](https://baznas.go.id/assets/images/pustaka/pdf/Kajian_Nisab_Zakat_Pendapatan_dan_Jasa_2026.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S39** — [Ijtima Ulama VI 2018 - Obyek Zakat Penghasilan](https://fatwamui.com/storage/459/Ijtima%27-Ulama-Tahun-2018-tentang-OBYEK-ZAKAT-PENGHASILAN.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S40** — [Fatwa MUI 65/2022 - Hukum Masalah-Masalah Terkait Zakat Fitrah](https://fatwamui.com/storage/320/Fatwa-MUI-Nomor-65-Tahun-2022-tentang-Hukum-Masalah-masalah-terkait-Zakat-Fitrah.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S41** — [Fatwa MUI 67/2022 - Zakat atas Barang yang Digadaikan](https://fatwamui.com/storage/322/Fatwa-MUI-Nomor-67-Tahun-2022-tentang-Hukum-Zakat-Atas-Barang-yang-DIgadaikan.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S42** — [Ijtima Ulama VII B2 2021 - Hukum Zakat Saham](https://fatwamui.com/storage/539/HUKUM-ZAKAT-SAHAM.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S43** — [Ijtima Ulama VII B2 2021 - Hukum Zakat Perusahaan](https://fatwamui.com/storage/537/HUKUM-ZAKAT-PERUSAHAAN.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S44** — [Keputusan Ijtima Ulama VIII No. 04/Ijtima Ulama/VIII/2024 - Zakat Youtuber, Selebgram dan Pelaku Ekonomi Kreatif Digital](https://fatwamui.com/storage/644/ZAKAT-YOUTUBER%2C-SELEBGRAM-DAN-PELAKU-EKONOMI-KREATIF-DIGITAL-LAINNYA.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S45** — [BAZNAS Terbitkan Nilai Nisab Zakat Pendapatan dan Jasa Tahun 2026](https://kotapariaman.baznas.go.id/berita/news-show/baznas-terbitkan-nilai-nisab-zakat-pendapatan-dan-jasa-tahun-2026/39265). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S46** — [Berapa Zakat Penghasilan 2,5 Persen? Simulasi Perhitungan dan Gaji Tahun 2026](https://baznas.go.id/artikel-show/Berapa-Zakat-Penghasilan-2%2C5-Persen-Simulasi-Perhitungan-dan-Gaji-Tahun-2026/2745). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S47** — [Cara Menghitung Zakat Tabungan Tanpa Ribet](https://baznas.go.id/artikel-show/Cara-Menghitung-Zakat-Tabungan-Tanpa-Ribet/2628). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S48** — [Cara Menghitung Zakat Tabungan dengan Benar](https://baznas.go.id/artikel-show/Cara-Menghitung-Zakat-Tabungan-dengan-Benar/2498). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S49** — [Yang Wajib Membayar Zakat Fitrah: Jangan Sampai Salah Paham](https://baznas.go.id/artikel-show/Yang-Wajib-Membayar-Zakat-Fitrah%3A-Jangan-Sampai-Salah-Paham/2148). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S50** — [Tuntunan Praktis Zakat Fitrah](https://nu.or.id/syariah/tuntunan-praktis-zakat-fitrah-jWpVw). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S51** — [Cara Menghitung Zakat Perdagangan untuk UMKM](https://baznas.go.id/artikel-show/Cara-Menghitung-Zakat-Perdagangan-untuk-UMKM/2505). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S52** — [Kalkulator Zakat Maal - Bimas Islam](https://simbi.kemenag.go.id/tools/kalkulator-zakat). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S53** — [Zakat Perikanan: Pengertian, Nisab, Haul, dan Cara Menghitungnya](https://baznas.go.id/artikel-show/Zakat-Perikanan%3A-Pengertian%2C-Nisab%2C-Haul%2C-dan-Cara-Menghitungnya/2017). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S54** — [Zakat Perikanan dari Hasil Budidaya dan Tangkapan](https://garuda.kemdiktisaintek.go.id/documents/detail/3646131). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S55** — [UU No. 11 Tahun 2010 tentang Cagar Budaya](https://peraturan.bpk.go.id/Download/27798/UU%20Nomor%2011%20Tahun%202010.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S56** — [Sahih al-Bukhari 2436 - Luqatah](https://sunnah.com/bukhari:2436). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S57** — [Sunan Abi Dawud 1576 - Zakat Sapi](https://sunnah.com/abudawud:1576). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S58** — [Zakat Perusahaan, Dasar dan Landasan Zakat](https://baznas.go.id/zakatperusahaan). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S59** — [Tanfidz Fikih Zakat Kontemporer](https://hpt.muhammadiyah.or.id/wiki/putusan/tanfidz-fikih-zakat-kontemporer-2025). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S60** — [Panduan Zakat Penghasilan Lengkap untuk Pemula hingga Profesional](https://baznas.go.id/artikel-show/Panduan-Zakat-Penghasilan-Lengkap-untuk-Pemula-hingga-Profesional/2620). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S61** — [Punya Lahan Pertanian Ternyata Wajib Dizakatkan, Begini Caranya](https://baznas.go.id/artikel-show/Punya-Lahan-Pertanian-Ternyata-Wajib-Dizakatkan%2C-Begini-Caranya/1850). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S62** — [Nisab dan Haul Zakat: Pengertian, Syarat, dan Contohnya](https://baznas.go.id/artikel-show/Nisab-dan-Haul-Zakat%3A-Pengertian%2C-Syarat%2C-dan-Contohnya/2103). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S63** — [Fatwa MUI 13/2011 - Hukum Zakat atas Harta Haram](https://fatwamui.com/storage/75/No.-13-Hk-Zakat-atas-Harta-Haram.pdf). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **S64** — [Nisab Zakat Penghasilan, Emas, dan Tabungan: Panduan Lengkap](https://baznas.go.id/artikel-show/Nisab-Zakat-Penghasilan%2C-Emas%2C-dan-Tabungan%3A-Panduan-Lengkap/2508). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **S65** — [Panduan penghitungan zakat saham - artikel BAZNAS](https://baznas.go.id/zakatsaham). Status audit: `INHERITED_NOT_INDIVIDUALLY_RECHECKED_THIS_AUDIT`.
- **KA_SK15_2026** — [SK Ketua BAZNAS15/2026](https://bucket-api.baznas.go.id/bucket-api/file?bucket=bzn-fdr-smb-p5739641&file=attachments/pemberitahuan/1772167046400425849_743-015---2026---SK-Ketua---Nilai-Zakat-Pendapatan-dan-Jasa-Tahun-2026.pdf). Status audit: `PRIMARY_DOCUMENT_ARCHIVED_RELEVANT_PASSAGES_READ`.
- **KA_MUI2026** — [Komisi Fatwa MUI Masih Kaji Nisab Zakat Pendapatan Versi Baznas](https://mui.or.id/baca/berita/komisi-fatwa-mui-masih-kaji-nisab-zakat-pendapatan-versi-baznas). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **KA_GUARDIAN** — [Ijtihad Fiqih Zakat T.M. Hasbi Ash Shiddieqy](https://simbi.kemenag.go.id/en/artikel/ijtihad-fiqih-zakat-tm-hasbi-ash-shiddieqy). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **KA_BALIGH** — [Syarat yang Wajib Dipenuhi oleh Orang yang Membayar Zakat Penghasilan](https://baznas.go.id/artikel-show/Syarat-yang-Wajib-Dipenuhi-oleh-Orang-yang-Membayar-Zakat-Penghasilan/193). Status audit: `RELEVANT_PASSAGES_RETRIEVED`.
- **T01** — [OWL2StructuralSyntax](https://www.w3.org/TR/owl2-syntax/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T02** — [OWL2DirectSemantics](https://www.w3.org/TR/owl2-direct-semantics/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T03** — [SWRLMemberSubmission](https://www.w3.org/submissions/SWRL/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T04** — [SHACL](https://www.w3.org/TR/shacl/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T05** — [SWRLAPI](https://github.com/protegeproject/swrlapi). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T06** — [SWRLAPIDrools](https://github.com/protegeproject/swrlapi-drools-engine). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T07** — [HermiTResearchPaper](https://www.cs.ox.ac.uk/boris.motik/pubs/ghmsw14HermiT.pdf). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T08** — [PROVO](https://www.w3.org/TR/prov-o/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **T09** — [SPARQL11](https://www.w3.org/TR/sparql11-query/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **TECH-JSONSCHEMA** — [JSON Schema Validation Draft2020-12](https://json-schema.org/draft/2020-12/json-schema-validation). Status audit: `TECHNICAL_DOCUMENTATION`.
- **TECH-HTTP** — [RFC9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html). Status audit: `TECHNICAL_DOCUMENTATION`.
- **TECH-FASTAPI** — [FastAPI Request Body](https://fastapi.tiangolo.com/tutorial/body/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **TECH-PROV** — [PROV-O W3C Recommendation](https://www.w3.org/TR/prov-o/). Status audit: `TECHNICAL_DOCUMENTATION`.
- **ROOT_SK13_2025** — [SK BAZNAS 13 2025](https://baznas.go.id/assets/pdf/ppid/tentang%20zakat/SK_13_2025.pdf). Status audit: `PRIMARY_DOCUMENT_ARCHIVED_RELEVANT_PASSAGES_READ`.


# Lampiran: menjalankan pemeriksaan dan meneruskan ke Codex

Pemeriksaan standar membutuhkan Python dan dependency yang tercatat. Gunakan environment proyek sendiri; requirements untuk harness ontology merekam versi yang benar-benar dipakai pada validasi referensi, bukan memaksa versi worker produksi. Harness HermiT membutuhkan Java. Dependensi aplikasi akhir dipilih dan dikunci pada M0.

```bash
python -m pip install jsonschema
python -m pip install -r ontology/requirements-validation.txt
python product/validate_contracts.py
python knowledge/verify_knowledge_spec.py
python ontology/validate_ontology.py
python validation/validate_handoff.py
```

Menjalankan ulang dapat memperbarui tanggal pada laporan JSON. Manifest hash adalah snapshot berkas yang diserahkan; perubahan timestamp laporan setelah pengujian ulang tidak sama dengan perubahan makna sumber atau ontology. Hash naskah primer dan ontology yang diuji tetap diperiksa khusus.

Baca CODEX_START.md untuk instruksi implementasi lengkap. Langkah awal adalah M0, kemudian M1–M5 secara berurutan. Tidak perlu mendesain ulang task atau menunggu wawancara ahli untuk mulai menguji cakupan akademik yang disepakati. Masalah normatif yang belum terjawab tetap memakai guard dan referral yang sudah ditetapkan.
