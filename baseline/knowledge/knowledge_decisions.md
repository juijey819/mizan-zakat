# Spesifikasi pengetahuan zakat — baseline implementasi 1.0

Tanggal audit: 13 Desember 2026. Dokumen ini menetapkan bagaimana pengetahuan yang sudah ditemukan diterjemahkan menjadi keputusan sistem. Statusnya **spesifikasi implementasi berbasis sumber dengan batas eksplisit**, belum validasi langsung ahli dan belum hasil uji reasoner.

## 1. Temuan terpenting

Inventory v0.2 sudah mencakup kelompok zakat yang luas, tetapi tidak sama dengan kemampuan memutuskan seluruh variasi kasus. Kekurangan paling berpengaruh adalah sumber yang tampak sejalan ternyata dapat memberi metode berbeda, dan sebagian kondisi yang ditulis sebagai aturan belum mempunyai arti komputasional yang cukup tepat.

Audit ini memperjelas seluruh 141 identitas aturan lama, 20 pilihan kebijakan lama, dan 23 gap lama. Aturan yang dahulu berstatus `Tahan` tetapi menghasilkan `NeedsReview` tetap harus diimplementasikan sebagai kontrol aktif. Menonaktifkannya justru dapat membuat kasus bermasalah lolos ke perhitungan. Sebelas kelompok aturan yang berulang dapat memakai implementasi bersama tanpa kehilangan identitas pengetahuan asal. Jumlah ini merupakan hasil pemeriksaan katalog, bukan target jumlah SWRL.

Dokumen asli SK Ketua BAZNAS 15/2026 sudah ditemukan dan dibaca. Diktum Kesatu sampai Keenam memastikan parameter penghasilan tahunan/bulanan, emas 14 karat, dasar bruto, kadar 2,5%, dan waktu penerimaan. Diktum Kedelapan serta tanggal penetapan menetapkan mulai berlakunya pada **21 Februari 2026**. Karena itu, label periode 2026 harus dipisahkan dari tanggal mulai berlaku; data Januari tidak otomatis boleh diputuskan dengan klaim bahwa keputusan tersebut sudah berlaku saat itu. [KA_SK15_2026]

Sumber institusional tetap harus diperiksa isinya. Artikel ternak BAZNAS `/240` mempunyai salah ketik `2001–300` dan beberapa angka/tabel yang tidak cocok dengan sumber lain. Artikel perikanan `/2017` juga menggunakan beberapa analogi yang berbeda. Keduanya berguna untuk mengenali konflik, tetapi tidak cukup untuk memperbaiki lampiran peraturan atau menetapkan metode baru tanpa keputusan kebijakan yang eksplisit. [S10][S53]

## 2. Profil utama dan fungsi sumber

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

## 3. Struktur keputusan dan kontrak API kanonis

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

## 4. Kriteria per cabang

Daftar yang dapat dipakai pembangkit SWRL berada dalam `category_policy_requirements.json`.

| Cabang | Kriteria yang perlu dipenuhi | Kriteria yang tidak dipersyaratkan pada cabang ini |
|---|---|---|
| Fitrah | Muslim, waktu hidup, tanggung jawab diri/nafkah, surplus | Nisab, haul, kepemilikan harta maal |
| Logam; uang; niaga; ternak yang didukung; tambang; industri | Subjek, milik penuh, halal, nisab, haul | Waktu/nafkah/surplus fitrah |
| Pertanian; perikanan; penghasilan utama PMA/BAZNAS | Subjek, milik penuh, halal, nisab | Haul dan kriteria khusus fitrah |
| Rikaz dengan asal dan hak sudah jelas | Subjek, milik penuh, halal | Nisab, haul, dan kriteria khusus fitrah |

Penghasilan selama setahun adalah periode agregasi, bukan kewajiban menahan setiap gaji selama setahun. Sumber MUI 2024 untuk ekonomi digital mempunyai ketentuan waktu khusus, sehingga tidak boleh diberi semua pengecualian profil penghasilan umum secara diam-diam. [S02][S44]

