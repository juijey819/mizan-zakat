# Sumber, keterlacakan, dan posisi penelitian

## 1. Temuan baru yang mengubah inventory

Naskah asli SK Ketua BAZNAS Nomor 15 Tahun 2026 berhasil diambil dari host BAZNAS dan dibaca. Halaman 4 memuat nilai tahunan/bulanan, spesifikasi emas, dasar harga, kadar, basis bruto, serta waktu penunaian. Halaman 5 menetapkan berlakunya keputusan sejak tanggal ditetapkan, 21 Februari 2026. Halaman 4 dan 5 juga diperiksa secara visual. Angka dalam registry harus menunjuk diktum yang sesuai, bukan sekadar artikel yang menyebut nomor SK. URL, ukuran byte, dan SHA-256 naskah berada pada manifest sumber primer.

Pemakaian label “2026” sebagai satu-satunya kunci parameter dinyatakan tidak cukup. Sistem memisahkan tanggal penilaian hukum, periode pelaporan, tanggal penerimaan, tanggal observasi harga, tanggal penerbitan, dan interval berlakunya sumber. Penilaian bertanggal sebelum 21 Februari tidak otomatis memakai SK ini. Perhitungan tahunan menurut profil yang dipilih harus menyebut profilnya; paket tidak menyatakan perubahan berlaku surut atau menentukan pembagian periode secara sepihak.

