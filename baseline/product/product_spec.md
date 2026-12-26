# Spesifikasi produk, kontrak data, dan penerimaan Zakat KBR

Versi: **1.0 — baseline implementasi akademik**. Tanggal penyusunan: 13 Desember 2026. Dokumen ini menetapkan perilaku yang harus dibangun; tidak menyatakan mesin ontology sudah berjalan atau hasilnya sudah diverifikasi ahli.

## 1. Batas keputusan dan manfaat pengguna

Produk membantu pengguna menyusun fakta yang tersebar, mengenali kategori yang tepat, menilai syarat pada konteks tertentu, menghitung hasil yang memang didukung pengetahuan, dan membandingkan perubahan fakta. Nilai tambah utamanya adalah keputusan yang menggabungkan beberapa fakta beserta alasan dan sumber spesifiknya. Hasil berlaku terhadap fakta yang diberikan, periode, wilayah, profil, dan versi pengetahuan yang dicantumkan.

Empat task tetap: **T1 klasifikasi aset/penghasilan; T2 penilaian kewajiban; T3 perhitungan/asesmen; T4 reasoning multi-aset dan skenario.** Validasi pelaksanaan pembayaran tidak ditambahkan. Tidak ada transfer uang, penerimaan donasi, kuitansi pembayaran, atau penetapan mustahik dalam baseline ini. Cakupan zakat mencakup fitrah dan seluruh kelompok maal yang telah ditetapkan proyek; cabang dengan pengetahuan tidak cukup menghasilkan pertanyaan lanjutan atau rujukan yang spesifik.

Risiko paling besar adalah tampilan angka yang tampak pasti meskipun data, sumber, atau pilihan standar belum lengkap. Karena itu, status input, status keputusan, kesiapan aturan, dan status eksekusi dipisahkan. Sistem dilarang memakai nol sebagai pengganti data yang hilang.

## 2. Pengguna, hak akses, dan alur kerja

| Peran | Tujuan | Hak yang tersedia | Batas |
|---|---|---|---|
| Pengguna umum | Menilai keadaan sendiri/keluarga dan memahami sebab hasil | Membuat kasus miliknya, mengisi fakta, melihat sumber, membuat skenario, mengekspor hasil | Tidak mengubah aturan, harga resmi, atau status verifikasi sumber |
| Amil/operator | Membantu pencatatan kasus dan menjelaskan keluaran | Semua kemampuan kasus yang ditugaskan; melihat rincian fakta dan jejak aturan | Tidak dapat mengesahkan pengetahuan hanya dengan mengubah hasil kasus |
| Pengelola pengetahuan | Memelihara versi ontology, aturan, profil dan parameter | Mengusulkan versi, menjalankan gate, mempublikasikan paket yang lolos prosedur proyek | Perubahan tidak menimpa hasil lama; bukan kewenangan otomatis untuk mengesahkan fikih |
| Reviewer/dosen | Menilai representasi pakar dan bukti kerja | Mengakses kasus sintetis, schema, ontology, laporan pengujian, dan sumber | Akses kasus nyata mengikuti izin pemilik |

Baseline akademik berjalan lokal. Kasus demo memakai data sintetis dan tidak perlu nama/NIK/nomor rekening. Mode publik merupakan target kelanjutan dengan gate tambahan. Tidak ada kewajiban wawancara ahli sebelum prototype akademik dapat dikerjakan.

### Alur pengguna umum

1. **Mulai asesmen.** Pilih kasus individu/badan usaha, tanggal/periode, wilayah, dan tujuan. Profil utama yang dipakai terlihat dengan penjelasan singkat; pengguna tidak perlu memahami istilah ontology.
2. **Daftar fakta awal.** Pilih bentuk yang dimiliki atau aktivitas: uang, emas/perak, usaha, panen, ternak, perikanan, tambang, penghasilan, benda temuan, atau kebutuhan fitrah. Ini input bentuk/aktivitas, bukan kesimpulan kategori zakat.
3. **Pertanyaan menyesuaikan.** Setelah T1 membentuk kandidat, sistem hanya meminta fakta yang diperlukan cabang tersebut. Tujuan emas untuk dijual dapat membuka formulir niaga. Jawaban “belum tahu” tetap tersedia.
4. **Tinjau fakta dan cakupan.** Tampilkan aset/penerimaan unik, pemilik, periode, dan pertanyaan apakah masih ada komponen relevan. Deklarasi kelengkapan dicatat sebagai pernyataan pengguna, bukan bukti independen.
5. **Lihat hasil per asesmen.** Pengguna melihat klasifikasi, status kewajiban, hasil yang dapat dihitung, fakta yang belum ada, alasan, dan sumber. Bagian yang sudah dapat diputuskan tetap berguna ketika bagian lain tertahan.
6. **Bandingkan skenario.** Pengguna mengubah satu atau beberapa fakta dalam salinan kasus. Sistem menjalankan ulang dan membandingkan hasil yang satuan serta konteksnya kompatibel. Baseline tetap utuh.

Form menjadi antarmuka utama. Kolom narasi dapat menampung penjelasan tambahan. Narasi tidak langsung menjadi fakta pasti atau perintah untuk mesin. Jika ekstraksi bahasa alami ditambahkan kemudian, hasil ekstraksinya harus dikonfirmasi dan disimpan sebagai fakta terstruktur; itu tidak mengubah aturan zakat.

## 3. Kontrak empat task