Validitas parameter, daftar anggota kelompok yang lengkap, dan ketiadaan konflik yang belum terselesaikan merupakan **syarat pelaksanaan algoritme**, bukan syarat agama tambahan. Daftar semua kriteria wajib berlaku untuk pembuktian positif dan perhitungan lengkap. Untuk pembuktian negatif, validator hanya mewajibkan fakta yang diperlukan oleh jalur pembuktian tersebut; contoh kelompok uang lengkap di bawah nisab tidak memerlukan bukti haul untuk membuktikan kegagalan nisab.

## 5. SOP per modul

### 5.1 FIT — zakat fitrah

**Fakta yang ditanyakan:** daftar jiwa dengan ID lokal, agama pada waktu penilaian yang dilaporkan, fakta lahir/meninggal atau masih hidup, waktu acuan lokal Ramadan/Syawal, hubungan tanggung jawab nafkah, sumber yang tersedia dan kebutuhan pokok malam/hari raya, pilihan satuan, mutu makanan pokok, serta tarif lokal/lembaga jika memilih uang. Tidak meminta pengguna memilih sendiri “wajib”.

**Urutan keputusan:** bentuk assessment setiap jiwa; periksa fakta Muslim dan keberadaan pada batas waktu; bedakan diri sendiri dari tanggungan; hapus duplikasi orang dalam lingkup nafkah yang sama; evaluasi surplus; baru hitung jumlah jiwa yang memenuhi syarat. Hubungan serumah dan hubungan keluarga saja tidak membuktikan nafkah. Kasus sebelum cutoff menghasilkan skenario prospektif dengan syarat tetap hidup sampai cutoff.

**Perhitungan utama:** `n × 2,5 kg` **atau** `n × 3,5 liter`. Jika uang dipilih, `n × tarif yang cocok` atau valuasi makanan yang ditentukan profil. Alternatif MUI adalah `n × 2,7 kg`; tampilkan terpisah. Massa dan volume tersebut adalah pilihan normatif dalam dokumen, bukan hasil pengukuran bahwa semua beras mempunyai densitas sama. [S02 Pasal 30; S40 Kedua 3–6]

**Batas:** jika surplus positif tetapi tidak mencukupi seluruh tanggungan, jangan memilih anggota keluarga berdasarkan `floor(surplus/tarif)`. Keluarkan `REVIEW_REQUIRED` untuk prioritas nafkah. Tarif BAZNAS RI tidak otomatis tarif semua kabupaten. Khusus P30 Rp50.000, dokumen asli dan tanggal berlaku SK14/2026 belum diverifikasi: cabang uang profil utama menahan perhitungan final sampai instrumen lokal/BAZNAS yang cocok benar-benar diverifikasi. Untuk permintaan uang saja, keluarkan `calculations=[]`, atau item `CONDITIONAL_ESTIMATE` yang menyebut asumsi dan dikeluarkan dari total final. Jika jiwa, cutoff, tanggung jawab dan surplus fisik sudah membuktikan T2 secara independen, pertahankan `decision_status=ESTABLISHED` dengan `readiness=REVIEW_REQUIRED` untuk keluaran uang. Jika tarif justru diperlukan untuk membuktikan surplus, isu itu menghalangi T2 dan T3 sehingga T2 masih `UNDETERMINED`. Cabang massa/volume tetap dapat dievaluasi apabila syaratnya sendiri lengkap. Parameter dipilih menurut metode keluaran: P28 untuk massa utama, P29 untuk volume, dan tarif terverifikasi untuk uang; tidak mewajibkan ketiganya aktif bersamaan. P37 hanya untuk alternatif massa MUI yang dipilih secara eksplisit. Tidak ada evaluasi apakah pembayaran yang sudah terjadi sah, cukup, atau tepat waktu karena task pembayaran memang dikeluarkan.

**Skenario:** kelahiran/kematian di sekitar cutoff, perubahan tanggungan, perubahan sumber yang tersedia, pilihan massa/volume/uang. Skenario tidak mengubah identitas orang atau fakta awal.

