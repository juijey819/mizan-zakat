# Alasan pertanyaan dalam konsultasi

Setiap baris menunjuk isian formulir. Cabang yang dicantumkan menunjukkan lingkup pemakaian. Bukti kebijakan yang benar-benar dipakai tersedia pada hasil masing-masing penilaian.

## Konteks dan hubungan

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Tanggal penilaian (WIB) | UMUM.date | BP-VALIDATION | T2–T3 · tanggal dan profil | Menentukan versi acuan | Tahan periode di luar masa berlaku |
| Pemilik beragama Islam | UMUM.muslim | BP-VALIDATION | T2 · kelayakan pribadi | Pengecualian konteks umum | Ketidakpastian tetap terbuka |
| Status pemilik | UMUM.age | BP-VALIDATION | T2 · kelayakan pribadi | Pengecualian konteks umum | Ketidakpastian tetap terbuka |
| Acuan penilaian | UMUM.profile | BP-VALIDATION | T2–T3 · tanggal dan profil | Menentukan versi acuan | Tahan periode di luar masa berlaku |
| Hubungan dengan entri lain | UMUM.link | BP-SCENARIO | T4 · asal dan identitas ekonomi | Uang yang sama dapat dicatat dua kali | Pertahankan kelompok, tahan total bila bertumpang tindih |
| Entri terkait | UMUM.target | BP-SCENARIO | T4 · asal dan identitas ekonomi | Uang yang sama dapat dicatat dua kali | Pertahankan kelompok, tahan total bila bertumpang tindih |

## Fitrah

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Satuan penunaian fitrah | FIT.unit | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T3 · bentuk penunaian | Satuan yang diinginkan keluarga | Pisahkan kg dan liter, uang perlu ketetapan |
| Jumlah anggota keluarga lain yang ditanggung | FIT.dependents | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2–T3 · tanggungan | Jumlah anggota selain diri | Periksa jiwa yang ditanggung |
| Kecukupan kebutuhan pokok pada malam & hari Idulfitri | FIT.surplus_declared | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · kelebihan kebutuhan | Menilai kemampuan memenuhi kebutuhan dasar | Gunakan deklarasi atau data stok dan kebutuhan |
| Lokasi dan tahun Idulfitri | FIT.location | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · waktu fitrah | Batas lokal bergantung tempat dan tahun | Gunakan jadwal terdaftar atau waktu dengan sumber |
| Waktu terbenam matahari akhir Ramadan setempat (WIB) | FIT.cutoff | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · waktu fitrah | Batas lokal bergantung tempat dan tahun | Gunakan jadwal terdaftar atau waktu dengan sumber |
| Rujukan bukti | FIT.document | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Waktu lahir | FIT.birth | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · jiwa yang hidup saat batas | Kondisi waktu khusus | Periksa terhadap akhir Ramadan |
| Keadaan pada akhir Ramadan | FIT.death | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · jiwa yang hidup saat batas | Kondisi waktu khusus | Periksa terhadap akhir Ramadan |
| Stok beras/makanan pokok tersedia (kg, opsional) | FIT.stock | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · kelebihan kebutuhan | Menilai kemampuan memenuhi kebutuhan dasar | Gunakan deklarasi atau data stok dan kebutuhan |
| Kebutuhan pokok keluarga hari raya (kg, opsional) | FIT.needs | FIT_MUI_65_ALTERNATIVE, FIT_PMA_MAIN | T2 · kelebihan kebutuhan | Menilai kemampuan memenuhi kebutuhan dasar | Gunakan deklarasi atau data stok dan kebutuhan |

## Penghasilan

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Keterangan penghasilan (opsional) | INC.label | Keterangan saja | Identitas catatan | Opsional untuk menelusuri asal dan membedakan catatan | Tidak menentukan hukum dari teks bebas |
| Jenis penerimaan | INC.kind | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Penerimaan bruto (Rp) | INC.amount | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Status penerimaan pada tanggal penilaian | INC.receipt_status | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T2–T3 · periode penerimaan | Pisahkan perkiraan dari uang masuk | Kelompokkan penerimaan riil satu periode |
| Bulan laporan (opsional, diturunkan otomatis dari tanggal) | INC.month | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T2–T3 · periode penerimaan | Pisahkan perkiraan dari uang masuk | Kelompokkan penerimaan riil satu periode |
| Tanggal diterima | INC.received | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T2–T3 · periode penerimaan | Pisahkan perkiraan dari uang masuk | Kelompokkan penerimaan riil satu periode |
| Zakat penghasilan sudah disalurkan atas kejadian ini (Rp) | INC.previously_accounted | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T3 · pembayaran sebelumnya | Cegah pembayaran ganda | Pisahkan kewajiban dan sisa bayar |
| Asal harta atau penerimaan | INC.lawful | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Semua anggota kelompok sudah dicatat | INC.complete | INC_BAZNAS_2025_GROSS, INC_BAZNAS_2026_GROSS | T2 · kelengkapan kelompok | Rekening atau anggota yang belum dicatat memengaruhi nisab | Tahan keputusan yang perlu kelompok lengkap |

