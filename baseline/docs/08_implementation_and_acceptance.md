# Kontrak pelaksanaan untuk Codex

## 1. Arsitektur yang dipilih

Baseline menggunakan antarmuka React/TypeScript; API dan orkestrasi Python/FastAPI; kalkulasi uang dan besaran dengan Decimal; validasi JSON Schema serta SHACL; worker Java untuk OWLAPI/HermiT dan worker aturan SWRLAPI/Drools; penyimpanan lokal SQLite untuk prototype. PostgreSQL merupakan target saat multiuser publik, dengan migrasi dan pengujian tersendiri. Ini keputusan rekayasa proyek, bukan klaim bahwa kombinasi tersebut satu-satunya pilihan yang benar.

Pemilihan beberapa runtime memiliki biaya: instalasi, kontrak serialisasi, dan kompatibilitas dependensi lebih rumit. Pemisahan dipilih agar komponen OWL DL dan engine SWRL tidak diasumsikan mempunyai kemampuan yang sama. Untuk mengendalikan beban, seluruhnya berada di satu repository, dijalankan melalui satu perintah lokal; worker awal boleh berupa proses baris-perintah JSON, tanpa message broker atau sistem layanan terdistribusi. Kubernetes, microservices publik, pencarian vektor, LLM pembuat putusan, dan payment gateway tidak menjadi prasyarat prototype.

Versi dependensi tidak dikarang dalam spesifikasi. Langkah pertama implementasi adalah membuktikan pasangan versi yang kompatibel untuk model mini, lalu mengunci versi, file lock, dan lingkungan eksekusinya. Ini pekerjaan teknik terukur, bukan izin mengubah kontrak domain. Bila dependency tree OWLAPI/HermiT dan SWRLAPI berbenturan, proses worker terpisah mempertahankan kontrak yang sama; tidak boleh diam-diam menurunkan ontology ke OWL RL lalu mengklaim pengujian SROIQ(D).

