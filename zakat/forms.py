"""Registry of observable fields, independent of rule conclusions. WIB guided flow."""

from datetime import date, datetime, timedelta
from decimal import Decimal
import re
from .registry import METHODS, PROFILE, DATASET, CALENDAR, FIT_ALT_PROFILE, HIST_2025_PROFILE, LIV_BAZNAS_PROFILE
from .kb import REGION_BY_CODE, REGIONS
from .contracts import ContractError, validate_case, ENTITY_IDS
from collections import defaultdict


_IDR_AND_INT_THOUSAND_KEYS = {
    "debt",
    "personal_debt",
    "tax_payable",
    "long_term_current_portion",
    "customer_advances",
    "minimum",
    "peak",
    "price",
    "paddy",
    "custody_amount",
    "previously_accounted",
    "net_profit",
    "inventory",
    "raw_materials",
    "finished_goods",
    "operating_cash",
    "receivables",
    "disputed_receivables",
    "doubtful_receivables",
    "short_term_investments",
    "non_halal_income",
    "excluded_assets",
    "fixed_operational",
    "dependents",
    "shares",
}
_FRACTION_KEYS = {"fraction", "share_fraction", "purity"}


def _normalize_number(raw: str, key: str, mod: str, kind: str = "") -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    if s.lower().startswith("rp"):
        s = s[2:].strip()
    is_idr_metal = key == "amount" and mod == "MET" and kind == "OTHER_PRECIOUS_METAL"
    is_idr_currency = (
        key in (_IDR_AND_INT_THOUSAND_KEYS - {"shares", "dependents"})
        or (key == "amount" and mod in {"INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "CORP"})
        or is_idr_metal
    )
    shorthand = (
        re.fullmatch(
            r"(-?(?:\d+(?:[.,]\d+)?|\d{1,3}(?:\.\d{3})+(?:,\d+)?))\s*(jt|juta|rb|ribu)",
            s,
            re.IGNORECASE,
        )
        if is_idr_currency
        else None
    )
    if shorthand:
        num_part, unit_word = shorthand.group(1), shorthand.group(2).lower()
        clean_part = _normalize_number(num_part, key, mod, kind)
        if clean_part is not None:
            mult = Decimal("1000000") if unit_word in {"jt", "juta"} else Decimal("1000")
            scaled = Decimal(clean_part) * mult
            scaled_str = format(scaled.normalize(), "f")
            if "." in scaled_str:
                scaled_str = scaled_str.rstrip("0").rstrip(".")
            return scaled_str or "0"
    s = s.replace(" ", "")
    if "," in s and "." in s:
        # e.g. Indonesian "10.000.000,50"
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3}){2,}", s):
        # Multiple Indonesian thousand groups e.g. "10.000.000" or "7.640.144"
        s = s.replace(".", "")
    elif re.fullmatch(r"-?\d{1,3}\.\d{3}", s) and (
        key in _IDR_AND_INT_THOUSAND_KEYS
        or (key == "amount" and mod in {"INC", "MON", "TRD", "FSH", "MIN", "IND", "RIK", "LIV", "CORP"})
        or is_idr_metal
    ):
        # Single Indonesian thousand group on currency/integer inputs e.g. "500.000" or "10.000"
        s = s.replace(".", "")
    else:
        s = s.replace(",", ".")
    return s or None


def f(k, label, kind="text", opts="", hint=""):
    return {
        "key": k,
        "label": label,
        "type": "select" if opts else kind,
        "options": [x.split("=", 1) for x in opts.split("|") if x],
        "hint": hint,
    }


def sel(k, label, options, hint=""):
    return f(k, label, opts=options, hint=hint)


def dec(label, key="amount", hint=""):
    return f(key, label, "decimal", hint=hint)


def truth(k, label):
    return sel(k, label, "TRUE=Ya|FALSE=Tidak|UNKNOWN=Belum diketahui")


def own():
    return sel(
        "owner",
        "Hak atas harta",
        "OWN=Milik penuh, bebas sengketa dan pembatasan|JOINT=Milik bersama|BORROWED=Pinjaman|CUSTODY=Titipan|UNKNOWN=Belum diketahui",
    )


law = sel(
    "lawful",
    "Asal harta atau penerimaan",
    "LAWFUL=Halal|UNLAWFUL=Tidak halal|MIXED=Campuran|UNKNOWN=Belum diketahui",
)
history = [
    f(
        "held",
        "Mulai dimiliki sejak tanggal",
        "date",
        hint="Isi tanggal atau perkiraan waktu mulai memiliki harta secara terus-menerus (tanpa sempat habis).",
    ),
    truth("continuous", "Kepemilikan terus berlanjut tanpa terputus sejak tanggal tersebut"),
]
complete = truth("complete", "Semua harta sejenis pada kelompok ini sudah dicatat")
cost = sel(
    "costs",
    "Biaya produksi",
    "NONE=Tidak ada|LISTED=Ada biaya yang perlu ditelaah|UNKNOWN=Belum diketahui",
    "Pada perikanan, tambang, atau panen tertentu, adanya biaya operasional memerlukan telaah batas bruto vs neto.",
)
doc = f(
    "document",
    "Rujukan harga (opsional)",
    hint="Catatan pribadi, misalnya nama sumber harga. Teks ini tidak mengubah perhitungan.",
)
price = dec(
    "Harga emas acuan saat penilaian (Rp/gram)",
    "price",
    "Cek harga emas 24K pada tanggal penilaian (mis. 2.000.000); dipakai menghitung nisab 85 g emas.",
)
rights = sel(
    "rights", "Bukti hak", "DOCUMENTED=Hak terdokumentasi|DISPUTED=Disengketakan|UNKNOWN=Belum diketahui"
)
money = dec("Nilai bagian yang dimiliki (Rp)")
purpose = sel(
    "purpose",
    "Tujuan",
    "SAVING=Simpanan|LONG_TERM_INVESTMENT=Investasi|DAILY_USE=Pemakaian sehari-hari|RESALE=Untuk dijual|UNKNOWN=Belum diketahui",
)
personal_debt_field = dec(
    "Utang pribadi mendesak / jatuh tempo saat ini (Rp, opsional)",
    "personal_debt",
    "Kosongkan jika tidak ada. Bila ada cicilan atau utang mendesak yang jatuh tempo saat penilaian, sistem menandai perlunya telaah pengurang.",
)
modules = {}


def module(key, title, note, fields):
    cats = [c for c, v in METHODS["categories"].items() if v["domain"] == key]
    if not cats:
        raise ValueError(key)
    if key in {"FIT", "MON", "MIN", "RIK"}:
        fields = fields + [
            f("proof_issuer", "Penerbit dokumen (opsional)"),
            f("proof_date", "Tanggal dokumen (opsional)", "date"),
            f("proof_locator", "Judul dan bagian yang dirujuk (opsional)",
              hint="Opsional untuk catatan pribadi (keaslian dokumen tidak diperiksa otomatis). Jika kosong, penilaian memakai pernyataan Anda di formulir."),
        ]
    modules[key] = dict(key=key, title=title, note=note, categories=cats, fields=fields)


