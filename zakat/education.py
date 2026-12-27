"""Dynamic, source-grounded Zakat Knowledge Center content derived from KB registries."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from .kb import FITRAH_TARIFFS, LIVESTOCK, METHODS, PARAMETERS, PASSAGES, SOURCES


def _dec(params: dict[str, Any], pid: str) -> Decimal:
    return Decimal(str(params[pid]["value_decimal"]))


def _fmt_num(val: Decimal | int | str) -> str:
    d = Decimal(str(val))
    s = format(d, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    whole, *frac = s.split(".")
    neg = whole.startswith("-")
    digits = whole[1:] if neg else whole
    grouped = f"{int(digits):,}".replace(",", ".")
    out = ("-" if neg else "") + grouped
    if frac:
        out += "," + frac[0]
    return out


def _idr(val: Decimal | int | str) -> str:
    return "Rp" + _fmt_num(val)


def _pct(params: dict[str, Any], pid: str) -> str:
    return _fmt_num(_dec(params, pid) * Decimal("100")) + "%"


def _p_val(params: dict[str, Any], pid: str) -> str:
    row = params[pid]
    unit = row.get("unit")
    val = row.get("value_decimal")
    if val is None:
        return row.get("source_original_unit_label") or row.get("name_id") or pid
    d = Decimal(str(val))
    if unit == "IDR":
        return _idr(d)
    if unit == "ONE":
        return _fmt_num(d * Decimal("100")) + "%"
    unit_map = {
        "GRAM": "gram",
        "KILOGRAM": "kg",
        "LITRE": "liter",
        "HEAD": "ekor",
        "HIJRI_CALENDAR_MONTH": "bulan Hijriah",
    }
    return f"{_fmt_num(d)} {unit_map.get(unit or '', unit or '')}".strip()


def _resolve_sources(
    source_ids: list[str],
    passage_ids: list[str],
    sources: dict[str, Any],
    passages: dict[str, Any],
) -> dict[str, Any]:
    src_items = []
    for sid in source_ids:
        if sid not in sources:
            raise KeyError(f"Unknown source_id in education registry: {sid}")
        s = sources[sid]
        src_items.append(
            {
                "source_id": sid,
                "title": s.get("title") or sid,
                "publisher": s.get("publisher") or "",
                "locator": s.get("locator") or "",
                "url": s.get("url") or "",
                "source_type": s.get("source_type") or "",
            }
        )
    pas_items = []
    for pid in passage_ids:
        if pid not in passages:
            raise KeyError(f"Unknown passage_id in education registry: {pid}")
        p = passages[pid]
        pas_items.append(
            {
                "passage_id": pid,
                "source_id": p["source_id"],
                "locator": p["locator"],
                "summary": p["summary"],
            }
        )
    return {"sources": src_items, "passages": pas_items}


def _live_params(params: dict[str, Any], pids: list[str]) -> list[dict[str, Any]]:
    out = []
    for pid in pids:
        if pid not in params:
            raise KeyError(f"Unknown parameter_id in education registry: {pid}")
        p = params[pid]
        out.append(
            {
                "parameter_id": pid,
                "name": p.get("name_id") or pid,
                "display_value": _p_val(params, pid),
                "effective_from": p.get("valid_from_inclusive"),
                "effective_to": p.get("valid_to_exclusive"),
                "state": p.get("activation_state"),
                "locator": p.get("source_locator"),
            }
        )
    return out


def _herd_summary(livestock: list[dict[str, Any]], species: str) -> list[dict[str, Any]]:
    rows = []
    for b in livestock:
        if b.get("species") != species:
            continue
        mn = b.get("minimum_inclusive")
        mx = b.get("maximum_inclusive")
        rng = f"{mn}–{mx} ekor" if mx is not None else f">= {mn} ekor"
        rows.append(
            {
                "band_id": b["band_id"],
                "range": rng,
                "due_text": b.get("source_text") or "",
                "locator": b.get("source_locator") or b.get("table_version") or "",
            }
        )
    return rows


NATURE_META = {
    "KETETAPAN_SYARI": {
        "label": "Ketetapan Syar'i Tetap",
        "description": "Ketentuan dasar dari Al-Qur'an, hadis sahih, atau ijma' ulama yang tidak berubah per tahun.",
    },
    "PARAMETER_PERIODE": {
        "label": "Parameter Otoritas Berperiode",
        "description": "Angka nominal yang ditetapkan otoritas (seperti SK Ketua BAZNAS) untuk periode/tahun berjalan.",
    },
    "PARAMETER_WILAYAH": {
        "label": "Parameter Wilayah & Harga Pasar",
        "description": "Nilai konversi yang bergantung pada harga komoditas atau ketetapan otoritas daerah setempat.",
    },
    "OPINI_ALTERNATIF": {
        "label": "Perbedaan Pendapat Fikih",
        "description": "Pendapat ulama atau fatwa alternatif yang diakui tetapi tidak dicampur ke hasil utama.",
    },
}


def build_education(
    params: dict[str, Any] = PARAMETERS,
    livestock: list[dict[str, Any]] = LIVESTOCK,
    sources: dict[str, Any] = SOURCES,
    passages: dict[str, Any] = PASSAGES,
    methods: dict[str, Any] = METHODS,
) -> dict[str, Any]:
    gold_g = _p_val(params, "P01")
    silver_g = _p_val(params, "P02")
    rate_maal = _pct(params, "P03")
    paddy_nisab = _p_val(params, "P09")
    rate_rain = _pct(params, "P10")
    rate_irrig = _pct(params, "P11")
    inc_annual = _p_val(params, "P25")
    inc_monthly = _p_val(params, "P26")
    inc_rate = _pct(params, "P24")
    inc_hist_m = _p_val(params, "P43")
    inc_hist_y = _p_val(params, "P42")
    corp_nisab_g = _p_val(params, "P46")
    corp_rate = _pct(params, "P47")
    regional_fitrah_note = "; ".join(
        f"{t['label']}: {_idr(t['cash_per_person_idr'])}/jiwa"
        for t in FITRAH_TARIFFS
        if t.get("enabled")
    )
    rikaz_rate = _pct(params, "P27")
    fitrah_kg = _p_val(params, "P28")
    fitrah_l = _p_val(params, "P29")
    fitrah_idr = _p_val(params, "P30")
    fitrah_alt_kg = _p_val(params, "P37")
    haul_str = _p_val(params, "P31")
    creative_rate = _pct(params, "P36")
    camel_min = _p_val(params, "P12")
    cattle_min = _p_val(params, "P13")
    horse_min = _p_val(params, "P14")
    goat_min = _p_val(params, "P15")

    sim_gold_price = Decimal("1500000")
    sim_85g = _dec(params, "P01") * sim_gold_price
    sim_150m_zakat = Decimal("150000000") * _dec(params, "P06")
    sim_130m_zakat = Decimal("130000000") * _dec(params, "P06")
    sim_10m_zakat = Decimal("10000000") * _dec(params, "P24")
    sim_8m_zakat = Decimal("8000000") * _dec(params, "P24")
    sim_trade_net = Decimal("200000000")
    sim_trade_zakat = sim_trade_net * _dec(params, "P08")
    sim_agri_kg = Decimal("1000")
    sim_agri_rain = sim_agri_kg * _dec(params, "P10")
    sim_agri_irrig = sim_agri_kg * _dec(params, "P11")
    sim_rikaz_zakat = Decimal("50000000") * _dec(params, "P27")

    concepts_raw = [
        dict(
            id="apa-itu-zakat",
            question="Apa itu zakat?",
            nature="KETETAPAN_SYARI",
            short_answer="Zakat adalah bagian harta atau jiwa tertentu yang wajib dikeluarkan oleh Muslim yang memenuhi syarat kepada golongan penerima (mustahik).",
            definition="Menurut UU No. 23 Tahun 2011 dan PMA 52/2014, zakat adalah harta yang wajib dikeluarkan seorang Muslim atau badan usaha untuk diberikan kepada yang berhak sesuai syariat Islam, dengan landasan QS. At-Taubah [9]:103 dan penetapan delapan golongan penerima pada QS. At-Taubah [9]:60.",
            example="Seseorang yang memiliki tabungan bersih Rp150 juta dan sudah memenuhi syarat nisab serta haul wajib mengeluarkan " + _pct(params, "P06") + " = " + _idr(sim_150m_zakat) + " untuk mustahik.",
            exceptions="Zakat berbeda dengan infak atau sedekah sukarela karena memiliki objek harta, ambang batas (nisab), waktu/siklus, dan kadar yang ditetapkan syariat. Aplikasi Mizan memfokuskan penilaian pada kewajiban muzaki dan tidak memvalidasi penyaluran ke mustahik.",
            parameter_ids=["P01", "P03"],
            source_ids=["S01", "S02", "S20", "SRC_QURAN"],
            passage_ids=["SRC_UU_23_P1", "SRC_Q_9_103", "SRC_Q_9_60"],
        ),
        dict(
            id="beda-fitrah-maal",
            question="Apa perbedaan zakat fitrah dan zakat maal?",
            nature="KETETAPAN_SYARI",
            short_answer="Zakat fitrah dikenakan atas setiap jiwa Muslim pada bulan Ramadan hingga sebelum salat Id, sedangkan zakat maal dikenakan atas harta kekayaan yang memenuhi syarat tertentu.",
            definition="UU No. 23 Tahun 2011 Pasal 4 memisahkan zakat fitrah (berobjek jiwa orang hidup dengan kadar makanan pokok per jiwa) dari zakat maal (berobjek harta seperti emas, uang, perniagaan, pertanian, peternakan, penghasilan, dan rikaz).",
            example=f"Satu keluarga berisi 3 jiwa menunaikan zakat fitrah 3 × {fitrah_kg} = 7,5 kg beras (atau uang setara sesuai wilayah/ketentuan seperti acuan BAZNAS RI {fitrah_idr}/jiwa). Sementara itu, tabungannya dinilai terpisah sebagai zakat maal.",
            exceptions=f"Pada zakat fitrah terdapat perbedaan standar berat beras: PMA 52/2014 memakai {fitrah_kg} atau {fitrah_l} per jiwa, sedangkan Fatwa MUI No. 65 Tahun 2022 menyebut {fitrah_alt_kg} beras per jiwa.",
            parameter_ids=["P28", "P29", "P30", "P37"],
            source_ids=["S01", "S02", "S21", "S40"],
            passage_ids=["INV_FIT01_S02", "INV_FIT03_S02", "SRC_UU_23_P4"],
        ),
        dict(
            id="siapa-wajib-zakat",
            question="Siapa yang berkewajiban menunaikan zakat?",
            nature="KETETAPAN_SYARI",
            short_answer="Muslim yang memiliki harta memenuhi syarat kategori (atau menanggung jiwa untuk zakat fitrah), termasuk pemeriksaan pemilik tidak langsung/perwalian bila relevan.",
            definition="Berdasarkan UU No. 23 Tahun 2011 dan PMA 52/2014 Pasal 2, muzaki adalah orang atau badan usaha yang wajib menunaikan zakat. Untuk alur awam, Mizan memakai konteks standar pribadi Muslim dewasa yang dapat diubah pada pengaturan konteks lanjutan.",
            example="Pegawai Muslim berpenghasilan tetap di atas " + inc_monthly + "/bulan wajib menunaikan zakat penghasilan. Harta milik penuh anak di bawah umur tidak otomatis dianggap bebas zakat secara universal karena masih melibatkan peran wali pada kategori harta tertentu.",
            exceptions="Kepemilikan anak kecil/di bawah perwalian dan badan usaha kepemilikan campuran memiliki aturan tata kelola khusus dan tidak disamaratakan sebagai satu syarat baligh universal di semua kategori.",
            parameter_ids=["P26"],
            source_ids=["S01", "S02", "KA_BALIGH", "KA_GUARDIAN"],
            passage_ids=["SRC_UU_23_P1", "SRC_PMA52_P2"],
        ),
        dict(
            id="apa-itu-muzaki",
            question="Apa itu muzaki?",
            nature="KETETAPAN_SYARI",
            short_answer="Muzaki adalah orang atau badan usaha yang berkewajiban menunaikan zakat atas jiwa (fitrah) atau hartanya (maal).",
            definition="UU No. 23 Tahun 2011 Pasal 1 angka 5 mendefinisikan muzaki sebagai seorang Muslim atau badan usaha yang berkewajiban menunaikan zakat. Lawannya adalah mustahik, yakni orang yang berhak menerima zakat sesuai QS. At-Taubah [9]:60.",
            example="Ketika seorang individu menghitung zakat atas gaji, tabungan, dan emasnya, orang tersebut berstatus sebagai calon/subjek muzaki.",
            exceptions="Status kepemilikan menentukan siapa muzaki sebenarnya: dana titipan milik orang lain bukan milik penuh pemegang rekening, sehingga tidak membebankan zakat atas pemegang titipan tersebut.",
            parameter_ids=[],
            source_ids=["S01", "S02"],
            passage_ids=["SRC_UU_23_P1", "SRC_PMA52_P1"],
        ),
        dict(
            id="apa-itu-nisab",
            question="Apa itu nisab?",
            nature="KETETAPAN_SYARI",
            short_answer="Nisab adalah batas minimum jumlah atau nilai harta yang harus dicapai agar kewajiban zakat maal dapat berlaku.",
            definition="PMA 52/2014 menetapkan nisab sebagai batas minimal harta wajib zakat. Setiap jenis harta memiliki ukuran nisab sendiri — tidak ada satu angka nisab tunggal untuk seluruh kategori zakat.",
            example=f"Nisab emas & tabungan setara {gold_g}, perak {silver_g}, hasil pertanian {paddy_nisab}, kambing/domba minimal {goat_min}, dan penghasilan tahun 2026 menurut SK BAZNAS 15/2026 sebesar {inc_monthly}/bulan ({inc_annual}/tahun).",
            exceptions="Zakat fitrah dan harta temuan rikaz tidak mensyaratkan nisab harta simpanan. Untuk kategori bernisab setara emas, konversi ke Rupiah memerlukan harga emas acuan pada tanggal penilaian.",
            parameter_ids=["P01", "P02", "P09", "P15", "P25", "P26"],
            source_ids=["S02", "KA_SK15_2026"],
            passage_ids=["SRC_PMA52_P1", "SRC_PMA52_P4", "INV_AGR02_S02"],
        ),
        dict(
            id="apa-itu-haul",
            question="Apa itu haul?",
            nature="KETETAPAN_SYARI",
            short_answer=f"Haul adalah masa kepemilikan penuh harta selama {haul_str} penuh sambil memenuhi ambang batas nisab.",
            definition=f"PMA 52/2014 Pasal 1 angka 7 mendefinisikan haul sebagai batasan waktu {haul_str} (qamariyah) kepemilikan harta yang wajib dikeluarkan zakatnya. Selama periode itu, kesinambungan saldo di atas nisab menjadi syarat penilaian pada standar ketat.",
            example="Tabungan Rp150 juta yang selalu bertahan di atas nilai 85 gram emas sejak 1 Muharam hingga 1 Muharam tahun berikutnya sudah memenuhi haul.",
            exceptions="Jika saldo turun di bawah nisab sebelum genap 12 bulan Hijriah, kebijakan ketat Mizan menunda haul hingga dimulai periode baru; sebagian pendapat BAZNAS mencatat haul baru dapat dihitung ulang setelah pemulihan saldo, yang tetap dicatat secara eksplisit.",
            parameter_ids=["P31", "P05"],
            source_ids=["S02", "S47", "S62"],
            passage_ids=["SRC_PMA52_P1", "SRC_PMA52_P2"],
        ),
        dict(
            id="hijriah-vs-masehi",
            question="Apa perbedaan satu tahun Hijriah dan Masehi?",
            nature="KETETAPAN_SYARI",
            short_answer="Satu tahun Hijriah (12 bulan qamariyah) sekitar 354–355 hari, sekitar 10–11 hari lebih pendek daripada tahun Masehi (365–366 hari).",
            definition=f"PMA 52/2014 menggunakan {haul_str} untuk haul zakat harta. Karena selisih 10–11 hari setiap tahun, jatuh tempo haul zakat pada kalender Masehi maju lebih awal setiap tahunnya.",
            example="Harta yang dimiliki sejak 1 Januari 2025 genap 12 bulan Hijriah sekitar 10–11 hari sebelum 1 Januari 2026, sehingga pada tanggal 21 Desember 2025 haul kalender Hijriah sudah tercapai.",
            exceptions=f"Pada keputusan khusus pelaku ekonomi kreatif digital (Ijtima Ulama VIII No. 04/2024) yang memakai tahun buku Masehi/syamsiyah, kadar zakat yang disebut adalah {creative_rate} (sebagai kompensasi selisih jumlah hari terhadap tahun qamariyah).",
            parameter_ids=["P31", "P36"],
            source_ids=["S02", "S44", "S62"],
            passage_ids=["SRC_PMA52_P1", "SRC_MUI_DIGITAL_SCOPE"],
        ),
        dict(
            id="kepemilikan-penuh",
            question="Apa yang dimaksud dengan kepemilikan penuh?",
            nature="KETETAPAN_SYARI",
            short_answer="Harta benar-benar menjadi hak milik pribadi muzaki secara sah, berada dalam penguasaan penuh, dan bukan titipan, pinjaman utang, atau harta sengketa.",
            definition="PMA 52/2014 Pasal 2 ayat (2) huruf a mensyaratkan milik penuh (al-milk at-tam). Fatwa MUI No. 67 Tahun 2022 mempertegas bahwa harta harus dapat dikuasai dan ditransaksikan secara sah; harta yang digadaikan atau berada dalam sengketa memerlukan pemeriksaan status penguasaan.",
            example="Rekening berisi Rp150 juta yang mencakup Rp20 juta titipan teman hanya menyisakan Rp130 juta milik penuh pemegang rekening sebagai dasar penilaian pribadi.",
            exceptions="Kepemilikan bersama (syirkah/joint ownership) hanya memperhitungkan porsi hak masing-masing pemilik, bukan seluruh nilai aset seolah-olah milik tunggal tanpa kesepakatan entitas usaha.",
            parameter_ids=["P05"],
            source_ids=["S02", "S41", "S48"],
            passage_ids=["SRC_PMA52_P2", "SRC_MUI67_PERTIMBANGAN"],
        ),
        dict(
            id="apakah-semua-harta-wajib",
            question="Apakah seluruh harta wajib dizakati?",
            nature="KETETAPAN_SYARI",
            short_answer="Tidak. Hanya harta milik penuh yang halal, termasuk objek kategori zakat, bukan aset tetap pemakaian rutin/operasional, dan memenuhi syarat nisab serta waktu.",
            definition="UU No. 23 Tahun 2011, PMA 52/2014, dan Fatwa MUI No. 13 Tahun 2011 membatasi zakat pada harta halal yang produktif/berkembang atau termasuk objek zakat spesifik. Rumah tinggal, kendaraan pribadi, dan mesin pabrik tetap tidak masuk basis kekayaan bersih zakat perniagaan.",
            example="Seorang pemilik toko memiliki barang dagangan Rp150 juta dan mesin kasir/rak tetap Rp120 juta. Hanya aktiva lancar dagangan (bukan aset tetap operasional Rp120 juta) yang masuk dasar perhitungan zakat perniagaan.",
            exceptions="Perhiasan emas yang dipakai wajar sehari-hari sesuai kebiasaan ('urf) tidak otomatis wajib dizakati menurut praktik PMA 52/2014 dan jumhur, namun perhiasan simpanan atau investasi tetap masuk perhitungan emas.",
            parameter_ids=["P01", "P07"],
            source_ids=["S01", "S02", "S17", "S63"],
            passage_ids=["SRC_PMA52_P2", "SRC_PMA52_P3"],
        ),
        dict(
            id="apakah-semua-kadar-25",
            question="Apakah semua jenis zakat memiliki kadar 2,5%?",
            nature="KETETAPAN_SYARI",
            short_answer=f"Tidak. Kadar {rate_maal} berlaku untuk emas, tabungan, perniagaan, saham, perikanan, tambang, industri, dan penghasilan, tetapi kategori lain memiliki kadar berbeda.",
            definition="Kadar zakat ditetapkan per kategori berdasarkan hadis sahih dan PMA 52/2014/PMA 69/2015: pertanian memakai tarif " + rate_rain + " atau " + rate_irrig + ", rikaz sebesar " + rikaz_rate + ", peternakan gembala mengikuti paket ekor hewan, dan zakat fitrah ditetapkan per jiwa.",
            example=f"Temuan rikaz Rp50 juta dikenai {rikaz_rate} = {_idr(sim_rikaz_zakat)}. Panen padi 1.000 kg tadah hujan dikenai {rate_rain} = {_fmt_num(sim_agri_rain)} kg, sedangkan irigasi berbiaya dikenai {rate_irrig} = {_fmt_num(sim_agri_irrig)} kg.",
            exceptions=f"Untuk pembukuan syamsiyah pada kategori ekonomi kreatif digital (Ijtima Ulama VIII), disebut kadar {creative_rate}.",
            parameter_ids=["P03", "P10", "P11", "P27", "P28", "P36"],
            source_ids=["S02", "S03", "S23", "S25", "S44"],
            passage_ids=["INV_AGR03_S23", "SRC_PMA69_LAMP", "SRC_PMA52_P3"],
        ),
        dict(
            id="apakah-semua-perlu-haul",
            question="Apakah semua jenis zakat membutuhkan haul?",
            nature="KETETAPAN_SYARI",
            short_answer=f"Tidak. Haul {haul_str} disyaratkan pada harta simpanan dan usaha berjalan, tetapi tidak disyaratkan pada penghasilan saat diterima, pertanian, perikanan tangkap, rikaz, dan fitrah.",
            definition="PMA 52/2014 Pasal 2 ayat (3) mengecualikan kategori pertanian, perkebunan dan kehutanan, perikanan, pendapatan dan jasa, serta rikaz dari syarat haul satu tahun penuh.",
            example=f"Jika gaji bersih/bruto Anda bulan ini Rp10 juta (sudah mencapai nisab bulanan {inc_monthly}), zakat {inc_rate} sebesar {_idr(sim_10m_zakat)} dapat dinilai langsung tanpa menunggu tahun depan.",
            exceptions="Emas batangan, tabungan bank, barang dagangan niaga, ternak gembala, dan pertambangan tetap memeriksa masa kepemilikan penuh sebelum ditetapkan wajib.",
            parameter_ids=["P31", "P26", "P09", "P27"],
            source_ids=["S02", "S04", "KA_SK15_2026"],
            passage_ids=["SRC_PMA52_P2", "INV_AGR01_S02", "SRC_SK15_2026_DIKTUM"],
        ),
        dict(
            id="pengaruh-utang",
            question="Bagaimana utang memengaruhi perhitungan zakat?",
            nature="OPINI_ALTERNATIF",
            short_answer="Dalam usaha niaga dan industri, utang jangka pendek/jatuh tempo yang berhubungan dengan usaha mengurangi aktiva lancar; utang pribadi di luar usaha memiliki ketentuan lebih terbatas.",
            definition="PMA 52/2014 Pasal 11–13 dan 23–25 merumuskan dasar zakat perniagaan dan industri sebagai aktiva lancar dikurangi kewajiban jangka pendek usaha. Untuk uang tunai/emas pribadi atau pinjaman utang baru, dana pinjaman tidak dihitung sebagai harta milik penuh tanpa kewajiban mengembalikannya.",
            example=f"Toko memiliki barang dagangan Rp150 juta + kas Rp60 juta + piutang lancar Rp40 juta = Rp250 juta, dikurangi utang pemasok jatuh tempo Rp50 juta = {_idr(sim_trade_net)}, lalu zakat {rate_maal} = {_idr(sim_trade_zakat)}.",
            exceptions="Utang jangka panjang (misalnya cicilan properti 15 tahun ke depan) tidak memotong seluruh saldo simpanan saat ini secara otomatis; sistem memisahkan utang usaha jatuh tempo dari pengurang yang belum dapat dipastikan.",
            parameter_ids=["P07", "P08"],
            source_ids=["S02", "S51"],
            passage_ids=["SRC_PMA52_P3"],
        ),
        dict(
            id="penggabungan-harta",
            question="Apakah beberapa jenis harta dapat digabungkan?",
            nature="KETETAPAN_SYARI",
            short_answer="Hanya harta yang berada dalam kelompok ekonomi sejenis dan unit yang kompatibel sesuai aturan yang dapat digabungkan untuk dibandingkan dengan nisab.",
            definition="PMA 52/2014 membolehkan penggabungan antar komponen uang/simpanan dalam kelompok modal moneter sejenis, atau antara komponen emas sesuai aturan kelompoknya. Namun harta dengan kategori, unit, atau haul berbeda — seperti panen gabah, ternak kambing, gaji bulanan, dan stok toko — tetap dinilai dalam kelompok terpisah.",
            example="Dua rekening tabungan pribadi (Rp80 juta dan Rp70 juta) digabung menjadi Rp150 juta melawan nisab 85 g emas. Namun tabungan Rp150 juta tidak dijumlahkan dengan hasil panen 600 kg gabah.",
            exceptions="Saham trading dinilai terpisah dengan guard metode, sedangkan dana titipan orang lain dikecualikan sebelum penggabungan saldo.",
            parameter_ids=["P01", "P05", "P07", "P09"],
            source_ids=["S02", "S47"],
            passage_ids=["SRC_PMA52_P7"],
        ),
        dict(
            id="tabungan-dari-gaji",
            question="Apakah tabungan yang berasal dari penghasilan yang sudah dizakati tetap perlu dinilai?",
            nature="KETETAPAN_SYARI",
            short_answer="Ya. Zakat penghasilan dikenakan saat penghasilan diterima, sedangkan sisa yang mengendap di tabungan selama 1 tahun Hijriah di atas nisab dinilai kembali sebagai zakat tabungan.",
            definition="Keduanya menilai objek ekonomi yang berbeda waktunya: zakat penghasilan menilai arus masuk (income flow) per peristiwa/tahun berjalan, sementara zakat tabungan menilai akumulasi kekayaan mengendap (wealth stock) yang memenuhi nisab 85 gram emas dan haul 12 bulan Hijriah.",
            example="Jika gaji Rp10 juta/bulan sudah dizakati Rp250 ribu, lalu sisa gaji mengendap selama setahun hingga membentuk saldo Rp150 juta yang bertahan 12 bulan Hijriah penuh, saldo Rp150 juta tersebut tetap dinilai atas kepemilikan tabungan. Yang dilarang adalah mencatat saldo rekening yang sama dua kali pada hari yang sama.",
            exceptions="Transfer internal antar rekening pribadi Anda sendiri (misalnya memindahkan Rp20 juta dari Bank A ke Bank B) tidak menciptakan penghasilan baru dan tidak dihitung ganda.",
            parameter_ids=["P26", "P05", "P31"],
            source_ids=["S02", "S05", "S47", "S48"],
            passage_ids=["SRC_MUI3_KETENTUAN", "INV_GEN15_S47"],
        ),
        dict(
            id="kapan-zakat-ditunaikan",
            question="Kapan zakat harus ditunaikan?",
            nature="KETETAPAN_SYARI",
            short_answer="Bergantung pada jenis hartanya: saat diterima (penghasilan mencapai nisab bulanan), saat panen (pertanian), saat ditemukan (rikaz), menjelang Idulfitri (fitrah), atau saat genap haul.",
            definition="Setiap jenis zakat memiliki pemicu waktu kewajiban (timing trigger) masing-masing agar muzaki tidak menunda kewajiban yang sudah jatuh tempo maupun membayar wajib tanpa sebab untuk kategori berhaul.",
            example=f"Gaji bulan Desember 2026 sebesar Rp10 juta wajib dinilai segera karena sudah melampaui nisab bulanan {inc_monthly} tanpa perlu menunggu Januari tahun berikutnya; fitrah wajib pada akhir Ramadan sebelum salat Id; sementara simpanan menunggu genap {haul_str}.",
            exceptions=f"Penghasilan bulanan di bawah nisab bulanan tetap berpeluang wajib pada evaluasi akhir tahun jika total kumulatif 12 bulan mencapai {inc_annual}.",
            parameter_ids=["P26", "P25", "P31"],
            source_ids=["S02", "S21", "KA_SK15_2026"],
            passage_ids=["SRC_H_BKH_1509", "SRC_SK15_2026_DIKTUM"],
        ),
        dict(
            id="beda-belum-wajib-dan-belum-ditentukan",
            question="Apa perbedaan belum wajib zakat dan belum dapat ditentukan?",
            nature="KETETAPAN_SYARI",
            short_answer="Belum wajib berarti seluruh fakta sudah lengkap dan terbukti belum memenuhi syarat; belum dapat ditentukan berarti masih ada fakta penting yang kosong atau butuh telaah sehingga nilainya tidak boleh ditulis Rp0.",
            definition="Prinsip kehati-hatian sistem pakar Mizan memisahkan kondisi 'tidak/belum wajib' (NOT_ESTABLISHED — hasil 0 atau tidak dikenakan saat ini karena fakta lengkap menunjukkan di bawah nisab/belum haul) dari 'belum dapat ditentukan' (UNDETERMINED — mis. harga emas belum diisi, riwayat saldo sepanjang tahun kosong, atau tujuan kepemilikan tidak jelas).",
            example="Panen 600 kg gabah (di bawah nisab 653 kg) berstatus 'Belum wajib'. Sebaliknya, gaji Rp6 juta sebulan (di bawah nisab bulanan " + inc_monthly + ") sementara penghasilan setahun belum diketahui berstatus 'Belum dapat ditentukan' karena akumulasi tahunan masih bisa mencapai " + inc_annual + ".",
            exceptions="Satu kelompok harta yang masih menunggu fakta tambahan tidak memblokir kelompok harta lain yang sudah lengkap dan dapat dihitung nilainya.",
            parameter_ids=["P09", "P26", "P25"],
            source_ids=["S02", "KA_SK15_2026"],
            passage_ids=["INV_AGR02_S02", "SRC_MUI3_KETENTUAN"],
        ),
    ]

    concepts = []
    for c in concepts_raw:
        refs = _resolve_sources(c["source_ids"], c["passage_ids"], sources, passages)
        concepts.append(
            {
                **c,
                "nature_label": NATURE_META[c["nature"]]["label"],
                "parameters": _live_params(params, c["parameter_ids"]),
                "sources": refs["sources"],
                "passages": refs["passages"],
            }
        )

    categories_raw = [
        dict(
            id="fitrah",
            title="Zakat Fitrah",
            subtitle="Kewajiban per jiwa pada bulan Ramadan hingga sebelum salat Idulfitri",
            module="FIT",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat jiwa yang wajib ditunaikan setiap Muslim yang hidup pada akhir Ramadan dan memiliki kelebihan makanan pokok untuk malam dan hari Idulfitri bagi dirinya serta tanggungannya.",
            objek_termasuk=[
                "Diri sendiri (Muslim yang hidup saat terbenam matahari akhir Ramadan / menjumpai awal Syawal)",
                "Anggota keluarga/tanggungan yang nafkahnya menjadi kewajiban Anda",
                "Bayi yang lahir sebelum terbenam matahari akhir Ramadan",
            ],
            objek_terkecuali=[
                "Orang yang wafat sebelum terbenam matahari hari terakhir Ramadan",
                "Janin yang belum lahir hingga masuk malam Idulfitri",
                "Keluarga yang tidak memiliki kelebihan bahan pangan pokok untuk kebutuhan malam & hari Id",
            ],
            syarat_kewajiban=[
                "Beragama Islam",
                "Hidup pada sebagian bulan Ramadan dan awal Syawal (menjelang Idulfitri)",
                "Memiliki kelebihan kebutuhan pokok pada malam dan hari raya Idulfitri",
            ],
            nisab="Tidak ada nisab kekayaan tahunan; cukup memiliki surplus makanan pokok bagi diri dan tanggungan untuk malam serta hari raya Idulfitri.",
            haul_waktu="Tidak ada haul 12 bulan. Waktu wajib dimulai akhir Ramadan (atau ditunaikan sepanjang Ramadan) hingga sebelum pelaksanaan salat Idulfitri (Bukhari 1509).",
            kadar=f"Standar PMA 52/2014 & BAZNAS: {fitrah_kg} atau {fitrah_l} makanan pokok per jiwa; acuan nilai uang BAZNAS RI 2026: {fitrah_idr}/jiwa ({regional_fitrah_note}); alternatif Fatwa MUI 65/2022: {fitrah_alt_kg} beras/jiwa.",
            metode_perhitungan="Jumlah jiwa yang ditanggung (diri sendiri + tanggungan) × takaran per jiwa dalam kg beras, liter beras, atau konversi uang sesuai provinsi/kabupaten tujuan (mengikuti SK regional atau fallback resmi Nasional SK BAZNAS RI No. 14/2026 Rp50.000/jiwa jika wilayah memakai tarif acuan nasional).",
            contoh_wajib={
                "label": "Kepala keluarga dengan 2 tanggungan (3 jiwa)",
                "summary": "Memiliki kelebihan pangan untuk hari raya pada 21 Maret 2026 dengan pilihan beras dalam satuan kilogram.",
                "calculation": f"3 jiwa × {fitrah_kg} = 7,5 kg beras berkualitas setara konsumsi harian (atau konversi uang wilayah bila disahkan BAZNAS setempat).",
            },
            contoh_belum_wajib={
                "label": "Kebutuhan pokok hari raya lebih besar daripada persediaan",
                "summary": "Persediaan rumah tangga hanya 2 kg sedangkan kebutuhan malam & hari Idulfitri 5 kg (defisit surplus), sehingga kewajiban fitrah gugur/belum wajib.",
            },
            contoh_khusus={
                "label": "Tarif regional vs takaran alternatif MUI 65/2022",
                "summary": f"Profil utama memakai {fitrah_kg} (PMA 52/2014) atau konversi uang regional ({regional_fitrah_note}); profil alternatif Fatwa MUI 65/2022 memakai {fitrah_alt_kg} beras per jiwa tanpa mencampur kedua angka.",
            },
            kesalahan_umum=[
                "Mengira bayi yang lahir setelah salat Id tetap wajib dibayarkan fitrahnya, atau lupa menanggung anak/orang tua yang menjadi tanggungan nafkah.",
                "Membayar uang menggunakan tarif daerah lain yang lebih rendah tanpa memperhatikan standar kualitas beras konsumsi harian sendiri.",
            ],
            perbedaan_fikih=[
                f"Takaran 1 sha' dikonversi menjadi {fitrah_kg} / {fitrah_l} pada PMA 52/2014 vs {fitrah_alt_kg} beras pada Fatwa MUI 65/2022.",
                "Sebagian mazhab mewajibkan bentuk makanan pokok secara langsung, sementara mazhab Hanafi serta praktik BAZNAS/MUI Indonesia memperbolehkan konversi nilai uang.",
            ],
            parameter_ids=["P28", "P29", "P30", "P37", "P45"],
            source_ids=["S02", "S07", "S21", "S40", "SRC_BKH_1509", "SRC_BAZNAS_SK14_2026", "SRC_BAZNAS_JABAR_SE085_2026", "SRC_BAZNAS_JATIM_SK05_2026"],
            passage_ids=["INV_FIT01_S02", "INV_FIT02_S02", "INV_FIT03_S02", "INV_FIT04_S02", "SRC_H_BKH_1509", "PSG_JABAR_SE085_2026_FITRAH", "PSG_JATIM_SK05_2026_FITRAH"],
            cta={"module": "FIT", "label": "Nilai Zakat Fitrah Sekarang", "href": "#penilaian/FIT"},
        ),
        dict(
            id="emas-perak-logam",
            title="Emas, Perak, dan Logam Mulia",
            subtitle="Emas simpanan/batangan, perhiasan, perak, dan logam mulia lain",
            module="MET",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas kepemilikan penuh emas, perak, dan logam mulia selain emas/perak yang disimpan sebagai cadangan kekayaan atau investasi selama memenuhi nisab dan haul.",
            objek_termasuk=[
                "Emas batangan/antam/koin dan emas tabungan fisik murni milik penuh",
                "Perhiasan emas atau perak yang disimpan sebagai investasi/tabungan (bukan pakai wajar)",
                "Perak dan logam mulia bernilai tinggi (platina/paladium) sebagai aset simpanan",
            ],
            objek_terkecuali=[
                "Perhiasan wanita yang dipakai sehari-hari secara wajar sesuai kebiasaan setempat ('urf) menurut praktik PMA/jumhur",
                "Emas yang dimiliki semata-mata sebagai barang dagangan toko (masuk kategori Perniagaan, bukan simpanan logam tunggal)",
                "Logam mulia milik orang lain yang dititipkan atau sedang dalam sengketa",
            ],
            syarat_kewajiban=[
                "Milik penuh & sumber halal",
                "Kemurnian (karat/fraksi) diketahui untuk emas/perak agar dapat dikonversi ke gram murni",
                f"Mencapai nisab {gold_g} emas murni atau {silver_g} perak murni (serta nilai setara {gold_g} emas untuk logam mulia lain)",
                f"Memenuhi masa kepemilikan penuh {haul_str}",
            ],
            nisab=f"Emas: {gold_g} murni (P01). Perak: {silver_g} murni (P02). Logam mulia lain: senilai {gold_g} emas pada harga pasar tanggal penilaian (P04).",
            haul_waktu=f"Wajib haul {haul_str} penuh sejak mencapai nisab.",
            kadar=f"{rate_maal} dari berat murni atau nilai pasar logam mulia.",
            metode_perhitungan="Berat kotor × fraksi kemurnian (mis. 24K = 1; 22K ≈ 0,9167; 18K = 0,75). Jika total berat murni sejenis >= nisab dan genap haul, zakat = berat murni × 2,5% (dapat ditunaikan dalam gram atau nilai Rupiahnya).",
            contoh_wajib={
                "label": "100 gram emas 90% dimiliki sejak 1 Januari 2025",
                "summary": "Berat murni = 100 × 0,90 = 90 gram murni (>= 85 g) dan sudah dimiliki > 12 bulan Hijriah.",
                "calculation": f"90 gram × {rate_maal} = 2,25 gram emas murni (atau senilai harga emas saat penunaian).",
            },
            contoh_belum_wajib={
                "label": "60 gram emas simpanan vs 40 gram emas dagangan",
                "summary": "Keduanya memiliki tujuan ekonomi berbeda sehingga tidak otomatis digabungkan mentah-mentah: 60 g emas simpanan di bawah nisab 85 g, sedangkan 40 g emas jualan mengikuti skema perniagaan (aktiva lancar vs harga pasar).",
            },
            contoh_khusus={
                "label": "Perhiasan dipakai harian & perhiasan tanpa karat jelas",
                "summary": "Perhiasan pakai wajar memicu pemeriksaan batas 'urf (tidak otomatis wajib). Emas simpanan yang belum diketahui kadar karatnya berstatus menunggu kejelasan kadar sebelum dihitung.",
            },
            kesalahan_umum=[
                "Menghitung zakat dari berat kotor perhiasan 18K/paduan tanpa mengalikan dengan kadar kemurniannya.",
                "Menganggap logam mulia non-emas (seperti platina Rp160 juta) dibandingkan dengan angka 85 tanpa mengonversinya terlebih dahulu ke harga emas per gram.",
            ],
            perbedaan_fikih=[
                "Mayoritas ulama (Syafi'i, Maliki, Hanbali) dan praktik PMA tidak mewajibkan zakat perhiasan yang dipakai wajar, sementara mazhab Hanafi mewajibkannya bila mencapai nisab.",
                "Penggabungan emas dan perak dalam satu nisab memiliki perbedaan pendapat; pada Mizan kelompok emas dan perak dinilai sesuai standar masing-masing.",
            ],
            parameter_ids=["P01", "P02", "P03", "P04", "P31"],
            source_ids=["S02", "S08", "S15", "S16"],
            passage_ids=["SRC_PMA52_P4", "SRC_PMA52_P7"],
            cta={"module": "MET", "label": "Nilai Zakat Emas / Logam Mulia", "href": "#penilaian/MET"},
        ),
        dict(
            id="uang-tabungan",
            title="Uang dan Tabungan",
            subtitle="Saldo rekening bank, deposito, kas tunai, giro, dan e-wallet milik penuh",
            module="MON",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas uang tunai, saldo tabungan bank, deposito, giro, dan uang elektronik milik pribadi yang mengendap genap satu tahun Hijriah serta mencapai nisab senilai 85 gram emas.",
            objek_termasuk=[
                "Saldo tabungan dan giro bank konvensional maupun syariah (porsi pokok halal milik penuh)",
                "Deposito berjangka yang jatuh tempo atau dapat dicairkan sebagai kekayaan pribadi",
                "Uang tunai (Rupiah/valuta asing) dan saldo dompet digital milik pribadi",
            ],
            objek_terkecuali=[
                "Dana titipan milik orang lain, dana arisan/organisasi, atau rekening bersama porsi mitra lain",
                "Dana pinjaman kredit/utang tunai yang harus dikembalikan",
                "Bunga bank konvensional yang dipisahkan jika pemilik memilih mengecualikan unsur non-halal (Fatwa MUI 13/2011)",
            ],
            syarat_kewajiban=[
                "Milik penuh (dana titipan orang lain wajib dikeluarkan dulu dari saldo terlapor)",
                "Sumber dana halal & sah",
                f"Total saldo pribadi kompatibel mencapai nilai {gold_g} emas pada tanggal penilaian",
                f"Kepemilikan berlangsung {haul_str} penuh dengan kontinuitas saldo memenuhi nisab",
            ],
            nisab=f"Setara {gold_g} emas murni (P05) dikonversi menggunakan harga emas acuan per gram (P34).",
            haul_waktu=f"Wajib haul {haul_str} (P31). Saldo yang berfluktuasi memerlukan bukti apakah saldo terendah tetap >= nisab atau kapan saldo kembali pulih di atas nisab.",
            kadar=f"{rate_maal} dari total saldo pribadi akhir yang memenuhi syarat.",
            metode_perhitungan="(Total saldo seluruh rekening pribadi − porsi titipan orang lain) × 2,5% bila mencapai nisab dan genap haul. Transfer internal antar rekening sendiri dihitung sekali, bukan berulang.",
            contoh_wajib={
                "label": "Saldo Rp150 juta (termasuk titipan Rp5 juta) bertahan >= nisab selama 1 tahun Hijriah",
                "summary": f"Dengan asumsi harga emas acuan Rp1.500.000/g, nisab = {_idr(sim_85g)}. Saldo pribadi bersih = Rp150 juta − Rp5 juta = Rp145 juta (>= nisab, haul terpenuhi).",
                "calculation": f"Rp145.000.000 × {rate_maal} = Rp3.625.000.",
            },
            contoh_belum_wajib={
                "label": "Saldo Rp100 juta baru dimiliki 14 hari",
                "summary": "Meskipun nilai nominal mendekati/memenuhi estimasi nisab, masa kepemilikan belum genap 12 bulan Hijriah sehingga kewajiban belum jatuh tempo saat ini.",
            },
            contoh_khusus={
                "label": "Saldo di atas nisab tetapi pernah anjlok di tengah tahun",
                "summary": "Jika tidak ada keterangan kontinuitas atau saldo sempat turun di bawah nisab lalu naik lagi, sistem menunda klaim wajib otomatis dan meminta riwayat tanggal pemulihan saldo.",
            },
            kesalahan_umum=[
                "Menganggap tabungan berasal dari gaji yang sudah dizakati otomatis bebas zakat untuk selamanya meski mengendap genap setahun.",
                "Mengurangkan dana titipan dua kali — baik langsung di saldo maupun dilaporkan terpisah sebagai utang pengurang lagi.",
                "Menghitung uang yang ditransfer dari rekening pribadi Bank A ke Bank B sebagai kekayaan ganda.",
            ],
            perbedaan_fikih=[
                "Kontinuitas haul tabungan yang berfluktuasi: kebijakan ketat mensyaratkan saldo tidak turun di bawah nisab selama 12 bulan Hijriah, sementara pandangan alternatif BAZNAS menjelaskan haul baru dapat dimulai dari titik pemulihan saldo di atas nisab.",
            ],
            parameter_ids=["P05", "P06", "P31", "P34"],
            source_ids=["S02", "S47", "S48", "S63"],
            passage_ids=["SRC_PMA52_P2", "INV_GEN15_S47"],
            cta={"module": "MON", "label": "Nilai Zakat Tabungan & Uang", "href": "#penilaian/MON"},
        ),
        dict(
            id="saham-surat-berharga",
            title="Saham dan Surat Berharga",
            subtitle="Saham trading jangka pendek, investasi dividen jangka panjang, sukuk, dan reksa dana",
            module="MON",
            nature="OPINI_ALTERNATIF",
            pengertian="Zakat atas kepemilikan saham, sukuk, atau efek syariah. Penentuannya sangat bergantung pada tujuan kepemilikan (trading vs investasi jangka panjang), sektor emiten, dan apakah perusahaan telah menunaikan zakat perusahaan atas porsi saham.",
            objek_termasuk=[
                "Saham yang diperjualbelikan untuk mencari selisih harga jangka pendek (trading) pada perusahaan halal/syariah",
                "Saham investasi jangka panjang di sektor jasa atau perdagangan/industri dengan penentuan basis laba/aktiva lancar yang jelas",
                "Reksa dana syariah dan sukuk milik penuh setelah tujuan dan komponen dasarnya diidentifikasi",
            ],
            objek_terkecuali=[
                "Efek dari emiten atau instrumen yang bergerak di bidang usaha non-halal menurut fatwa/ketentuan syariah",
                "Saham yang sudah dibayarkan zakatnya secara langsung oleh perusahaan atas porsi pemegang saham (mencegah zakat ganda bila terdokumentasi)",
            ],
            syarat_kewajiban=[
                "Tujuan kepemilikan harus jelas: TRADING vs LONG_TERM (tujuan kosong memicu pertanyaan lanjutan, tidak ditebak otomatis)",
                "Kehalalan sektor usaha emiten & kepastian belum adanya pelunasan zakat di tingkat emiten",
                f"Mencapai nisab senilai {gold_g} emas dan genap {haul_str}",
            ],
            nisab=f"Setara {gold_g} emas murni (P05).",
            haul_waktu=f"Wajib haul {haul_str} penuh sejak mencapai nisab.",
            kadar=f"{rate_maal} atas basis penilaian yang dipilih metode.",
            metode_perhitungan="Trading jangka pendek diperlakukan setara barang perniagaan: nilai pasar bersih saat genap haul × 2,5%. Investasi jangka panjang dibedakan menurut sektor usaha (mis. sektor jasa memakai laba bersih hak pemegang saham atau memerlukan telaah laporan aset lancar pada sektor industri/perdagangan).",
            contoh_wajib={
                "label": "Saham jangka panjang sektor jasa dengan laba hak pemegang Rp160 juta, genap haul",
                "summary": f"Emiten belum menunaikan zakat perusahaan, harga emas Rp1,5 juta/g (nisab {_idr(sim_85g)}), laba bersih porsi pemilik = Rp160 juta >= nisab.",
                "calculation": f"Rp160.000.000 × {rate_maal} = Rp4.000.000.",
            },
            contoh_belum_wajib={
                "label": "Portofolio saham trading Rp100 juta baru dimiliki 14 hari",
                "summary": "Nilai tercatat belum melampaui simulasi nisab Rp127,5 juta dan baru dimiliki 14 hari (< 12 bulan Hijriah), sehingga belum wajib zakat.",
            },
            contoh_khusus={
                "label": "Saham investasi jangka panjang pada perusahaan dagang/industri",
                "summary": "Ijtima Ulama VII B2 (2021) dan Fatwa MUI membedakan saham trading dari saham investasi yang menuntut rincian aktiva lancar vs laba serta pembuktian zakat korporasi; jika informasi metode/laporan belum lengkap, status ditahan untuk telaah.",
            },
            kesalahan_umum=[
                "Menerapkan 2,5% mentah dari total harga beli seluruh portofolio saham tanpa membedakan saham trading, saham investasi dividen, dan zakat yang sudah dibayar perusahaan.",
                "Mengabaikan apakah perusahaan sudah berstatus emiten syariah/halal.",
            ],
            perbedaan_fikih=[
                "Ijtima Ulama VII Tahun 2021 Komisi B2 merinci metode zakat saham trading (nilai pasar), saham perusahaan jasa (laba), dan saham perusahaan industri/perdagangan (porsi aset lancar perusahaan); bila data emiten tidak tersedia, diperlukan tinjauan ahli/amil.",
            ],
            parameter_ids=["P05", "P06", "P31", "P34"],
            source_ids=["S02", "S12", "S13", "S42", "S43", "S65"],
            passage_ids=["SRC_PMA52_P3", "S42-acb54c2cd2", "INV_MON14_S42"],
            cta={"module": "MON_SHARE", "label": "Nilai Zakat Saham & Efek", "href": "#penilaian/MON_SHARE"},
        ),
        dict(
            id="perniagaan",
            title="Zakat Perniagaan",
            subtitle="Toko, UMKM, dagang ritel/grosir, dan usaha perdagangan lainnya",
            module="TRD",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat yang dikenakan atas kekayaan usaha perdagangan yang berputar (modal kerja bersih) dengan niat untuk diperjualbelikan.",
            objek_termasuk=[
                "Persediaan barang dagangan yang siap dijual (dinilai pada harga jual/nilai wajar akhir periode)",
                "Kas operasional usaha dan rekening giro bisnis",
                "Piutang usaha yang lancar/berpeluang tertagih",
            ],
            objek_terkecuali=[
                "Aset tetap operasional usaha seperti ruko/bangunan toko, kendaraan pengiriman, mesin kasir, rak, dan peralatan kerja",
                "Utang usaha jangka pendek yang jatuh tempo pada siklus berjalan (dikurangkan dari aktiva lancar)",
                "Piutang macet yang hampir pasti tidak tertagih",
            ],
            syarat_kewajiban=[
                "Aktiva lancar milik penuh entitas Muslim (atau dihitung sesuai persentase kepemilikan Muslim pada usaha bersama)",
                "Kegiatan perniagaan halal",
                f"Modal kerja bersih usaha >= nilai {gold_g} emas pada harga pasar tanggal tutup buku/haul",
                f"Usaha/harta dagang berjalan genap {haul_str}",
            ],
            nisab=f"Setara {gold_g} emas murni (P07).",
            haul_waktu=f"Wajib haul {haul_str} penuh (P31).",
            kadar=f"{rate_maal} dari modal kerja bersih usaha.",
            metode_perhitungan="(Persediaan barang dagangan + kas operasional + piutang tertagih) − utang usaha jatuh tempo. Aset tetap operasional TIDAK dihitung. Jika bersih >= nisab dan genap haul, zakat = bersih × 2,5%.",
            contoh_wajib={
                "label": "Toko UMKM akhir haul: stok Rp150 juta, kas Rp60 juta, piutang Rp40 juta, aset tetap Rp120 juta, utang Rp50 juta",
                "summary": f"Aset tetap Rp120 juta dikeluarkan. Dasar bersih = (150 + 60 + 40) − 50 = {_idr(sim_trade_net)} (>= nisab simulasi {_idr(sim_85g)}).",
                "calculation": f"Rp200.000.000 × {rate_maal} = {_idr(sim_trade_zakat)}.",
            },
            contoh_belum_wajib={
                "label": "Usaha toko modal bersih Rp200 juta baru berdiri 14 hari",
                "summary": "Modal kerja sudah di atas nisab tetapi umur usaha baru 14 hari (< 12 bulan Hijriah), sehingga belum wajib zakat perniagaan saat ini.",
            },
            contoh_khusus={
                "label": "Penghindaran pencatatan ganda dengan rekening pribadi pemilik",
                "summary": "Kas usaha dalam neraca toko tidak boleh ikut dilaporkan ulang sebagai tabungan pribadi di tanggal penilaian yang sama, karena keduanya menunjuk uang yang identik.",
            },
            kesalahan_umum=[
                "Menghitung zakat dari omzet bruto setahun atau hanya laba bersih tanpa menghitung nilai persediaan stok barang dagangan.",
                "Memasukkan nilai bangunan ruko, mobil operasional, atau mesin sebagai harta yang ikut dikenai 2,5%.",
            ],
            perbedaan_fikih=[
                "Penilaian stok umumnya memakai harga jual pasar saat jatuh haul (jumhur), dan pada kondisi bisnis tertentu mempertimbangkan pemisahan utang dagang jangka pendek terhadap aset tetap.",
            ],
            parameter_ids=["P07", "P08", "P31", "P34"],
            source_ids=["S02", "S09", "S51"],
            passage_ids=["SRC_PMA52_P3"],
            cta={"module": "TRD", "label": "Nilai Zakat Perniagaan", "href": "#penilaian/TRD"},
        ),
        dict(
            id="pertanian",
            title="Pertanian, Perkebunan, dan Kehutanan",
            subtitle="Padi/gabah, beras, palawija, hasil kebun, dan kehutanan yang bernilai ekonomis",
            module="AGR",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas hasil panen tanaman pangan pokok maupun hasil pertanian, perkebunan, dan kehutanan pada saat panen sesuai PMA 52/2014 dan hadis Sahih al-Bukhari 1483.",
            objek_termasuk=[
                "Panen padi dalam bentuk gabah (standar nisab langsung PMA)",
                "Hasil panen pangan/perkebunan/kehutanan yang dikonversi atau dinilai kesesuaian komoditas dan kadar air/bentuknya",
            ],
            objek_terkecuali=[
                "Lahan sawah atau tanah perkebunan itu sendiri (yang dizakati adalah hasil panennya)",
                "Bagian panen milik penggarap atau pemilik lain di luar porsi bagian Anda",
            ],
            syarat_kewajiban=[
                "Kepemilikan sah atas hasil panen",
                "Bentuk dan satuan panen jelas (mis. kg gabah vs kg beras dikonversi eksplisit melalui P41)",
                f"Total hasil panen layak >= nisab {paddy_nisab} gabah (setara 5 wasaq; rujukan beras: 524 kg menurut PMA 52/2014 Pasal 26(1), pembulatan ±520 kg pada publikasi BAZNAS S61, atau ≈418 kg menurut rendemen fisik GKG→beras BPS SKGB 2018 64,02%)",
            ],
            nisab=f"Setara {paddy_nisab} gabah (P09, PMA 52/2014 Pasal 14(1)). Untuk komoditas beras, standar bawaan P41 memakai kesetaraan regulasi 524 kg beras = 653 kg gabah (PMA 52/2014 Pasal 26(1)); tersedia opsi pembanding rendemen fisik GKG→beras BPS SKGB 2018 (64,02% ≈ 418 kg beras).",
            haul_waktu="TIDAK disyaratkan haul 1 tahun (QS. Al-An'am [6]:141 — ditunaikan pada hari panen).",
            kadar=f"{rate_rain} untuk pengairan alami/tadah hujan (P10) atau {rate_irrig} untuk irigasi berbiaya/perawatan berbiaya (P11) sesuai Sahih al-Bukhari 1483 & PMA 52/2014 Pasal 14.",
            metode_perhitungan="Jumlah hasil panen (dalam unit yang kompatibel dengan 653 kg gabah) × tarif pengairan yang sesuai (10% atau 5%) saat setiap kali panen mencapai nisab.",
            contoh_wajib={
                "label": "Panen 1.000 kg gabah (tadah hujan vs irigasi berbiaya)",
                "summary": f"1.000 kg melampaui nisab {paddy_nisab} pada saat panen.",
                "calculation": f"Tadah hujan ({rate_rain}): {_fmt_num(sim_agri_rain)} kg gabah. Irigasi berbiaya ({rate_irrig}): {_fmt_num(sim_agri_irrig)} kg gabah.",
            },
            contoh_belum_wajib={
                "label": "Panen 600 kg gabah tadah hujan",
                "summary": "600 kg kurang 53 kg dari nisab 653 kg gabah sehingga belum wajib zakat pertanian atas panen tersebut.",
            },
            contoh_khusus={
                "label": "Beras giling, pengairan campuran, atau komoditas non-padi",
                "summary": "Untuk Beras, sistem otomatis mencatat konversi P41 (bawaan PMA 52/2014 Pasal 26(1): 524 kg beras = 653 kg gabah; opsi BPS SKGB 2018: rendemen fisik GKG 64,02% di Rincian lanjutan). Contoh 500 kg beras berstatus belum wajib menurut acuan 524 kg/520 kg, tetapi wajib menurut rendemen fisik BPS (≈781 kg GKG). Pengairan campuran dan komoditas selain padi/beras (mis. kopi) tetap ditandai perlu telaah.",
            },
            kesalahan_umum=[
                "Memakai tarif 2,5% atau menunggu 1 tahun haul pada hasil panen sawah.",
                "Menyamakan nisab 653 kg gabah mentah-mentah dengan 653 kg beras giling bersih (rujukan regulasi menggunakan 524 kg beras, edukasi BAZNAS ±520 kg beras, atau rendemen fisik BPS 64,02%).",
            ],
            perbedaan_fikih=[
                "Perbedaan ulama mengenai apakah komoditas selain makanan pokok tahan lama masuk zakat pertanian langsung (mazhab Hanafi/praktik regulasi PMA 52/2014 memasukkan perkebunan & kehutanan), perlakuan biaya operasional sebelum vs sesudah zakat, serta acuan kesetaraan beras (yuridis PMA 524 kg / BAZNAS ±520 kg vs rendemen fisik giling BPS 64,02%).",
            ],
            parameter_ids=["P09", "P10", "P11", "P41"],
            source_ids=["S02", "S11", "S23", "S61", "SRC_QURAN"],
            passage_ids=["INV_AGR01_S02", "INV_AGR02_S02", "INV_AGR03_S23", "SRC_Q_6_141"],
            cta={"module": "AGR", "label": "Nilai Zakat Pertanian", "href": "#penilaian/AGR"},
        ),
        dict(
            id="peternakan",
            title="Zakat Peternakan",
            subtitle="Hewan ternak gembala: unta, sapi/kerbau, kuda, dan kambing/domba",
            module="LIV",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas hewan ternak yang dipelihara dengan cara digembalakan di padang penggembalaan umum (sa'imah) untuk perkembangbiakan atau pengambilan susu.",
            objek_termasuk=[
                "Kambing dan domba gembala milik penuh minimal 40 ekor",
                "Sapi dan kerbau gembala milik penuh minimal 30 ekor",
                "Unta (minimal 5 ekor) dan kuda (cakupan tabel PMA 69/2015 minimal 30 ekor)",
            ],
            objek_terkecuali=[
                "Ternak yang sengaja dibeli/dipelihara sebagai objek jual-beli dagangan (mengikuti aturan Perniagaan, bukan tabel ekor ternak)",
                "Ternak kandang intensif/penggemukan pakan beli penuh yang tidak digembalakan bebas (memerlukan telaah skema niaga vs ternak)",
            ],
            syarat_kewajiban=[
                "Milik penuh & tujuan pembiakan/ternak (bukan stok dagang jual-beli)",
                "Pemeliharaan dengan penggembalaan bebas/umum",
                f"Jumlah ekor memenuhi ambang minimum spesies ({camel_min} unta, {cattle_min} sapi/kerbau, {horse_min} kuda, {goat_min} kambing/domba)",
                f"Kepemilikan genap {haul_str}",
            ],
            nisab=f"Unta mulai {camel_min} (P12); sapi/kerbau mulai {cattle_min} (P13); kuda mulai {horse_min} (P14); kambing/domba mulai {goat_min} (P15).",
            haul_waktu=f"Wajib haul {haul_str} penuh (P31).",
            kadar="TIDAK memakai persentase 2,5%, melainkan paket kewajiban ekor hewan bertingkat sesuai Lampiran PMA 69/2015 atau tabel Panduan BAZNAS & Hadis 30/40 (jika diaktifkan).",
            metode_perhitungan="Pada profil utama, sistem mencocokkan kambing/unta ke Lampiran PMA 69/2015 (LB01–LB33). Dengan memilih standar Panduan BAZNAS & Hadis 30/40 (profil `profile_ID_BAZNAS_LIVESTOCK_v1`), Sapi (30–129), Kerbau (30–89), dan Domba (40–400) ditetapkan langsung oleh Pellet via LB34–LB51. Ternak kandang untuk jual-beli dinilai sebagai usaha niaga memakai harga pasar ternak.",
            contoh_wajib={
                "label": "40 ekor kambing gembala atau 35 ekor sapi (standar BAZNAS/Hadis)",
                "summary": "Masuk rentang pertama kambing (40–120 ekor PMA 69/2015) atau rentang 30–39 ekor sapi (LB34 pada profil BAZNAS/Hadis 1576).",
                "calculation": "Kambing 40 ekor: 1 ekor kambing (>1 tahun). Sapi 35 ekor (profil BAZNAS): 1 ekor tabi' (>1 tahun).",
            },
            contoh_belum_wajib={
                "label": "39 ekor kambing gembala",
                "summary": "Kurang 1 ekor dari batas minimum 40 ekor kambing, sehingga belum wajib zakat ternak gembala.",
            },
            contoh_khusus={
                "label": "Sapi, kerbau, domba, kuda, atau peternakan kandang niaga",
                "summary": "Pada profil utama PMA 69/2015, sapi/kerbau (>= 30 ekor) dan kuda sengaja berstatus Perlu Telaah karena konflik redaksi lampiran vs hadis 30/40; mengaktifkan standar Panduan BAZNAS & Hadis menetapkan paket ekor untuk Sapi (30–129), Kerbau (30–89), dan Domba (40–400). Ternak kandang (ma'lufah) untuk dijual dialihkan ke Perniagaan.",
            },
            kesalahan_umum=[
                "Menghitung 2,5% × nilai uang 40 ekor kambing mentah-mentah padahal aturannya memakai paket ekor bertingkat.",
                "Mencampur jumlah kambing dengan sapi agar mencapai batas 40 ekor.",
            ],
            perbedaan_fikih=[
                "Sapi/kerbau pada Lampiran PMA 69/2015 (rentang 30–59, tanpa baris tepat 120) vs hadis Sunan Abi Dawud 1576 (30–39 tabi', 40–59 musinnah, dst.): profil utama menjaga ketatnya teks PMA sementara profil Panduan BAZNAS mengaktifkan jadwal hadis/BAZNAS.",
                "Mayoritas ulama mengecualikan ternak non-gembala (ma'lufah) dari zakat ternak sa'imah kecuali diniatkan untuk jual-beli (niaga).",
            ],
            parameter_ids=["P12", "P13", "P14", "P15", "P31"],
            source_ids=["S02", "S03", "S10", "S22", "S57"],
            passage_ids=["SRC_PMA52_P3", "SRC_PMA69_LAMP", "PSG_BAZNAS_LIV_CATTLE_30_40"],
            livestock_tables={
                "GOAT": _herd_summary(livestock, "GOAT"),
                "SHEEP": _herd_summary(livestock, "SHEEP"),
                "CATTLE": _herd_summary(livestock, "CATTLE"),
                "BUFFALO": _herd_summary(livestock, "BUFFALO"),
                "CAMEL": _herd_summary(livestock, "CAMEL"),
            },
            cta={"module": "LIV", "label": "Nilai Zakat Peternakan", "href": "#penilaian/LIV"},
        ),
        dict(
            id="perikanan",
            title="Zakat Perikanan",
            subtitle="Hasil perikanan tangkap dan budidaya sesuai PMA 52/2014",
            module="FSH",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas hasil usaha atau tangkapan perikanan yang mencapai batas nilai tertentu menurut ketentuan PMA 52/2014 Pasal 19–20.",
            objek_termasuk=[
                "Hasil tangkapan perikanan laut/perairan oleh pemilik penuh",
                "Hasil panen budidaya perikanan milik penuh bila peristiwa dan dasar nilainya jelas",
            ],
            objek_terkecuali=[
                "Nilai kapal penangkap, jaring permanen, tambak fisik, atau peralatan tetap yang tidak dijual sebagai hasil tangkapan",
            ],
            syarat_kewajiban=[
                "Kepemilikan penuh & sumber halal",
                "Dasar nilai hasil perikanan dan harga emas acuan tersedia",
                f"Mencapai nisab senilai {gold_g} emas (P16)",
            ],
            nisab=f"Senilai {gold_g} emas pada harga pasar acuan tanggal penilaian (P16).",
            haul_waktu="PMA 52/2014 Pasal 2(3) mengecualikan perikanan dari kewajiban haul tahunan; dinilai per peristiwa panen/tangkapan (atau memerlukan telaah lebih lanjut bila usaha budidaya berjalan periodik).",
            kadar=f"{_pct(params, 'P17')} dari nilai hasil perikanan yang memenuhi syarat.",
            metode_perhitungan="Nilai hasil tangkapan bersih yang memenuhi cakupan dibandingkan terhadap nisab senilai 85 g emas; jika tercapai, zakat = nilai dasar × 2,5%.",
            contoh_wajib={
                "label": "Hasil tangkapan ikan bernilai Rp200 juta (emas Rp1,5 juta/g)",
                "summary": f"Nilai Rp200 juta melampaui simulasi nisab 85 g emas ({_idr(sim_85g)}).",
                "calculation": f"Rp200.000.000 × {_pct(params, 'P17')} = Rp5.000.000.",
            },
            contoh_belum_wajib={
                "label": "Hasil tangkapan Rp100 juta pada harga emas Rp1,5 juta/g",
                "summary": "Nilai Rp100 juta masih kurang Rp27,5 juta dari nisab Rp127,5 juta sehingga belum wajib zakat perikanan.",
            },
            contoh_khusus={
                "label": "Potongan biaya melaut atau budidaya jangka panjang",
                "summary": "Jika biaya operasional melaut belum dipisahkan atau pembukuan budidaya membutuhkan telaah basis neto vs bruto, sistem menandai catatan peninjauan.",
            },
            kesalahan_umum=[
                "Menyamakan langsung semua model usaha perikanan tanpa memeriksa apakah biaya melaut/pakan sudah dipisahkan atau objek berupa permodalan niaga.",
            ],
            perbedaan_fikih=[
                "Zakat perikanan kontemporer di Indonesia dirumuskan melalui qiyas dalam PMA 52/2014 dengan analogi emas 85 g (2,5%), bukan teks nash angka tunggal pada masa klasik.",
            ],
            parameter_ids=["P16", "P17", "P34"],
            source_ids=["S02", "S53", "S54"],
            passage_ids=["SRC_PMA52_P2", "S53-1a45dc0419"],
            cta={"module": "FSH", "label": "Nilai Zakat Perikanan", "href": "#penilaian/FSH"},
        ),
        dict(
            id="pertambangan",
            title="Zakat Pertambangan",
            subtitle="Usaha penggalian dan pengolahan hasil mineral tambang (ma'din)",
            module="MIN",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas hasil pertambangan atau bahan galian mineral (ma'din) yang diperoleh dan diolah secara sah menurut PMA 52/2014 Pasal 21–22.",
            objek_termasuk=[
                "Hasil ekstraksi mineral tambang milik pribadi/entitas sah dengan hak pengelolaan terdokumentasi",
            ],
            objek_terkecuali=[
                "Harta karun terpendam peninggalan masa silam (itu masuk kategori Rikaz 20%, bukan pertambangan 2,5%)",
                "Ekstraksi ilegal tanpa hak atau masih bersengketa hukum",
            ],
            syarat_kewajiban=[
                "Hak penambangan terdokumentasi & sumber halal",
                "Jenis mineral dan nilai output jelas",
                f"Mencapai nisab senilai {gold_g} emas (P18)",
                f"Memenuhi syarat masa {haul_str} dalam konfigurasi utama PMA 52/2014 Pasal 2(2)",
            ],
            nisab=f"Senilai {gold_g} emas murni pada harga pasar tanggal penilaian (P18).",
            haul_waktu=f"Mengikuti ketentuan pasal utama dengan haul {haul_str} dalam pemodelan utama (serta catatan pendapat fikih tentang pemungutan saat hasil diperoleh/dimumurkan).",
            kadar=f"{_pct(params, 'P19')} dari dasar nilai output tambang yang memenuhi syarat.",
            metode_perhitungan="Nilai output tambang yang memenuhi syarat dibandingkan terhadap nisab 85 g emas; bila memenuhi nisab dan syarat masa, zakat = nilai dasar × 2,5%.",
            contoh_wajib={
                "label": "Hasil bijih besi Rp300 juta dengan izin sah, dimiliki > 1 tahun Hijriah",
                "summary": f"Melampaui nisab simulasi 85 g emas ({_idr(sim_85g)}).",
                "calculation": f"Rp300.000.000 × {_pct(params, 'P19')} = Rp7.500.000.",
            },
            contoh_belum_wajib={
                "label": "Hasil tambang Rp100 juta baru berjalan 14 hari",
                "summary": "Baik nilai di bawah nisab simulasi Rp127,5 juta maupun masa kepemilikan 14 hari membuat kewajiban belum ditetapkan.",
            },
            contoh_khusus={
                "label": "Perbedaan tegas dengan Rikaz dan hak konsesi bermasalah",
                "summary": "Jika temuan berasal dari penggalian tanpa izin atau berbentuk artefak kuno, tidak boleh dihitung langsung sebagai ma'din 2,5% — lihat regulasi Cagar Budaya atau status Rikaz.",
            },
            kesalahan_umum=[
                "Menganggap seluruh barang galian tanah otomatis 20% seperti rikaz, padahal hasil tambang mineral dalam PMA 52/2014 dikenai kadar 2,5%.",
            ],
            perbedaan_fikih=[
                "Mazhab Syafi'i dan Ahmad menyebut ma'din pada emas/perak tidak menunggu haul (ketika pemurnian mencapai nisab), sedangkan PMA 52/2014 Pasal 2 ayat (2) dan Pasal 21–22 mengelompokkannya dalam aturan umum nisab 85 g emas & haul.",
            ],
            parameter_ids=["P18", "P19", "P31", "P34"],
            source_ids=["S02", "S55"],
            passage_ids=["SRC_PMA52_P2", "SRC_PMA52_P3"],
            cta={"module": "MIN", "label": "Nilai Zakat Pertambangan", "href": "#penilaian/MIN"},
        ),
        dict(
            id="perindustrian",
            title="Zakat Perindustrian",
            subtitle="Industri produksi barang (nisab 85 g emas) dan industri jasa (nisab 653 kg gabah)",
            module="IND",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas usaha manufaktur/pengolahan barang dan usaha jasa industri. PMA 52/2014 Pasal 23 membedakan tolok ukur nisab antara industri produksi barang dan industri jasa.",
            objek_termasuk=[
                "Industri manufaktur/produksi barang: bahan baku + barang jadi + kas operasional + piutang usaha tertagih dikurangi utang jangka pendek",
                "Industri jasa: kekayaan/pendapatan bersih usaha jasa sesuai ketentuan Pasal 23(2)",
            ],
            objek_terkecuali=[
                "Mesin pabrik, tanah, bangunan pabrik, armada angkut, dan peralatan produksi tetap",
                "Utang usaha jangka pendek jatuh tempo (pengurang aktiva lancar)",
            ],
            syarat_kewajiban=[
                "Jenis industri jelas: produksi barang vs industri jasa",
                "Kepemilikan Muslim yang jelas (atau persentase saham Muslim) & halal",
                f"Mencapai nisab: senilai {_p_val(params, 'P20')} emas untuk barang (P20), atau senilai {_p_val(params, 'P21')} gabah untuk jasa (P21)",
                f"Memenuhi haul {haul_str}",
            ],
            nisab=f"Industri barang: senilai {_p_val(params, 'P20')} emas (P20). Industri jasa: senilai {_p_val(params, 'P21')} gabah pada harga gabah acuan (P21, P35).",
            haul_waktu=f"Wajib haul {haul_str} penuh (P31).",
            kadar=f"{_pct(params, 'P22')} dari aktiva lancar bersih atau dasar nilai yang memenuhi syarat.",
            metode_perhitungan="Pisahkan aset tetap mesin/pabrik! Hitung komponen lancar (bahan baku + barang jadi + kas + piutang) dikurangi utang jatuh tempo, lalu bandingkan dengan nisab 85 g emas (barang) atau 653 kg gabah (jasa).",
            contoh_wajib={
                "label": "Pabrik barang Rp300 juta vs usaha jasa aktiva bersih Rp20 juta",
                "summary": f"Barang Rp300 juta >= 85 g emas ({_idr(sim_85g)}). Jasa Rp20 juta >= 653 kg gabah × Rp8.000/kg (Rp5.224.000).",
                "calculation": f"Barang: Rp300 juta × 2,5% = Rp7.500.000. Jasa: Rp20 juta × 2,5% = Rp500.000.",
            },
            contoh_belum_wajib={
                "label": "Industri barang Rp100 juta atau industri jasa Rp5 juta (gabah Rp8.000/kg)",
                "summary": "Nilai masing-masing di bawah Rp127,5 juta (barang) atau Rp5.224.000 (jasa), sehingga belum mencapai nisab.",
            },
            contoh_khusus={
                "label": "Kesalahan menyamakan nisab industri barang dengan industri jasa",
                "summary": "Usaha jasa Rp20 juta sudah melebihi nisab 653 kg gabah menurut Pasal 23(2), padahal bila disalahpahami memakai nisab emas Rp127,5 juta akan terhitung salah.",
            },
            kesalahan_umum=[
                "Memasukkan nilai mesin pabrik bernilai miliaran ke dalam basis zakat 2,5%.",
                "Lupa mengisi harga gabah saat menilai usaha industri jasa menurut PMA 52/2014 Pasal 23(2).",
            ],
            perbedaan_fikih=[
                "Sebagian otoritas mengaitkan usaha jasa kontemporer ke nisab emas 85 g melalui PMA 31/2019 (zakat pendapatan dan jasa), sedangkan teks PMA 52/2014 Pasal 23(2) menyebut nisab gabah untuk usaha jasa industri; Mizan membedakan keduanya secara eksplisit per modul.",
            ],
            parameter_ids=["P20", "P21", "P22", "P31", "P34", "P35"],
            source_ids=["S02", "S04", "S58"],
            passage_ids=["SRC_PMA52_P3", "SRC_PMA31_P26"],
            cta={"module": "IND", "label": "Nilai Zakat Perindustrian", "href": "#penilaian/IND"},
        ),
        dict(
            id="penghasilan",
            title="Zakat Penghasilan dan Jasa",
            subtitle="Gaji rutin, bonus, THR, tunjangan, komisi, honor profesi, dan freelance",
            module="INC",
            nature="PARAMETER_PERIODE",
            pengertian="Zakat atas penghasilan halal yang diperoleh dari pekerjaan, profesi, jasa keahlian, atau kegiatan kreatif pada saat penghasilan tersebut benar-benar diterima.",
            objek_termasuk=[
                "Gaji pokok dan tunjangan rutin setiap bulan",
                "Bonus tahunan, THR, komisi, dan honorarium profesi/jasa",
                "Penghasilan proyek lepas (freelance) dan ekonomi kreatif digital yang sudah diterima nyata",
            ],
            objek_terkecuali=[
                "Transfer dana antar rekening milik sendiri (bukan penghasilan baru)",
                "Dana pinjaman bank, kredit, atau utang dari pihak lain",
                "Rencana/janji bonus atau piutang honor yang belum benar-benar diterima secara nyata",
            ],
            syarat_kewajiban=[
                "Sumber penghasilan halal",
                "Penghasilan benar-benar sudah diterima (bukan baru perkiraan/harapan di masa depan)",
                f"Untuk standar aktif 2026: total penerimaan bulan tersebut >= {inc_monthly}, atau total kumulatif setahun >= {inc_annual}",
            ],
            nisab=f"SK Ketua BAZNAS No. 15 Tahun 2026 (berlaku 21 Feb 2026): {inc_monthly}/bulan atau {inc_annual}/tahun (P26, P25). Untuk tanggal historis 2025 s.d. 20 Feb 2026: SK 13/2025 sebesar {inc_hist_m}/bulan atau {inc_hist_y}/tahun (P43, P42).",
            haul_waktu="TIDAK menunggu akhir bulan berjalan ataupun haul 1 tahun penuh bila penerimaan sudah mencapai nisab bulanan saat diterima.",
            kadar=f"{inc_rate} dari total penghasilan bruto yang diterima pada standar SK Ketua BAZNAS No. 15 Tahun 2026 (P24).",
            metode_perhitungan="Jumlahkan seluruh komponen penghasilan halal yang diterima nyata dalam bulan yang sama (mis. gaji + bonus yang sudah cair) lalu kurangi bagian yang terbukti sudah dibayarkan zakatnya. Tidak perlu menunggu pergantian bulan.",
            contoh_wajib={
                "label": "Gaji Rp10.000.000 diterima 14 Desember 2026",
                "summary": f"Rp10.000.000 >= nisab bulanan 2026 ({inc_monthly}). Kewajiban ditetapkan langsung saat diterima tanpa menunggu Januari 2027.",
                "calculation": f"Rp10.000.000 × {inc_rate} = {_idr(sim_10m_zakat)}. Jika ditambah bonus Rp30 juta yang cair di bulan yang sama, dasar = Rp40 juta -> Rp1.000.000.",
            },
            contoh_belum_wajib={
                "label": "Freelance total Rp6.000.000 dalam satu bulan (Rp4 jt + Rp2 jt)",
                "summary": f"Di bawah nisab bulanan {inc_monthly}. Belum ada wajib zakat bulanan langsung, namun status tahunan tetap 'Belum dapat ditentukan' hingga diketahui apakah total setahun mencapai {inc_annual} — tidak langsung dinyatakan bebas selamanya.",
            },
            contoh_khusus={
                "label": "Gaji Rp6 juta + bonus Rp2 juta cair di bulan yang sama",
                "summary": f"Gaji Rp6 juta sendiri di bawah {inc_monthly}, tetapi gabungan gaji + bonus = Rp8 juta melampaui nisab bulanan sehingga memunculkan zakat {inc_rate} = {_idr(sim_8m_zakat)}.",
            },
            kesalahan_umum=[
                "Menunggu akhir bulan atau 1 tahun penuh meskipun gaji sudah jauh melampaui nisab bulanan.",
                "Menganggap penghasilan Rp6 juta sebulan pasti bebas zakat sepanjang tahun tanpa mengecek akumulasi tahunan dengan bonus/THR.",
                "Menyamakan zakat yang sudah dinilai dengan sisa yang harus dibayar lagi jika sebelumnya sudah dipotong/dibayarkan resmi.",
            ],
            perbedaan_fikih=[
                "Basis perhitungan bruto (SK BAZNAS 15/2026) vs basis neto setelah kebutuhan pokok wajar (dibahas dalam literatur Fatwa MUI 3/2003).",
                "Sebagian kalangan tetap mensyaratkan haul atas sisa tabungan gaji, sementara regulasi PMA 31/2019 & SK BAZNAS memfasilitasi penunaian langsung saat gaji/honor diterima jika mencapai nisab.",
            ],
            parameter_ids=["P26", "P25", "P24", "P43", "P42"],
            source_ids=["S04", "S05", "S06", "KA_SK15_2026", "ROOT_SK13_2025", "S35", "S36"],
            passage_ids=["SRC_PMA31_P26", "SRC_MUI3_KETENTUAN", "SRC_SK15_2026_DIKTUM"],
            cta={"module": "INC", "label": "Nilai Zakat Penghasilan", "href": "#penilaian/INC"},
        ),
        dict(
            id="rikaz",
            title="Zakat Rikaz (Harta Temuan Terpendam)",
            subtitle="Pembedaan tegas antara harta karun terpendam (rikaz), barang hilang modern (luqatah), mineral tambang, dan cagar budaya",
            module="RIK",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas harta simpanan masa silam (terpendam di bumi tanpa pemilik yang dapat diidentifikasi) dengan kadar seperlima (20%). Tidak semua barang berharga yang ditemukan di tanah termasuk rikaz!",
            objek_termasuk=[
                "Harta karun atau simpanan berharga masa lampau (era kuno) yang terpendam di tanah milik sendiri tanpa pemilik teridentifikasi dan bukan cagar budaya terlarang",
            ],
            objek_terkecuali=[
                "Barang milik orang lain yang baru jatuh/hilang dengan pemilik teridentifikasi atau masih harus diumumkan (luqatah — Sahih al-Bukhari 2436)",
                "Mineral tambang alami seperti bijih emas/besi dalam tanah (masuk Pertambangan 2,5%, bukan Rikaz 20%)",
                "Benda cagar budaya atau temuan yang tunduk pada UU No. 11 Tahun 2010 atau ditemukan di tanah orang lain dengan hak kepemilikan bersengketa",
            ],
            syarat_kewajiban=[
                "Bentuk temuan memang berupa simpanan lama terpendam (bukan barang hilang modern/mineral alami)",
                "Tidak ada pemilik terdahulu yang dapat diidentifikasi",
                "Hak kepemilikan atas lokasi dan status non-cagar-budaya jelas serta tidak disengketakan",
            ],
            nisab="TIDAK disyaratkan nisab minimal (berlaku sejak nilai temuan layak dinilai).",
            haul_waktu="TIDAK disyaratkan haul 1 tahun; wajib ditunaikan seketika setelah status hukum & kepemilikan rikaz ditetapkan.",
            kadar=f"{rikaz_rate} (seperlima) dari nilai harta rikaz yang sah menjadi hak penemu.",
            metode_perhitungan="Verifikasi lebih dulu klasifikasi hukumnya (simpanan lama vs barang hilang vs mineral vs cagar budaya vs tanah orang lain). Jika terverifikasi sebagai rikaz sah milik penemu, zakat = nilai bersih × 20%.",
            contoh_wajib={
                "label": "Simpanan koin tua terpendam senilai Rp10 juta di tanah sendiri, tanpa pemilik teridentifikasi, bukan cagar budaya",
                "summary": f"Seluruh prasyarat hukum dan klasifikasi terpenuhi.",
                "calculation": f"Rp10.000.000 × {rikaz_rate} = Rp2.000.000.",
            },
            contoh_belum_wajib={
                "label": "Menemukan dompet/perhiasan modern jatuh di halaman umum",
                "summary": "Tergolong luqatah (barang temuan/hilang yang harus diumumkan kepada pemiliknya sesuai hadis Bukhari 2436), bukan rikaz yang langsung dizakati 20%.",
            },
            contoh_khusus={
                "label": "Temuan di tanah milik orang lain atau mengandung status cagar budaya",
                "summary": "Jika status hak atas tanah/benda berstatus sengketa atau berpotensi dilindungi UU Cagar Budaya No. 11/2010, sistem menahan kesimpulan wajib 20% untuk konfirmasi otoritas/ahli.",
            },
            kesalahan_umum=[
                "Langsung mengenakan 20% kepada setiap barang berharga yang digali atau ditemukan tanpa memeriksa apakah itu barang hilang modern, cagar budaya, atau mineral alami.",
            ],
            perbedaan_fikih=[
                "Perbedaan ulama mengenai status rikaz yang ditemukan di tanah milik orang lain atau tanah negara (sebagian mengalokasikan ke pemilik tanah terdahulu atau peraturan perundang-undangan negara setempat seperti UU Cagar Budaya).",
            ],
            parameter_ids=["P27"],
            source_ids=["S02", "S14", "S25", "S55", "S56"],
            passage_ids=["SRC_PMA52_P2", "S55-3f8a4600be"],
            cta={"module": "RIK", "label": "Periksa Klasifikasi Temuan", "href": "#penilaian/RIK"},
        ),
        dict(
            id="perusahaan",
            title="Zakat Perusahaan (Korporasi & Badan Usaha)",
            subtitle="PT, CV, Koperasi, atau syirkah: metode aktiva lancar neto maupun laba bersih & porsi kepemilikan Muslim",
            module="CORP",
            nature="KETETAPAN_SYARI",
            pengertian="Zakat atas kekayaan atau hasil bersih badan usaha yang memenuhi syarat subjek hukum (kepemilikan Muslim penuh maupun campuran), nisab setara 85 gram emas, dan haul 1 tahun Hijriah sesuai UU No. 23/2011 dan Keputusan Ijtima Ulama VII MUI Tahun 2021.",
            objek_termasuk=[
                "Perusahaan perdagangan dan manufaktur: dihitung atas modal kerja / aktiva lancar bersih (persediaan + kas + piutang tertagih − utang jangka pendek jatuh tempo)",
                "Perusahaan jasa, properti sewa, atau digital (Al-Mustaghallat): dihitung atas laba bersih tahunan sebelum pajak sesuai laporan keuangan",
                "Badan usaha kepemilikan campuran (mis. 70% saham milik Muslim): dihitung proporsional atas porsi hak milik Muslim setelah dikonfirmasi dalam RUPS/keputusan pemilik",
            ],
            objek_terkecuali=[
                "Aset tetap operasional seperti gedung kantor, pabrik, mesin produksi, dan kendaraan dinas (pada metode aktiva lancar neto)",
                "Porsi modal/saham milik pemilik non-Muslim pada perusahaan kepemilikan campuran",
                "Kepemilikan saham pribadi atas perusahaan yang TERBUKTI sudah menunaikan zakat tingkat korporasi (dicegah dari zakat ganda di modul Saham)",
            ],
            syarat_kewajiban=[
                "Bentuk badan hukum jelas (PT/CV/Koperasi/Syirkah) & bidang usaha halal",
                "Porsi kepemilikan Muslim terkonfirmasi (100% atau proporsi campuran > 0 s.d. < 1)",
                f"Dasar porsi Muslim mencapai nisab setara {corp_nisab_g} emas pada harga pasar acuan ({_idr(sim_85g)} pada simulasi Rp1,5 jt/g)",
                f"Entitas/modal usaha berjalan genap {haul_str}",
            ],
            nisab=f"Setara {corp_nisab_g} emas murni (P46) dikonversi ke Rupiah menggunakan harga emas Antam/resmi acuan tanggal penilaian (P34).",
            haul_waktu=f"Wajib haul {haul_str} penuh (P31) sesuai tahun tutup buku atau kepemilikan entitas.",
            kadar=f"{corp_rate} untuk tahun Hijriah atau 2,575% untuk pembukuan Masehi (P47 & S58) dikalikan porsi hak milik Muslim atas basis yang memenuhi syarat.",
            metode_perhitungan=(
                "Tentukan metode dari sektor usaha (S58 BAZNAS): (a) Dagang/Manufaktur/Properti Jual/Keuangan memakai "
                "Aktiva Lancar Neto (kas + persediaan layak jual + piutang tertagih + investasi jangka pendek − bunga non-halal) "
                "dikurangi utang usaha jatuh tempo, cicilan 1 tahun, uang muka pelanggan, dan kewajiban pajak usaha terutang; "
                "atau (b) Jasa/RS/Properti Sewa memakai Laba Bersih tahunan (Al-Mustaghallat). "
                "Kalikan basis bersih dengan fraksi kepemilikan Muslim; bila >= nisab 85 g emas dan genap haul, kalikan 2,5% (Hijriah) atau 2,575% (Masehi)."
            ),
            contoh_wajib={
                "label": "PT Perdagangan 70% Muslim: aktiva lancar bersih Rp200 jt; atau PT Jasa laba bersih Rp300 jt (70% Muslim)",
                "summary": f"Dagang: 70% × Rp200 jt = Rp140 jt (>= nisab simulasi {_idr(sim_85g)}). Jasa: 70% × Rp300 jt = Rp210 jt.",
                "calculation": "Dagang 70%: Rp140.000.000 × 2,5% = Rp3.500.000. Jasa 70%: Rp210.000.000 × 2,5% = Rp5.250.000.",
            },
            contoh_belum_wajib={
                "label": "Badan usaha 100% milik non-Muslim atau porsi bersih Muslim di bawah 85 g emas",
                "summary": "Jika fraksi kepemilikan Muslim 0 atau nilai porsi hak milik Muslim masih di bawah nilai 85 g emas pada tanggal penilaian, kewajiban zakat perusahaan belum terpenuhi.",
            },
            contoh_khusus={
                "label": "Pencegahan zakat ganda (Anti-Double Zakat) dengan modul Saham pemegang saham",
                "summary": "Jika perusahaan menyatakan sudah menunaikan zakat di tingkat entitas korporasi, sistem menandai status perlindungan anti-zakat-ganda agar pemegang saham tidak membayarkan zakat dua kali atas ekuitas yang sama.",
            },
            kesalahan_umum=[
                "Menghitung zakat dari total aset termasuk nilai bangunan pabrik, mesin, atau seluruh utang tanpa mengurangkan kewajiban jangka pendek.",
                "Menarik zakat atas 100% aset perusahaan yang sebagian pemegang sahamnya non-Muslim tanpa mengalikan fraksi kepemilikan Muslim, atau menarik zakat lagi di level pribadi pemegang saham padahal PT sudah berzakat.",
            ],
            perbedaan_fikih=[
                "Ijtima Ulama VII Komisi B2 (2021) dan Muktamar Fikih Zakat Internasional (1984) membolehkan perusahaan menjadi muzaki badan hukum tersendiri atas kesepakatan RUPS/anggaran dasar, serta membedakan basis aktiva lancar neto (dagang/industri) dari laba bersih Al-Mustaghallat (jasa).",
                "Catatan perpajakan: UU No. 23 Tahun 2011 Pasal 22 menyebut zakat badan yang dibayar ke BAZNAS/LAZ resmi dapat menjadi pengurang penghasilan kena pajak (PKP) sesuai ketentuan perpajakan yang berlaku.",
            ],
            parameter_ids=["P46", "P47", "P31", "P34"],
            source_ids=["S01", "S02", "S43", "S58", "SRC_UU_23_2011"],
            passage_ids=["SRC_UU_23_P1", "PSG_CORP_MIXED_OWNERSHIP", "PSG_CORP_NET_ASSETS_VS_PROFIT", "PSG_UU23_2011_TAX_DEDUCT"],
            cta={"module": "CORP", "label": "Nilai Zakat Perusahaan", "href": "#penilaian/CORP"},
        ),
    ]

    categories = []
    for cat in categories_raw:
        refs = _resolve_sources(cat["source_ids"], cat["passage_ids"], sources, passages)
        categories.append(
            {
                **cat,
                "nature_label": NATURE_META[cat["nature"]]["label"],
                "parameters": _live_params(params, cat["parameter_ids"]),
                "sources": refs["sources"],
                "passages": refs["passages"],
            }
        )

    contextual_help = {
        "fields": {
            "INC:amount": {
                "title": "Penghasilan bruto",
                "summary": f"Standar SK Ketua BAZNAS No. 15 Tahun 2026 menghitung {inc_rate} dari penghasilan bruto (sebelum potongan pengeluaran/cicilan pribadi).",
                "why_needed": f"Dibandingkan dengan nisab bulanan {inc_monthly} untuk menilai apakah zakat sudah jatuh tempo saat diterima.",
                "topic_id": "penghasilan",
                "parameter_ids": ["P26", "P24"],
            },
            "held": {
                "title": "Haul (lama kepemilikan penuh)",
                "summary": f"Harta simpanan, niaga, dan ternak membutuhkan masa kepemilikan penuh {haul_str} (±354 hari) sambil mencapai nisab.",
                "why_needed": "Dipakai sistem kalender Hijriah untuk menguji apakah kewajiban sudah jatuh tempo atau baru proses berjalan.",
                "topic_id": "apa-itu-haul",
                "parameter_ids": ["P31"],
            },
            "MET:purity": {
                "title": "Kadar kemurnian / karat emas",
                "summary": "Emas 24K bernilai kemurnian 1 (100%); 22K ≈ 0,9167; 18K = 0,75. Perak murni = 1.",
                "why_needed": f"Zakat emas dihitung dari berat emas MURNI (bukan berat paduan kotor) terhadap nisab {gold_g}.",
                "topic_id": "emas-perak-logam",
                "parameter_ids": ["P01"],
            },
            "TRD:inventory": {
                "title": "Aktiva lancar usaha (persediaan barang dagangan)",
                "summary": "Nilai pasar barang dagangan yang siap dijual. Jangan masukkan nilai ruko, kendaraan pengiriman, atau mesin kerja tetap.",
                "why_needed": "Aset tetap operasional dikecualikan dari dasar zakat perniagaan; hanya modal kerja lancar yang dihitung.",
                "topic_id": "perniagaan",
                "parameter_ids": ["P07", "P08"],
            },
            "TRD:operating_cash": {
                "title": "Kas & bank operasional usaha",
                "summary": "Saldo kas tunai dan rekening bisnis yang dipakai memutar usaha. Hindari memasukkan saldo rekening yang sama dua kali di modul Tabungan.",
                "why_needed": "Mencegah penghitungan ganda aset yang identik antar modul Perniagaan dan Tabungan.",
                "topic_id": "perniagaan",
                "parameter_ids": ["P07"],
            },
            "TRD:receivables": {
                "title": "Piutang usaha",
                "summary": "Tagihan kepada pembeli/klien yang jelas dan diyakini lancar tertagih. Piutang macet tidak otomatis ditambahkan sebagai harta siap zakat.",
                "why_needed": "Hanya piutang yang masih realistis dicairkan yang menambah modal kerja bersih perniagaan.",
                "topic_id": "perniagaan",
                "parameter_ids": ["P07"],
            },
            "MON:custody_amount": {
                "title": "Dana titipan milik orang lain",
                "summary": "Uang titipan teman, dana arisan, atau kas organisasi yang berada di rekening Anda tetapi bukan milik pribadi Anda.",
                "why_needed": "Syarat milik penuh mengeluarkan dana titipan dari saldo pribadi sebelum dibandingkan dengan nisab.",
                "topic_id": "kepemilikan-penuh",
                "parameter_ids": ["P05"],
            },
            "MON:intent": {
                "title": "Tujuan kepemilikan saham",
                "summary": "Saham untuk jual-beli jangka pendek (trading) memakai nilai pasar bersih, sedangkan investasi dividen jangka panjang menilai laba/komponen aset lancar dan status zakat emiten.",
                "why_needed": "Menentukan metode penilaian hukum saham yang sah sesuai keputusan Ijtima Ulama VII B2.",
                "topic_id": "saham-surat-berharga",
                "parameter_ids": ["P05", "P06"],
            },
            "RIK:kind": {
                "title": "Mengapa tidak semua barang temuan itu rikaz",
                "summary": "Hanya harta terpendam lama tanpa pemilik (bukan dompet hilang/luqatah, mineral tambang, atau cagar budaya) yang dikenai kadar 20%.",
                "why_needed": "Menentukan apakah objek masuk tarif 20% (rikaz), pertambangan 2,5%, atau wajib dikembalikan/diamankan sesuai hukum.",
                "topic_id": "rikaz",
                "parameter_ids": ["P27"],
            },
            "AGR:irrigation": {
                "title": "Jenis pengairan pertanian",
                "summary": f"Pengairan alami/tadah hujan dikenai kadar {rate_rain}, sedangkan irigasi yang membutuhkan biaya pompa/air dikenai kadar {rate_irrig}.",
                "why_needed": "Perbedaan hadis Sahih al-Bukhari 1483 tentang keringanan biaya pengairan petani.",
                "topic_id": "pertanian",
                "parameter_ids": ["P10", "P11"],
            },
            "LIV:husbandry": {
                "title": "Pola pemeliharaan hewan ternak",
                "summary": "Tabel ekor gembala berlaku khusus untuk ternak yang digembalakan bebas di padang umum (sa'imah). Ternak kandang untuk dijual diarahkan ke usaha perniagaan.",
                "why_needed": "Mengubah apakah kelompok dinilai menurut paket ekor ternak atau diarahkan ke telaah usaha perniagaan.",
                "topic_id": "peternakan",
                "parameter_ids": ["P12", "P13", "P15"],
            },
            "LIV:livestock_standard": {
                "title": "Standar jadwal Sapi, Kerbau, & Domba Indonesia",
                "summary": "Secara bawaan formulir Peternakan mengaktifkan Panduan BAZNAS & Hadis 30/40 untuk Sapi (30–129), Kerbau (30–89), dan Domba (40–400). Opsi Lampiran PMA 69/2015 tersedia untuk perbandingan studi teks regulasi.",
                "why_needed": "Memastikan ternak yang umum dipelihara di Indonesia langsung terhitung menggunakan tabel BAZNAS dalam mesin Pellet.",
                "topic_id": "peternakan",
                "parameter_ids": ["P13", "P15"],
            },
            "FIT:local_tariff_region_code": {
                "title": "Tarif uang zakat fitrah daerah (SK BAZNAS)",
                "summary": "Pilih provinsi atau Nasional saat menunaikan fitrah berupa uang agar sistem mencocokkan SK nominal per jiwa yang sah (mis. Nasional Rp50.000, Jawa Barat Bandung Rp40.000, Jawa Timur Pacitan Rp44.800).",
                "why_needed": "Menghindari penebakan nilai uang fitrah tanpa dasar SK resmi daerah setempat.",
                "topic_id": "fitrah",
                "parameter_ids": ["P30", "P45"],
            },
            "CORP:kind": {
                "title": "Bidang usaha & basis perhitungan perusahaan",
                "summary": "Perusahaan perdagangan/manufaktur memakai aktiva lancar neto (persediaan + kas + piutang − utang pendek), sedangkan perusahaan jasa/digital memakai laba bersih sebelum pajak (Al-Mustaghallat).",
                "why_needed": "Menentukan cabang kebijakan OWL yang tepat (`CORP_NET_ASSETS` vs `CORP_NET_PROFIT`) sesuai keputusan Ijtima Ulama VII.",
                "topic_id": "perusahaan",
                "parameter_ids": ["P46", "P47"],
            },
            "CORP:fraction": {
                "title": "Porsi kepemilikan Muslim pada perusahaan (0–1)",
                "summary": "Isi 1 jika 100% saham/modal milik Muslim, atau desimal (misal 0.7 untuk 70% Muslim) agar non-Muslim tidak ikut terbebani zakat perusahaan.",
                "why_needed": "Pellet memakai fraksi ini (`SW_CORP_MIXED_OWNERSHIP_SUBJECT`) untuk menghitung basis proporsional.",
                "topic_id": "perusahaan",
                "parameter_ids": ["P46", "P47"],
            },
            "CORP:entity_zakat_settled": {
                "title": "Pencegahan zakat ganda tingkat perusahaan vs pemegang saham",
                "summary": "Centang Ya jika perusahaan membayarkan zakatnya langsung di tingkat entitas sehingga porsi pemegang saham Muslim tidak terkena zakat dua kali.",
                "why_needed": "Mengaktifkan aturan `SW_CORP_ANTI_DOUBLE_ZAKAT` pada hubungan portofolio Saham & Perusahaan.",
                "topic_id": "perusahaan",
                "parameter_ids": ["P47"],
            },
            "price": {
                "title": "Harga acuan untuk menghitung batas nisab (Rupiah)",
                "summary": f"Dibutuhkan untuk mengonversi nisab fisik ({gold_g} emas atau {paddy_nisab} gabah) ke Rupiah pada tanggal penilaian Anda.",
                "why_needed": "Jika kosong, sistem tidak akan menebak harga dan tidak mengklaim nilai zakat Rp0.",
                "topic_id": "apa-itu-nisab",
                "parameter_ids": ["P01", "P34", "P35"],
            },
            "debt": {
                "title": "Utang usaha jatuh tempo",
                "summary": "Utang kepada pemasok atau kewajiban usaha jangka pendek yang jatuh tempo mengurangi aktiva lancar usaha sebelum dibandingkan dengan nisab.",
                "why_needed": "Mencerminkan modal kerja bersih riil yang dimiliki entitas usaha.",
                "topic_id": "pengaruh-utang",
                "parameter_ids": ["P07"],
            },
            "personal_debt": {
                "title": "Utang pribadi yang dilaporkan",
                "summary": "Utang konsumtif jangka panjang tidak otomatis memotong seluruh simpanan; catat hanya jika relevan agar ditelaah batas kebijakannya.",
                "why_needed": "Membedakan utang usaha jangka pendek dari kewajiban pribadi yang memicu catatan telaah.",
                "topic_id": "pengaruh-utang",
                "parameter_ids": ["P05"],
            },
        },
        "criteria": {
            "subject_eligibility": {
                "title": "Tentang kelayakan subjek muzaki",
                "explanation": "Kewajiban zakat bergantung pada status Muslim dan kelayakan subjek sesuai kategori; kasus anak/di bawah perwalian memiliki aturan khusus dengan wali.",
                "next_step": "Periksa bagian Konteks Penilaian bila menilai harta milik anak atau pihak di bawah perwalian.",
                "topic_id": "siapa-wajib-zakat",
            },
            "full_ownership": {
                "title": "Mengapa kepemilikan penuh disyaratkan",
                "explanation": "Dana titipan orang lain, pinjaman, atau aset yang masih disengketakan belum menjadi hak milik penuh Anda sehingga belum masuk dasar wajib pribadi.",
                "next_step": "Pisahkan jumlah titipan dari saldo pribadi atau selesaikan status sengketa sebelum menilai kewajiban.",
                "topic_id": "kepemilikan-penuh",
            },
            "lawful_source": {
                "title": "Syarat kehalalan sumber harta",
                "explanation": "Hanya harta yang diperoleh secara halal dan sah yang wajib dizakati; aset dari sumber non-halal tidak dibersihkan melalui zakat biasa.",
                "next_step": "Pastikan sumber perolehan atau sektor instrumen investasi sesuai syariat.",
                "topic_id": "apakah-semua-harta-wajib",
            },
            "nisab": {
                "title": "Mengapa batas nisab belum terpenuhi atau belum dapat dipastikan",
                "explanation": "Nisab adalah ambang minimal wajib zakat. Jika aset di bawah nisab, tidak ada kewajiban zakat saat ini; jika harga acuan atau kadar masih kosong, nilainya tidak dapat dihitung.",
                "next_step": "Periksa nilai ambang nisab yang berlaku atau lengkapi harga emas/gabah acuan pada formulir.",
                "topic_id": "apa-itu-nisab",
            },
            "income:nisab": {
                "title": "Belum wajib untuk bulan ini — cek akumulasi tahunan",
                "explanation": f"Penerimaan bulan ini berada di bawah nisab bulanan {inc_monthly}, sehingga tidak ada zakat bulanan yang harus dibayar hanya dari nominal ini. Namun menurut SK BAZNAS & Fatwa MUI 3/2003, gaji bulanan kecil tetap wajib zakat jika ada tambahan lain di bulan ini atau total 12 bulan setahun mencapai nisab tahunan {inc_annual}.",
                "next_step": f"Jika tidak ada penerimaan tambahan bulan ini dan total penghasilan setahun Anda tetap di bawah {inc_annual}, kewajiban zakat penghasilan belum berlaku.",
                "topic_id": "beda-belum-wajib-dan-belum-ditentukan",
            },
            "haul": {
                "title": "Mengapa syarat haul belum terpenuhi atau masih perlu bukti",
                "explanation": f"Kategori simpanan/usaha menuntut kepemilikan penuh {haul_str} penuh sambil terus memenuhi nisab. Harta baru atau saldo yang sempat anjlok belum jatuh tempo wajib.",
                "next_step": "Pastikan tanggal mulai kepemilikan dan kontinuitas saldo di atas nisab tercatat jelas.",
                "topic_id": "apa-itu-haul",
            },
            "category_scope": {
                "title": "Penentuan metode & cakupan kategori",
                "explanation": "Beberapa jenis objek (seperti tujuan saham, campuran pengairan, perhiasan harian, atau barang temuan) menentukan tarif yang berbeda dan tidak bisa ditebak.",
                "next_step": "Jawab pertanyaan lanjutan yang muncul agar sistem menetapkan metode penilaian yang tepat.",
                "topic_id": "penggabungan-harta",
            },
            "surplus": {
                "title": "Syarat kelebihan kebutuhan pokok (Fitrah)",
                "explanation": "Zakat fitrah hanya diwajibkan jika keluarga memiliki kelebihan bahan makanan pokok untuk malam dan hari Idulfitri.",
                "next_step": "Konfirmasikan status kecukupan pangan hari raya pada formulir Zakat Fitrah.",
                "topic_id": "fitrah",
            },
        },
    }

    comparison_examples = [
        {
            "id": "ex-nisab-ya-haul-belum",
            "title": "Nisab terpenuhi, tetapi haul belum terpenuhi",
            "scenario": "Simulasi tabungan pribadi Rp150.000.000 pada asumsi harga emas Rp1.500.000/gram (nisab 85 g = " + _idr(sim_85g) + "), namun baru dimiliki 3 bulan Hijriah.",
            "outcome_label": "Belum wajib saat ini (NOT_ESTABLISHED)",
            "amount_display": "Rp0 (belum jatuh tempo)",
            "explanation": f"Nominal saldo melampaui nisab {gold_g}, tetapi syarat masa kepemilikan penuh {haul_str} belum genap. Sistem tidak memajukan kewajiban sebelum haul selesai.",
            "topic_id": "apa-itu-haul",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-nisab-belum",
            "title": "Nisab tidak terpenuhi",
            "scenario": "Simulasi panen 600 kg gabah tadah hujan vs nisab pertanian " + paddy_nisab + " gabah.",
            "outcome_label": "Belum wajib zakat (NOT_ESTABLISHED)",
            "amount_display": "0 kg (tidak dikenakan zakat)",
            "explanation": f"Hasil panen masih kurang 53 kg dari ambang batas minimum {paddy_nisab} pada hari panen, sehingga tidak wajib zakat pertanian.",
            "topic_id": "pertanian",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-keduanya-terpenuhi",
            "title": "Nisab dan haul sama-sama terpenuhi",
            "scenario": f"Simulasi tabungan pribadi Rp150.000.000 bertahan >= {_idr(sim_85g)} secara konsisten selama genap {haul_str}.",
            "outcome_label": "Wajib ditetapkan (ESTABLISHED)",
            "amount_display": f"{_idr(sim_150m_zakat)} ({rate_maal} × Rp150.000.000)",
            "explanation": "Baik syarat milik penuh, kehalalan, nisab 85 g emas, maupun kontinuitas 12 bulan Hijriah terpenuhi lengkap.",
            "topic_id": "uang-tabungan",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-data-belum-cukup",
            "title": "Data belum cukup (bukan ditaksir Rp0)",
            "scenario": f"Freelancer menerima total Rp6.000.000 dalam satu bulan (di bawah nisab bulanan {inc_monthly}), tanpa diketahui total penghasilan 12 bulan setahun.",
            "outcome_label": "Belum dapat ditentukan (UNDETERMINED)",
            "amount_display": "Menunggu fakta tambahan (BUKAN Rp0)",
            "explanation": f"Meskipun di bawah nisab bulanan {inc_monthly}, sistem tidak membebaskan kewajiban tahunan karena akumulasi setahun masih bisa mencapai {inc_annual}.",
            "topic_id": "beda-belum-wajib-dan-belum-ditentukan",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-penghasilan-tanpa-haul",
            "title": "Penghasilan tanpa syarat haul tahunan",
            "scenario": f"Gaji Rp10.000.000 diterima pada 14 Desember 2026 (nisab bulanan SK 15/2026 = {inc_monthly}).",
            "outcome_label": "Wajib ditetapkan saat diterima (ESTABLISHED)",
            "amount_display": f"{_idr(sim_10m_zakat)} ({inc_rate} × Rp10.000.000)",
            "explanation": "Karena sudah mencapai nisab bulanan pada tanggal terima, penghitungan langsung berlaku tanpa menunggu akhir bulan atau 1 tahun Hijriah.",
            "topic_id": "penghasilan",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-emas-simpanan-vs-dagang",
            "title": "Emas simpanan vs emas stok perniagaan",
            "scenario": "Kepemilikan 60 gram emas simpanan pribadi (tujuan tabungan) di samping 40 gram emas milik usaha untuk dijual kembali.",
            "outcome_label": "Dinilai terpisah sesuai tujuan ekonomi",
            "amount_display": "60 g belum capai nisab emas; 40 g masuk neraca usaha",
            "explanation": "Tujuan ekonomi mengubah klasifikasi dan basis hukum: emas simpanan diukur dalam gram murni terhadap 85 g, sedangkan emas dagangan dinilai mengikuti aktiva lancar perniagaan.",
            "topic_id": "emas-perak-logam",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-tabungan-vs-titipan",
            "title": "Tabungan pribadi vs dana titipan orang lain",
            "scenario": "Saldo rekening tercatat Rp150.000.000 yang mencakup Rp20.000.000 titipan pihak lain (genap haul, emas Rp1,5 juta/g).",
            "outcome_label": "Titipan dikecualikan sekali sebelum uji nisab",
            "amount_display": f"{_idr(sim_130m_zakat)} (dari saldo bersih Rp130.000.000)",
            "explanation": "Dana titipan Rp20 juta tidak memenuhi syarat milik penuh sehingga dikeluarkan terlebih dahulu, menyisakan Rp130 juta (bila dilapor terpisah, tidak dikurangi dua kali).",
            "topic_id": "kepemilikan-penuh",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-irigasi-pertanian",
            "title": "Perbedaan tarif pengairan pertanian",
            "scenario": f"Panen 1.000 kg gabah (>= nisab {paddy_nisab}) dengan dua kondisi pengairan yang berbeda.",
            "outcome_label": f"{rate_rain} (tadah hujan) vs {rate_irrig} (irigasi berbiaya)",
            "amount_display": f"{_fmt_num(sim_agri_rain)} kg vs {_fmt_num(sim_agri_irrig)} kg gabah",
            "explanation": "Biaya pengairan yang dikeluarkan petani secara eksplisit menurunkan kadar zakat dari sepersepuluh (10%) menjadi setengah sepersepuluh (5%) sesuai Bukhari 1483.",
            "topic_id": "pertanian",
            "is_hypothetical_simulation": True,
        },
        {
            "id": "ex-tujuan-saham",
            "title": "Perbedaan tujuan kepemilikan saham",
            "scenario": "Saham trading jangka pendek Rp100 juta baru 14 hari vs saham investasi jangka panjang jasa dengan laba hak pemegang Rp160 juta (genap haul).",
            "outcome_label": "Metode berbeda karena tujuan ekonomi berbeda",
            "amount_display": f"Trading 14 hari: Rp0 · Investasi jasa genap haul: Rp4.000.000",
            "explanation": "Saham trading memakai nilai pasar seperti barang niaga, sedangkan saham investasi memeriksa jenis sektor, basis laba/aktiva lancar, serta status zakat di level emiten.",
            "topic_id": "saham-surat-berharga",
            "is_hypothetical_simulation": True,
        },
    ]

    return {
        "version": "2.1.0",
        "disclaimer": (
            "Seluruh harga simulasi (seperti asumsi harga emas Rp1.500.000/gram atau harga gabah Rp8.000/kg) "
            "dan contoh angka bersifat ilustrasi edukatif — bukan ketetapan hukum pribadi maupun nilai pasar resmi saat ini."
        ),
        "natures": NATURE_META,
        "dashboard_faq_ids": [
            "apa-itu-zakat",
            "beda-fitrah-maal",
            "apa-itu-nisab",
            "apa-itu-haul",
            "tabungan-dari-gaji",
            "beda-belum-wajib-dan-belum-ditentukan",
        ],
        "concepts": concepts,
        "categories": categories,
        "contextual_help": contextual_help,
        "comparison_examples": comparison_examples,
    }
