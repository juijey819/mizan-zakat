# Mizan — Sistem Pakar Zakat Muzakki

## Identitas & Tujuan Produk
Mizan adalah aplikasi sistem pakar zakat berbasis pengetahuan (OWL + aturan SWRL pada mesin penalaran Pellet 2.2.0 dengan kebijakan terstruktur Python/FastAPI) untuk membantu muzakki di Indonesia mengevaluasi kewajiban zakat pribadi maupun badan usaha secara akurat, transparan, dan terhubung ke rujukan hukum/fikih resmi (UU 23/2011, PMA 52/2014, PMA 69/2015, SK BAZNAS, Fatwa MUI).

## Pengguna & Konteks Penggunaan
- **Muzakki awam kondisi sederhana**: penerima gaji, bonus, THR, freelance, atau pembayar zakat fitrah keluarga yang ingin segera mengetahui apakah sudah wajib berzakat dan berapa nominalnya dalam Rupiah tanpa harus memahami nisab, haul, atau istilah fikih.
- **Muzakki portofolio majemuk / bernilai tinggi & pengelola usaha**: pemilik gabungan penghasilan, tabungan bank, dana titipan/pinjaman, transfer internal, emas simpanan vs dagangan, saham jangka panjang vs jual-beli, aset perniagaan/industri, maupun entitas perusahaan (PT/CV/Koperasi/Syirkah) dengan komponen non-halal, piutang ragu, dan pajak terutang.
- **Peninjau akademik & operator**: dosen penguji, peneliti sistem pakar, dan operator pembaruan harga pasar acuan. Peralatan internal dan jejak mesin disediakan tanpa mengganggu antarmuka pengguna utama.

## Arah Desain & Estetika (Contemporary Islamic Editorial)
- **Palet & tipografi**: kanvas hangat `#f5f3eb` (Warm Ivory), aksen utama `#173d30` (Deep Forest), `#376b50` (Botanical Green), `#b69b66` (Muted Brass), tinta `#29342e`; tipografi kontras `Source Serif 4` untuk tajuk editorial dan `Plus Jakarta Sans` (`tabular-nums`) untuk antarmuka serta buku besar angka.
- **Prinsip pengalaman pengguna**: kompleksitas pengetahuan ditangani di dalam sistem pakar, bukan dibebankan ke formulir pengguna. Bahasa Indonesia alami menggantikan kode teknis di lapisan utama; diagnostik teknis (`RULE_FIRING`, OWL, kode kebijakan) tersedia secara bertahap bila dibuka.
- **Batas domain ([AGENTS.md](AGENTS.md))**: data yang belum lengkap tidak pernah dianggap nol atau gugur secara diam-diam; potensi tumpang tindih atau ketidakcocokan satuan tetap dipisahkan daripada digabung menjadi satu angka total yang menyesatkan. *(Asumsi penyelarasan editorial: kontrol pengembang seperti `Mode akademik` dan `Ruang operator` tetap dapat diakses untuk uji akademik dan pemeliharaan harga tanpa mendominasi halaman publik muzakki.)*
