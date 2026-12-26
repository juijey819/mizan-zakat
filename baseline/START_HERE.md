# Zakat KBR — paket handoff implementasi 1.0

Tanggal baseline: 13 Desember 2026. Pemilik proyek: ahaf co.

## Status paket

Ini adalah **baseline desain dan kontrak implementasi**, disertai model OWL referensi, spesifikasi aturan, data sumber, contoh kontrak, dan laporan pemeriksaan yang benar-benar dijalankan. Ini belum merupakan aplikasi yang selesai atau layanan publik yang disahkan ahli. Status setiap pengujian berada di laporannya; jumlah spesifikasi pengujian tidak sama dengan jumlah tes engine yang sudah lulus.

Keputusan domain yang belum dapat dibuktikan diberi perilaku produk yang pasti: minta fakta relevan, tahan nominal akhir, atau arahkan telaah. Cabang yang tertahan tidak boleh diisi dengan asumsi agar demo tampak lengkap. Wawancara dan persetujuan ahli tidak menjadi penghalang implementasi akademik pada cakupan yang telah ditetapkan; keduanya tetap diperlukan untuk klaim validasi ahli dan tahap publik.

## Mulai dari sini

1. Baca `AGENTS.md` dan `CODEX_START.md`.
2. Baca dokumen utama di `docs/Zakat_Spesifikasi_Implementasi_v1.0.md` atau PDF dengan nama yang sama.
3. Gunakan `ontology/schema_catalog.json`, `knowledge/policy_decisions.json`, registry parameter, dan kontrak di `product/` sebagai spesifikasi terstruktur. Workbook katalog adalah tampilan untuk review, bukan sumber paralel yang boleh berubah tanpa migrasi.
4. Jalankan pemeriksaan paket di `validation/validate_handoff.py` dan `product/validate_contracts.py`. Ikuti README/harness ontology untuk pemeriksaan semantik.
5. Implementasikan M0 sampai M5 secara berurutan. M0 membuktikan kompatibilitas engine sebelum seluruh aplikasi bergantung padanya.

## Empat task yang tetap

| ID | Task | Hasil yang harus dibuktikan |
|---|---|---|
| T1 | Asset and Income Classification | Kategori dari fakta, tujuan dan konteks; ambiguitas tetap terlihat. |
| T2 | Zakat Obligation Assessment | Evaluasi kriteria dan keputusan dalam satu scope, dengan alasan. |
| T3 | Zakat Calculation and Assessment | Basis, parameter, kadar, jumlah/paket, unit, dan sumber yang cocok. |
| T4 | Multi-Asset and Scenario Reasoning | Kelompok yang tepat, pengendalian overlap, dan perubahan hasil pada konteks baru. |

Validasi pelaksanaan pembayaran bukan task proyek. Sistem tidak perlu payment gateway, distribusi mustahik, fidyah, atau pembagian waris.

## Isi folder

| Folder | Fungsi |
|---|---|
| `docs/` | Keputusan, desain domain, arsitektur, produk, bukti riset, dan gerbang penerimaan. |
| `ontology/` | Kamus kanonik, migrasi, model OWL, aksioma contoh, aturan SWRL, query, serta harness/laporan semantik. |
| `knowledge/` | Kebijakan, kontrak 141 logika asal, parameter, tabel ternak, keputusan gap, dan audit sumber. |
| `product/` | JSON Schema, field form, pemetaan transport, contoh, CQ, invariant, dan spesifikasi pengujian. |
| `reference/` | Workbook v0.2 asli dan isi asal yang dinormalisasi untuk jejak perubahan. |
| `evidence/` | Lima dokumen primer peraturan/keputusan yang diarsipkan beserta hash dan URL penerbit. |
| `validation/` | Pemeriksaan integrasi paket dan self-evaluation; tidak menggantikan tes aplikasi. |

## Aturan membaca konflik versi

Workbook v0.2 merupakan bahan asal. Koreksi eksplisit pada keputusan 1.0, pemetaan migrasi, dan disposition fixture mengungguli teks lama. Kontrak API adalah sumber nama enum dan struktur payload; keputusan pengetahuan menentukan makna hukumnya; katalog ontology menentukan IRI dan tipe semantik. Jika ketiganya bertentangan, catat konflik konkret dan perbaiki bersama tesnya. Jangan memilih salah satu diam-diam.

Nilai pada fixture adalah data sintetis untuk menguji kontrak, bukan harga pasar atau keputusan resmi baru. `NOT_RUN`/`EXPECTED_NOT_RUN` tidak boleh diganti menjadi PASS hanya karena schema valid. Bukti OWL yang lulus hanya mencakup model dan assertion yang diuji pada harness tersebut.

## Batas yang sengaja dipertahankan

Katalog mencakup sebelas domain, tetapi tidak mengklaim seluruh variasi fikih telah diotomatisasi. Contoh penting: uang fitrah memerlukan tarif yang tepat wilayah/lembaga dan tanggalnya; beberapa bagian tabel ternak masih tertahan; metode digital, biaya pada kategori tertentu, serta kasus kepemilikan kompleks memerlukan telaah. Daftar lengkap ada pada `knowledge/unresolved.json` dan keputusan tiap modul. Model tidak menyimpulkan zakat nol untuk kasus seperti itu.

Kesiapan publik adalah tahap M6 tersendiri: review ahli pada cabang aktif, pengujian aplikasi nyata, pemutakhiran referensi, privasi, keamanan, dan pengelolaan operasional. Menyelesaikan spesifikasi ini tidak membuktikan seluruh syarat tersebut sudah terpenuhi.