### 5.2 MET — emas, perak, dan logam mulia

**Fakta:** pemilik, tujuan simpanan/perhiasan/stok niaga, jenis logam, berat dan satuan, bukti kemurnian jika relevan, asal, waktu kepemilikan, gadai, serta valuasi bila basis uang dipakai.

**Keputusan:** emas untuk simpanan/investasi menjadi kandidat logam; emas stok toko diselesaikan sebagai niaga pada lingkup usaha, meskipun sifat materialnya tetap emas. Emas simpanan murni tunggal memakai 85 gram; perak tunggal 595 gram. Logam lainnya atau kelompok beberapa jenis logam dinilai dengan nilai yang kompatibel dan nisab senilai 85 gram emas sesuai Pasal 7(2). Haul tetap diperiksa. [S02 Pasal 4–7]

**Nominal/kuantitas:** 2,5% atas seluruh basis yang layak, bukan hanya bagian di atas nisab. Kelompok 100 gram emas murni dengan syarat lain terpenuhi menghasilkan 2,5 gram, bukan 0,375 gram. Ini contoh sintetis.

**Gadai:** gadai syariah tidak memindahkan pemilik; sertakan barang sekali dalam kelompok harta sejenis pemiliknya. Utang gadai tidak otomatis mengurangi gram emas. [S41 Kedua 1–3]

**Batas:** `berat_kotor × fraksi_emas` boleh menjadi fakta normalisasi fisik. Hal itu tidak menyelesaikan khilaf pemakaian perhiasan atau kebijakan zakat paduan. Perhiasan harian, kualitas campuran yang tidak jelas, dan hak bersama tanpa alokasi memerlukan masukan atau review.

### 5.3 MON — uang, tabungan, dan surat berharga

**Fakta:** daftar rekening/kas/dompet/deposito yang haknya dimiliki subjek, mata uang, saldo pada tanggal yang sama, riwayat kelompok, komponen nonhalal yang diketahui, utang yang relevan, jenis instrumen, tujuan saham, sektor emiten, dan bukti cakupan zakat emiten bila diklaim.

**Uang sederhana:** kumpulkan komponen unik yang sesuai; ambang `85 × harga emas yang cocok untuk maal`; nilai 2,5% dari basis setelah syarat terpenuhi. Angka nisab penghasilan 2026 tidak ditempatkan sebagai ambang semua saldo. [S02 Pasal 8–10; S18]

**Haul tabungan:** baseline memilih profil kontinuitas secara eksplisit. Bukti dapat berupa riwayat lengkap pada titik perubahan saldo/nilai, atau bukti konservatif bahwa saldo minimum sepanjang interval tidak kurang dari ambang maksimum yang relevan sepanjang interval. Bila `minimum saldo < maksimum ambang`, kesimpulannya **belum terbukti**, bukan otomatis putus, karena kedua ekstrem mungkin terjadi pada tanggal berbeda. Haul tidak dihitung dari tanggal pembukaan rekening. [S47 sebagai penjelasan pilihan; implementasi envelope adalah keputusan matematika proyek]

**Saham:** trading memakai nilai pasar pada haul. Saham jangka panjang industri/jasa/ekstraktif mengarah ke basis keuntungan bersih; sektor pertanian/perdagangan mengarah ke aturan sektornya. Jangan menjumlahkan modal saham dan laba yang dipakai oleh metode berbeda sebagai satu basis tanpa keputusan kompatibilitas. Bukti emiten sudah menunaikan zakat harus menunjuk hak pemegang, periode, dan objek yang sama; status cakupan dipisahkan dari hasil penilaian kewajiban. [S42 C 1–4]

**Batas:** saham sektor campuran, alokasi keuntungan yang tidak jelas, efek yang belum mempunyai metode terpilih, dan utang pribadi material mendapat penanganan eksplisit. Sukuk/reksa dana generik dikenali tetapi belum diberi nominal final. Sistem juga bukan alat pemeringkat kehalalan emiten berdasarkan rasio lama; bukti kelayakan produk harus sesuai waktunya.

