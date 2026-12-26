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