| Task | Fakta utama | Keluaran wajib | Kapan tidak boleh menyimpulkan |
|---|---|---|---|
| T1 | Bentuk objek, kegiatan, tujuan, hubungan kepemilikan, konteks waktu | `ClassificationResult` per `AssessmentContext`; kandidat; kategori terpilih jika unik; alasan | Tujuan campuran/tidak diketahui, instrumen belum jelas, benda temuan tanpa konteks cukup |
| T2 | Kategori terpilih, `CategoryPolicy`, kriteria relevan, basis/grup, bukti temporal | Evaluasi setiap syarat, status keputusan dan alasan, kebutuhan fakta tambahan | Data kritis belum ada, basis belum lengkap untuk kesimpulan di bawah nisab, konflik kebijakan belum memiliki default yang sah dalam scope |
| T3 | Basis yang disepakati, ambang/kadar/tabel terpilih, keputusan T2, unit | Formula, substitusi nilai, angka mentah, tampilan pembulatan, parameter dan sumber | Unit tidak kompatibel, parameter tidak berlaku, formula belum disahkan, keputusan masih tidak diketahui |
| T4 | Beberapa objek/kejadian, hubungan ekonomi, identitas, pemilik/periode, skenario | Grup yang diizinkan, deteksi duplikasi/overlap, hasil per scope, perubahan status/nominal jika sebanding | Penggabungan lintas kategori tanpa dasar, profil campur, baseline dan alternatif berbeda satuan tanpa konversi |

T1 tidak menetapkan semua pemilik emas sebagai wajib zakat. T2 menilai hubungan objek dan pemilik pada satu asesmen. T3 tidak boleh berjalan hanya karena sebuah objek termasuk kategori zakat. T4 tidak berarti menjumlah semua angka yang terlihat.

## 4. Kontrak input dan kamus field

`input_schema.json` memakai JSON Schema Draft 2020-12. Schema memeriksa struktur, tipe, dan field yang diperbolehkan; kelengkapan semantik memerlukan pemeriksaan domain terpisah. Untuk `format` seperti tanggal, validator harus mengaktifkan pemeriksaan format, bukan menganggap anotasi sudah memvalidasi. Pemeriksaan paket ini menemukan bahwa checker tanggal opsional tidak aktif pada runtime awal; `validate_contracts.py` sekarang memasang pemeriksaan ISO date-time dengan offset dan tanggal kalender sah secara eksplisit. [TECH-JSONSCHEMA]

`field_registry.json` memetakan seluruh **75 field inventory**, ditambah empat pertanyaan kondisional tentang identitas kejadian panen, musim, siklus operasi, dan anggota scope kelengkapan ke lokasi kanonis, pertanyaan pengguna, kondisi tampil, kebutuhan keputusan, tipe sumber, dan referensi lama. Tanda `*` pada `pointer_templates` berarti elemen array; itu template yang diperluas UI, bukan JSON Pointer literal ke satu elemen. `row_selector` menyeleksi jenis komponen. Field registri resmi dipisahkan dari payload pengguna.

### Konvensi data yang ditetapkan

- Uang dan kuantitas desimal menggunakan string kanonis, misalnya `"150000000.25"`; backend menghitung dengan Decimal. Pemisah ribuan/lokal hanya pada tampilan. JSON angka pecahan tidak diterima untuk nilai finansial.
- Ketidaktahuan menggunakan `null` untuk nilai atau `UNKNOWN` pada enum. Angka `"0"` berarti nol yang benar-benar dilaporkan. Kerugian/laba bersih dan basis neto turunan boleh bertanda negatif melalui tipe signed; nilai aset, gross income dan nominal zakat tetap nonnegatif. Boolean epistemik memakai `TRUE/FALSE/UNKNOWN`, bukan `false` sebagai default.
- Jumlah ekor/lembar saham berupa integer nonnegatif. Fraksi kepemilikan dan kemurnian diverifikasi berada pada 0..1 dengan Decimal; pola string schema saja belum memeriksa rentang numeriknya.
- Setiap objek mempunyai ID; aset ekonomis dan snapshot dibedakan. Perubahan nilai/waktu menghasilkan snapshot baru. ID tidak boleh berisi nomor rekening atau identitas negara.
- Semua referensi ID harus terselesaikan dalam kasus yang diizinkan atau registri versi yang dipilih. User tidak dapat menunjuk sembarang file/URL agar backend membacanya.
- Setiap kuantitas menyertakan unit. Jenis logam, harga per lembar, bentuk gabah/beras, dan jumlah hasil yang sudah menjadi bagian pemilik harus eksplisit.
- Tanggal memakai ISO 8601 dengan offset. Zona Indonesia tersedia `Asia/Jakarta`, `Asia/Makassar`, `Asia/Jayapura`. Batas waktu lokal tidak dipukul rata menjadi tengah malam Jakarta.
- User tidak mengisi `nisabMet`, `haulSatisfied`, `wajib`, `rate`, atau `amountDue`. Field ini tidak ada pada schema publik; tambahan tersebut ditolak.
- `source_facts` mencatat aktivitas dan sifat pernyataan tentang kehalalan. Pernyataan user bukan penetapan hukum independen. Aktivitas bercampur atau disengketakan memerlukan pemisahan komponen atau review sesuai aturan.
- Histori boleh berupa rangkaian perubahan lengkap atau bukti saldo minimum interval yang cukup. Jangan meminta transaksi detail jika bukti interval dapat memenuhi kebutuhan dengan lebih sedikit data.

### Cabang formulir per modul