### 5.4 TRD — perniagaan

**Fakta:** pemilik usaha, kegiatan dan tujuan stok, tanggal laporan, siklus operasi (`normal_operating_cycle_end` jika lebih panjang atau relevan), kas usaha, stok untuk dijual, piutang lancar yang dapat ditagih, serta kewajiban jangka pendek usaha.

**Basis:** API menerima tepat satu mode, `TOTAL` **atau** `COMPONENTS`. Jika pengguna menyiapkan keduanya, rekonsiliasi dilakukan di UI/staging, lalu pengguna memilih satu mode sebelum pengiriman. Payload final yang ambigu memuat kedua basis ditolak dengan HTTP 422 dan petunjuk perbaikan; server tidak menjumlahkannya. `basis = aktiva_lancar − kewajiban_jangka_pendek_yang_layak`; bandingkan dengan `85 × harga emas`; cek haul; jika terpenuhi, `zakat = basis × 0,025`. [S02 Pasal 11–13]

Aset tetap operasional, seperti mesin produksi yang tidak dimaksudkan dijual, tidak diberi label stok hanya karena bernilai jual. Utang pribadi tidak diselundupkan ke utang usaha. Piutang yang diragukan dan kewajiban campuran memerlukan kebijakan yang jelas.

**Konflik:** MUI perusahaan 2021 menggunakan keuntungan bersih sebelum pajak dan pembagian keuntungan. Itu tidak sama dengan aktiva lancar neto. Default proyek tetap PMA untuk cabang niaga; perbandingan MUI disimpan sebagai hasil alternatif dengan input yang tepat, tidak dirata-rata. [S43 C 5]

### 5.5 AGR — pertanian, perkebunan, dan kehutanan

**Fakta:** ID panen, `harvest_group_event_id`, `season_id` bila pengelompokan memengaruhi hasil, tanggal/musim, hasil milik siapa, komoditas dan bentuknya, kuantitas, metode pengairan, sifat biaya pengairan/perawatan, serta parameter konversi jika bukan gabah.

**Cabang yang siap ditentukan:** gabah yang unit dan kondisinya kompatibel; ambang 653 kg; kadar 10% pada tadah hujan eksklusif, 5% pada irigasi berbiaya yang jelas; keluaran saat panen dan tanpa haul. Basis fisik profil ini adalah hasil panen yang layak, tanpa pengurang biaya produksi tambahan yang tidak ditetapkan. [S02 Pasal 14–15]

**Batas nisab tepat sama:** operator `>=` dipilih dari definisi batas minimal pada Pasal 1 angka 6 dan angka nisab Pasal 14(1). Pasal 14(3) memakai kata “melebihi”; karena itu kesetaraan 653 kg ditandai sebagai interpretasi operasional yang perlu dikonfirmasi pada review ahli, bukan kutipan literal operator dari ayat tersebut.

**Batas:** gabah, beras, dan komoditas lain bukan unit semantik yang dapat saling menggantikan. Tidak ada default 653 kg untuk kopi atau sawit. Tidak ada default 7,5% untuk pengairan campuran. Pengairan gratis/campuran dan konversi komoditas yang belum ada dasarnya membutuhkan review. Panen yang dipecah menjadi banyak baris tidak boleh menghindari nisab; identitas musim/kelompok harus ditetapkan. Dua hasil panen berbeda juga tidak boleh digabung otomatis hanya karena tahun sama.

### 5.6 LIV — peternakan

**Fakta:** spesies, jumlah dalam satu kelompok pemilik, cara pemeliharaan, tujuan, riwayat jumlah/kepemilikan, tanggal penilaian, dan profil tabel.

**Routing:** penggembalaan umum menjadi kandidat ternak; ternak kandang dalam konteks usaha diarahkan ke niaga menurut PMA 16(2). Routing ini belum menyatakan kewajiban. Hewan peliharaan pribadi tidak otomatis menjadi stok usaha karena berada di kandang. [S02 Pasal 16–18]

