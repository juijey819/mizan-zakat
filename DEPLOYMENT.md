# Menjalankan layanan

## Lokal dan operator

Untuk mengaktifkan halaman Ruang operator, tetapkan token acak di lingkungan server sebelum memulai aplikasi. Simpan nilainya di pengelola rahasia dan masukkan pada formulir operator. Tanpa token, API operator menolak akses. Contoh sesi shell berikut membaca token tanpa menyimpannya ke riwayat perintah.

```bash
read -rsp 'Token acak operator ' ZAKAT_ADMIN_TOKEN
export ZAKAT_ADMIN_TOKEN
bash run
```

Token memberi akses ke antrean kasus bermasalah, keputusan telaah, audit dan usulan. Operator dapat meminta fakta baru, menandai selesai ditinjau atau merujuk ke ahli. Proposal wajib mencantumkan sumber serta locator. Publikasi kebijakan tetap melalui perubahan versi OWL yang ditelaah dan diuji ulang. Token operator tidak diberikan kepada publik.

## Kontainer

Dockerfile disediakan untuk lingkungan yang dapat menjalankan Python dan Java 8. Resep ini belum diuji pada Docker daemon. Jalankan dari akar proyek setelah memeriksa berkas dan sumber unduhan.

```bash
docker build -t mizan:1.3.2 .
docker volume create mizan-data
docker run --rm --name mizan --memory=3g -p 127.0.0.1:8000:8000 -v mizan-data:/data -e ZAKAT_ADMIN_TOKEN mizan:1.3.2
```

Uji /v1/health lalu jalankan permintaan T3 dari README. Health melaporkan identitas mesin dan keberadaan berkas kompilasi. Uji T3 diperlukan untuk memeriksa inferensi. Batasi akses ke jaringan privat. Gunakan TLS dan otentikasi organisasi di reverse proxy, batasi ukuran permintaan dan laju akses. Atur timeout melebihi durasi penilaian beberapa fase. Worker memakai satu JVM per proses dan menjalankan kueri secara serial. Gunakan satu proses Uvicorn untuk SQLite. Hosting horizontal, penyimpanan terenkripsi dan pemulihan beban tinggi belum diuji.

## Situs terpisah

Situs React privat menyertakan salinan katalog OWL dan enam hasil tersimpan. Situs tidak menjalankan JVM. Gunakan tombol Koneksi FastAPI dengan URL origin server tepercaya. Pemeriksaan koneksi membandingkan hash OWL dan identitas mesin. Jika akses localhost dari situs HTTPS dibatasi browser, buka langsung http://127.0.0.1:8000. Seluruh alur lokal menggunakan satu origin dan dapat bekerja setelah pemasangan awal tanpa layanan situs.

ZAKAT_ORIGINS berisi daftar origin tepercaya dipisahkan koma tanpa spasi. Nilai awal adalah origin situs privat. Gunakan URL HTTPS, tanpa path dan tanpa garis miring penutup. Situs mengirim X-Zakat-Session acak. Versi lokal menggunakan cookie HTTP-only. Riwayat ini berbasis sesi perangkat, tanpa akun atau pemulihan sesi. ZAKAT_DB menentukan lokasi SQLite. Nilai lokal awal adalah data/zakat.sqlite3. HOST dan PORT mengatur binding server lokal.

Untuk menyajikan ulang versi statis, salin web/dist ke direktori publik terpisah, tambahkan meta name="remote" content="yes" di head salinan index.html dan tempatkan ZIP distribusi pada /mizan.zip. Jangan mengunggah database, token, hasil kasus nyata atau konfigurasi mesin. Daftar contoh dalam scripts/export.py dibatasi pada kasus uji sintetis.

## Vercel Proxy + Server Kampus (Quick Tunnel + Global Config)

Untuk menjaga frontend di Vercel (`outputDirectory: "web/dist"`) dan menjalankan FastAPI + Java 8 + Pellet secara persisten di server Linux/VS Code Server kampus tanpa domain berbayar:

1. **Server kampus:** Jalankan `bash scripts/deploy_campus.sh` dari direktori repositori (bukan dari `/tmp`). Skrip memastikan JDK 8, `.venv`, `cloudflared`, dan `systemd` (`mizan-backend.service` + `mizan-tunnel.service` dengan `Restart=always`, `ZAKAT_PREWARM=1`, `ZAKAT_PELLET_WORKERS=1`) aktif serta menghasilkan `MIZAN_PROXY_SECRET`.
2. **Auto-sync Global Config:** Isi `VERCEL_TOKEN`, `VERCEL_EDGE_CONFIG_ID` (key `mizan_backend_url`, default `GLOBAL_CONFIG_BACKEND_KEY`), dan `VERCEL_TEAM_ID` pada `/etc/mizan/campus.env` (atau kirim sebagai env saat memanggil `scripts/deploy_campus.sh`). Setiap `cloudflared` restart dan URL `*.trycloudflare.com` berubah, `scripts/tunnel_watch.sh` otomatis memperbarui item `mizan_backend_url` melalui Vercel REST API.
3. **Vercel:** `vercel.json` mengarahkan `/v1/:path*` ke fungsi `api/v1.mjs` yang membaca `mizan_backend_url` dari Global Config (fallback `BACKEND_URL`), menyisipkan header `X-Mizan-Proxy-Secret`, dan meneruskan respons beserta `Set-Cookie` pada origin yang sama. `.vercelignore` mencegah unggahan `data/`, `.venv*`, `engine/`, dan `ontology/`.

## Batas rilis

- Simpan SQLite pada volume privat dengan izin minimum dan cadangan terenkripsi. Ekspor JSON berisi fakta mentah. Hindari identitas pribadi. Hapus berkas ekspor secara terpisah dari riwayat aplikasi.
- Java 8, Protégé 5.2.0 dan plugin lama dipakai untuk kompatibilitas target. Muat hanya OWL yang disetujui. Pipeline memeriksa hash dokumen utama sebelum startup.
- Sebelum akses publik, lakukan audit keamanan, pengujian beban, pengelolaan identitas, rotasi kredensial, kebijakan retensi dan telaah sumber oleh ahli. Periksa hak distribusi semua komponen, termasuk Pellet dan dokumen sumber. Distribusi ini mengunduh dependensi Java saat instalasi. Lisensi antarmuka tersedia di web/licenses.