| Modul | Pertanyaan awal yang memicu cabang | Kelanjutan yang diperlukan | Hasil berguna jika masih tertahan |
|---|---|---|---|
| FIT | Jiwa yang dinilai dan hubungan nafkah | Agama, lahir/meninggal sekitar cutoff jika relevan, mandiri/tanggungan, sumber tersedia/kebutuhan, satuan hasil dan acuan lokal | Jiwa mana yang perlu diperjelas, kekurangan data surplus/cutoff, alternatif satuan/standar terpisah |
| MET | Jenis logam dan tujuan penggunaan | Berat, kemurnian, kepemilikan/gadai, histori, valuasi bila digabung | Klasifikasi simpanan/niaga/perhiasan, alasan belum dapat memakai nisab tertentu |
| MON | Saldo/instrumen dan pemilik | Snapshot per aset, histori grup, utang relevan; untuk saham tambah tujuan, sektor, bukti syariah dan cakupan emiten | Kelompok uang yang jelas, pertanyaan khusus instrumen, alasan basis investasi belum dipilih |
| TRD | Kegiatan usaha dan tujuan aset | Pilih total atau komponen neraca, siklus operasi bila relevan, aktiva lancar, kewajiban pendek, piutang diragukan, aset tetap | Komponen layak/tidak layak/meragukan beserta basis sementara yang diberi label |
| AGR | Panen, komoditas, kuantitas dan hak hasil | Bentuk/unit gabah, irigasi, biaya, konversi jika non-gabah, scope event | Kebutuhan konversi atau kebijakan irigasi, klasifikasi dan sumber kategori |
| LIV | Spesies, jumlah, pemeliharaan dan tujuan | Histori hak/jumlah, kelompok, umur/kualitas hewan keluaran dari tabel resmi | Re-klasifikasi niaga, band yang belum aman, penjelasan konflik tabel |
| FSH | Budidaya/tangkapan, satu event/berkelanjutan | Nilai hasil, pemilik, biaya dan waktu panen | Identifikasi konflik bruto/neto atau cakupan periode |
| MIN | Kegiatan ekstraksi dan hak atas hasil | Bukti hak/izin, nilai hasil, biaya dan histori | Pembedaan dari rikaz, kebutuhan bukti hak atau definisi basis |
| IND | Produksi barang/jasa badan usaha/campuran | Neraca, segmen, histori dan harga acuan yang sesuai | Segmen yang perlu dipisah dan sebab perbedaan nisab |
| INC | Setiap penerimaan unik dan periode | Tanggal, bruto, sumber, gaji/bonus/THR/honor; detail digital bila relevan | Rekap penerimaan, kelengkapan periode, konsekuensi standar bruto/neto |
| RIK | Konteks benda ditemukan | Dugaan cagar budaya, hak yang sudah ditetapkan, nilai bagian sah | Kandidat luqatah/temuan budaya/tambang, alasan rujukan tanpa nominal rekayasa |

## 5. Status keputusan dan pertanyaan lanjutan

API memakai enum bahasa Inggris yang stabil; UI menggunakan kalimat Indonesia. Tidak ada satu label “valid” yang mewakili seluruh proses.

| Dimensi | Nilai | Arti |
|---|---|---|
| `input_status` | VALID, INCOMPLETE, INVALID | Kecukupan/kebenaran bentuk fakta yang relevan untuk keluaran scope; bukan status syariah |
| `decision_status` | ESTABLISHED, NOT_ESTABLISHED, UNDETERMINED | Kewajiban ditetapkan, tidak ditetapkan pada scope tersebut berdasarkan syarat gagal yang terbukti, atau belum bisa diputuskan |
| `readiness` | EXECUTABLE, REVIEW_REQUIRED, UNSUPPORTED | Cabang pengetahuan dapat dieksekusi, butuh keputusan pengetahuan, atau belum didukung |
| `execution_status` | SUCCESS, FAILED, NOT_RUN | Mesin berhasil, gagal, atau artefak belum dieksekusi |
| `completeness` | COMPLETE, PARTIAL | Cakupan data/hasil dalam asesmen atau total |
| `coverage_status` | NONE, CONFIRMED_SAME_OBLIGATION, UNVERIFIED, NOT_APPLICABLE | Cakupan kewajiban saham oleh emiten; terpisah dari keberadaan kewajiban |
| Status T1 | UNIQUE, AMBIGUOUS, UNCLASSIFIED | Kategori terpilih unik, beberapa kandidat, atau belum ditemukan |
| Status syarat | SATISFIED, NOT_SATISFIED, UNKNOWN, NOT_APPLICABLE, CONFLICT | Hasil masing-masing kriteria |

### Tabel keputusan wajib

| Keadaan | Status yang benar | Perilaku angka/pertanyaan |
|---|---|---|
| Nilai negatif pada aset atau dua snapshot ID sama bernilai berbeda | INVALID + UNDETERMINED | Tidak menghitung scope itu; minta koreksi, jangan ambil salah satu |
| Fakta kritis tidak diketahui dan dapat mengubah keputusan | INCOMPLETE + UNDETERMINED | Tidak menampilkan nominal final; tanyakan fakta yang benar-benar mengubah keputusan |
| Basis grup lengkap terbukti di bawah nisab, haul tidak diketahui | VALID + NOT_ESTABLISHED untuk scope negatif itu | Tidak mewajibkan pengisian haul yang tidak relevan untuk bukti negatif; nol opsional dengan alasan eksplisit |
| Satu komponen di bawah nisab, daftar grup belum lengkap | INCOMPLETE + UNDETERMINED | Tidak menyatakan seluruh grup tidak wajib; minta komponen yang mungkin menaikkan basis |
| Nisab tercapai tetapi histori yang diperlukan belum cukup | INCOMPLETE + UNDETERMINED | Tampilkan syarat nisab yang sudah terbukti; minta histori/interval yang cukup |
| Fakta cukup dan semua syarat relevan terpenuhi | VALID + ESTABLISHED + EXECUTABLE | Formula final boleh dihitung bila basis exact dan parameter sah |
| Data lengkap tetapi metode/sumber belum terselesaikan dan dapat mengubah T2 | REVIEW_REQUIRED + UNDETERMINED | Jelaskan isu pengetahuan; meminta ulang data yang sama tidak menyelesaikannya |
| T2 sudah terbukti secara independen; hanya konversi/nominal T3 yang tertahan | ESTABLISHED + REVIEW_REQUIRED | Pertahankan kesimpulan kewajiban; tidak ada perhitungan final pada keluaran T3 yang tertahan; jelaskan nominal/satuan mana yang belum tersedia |
| Cabang T2 tidak tersedia dalam pengetahuan aktif | UNSUPPORTED + UNDETERMINED | Klasifikasi umum/rujukan boleh muncul; jangan membuat formula cadangan |
| Mesin gagal atau timeout | execution FAILED | Jangan mengubah kegagalan teknis menjadi “tidak wajib” |

