# Mizan · Zakat Expert System

Aplikasi akademik Indonesia dengan katalog pengetahuan `v2.1.0`, 12 modul formulir, 55 aturan SWRL, dan 47 parameter. Perubahan rilis aktif tercatat di [HANDOFF.md](HANDOFF.md). Jalankan `.\run.cmd` di Windows atau `bash run` di Linux untuk menilai fakta baru lewat FastAPI dan Pellet 2.2.0. Bundel statis `web/dist/` menyajikan formulir konsultasi, Studi Kasus Utama, matriks kompetensi, unduhan OWL, dan enam rekaman uji. Penilaian baru dari bundel statis membutuhkan koneksi ke server FastAPI yang menjalankan Pellet.

## Mulai di Linux atau WSL 2

Siapkan Python 3.12 beserta venv dan **JDK 8** dengan java dan javac pada PATH. Gunakan bash dari direktori hasil ekstraksi untuk Linux/WSL. Untuk Windows native gunakan `.\run.cmd` sebagaimana bagian Windows di bawah. Komunikasi worker Java menggunakan thread pembaca lintas platform. Node tidak diperlukan untuk memakai build React yang disertakan.

```bash
java -version
javac -version
python3 --version
bash run
```

Buka http://127.0.0.1:8000 dan halaman API http://127.0.0.1:8000/docs. Perintah pertama membuat lingkungan Python, memasang dependensi terkunci, mengunduh distribusi Protégé 5.2.0 Linux dan plugin Pellet 2.2.0, mencocokkan SHA-256 lalu mengompilasi Java. Perlu internet untuk penyiapan awal. JVM memakai batas heap 1.400 MiB. Siapkan sekitar 4 GB RAM dan ruang penyimpanan yang cukup. Proses pertama lebih lambat karena memuat OWL. Hentikan dengan Ctrl+C.

Jika arsip resmi sudah ada, isi ZAKAT_PROTEGE_ARCHIVE dengan path absolut tar.gz dan ZAKAT_PELLET_PLUGIN dengan path absolut JAR. Hash dan URL tersimpan di scripts/prepare.py. Bila terjadi perubahan hash, periksa asal dan revisi berkas sebelum mencoba lagi. Untuk pemulihan cache, ganti nama engine/build lalu jalankan ulang. Jangan menaruh JAR tambahan di sana.

### Demonstrasi cepat

1. Pilih Pertanian lalu Isi contoh sintetis. Jalankan penilaian. Buka Penalaran dan perluas SW_R035. Di Fakta & mesin periksa hasil kueri dan fakta OWL tahap T2_criteria_T3_parameters. Tarif tersebut tidak ada dalam assertion masukan.
2. Pilih Ubah fakta dan ubah pengairan ke irigasi berbiaya. Periksa pergantian parameter di Sumber. Coba juga pengairan yang belum diketahui. Nominal ditahan.
3. Untuk T4, masukkan harta awal melalui Tambah harta. Pilih Perbandingan skenario, Salin dan ubah, lalu ubah satu fakta. Daftar entri pembanding dipertahankan sesuai urutan. Untuk fitrah massa tersedia pilihan eksplisit profil alternatif. Perubahan tanpa hasil yang sebanding tidak menghasilkan delta.
4. Riwayat menampilkan penilaian untuk sesi perangkat. Unduh hasil sebelum menghapus kasus. Referensi memuat sumber, parameter, kebijakan, SWRL, aturan logis dan tabel ternak. Bukti formal lengkap ada pada ekspor JSON.
5. Gunakan JSON terstruktur untuk histori kompleks, beberapa pemilik, atau data rinci. Salin nilai properti input dari evaluation/acceptance/T3.json ke editor. Ganti tugas sesuai nama contoh. Untuk data nyata, mulai dari formulir kosong. Contoh tetap bertanda simulasi ketika disunting.

## API

```bash
python3 -c 'import json;print(json.dumps(json.load(open("evaluation/acceptance/T3.json"))["input"]))' > /tmp/mizan-input.json
curl -fsS -c /tmp/mizan-cookie -H 'Content-Type: application/json' --data-binary @/tmp/mizan-input.json http://127.0.0.1:8000/v1/tasks/T3 > /tmp/mizan-output.json
curl -fsS -b /tmp/mizan-cookie http://127.0.0.1:8000/v1/runs
curl -fsS http://127.0.0.1:8000/v1/knowledge/SW_R035/sources
```