## Emas & perak

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Keterangan emas/perak (opsional) | MET.label | Keterangan saja | Identitas catatan | Opsional untuk menelusuri asal dan membedakan catatan | Tidak menentukan hukum dari teks bebas |
| Jenis logam mulia | MET.kind | MET_PMA_PLAIN | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Berat kotor (gram) — atau nilai (Rp) untuk logam lainnya | MET.amount | MET_PMA_PLAIN | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Kadar kemurnian (fraksi 0–1) | MET.purity | MET_PMA_PLAIN | T2–T3 · berat murni | Kadar berbeda pada berat yang sama | Konversi karat atau pakai kadar sertifikat |
| Tujuan | MET.purpose | MET_PMA_PLAIN | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Hak atas harta | MET.owner | MET_PMA_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Pemilik aset | MET.owner_scope | MET_PMA_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Porsi kepemilikan (0–1) | MET.share_fraction | MET_PMA_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Sedang digadaikan syariah (kepemilikan tetap diakui) | MET.pledged | MET_PMA_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | MET.lawful | MET_PMA_PLAIN | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Awal kepemilikan terakhir | MET.held | MET_PMA_PLAIN | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Catatan kepemilikan lengkap tanpa pengalihan sejak tanggal itu | MET.continuous | MET_PMA_PLAIN | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Semua anggota kelompok sudah dicatat | MET.complete | MET_PMA_PLAIN | T2 · kelengkapan kelompok | Rekening atau anggota yang belum dicatat memengaruhi nisab | Tahan keputusan yang perlu kelompok lengkap |
| Harga emas acuan saat penilaian (Rp/gram) | MET.price | MET_PMA_PLAIN | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Rujukan bukti | MET.document | MET_PMA_PLAIN | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |

## Uang & investasi

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Nama rekening / investasi (opsional) | MON.label | Keterangan saja | Identitas catatan | Opsional untuk menelusuri asal dan membedakan catatan | Tidak menentukan hukum dari teks bebas |
| Instrumen | MON.kind | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Nilai bagian yang dimiliki (Rp) | MON.amount | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Porsi dana titipan milik orang lain dalam saldo ini (Rp) | MON.custody_amount | MON_PMA_COMPATIBLE_CAPITAL | T2–T4 · saldo milik sendiri | Titipan termasuk dalam saldo | Kurangi sekali dan tolak nilai melebihi saldo |
| Hak atas harta | MON.owner | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Pemilik aset | MON.owner_scope | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Porsi kepemilikan (0–1) | MON.share_fraction | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | MON.lawful | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Awal kepemilikan terakhir | MON.held | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Catatan kepemilikan lengkap tanpa pengalihan sejak tanggal itu | MON.continuous | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Semua anggota kelompok sudah dicatat | MON.complete | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2 · kelengkapan kelompok | Rekening atau anggota yang belum dicatat memengaruhi nisab | Tahan keputusan yang perlu kelompok lengkap |
| Harga emas acuan saat penilaian (Rp/gram) | MON.price | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Saldo minimum seluruh kelompok selama interval (Rp) | MON.minimum | MON_PMA_COMPATIBLE_CAPITAL | T2 · bukti saldo gabungan | Rekening tunggal tidak membuktikan kelompok | Uji batas bawah saldo terhadap batas atas nisab pada interval yang sama |
| Harga emas maksimum pada interval (Rp/gram) | MON.peak | MON_PMA_COMPATIBLE_CAPITAL | T2 · bukti saldo gabungan | Rekening tunggal tidak membuktikan kelompok | Uji batas bawah saldo terhadap batas atas nisab pada interval yang sama |
| Awal interval bukti saldo | MON.since | MON_PMA_COMPATIBLE_CAPITAL | T2 · bukti saldo gabungan | Rekening tunggal tidak membuktikan kelompok | Uji batas bawah saldo terhadap batas atas nisab pada interval yang sama |
| Riwayat kestabilan saldo 1 tahun Hijriah | MON.balance_reset | MON_PMA_COMPATIBLE_CAPITAL | T2 · kesinambungan saldo | Turun di bawah nisab mengubah awal haul | Tanpa tanggal pulih jangan karang riwayat |
| Tanggal saldo kembali di atas nisab | MON.recovery_date | MON_PMA_COMPATIBLE_CAPITAL | T2 · kesinambungan saldo | Turun di bawah nisab mengubah awal haul | Tanpa tanggal pulih jangan karang riwayat |
| Rujukan bukti | MON.document | MON_PMA_COMPATIBLE_CAPITAL, SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Tujuan surat berharga | MON.intent | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Sektor usaha emiten saham | MON.sector | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Laba bersih / dividen hak pemegang saham (Rp) | MON.net_profit | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T3 · hasil saham produktif | Khusus metode laba yang sesuai sektor | Periksa definisi dan nilai hak pemegang |
| Definisi basis laba/dividen saham | MON.profit_definition | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T3 · hasil saham produktif | Khusus metode laba yang sesuai sektor | Periksa definisi dan nilai hak pemegang |
| Emiten sudah menunaikan zakat atas hak yang sama | MON.issuer | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2–T4 · identitas dan cakupan emiten | Mencegah pengurangan ganda | Butuh bukti hak dan periode yang sama |
| Kode emiten | MON.issuerId | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2–T4 · identitas dan cakupan emiten | Mencegah pengurangan ganda | Butuh bukti hak dan periode yang sama |
| Jumlah lembar | MON.shares | SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE, SHARE_MUI_TRADING_PLAIN | T2–T4 · identitas dan cakupan emiten | Mencegah pengurangan ganda | Butuh bukti hak dan periode yang sama |