**Dampak isu mengikuti `blocks_tasks`.** Isu yang menghalangi T2 membuat `decision_status=UNDETERMINED`, kecuali jalur negatif lain sudah terbukti tanpa bergantung pada isu tersebut. Isu yang hanya menghalangi T3 tidak membatalkan kesimpulan T2 yang telah dibuktikan secara independen. Karena itu `decision_status=ESTABLISHED` dapat berdampingan dengan `readiness=REVIEW_REQUIRED` ketika nominal yang diminta belum tersedia. Contoh fitrah: jiwa, cutoff, tanggung jawab dan surplus fisik sudah terbukti; tarif konversi uang belum sah. UI menyatakan “Syarat kewajiban terpenuhi; nominal uang belum dapat ditetapkan.” Tidak ada perhitungan final uang, sedangkan keluaran massa yang memenuhi gate sendiri dapat tetap ditampilkan. Jika nilai tarif justru diperlukan untuk membuktikan surplus sehingga T2 belum terbukti, isu tersebut menghalangi T2 dan T3; sistem tidak boleh menganggap syarat telah terpenuhi.

Validitas serta jumlah blocker yang dikirim ke aturan keputusan T2 harus dihitung dari kebutuhan T2 pada jalur itu. Blocker T3/T4 tidak disamarkan sebagai kegagalan syarat agama T2. Semua blocker tetap terlihat pada daftar issues, dan gate perhitungan memeriksa blocker T3 secara terpisah.

Kriteria `NOT_APPLICABLE` harus didukung `CategoryPolicy`, bukan akibat field tidak diisi. Baseline awal tidak wajib mengoptimalkan semua pembuktian dengan lower bound; jika optimasi itu ditambahkan, buktinya diuji dan nominal exact tetap ditahan saat belum lengkap.

**Angka final** hanya boleh keluar ketika input yang dibutuhkan untuk perhitungan valid, cabang executable, T2 established, dan tidak ada blocker. `NOT_ESTABLISHED` dapat memakai `NO_AMOUNT_DUE` bernilai nol hanya setelah syarat gagal dibuktikan; jika tidak diperlukan, cukup tampilkan status tanpa nominal. `UNDETERMINED` tidak boleh memiliki nominal final. `CONDITIONAL_ESTIMATE` ditampilkan sebagai simulasi bersyarat, menyebut asumsi, dan tidak masuk total kewajiban pasti.

### Bentuk JSON untuk hasil yang belum diketahui

Kontrak output **tidak mempunyai field `due_amount` atau `amount_due`**. Istilah itu dalam pseudocode hanya berarti apakah nominal final dapat disediakan. Representasi kanonis untuk asesmen `UNDETERMINED` adalah `calculations: []`. Bila simulasi bersyarat secara eksplisit diizinkan, daftar tersebut hanya boleh berisi `kind: CONDITIONAL_ESTIMATE`, dengan asumsi dan sumbernya; estimasi tidak masuk `COMPLETE_COMPATIBLE_TOTAL`.

Field `criterion.basis`, `criterion.threshold`, atau `calculation.basis` yang nullable dapat berisi `null`. Sebuah objek measure yang sudah disediakan wajib mempunyai `value` string desimal sah; `measure.value: null` ditolak. Hasil final berada pada `calculation.raw_result.value` dan `display_result.value`, disertai unit. Nilai `"0"` hanya sah untuk konvensi `NO_AMOUNT_DUE` setelah keputusan negatif yang terbukti, bukan pengganti data yang belum diketahui.

## 6. Desain hasil dan penjelasan

Satu kartu hasil mewakili satu asesmen: pemilik, kategori, periode, profil, daftar objek/grup, status, nominal dan unit bila tersedia. Tampilkan bahasa langsung, misalnya “Belum dapat diputuskan: riwayat kelompok uang belum cukup untuk menilai haul.” Hindari persentase keyakinan yang tidak memiliki dasar statistik.

Urutan penjelasan:

1. **Kesimpulan dan cakupan.** Apa yang diputuskan, untuk siapa, periode apa, dan menurut profil mana.
2. **Fakta yang dipakai.** Nilai/kuantitas, tujuan, hak dan fakta pembeda; tautkan ke input asal.
3. **Syarat yang diperiksa.** Syarat terpenuhi, gagal, tidak diketahui, atau tidak berlaku. Tampilkan mengapa.
4. **Perhitungan.** Basis, formula, parameter, nilai mentah dan pembulatan, disertai unit.
5. **Sumber per langkah.** Judul, penerbit, locator pasal/bagian/nomor hadis, versi/berlaku, URL, status verifikasi dan peran sumber.
6. **Keterbatasan dan tindak lanjut.** Fakta berikut yang perlu diisi, pilihan standar alternatif yang memang relevan, atau alasan rujukan.

`reasoning_steps` tidak berisi daftar semua rule yang mungkin berkaitan. Untuk hasil nyata, setiap klaim rule dieksekusi memerlukan peristiwa engine atau log operasi terinstrumentasi. Inferensi OWL dapat berupa entailment yang diverifikasi beserta aksioma pendukung; jangan menamainya “SWRL fired”. Kontrak membedakan `RULE_FIRING` yang membutuhkan peristiwa engine dan `SWRL_SUPPORT_WITNESS` yang menyimpan rule, binding, antecedent, head serta pemeriksaan pendukung. Witness tidak menyatakan urutan pemicuan aktual. Artefak harapan memakai `EXPECTED_NOT_RUN` dan tidak dapat disamakan dengan log nyata.

