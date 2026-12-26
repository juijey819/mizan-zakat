# Instruksi implementasi Zakat KBR

## Otoritas dan tujuan

Bangun sistem akademik yang berjalan untuk empat task pada START_HERE dan seluruh sebelas modul yang ditetapkan. Pertahankan keputusan domain dan batas otomatisasi pada baseline ini. Tugas ini bukan mengganti ontology dengan kalkulator hardcoded atau chatbot penjawab fikih bebas.

Gunakan bahasa Indonesia untuk antarmuka. Mulai jawaban kepada pemilik proyek dengan `ahaf co`. Sampaikan temuan material, keterbatasan, dan hasil pemeriksaan secara langsung. Jangan memberi klaim validasi ahli, persetujuan BAZNAS, atau kelulusan tes tanpa bukti.

## Mulai di sini

- Baca `HANDOFF.md` untuk state rilis, arsitektur dan perintah reproduksi. Gunakan `TASKS.md` untuk backlog dan `evaluation/REPORT.md` untuk bukti terakhir.
- Bekerja di akar sumber yang memuat `zakat/api.py`, `engine/Worker.java` dan `ontology/zakat-integrated.owl`. `baseline/` adalah konteks historis. Instruksi teknis engine lama di arsip itu sudah digantikan oleh konfigurasi rilis aktif saat ini (katalog `v2.0.0`, OWL 45 aturan SWRL, Pellet 2.2.0 / OWL API 4.2.8).

## Cara bekerja

- Lanjutkan implementasi dan perbaikan rutin tanpa meminta izin berulang. Dependency, struktur internal kode, dan perbaikan sintaks dapat dipilih secara mandiri selama kontrak semantik tetap terjaga.
- M0 sudah lulus pada rilis terdokumentasi. Gunakan `bash run` dan `bash test` untuk reproduksi. Jalankan pemeriksaan profil, entailment, SWRL dan paritas lagi bila mengubah basis pengetahuan atau worker.
- Perlakukan `ontology_schema_reference` sebagai model referensi yang sudah mempunyai pemeriksaan terbatas, bukan sebagai seluruh knowledge base produksi.
- Gunakan Pellet sebagai reasoner tunggal. Gunakan artefak OWL terintegrasi dan laporkan profil inti DL terpisah dari ekstensi SWRL. Pertahankan kasus OWL sintetis di file uji.
- Gunakan ontology/aturan untuk inferensi substansial. Backend bertanggung jawab atas validasi tertutup, agregasi, kalender, kalkulasi, dan orkestrasi yang tercatat.
- Simpan seluruh file implementasi dalam satu repository. Sediakan satu perintah untuk menjalankan aplikasi lokal dan satu perintah untuk tes. Jangan menambah layanan terdistribusi tanpa kebutuhan nyata.

## Larangan perubahan makna diam-diam

- Jangan mengubah nisab, kadar, basis bruto/neto, haul, kalender, cakupan sumber, atau metode pengelompokan untuk menyesuaikan contoh yang salah.
- Jangan membuka cabang yang berstatus REVIEW_REQUIRED/UNSUPPORTED hanya agar semua kasus mempunyai angka.
- Jangan menafsirkan data hilang sebagai false, tidak wajib, atau nol.
- Jangan menggunakan parameter pendapatan tahun tertentu sebagai nisab maal umum tanpa kebijakan yang mendukungnya.
- Jangan mencampur hasil profil alternatif atau unit berbeda menjadi satu total.
- Jangan memakai kembali graph inferred baseline sebagai fakta skenario.
- Jangan menerima field turunan seperti keputusan kewajiban, basisComplete atau allDataValid dari pengguna publik.
- Jangan menamai daftar rule terkait sebagai firing trace. `RULE_FIRING` perlu event engine; witness perlu body yang dibuktikan dan head yang teramati pada run yang sama.
- Jangan mengubah status NOT_RUN menjadi PASS tanpa mengeksekusi pemeriksaan yang dimaksud.

## Bila menemukan konflik

Perbaiki bug teknik sambil menambah atau memperbarui tes yang relevan. Bila konflik mengubah makna domain, tunjukkan ID, sumber, dan cabang terdampak dalam decision log. Jika belum ada dukungan sumber untuk memilih keputusan baru, pertahankan perilaku review yang telah ditetapkan dan lanjutkan bagian lain yang dapat diselesaikan. Wawancara ahli tidak dipaksakan sebagai prasyarat akademik, tetapi tidak boleh diklaim sudah terjadi.

## Bukti selesai

Laporkan file yang diubah, langkah menjalankan, tes aktual beserta versi engine, batas yang belum selesai, dan contoh empat task. Bedakan pengujian akademik, publikasi privat frontend, dan kesiapan backend publik. Perbarui HANDOFF.md dan TASKS.md ketika status atau cara menjalankan berubah.