**Cabang tabel:** kambing 40–120: satu; 121–200: dua; 201–300: tiga. Untuk di atas 300, baseline mempertahankan interpretasi akademik `floor(jumlah/100)`, sehingga 301/399 menghasilkan tiga dan 400 menghasilkan empat; tampilkan bahwa ini hasil interpretasi klausul, bukan baris eksplisit per angka. Unta 5–129 memakai band pada lampiran 2015; spesies, umur dan jenis keluaran harus menjadi data terstruktur. [S03 lampiran; S24]

**Batas penting:** tabel sapi PMA menyatukan 30–59, berbeda dari dasar hadis per 30/40; titik tepat 120 tidak tercakup oleh baris `<120` dan `>120`. Kuda mempunyai perbedaan pendapat. Tidak boleh memperbaiki PDF secara diam-diam, memasukkan sapi 120 ke baris berikutnya, atau menebak paket unta di atas 129. Sistem tetap dapat menjelaskan klasifikasi, syarat dan lokasi masalah; nominal/paket yang terpengaruh berstatus `REVIEW_REQUIRED`. [S03][S57]

### 5.7 FSH — perikanan

**Fakta:** budidaya atau tangkapan, ID kejadian/siklus, hak atas hasil, kuantitas/nilai hasil, tanggal valuasi, komponen biaya, serta apakah kejadian berulang membentuk satu usaha.

**Ketentuan jelas:** objek budidaya dan tangkapan, nisab senilai 85 gram emas, kadar 2,5%, saat panen, tanpa haul. [S02 Pasal 19–20 dan 2(3)]

**Cabang nominal baseline:** satu kejadian dengan dasar hasil yang tidak ambigu, misalnya kasus yang memang tidak mempunyai perbedaan material bruto-neto. Sistem menghitung 2,5% setelah pemeriksaan nisab dan syarat. Pengguna tidak boleh diarahkan menyatakan biaya nol agar sistem dapat menghitung.

**Batas:** artikel BAZNAS membahas keuntungan bersih, sedangkan PMA tidak merinci seluruh pengurang. Biaya material dan tangkapan kontinu tanpa kelompok periode yang ditetapkan memerlukan `REVIEW_REQUIRED`; boleh memberi estimasi bersyarat per metode yang diberi label jelas. Ini pembatas nyata kemampuan nominal, bukan kekurangan yang disembunyikan dengan satu formula generik. [S53]

### 5.8 MIN — pertambangan

**Fakta:** kegiatan ekstraksi, hak atau konsesi/porsi hasil, nilai hasil, tanggal/periode, biaya relevan, dan bukti haul.

**Cabang:** hasil tambang yang sah, nisab senilai 85 gram emas, kadar 2,5%, serta haul menurut PMA 22. Hitung dari basis hasil yang metode dan haknya tidak ambigu. Benda berharga yang ditemukan bukan otomatis hasil ekstraksi, dan hasil ekstraksi bukan otomatis rikaz. [S02 Pasal 21–22]

**Batas:** izin usaha tidak dengan sendirinya membuktikan seluruh hasil milik pengguna. Biaya produksi/pengolahan, konsesi bersama, dan distribusi hak yang belum jelas memerlukan review. Profil lain yang tidak mensyaratkan haul tidak boleh diam-diam mengganti profil PMA.

### 5.9 IND — perindustrian barang dan jasa

**Fakta:** penerima pendapatan individu/badan usaha, jenis produksi, segmen barang/jasa, neraca, kewajiban lancar, dan haul.

**Barang:** nisab senilai 85 gram emas. **Badan usaha jasa:** nisab senilai 653 kg gabah. Keduanya memakai kadar 2,5%, dasar penghitungan yang merujuk perniagaan, serta haul. PMA 31/2019 hanya mengubah Pasal 26(1), sehingga tidak boleh digunakan untuk mengganti Pasal 23(2) secara diam-diam. [S02 Pasal 23–25; S04 Pasal I]