PROV-O menyediakan konsep untuk menghubungkan entitas fakta, aktivitas proses, dan hasil. Penamaan jejak dengan PROV tidak membuktikan bahwa aturan tertentu benar-benar dipicu; bukti eksekusi tetap harus dicatat oleh adapter mesin. [TECH-PROV]

Sumber ayat/hadis untuk dasar umum dan regulasi untuk angka operasional mempunyai peran berbeda. Jangan mencantumkan ayat umum seolah-olah teksnya langsung menetapkan seluruh konversi modern. Sumber yang belum tersedia lengkap diberi status yang jujur. Hasil versi lama menyimpan sumber/parameter versi lama.

## 7. Multi-aset, overlap dan skenario

Identitas ekonomi dibedakan dari baris input. Duplikat identik pada ID dan snapshot yang sama dapat dinormalisasi menjadi satu dengan catatan audit. Dua nilai berbeda pada identitas yang sama adalah konflik, bukan alasan mengambil nilai pertama. Transfer rekening milik subjek yang sama tidak menjadi penerimaan baru. Hubungan penerimaan gaji dan stok tabungan dicatat tanpa otomatis membebaskan salah satunya atau melakukan offset.

Penggabungan mengikuti aturan kategori, pemilik, periode, basis dan unit yang disetujui. Grup tidak dibentuk hanya karena semua nilai dapat ditulis dalam rupiah. Pembagian hak diterapkan sekali: jika user sudah memberikan jumlah miliknya melalui `quantity_scope=OWNED_SHARE`, sistem tidak mengalikannya lagi dengan fraksi hak.

Bila satu kejadian panen dipecah menjadi beberapa baris, `harvest_group_event_id` mempertahankan identitas event tersebut. `season_id` memberi fakta musim; musim yang sama tidak otomatis membolehkan agregasi. Deklarasi kelengkapan memuat anggota yang dicakup ketika scope multi-item atau ambigu.

Untuk saham, cakupan zakat oleh perusahaan membutuhkan kesesuaian saham/pemegang/periode/jenis kewajiban dan bukti yang memadai. `CONFIRMED_SAME_OBLIGATION` membatasi penghitungan ulang pada scope yang sama. Status itu tidak berarti seluruh aset pemegang bebas zakat, dan bukan fitur memeriksa kesesuaian pembayaran pengguna.

### Tiga jenis skenario

- `FACT_CHANGE`: jumlah, tujuan, komponen biaya, atau fakta lain berubah dalam kasus salinan.
- `PARAMETER_SENSITIVITY`: harga atau parameter hipotetis berubah dengan label simulasi. Dataset resmi tidak ditimpa. Histori yang ditahan tetap harus disebutkan sebagai asumsi.
- `POLICY_COMPARISON`: profil alternatif yang sudah dicatat dibandingkan. Hasil utama tetap menggunakan profil default; alternatif tidak digabung.

Setiap skenario mempunyai context, snapshot, dan graph inferensi baru. Perubahan tujuan emas menjadi persediaan niaga memicu klasifikasi dan pemeriksaan kelengkapan ulang. Nilai delta hanya dihitung bila satuan, scope kewajiban dan tujuan perbandingan kompatibel. Jika tidak, tampilkan perubahan kategori/status dan `delta=null`.

**Total portfolio** hanya boleh disebut lengkap bila semua scope relevan selesai, unit kompatibel, tidak ada overlap yang belum terselesaikan, dan kewajiban yang sudah tercakup emiten tidak dihitung lagi. Hasil lain bernama subtotal yang diketahui, dengan daftar asesmen yang tidak termasuk. Baseline dan alternatif tidak pernah dijumlahkan.

## 8. Histori, waktu, parameter dan pembulatan

Satu tanggal pembelian atau buka rekening tidak membuktikan semua syarat haul. Data minimal yang dibutuhkan bergantung pada profil. Untuk profil kontinuitas tabungan, dua bentuk bukti dapat dipakai:

- Histori kejadian lengkap dengan identitas grup dan ambang historis yang relevan.
- Interval lengkap dengan nilai saldo minimum serta maksimum ambang resmi dalam interval yang persis sama. Bila `minBalance >= maxThreshold`, kontinuitas nisab pada interval terbukti cukup. Bila pertidaksamaan gagal, itu **belum membuktikan** saldo benar-benar berada di bawah ambang pada saat yang sama; sistem meminta histori lebih rinci. Interval yang berlubang tetap tidak lengkap.

Perhitungan periode Hijriah memakai dataset/algoritma kalender yang diversikan dan diuji. Mengganti satu tahun Hijriah secara universal dengan 354 atau 365 hari tidak disetujui. Birth/death di sekitar cutoff membutuhkan presisi yang sesuai dan acuan batas lokal; tidak memaksa user memasukkan tanggal lahir lengkap bila tidak diperlukan.

Parameter dipilih dengan kunci kategori, profil, valid-from/to, wilayah/institusi, unit dan sifat acuan. Dua kecocokan sama kuat dengan nilai berbeda menjadi konflik. Fallback wilayah hanya boleh berlaku bila registri menyatakan cakupan induk memang berlaku, bukan sekadar mengambil nilai nasional yang tersedia.

Pisahkan tanggal sumber diterbitkan, mulai berlaku, periode yang diatur, waktu asesmen, waktu harga, dan tanggal akses. Temuan audit utama: sumber SK BAZNAS15/2026 mulai berlaku 21 Februari2026; judul tahun2026 tidak mengizinkan sistem mengganti tanggal itu menjadi1Januari. Periode tahunan yang melintasi tanggal perubahan memerlukan kebijakan cakupan periode yang terdokumentasi; sistem tidak mengarang prorata atau penerapan surut.

