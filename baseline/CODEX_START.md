# Instruksi awal untuk Codex

Salin instruksi berikut setelah folder handoff tersedia dalam workspace Codex.

> ahaf co meminta implementasi Zakat Knowledge-Based Reasoning Expert System dari baseline handoff 1.0 ini. Baca START_HERE.md, AGENTS.md, dokumen spesifikasi, katalog ontology, kontrak pengetahuan, dan schema produk sebelum mengubah kode. Empat task tetap T1 klasifikasi, T2 asesmen kewajiban, T3 perhitungan/asesmen, dan T4 multi-aset/skenario. Seluruh sebelas modul harus mempunyai perilaku sesuai cakupan yang ditetapkan, termasuk guard dan referral untuk cabang yang belum didukung.
>
> Kerjakan M0–M5 sampai prototype akademik dapat dijalankan dan direproduksi. Mulai dengan pembuktian integrasi OWLAPI/HermiT dan SWRLAPI/Drools pada proses terpisah; pilih dan kunci versi berdasarkan pengujian aktual. Lanjutkan core, jalur vertikal awal, semua modul, UI, dan laporan. Tidak perlu menunggu persetujuan untuk instalasi dependency yang diizinkan, perbaikan bug, atau keputusan kode rutin.
>
> Pertahankan OWL 2 DL/SROIQ(D), konteks per run, standar utama yang berversi, status unknown yang benar, Decimal, dan bukti fakta–aturan–sumber. Jangan mengganti inferensi substansial dengan hasil hardcoded. Jangan mengaktifkan cabang review melalui asumsi hukum baru. Gunakan legacy workbook sebagai jejak asal, bukan otoritas yang mengalahkan koreksi 1.0.
>
> Sediakan ontology yang dapat dibuka di Protégé, rules yang benar-benar dijalankan engine, aplikasi lokal, fixture, laporan uji, petunjuk reproduksi, serta penjelasan tiap hasil. Bedakan uji kontrak, uji ontology, uji SWRL, uji aplikasi, dan verifikasi ahli. Jangan mempublikasikan layanan atau mengklaim siap publik sebagai bagian otomatis dari pekerjaan ini. Jika menemukan blocker nyata, laporkan secara spesifik dan teruskan bagian lain yang masih dapat dikerjakan.

## Keluaran pertama yang diharapkan

Decision log M0 dan manifest dependency yang benar-benar diuji, model mini serta fixture yang dipakai, perintah reproduksi, hasil entailment dan rule, dan daftar perbaikan teknis terhadap skeleton. Setelah itu lanjutkan M1–M5; jangan berhenti pada rencana tertulis bila lingkungan memungkinkan pekerjaan berikutnya.

## Mengukur perubahan yang sah

Bug sintaks, packaging, schema yang tidak konsisten, dan adapter merupakan revisi teknik yang diharapkan dapat ditemukan lewat tes. Perubahan makna hukum harus mempunyai sumber dan decision log. Baseline matang mengurangi keputusan mendasar yang harus ditebak; ia tidak membuat hasil implementasi kebal terhadap pengujian dan koreksi.