**Batas:** usaha campuran tanpa segmentasi keuangan mempunyai ambang yang belum dapat ditetapkan secara andal. Jasa profesional perorangan diarahkan ke penghasilan; badan usaha jasa tidak disamakan dengan gaji pegawai. Tidak ada penjumlahan kewajiban TRD dan IND untuk basis usaha yang sama.

### 5.10 INC — pendapatan dan jasa

**Fakta:** ledger penerimaan dengan ID, tanggal, penerima, jenis gaji/honor/bonus/THR, nilai bruto yang definisinya jelas, sumber kehalalan yang dilaporkan, periode, dan cakupan kelengkapan data.

**Default penghasilan 2026:** SK BAZNAS 15/2026 mengatur nisab Rp91.681.728 per tahun atau Rp7.640.144 per bulan, 2,5%, objek bruto, dan penunaian saat penerimaan. Parameter ini memakai jenis emas yang ditetapkan untuk penghasilan. Jangan memakainya untuk semua emas/tabungan. Tanggal mulai berlaku 21 Februari 2026 harus dicatat terpisah dari label tahun 2026. [KA_SK15_2026 Diktum Kesatu–Kedelapan]

Jumlahkan penerimaan unik; jika THR sudah termasuk ringkasan bulan, jangan tambahkan lagi. Bulan di bawah nisab tidak membuktikan satu tahun bebas zakat. Bila satu tahun belum lengkap, hasil tahunan harus dinyatakan terbatas/prospektif atau meminta data yang diperlukan. Hasil tahunan dan hasil setiap bulan yang tercakup tidak dijumlahkan sebagai kewajiban terpisah. Proyek ini tidak melakukan audit pembayaran ataupun menghitung kekurangan pembayaran historis.

**Perbedaan yang tetap dicatat:** MUI 2018 menetapkan penghasilan bersih setelah kebutuhan pokok dengan KHM/PTKZ yang ditetapkan pemerintah. Jangan mengganti parameter ini dengan PTKP pajak atau UMR atas inisiatif pengembang. Berita resmi MUI 2 Maret 2026 menyatakan pada waktu itu MUI belum memberikan rekomendasi kadar karat yang dipakai BAZNAS; sistem tidak boleh menyebut seluruh pilihan sebagai konsensus MUI. [S39 C 3–8; KA_MUI2026]

**Ekonomi digital:** tetap dikenali. MUI 2024 memuat syarat objek/konten, nisab dan waktu, serta 2,57% pada konteks tahun buku syamsiyah bisnis ketika kesulitan memakai qamariyah. Persentase ini bukan tarif baru untuk semua penghasilan. Ketika profil waktu/basis khusus belum dipilih, sistem menahan nominal final tetapi memberikan penjelasan dan data lanjutan yang diperlukan. [S44 C 1–2]

### 5.11 RIK — rikaz

**Fakta:** jenis temuan, indikasi pemilik lama, asal/karakter rikaz, kemungkinan cagar budaya, bukti hak atau pembagian yang sah, dan nilai bagian pengguna.

**Cabang:** hanya ketika asal sebagai rikaz dan hak atas porsi yang sah sudah ditetapkan, keluaran 20% dari bagian tersebut tanpa nisab dan haul. [S02 Pasal 28–29]

**Batas:** dompet/benda modern yang mungkin kembali kepada pemilik bukan otomatis rikaz. Dugaan cagar budaya mengaktifkan rujukan kepada otoritas sesuai UU 11/2010; sistem tidak menetapkan bahwa penemu otomatis memiliki barang. Penyelesaian hak adalah fakta eksternal yang diperlukan, bukan sesuatu yang diciptakan oleh SWRL. [S55 Pasal 23–24]

## 6. Reasoning multi-aset dan skenario

Ini task yang membuat proyek mempunyai manfaat di atas pencarian informasi umum. Sistem harus mengerjakan hubungan antar-fakta, bukan sekadar menampilkan halaman formula.