Angka mentah disimpan dengan Decimal. Pengujian nisab memakai angka sebelum pembulatan. Kebijakan tampilan IDR harus bernama dan terdokumentasi; jika belum ada pedoman pembulatan zakat yang dipilih, tampilkan hasil exact desimal dan penjelasan konversi tampilan tanpa mengubah kewajiban. Kuantitas hewan memakai jumlah integer yang ditentukan tabel, bukan pembulatan persen.

### Keputusan spesifik tarif uang fitrah pada baseline

Parameter `P30` bernilai Rp50.000 **berstatus `CONDITIONAL_REVIEW`** karena tanggal efektif sumber asli dan kecocokan lokal belum lengkap. Parameter itu tidak menjadi tarif final default untuk semua pengguna. Jika kewajiban telah terbukti tanpa memakai tarif uang, T2 tetap ESTABLISHED meskipun keluaran uang T3 berstatus REVIEW_REQUIRED; jika tarif diperlukan untuk membuktikan surplus, T2 masih UNDETERMINED. Hasil massa memakai P28/P29 tetap dapat dijalankan jika syaratnya sendiri cukup. Proyeksi uang boleh tampil sebagai `CONDITIONAL_ESTIMATE` dengan asumsi tarif/scope yang jelas, tanpa nominal wajib uang final dan tanpa dimasukkan ke total lengkap. Kegagalan konversi uang tidak boleh menghapus hasil massa yang telah terdukung. Kasus lamaTC03/TC59 telah diberi koreksi finalitas pada registry migrasi.

Snapshot parameter dalam output menyimpan nilai desimal, datetime, seri atau rujukan sesuai jenisnya. Pertahankan unit registri, komoditas dan per-unit, status aktivasi serta presisi tanggal asal. Tanggal mulai berlaku yang hanya diketahui pada tingkat hari tidak boleh diberi jam00.00 fiktif; gunakan `valid_from_date` dan `date_precision`, sementara `valid_from` tetapnull jika instant tidak diketahui. Metadata parameter tertahan boleh ditampilkan untuk menjelaskan sebab, tetapi itu tidak mengaktifkan perhitungannya.

## 9. Arsitektur produk dan pembagian tanggung jawab

Keputusan stack proyek: **React/TypeScript** untuk form/hasil; **Python FastAPI** untuk API, kontrak, Decimal, orkestrasi dan validasi; **worker Java** untuk OWLAPI/HermiT dan adapter aturan yang telah diuji kompatibilitasnya; SHACL untuk pemeriksaan graph tertutup yang dipilih. SQLite mendukung prototype lokal; migrasi PostgreSQL dibuktikan terpisah sebelum klaim kesiapan produksi. Versi dependensi dipin setelah uji kompatibilitas nyata, bukan berdasarkan tebakan.

FastAPI mendukung validasi request body dari model dan dokumentasi schema. Implementasi wajib memeriksa kesetaraan model Pydantic dengan JSON Schema yang disertakan agar schema publik dan perilaku server tidak berbeda diam-diam. [TECH-FASTAPI]

Alur satu run:

1. Validasi struktur request, authorization, identitas, referensi dan tipe desimal.
2. Bekukan case revision, profil, ontology, rule set, parameter, dan manifest sumber.
3. Normalisasi/deduplikasi dan buat context, snapshot serta resource asesmen bernama.
4. Jalankan klasifikasi OWL yang didukung; buat kandidat kategori per context.
5. Pilih CategoryPolicy dan kelengkapan lokal; bila perlu ajukan pertanyaan lanjutan.
6. Bentuk grup/basis dan fakta temporal menggunakan operasi deterministik yang tercatat.
7. Jalankan reasoning OWL/SWRL melalui kontrak adapter; periksa status konsistensi pada scope yang dipilih.
8. Hitung formula/tabel yang telah diizinkan; rekam angka mentah dan langkah pendukung.
9. Validasi invariant keluaran dan provenance; buat hasil, subtotal yang aman, dan penjelasan dari template.
10. Simpan hasil immutable dan kembalikan ke pengguna.

Tidak ada LLM yang bebas mengganti hukum atau angka di tengah proses ini. Jika LLM dipakai untuk bantuan bahasa kemudian, sumber kesimpulannya tetap hasil engine terstruktur yang sudah diverifikasi.

## 10. API dan state machine

Prefix API `/v1`. Body JSON menggunakan schema versi. Endpoint publik tidak menerima kode aturan, query SPARQL bebas, harga resmi baru, atau URL untuk diunduh server.

| Metode dan rute | Tujuan | Respons utama |
|---|---|---|
| POST `/cases` | Membuat draft kasus dari raw facts | 201, case ID, revision, ETag |
| GET `/cases/{id}` | Membaca kasus milik sesi/peran yang berhak | 200 + ETag;404 jika tidak dapat diakses |
| PUT `/cases/{id}` | Mengganti snapshot draft secara utuh | `If-Match` wajib;200 revision baru atau412 jika stale |
| POST `/cases/{id}/validate` | Validasi schema dan kebutuhan cabang tanpa nominal final | 200 issues/questions;422 untuk struktur tidak sah |
| POST `/runs` | Menilai case revision dan paket versi yang tepat | 202 run ID + job status QUEUED |
| GET `/runs/{id}` | Memeriksa job | 200 QUEUED/RUNNING/SUCCEEDED/FAILED/CANCELLED |
| GET `/runs/{id}/result` | Membaca hasil immutable | 200 ENGINE_RESULT;409 jika belum selesai |
| POST `/scenarios` | Membentuk salinan dari baseline dan perubahan yang dibatasi | 201 scenario/case revision baru;409 jika old value tidak cocok |
| POST `/comparisons` | Membandingkan dua hasil yang diizinkan | 200 perbandingan atau alasan tidak sebanding |
| GET `/profiles` | Profil yang boleh dipilih pada mode ini | 200 versi, cakupan, status |
| GET `/parameters` | Parameter publik yang telah diterbitkan | 200 metadata sumber/cakupan; tidak berisi fakta kasus |
| GET `/sources/{id}` | Metadata/passage publik yang direferensikan | 200 locator, versi, status, URL |
| GET `/runs/{id}/explanation` | Penjelasan dari trace hasil tersimpan | 200; tidak menjalankan ulang secara diam-diam |
| GET `/runs/{id}/export` | Ekspor JSON/PDF hasil dan sumber | 200 file; semua keterbatasan tetap tercantum |
| DELETE `/cases/{id}` | Menghapus data kasus sesuai kebijakan retensi lokal | 204 setelah sukses; hasil terkait mengikuti kebijakan yang diumumkan |

