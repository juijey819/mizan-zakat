# Zakat Expert System — baseline spesifikasi implementasi 1.0

Tanggal penyusunan: 13 Desember 2026, Asia/Jakarta. Pemilik proyek: ahaf co. Tujuan: proyek kuliah Knowledge-Based Reasoning yang dapat dikembangkan menjadi layanan masyarakat. Dokumen ini menetapkan kontrak implementasi, bukan sertifikat kebenaran fikih atau laporan aplikasi yang sudah berjalan.

## 1. Keputusan utama dan batas janji

Baseline ini mengubah inventory pengetahuan menjadi keputusan implementasi yang dapat diperiksa. Codex harus menerima kontrak fakta, model semantik, pembagian kerja mesin reasoning, status keputusan, batas otomatisasi, bukti sumber, dan uji penerimaan yang jelas. Janji bahwa pengembangan tidak akan memerlukan revisi sama sekali tidak dapat dipertahankan: pengujian kompatibilitas mesin, kontradiksi yang muncul dari data, atau perubahan sumber dapat menuntut perbaikan. Sasaran yang dipakai adalah menghilangkan keputusan domain yang harus ditebak programmer, serta membuat perubahan yang diperlukan dapat dilacak.

Ada tiga tingkat penyelesaian yang harus selalu dibedakan:

1. **Spesifikasi lengkap untuk perilaku dalam cakupan:** semua jenis masukan mempunyai cara diproses, ditanyakan kembali, atau dirujuk dengan alasan tertentu.
2. **Implementasi teruji:** berkas OWL, aturan, perhitungan, dan aplikasi telah dieksekusi serta memenuhi kasus uji.
3. **Kelayakan layanan publik:** keluaran untuk cakupan yang diluncurkan telah ditelaah ahli, sumber dan parameter dapat dipelihara, serta aplikasi memenuhi pengujian operasional.

Menyelesaikan tingkat pertama tidak membuktikan tingkat kedua atau ketiga. Menetapkan keluaran `REVIEW_REQUIRED` untuk cabang pengetahuan yang belum terselesaikan adalah keputusan perilaku sistem; itu tidak dihitung sebagai penutupan masalah fikihnya.

## 2. Empat task yang tetap

| ID | Task | Kemampuan yang harus diberikan | Bukti penerimaan |
|---|---|---|---|
| T1 | Asset and Income Classification | Menentukan kategori kandidat dari sifat objek, tujuan kepemilikan, jenis aktivitas, dan subjek; meminta fakta pembeda bila ambigu | Fakta mentah menghasilkan klasifikasi beserta alasan; pengguna tidak harus memilih hukum zakat yang benar terlebih dahulu |
| T2 | Zakat Obligation Assessment | Menilai syarat yang relevan pada kategori, profil, kelompok aset, dan periode tertentu | Kriteria terpenuhi, tidak terpenuhi, tidak diperlukan, dan belum diketahui dibedakan; kegagalan eksplisit tidak disamakan dengan data hilang |
| T3 | Zakat Calculation and Assessment | Menyusun basis, nisab, kadar atau paket ternak, lalu menghitung keluaran yang sah dalam cakupan | Angka, unit, formula, parameter, pembulatan, dan sumber dapat direproduksi |
| T4 | Multi-Asset and Scenario Reasoning | Membentuk kelompok yang dibolehkan, mencegah duplikasi basis, memeriksa hubungan antarobjek, serta membandingkan skenario | Tidak ada penggabungan tanpa kebijakan; skenario tidak mencemari kasus awal; perbedaan hasil dijelaskan melalui perubahan fakta atau profil |

Validasi pelaksanaan pembayaran tetap tidak termasuk task. Demikian pula penyaluran kepada mustahik, pemilihan delapan asnaf, payment gateway, kuitansi, akuntansi penerimaan amil, fidyah, waris, dan penetapan kepemilikan sengketa. Informasi cakupan zakat emiten hanya digunakan untuk mencegah pengenaan kembali pada kewajiban saham yang sama, sesuai dasar yang relevan; bukan fitur pemeriksaan sah atau tidaknya pembayaran masyarakat.

## 3. Siapa expert yang direpresentasikan?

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

## 4. Cakupan pengetahuan

Taksonomi hukum menggunakan fitrah dan sembilan kelompok zakat maal sebagaimana struktur regulasi Indonesia. Implementasi memisahkan peternakan dan perikanan karena input serta pola perhitungannya berbeda. Dengan demikian terdapat sebelas modul domain spesifik: FIT, MET, MON, TRD, AGR, LIV, FSH, MIN, IND, INC, dan RIK; GEN dan XAS merupakan pengetahuan lintas modul. Rujukan taksonomi: UU 23/2011 Pasal 4 dan PMA 52/2014.

Setiap modul mempunyai tiga lapisan cakupan: identifikasi kategori; penilaian/hitungan pada kasus yang telah didefinisikan; dan penanganan cabang yang belum dapat diputuskan. Daftar seluruh kategori tidak boleh dipakai sebagai klaim bahwa seluruh kemungkinan kasus fikih telah otomatis diselesaikan. Batas per cabang terdapat pada keputusan pengetahuan dan register gap.

**Kriteria luas cakupan:** setiap modul mempunyai jalur T1–T3 dan sedikitnya satu skenario relevan T4 atau alasan khusus mengapa hasilnya harus ditahan. **Kriteria kedalaman:** satu perubahan fakta penting dapat mengubah klasifikasi, syarat yang diminta, status, atau jumlah dengan alasan yang terlacak. Menambah sinonim kelas atau menggandakan rules tanpa memperluas kemampuan tersebut tidak menambah kedalaman.