Dasar teknis: [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/); [SWRLAPI/Drools](https://github.com/protegeproject/swrlapi-drools-engine) mendeskripsikan engine OWL 2 RL dan SWRL. Berkas ontology core untuk pemeriksaan OWL 2 DL dipisahkan dari serialisasi rules. Persyaratan SROIQ(D) berarti penggunaan konstruk yang sah dan bermakna; bukan menambah role chain atau nominal tanpa kebutuhan hanya agar semua huruf muncul.

## 2. Aliran pemrosesan wajib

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

## 3. Integrasi Protégé

Paket implementasi harus menyediakan ontology core dan modul impor lokal dengan namespace serta version IRI konsisten. Pengguna dapat membukanya di Protégé tanpa mengambil sumber remote yang tidak terkendali. Protégé digunakan untuk melihat hierarki, aksioma, individual kasus, dan hasil reasoner; tidak dianggap sebagai bahasa ontology atau backend aplikasi.

Hasil yang perlu disediakan: screenshot atau rekaman pembukaan ontology pada lingkungan yang benar-benar tersedia; laporan OWL 2 DL profile check; daftar kelas unsatisfiable; status konsistensi; dan uji entailment positif/negatif. Parsing RDF/XML/Turtle saja tidak memenuhi syarat tersebut. Jika GUI Protégé belum dijalankan, laporan harus menyebutnya walaupun OWLAPI berhasil membuka berkas.

Untuk SWRL, laporan terpisah memuat engine dan versi, rule yang dimuat, built-in yang didukung, keluaran yang teramati, serta batas pencatatan provenance. Rule tidak boleh diberi status executable karena teksnya tampak seperti SWRL. Semua variabel harus terikat pada individu/data yang sesuai dan rule dalam scope kebijakan yang benar.

## 4. Milestone dengan keluaran konkret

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

## 5. Kriteria kualitas dan pengujian

**Semantik:** ontology berada dalam profil yang diminta; tidak ada kontradiksi yang tak dijelaskan; kelas bernama yang seharusnya dapat diisi tidak unsatisfiable; entailment sesuai kasus; tidak ada kebocoran antarcontext/profil/skenario. Keberhasilan konsistensi saja tidak membuktikan klasifikasi benar.

**Pengetahuan:** semua rule terhubung ke proposisi dan locator; pilihan default serta alternatif eksplisit; sumber bertanggal serta parameter sepadan; contoh sintetis tidak dilabel harga aktual. Cakupan aturan yang menghasilkan keputusan dihitung terpisah dari aturan yang mengarahkan review.

**Perhitungan:** batas nisab menggunakan perbandingan yang ditetapkan; konversi tidak dilakukan tanpa dasar; angka presisi dan pembulatan tercatat; unit ternak/berat/liter/uang tidak dijumlahkan bersama; basis negatif tidak diam-diam menghasilkan zakat negatif. Rumus tidak diulang di frontend.

**Produk:** label input dapat dipahami; pertanyaan hanya muncul jika relevan; pengguna mendapat alasan mengapa fakta diminta; total parsial ditandai; status error berbeda dari putusan belum wajib. Navigasi keyboard, pembacaan label, dan tampilan seluler diuji pada alur utama.

**Reproduksi:** input, profil, parameter dan artefak versi sama menghasilkan hasil substantif yang sama. Urutan rule firing boleh berbeda tanpa mengubah kesimpulan; ID aktivitas/waktu eksekusi yang baru tidak dihitung sebagai perubahan substantif. Cache harus memasukkan versi profil, rules, ontology, parameter, input, serta mode evaluasi dalam kuncinya.

**Target kinerja rekayasa awal, belum terukur:** satu kasus interaktif hingga 50 objek dan 1.000 peristiwa ditargetkan selesai dalam 5 detik pada lingkungan benchmark yang dicatat, setelah worker siap. Batas sementara 2 MiB per request dan timeout run 30 detik mencegah pekerjaan tidak terkendali. Angka ini target konfigurasi, bukan hasil benchmark; sesuaikan berdasarkan pengukuran tanpa mengurangi ketepatan reasoning. Run yang timeout berstatus kegagalan eksekusi, tidak dianggap tidak wajib.

## 6. Data dan akses

Mode akademik memakai data sintetis dan ID pseudonim. Nama lengkap, NIK, nomor rekening, login bank, alamat lengkap, dan foto identitas tidak diperlukan untuk empat task. Nilai, waktu, status hak, dan informasi agama yang relevan tetap harus diperlakukan sebagai data sensitif ketika dipakai pada kasus nyata.

Mode konsultasi tanpa akun adalah pilihan awal. Kasus disimpan hanya sepanjang sesi atau diekspor atas tindakan pengguna. Jika penyimpanan lintas sesi dibuat, persetujuan, masa simpan, penghapusan, serta kontrol akses harus jelas. Log operasional tidak berisi ledger/identitas lengkap; log keputusan disimpan terpisah dari log diagnostik dan aksesnya dibatasi.

Pengguna umum boleh mengubah fakta dan membuat skenario. Operator boleh membantu memasukkan kasus dengan kewenangan yang diberikan pengguna. Pengelola pengetahuan boleh menyiapkan versi profil/parameter, tetapi publikasi versi membutuhkan hasil pemeriksaan yang tercatat. Role aplikasi bukan gelar ahli dan tidak membuat seseorang otomatis berwenang menetapkan hukum baru.

Pengujian keamanan publik mencakup isolasi kasus antar pengguna, autentikasi operator, pembatasan request, pelindungan ekspor, sanitasi masukan, penggunaan HTTPS, pengelolaan rahasia, cadangan dan pemulihan, serta kebijakan retensi. Ini syarat teknis proyek, bukan klaim kepatuhan hukum lengkap. Review kewajiban perlindungan data dilakukan sebelum layanan publik menerima data pribadi.

## 7. Aturan perubahan dan sumber kebenaran

Dalam handoff ini, katalog, kontrak, dan keputusan baseline merupakan spesifikasi; workbook v0.2 disertakan sebagai rekam jejak. Penjelasan lama yang bertentangan dengan koreksi eksplisit baseline tidak digunakan. Pada implementasi, artefak OWL/aturan/parameter yang ditetapkan sebagai sumber kebenaran harus mempunyai satu arah sinkronisasi ke katalog dan dokumentasi; spreadsheet hasil ekspor bukan salinan paralel yang boleh diubah bebas tanpa migrasi.

Setiap perubahan makna mencatat ID keputusan, alasan, sumber, objek terdampak, migrasi, dan tes regresi. Perbaikan editorial atau nama tidak boleh mengubah hasil hukum tanpa catatan. Update sumber tidak mengubah laporan historis yang sudah dibekukan. Branch eksperimen atau profil alternatif tidak langsung menjadi default.

Jika Codex menemukan konflik antarfile, prioritaskan kontrak status/API yang konsisten, keputusan domain yang mempunyai sumber spesifik, dan catatan koreksi terakhir. Buat issue desain yang menunjukkan konflik konkret; jangan mengisi kekosongan dengan asumsi hukum. Perbaikan kompatibilitas teknis boleh dilakukan dan didokumentasikan tanpa menunggu konfirmasi, selama makna dan persyaratan pengguna tetap terjaga.

## 8. Definisi selesai

Pekerjaan implementasi akademik selesai ketika seluruh empat task berjalan untuk cakupan kasus yang didefinisikan; seluruh modul mempunyai perilaku yang benar termasuk abstention spesifik; ontology dan rules diuji dengan engine nyata; hasil mempunyai dukungan dan sumber; skenario terisolasi; dan langkah reproduksi berhasil dari lingkungan bersih. Tidak ada syarat jumlah 200 SWRL, jumlah class tertentu, atau klaim bahwa semua perbedaan pendapat telah selesai.

Laporan akhir Codex harus memisahkan: file yang dibuat; pemeriksaan yang benar-benar dijalankan; tes yang lulus/gagal; tes yang belum dapat dijalankan; dan masalah pengetahuan yang tetap terbuka. Uji kontrak dalam handoff ini tidak boleh disalin sebagai laporan keberhasilan aplikasi. Kesiapan publik baru dinyatakan pada tahap M6 untuk scope yang telah divalidasi.
