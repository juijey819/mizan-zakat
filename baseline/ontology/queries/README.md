# Kontrak query

Enam query menerima binding `requestedContext` sebagai RDF IRI melalui API binding, bukan interpolasi teks dari pengguna. Backend wajib menyediakan default graph yang merupakan snapshot asserted+inferred dari run yang diizinkan. Filter BOUND membuat pemanggilan tanpa context mengembalikan hasil kosong; itu tidak menggantikan otorisasi akses kasus.

Q03 dapat menghasilkan beberapa baris karena beberapa parameter atau komponen ternak. Jangan menjumlah `amount` dari baris query secara naif; identitas CalculationResult adalah kunci deduplikasi. Q04 memisahkan baris SCENARIO dan FLOW_LINK. Hubungan arus-saldo bukan pembebasan kewajiban. Q06 adalah audit data tertutup; FILTER NOT EXISTS tidak menjadi aturan hukum negatif.

Pemetaan query lama:

| Lama | Baru | Perubahan |
|---|---|---|
| Q01 kategori | Q01 | ClassificationResult berkonteks. |
| Q02 syarat | Q02 | Kriteria milik CategoryPolicy terpilih. |
| Q03 evaluasi | Q02 | Scope dan status syarat eksplisit. |
| Q04 hasil asesmen | Q02 | Decision dan readiness dipisah; input/execution ada pada API context/run. |
| Q05 sumber | Q05 | Actual step atau support witness; sumber policy terpilih ikut ditelusuri. |
| Q06 rule tanpa passage | Q06 | Audit hanya aturan aktif pada policy/context yang dipilih. |
| Q07 versi parameter | Q03 | Parameter pada assessment, bukan registry global. |
| Q08 income ke saldo | Q04 FLOW_LINK | Relasi tidak menyiratkan exemption. |
| Q09 nominal | Q03 | Nominal scalar dan paket ternak terpisah. |
| Q10 skenario | Q04 SCENARIO | Context baseline/alternatif tetap berbeda. |

Status: parser dan fixture query dicatat di ontology_validation_report.json. Tidak ada klaim query telah diuji pada seluruh data domain atau sistem informasi publik.