BAZNAS menjelaskan dasar 14 karat pada publikasi resminya tanggal 24 Februari 2026. Berita resmi MUI tanggal 2 Maret 2026 mencatat bahwa Komisi Fatwa masih mengkaji kadar karat dan saat itu belum memberi rekomendasi kepada pihak luar. Kedua pernyataan ini dipertahankan sebagai catatan bertanggal. Penelusuran ini tidak membuktikan bahwa tidak pernah ada perkembangan sesudahnya. Keputusan sistem harus diberi atribusi kepada profil BAZNAS, tanpa menyatakannya sebagai kesepakatan seluruh pihak. Sumber: [BAZNAS, 24 Februari 2026](https://baznas.go.id/news-show/BAZNAS_RI_Tetapkan_Nisab_Zakat_Penghasilan_dan_Jasa_2026_Rp7.640.144_per_bulan/3777) dan [MUI, 2 Maret 2026](https://mui.or.id/baca/berita/komisi-fatwa-mui-masih-kaji-nisab-zakat-pendapatan-versi-baznas).

Untuk fitrah 2026, siaran resmi BAZNAS 3 Februari mengaitkan angka Rp50.000 dengan layanan BAZNAS dan memberi ruang penyesuaian lembaga daerah/LAZ. Karena itu angka tersebut tidak diubah menjadi tarif tunggal wajib bagi semua wilayah. Naskah asli SK 14/2026 belum dipastikan dalam paket; status buktinya berbeda dari SK 15/2026 yang sudah diperoleh. Sumber: [siaran BAZNAS fitrah 2026](https://baznas.go.id/news-show/Ramadan_2026__BAZNAS_RI_Tetapkan_Zakat_Fitrah_Rp50_Ribu/3708).

## 2. Kualitas sumber: penerbit saja belum cukup

Penilaian sumber mencakup jenis dokumen, objek yang diatur, versi, locator, dan kesesuaian proposisi. Domain resmi membantu asal-usul, tetapi tidak menjamin semua artikel populer bebas salah ketik atau penyederhanaan. Naskah peraturan/fatwa yang asli, publikasi resmi sebuah keputusan, dan artikel penjelas harus dibedakan. Ketentuan spesifik tidak boleh diturunkan hanya dari judul halaman.

Registry harus menyimpan: ID sumber; judul; penerbit; jenis; tanggal terbit; versi; URL asal; tanggal akses; status akses; locator pasal/diktum/halaman/nomor hadis; ringkasan proposisi yang dipakai; peran sumber; scope; hubungan amandemen; hash berkas jika arsip lokal ada; serta status penelaahan. Hash tidak boleh dibuat untuk dokumen yang belum diambil. Tanggal akses bukan tanggal berlaku. Tautan yang dapat dibuka bukan bukti bahwa klaim tertentu terdapat di dalamnya.

Status penelaahan dibedakan menjadi `DISCOVERED`, `PASSAGE_READ`, `PRIMARY_DOCUMENT_ARCHIVED`, `TECHNICALLY_MAPPED`, dan `EXPERT_REVIEWED`. Sebuah sumber boleh memiliki lebih dari satu penanda yang terpisah. Sistem tidak mengubah `TECHNICALLY_MAPPED` menjadi `EXPERT_REVIEWED` karena tes berhasil.

## 3. Kontrak penjelasan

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

## 4. Posisi terhadap penelitian terdahulu

Penelusuran berikut adalah pembandingan terarah untuk perancangan, bukan tinjauan sistematis seluruh publikasi. Kesimpulan “belum pernah ada” tidak dibuat.

| Penelitian | Yang benar-benar dibaca | Temuan relevan dan implikasi proyek |
|---|---|---|
| Harun, Nordin, Hussain, Ontology of Zakat Management System, KMICe 2008 | Full text enam halaman; bagian metodologi, model dan kesimpulan | Menggunakan METHONTOLOGY dan OWL untuk istilah/manajemen zakat, dengan lingkup pengumpulan dan penyaluran. Proyek ini dapat memakai pola dokumentasi konsep, tetapi harus membuktikan asesmen kewajiban kasus, aturan operasional Indonesia, dan skenario secara terpisah. [Naskah](https://repo.uum.edu.my/11364/1/353-358-CR155.pdf) |
| Dharmawan dan Meidia, Analisis Perbandingan Performa Sistem Pakar Zakat menggunakan Algoritma Rule-Based dan Algoritma Rete Berbasis Web | Full text tujuh halaman; khusus desain dan pengujian | Sudah membahas kalkulasi zakat berbasis aturan dan penjelasan, sehingga menghitung banyak jenis zakat saja bukan klaim kebaruan. Untuk proyek ini perlu evaluasi entailment, provenance, kasus data tidak lengkap, dan isolasi skenario. Tahun terbit harus dicatat dengan cermat: edisi PDF Juni 2015, metadata halaman jurnal 22 Agustus 2016. [Naskah](https://ejournals.umn.ac.id/index.php/SK/article/download/447/398) |
| Alhakim, Wulaningrum, Utomo, Desain Ontologi Fikih Zakat Kitab Al-Ghayah Wa At-Taqrib Menggunakan Protégé | Metadata dan abstrak halaman penerbit; full text belum berhasil diambil | Menunjukkan topik ontology fikih zakat telah diteliti. Tidak ada klaim mengenai hasil uji reasoner atau kualitas implementasinya di luar isi yang berhasil dibaca. [Penerbit](https://proceeding.unpkediri.ac.id/index.php/stains/article/view/9048) |

Kontribusi yang **ditargetkan**, bukan hasil penelitian yang sudah terbukti: model asesmen berprofil dan berbatas waktu; penjelasan berbasis dukungan aktual; pengelolaan ketidakpastian yang eksplisit; dan reasoning lintas aset/skenario. Klaim tersebut diterima hanya jika artefak dan evaluasinya menunjukkan kemampuan itu.

## 5. Desain evaluasi akademik

Pertanyaan penelitian yang layak diuji: apakah representasi ini menjawab competency questions yang dipilih dengan hasil yang konsisten, alasan yang dapat diaudit, dan penanganan data kurang yang tepat? Pembanding sederhana dapat berupa kalkulator kategori tanpa ontology. Bandingkan kemampuan, bukan hanya waktu eksekusi.

Ukuran evaluasi: proporsi competency questions yang memiliki jalur uji; proporsi kasus dalam scope yang menghasilkan keputusan sesuai oracle; ketepatan abstention pada kasus tidak lengkap/konflik; kelengkapan keterlacakan per kesimpulan; ketahanan terhadap duplikasi/perubahan skenario; serta waktu dan memori pada dataset yang dinyatakan. Jangan menghitung kasus yang sengaja di luar scope sebagai “benar” hanya karena semuanya ditolak. Laporkan decision coverage dan decision correctness secara terpisah. Tidak menggunakan persentase keyakinan fikih yang tidak mempunyai metode kalibrasi.

Oracle awal bersumber pada ketentuan yang eksplisit, kasus sintetis dengan asumsi tercatat, serta hitungan manual yang dapat direproduksi. Oracle mandiri ahli tetap ditunda sesuai tahap proyek. Pengembang tidak boleh menulis nilai harapan dari output program yang sedang diuji lalu menyebutnya verifikasi independen. Periksa batas bawah/tepat/atas nisab, perubahan satu fakta, kasus salah sumber, serta hilangnya rule kritis. Daftar uji dapat diperluas untuk bug konkret tanpa menargetkan jumlah tertentu.

## 6. Pemutakhiran sumber dan kebijakan

Sumber baru melalui tahap ditemukan → dibaca locator relevannya → dibandingkan dengan versi sebelumnya → dampak ke aturan/parameter diuji → profil baru dirilis. Profil lama tetap tersedia untuk reproduksi laporan. Hasil lama tidak ditulis ulang diam-diam. Jika sumber lama dicabut, tambahkan hubungan `supersededBy` dan batas penerapannya; laporan historis tetap menyatakan versi yang digunakan.

Lampiran sumber primer pada paket dibatasi pada dokumen peraturan/keputusan yang menjadi bukti implementasi. Artikel, fatwa, dan penelitian ditelusuri melalui registry serta locator; keberadaan tautan tidak dinyatakan sebagai izin menggandakan seluruh isinya. Penilaian PDF pemerintah di paket adalah pembacaan dokumen pada host penerbit, bukan autentikasi tanda tangan digital secara kriptografis.