Status job asinkron berbeda dari `execution_status` dalam artefak hasil. Job RUNNING belum memiliki kesimpulan. ENGINE_RESULT selalu SUCCESS atau FAILED; fixture harapan memakai NOT_RUN. Kegagalan worker dicatat sebagai FAILED dengan issue teknis, bukan keluaran fikih.

### Idempotensi, concurrency, dan kegagalan

`Idempotency-Key` merupakan kontrak aplikasi proyek. Untuk POST run/scenario, kunci yang sama dalam sesi dan payload kanonis sama mengembalikan resource yang sama. Kunci sama dengan hash payload berbeda menghasilkan409. Simpan kunci setidaknya selama masa hidup job dan jendela retry yang diumumkan; baseline lokal memilih24jam. Ini tidak diklaim sebagai kewajiban RFC9110.

ETag dan `If-Match` melindungi perubahan kasus dari overwrite versi lama. `If-Match` hilang pada operasi edit menghasilkan428; kondisi tidak cocok412. Semantik conditional request mengikuti RFC9110. [TECH-HTTP]

Gunakan422 untuk request bertipe/nilai tak sah,409 untuk konflik state/dataset/duplicate yang dapat diperbaiki,401 untuk operator belum terautentikasi,403 untuk perubahan sumber yang dilarang,404 untuk resource yang tidak dapat diakses tanpa membocorkan keberadaannya,429 untuk batas request, dan503 jika layanan reasoning belum tersedia. Domain yang belum diketahui tetap respons hasil normal dengan status UNDETERMINED; bukan error server.

Error body memuat `error_id`, `code`, `message`, `field_pointers`, `retryable`, `current_revision` bila aman, dan tindakan berikut. Log tidak menuliskan seluruh fakta finansial untuk menjelaskan kesalahan.

### Penyimpanan minimal

Tabel/record logis: Case, CaseRevision, Run, RunAttempt, Scenario, Comparison, PublishedKnowledgeBundle, SourceVersion, ParameterDataset, IdempotencyRecord, AuditEvent. Graph RDF fakta/hasil dapat disimpan sebagai artefak per run dengan checksum dan manifest. Pemilihan DB tidak mengubah IRI atau identitas logis.

Run memuat hash input kanonis, versi ontology, ruleset, profile, dataset parameter, manifest sumber, konfigurasi/versi mesin, waktu, dan status. Perubahan ruleset tidak mengedit hasil lama. “Hitung dengan versi terbaru” selalu membuat run baru dan menampilkan perubahan versi.

## 11. Privasi dan akses yang proporsional

Fakta keuangan dan agama tidak dikumpulkan di luar kebutuhan asesmen. Pseudonim cukup. Jangan meminta NIK, foto KTP, kata sandi, nomor kartu, nomor rekening, atau lokasi presisi. Bukti dapat berupa metadata/rujukan; unggahan dokumen nyata bukan syarat demo.

Baseline publik yang kelak dibangun harus memilih retensi yang eksplisit. Untuk prototype lokal: data demo tersedia sebagai fixture; kasus baru berada pada sesi sampai pengguna memilih simpan/ekspor. Operator tidak dapat melihat semua kasus hanya karena mengetahui ID. Data kasus tidak dimasukkan ke analitik atau log secara default. Ekspor hanya atas tindakan pengguna yang berhak.

Akses sumber umum dan akses fakta privat dipisah. Tautan sumber publik tidak boleh membawa query yang berisi nilai harta/user ID. Stack trace/internal path tidak tampil pada UI. Penghapusan kasus menghapus raw facts dan artefak turunannya sesuai kebijakan yang terlihat; audit yang tersisa tidak menyimpan detail finansial.

## 12. Pengujian dan bukti kelulusan

Paket produk menyertakan:

- `competency_questions.json`:21 competency questions dari inventory sebagai jejak asal.
- `legacy_test_migration.json`: seluruh114 rancangan kasus lama, termasuk catatan jika input masih mengasumsikan “haul sah” atau “semua syarat sah”. Kasus tersebut bukan pengganti pengujian raw facts.
- `acceptance_tests.json`:71 spesifikasi penerimaan terarah, seluruhnya berstatus NOT_RUN untuk engine.
- `semantic_invariants.json`:35 invariant lintaslapisan yang harus dipenuhi.
- Contoh raw input, skenario, hasil harapan dan perbandingan berlabel sintetis/NOT_RUN.
- `contract_validation_report.json`: hanya pemeriksaan schema, bentuk contoh, referensi internal yang diperiksa, dan mutasi struktur yang benar-benar dijalankan.

Angka ini hasil jumlah artefak yang tersedia, bukan ukuran mutu atau target penambahan rule. Kelulusan schema tidak membuktikan ontology konsisten, SWRL berjalan, atau keputusan zakat benar.

### Gate implementasi