module(
    "FIT",
    "Fitrah",
    "Diri sendiri dan tanggungan keluarga",
    [
        sel("unit", "Satuan penunaian fitrah", "KG_FOOD=Beras — 2,5 kg per jiwa (MUI alternatif: 2,7 kg)|L_FOOD=Beras/makanan pokok — 3,5 liter per jiwa|IDR=Uang tunai (memerlukan ketetapan daerah)"),
        f(
            "dependents",
            "Jumlah anggota keluarga lain yang ditanggung",
            "integer",
            hint="Diri sendiri otomatis dihitung 1 jiwa. Isi 0 jika hanya menunaikan untuk diri sendiri.",
        ),
        sel(
            "surplus_declared",
            "Kecukupan kebutuhan pokok pada malam & hari Idulfitri",
            "TRUE=Ya, memiliki kelebihan makanan pokok/dana untuk hari raya|FALSE=Tidak mencukupi kebutuhan pokok dasar|UNKNOWN=Belum pasti (ingin hitung dari stok kg)",
            "Zakat fitrah hanya wajib jika memiliki kelebihan dari kebutuhan pokok pribadi & keluarga pada malam hingga hari Id.",
        ),
        sel("location", "Lokasi dan tahun Idulfitri", "JKT_1447=Jakarta · 1447 H (2026)|MANUAL=Wilayah atau tahun lain (isi waktu dalam WIB)",
            "Jakarta memakai jadwal Magrib Istiqlal, 20 Maret 2026 pukul 18.07 WIB. Untuk kejadian dekat batas waktu, periksa jadwal setempat."),
        f(
            "cutoff",
            "Waktu terbenam matahari akhir Ramadan setempat (WIB)",
            "datetime-local",
            hint="Gunakan jadwal setempat dan cantumkan rujukannya. Konversi ke WIB bila perlu.",
        ),
        doc,
        sel(
            "birth",
            "Waktu lahir",
            "BEFORE_RAMADAN=Sebelum Ramadan|DURING_RAMADAN=Selama Ramadan|AFTER_RAMADAN=Sesudah Ramadan|UNKNOWN=Belum diketahui",
        ),
        sel(
            "death",
            "Keadaan pada akhir Ramadan",
            "NONE=Masih hidup|BEFORE_CUTOFF=Wafat sebelum terbenam matahari|AFTER_CUTOFF=Wafat sesudah terbenam matahari|UNKNOWN=Belum diketahui",
        ),
        dec("Stok beras/makanan pokok tersedia (kg, opsional)", "stock"),
        dec("Kebutuhan pokok keluarga hari raya (kg, opsional)", "needs"),
        sel(
            "local_tariff_region_code",
            "Wilayah tarif SK Fitrah (bila tunai/uang, opsional)",
            "|" + "|".join(f"{r['code']}={r['label']}" for r in REGIONS),
            "Pilih provinsi atau Nasional (SK BAZNAS RI 14/2026: Rp50.000/jiwa; Jabar Bandung: Rp40.000; Jatim Pacitan: Rp44.800) saat menunaikan fitrah berupa uang.",
        ),
    ],
)
module(
    "INC",
    "Penghasilan",
    "Gaji, bonus, THR, komisi, tunjangan, profesi, dan freelance",
    [
        f("label", "Keterangan penghasilan (opsional)", hint="Misal: Gaji bulanan, Bonus proyek, THR, Jasa konsultasi."),
        sel(
            "kind",
            "Jenis penerimaan",
            "SALARY=Gaji|BONUS=Bonus|THR=THR|COMMISSION=Komisi / Fee penjualan|ALLOWANCE=Tunjangan / Insentif|PROFESSIONAL_FEE=Honor profesi / jasa|FREELANCE=Pekerjaan lepas / Freelance|DIGITAL_INCOME=Pendapatan digital (YouTuber/kreator)|INTERNAL_TRANSFER=Transfer internal antar rekening sendiri|LOAN_PROCEED=Dana pinjaman / utang|OTHER=Penerimaan lainnya",
        ),
        dec("Penerimaan bruto (Rp)", hint="Masukkan nominal sebelum pajak/kebutuhan hidup; misal 10000000, 10.000.000, atau 10 jt."),
        sel(
            "receipt_status",
            "Status penerimaan pada tanggal penilaian",
            "RECEIVED=Sudah diterima|EXPECTED=Perkiraan / belum diterima",
            "Bonus atau gaji yang belum diterima tidak dihitung ke kewajiban bulan berjalan.",
        ),
        f("month", "Bulan laporan (opsional, diturunkan otomatis dari tanggal)", "month"),
        sel(
            "period_mode",
            "Periode penilaian penghasilan",
            "MONTH=Bulanan (default — SK BAZNAS 15/2026)|YEAR=Tahunan (akumulasi 12 bulan)",
            "Mode tahunan menilai seluruh tahun kalender terhadap nisab tahunan (SK BAZNAS 15/2026 mulai 21 Feb 2026).",
        ),
        f("received", "Tanggal diterima", "date"),
        dec(
            "Zakat penghasilan sudah disalurkan atas kejadian ini (Rp)",
            "previously_accounted",
            "Diisi jika Anda sudah membayar sebagian kewajiban bulan ini agar sisa bayar ditampilkan terpisah.",
        ),
        law,
        complete,
    ],
)
module(
    "MET",
    "Emas & perak",
    "Logam mulia, simpanan, gadai, dan perhiasan",
    [
        f("label", "Keterangan emas/perak (opsional)", hint="Misal: Emas batangan simpanan 60g, Emas niaga 40g."),
        sel("kind", "Jenis logam mulia", "GOLD=Emas|SILVER=Perak|OTHER_PRECIOUS_METAL=Logam mulia lainnya"),
        dec("Berat kotor (gram) — atau nilai (Rp) untuk logam lainnya"),
        dec("Kadar kemurnian (fraksi 0–1)", "purity", "Pilih karat emas di bawah atau isi kadar pada sertifikat. Contoh kadar 999 ditulis 0,999. Karat dibagi 24, nilai 22K dibulatkan hingga 12 desimal."),
        purpose,
        own(),
        sel("owner_scope", "Pemilik aset", "PRIMARY=Pemilik utama|SECONDARY=Pemilik lain"),
        dec("Porsi kepemilikan (0–1)", "share_fraction", "Isi 1 untuk kepemilikan tunggal; misal 0.5 untuk milik berdua."),
        truth("pledged", "Sedang digadaikan syariah (kepemilikan tetap diakui)"),
        personal_debt_field,
        law,
        *history,
        complete,
        price,
        doc,
    ],
)
module(
    "MON",
    "Uang & investasi",
    "Tabungan, kas, dana titipan, dan saham",
    [
        f("label", "Nama rekening / investasi (opsional)", hint="Misal: Tabungan utama, Dana titipan amanah, Saham PT X."),
        sel(
            "kind",
            "Instrumen",
            "BANK_BALANCE=Tabungan|CASH=Uang tunai|DEPOSIT=Deposito|EWALLET=Dompet digital|SHARE=Saham|SUKUK=Sukuk|MUTUAL_FUND=Reksa dana",
        ),
        money,
        dec(
            "Porsi dana titipan milik orang lain dalam saldo ini (Rp)",
            "custody_amount",
            "Jika sebagian saldo rekening adalah dana titipan pihak lain, nilainya dikeluarkan dari basis milik Anda.",
        ),
        personal_debt_field,
        own(),
        sel("owner_scope", "Pemilik aset", "PRIMARY=Pemilik utama|SECONDARY=Pemilik lain"),
        dec("Porsi kepemilikan (0–1)", "share_fraction", "Isi 1 untuk milik sendiri, atau porsi pecahan untuk milik bersama."),
        law,
        *history,
        complete,
        price,
        dec("Saldo minimum seluruh kelompok selama interval (Rp)", "minimum"),
        dec("Harga emas maksimum pada interval (Rp/gram)", "peak"),
        f("since", "Awal interval bukti saldo", "date"),
        sel(
            "balance_reset",
            "Riwayat kestabilan saldo 1 tahun Hijriah",
            "NONE=Belum ada catatan observasi|ALWAYS_ABOVE=Selalu >= nilai 85 g emas sepanjang 1 tahun|DROPPED_BELOW=Pernah turun di bawah nilai 85 g emas",
            "Gunakan saldo pribadi setelah titipan. Bila pernah turun, beri tahu kapan saldo kembali mencapai batas. Untuk beberapa rekening perlu bukti saldo gabungan.",
        ),
        f("recovery_date", "Tanggal saldo kembali di atas nisab", "date"),
        doc,
        sel(
            "intent",
            "Tujuan surat berharga",
            "TRADING=Perdagangan / trading|LONG_TERM=Investasi jangka panjang|UNKNOWN=Belum diketahui",
        ),
        sel(
            "sector",
            "Sektor usaha emiten saham",
            "INDUSTRY=Industri / Manufaktur|SERVICES=Jasa|EXTRACTIVE=Ekstraktif / Pertambangan|TRADE=Perdagangan|AGRICULTURE=Pertanian|MIXED=Campuran|UNKNOWN=Belum diketahui",
        ),
        dec(
            "Laba bersih / dividen hak pemegang saham (Rp)",
            "net_profit",
            "Diperlukan untuk saham jangka panjang sektor industri/jasa/ekstraktif (al-mustaghallat).",
        ),
        f("profit_definition", "Definisi basis laba/dividen saham", hint="Misal: Dividen tunai dan laba bersih hak pemegang."),
        truth("issuer", "Emiten sudah menunaikan zakat atas hak yang sama"),
        f("issuerId", "Kode emiten"),
        f("shares", "Jumlah lembar", "integer"),
    ],
)
business = [
    sel(
        "balance_mode",
        "Cara pencatatan neraca usaha",
        "TOTAL=Total aktiva lancar ringkas|COMPONENTS=Rinci per komponen (persediaan, kas, piutang, alat kerja)",
        "Pilih rinci jika ingin memasukkan peralatan kerja agar otomatis dikecualikan dari objek zakat.",
    ),
    dec("Total aktiva lancar usaha (Rp)", hint="Persediaan barang dagang + kas usaha + piutang tertagih."),
    dec("Persediaan barang dagangan / stok (Rp)", "inventory"),
    dec("Bahan baku yang belum masuk nilai stok (Rp)", "raw_materials"),
    dec("Barang jadi yang belum masuk nilai stok (Rp)", "finished_goods"),
    dec("Kas & bank operasional usaha (Rp)", "operating_cash"),
    dec("Piutang usaha lancar tertagih (Rp)", "receivables"),
    dec("Peralatan, mesin & aset tetap kerja (Rp — dikecualikan otomatis)", "fixed_operational"),
    dec("Utang usaha jatuh tempo dalam siklus berjalan (Rp)", "debt", "Isi 0 bila tidak ada utang jatuh tempo."),
    f("due", "Tanggal jatuh tempo utang", "date", hint="Diperlukan bila ada utang agar diketahui apakah jatuh tempo dalam siklus berjalan."),
    f("cycle", "Akhir tahun buku / siklus operasi", "date", hint="Contoh: akhir tahun buku berjalan, mis. 2026-12-31."),
    own(),
    law,
    *history,
    price,
    doc,
    dec("Porsi kepemilikan Muslim (0–1)", "fraction", "Isi 1 untuk kepemilikan penuh Muslim (atau 0.5 jika usaha bersama mitra 50%)."),
]
module("TRD", "Perniagaan", "Persediaan dan neraca usaha", business)
module(
    "AGR",
    "Pertanian",
    "Panen dan cara pengairan",
    [
        sel("kind", "Komoditas", "PADDY=Gabah|RICE=Beras|COFFEE=Kopi|OTHER=Lainnya"),
        sel(
            "rice_standard",
            "Standar konversi beras ke gabah (P41)",
            "PMA_52_2014_524=PMA 52/2014 — 524 kg beras = 653 kg gabah (bawaan)|BPS_SKGB_6402=BPS SKGB 2018 — rendemen fisik GKG 64,02% (≈418 kg beras)|MANUAL_REVIEW=Tahan untuk telaah dokumen khusus",
            "Dipakai otomatis saat komoditas Beras dipilih. Pilih BPS SKGB 2018 jika ingin membandingkan dengan rendemen fisik penggilingan GKG.",
        ),
        f("harvested_on", "Tanggal panen", "date", hint="Gunakan tanggal penilaian jika baru dipanen hari ini."),
        sel("harvest_unit", "Satuan hasil panen", "KG=Kilogram|TON=Ton"),
        dec("Porsi hasil panen (kg)", hint="Masukkan bagian Anda setelah pembagian hasil. Jangan masukkan hasil milik penggarap lain."),
        truth("quality", "Kondisi gabah sesuai dengan acuan ukur"),
        sel(
            "irrigation",
            "Pengairan",
            "NATURAL_ONLY=Tadah hujan|PAID_ONLY=Irigasi berbiaya|MIXED=Campuran|FREE_ENGINEERED=Irigasi buatan gratis|UNKNOWN=Belum diketahui",
        ),
        f(
            "group",
            "Kode panen bersama",
            hint="Gunakan kode yang sama untuk bagian panen yang sama pada tanggal penilaian.",
        ),
        own(),
        law,
        cost,
        complete,
    ],
)
module(
    "LIV",
    "Peternakan",
    "Ternak dan pola pemeliharaan",
    [
        sel(
            "kind",
            "Hewan",
            "GOAT=Kambing|CATTLE=Sapi|BUFFALO=Kerbau|SHEEP=Domba|CAMEL=Unta|HORSE=Kuda",
            "Standar BAZNAS & Hadis 30/40 aktif otomatis untuk Sapi (30–129), Kerbau (30–89), Domba (40–400), Kambing (40+), dan Unta (5–129).",
        ),
        sel(
            "livestock_standard",
            "Standar jadwal ternak",
            "BAZNAS_FIQH=Panduan BAZNAS & Hadis 30/40 (Sapi, Kerbau, Domba aktif — bawaan)|PMA_69_2015=Lampiran Ketat PMA 69/2015 (Khusus studi banding teks regulasi)",
            "Secara bawaan sistem memakai Panduan BAZNAS & Hadis 30/40 agar zakat Sapi, Kerbau, dan Domba di Indonesia langsung terhitung.",
        ),
        f("amount", "Jumlah (ekor)", "integer"),
        sel(
            "husbandry",
            "Pemeliharaan",
            "PUBLIC_GRAZING=Gembala umum|STALL_FED=Dikandangkan|MIXED=Campuran|UNKNOWN=Belum diketahui",
        ),
        sel(
            "purpose",
            "Tujuan",
            "BREEDING=Pengembangbiakan|RESALE=Dijual|WORK=Kerja|MIXED=Campuran|UNKNOWN=Belum diketahui",
        ),
        own(),
        law,
        *history,
        complete,
    ],
)
module(
    "FSH",
    "Perikanan",
    "Budidaya dan tangkapan",
    [
        sel("kind", "Jenis usaha perikanan", "CAPTURE=Tangkapan|AQUACULTURE=Budidaya|UNKNOWN=Belum diketahui"),
        money,
        own(),
        law,
        cost,
        price,
        doc,
    ],
)
module(
    "MIN",
    "Pertambangan",
    "Hasil ekstraksi dan bukti hak",
    [f("mineral", "Jenis mineral atau hasil ekstraksi", hint="Contohnya batu bara atau bijih besi. Jelaskan bila asal temuan belum jelas."), money, rights, own(), law, cost, *history, price, doc],
)
module(
    "IND",
    "Perindustrian",
    "Industri barang dan jasa",
    [
        sel("kind", "Aktivitas", "MANUFACTURING=Produksi barang|BUSINESS_SERVICE=Jasa badan usaha"),
        *business,
        dec("Harga gabah acuan (Rp/kg)", "paddy", "Misal: 8.000/kg gabah kering panen untuk nisab 653 kg."),
    ],
)
module(
    "RIK",
    "Rikaz",
    "Harta temuan terpendam, luqatah, & bedanya dengan tambang",
    [
        sel(
            "kind",
            "Keadaan & asal penemuan",
            "OLD_DEPOSIT=Harta karun / simpanan kuno terpendam|MODERN_LOST_ITEM=Barang hilang modern (jatuh/tercecer)|MINING_OUTPUT=Mineral tambang alami di dalam tanah|UNKNOWN=Keadaan penemuan belum pasti",
        ),
        f("discovery", "Benda apa yang ditemukan dan di mana?",
          hint="Jelaskan benda dan kondisi tempatnya tanpa alamat pribadi. Catatan ini membantu penelaahan asal benda."),
        sel(
            "land_ownership",
            "Status lahan tempat ditemukan",
            "OWN_LAND=Lahan milik sendiri / dikuasai sah|OTHER_PERSON_LAND=Lahan milik orang lain|PUBLIC_OR_STATE_LAND=Tanah umum / milik negara|UNKNOWN=Belum diketahui",
        ),
        sel(
            "identifiable_owner",
            "Apakah benda memiliki ciri pemilik modern?",
            "FALSE=Tidak ada ciri pemilik (harta purba)|TRUE=Ada ciri/identitas pemilik yang dapat diumumkan|UNKNOWN=Belum diketahui",
        ),
        money,
        rights,
        truth("heritage", "Ada dugaan benda/situs cagar budaya"),
        law,
        doc,
    ],
)
module(
    "CORP",
    "Perusahaan",
    "Badan usaha (PT, CV, Koperasi, Syirkah): neraca aktiva lancar neto, laba bersih & pajak sesuai BAZNAS",
    [
        f("label", "Nama perusahaan / entitas (opsional)", hint="Misal: PT Contoh Niaga Nusantara atau CV Teknologi."),
        sel("legal_form", "Bentuk badan hukum", "PT=Perseroan Terbatas (PT)|CV=Persekutuan Komanditer (CV)|KOPERASI=Koperasi|SYIRKAH=Syirkah / Badan Usaha Bersama"),
        sel(
            "kind",
            "Sektor & metode perhitungan BAZNAS",
            "CORPORATE_TRADING_MANUFACTURING=Dagang, Manufaktur & Investasi (Aktiva Lancar Neto)|CORPORATE_SERVICE_PROFIT=Jasa, Digital & Sewa (Laba Bersih)",
            "Sesuai BAZNAS Zakat Perusahaan: dagang/manufaktur memakai neraca aktiva lancar dikurangi kewajiban jangka pendek & pajak; jasa/rumah sakit memakai laba bersih.",
        ),
        sel(
            "calendar_basis",
            "Tahun buku / dasar haul laporan",
            "GREGORIAN=Tahun buku Masehi — Jan s.d. Des|HIJRI=Tahun Hijriah — 354/355 hari",
            "Default perusahaan Indonesia memakai tutup buku Masehi (kadar 2,575%); pilih Hijriah hanya bila pembukuan resmi memakai penanggalan Hijriah (kadar 2,5%).",
        ),
        dec("Laba bersih tahunan sebelum pembagian (Rp)", "net_profit", "Diisi untuk metode Jasa / Rumah Sakit / Properti Sewa (Al-Mustaghallat)."),
        f("profit_definition", "Keterangan dasar laba perusahaan (opsional)", hint="Misal: Laba bersih komersial sebelum pajak sesuai laporan keuangan tahunan."),
        sel(
            "balance_mode",
            "Cara pengisian neraca perusahaan",
            "TOTAL=Total aktiva lancar ringkas|COMPONENTS=Rinci per pos neraca BAZNAS (kas, stok, piutang, investasi pendek)",
            "Pilih rinci untuk memisahkan aset tetap, bunga non-halal, pajak terutang, dan pos pengecualian secara otomatis.",
        ),
        dec("Total aktiva lancar wajib zakat (Rp)", hint="Kas + persediaan layak jual + piutang tertagih + investasi jangka pendek."),
        dec("Kas, bank operasional & petty cash (Rp)", "operating_cash"),
        dec("Persediaan barang siap jual, WIP & bahan baku (Rp)", "inventory"),
        dec("Piutang lancar & wesel tagih yang diharapkan tertagih (Rp)", "receivables"),
        dec("Investasi jangka pendek cair / deposito & sukuk pendek (Rp, opsional)", "short_term_investments"),
        dec("Bunga bank konvensional / hasil non-halal yang disisihkan (Rp, opsional)", "non_halal_income", "Dikurangkan dari harta wajib zakat dan disalurkan terpisah ke pos sosial per panduan BAZNAS."),
        dec("Aset tetap kerja: gedung, pabrik, mesin (Rp — otomatis dikecualikan)", "fixed_operational"),
        dec("Piutang macet / diragukan tertagih (Rp — otomatis dikecualikan)", "doubtful_receivables", "Sesuai BAZNAS, piutang diragukan tidak masuk dasar saat ini hingga benar-benar diterima."),
        dec("Jaminan pihak ketiga, beban dibayar dimuka, atau barang rusak (Rp — otomatis dikecualikan)", "excluded_assets"),
        dec("Utang dagang & beban terutang jatuh tempo dalam tahun berjalan (Rp)", "debt", "Isi 0 bila tidak ada utang jangka pendek jatuh tempo."),
        dec("Cicilan utang jangka panjang yang jatuh tempo 1 tahun ini (Rp, opsional)", "long_term_current_portion"),
        dec("Kewajiban pajak usaha terutang / dicadangkan tahun berjalan (Rp, opsional)", "tax_payable", "Sesuai BAZNAS Zakat Perusahaan, pajak yang wajib dibayarkan ke negara menjadi pengurang takaran harta zakat."),
        dec("Pendapatan diterima dimuka / uang muka pelanggan (Rp, opsional)", "customer_advances"),
        f("due", "Tanggal jatuh tempo utama utang (opsional)", "date", hint="Kosongkan jika seluruh utang di atas jatuh tempo pada tahun buku berjalan."),
        f("cycle", "Akhir tahun buku / siklus operasi (opsional)", "date", hint="Kosongkan untuk otomatis memakai akhir tahun berjalan (31 Desember)."),
        dec("Porsi kepemilikan Muslim (0–1)", "fraction", "Isi 1 untuk 100% milik Muslim, atau misalnya 0.7 bila 70% saham milik Muslim (porsi non-Muslim otomatis dikecualikan)."),
        sel(
            "entity_zakat_settled",
            "Status pembayaran zakat di tingkat perusahaan",
            "TRUE=Sudah dibayar pada periode ini|PLANNED=Direncanakan (belum dibayar)|FALSE=Tidak dibayar di tingkat perusahaan|UNKNOWN=Belum diketahui",
            "Pilih 'Sudah dibayar' hanya jika pembayaran benar-benar telah terjadi; rencana bayar tidak mengecualikan zakat saham terkait.",
        ),
        truth("tax_deductible", "Catat pengurang PKP pajak resmi BAZNAS/LAZ (UU 23/2011 Pasal 22, opsional)"),
        own(),
        law,
        *history,
        price,
        doc,
    ],
)
COMMON = [
    f("date", "Tanggal penilaian (WIB)", "date"),
]
RELATIONS = sel(
    "link",
    "Hubungan dengan entri lain",
    "NONE=Tidak terkait|SAME_ECONOMIC_ASSET=Hak ekonomi yang sama|FROM_INCOME=Simpanan dari penghasilan|INTERNAL_TRANSFER=Transfer internal|FROM_BUSINESS=Berasal dari usaha",
)


