# Pemulihan lokal — 14 Desember 2026 WIB

## PASS

- Git Bash: `sha256sum -c SHA256SUMS` sebelum perubahan, seluruh 315 entri OK. Bukti: `checksum-original.log`. Percobaan awal memakai Bash WindowsApps gagal sebelum checksum dijalankan karena WSL tidak memiliki `/bin/bash`.
- Git Bash: `bash -n scripts/bootstrap run test`, exit 0. Bukti: `bash-syntax.log`.
- Windows Python: `python -m evaluation.test_bootstrap_windows`, 1 tes dengan dua subkasus lulus, exit 0. Bukti: `bootstrap-regression.json`, termasuk stdout, stderr dan exit code kedua entry point. Ini regresi diagnostik platform saja.

## FAIL / hambatan lingkungan

- Git Bash sebelum perbaikan: `bash run` dan `bash test` masing-masing exit 1 dengan `scripts/bootstrap: line 6: .venv/bin/activate: No such file or directory`.
- Git Bash sesudah perbaikan: kedua entry point exit 1 dengan instruksi Python POSIX/Linux/WSL. Log: `run-after.log`, `test-after.log`; exit code direkam ulang dalam `bootstrap-regression.json`.
- Python Windows membuat `.venv/Scripts`, bukan `.venv/bin`. Mengganti lokasi aktivasi saja tidak menyelesaikan dukungan Windows: worker menggunakan `select.select` pada pipe subprocess, yang membutuhkan POSIX.
- `java -version` dan `javac -version`: 17.0.12; `python --version`: 3.11.9. `wsl --list --verbose` hanya menampilkan docker-desktop. `docker version` tidak dapat menghubungi pipe dockerDesktopLinuxEngine. Tidak ada runtime Pellet yang berhasil dijalankan.

## NOT_RUN

- `bash run` tidak mencapai server; smoke HTTP T3 belum dijalankan. Fixture masuk yang direncanakan adalah properti `input` pada `evaluation/acceptance/T3.json`: padi 653 kg, pengairan NATURAL_ONLY, kepemilikan penuh, data sintetis. Ekspektasi 65,3 KG_PADDY dan applicableRate P10 dari Pellet belum dibuktikan ulang.
- `bash test` tidak mencapai pemeriksaan profil, entailment, SWRL, aplikasi, frontend atau paritas.
- AT48: seluruh empat kriteria spesifikasi telah dibaca; bukti historis T3 memiliki 19 step dan hasil 65,3 kg, tetapi ini bukan pengujian fakta mentah baru. Dukungan setiap kesimpulan, referensi fakta/step, versi/locator dan kecocokan body/head same-run masih harus diuji. Tidak ada klaim RULE_FIRING baru.
- AT45: KG_FOOD versus IDR tanpa konversi harus incomparable, delta null dan reason INCOMPARABLE_UNITS. Belum dijalankan.
- AT55: panen valid harus tetap hadir bersama sekuritas unresolved, tanpa total portofolio final, dengan subtotal diketahui berlabel. Belum dijalankan.

`evaluation/coverage.json` dan bukti acceptance historis tidak diubah. Tidak ada konflik oracle/domain yang sudah dibuktikan pada sesi ini; tidak ada perubahan makna pengetahuan.

## Perubahan dan langkah berikutnya

Perubahan implementasi hanya `scripts/bootstrap`: menolak Python non-POSIX sebelum membuat venv. Regresi baru `evaluation/test_bootstrap_windows.py`. Dokumen HANDOFF.md, TASKS.md dan evaluation/REPORT.md memisahkan sesi terhambat ini dari bukti historis.

Sediakan distro Linux/WSL umum dengan Bash, Python 3.12 dan JDK 8 (java serta javac di PATH). Tempatkan checkout di filesystem Linux dengan venv baru. Jalankan `bash run`, smoke dari HANDOFF.md, lalu `bash test`; setelah baseline berhasil, lanjutkan AT48 sebelum AT45/AT55. Bootstrap juga memerlukan akses unduhan dependensi ber-hash. Penyiapan distro OS tidak dilakukan pada sesi ini.

Contoh T1–T4 tetap berada di `evaluation/acceptance/T1.json` sampai `T4.json` sebagai bukti historis. Pengujian akademik runtime belum diulang; publikasi frontend privat dan kesiapan backend publik tidak diuji atau diubah. Deployment di luar lingkup.