| POST | Cakupan |
|---|---|
| /v1/tasks/T1 | Proyeksi fakta, klasifikasi dan bukti OWL/SWRL |
| /v1/tasks/T2 | T1 serta keputusan dan status kriteria, tanpa nominal |
| /v1/tasks/T3 | T1 dan T2, kalkulasi layak dan bukti parameter |
| /v1/tasks/T4 | Lingkup terpisah, relasi antarharta dan perbandingan jika alternatif dikirim |

Gunakan satu properti guided atau input. guided mengikuti /v1/knowledge, sedangkan input mengikuti /v1/contracts/case. T4 menerima alternative untuk formulir kedua atau scenario untuk perubahan ber-ID dan perbandingan profil. T4 tanpa alternatif tetap menilai hubungan banyak aset. /v1/runs/{run_id}/result, /explanation dan /evidence menggunakan sesi yang sama. Periksa OpenAPI untuk kontrak jalur asinkron /v1/cases, /v1/runs dan /v1/scenarios.

## Reproduksi

Gunakan Node 24 dan npm 11 untuk menguji atau memperbarui React. Jalankan dari akar proyek.

```bash
bash test
```

Urutannya meliputi profil DL, audit RDF dan pengujian 40 aturan, regresi aplikasi, overlap, formulir, API, skenario, kompilasi TypeScript, pembuatan ulang artefak dan paritas. Hasil aktual ditulis ke evaluation. Waktu, run_id dan ID konteks akan berbeda. Jangan memakai python -O karena pengujian menggunakan assert. Untuk membangun ulang antarmuka saja, jalankan setelah penyiapan pertama.

```bash
source .venv/bin/activate
(cd web && npm ci && npm run build)
python -m scripts.export
python -m evaluation.test_web
```

Skrip browser opsional memerlukan aplikasi lokal aktif dan dependensi pengujian dari bash test. Jalankan perintah berikut di terminal kedua.

```bash
source .venv/bin/activate
python -m playwright install chromium
python -m evaluation.browser_e2e
```

## Dokumen

- evaluation/REPORT.md merinci bukti, cakupan, dan celah uji.
- evaluation/coverage.json memetakan pengujian ke ID spesifikasi, jejak kebijakan dan aturan.
- evaluation/supplied/evaluation/protege-test-guide.md memandu pemeriksaan manual. Buka dokumen utama dan dokumen uji dalam sesi terpisah.
- DECISIONS.md menjelaskan otoritas pengetahuan dan orkestrasi.
- DEPLOYMENT.md menjelaskan operator, deployment dan batas keamanan.

Gunakan data sintetis untuk demonstrasi. Hasil akademik memerlukan telaah ahli sebelum digunakan dalam layanan keuangan atau keagamaan.

## Menjalankan langsung di Windows

Windows native didukung melalui PowerShell; Ubuntu/WSL tidak diperlukan. Siapkan Python 3.12 dan JDK 8. Pada laptop pengujian JDK dipasang dengan `winget install --id EclipseAdoptium.Temurin.8.JDK --silent --accept-package-agreements --accept-source-agreements`. Bootstrap mencari JDK 8 Temurin di Program Files atau JAVA_HOME; JDK lain dapat dipilih lewat PATH.

Dari akar proyek:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File run.ps1
```

Buka http://127.0.0.1:8000. Ctrl+C menghentikan server. Startup membuat `.venv-win`, memasang dependensi terkunci, mengunduh pustaka Java dengan verifikasi hash, lalu mengompilasi worker. Arsip bernama Protege Linux hanya menjadi sumber JAR lintas platform; tidak menjalankan aplikasi Linux.

Tes lengkap (Node/npm diperlukan):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File test.ps1
```

Untuk tes browser otomatis (otomatis menyalakan server uji lokal jika `ZAKAT_URL` tidak diatur; memakai Chromium/Chrome/Edge sistem):

```powershell
$env:PYTHONUTF8 = '1'
.\.venv-win\Scripts\python.exe -m evaluation.browser_e2e
```

Gunakan entry point PowerShell di Windows; `bash run`/`bash test` tetap untuk lingkungan POSIX. Kedua platform menggunakan ontology, aturan, worker Java dan dependensi yang sama.

Shortcut Windows: jalankan `.\run.cmd` dan `.\test.cmd` dari PowerShell/CMD. Keduanya memanggil skrip PowerShell di atas tanpa mengubah execution policy permanen.