def invalid(message):
    raise ContractError("SCHEMA_INVALID", message)


def iso(d):
    return d + "T00:00:00+07:00"


def q(v, u):
    return {"value": v, "unit": u}


def cash(v):
    return {"value": v, "currency": "IDR"}


def evidence(key, kind, description):
    return dict(
        evidence_id=key,
        kind=kind,
        description=description,
        source_id=None,
        passage_id=None,
        document_date=None,
        issuer=None,
    )


def guided(data):
    try:
        return convert(data)
    except ContractError:
        raise
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError, IndexError):
        invalid("Lengkapi tanggal, jenis harta, dan format angka yang sesuai.")


FITRAH_CUTOFF_PRESETS = {
    "JKT_1447": (
        "2026-03-20T18:07",
        "Kemenag RI, 1 Syawal 1447 H pada 21 Maret 2026. Mimbar Jumat Istiqlal, 20 Maret 2026, hlm. 30, Magrib Jakarta 18.07 WIB.",
    ),
}

RICE_CONVERSION_PRESETS = {
    "PMA_52_2014_524": (
        "1.246183206107",
        "2014-11-28T00:00:00+07:00",
        "PMA No. 52 Tahun 2014 Pasal 26(1): kesetaraan regulasi 653 kg gabah = 524 kg beras (dipakai sebagai rujukan P41 konversi beras ke gabah ekuivalen; Pasal 14(1) secara tekstual hanya menyebut 653 kg gabah).",
        "conv-pma52-rice-524",
        "ev-pma52-rice-524",
    ),
    "BPS_SKGB_6402": (
        "1.562011871291",
        "2018-01-01T00:00:00+07:00",
        "BPS Survei Konversi Gabah ke Beras (SKGB) 2018 (acuan nasional 2023–2024): rendemen fisik GKG ke beras 64,02% (1 kg beras ≈ 1,562 kg GKG ekuivalen).",
        "conv-bps-skgb-rice-6402",
        "ev-bps-skgb-rice-6402",
    ),
}