| Gate | Bukti wajib | Bukan bukti yang cukup |
|---|---|---|
| Kontrak | Schema meta-valid; contoh/invalid cases diuji; UI/API setara | JSON bisa dibaca saja |
| Ontology | Profil OWL2DL, konsistensi, satisfiability kelas relevan, entailment/non-entailment yang diharapkan | File berhasil dibuka saja |
| Aturan | Adapter benar-benar menjalankan subset yang didukung; konflik dan built-in diuji | Daftar SWRL di dokumen |
| Perhitungan | Boundary, Decimal, unit, source scope, negatif neto dan pembulatan diuji | Rumus contoh menghasilkan satu angka |
| Temporal | Kalender, cutoff, perubahan saldo dan bukti interval diuji | Tanggal pembelian diisi |
| Provenance | Setiap klaim hasil memiliki langkah, input, rule/axiom dan passage yang tepat | Bibliografi global |
| Produk | Pengguna bisa mengisi fakta, mendapat pertanyaan tepat, memahami hasil parsial dan skenario | Screenshot dashboard |
| Akademik | Empat task terbukti pada kasus raw facts, seluruh modul dikenali, cabang tertahan bekerja benar | Banyak class/rules |
| Publik | Semua gate yang relevan serta review substantif ahli dan operasional sesuai cakupan rilis | Label “profesional” pada UI |

Tes numerik wajib memiliki expected value yang ditetapkan dari sumber/fixture sebelum membandingkan implementasi. Jangan menyalin rumus dari implementasi untuk menghasilkan expected secara otomatis lalu mengklaim validasi independen. Uji teknik schema yang dijalankan saat penulisan paket ini memang memeriksa kontrak sendiri; laporan membatasinya secara eksplisit.

## 13. Milestone Codex dengan keluaran terukur

1. **Bangun fondasi kontrak dan ontology.** Repository dengan schema, import inventory, katalog/manifest, ontology inti, konfigurasi build, dan laporan check dasar. Keputusan domain dari paket tidak boleh diganti tanpa catatan perubahan.
2. **Buktikan satu jalur lengkap.** Kasus panen sederhana dari fakta mentah→T1→T2→T3→skenario T4, dengan trace nyata dan hasil JSON sesuai kontrak. Ini vertical slice pembuktian teknis, bukan pembatasan cakupan akhir.
3. **Implementasikan semua cabang yang disetujui.** Tambahkan modul sesuai policy/rule readiness; setiap cabang tertahan tetap mempunyai perilaku pertanyaan/rujukan yang diuji. Jangan diam-diam menghapus modul dari UI.
4. **Lengkapi reasoning multi-aset dan temporal.** Grup, duplikasi, coverage saham, histori/interval, isolasi skenario, dan total parsial.
5. **Bangun alur pengguna dan operator.** Form adaptif, ringkasan fakta, hasil beralasan, sumber, skenario, ekspor, authorization sesuai mode.
6. **Jalankan gate dan perbaiki cacat.** Laporkan tes yang benar-benar dijalankan, gagal, dan belum dijalankan. Perubahan desain yang diperlukan dicatat dengan alasan, dampak source/policy, dan tes regresi.

Tidak ada janji nol revisi setelah paket diserahkan. Codex harus mengajukan perubahan spesifikasi hanya ketika menemukan konflik nyata, source yang berubah, atau bukti uji yang menyangkal asumsi. Koreksi teknis yang tidak mengubah makna domain dapat dikerjakan langsung dan dicatat. Perubahan metode zakat atau default tidak boleh dilakukan diam-diam demi membuat tes lulus.

## 14. Contoh end-to-end yang disertakan

`sample_case.json` berisi subjek sintetis dan satu panen gabah653kg dengan hak yang jelas, irigasi alami, tanpa biaya yang hendak dikurangkan, unit yang sudah sesuai fixture, dan grup lengkap. Dengan parameter fixture653kg dan0,10, hasil yang diharapkan65,3kg. `sample_scenario.json` mengubah jumlah menjadi652kg sehingga hasil alternatif tidak mencapai nisab. Perbandingan expected bernilai−65,3kg jika semua konteks lainnya tetap kompatibel.

Semua contoh hasil menggunakan `artifact_kind=EXPECTED_OUTPUT_FIXTURE`, `execution_status=NOT_RUN`, dan `EXPECTED_NOT_RUN` pada langkah. Angka parameter fixture dipakai untuk memeriksa kontrak dan menjadi target pengujian implementasi. Batas `>=653` dinyatakan sebagai pilihan interpretasi profil dari definisi minimum pada Pasal1(6) bersama Pasal14(1); redaksi Pasal14(3) memakai “melebihi”, sehingga perbedaan redaksi ini harus terlihat dalam dossier dan tidak dianggap kutipan literal ambang inklusif. Waktu panen bersumber dari Pasal15, bukan Pasal14. File ini tidak boleh disajikan kepada user publik sebagai hasil yang telah dijalankan atau bukti ahli.

## 15. Referensi teknis

- **TECH-JSONSCHEMA:** [JSON Schema Validation Draft2020-12](https://json-schema.org/draft/2020-12/json-schema-validation), bagian6 untuk assertion struktur dan bagian7 untuk format. Diakses13Desember2026.
- **TECH-HTTP:** [RFC9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), conditional requests/If-Match dan status412/422. Diakses13Desember2026.
- **TECH-FASTAPI:** [FastAPI — Request Body](https://fastapi.tiangolo.com/tutorial/body/), Results dan Automatic docs. Diakses13Desember2026.
- **TECH-PROV:** [W3C PROV-O](https://www.w3.org/TR/prov-o/), konsep Entity/Activity/Agent dan relasi provenance. Diakses13Desember2026.

Dasar zakat dan keputusan per kategori mengikuti dossier pengetahuan utama paket. Product spec tidak menjadi sumber baru untuk mengesahkan rumus atau memperbarui fatwa/regulasi.
