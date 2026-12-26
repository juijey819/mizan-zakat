# Windows native — 14 Desember 2026 WIB

## Perubahan

- `zakat/engine.py`: thread pembaca stdout dan antrean per proses menggantikan select pada pipe. Timeout tetap 120 detik secara default; kegagalan menutup worker dan permintaan berikutnya memakai proses/antrean baru. JVM memakai UTF-8 secara eksplisit.
- `run.cmd`, `run.ps1`, `test.cmd`, `test.ps1`, `scripts/bootstrap.ps1`: startup PowerShell Windows, venv Python 3.12 tersendiri, pemilihan JDK 8 dan penyiapan Pellet ber-hash.
- `scripts/test_native.py`, `scripts/probes_native.py`, `evaluation/m0.py`: suite dan probe yang sama dengan entry point Linux, memakai separator classpath OS dan temporary directory Python.
- `requirements.txt`, `constraints.txt`: tzdata 2026.6 khusus Windows agar zoneinfo Asia/Jakarta tersedia; tidak mengubah aturan kalender.
- `evaluation/test_transport.py`: proses nyata untuk respons terpotong, Unicode, penggunaan ulang, timeout, EOF, JSON invalid, dan restart tanpa respons lama.
- `evaluation/smoke_http.py`: input sintetis handoff melalui HTTP, hasil dan bukti P10 dari Pellet; `evaluation/browser_e2e.py` kini menyimpan laporan mesin/browser.
- `scripts/bootstrap`, README.md, HANDOFF.md, TASKS.md, evaluation/REPORT.md dan .gitignore: petunjuk platform dan lokasi lingkungan/bukti.

## PASS aktual

- **Suite lengkap `.\test.cmd` selesai dengan exit code 0.** Log aktual `suite.log`; ringkasan `suite-summary.json`. Pemeriksaan M0: inti DL 21.943 aksioma, 0 pelanggaran, Pellet konsisten, 40 aturan, 0 kelas bernama unsatisfiable, entailment CashAsset → MoneyAsset. Sebanyak 47 probe langsung, 61 regresi utama, dua overlap, 12 contoh formulir, API T1–T4, guard kebijakan dan tujuh acceptance tambahan lulus. Build, ekspor dan paritas juga lulus (11 modul, 40 SWRL, 22 kebijakan, 41 parameter dan 33 baris ternak). Kelompok ini saling beririsan; bukan jumlah kasus unik.
- Bukti suite diperbarui pada `../profile.json`, `../retested.log`, `../pellet-suite.json`, `../overlap-report.json`, `../guided.json`, `../acceptance/`, `../extended/`, `../parity.json`, `../coverage.json`. T1 klasifikasi pertanian, T2 ESTABLISHED tanpa nominal, T3 65,3 kg, T4 skenario 653 ke 652 kg dengan emas tetap terpisah tersedia di `../acceptance/T1.json` sampai `T4.json`; indeks input ada di `four-tasks.json`.

- Instalasi JDK Temurin 8u514, Python 3.12.3, dependensi terkunci dan `pip check`.
- Regresi transport dan regresi pemilihan entry point Windows/Git Bash.
- Build TypeScript/esbuild dan smoke frontend HTTP 200 tanpa pageerror Chromium.
- `run.cmd` menjalankan server Windows pada http://127.0.0.1:8000.
- `python -m evaluation.smoke_http`: 653 KG_PADDY menghasilkan 65.3 KG_PADDY; applicableRate P10 terdapat pada observed Pellet dan tidak pada assertions fase itu. Input serta result lengkap: `T3-http.json`; log: `smoke.log`.
- `python -m evaluation.browser_e2e`: desktop 1366 dan viewport ponsel 390, pengisian contoh, perhitungan 65,3 kg, SW_R035, audit Pellet, perubahan 653 ke 652 kg, hasil alternatif 0 kg dan delta -65,3 kg. Bukti: `../browser-replay/report.json`, enam screenshot JPG dan `browser.log`.
- Kedua ontology identik dengan manifest paket masuk: `ontology-integrity.json`. Tidak ada perubahan aturan zakat, ontology utama/uji, atau kode Java worker.

## Kegagalan yang ditemukan dan diperbaiki

- PowerShell 5 memperlakukan stderr `java -version` sebagai error dengan ErrorAction Stop. Pemeriksaan versi kini membaca stderr tanpa menghentikan bootstrap; startup nyata sudah berhasil.
- Smoke awal HTTP 422: database zona waktu IANA tidak tersedia pada Python Windows. Penambahan dependensi tzdata memulihkan validasi tanggal Asia/Jakarta; smoke ulang lulus. Tidak ada pelonggaran validasi atau pengubahan input untuk melewati masalah.

## Perintah reproduksi

```powershell
.\run.cmd
# Terminal kedua:
.\test.cmd
$env:PYTHONUTF8 = '1'
.\.venv-win\Scripts\python.exe -m evaluation.smoke_http
.\.venv-win\Scripts\python.exe -m evaluation.browser_e2e
```

Browser memerlukan `python -m playwright install chromium` sekali setelah dependensi tes dipasang. Jalankan server hanya sekali pada port 8000. Ctrl+C menghentikan server yang dijalankan di terminal. Detail versi berada di `versions.json`. Startup pertama memerlukan internet untuk dependensi; Ubuntu/WSL tidak diperlukan.

## Batas

**FAIL tersisa: tidak ada pada pemeriksaan yang dijalankan.** Peringatan deprecation Starlette/httpx muncul tetapi suite lulus; dependency tidak diganti untuk menghilangkan peringatan. `bash test` di Linux tidak diulang pada sesi Windows; padanan native menjalankan kelompok pemeriksaan yang sama dan tetap memuat SWRL.

AT48, AT45 dan AT55 belum memperoleh tes kriteria lengkap baru dan tetap NOT_RUN di pemetaan acceptance. Keberhasilan skenario browser tidak dipakai untuk menaikkan ketiga ID tersebut. Validasi ahli, Protégé GUI, perangkat ponsel fisik, deployment privat baru, backend publik dan beban produksi tidak diuji. Ini pengujian lokal akademik Windows. Bukti pemulihan awal dalam `../recovery-2026-12-14/` adalah sejarah sebelum dukungan native ini.