def convert(data):
    if type(data.get("synthetic", False)) is not bool:
        invalid("Penanda simulasi tidak valid.")
    allowed_top = {
        "date",
        "age",
        "muslim",
        "items",
        "synthetic",
        "profile",
        "region_code",
        "use_admin_price",
        "income_period_applicability",
        "institution_scope_id",
    }
    if set(data) - allowed_top or not 1 <= len(data["items"]) <= 24:
        invalid("Periksa jumlah entri atau nama kolom.")
    req_profile = data.get("profile") or PROFILE
    rows = [dict(row) for row in data["items"]]
    if (
        req_profile == PROFILE
        and all(
            r.get("module") == "LIV"
            and r.get("livestock_standard") != "PMA_69_2015"
            and r.get("purpose", "BREEDING") != "RESALE"
            for r in rows
        )
    ):
        req_profile = LIV_BAZNAS_PROFILE
    if req_profile not in {PROFILE, FIT_ALT_PROFILE, HIST_2025_PROFILE, LIV_BAZNAS_PROFILE}:
        invalid("Profil standar tidak dikenali.")
    day = date.fromisoformat(data["date"])
    at = iso(str(day)).replace("T00:00:00", "T23:59:59")
    start, end = iso(str(day)), iso(str(day + timedelta(days=1)))
    for row in rows:
        preset = FITRAH_CUTOFF_PRESETS.get(row.get("location")) if row.get("module") == "FIT" else None
        if preset:
            row["cutoff"] = preset[0]
    months = {
        r.get("month") or (r["received"][:7] if r.get("received") else None)
        for r in rows
        if r["module"] == "INC"
        and r.get("receipt_status") not in {"EXPECTED", "NOT_YET_RECEIVED"}
        and r.get("kind") not in {"INTERNAL_TRANSFER", "LOAN_PROCEED"}
    }
    months.discard(None)
    if len(months) > 1:
        # A single reporting month cannot cover both. Let the income scope
        # report the mismatch without preventing assessment of other assets.
        months = {str(day)[:7]}
    inc_year_mode = any(r.get("module") == "INC" and r.get("period_mode") == "YEAR" for r in rows)
    if inc_year_mode:
        yr = (
            int(next(r["received"][:4] for r in rows if r.get("module") == "INC" and r.get("received")))
            if any(r.get("module") == "INC" and r.get("received") for r in rows)
            else day.year
        )
        start, end = iso(f"{yr}-01-01"), iso(f"{yr + 1}-01-01")
    elif months:
        a = date.fromisoformat(months.pop() + "-01")
        start, end = iso(str(a)), iso(str((a + timedelta(days=32)).replace(day=1)))
    for row in rows:
        if row["module"] == "FIT" and row.get("cutoff") and not any(r["module"] == "INC" for r in rows):
            start = min(start, iso(row["cutoff"][:10]))
    period = dict(
        start=start, end=end, calendar="HIJRI", calendar_dataset_id=CALENDAR, coverage_declared="COMPLETE"
    )
    ev = ["self-report"]
    sid = "subject-form"
    ctx_obj = dict(
        assessment_at=at,
        timezone="Asia/Jakarta",
        jurisdiction_id="ID",
        institution_scope_id=data.get("institution_scope_id") or None,
        requested_profile_id=req_profile,
        parameter_dataset_id=DATASET,
        period=period,
        mode="SIMULATION" if data.get("synthetic") else "ACADEMIC",
        synthetic=data.get("synthetic", False),
    )
    if data.get("region_code"):
        if data["region_code"] not in REGION_BY_CODE:
            invalid("Kode wilayah tidak ditemukan dalam daftar provinsi Mizan.")
        ctx_obj["region_code"] = data["region_code"]
    if "use_admin_price" in data and data["use_admin_price"] is not None:
        ctx_obj["use_admin_price"] = bool(data["use_admin_price"])
    if data.get("income_period_applicability"):
        ctx_obj["income_period_applicability"] = data["income_period_applicability"]
    c = dict(
        schema_version="1.0",
        case_id="case-form",
        case_revision=1,
        context=ctx_obj,
        subjects=[
            dict(
                subject_id=sid,
                subject_type="PERSON",
                muslim_status=data.get("muslim") or "TRUE",
                age_role=data.get("age") or "ADULT",
                business_muslim_ownership_fraction=None,
                guardian_subject_id=None,
                evidence_ids=ev,
            )
        ],
        evidence=[evidence(ev[0], "SELF_REPORT", "Fakta yang dinyatakan oleh pemilik.")],
    )
    secondary_added = False
    groups = defaultdict(list)
    personal_debts_by_sub = {}
    for i, row in enumerate(rows, 1):
        mod = row["module"]
        key = "item-" + str(i)
        fields = modules[mod]["fields"]
        if set(row) - {x["key"] for x in fields} - {"module", "link", "target"}:
            invalid("Kolom di luar formulir.")

        def get(k, default="UNKNOWN"):
            return row.get(k) or default

        def num(k):
            return _normalize_number(get(k, ""), k, mod, get("kind", ""))

        for field in fields:
            x = row.get(field["key"])
            if x is not None and not isinstance(x, str):
                invalid("Format isian harus berupa teks.")
            if x and (
                not isinstance(x, str)
                or len(x) > 500
                or (field["options"] and x not in dict(field["options"]))
            ):
                invalid("Nilai tidak valid pada " + field["label"])
            if x and field["type"] in {"decimal", "integer"}:
                parsed = _normalize_number(x, field["key"], mod, get("kind", ""))
                allow_negative = field["key"] == "net_profit"
                if field["type"] == "integer":
                    if parsed is None or not re.fullmatch(r"^(0|[1-9]\d*)$", parsed):
                        invalid(
                            f"Format angka pada '{field['label']}' (kartu #{i}) harus bilangan bulat 0 atau lebih (misalnya 0, 1, atau 2)."
                        )
                else:
                    if parsed is None or not re.fullmatch(r"^-?(0|[1-9]\d*)(\.\d+)?$", parsed):
                        invalid(
                            f"Format angka pada '{field['label']}' (kartu #{i}) tidak valid: '{x}'. "
                            "Gunakan angka misalnya 10000000, 10.000.000, atau 10 jt."
                        )
                    if not allow_negative and Decimal(parsed) < 0:
                        invalid(
                            f"Nilai '{field['label']}' pada kartu #{i} tidak boleh negatif (isi 0 atau lebih)."
                        )

        def put(t, d):
            c.setdefault(t, []).append({ENTITY_IDS[t]: key, **d})

        sub = sid
        if mod in {"TRD", "IND", "CORP"}:
            sub = ("corporate-" if mod == "CORP" else "business-") + key
            c["subjects"].append(
                dict(
                    subject_id=sub,
                    subject_type="BUSINESS",
                    muslim_status="UNKNOWN",
                    age_role="NOT_APPLICABLE",
                    business_muslim_ownership_fraction=num("fraction") or ("1" if mod == "CORP" else None),
                    guardian_subject_id=None,
                    evidence_ids=ev,
                )
            )
        elif row.get("owner_scope") == "SECONDARY":
            sub = "subject-other"
            if not secondary_added:
                c["subjects"].append(
                    dict(
                        subject_id=sub,
                        subject_type="PERSON",
                        muslim_status=data.get("muslim") or "TRUE",
                        age_role=data.get("age") or "ADULT",
                        business_muslim_ownership_fraction=None,
                        guardian_subject_id=None,
                        evidence_ids=ev,
                    )
                )
                secondary_added = True
        doc = "ref-" + key
        # The optional price memo lives only in submitted_form. It cannot
        # serve as evidence for ownership, securities, calendars or history.
        docs = []
        requires_reference = (
            (mod in {"MIN", "RIK"} and get("rights") == "DOCUMENTED")
            or (mod == "FIT" and row.get("location") != "JKT_1447" and row.get("cutoff"))
            or (mod == "MON" and (get("kind") == "SHARE" or all(row.get(k) for k in ("minimum", "since", "peak"))))
        )
        if requires_reference:
            locator_txt = row.get("proof_locator", "").strip()
            issuer_txt = row.get("proof_issuer", "").strip()
            issued = date.fromisoformat(row["proof_date"]) if row.get("proof_date", "").strip() else None
            if issued and issued > day:
                invalid("Tanggal dokumen tidak boleh melewati tanggal penilaian.")
            if locator_txt or issuer_txt:
                reference = evidence(doc, "DOCUMENT_REFERENCE", locator_txt or "Rujukan dicatat muzakki pada formulir.")
                if issuer_txt or issued:
                    reference.update(
                        issuer=issuer_txt or None,
                        document_date=iso(issued.isoformat()) if issued else None,
                    )
                c["evidence"].append(reference)
                docs = [doc]
            else:
                # Self-declared facts on the guided form remain explicit self-declarations without blocking on blank optional document fields.
                self_ref = "declared-" + key
                c["evidence"].append(
                    evidence(
                        self_ref,
                        "DOCUMENT_REFERENCE",
                        f"Pernyataan acuan mandiri oleh muzakki pada formulir tanggal {data['date']} (tanpa lampiran dokumen eksternal).",
                    )
                )
                docs = [self_ref]
        eff_doc_id = (docs or ev)[0]
        fit_preset = FITRAH_CUTOFF_PRESETS.get(row.get("location")) if mod == "FIT" else None
        if fit_preset:
            eff_doc_id = "calendar-" + key
            c["evidence"].append(evidence(eff_doc_id, "DOCUMENT_REFERENCE", fit_preset[1]))
        for k, commodity, u in [
            ("price", "GOLD_MAAL", "IDR_PER_G_GOLD"),
            ("paddy", "PADDY", "IDR_PER_KG_PADDY"),
        ]:
            if num(k):
                c.setdefault("market_observations", []).append(
                    dict(
                        observation_id=k + key,
                        commodity=commodity,
                        at=at,
                        value=num(k),
                        unit=u,
                        jurisdiction_id="ID",
                        evidence_id=ev[0],
                    )
                )
        rel_owner = "OWN" if (mod == "CORP" and not row.get("owner")) else get("owner")
        full = rel_owner == "OWN"
        pledged_flag = get("pledged", "FALSE") == "TRUE"
        frac = num("share_fraction") or ("1" if full else None)
        right = dict(
            subject_id=sub,
            relationship=rel_owner,
            share_fraction=frac,
            disputed="FALSE" if rel_owner in {"OWN", "JOINT"} else "UNKNOWN",
            control_restricted="TRUE" if pledged_flag else ("FALSE" if full else "UNKNOWN"),
        )
        lawful_val = "LAWFUL" if (mod == "CORP" and not row.get("lawful")) else get("lawful")
        lawful = dict(
            activity_description="Pernyataan asal harta.", declared_lawfulness=lawful_val, evidence_ids=ev
        )
        held = iso(row["held"]) if row.get("held") else None
        cont_val = "TRUE" if (mod == "CORP" and held and not row.get("continuous")) else get("continuous")
        continuous = held and cont_val == "TRUE"
        reset_mode = row.get("balance_reset")
        gran = "EVERY_CHANGE" if continuous else "UNKNOWN"
        cov_decl = "COMPLETE" if continuous else "UNKNOWN"
        hist = dict(
            start=held or at,
            end=at,
            granularity=gran,
            coverage_declared=cov_decl,
            observations=[],
            ownership_events=[
                dict(
                    event_id="acq-" + key,
                    at=held,
                    event_kind="ACQUIRED",
                    quantity=None,
                    counterparty_id=None,
                    evidence_ids=docs or ev,
                )
            ]
            if held
            else [],
            evidence_ids=docs or ev,
        )
        if mod == "MON" and reset_mode in {"ALWAYS_ABOVE", "DROPPED_BELOW"}:
            hist["balance_pattern"] = reset_mode
            if reset_mode == "DROPPED_BELOW" and row.get("recovery_date"):
                hist["recovered_on"] = row["recovery_date"]
        v = num("amount")
        kind = get("kind")
        val = dict(
            amount=cash(v),
            at=at,
            price_record_id=None,
            basis_description="Nilai yang dilaporkan pemilik.",
            evidence_ids=docs or ev,
        )
        costs = dict(declaration=get("costs"), items=[])
        if mod in ("MET", "MON"):
            sec = kind in ("SHARE", "SUKUK", "MUTUAL_FUND")
            metal = security = None
            if mod == "MET":
                metal = dict(
                    purity_fraction=num("purity"),
                    use_pattern={
                        "DAILY_USE": "REGULAR_USE",
                        "RESALE": "RESALE",
                        "SAVING": "STORED",
                        "LONG_TERM_INVESTMENT": "STORED",
                    }.get(get("purpose"), "UNKNOWN"),
                    certificate_evidence_ids=docs,
                )
            if sec:
                # The portfolio valuation and the gold conversion quote are independent.
                val["price_record_id"] = ev[0] if v is not None else None
                productive = get("intent") == "LONG_TERM" and get("sector") in {"INDUSTRY", "SERVICES", "EXTRACTIVE"}
                issuer_decl = get("issuer")
                security = dict(
                    instrument_kind=kind,
                    holding_intent=get("intent"),
                    issuer_id=get("issuerId", None),
                    issuer_sector=get("sector"),
                    sharia_evidence_ids=docs,
                    market_price_record_id=val["price_record_id"],
                    share_quantity=int(num("shares")) if num("shares") else None,
                    net_profit=cash(num("net_profit")) if productive and num("net_profit") else None,
                    profit_definition=(row.get("profit_definition") if productive else None)
                    or (
                        "Bagian laba bersih / dividen hak pemegang (pernyataan pemilik)"
                        if productive and num("net_profit")
                        else None
                    ),
                    issuer_coverage=dict(
                        declared=issuer_decl,
                        subject_id=sub if issuer_decl == "TRUE" else None,
                        asset_id=key if issuer_decl == "TRUE" else None,
                        period=period if issuer_decl == "TRUE" else None,
                        scope_description=(row.get("proof_locator") or "Cakupan dinyatakan oleh pemegang saham") if issuer_decl == "TRUE" else None,
                        evidence_ids=docs if issuer_decl == "TRUE" else [],
                    ),
                )
            other_met = mod == "MET" and kind == "OTHER_PRECIOUS_METAL"
            unit = {"GOLD": "G_GOLD", "SILVER": "G_SILVER"}.get(kind, "RATIO" if other_met else ("SHARE" if sec else "IDR"))
            qty_obj = q("1", "RATIO") if other_met else q(num("shares") if sec else v, unit)
            asset_obj = dict(
                snapshot_id="snapshot-" + key,
                snapshot_at=at,
                kind=kind,
                purpose=get("purpose"),
                owner=right,
                source_facts=lawful,
                quantity=qty_obj,
                valuation=val if (sec or other_met) else None,
                history=hist,
                pledge=dict(
                    state="PLEDGED" if pledged_flag else "NONE",
                    sharia_contract_declared="TRUE" if pledged_flag else "UNKNOWN",
                    holder_subject_id=None,
                    ownership_retained="TRUE" if pledged_flag else "UNKNOWN",
                    evidence_ids=docs or ev if pledged_flag else [],
                ),
                metal=metal,
                security=security,
                evidence_ids=ev,
            )
            if mod == "MON" and num("custody_amount"):
                asset_obj["custody_amount"] = cash(num("custody_amount"))
            if row.get("label"):
                asset_obj["asset_label"] = row["label"]
            put("assets", asset_obj)
            debt_val = num("personal_debt")
            if debt_val is not None and Decimal(debt_val) > 0:
                personal_debts_by_sub.setdefault(sub, []).append(
                    dict(
                        debt_id="personal-debt-" + key,
                        kind="PERSONAL",
                        amount=cash(debt_val),
                        due_at=at,
                        evidence_ids=ev,
                    )
                )
        if mod == "AGR":
            if v is not None and row.get("harvest_unit") == "TON":
                v = format(Decimal(v) * 1000, "f")
            conv_id = None
            if kind == "RICE":
                rice_std = row.get("rice_standard") or "PMA_52_2014_524"
                preset = RICE_CONVERSION_PRESETS.get(rice_std)
                if preset:
                    factor_s, valid_from_s, desc_s, conv_id, conv_ev_id = preset
                    if not any(x["evidence_id"] == conv_ev_id for x in c["evidence"]):
                        c["evidence"].append(evidence(conv_ev_id, "OFFICIAL_REGISTRY", desc_s))
                    if not any(x["conversion_record_id"] == conv_id for x in c.get("conversion_records", [])):
                        c.setdefault("conversion_records", []).append(
                            dict(
                                conversion_record_id=conv_id,
                                source_commodity="RICE",
                                source_unit="KG_FOOD",
                                target_unit="KG_PADDY",
                                factor=factor_s,
                                valid_from=valid_from_s,
                                valid_to="2099-12-31T23:59:59+07:00",
                                evidence_ids=[conv_ev_id],
                            )
                        )
            obj = dict(
                at=iso(row["harvested_on"]) if row.get("harvested_on") else at,
                owner=right,
                commodity=kind,
                commodity_description="Hasil panen.",
                quantity=q(v, "KG_PADDY" if kind == "PADDY" else "KG_FOOD"),
                quantity_scope="OWNED_SHARE",
                moisture_basis="KNOWN_COMPATIBLE" if get("quality") == "TRUE" else "UNSPECIFIED",
                irrigation=get("irrigation"),
                irrigation_description="Informasi pengairan pemilik.",
                costs=costs,
                source_facts=lawful,
                conversion_record_id=conv_id,
                history=None,
                evidence_ids=ev,
            )
            if row.get("group"):
                obj["harvest_group_event_id"] = "grp-" + row["group"]
            put("harvests", obj)
        if mod == "INC":
            kind_opts = dict(next(fld["options"] for fld in fields if fld["key"] == "kind"))
            kind_desc = kind_opts.get(kind, kind)
            inc_obj = dict(
                subject_id=sub,
                received_at=iso(row["received"]) if row.get("received") else None,
                kind=kind,
                amount_gross=cash(v),
                source_description=row.get("label") or f"{kind_desc} (#{i})",
                source_facts=lawful,
                digital_activity_description=None,
                evidence_ids=ev,
                receipt_status=get("receipt_status") if "receipt_status" in row else "RECEIVED",
            )
            if num("previously_accounted"):
                inc_obj["previously_accounted_zakat"] = cash(num("previously_accounted"))
            put("income_events", inc_obj)
        if mod == "LIV":
            herd_obj = dict(
                at=at,
                owner=right,
                species=kind,
                count=int(v) if v else None,
                husbandry=get("husbandry"),
                purpose=get("purpose"),
                history=hist,
                source_facts=lawful,
                evidence_ids=ev,
            )
            if row.get("livestock_standard") != "PMA_69_2015":
                herd_obj["policy_table_version"] = "BAZNAS-FIQH-2026"
            put("herds", herd_obj)
        if mod == "FSH":
            put(
                "fisheries",
                dict(
                    at=at,
                    owner=right,
                    kind=kind,
                    event_scope="SINGLE_HARVEST",
                    yield_valuation=val,
                    costs=costs,
                    source_facts=lawful,
                    evidence_ids=ev,
                ),
            )
        if mod == "MIN":
            put(
                "mining_records",
                dict(
                    owner=right,
                    mineral_description=row.get("mineral") or "Hasil ekstraksi.",
                    rights_evidence_ids=docs if get("rights") == "DOCUMENTED" else [],
                    rights_status=get("rights"),
                    output_valuation=val,
                    costs=costs,
                    history=hist,
                    source_facts=lawful,
                ),
            )
        if mod == "RIK":
            rik_obj = dict(
                found_at=at,
                subject_id=sub,
                context=kind,
                context_description=row.get("discovery") or "Temuan yang dilaporkan.",
                heritage_suspected=get("heritage"),
                legal_right_status=get("rights"),
                legal_right_evidence_ids=docs if get("rights") == "DOCUMENTED" else [],
                legal_share_valuation=val,
                source_facts=lawful,
                evidence_ids=ev,
            )
            if row.get("land_ownership"):
                rik_obj["land_ownership"] = get("land_ownership")
            if row.get("identifiable_owner"):
                rik_obj["identifiable_owner"] = get("identifiable_owner")
            put("found_objects", rik_obj)
        if mod in ("IND", "TRD", "CORP"):
            st = "statement-" + key
            biz_obj = dict(
                subject_id=sub,
                activity="TRADE" if mod == "TRD" else kind,
                activity_description=row.get("label") or ("Badan usaha perusahaan." if mod == "CORP" else "Kegiatan badan usaha."),
                segments=[],
                statement_id=st,
                source_facts=lawful,
                evidence_ids=ev,
                asset_rights=right,
            )
            if mod == "CORP":
                biz_obj["entity_kind"] = "CORPORATE"
                if row.get("legal_form"):
                    biz_obj["corporate_legal_form"] = row["legal_form"]
                if row.get("entity_zakat_settled"):
                    settled_raw = row["entity_zakat_settled"]
                    biz_obj["entity_zakat_settled"] = "FALSE" if settled_raw == "PLANNED" else settled_raw
                if row.get("tax_deductible"):
                    biz_obj["corporate_tax_deductible"] = row["tax_deductible"]
            put("businesses", biz_obj)
            cycle_val = row.get("cycle") or (f"{day.year}-12-31" if mod == "CORP" else None)
            default_due = iso(cycle_val) if (mod == "CORP" and cycle_val) else None
            due_val = iso(row["due"]) if row.get("due") else default_due
            debt = num("debt")
            tax_val = num("tax_payable") if mod == "CORP" else None
            lt_val = num("long_term_current_portion") if mod == "CORP" else None
            adv_val = num("customer_advances") if mod == "CORP" else None
            extra_liabs = [
                ("TAX_PAYABLE", "tax", tax_val),
                ("LONG_TERM_CURRENT_PORTION", "ltc", lt_val),
                ("CUSTOMER_ADVANCE", "adv", adv_val),
            ]
            has_extra_liab = any(v_x is not None and Decimal(v_x) > 0 for _, _, v_x in extra_liabs)
            if debt is None and not has_extra_liab:
                liab_decl = "UNKNOWN"
            elif (debt in (None, "0")) and not has_extra_liab:
                liab_decl = "NONE"
            else:
                liab_decl = "LISTED"
            liabs = dict(declaration=liab_decl, items=[])
            if debt is not None and Decimal(debt) > 0:
                liabs["items"].append(
                    dict(
                        debt_id="debt-" + key,
                        kind="BUSINESS_CURRENT",
                        amount=cash(debt),
                        due_at=due_val,
                        evidence_ids=ev,
                    )
                )
            for l_kind, l_tag, l_amt in extra_liabs:
                if l_amt is not None and Decimal(l_amt) > 0:
                    liabs["items"].append(
                        dict(
                            debt_id=f"debt-{l_tag}-{key}",
                            kind=l_kind,
                            amount=cash(l_amt),
                            due_at=due_val,
                            evidence_ids=ev,
                        )
                    )
            bmode = get("balance_mode", "TOTAL")
            comps = []
            comp_specs = [
                ("inventory", "INVENTORY", "NOT_APPLICABLE"),
                ("operating_cash", "CASH", "NOT_APPLICABLE"),
                ("receivables", "RECEIVABLE", "COLLECTABLE"),
                ("short_term_investments", "SHORT_TERM_INVESTMENT", "NOT_APPLICABLE"),
                ("non_halal_income", "NON_HALAL_INTEREST", "NOT_APPLICABLE"),
                ("fixed_operational", "FIXED_OPERATIONAL", "NOT_APPLICABLE"),
                ("doubtful_receivables", "RECEIVABLE", "UNCERTAIN"),
                ("excluded_assets", "DAMAGED_INVENTORY", "NOT_APPLICABLE"),
                ("raw_materials", "INVENTORY", "NOT_APPLICABLE"),
                ("finished_goods", "INVENTORY", "NOT_APPLICABLE"),
            ]
            total_aux_keys = {"non_halal_income", "fixed_operational", "doubtful_receivables", "excluded_assets"}
            for c_idx, (c_key, c_kind, c_coll) in enumerate(comp_specs, 1):
                if bmode != "COMPONENTS" and not (mod == "CORP" and c_key in total_aux_keys):
                    continue
                cv = num(c_key)
                if cv is not None:
                    comps.append(
                        {
                            "component_id": f"comp-{key}-{c_idx}",
                            "asset_id": None,
                            "kind": c_kind,
                            "amount": cash(cv),
                            "valuation_at": at,
                            "collectability": c_coll,
                        }
                    )
            is_corp_profit = mod == "CORP" and kind == "CORPORATE_SERVICE_PROFIT"
            profit_liabs = (
                dict(declaration="LISTED", items=[x for x in liabs["items"] if x["kind"] == "TAX_PAYABLE"])
                if is_corp_profit and any(x["kind"] == "TAX_PAYABLE" for x in liabs["items"])
                else dict(declaration="NONE", items=[])
            )
            stmt_obj = dict(
                statement_id=st,
                subject_id=sub,
                at=at,
                mode="TOTAL" if is_corp_profit else ("COMPONENTS" if bmode == "COMPONENTS" else "TOTAL"),
                current_asset_total=None if (bmode == "COMPONENTS" or is_corp_profit) else cash(v),
                components=comps if not is_corp_profit else [],
                current_liabilities=profit_liabs if is_corp_profit else liabs,
                net_profit_before_tax=cash(num("net_profit")) if is_corp_profit else None,
                net_profit_definition=(row.get("profit_definition") or "Laba bersih komersial sebelum pajak") if is_corp_profit else None,
                normal_operating_cycle_end=cycle_val,
                history=hist,
                evidence_ids=ev,
            )
            if mod == "CORP":
                cal_b = get("calendar_basis", "UNKNOWN")
                if cal_b in {"HIJRI", "GREGORIAN", "UNKNOWN"}:
                    stmt_obj["calendar_basis"] = cal_b
            c.setdefault("statements", []).append(stmt_obj)
        if mod == "FIT":
            dep_str = num("dependents")
            n = int(dep_str) if dep_str is not None else -1
            if not 0 <= n <= 100:
                invalid("Isi jumlah tanggungan antara 0 dan 100.")
            req_unit = get("unit", "UNKNOWN")
            if req_unit == "UNKNOWN":
                invalid("Pilih satuan zakat fitrah yang diinginkan (beras kg, liter, atau uang).")
            persons = [
                dict(
                    person_id=sid,
                    muslim_status=get_subject(c),
                    birth_event=get("birth"),
                    birth_at=None,
                    death_event=get("death"),
                    death_at=None,
                    supporter_subject_id=sid,
                    financial_independence="TRUE",
                    relationship_to_supporter="SELF",
                    evidence_ids=ev,
                )
            ]
            for j in range(n):
                persons.append(
                    dict(
                        person_id="dep-" + str(j),
                        muslim_status="TRUE",
                        birth_event="BEFORE_RAMADAN",
                        birth_at=None,
                        death_event="NONE",
                        death_at=None,
                        supporter_subject_id=sid,
                        financial_independence="FALSE",
                        support_observations=ev,
                        relationship_to_supporter="OTHER",
                        evidence_ids=ev,
                    )
                )
            req = dict(
                payer_subject_id=sid,
                persons=persons,
                available_resources=cash(None),
                essential_needs=cash(None),
                needs_description="Kebutuhan pokok keluarga.",
                requested_unit=req_unit,
                food_kind="Beras",
                local_cutoff_record_id=None,
                local_tariff_record_id=None,
                local_food_price_record_id=None,
                available_staple=q(num("stock"), "KG_FOOD"),
                necessary_staple=q(num("needs"), "KG_FOOD"),
            )
            if row.get("surplus_declared"):
                req["surplus_declared"] = row["surplus_declared"]
            if row.get("cutoff") and eff_doc_id:
                req["local_cutoff_evidence_id"] = eff_doc_id
            if row.get("cutoff"):
                req["local_cutoff_at"] = row["cutoff"] + ":00+07:00"
            if row.get("local_tariff_region_code"):
                req["local_tariff_region_code"] = row["local_tariff_region_code"]
            put("fitrah_requests", req)
        if mod in ("MON", "INC", "LIV", "AGR", "MET"):
            if mod == "MON":
                if get("owner") in {"CUSTODY", "BORROWED"}:
                    group = "CUSTODY-" + key
                elif kind in {"SHARE", "SUKUK", "MUTUAL_FUND"}:
                    group = "SEC-" + key
                else:
                    group = "MON"
            elif mod in ("MET", "LIV"):
                group = kind if get("purpose") != "RESALE" else ("RESALE-" + key)
            elif mod == "AGR":
                group = get("group", key)
            else:
                group = mod
            groups[mod, sub, group].append((key, row))
        if get("link", "NONE") != "NONE":
            if not row.get("target"):
                invalid(f"Pilih catatan yang terkait dengan kartu {i} atau hapus hubungannya.")
            target = int(row["target"])
            if target < 1 or target > len(rows) or target == i:
                invalid("Pilih entri lain yang valid untuk hubungan aset.")
            from_id, to_id = "item-" + str(target), key
            if row["link"] == "INTERNAL_TRANSFER" and mod == "MON" and rows[target - 1]["module"] == "INC":
                from_id, to_id = key, "item-" + str(target)
            c.setdefault("event_links", []).append(
                dict(
                    link_id="link-" + key,
                    from_id=from_id,
                    to_id=to_id,
                    kind=row["link"],
                    at=at,
                    amount=None,
                    evidence_ids=ev,
                )
            )
    for (mod, sub, group), members in groups.items():
        ids = [x for x, r in members]
        scope = "scope-" + ids[0]
        c.setdefault("completeness_declarations", []).append(
            dict(
                scope_id=scope,
                subject_id=sub,
                domain_hint=mod,
                period=period,
                all_relevant_items_declared="TRUE"
                if all(r.get("complete") == "TRUE" for _, r in members)
                else "UNKNOWN",
                basis="SELF_REPORT",
                evidence_ids=ev,
                member_entity_ids=ids,
            )
        )
        if mod == "MON":
            for key, row in members:
                if not all(row.get(k) for k in ["minimum", "peak", "since"]):
                    continue
                frm = iso(row["since"])
                ref = next((e["evidence_id"] for e in c["evidence"] if e["evidence_id"] in {"ref-" + key, "declared-" + key}), ev[0])
                asset = next(x for x in c["assets"] if x["asset_id"] == key)
                asset["history"]["interval_minima"] = [
                    {
                        "interval_id": "interval-" + key,
                        "from": frm,
                        "to": at,
                        "scope_id": scope,
                        "member_asset_ids": ids,
                        "minimum_balance": q(num("minimum"), "IDR"),
                        "balance_coverage": "COMPLETE_INTERVAL",
                        "maximum_threshold_record_id": "peak-" + key,
                        "boundary_convention": "CLOSED_OPEN",
                        "evidence_ids": [ref],
                        "description": "Minimum seluruh kelompok berdasarkan bukti.",
                    }
                ]
                c.setdefault("market_interval_observations", []).append(
                    {
                        "observation_id": "peak-" + key,
                        "from": frm,
                        "to": at,
                        "maximum_gold_price": num("peak"),
                        "unit": "IDR_PER_G_GOLD",
                        "jurisdiction_id": "ID",
                        "evidence_id": ref,
                    }
                )
    if personal_debts_by_sub:
        c["personal_debts"] = [
            {"subject_id": s_id, "debts": {"declaration": "LISTED", "items": debt_items}}
            for s_id, debt_items in personal_debts_by_sub.items()
        ]
    validate_case(c)
    return c


