# Instruksi implementasi Zakat KBR

## Otoritas dan tujuan

Bangun sistem akademik yang berjalan untuk empat task pada START_HERE dan seluruh sebelas modul yang ditetapkan. Pertahankan keputusan domain dan batas otomatisasi pada baseline ini. Tugas ini bukan mengganti ontology dengan kalkulator hardcoded atau chatbot penjawab fikih bebas.

Gunakan bahasa Indonesia untuk antarmuka. Mulai jawaban kepada pemilik proyek dengan `ahaf co`. Sampaikan temuan material, keterbatasan, dan hasil pemeriksaan secara langsung. Jangan memberi klaim validasi ahli, persetujuan BAZNAS, atau kelulusan tes tanpa bukti.

## Cara bekerja

- Lanjutkan implementasi dan perbaikan rutin tanpa meminta izin berulang. Dependency, struktur internal kode, dan perbaikan sintaks dapat dipilih secara mandiri selama kontrak semantik tetap terjaga.
- Mulai dengan M0: buktikan OWL 2 DL, satu inferensi OWL, satu rule SWRL dengan data decimal, bridge hasil, dan cara mengambil bukti. Kunci versi setelah teruji.
- Perlakukan `ontology_schema_reference` sebagai model referensi yang sudah mempunyai pemeriksaan terbatas, bukan sebagai seluruh knowledge base produksi.
- Pisahkan core OWL 2 DL dari lapisan SWRL. Worker Drools tidak menggantikan pemeriksaan OWL 2 DL oleh reasoner yang sesuai.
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

Laporkan file yang diubah, langkah menjalankan, tes aktual beserta versi engine, batas yang belum selesai, dan contoh empat task. Akademik selesai setelah M0–M5 lolos pada cakupan aktif. Tahap publik M6 tidak otomatis diotorisasi oleh permintaan implementasi lokal.