## 5. Standar utama, sumber, dan perbedaan pendapat

Profil utama diberi nama sebagai **profil operasional proyek berbasis pedoman Indonesia**, bukan “seluruh ulama sepakat” atau “resmi disahkan BAZNAS”. PMA 52/2014 dibaca bersama perubahan PMA 69/2015 dan PMA 31/2019. Ketentuan BAZNAS yang spesifik periode dan fatwa MUI yang spesifik objek menjadi keputusan per lingkup, dengan konflik yang tetap terlihat. Pemilihan default adalah keputusan proyek yang harus dapat ditelusuri, bukan klaim bahwa peraturan negara menghapus seluruh perbedaan fikih.

Setiap pengetahuan mempunyai jenis: ketentuan eksplisit; interpretasi operasional; derivasi teknis; atau pendapat alternatif. Sumber dibedakan menjadi ayat/hadis sebagai dasar keilmuan, fatwa/ketentuan operasional untuk rincian kasus, peraturan/keputusan untuk lingkup Indonesia, dan penelitian teknis untuk desain/metode evaluasi. Sebuah paper informatika tidak menetapkan kadar zakat; ayat tentang kewajiban zakat tidak dengan sendirinya menjadi sumber semua angka dalam kalkulasi modern.

Urutan pemilihan parameter: cocok jenis objek → cocok profil dan metode basis → cocok tanggal berlaku serta periode penilaian → cocok wilayah/lembaga → cocok unit dan spesifikasi komoditas → versi yang diterbitkan untuk lingkup itu. Lebih dari satu kandidat yang masih sama kuat menimbulkan konflik, bukan pemilihan baris pertama. Tidak ada parameter cocok berarti masukan referensi belum tersedia, bukan angka nol.

## 6. Keputusan representasi yang dibakukan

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

## 7. Perilaku hasil yang tidak boleh ambigu

Status kualitas input, kemampuan otomatisasi, keputusan kewajiban, dan cakupan emiten adalah dimensi berbeda. Contoh: bukti emiten belum lengkap bukan berarti kewajiban saham tidak ada; batas nisab tidak tercapai bukan berarti data rusak; rule belum tersedia bukan berarti zakat nol.

Kelengkapan dinilai pada jalur keputusan yang aktif. Jika total kelompok sudah terbukti lengkap dan di bawah nisab, data histori haul yang tidak memengaruhi kesimpulan itu tidak perlu dipaksakan. Namun, jika satu aset atau sumber pendapatan belum dimasukkan dan dapat membuat ambang terlampaui, sistem tidak boleh mengeluarkan putusan negatif untuk kelompok tersebut.

Hasil dapat parsial. Modul yang dapat diselesaikan tetap ditampilkan, sedangkan modul tertahan menyebut fakta atau kebijakan yang diperlukan. Total keseluruhan tidak disajikan sebagai kewajiban final ketika masih ada scope yang belum terselesaikan, unit berbeda, periode tidak sebanding, atau kemungkinan duplikasi belum selesai. Alternatif profil ditampilkan sebagai hasil pembanding, tidak dijumlahkan dengan hasil utama.

Penjelasan untuk pengguna harus menjawab: apa objeknya, fakta apa yang dipakai, syarat mana yang terpenuhi atau tidak, bagaimana basis dan hasil diperoleh, standar mana yang digunakan, dan apa yang perlu dilakukan jika data belum cukup. Teks pengguna memakai bahasa Indonesia. Nama kelas, SWRL, dan error internal tersedia di rincian teknis untuk dosen/pengembang, bukan memenuhi layar konsultasi masyarakat.

## 8. Mengapa ini mempunyai fungsi expert system

Informasi umum seperti “tarif kategori tertentu” memang mudah dicari. Nilai sistem ada pada pengaitan fakta sebuah kasus dengan beberapa ketentuan sekaligus: menentukan kategori sebelum menghitung, mengelompokkan aset yang tepat, membedakan pemilik dan penanggung nafkah, memeriksa kecocokan parameter, menjaga hubungan pendapatan dengan tabungan, serta menjelaskan perubahan hasil ketika fakta berubah. Kemampuan tersebut harus dibuktikan dengan kasus, bukan dengan klaim promosi.

Prototype akan dinilai gagal sebagai KBR apabila keputusan substansial seluruhnya ditulis sebagai percabangan tersembunyi di aplikasi dan ontology hanya menyimpan label hasil. Uji penerimaan harus menunjukkan kontribusi aksioma dan aturan: penghilangan aturan klasifikasi yang relevan mengubah inferensi yang diharapkan; penghilangan kriteria kebijakan menghalangi atau mengubah asesmen; dan pengembalian aturan memulihkan hasil tanpa mengubah kode formula. Uji semacam ini disebut ablation dalam paket pengujian.

## 9. Keputusan yang dapat dilanjutkan tanpa menunggu pengguna

Codex boleh memperbaiki kesalahan sintaks, memilih versi patch dependensi yang kompatibel, merapikan kode, menambah tes untuk kegagalan konkret, dan memperbaiki bug sambil menjaga kontrak. Codex harus mencatat perubahan yang memengaruhi makna: basis bruto/neto, nisab, haul, prioritas sumber, status domain yang tadinya tertahan, serta penafsiran alternatif. Jika sumber tidak mendukung keputusan baru, perilaku rujukan yang sudah ditetapkan tetap berlaku. Mengganti makna agar sebuah tes lulus dilarang.

Nomor versi 1.0 adalah versi **baseline spesifikasi**. Label ini tidak berarti aplikasi sudah selesai, semua aturan sudah dapat dieksekusi, hasil telah disetujui ahli, atau boleh langsung dipublikasikan.