## Perniagaan

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Cara pencatatan neraca usaha | TRD.balance_mode | TRD_PMA_NET_CURRENT | T3 · cara penyajian neraca | Total atau per komponen | Gunakan tepat satu representasi |
| Total aktiva lancar usaha (Rp) | TRD.amount | TRD_PMA_NET_CURRENT | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Persediaan barang dagangan / stok (Rp) | TRD.inventory | TRD_PMA_NET_CURRENT | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Kas & bank operasional usaha (Rp) | TRD.operating_cash | TRD_PMA_NET_CURRENT | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Piutang usaha lancar tertagih (Rp) | TRD.receivables | TRD_PMA_NET_CURRENT | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Peralatan, mesin & aset tetap kerja (Rp — dikecualikan otomatis) | TRD.fixed_operational | TRD_PMA_NET_CURRENT | T3 · pengecualian | Alat operasional tidak masuk stok | Tampilkan terpisah |
| Utang usaha jatuh tempo dalam siklus berjalan (Rp) | TRD.debt | TRD_PMA_NET_CURRENT | T3 · kewajiban lancar | Batas jatuh tempo menentukan pengurang | Jangan potong utang yang tidak memenuhi syarat |
| Tanggal jatuh tempo utang | TRD.due | TRD_PMA_NET_CURRENT | T3 · kewajiban lancar | Batas jatuh tempo menentukan pengurang | Jangan potong utang yang tidak memenuhi syarat |
| Akhir tahun buku / siklus operasi | TRD.cycle | TRD_PMA_NET_CURRENT | T3 · kewajiban lancar | Batas jatuh tempo menentukan pengurang | Jangan potong utang yang tidak memenuhi syarat |
| Hak atas harta | TRD.owner | TRD_PMA_NET_CURRENT | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | TRD.lawful | TRD_PMA_NET_CURRENT | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Awal kepemilikan terakhir | TRD.held | TRD_PMA_NET_CURRENT | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Catatan kepemilikan lengkap tanpa pengalihan sejak tanggal itu | TRD.continuous | TRD_PMA_NET_CURRENT | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Harga emas acuan saat penilaian (Rp/gram) | TRD.price | TRD_PMA_NET_CURRENT | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Rujukan bukti | TRD.document | TRD_PMA_NET_CURRENT | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Porsi kepemilikan Muslim (0–1) | TRD.fraction | TRD_PMA_NET_CURRENT | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |

## Pertanian

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Komoditas | AGR.kind | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Tanggal panen | AGR.harvested_on | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2–T4 · identitas panen | Cegah pencampuran panen | Normalisasi ton ke kg dan pertahankan kejadian |
| Satuan hasil panen | AGR.harvest_unit | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2–T4 · identitas panen | Cegah pencampuran panen | Normalisasi ton ke kg dan pertahankan kejadian |
| Porsi hasil panen (kg) | AGR.amount | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Kondisi gabah sesuai dengan acuan ukur | AGR.quality | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2 · kesetaraan gabah | Bandingan harus setara | Tahan konversi yang tidak didukung |
| Pengairan | AGR.irrigation | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T3 · pemilihan kadar | Tadah hujan dan berbiaya berbeda | Gunakan hasil inferensi dan telaah sistem campuran |
| Kode panen bersama | AGR.group | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2–T4 · identitas panen | Cegah pencampuran panen | Normalisasi ton ke kg dan pertahankan kejadian |
| Hak atas harta | AGR.owner | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | AGR.lawful | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Biaya produksi | AGR.costs | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T3 · biaya produksi | Perlu diketahui sebelum menetapkan dasar | Jangan membuat pengurang tanpa acuan |
| Semua anggota kelompok sudah dicatat | AGR.complete | AGR_PMA_PADDY_EXPLICIT_IRRIGATION | T2 · kelengkapan kelompok | Rekening atau anggota yang belum dicatat memengaruhi nisab | Tahan keputusan yang perlu kelompok lengkap |

## Peternakan

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Hewan | LIV.kind | LIV_PMA_SUPPORTED_BAND | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Jumlah (ekor) | LIV.amount | LIV_PMA_SUPPORTED_BAND | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Pemeliharaan | LIV.husbandry | LIV_PMA_SUPPORTED_BAND | T1–T2 · sistem pemeliharaan | Membedakan gembala dan kandang | Periksa cabang tabel yang berlaku |
| Tujuan | LIV.purpose | LIV_PMA_SUPPORTED_BAND | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Hak atas harta | LIV.owner | LIV_PMA_SUPPORTED_BAND | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | LIV.lawful | LIV_PMA_SUPPORTED_BAND | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Awal kepemilikan terakhir | LIV.held | LIV_PMA_SUPPORTED_BAND | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Catatan kepemilikan lengkap tanpa pengalihan sejak tanggal itu | LIV.continuous | LIV_PMA_SUPPORTED_BAND | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Semua anggota kelompok sudah dicatat | LIV.complete | LIV_PMA_SUPPORTED_BAND | T2 · kelengkapan kelompok | Rekening atau anggota yang belum dicatat memengaruhi nisab | Tahan keputusan yang perlu kelompok lengkap |

## Perikanan

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Satu kali panen | FSH.kind | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Nilai bagian yang dimiliki (Rp) | FSH.amount | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Hak atas harta | FSH.owner | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | FSH.lawful | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Biaya produksi | FSH.costs | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T3 · biaya produksi | Perlu diketahui sebelum menetapkan dasar | Jangan membuat pengurang tanpa acuan |
| Harga emas acuan saat penilaian (Rp/gram) | FSH.price | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Rujukan bukti | FSH.document | FSH_PMA_UNAMBIGUOUS_EVENT_BASE | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |

## Pertambangan

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Jenis mineral atau hasil ekstraksi | MIN.mineral | Keterangan saja | Identitas catatan | Opsional untuk menelusuri asal dan membedakan catatan | Tidak menentukan hukum dari teks bebas |
| Nilai bagian yang dimiliki (Rp) | MIN.amount | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Bukti hak | MIN.rights | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T1–T2 · hak penguasaan | Benda hilang, izin dan cagar budaya perlu dibedakan | Tahan bila bukti hak atau asal benda meragukan |
| Hak atas harta | MIN.owner | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | MIN.lawful | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Biaya produksi | MIN.costs | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T3 · biaya produksi | Perlu diketahui sebelum menetapkan dasar | Jangan membuat pengurang tanpa acuan |
| Awal kepemilikan terakhir | MIN.held | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Catatan kepemilikan lengkap tanpa pengalihan sejak tanggal itu | MIN.continuous | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Harga emas acuan saat penilaian (Rp/gram) | MIN.price | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Rujukan bukti | MIN.document | MIN_PMA_UNAMBIGUOUS_OUTPUT_BASE | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |

## Perindustrian

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Aktivitas | IND.kind | IND_GOODS_PMA, IND_SERVICES_PMA | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Cara pencatatan neraca usaha | IND.balance_mode | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · cara penyajian neraca | Total atau per komponen | Gunakan tepat satu representasi |
| Total aktiva lancar usaha (Rp) | IND.amount | IND_GOODS_PMA, IND_SERVICES_PMA | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Persediaan barang dagangan / stok (Rp) | IND.inventory | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Bahan baku yang belum masuk nilai stok (Rp) | IND.raw_materials | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Barang jadi yang belum masuk nilai stok (Rp) | IND.finished_goods | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Kas & bank operasional usaha (Rp) | IND.operating_cash | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Piutang usaha lancar tertagih (Rp) | IND.receivables | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · aktiva lancar | Hanya komponen relevan yang belum dicatat | Jumlahkan persediaan, kas dan piutang tertagih |
| Peralatan, mesin & aset tetap kerja (Rp — dikecualikan otomatis) | IND.fixed_operational | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · pengecualian | Alat operasional tidak masuk stok | Tampilkan terpisah |
| Utang usaha jatuh tempo dalam siklus berjalan (Rp) | IND.debt | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · kewajiban lancar | Batas jatuh tempo menentukan pengurang | Jangan potong utang yang tidak memenuhi syarat |
| Tanggal jatuh tempo utang | IND.due | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · kewajiban lancar | Batas jatuh tempo menentukan pengurang | Jangan potong utang yang tidak memenuhi syarat |
| Akhir tahun buku / siklus operasi | IND.cycle | IND_GOODS_PMA, IND_SERVICES_PMA | T3 · kewajiban lancar | Batas jatuh tempo menentukan pengurang | Jangan potong utang yang tidak memenuhi syarat |
| Hak atas harta | IND.owner | IND_GOODS_PMA, IND_SERVICES_PMA | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Asal harta atau penerimaan | IND.lawful | IND_GOODS_PMA, IND_SERVICES_PMA | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Awal kepemilikan terakhir | IND.held | IND_GOODS_PMA, IND_SERVICES_PMA | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Catatan kepemilikan lengkap tanpa pengalihan sejak tanggal itu | IND.continuous | IND_GOODS_PMA, IND_SERVICES_PMA | T2 · masa kepemilikan | Tanggal awal dan putusnya kepemilikan | Bandingkan ulang tahun Hijriah bila diperlukan |
| Harga emas acuan saat penilaian (Rp/gram) | IND.price | IND_GOODS_PMA, IND_SERVICES_PMA | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Rujukan bukti | IND.document | IND_GOODS_PMA, IND_SERVICES_PMA | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
| Porsi kepemilikan Muslim (0–1) | IND.fraction | IND_GOODS_PMA, IND_SERVICES_PMA | T2 · hak atau pemilik | Membedakan hak penuh, bersama dan titipan | Pisahkan pihak dan telaah hak yang meragukan |
| Harga gabah acuan (Rp/kg) | IND.paddy | IND_GOODS_PMA, IND_SERVICES_PMA | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |

## Rikaz

| Pertanyaan | Fakta | Pengetahuan terkait | Keputusan | Keperluan | Perilaku yang diharapkan |
|---|---|---|---|---|---|
| Keadaan & asal penemuan | RIK.kind | RIK_PMA_LAWFUL_SHARE | T1 · kategori dan metode | Membedakan tujuan ekonomi dan jenis objek | Pilih cabang yang didukung atau telaah |
| Benda apa yang ditemukan dan di mana? | RIK.discovery | Keterangan saja | Identitas catatan | Opsional untuk menelusuri asal dan membedakan catatan | Tidak menentukan hukum dari teks bebas |
| Status lahan tempat ditemukan | RIK.land_ownership | RIK_PMA_LAWFUL_SHARE | T1–T2 · hak penguasaan | Benda hilang, izin dan cagar budaya perlu dibedakan | Tahan bila bukti hak atau asal benda meragukan |
| Apakah benda memiliki ciri pemilik modern? | RIK.identifiable_owner | RIK_PMA_LAWFUL_SHARE | T1–T2 · hak penguasaan | Benda hilang, izin dan cagar budaya perlu dibedakan | Tahan bila bukti hak atau asal benda meragukan |
| Nilai bagian yang dimiliki (Rp) | RIK.amount | RIK_PMA_LAWFUL_SHARE | T2–T3 · kuantitas atau nilai | Menentukan dasar sesuai satuan | Kosong tidak menjadi nol |
| Bukti hak | RIK.rights | RIK_PMA_LAWFUL_SHARE | T1–T2 · hak penguasaan | Benda hilang, izin dan cagar budaya perlu dibedakan | Tahan bila bukti hak atau asal benda meragukan |
| Ada dugaan benda/situs cagar budaya | RIK.heritage | RIK_PMA_LAWFUL_SHARE | T1–T2 · hak penguasaan | Benda hilang, izin dan cagar budaya perlu dibedakan | Tahan bila bukti hak atau asal benda meragukan |
| Asal harta atau penerimaan | RIK.lawful | RIK_PMA_LAWFUL_SHARE | T2 · asal harta | Pengecualian sumber bermasalah | Jangan tetapkan wajib dari asal yang belum jelas |
| Rujukan bukti | RIK.document | RIK_PMA_LAWFUL_SHARE | T2–T3 · nilai dan bukti | Konversi atau rujukan kondisi khusus | Harga tanpa rujukan tetap laporan pribadi |