def get_subject(case):
    return case["subjects"][0]["muslim_status"]


MASTER_CASE_TEMPLATE = {
    "date": "2026-12-14",
    "muslim": "TRUE",
    "age": "ADULT",
    "profile": PROFILE,
    "items": [
        {
            "module": "INC",
            "label": "Gaji bulanan Desember 2026",
            "kind": "SALARY",
            "amount": "10000000",
            "receipt_status": "RECEIVED",
            "month": "2026-12",
            "received": "2026-12-14",
            "lawful": "LAWFUL",
            "complete": "TRUE",
        },
        {
            "module": "INC",
            "label": "Bonus tahunan (rencana / belum cair)",
            "kind": "BONUS",
            "amount": "30000000",
            "receipt_status": "EXPECTED",
            "month": "2026-12",
            "received": "2026-12-28",
            "lawful": "LAWFUL",
            "complete": "TRUE",
        },
        {
            "module": "INC",
            "label": "Transfer antar rekening milik sendiri",
            "kind": "INTERNAL_TRANSFER",
            "amount": "25000000",
            "receipt_status": "RECEIVED",
            "month": "2026-12",
            "received": "2026-12-10",
            "lawful": "LAWFUL",
            "complete": "TRUE",
            "link": "INTERNAL_TRANSFER",
            "target": "4",
        },
        {
            "module": "MON",
            "label": "Tabungan utama (sebagian dari gaji)",
            "kind": "BANK_BALANCE",
            "amount": "150000000",
            "owner": "OWN",
            "owner_scope": "PRIMARY",
            "share_fraction": "1",
            "lawful": "LAWFUL",
            "continuous": "UNKNOWN",
            "complete": "TRUE",
            "price": "1500000",
            "document": "Mutasi rekening & harga acuan Antam 14 Des 2026",
            "link": "FROM_INCOME",
            "target": "1",
        },
        {
            "module": "MON",
            "label": "Dana titipan amanah milik orang lain",
            "kind": "CASH",
            "amount": "20000000",
            "owner": "CUSTODY",
            "owner_scope": "PRIMARY",
            "lawful": "LAWFUL",
            "continuous": "UNKNOWN",
            "complete": "TRUE",
        },
        {
            "module": "MET",
            "label": "Emas simpanan pribadi (60 g)",
            "kind": "GOLD",
            "amount": "60",
            "purity": "1",
            "purpose": "SAVING",
            "owner": "OWN",
            "owner_scope": "PRIMARY",
            "share_fraction": "1",
            "lawful": "LAWFUL",
            "held": "2025-01-01",
            "continuous": "TRUE",
            "complete": "TRUE",
            "document": "Nota emas simpanan 2025",
        },
        {
            "module": "MET",
            "label": "Emas batangan tujuan dijual kembali (40 g)",
            "kind": "GOLD",
            "amount": "40",
            "purity": "1",
            "purpose": "RESALE",
            "owner": "OWN",
            "owner_scope": "PRIMARY",
            "share_fraction": "1",
            "lawful": "LAWFUL",
            "held": "2025-01-01",
            "continuous": "TRUE",
            "complete": "TRUE",
            "document": "Nota stok emas untuk jual kembali",
        },
        {
            "module": "MON",
            "label": "Saham investasi jangka panjang (Rp50 jt)",
            "kind": "SHARE",
            "amount": "50000000",
            "owner": "OWN",
            "owner_scope": "PRIMARY",
            "share_fraction": "1",
            "lawful": "LAWFUL",
            "held": "2025-01-01",
            "continuous": "TRUE",
            "complete": "TRUE",
            "price": "1500000",
            "intent": "LONG_TERM",
            "sector": "INDUSTRY",
            "issuer": "UNKNOWN",
            "issuerId": "EMITEN_A",
            "shares": "50000",
            "proof_issuer": "Emiten contoh",
            "proof_date": "2026-12-14",
            "proof_locator": "Laporan portofolio efek, bagian status dan sektor",
            "document": "Harga emas 14 Des 2026",
        },
    ],
}