1. **Gabungkan yang memang kompatibel.** Beberapa rekening pemilik yang sama, tanggal sama, basis sama dapat membentuk satu kelompok. Aset dua pemilik tidak digabung karena tinggal serumah.
2. **Bedakan pengulangan data dari peristiwa berbeda.** Transfer rekening A ke B bukan penghasilan baru. Tetapi saldo sah di dua rekening tetap dapat dimiliki bersamaan. Jangan menghapus semua data yang mempunyai sumber uang sama.
3. **Pisahkan pendapatan dan saldo.** Gaji merupakan arus; saldo tabungan merupakan kondisi kepemilikan pada waktu lain. Hubungannya dicatat, tetapi bukan bukti otomatis pembebasan, pemotongan, atau kewajiban ganda. Jika cakupan belum terselesaikan, hasil per-scope tetap ditampilkan dengan total gabungan yang ditahan.
4. **Jangan hitung saham yang sudah tercakup dua kali.** Hanya jika ada bukti emiten mencakup kewajiban atas hak/periode/objek yang sama. Ini bukan mengembalikan task validasi pembayaran.
5. **Buat skenario independen.** Perubahan harga, jumlah, tujuan, atau tanggal menghasilkan snapshot dan assessment baru. Perubahan tujuan simpanan menjadi niaga juga mengubah metode periode yang perlu dinilai; status haul lama tidak dibawa otomatis.
6. **Bandingkan hasil yang sebanding.** Delta nominal mempunyai mata uang, periode, cakupan dan profil yang jelas. Hasil `null` tidak menjadi nol ketika menghitung delta. Kilogram, ekor, dan rupiah tidak digabung dalam satu angka total.

## 7. Pemilik, pengguna, wali, dan perusahaan

Pengisi form (`actor`) bisa pemilik sendiri, amil yang membantu, atau wali. Identitas aktor tidak boleh otomatis menjadi pemilik semua harta yang diinput. Harta titipan tidak masuk basis orang yang memegangnya; harta gadai tetap dikaitkan dengan pemberi gadai jika akad dan hak jelas.

Kasus fitrah anak termasuk cabang normal sesuai syarat. Untuk maal milik anak atau orang yang diwakili wali, sumber institusional yang ditemukan menyampaikan pandangan berbeda tentang baligh. Baseline tidak menambahkan syarat dewasa universal dan tidak menyatakan anak otomatis bebas zakat. Gunakan `REVIEW_REQUIRED` sampai profil perwalian dipilih dengan sumber yang memadai. [KA_GUARDIAN][KA_BALIGH]

Kepemilikan bersama Muslim/non-Muslim tidak diselesaikan hanya dengan persentase matematika bila dasar alokasi kewajiban belum ditetapkan. Persentase milik adalah fakta; metode membebankan kewajiban merupakan keputusan pengetahuan. Keduanya harus ada sebelum nominal final.

## 8. Bukti minimal setiap keluaran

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

## 9. Acceptance knowledge yang harus dibuktikan implementer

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

## 10. Rujukan yang benar-benar diperiksa pada audit ini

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

## 11. Hal yang masih memerlukan keputusan pengetahuan baru

Batas dukungan nominal saat ini meliputi perhiasan/paduan tertentu, perwalian maal, saham investasi dengan basis/alokasi yang belum jelas, sukuk/reksa dana generik, utang pribadi material, irigasi campuran dan konversi komoditas, band ternak yang berkonflik, basis biaya perikanan/tambang kompleks, segmen bisnis campuran, surplus fitrah parsial, dan hak atas temuan.

Semua ini **sudah mempunyai perilaku sistem yang ditetapkan**. Menangani kasus dengan status review dan alasan bersumber adalah hasil reasoning yang sah, tetapi tidak boleh dipasarkan seolah sistem telah mampu memberi nominal final untuk seluruh variasi tersebut. Sebelum rilis publik, pilihan substantif dan kasus batas perlu diverifikasi langsung oleh ahli sesuai rencana proyek.
