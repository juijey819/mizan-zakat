from collections import defaultdict
from dataclasses import dataclass
from .contracts import ENTITY_IDS
from .engine import EngineError
from .registry import METHODS
from .policy import CLASSIFICATION_RULES
from .rules import CLASS_RULES, reason, execute

CATEGORY_SOURCES = {k: v["evidence"] for k, v in METHODS["categories"].items()}
ASSET_KINDS = {
    "GOLD": "GoldAsset",
    "SILVER": "SilverAsset",
    "OTHER_PRECIOUS_METAL": "OtherMetalAsset",
    "CASH": "CashAsset",
    "BANK_BALANCE": "SavingsAsset",
    "DEPOSIT": "DepositAsset",
    "EWALLET": "CashAsset",
    "SHARE": "ShareAsset",
    "SUKUK": "SecurityAsset",
    "MUTUAL_FUND": "FundAsset",
}
ANCESTOR = {
    "GoldAsset": "MetalAsset",
    "SilverAsset": "MetalAsset",
    "OtherMetalAsset": "MetalAsset",
    "CashAsset": "MoneyAsset",
    "SavingsAsset": "MoneyAsset",
    "DepositAsset": "MoneyAsset",
    "ShareAsset": "SecurityAsset",
    "FundAsset": "SecurityAsset",
    "ReportedPaddyOutput": "AgriculturalOutput",
    "ReportedExtractionOutput": "MiningOutput",
    "ProfessionalIncomeEvent": "IncomeEvent",
    "DigitalIncomeEvent": "IncomeEvent",
    "CulturedFishOutput": "FisheryOutput",
    "CaughtFishOutput": "FisheryOutput",
    "BuffaloHerd": "LivestockAsset",
    "SheepHerd": "LivestockAsset",
}
RECORDS = (
    "assets",
    "fitrah_requests",
    "harvests",
    "herds",
    "fisheries",
    "mining_records",
    "businesses",
    "income_events",
    "found_objects",
)


@dataclass
class Item:
    collection: str
    id: str
    index: int
    row: dict
    subject: str
    rid: str

    @property
    def pointer(self):
        return f"/{self.collection}/{self.index}"


def collect(case):
    items, seen, conflicts, duplicates = [], {}, set(), defaultdict(list)
    for collection in RECORDS:
        for i, row in enumerate(case.get(collection, [])):
            identity = row[ENTITY_IDS[collection]]
            owner = row.get("owner", {}).get("subject_id")
            subject = owner or row.get("subject_id") or row["payer_subject_id"]
            item = Item(collection, identity, i, row, subject, f"classification-{len(items) + 1}")
            key = (collection, identity)
            if key in seen:
                duplicates[key].append(item.pointer)
                if row != seen[key].row:
                    conflicts.add(key)
                continue
            seen[key] = item
            items.append(item)
    return items, conflicts, duplicates


def _classification_narrative(item, selection, candidates, recommended_branch, disposition):
    row = item.row
    col = item.collection
    facts_used = []
    alternatives = [c for c in candidates if c != selection]
    follow_up = []
    if col == "assets":
        kind = row.get("kind", "UNKNOWN")
        purpose = row.get("purpose", "UNKNOWN")
        rel = row.get("owner", {}).get("relationship", "UNKNOWN")
        facts_used.extend([f"jenis aset={kind}", f"tujuan={purpose}", f"hak={rel}"])
        if row.get("pledge", {}).get("state") == "PLEDGED":
            facts_used.append("status=GADAI_SYARIAH")
        if kind in {"GOLD", "SILVER", "OTHER_PRECIOUS_METAL"}:
            if purpose == "RESALE":
                explanation = (
                    "Logam mulia yang diniatkan untuk diperjualbelikan diklasifikasikan ke harta perniagaan, "
                    "bukan kelompok simpanan logam pribadi."
                )
                consequences = "Masuk lingkup Trade/Perniagaan (basis aktiva lancar neto dikurangi utang dagang, nisab setara 85 g emas)."
                follow_up.append("Lengkapi neraca usaha, nilai persediaan, kewajiban jangka pendek, dan akhir siklus operasi.")
                alternatives = sorted(set(alternatives) | {"gold" if kind == "GOLD" else "silver"})
            elif (row.get("metal") or {}).get("use_pattern") == "REGULAR_USE":
                explanation = "Perhiasan logam untuk pemakaian harian wajar memerlukan telaah batas pemakaian wajar vs simpanan."
                consequences = "Perhitungan ditahan (REVIEW_REQUIRED) hingga status pemakaian wajar/simpanan dikonfirmasi."
                follow_up.append("Pastikan apakah perhiasan hanya dipakai wajar harian atau melampaui kewajaran/disimpan.")
            else:
                if purpose == "UNKNOWN":
                    explanation = "Berat logam saja belum menjelaskan apakah harta ini simpanan, perhiasan atau barang dagangan."
                    consequences = "Tentukan tujuan setiap kepemilikan sebelum menggabungkan beratnya."
                elif kind == "OTHER_PRECIOUS_METAL":
                    explanation = "Logam ini dinilai berdasarkan nilai kepemilikan dan harga acuan emas."
                    consequences = "Periksa nilai pasar pada tanggal penilaian dan riwayat kepemilikan."
                else:
                    explanation = "Logam simpanan dinilai dengan menggabungkan berat murni logam sejenis milik pemilik yang sama."
                    consequences = "Periksa berat, kadar kemurnian dan tanggal perolehan setiap bagian. Pisahkan stok untuk dijual."
        elif kind in {"CASH", "BANK_BALANCE", "DEPOSIT", "EWALLET"}:
            if rel in {"CUSTODY", "BORROWED"}:
                explanation = (
                    "Dana berstatus titipan atau pinjaman pihak lain bukan milik penuh pemegang rekening "
                    "sehingga dikeluarkan dari basis zakat pemilik."
                )
                consequences = "Pisahkan dana ini dari tabungan pribadi agar tidak dihitung dua kali."
            else:
                explanation = "Saldo ini termasuk uang dan tabungan. Rekening, kas dan dompet digital milik orang yang sama dapat dinilai bersama agar batas minimum tidak diuji per rekening."
                consequences = "Nilai yang dibandingkan dengan nisab adalah saldo pribadi. Periksa juga apakah saldo itu bertahan selama satu tahun Hijriah."
                if row.get("custody_amount") and row["custody_amount"].get("value") not in (None, "0"):
                    facts_used.append(f"titipan_tercampur={row['custody_amount']['value']} IDR")
                    consequences += " Porsi dana titipan di dalamnya dikeluarkan sebelum menghitung basis bersih."
        elif kind in {"SHARE", "SUKUK", "MUTUAL_FUND"}:
            sec = row.get("security") or {}
            intent = sec.get("holding_intent", "UNKNOWN")
            sector = sec.get("issuer_sector", "UNKNOWN")
            facts_used.extend([f"tujuan_saham={intent}", f"sektor_emiten={sector}"])
            if kind in {"SUKUK", "MUTUAL_FUND"}:
                explanation = "Instrumen sukuk atau reksa dana memerlukan penentuan akad dan komposisi aset dasar secara spesifik."
                consequences = "Berstatus belum didukung penuh untuk penghitungan otomatis (UNSUPPORTED/REVIEW_REQUIRED)."
            elif recommended_branch == "SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE":
                explanation = (
                    "Saham investasi jangka panjang pada sektor "
                    + {"INDUSTRY": "industri", "SERVICES": "jasa", "EXTRACTIVE": "ekstraktif"}[sector]
                    + " dinilai dari laba bersih yang menjadi hak pemegang sesuai metode al-mustaghallat."
                )
                consequences = "Basis = laba bersih/dividen hak pemegang (bukan seluruh nilai portofolio), nisab setara 85 g emas, kadar 2,5%, haul."
                alternatives = sorted(set(alternatives) | {"SHARE_MUI_TRADING_PLAIN"})
            elif recommended_branch == "SHARE_MUI_TRADING_PLAIN":
                explanation = "Saham tujuan jual-beli (trading) diperlakukan setara harta niaga berbasis nilai pasar saat haul."
                consequences = "Basis = nilai pasar seluruh lembar saham pada haul, nisab setara 85 g emas, kadar 2,5%."
                alternatives = sorted(set(alternatives) | {"SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE"})
            elif intent == "TRADING" and sector == "AGRICULTURE":
                explanation = "Saham diperdagangkan dan emitennya bergerak di pertanian."
                consequences = "Pengecualian haul pertanian dan metode jual beli perlu ditelaah bersama sebelum menghitung."
            elif intent == "UNKNOWN":
                explanation = "Instrumen dikenali sebagai saham. Tujuan kepemilikan belum diketahui."
                consequences = "Pilihan antara nilai pasar dan hasil investasi belum dapat ditentukan."
                follow_up.append("Apakah saham ini untuk jual beli atau investasi jangka panjang?")
            elif intent == "LONG_TERM" and sector == "UNKNOWN":
                explanation = "Tujuan investasi jangka panjang sudah dicatat. Sektor emiten belum diketahui."
                consequences = "Sektor emiten menentukan dasar penilaian."
                follow_up.append("Apa sektor usaha utama emiten saham ini?")
            else:
                explanation = "Belum ada metode saham yang terbukti sesuai dengan profil dan fakta ini."
                consequences = "Perlu telaah metode sebelum menentukan dasar perhitungan."
        else:
            explanation = f"Aset {kind} dipetakan menurut fungsi ekonominya."
            consequences = f"Mengikuti kategori {selection or 'tinjauan'}."
    elif col == "income_events":
        kind = row.get("kind", "UNKNOWN")
        facts_used.extend([f"jenis_penerimaan={kind}", f"tanggal={row.get('received_at')}"])
        if kind == "INTERNAL_TRANSFER":
            explanation = "Transfer antar rekening milik sendiri hanya memindahkan dana yang sudah ada, bukan penghasilan baru."
            consequences = "Dikeluarkan dari basis zakat pendapatan agar tidak dihitung ganda."
        elif kind == "LOAN_PROCEED":
            explanation = "Dana pinjaman tidak membentuk kepemilikan harta bersih baru untuk zakat penghasilan."
            consequences = "Tidak dihitung sebagai penghasilan kena zakat profesi."
        else:
            explanation = "Penghasilan dinilai dari penerimaan bruto dalam periode yang sama. Uang yang masih berupa perkiraan dipisahkan."
            consequences = "Periksa tanggal terima gaji, bonus dan honor. Tidak perlu menunggu satu tahun untuk penerimaan yang sudah mencapai nisab bulanan."
    elif col == "found_objects":
        ctx = row.get("context", "UNKNOWN")
        heritage = row.get("heritage_suspected", "UNKNOWN")
        land = row.get("land_ownership", "UNKNOWN")
        ident = row.get("identifiable_owner", "UNKNOWN")
        facts_used.extend([f"konteks={ctx}", f"dugaan_cagar_budaya={heritage}", f"lahan={land}", f"ciri_pemilik={ident}"])
        if ctx == "MINING_OUTPUT":
            explanation = "Temuan berupa mineral tambang alami bukan harta simpanan purba (rikaz), melainkan objek kajian Zakat Pertambangan."
            consequences = "Dialihkan ke analisis Zakat Pertambangan (kadar 2,5%, nisab setara 85 g emas), bukan rikaz 20%."
            follow_up.append("Lengkapi nilai bersih mineral dan bukti izin/hak penambangan melalui modul Pertambangan.")
            alternatives = sorted(set(alternatives) | {"mining"})
        elif heritage != "FALSE":
            explanation = "Temuan memiliki indikasi atau ketidakpastian cagar budaya (UU 11/2010)."
            consequences = "Perhitungan zakat ditahan; diarahkan untuk rujukan/verifikasi otoritas berwenang."
        elif ctx == "MODERN_LOST_ITEM" or ident == "TRUE":
            explanation = "Barang hilang modern atau benda yang memiliki ciri pemilik termasuk kandidat luqatah (wajib diumumkan kepada pemiliknya), bukan rikaz."
            consequences = "Tidak dikenai zakat rikaz 20%."
        elif land in {"OTHER_PERSON_LAND", "PUBLIC_OR_STATE_LAND"}:
            explanation = "Temuan berada pada tanah milik pihak lain atau tanah negara sehingga kepemilikan/porsi haknya harus diselesaikan terlebih dahulu."
            consequences = "Penetapan zakat ditahan hingga kejelasan hak atas tanah dan temuan terkonfirmasi."
            follow_up.append("Pastikan hak pemilik lahan atau izin otoritas atas benda temuan tersebut.")
        else:
            explanation = "Harta temuan purba terpendam di lahan sah tanpa ciri pemilik modern dan bebas cagar budaya diklasifikasikan sebagai rikaz."
            consequences = "Kadar 20% atas porsi hak sah tanpa syarat nisab maupun haul."
    elif col == "businesses":
        act = row.get("activity", "UNKNOWN")
        facts_used.append(f"aktivitas_usaha={act}")
        if selection == "corporate":
            legal = row.get("corporate_legal_form") or "Badan Usaha"
            facts_used.append(f"bentuk={legal}")
            if recommended_branch == "CORP_NET_PROFIT":
                explanation = f"{legal} di bidang jasa/teknologi dinilai dengan metode Zakat Perusahaan berbasis laba bersih sebelum pajak (al-mustaghallat)."
                consequences = "Basis = laba bersih × porsi kepemilikan Muslim, nisab setara 85 g emas, kadar 2,5%, haul 1 tahun Hijriah."
                alternatives = sorted(set(alternatives) | {"CORP_NET_ASSETS"})
            else:
                explanation = f"{legal} di bidang perdagangan/manufaktur dinilai dengan metode Zakat Perusahaan berbasis aktiva lancar neto (kas + persediaan + piutang tertagih − utang jangka pendek)."
                consequences = "Basis = aktiva lancar neto × porsi kepemilikan Muslim, nisab setara 85 g emas, kadar 2,5%, haul 1 tahun Hijriah."
                alternatives = sorted(set(alternatives) | {"CORP_NET_PROFIT"})
        else:
            activity = {"MANUFACTURING": "produksi barang", "BUSINESS_SERVICE": "penyediaan jasa", "TRADE": "perdagangan"}.get(act)
            explanation = f"Kegiatan utama berupa {activity}. Dasar usaha memakai aktiva lancar neto." if activity else "Kegiatan belum mengarah ke satu metode usaha."
            consequences = ("Nisab badan usaha jasa memakai nilai gabah." if act == "BUSINESS_SERVICE" else
                            "Nisab usaha ini memakai nilai emas. Alat kerja tetap dipisahkan dari persediaan." if activity else
                            "Tentukan aktivitas dan neraca setiap segmen secara terpisah.")
    elif col == "harvests":
        facts_used.extend([f"komoditas={row.get('commodity')}", f"irigasi={row.get('irrigation')}"])
        explanation = "Hasil panen pertanian dinilai per kejadian panen tanpa syarat haul."
        consequences = {"NATURAL_ONLY": "Pengairan alami mengarah ke kadar tadah hujan jika panen memenuhi nisab.",
                        "PAID_ONLY": "Pengairan berbiaya mengarah ke kadar irigasi berbiaya jika panen memenuhi nisab."}.get(
                            row.get("irrigation"), "Penetapan kadar pengairan perlu telaah.")
    elif col == "herds":
        facts_used.extend([f"spesies={row.get('species')}", f"pemeliharaan={row.get('husbandry')}", f"tujuan={row.get('purpose')}"])
        if selection == "trade":
            explanation = "Ternak yang digemukkan/dipelihara khusus untuk diperjualbelikan diklasifikasikan ke zakat perniagaan sesuai nilai pasar."
            consequences = "Memakai nisab setara 85 gram emas (bukan tabel ekor gembala) dengan kadar 2,5% atas nilai usaha bersih setelah haul."
        elif row.get("purpose") == "BREEDING" and row.get("husbandry") == "PUBLIC_GRAZING":
            explanation = "Ternak gembala umum (sa'imah) untuk pengembangbiakan dinilai menurut tabel ekor ternak."
            consequences = "Profil utama membatasi cabang ambigu PMA 69/2015, sedangkan profil BAZNAS/Fikih mengaktifkan tabel Sapi/Kerbau/Domba (LB34-LB51)."
        else:
            explanation = "Pola pemeliharaan dan tujuan ternak belum mendukung penggunaan tabel gembala."
            consequences = "Metode perlu ditelaah sebelum menetapkan zakat ternak."
    elif col == "fitrah_requests":
        facts_used.append(f"jiwa_tercatat={len(row.get('persons', []))}")
        explanation = "Permintaan Zakat Fitrah mengevaluasi jiwa yang masih hidup hingga batas akhir Ramadan dan memiliki kelebihan kebutuhan pokok."
        consequences = "Takaran 2,5 kg atau 3,5 liter beras/makanan pokok per jiwa (MUI 65/2022 alternatif 2,7 kg)."
    elif col == "fisheries":
        explanation = "Hasil tangkapan atau budidaya dinilai per kejadian panen."
        consequences = "Periksa nilai bagian milik Anda untuk panen ini dan pisahkan biaya yang memerlukan telaah."
    elif col == "mining_records":
        explanation = "Hasil ekstraksi dinilai berdasarkan hak atas hasil tambang."
        consequences = "Periksa porsi yang sah, bukti izin dan nilai hasil yang menjadi milik Anda."
    else:
        explanation = f"Entri dari {col} diklasifikasikan ke {selection or 'tinjauan'}."
        consequences = f"Mengikuti kebijakan kategori {recommended_branch or selection or 'belum ditentukan'}."
    return {
        "explanation": explanation,
        "facts_used": facts_used,
        "consequences": consequences,
        "recommended_branch": recommended_branch,
        "alternatives_considered": alternatives,
        "follow_up_needed": follow_up,
        "disposition": disposition,
    }


def record_facts(item, context, facts, probes):
    r, row = item.rid, item.row
    obj, snap = f"{r}-object", f"{r}-snapshot"
    facts.extend([(r, "type", "ClassificationResult"), (r, "resultContext", context)])
    cls = {
        "harvests": "ReportedPaddyOutput" if row.get("commodity") == "PADDY" else "AgriculturalOutput",
        "herds": {"BUFFALO": "BuffaloHerd", "SHEEP": "SheepHerd"}.get(row.get("species"), "LivestockAsset"),
        "fisheries": "CulturedFishOutput" if row.get("kind") == "AQUACULTURE" else "CaughtFishOutput",
        "mining_records": "ReportedExtractionOutput",
        "found_objects": "FoundObject",
    }.get(item.collection)
    if item.collection == "assets":
        cls = ASSET_KINDS.get(row["kind"], "Asset")
    if cls:
        owner = row.get("owner")
        if owner and owner["relationship"] in {"OWN", "JOINT"}:
            record = r + "-right"
            subject = context + "-subject"
            facts.extend(
                [
                    (context, "contextSubject", subject),
                    (context, "contextIncludesOwnership", record),
                    (obj, "hasOwnershipRecord", record),
                    (record, "recordAsset", obj),
                    (record, "recordOwner", subject),
                    (snap, "snapshotOwner", subject),
                ]
            )
            probes[(record, "type", "OwnershipRecord")] = (item, "recordOwner")
        facts.extend([(r, "classifiedSnapshot", snap), (snap, "snapshotOf", obj), (obj, "type", cls)])
        if cls in ANCESTOR:
            probes[(obj, "type", ANCESTOR[cls])] = (item, cls)
    if row.get("purpose") in {"RESALE", "SAVING", "LONG_TERM_INVESTMENT", "DAILY_USE"}:
        purpose = {
            "RESALE": "tradePurpose",
            "SAVING": "investment",
            "LONG_TERM_INVESTMENT": "investment",
            "DAILY_USE": "personalUse",
        }[row["purpose"]]
        facts.append((snap, "hasPurpose", purpose))
    if item.collection == "assets" and row.get("kind") in {"SHARE", "SUKUK", "MUTUAL_FUND"} and row.get("security"):
        sec = row["security"]
        facts.append((snap, "holdingIntentCode", "s:" + sec["holding_intent"]))
        sector_group = {
            "INDUSTRY": "PRODUCTIVE_NON_TRADING",
            "SERVICES": "PRODUCTIVE_NON_TRADING",
            "EXTRACTIVE": "PRODUCTIVE_NON_TRADING",
            "TRADE": "TRADE_SECTOR",
            "AGRICULTURE": "AGRICULTURE_SECTOR",
        }.get(sec["issuer_sector"], sec["issuer_sector"])
        facts.append((snap, "issuerSectorGroup", "s:" + sector_group))
    if item.collection == "herds":
        h = {"PUBLIC_GRAZING": "publicGrazing", "STALL_FED": "stallFed", "MIXED": "mixedHusbandry"}.get(
            row["husbandry"]
        )
        if h:
            facts.append((snap, "hasHusbandryMethod", h))
        if row.get("purpose") == "RESALE":
            facts.append((snap, "hasPurpose", "tradePurpose"))
    if (
        item.collection == "mining_records"
        and row["rights_status"] == "DOCUMENTED"
        and row["rights_evidence_ids"]
    ):
        facts.append((snap, "extractionRightsConfirmed", "b:true"))
    if item.collection == "found_objects":
        if row.get("context") == "MINING_OUTPUT":
            kind = "MINING_OUTPUT"
        elif row.get("identifiable_owner") == "TRUE":
            kind = "MODERN_LOST_ITEM"
        else:
            kind = (
                "RIKAZ_DOCUMENTED"
                if row["context"] == "OLD_DEPOSIT"
                and row["legal_right_status"] == "DOCUMENTED"
                and row["legal_right_evidence_ids"]
                else row["context"]
            )
        facts.append((snap, "foundObjectKindCode", "s:" + kind))
    if item.collection == "income_events":
        if row["kind"] == "INTERNAL_TRANSFER":
            facts.extend([(r, "classifiedTransfer", obj), (obj, "type", "TransferEvent"), (obj, "transferInternalFlag", "b:true")])
        elif row["kind"] != "LOAN_PROCEED":
            cls = "DigitalIncomeEvent" if row["kind"] == "DIGITAL_INCOME" else "ProfessionalIncomeEvent"
            facts.extend([(r, "classifiedIncome", obj), (obj, "type", cls)])
            probes[(obj, "type", "IncomeEvent")] = (item, cls)
    if item.collection == "businesses":
        is_corp = row.get("entity_kind") == "CORPORATE" or row.get("activity") in {
            "CORPORATE_TRADING_MANUFACTURING",
            "CORPORATE_SERVICE_PROFIT",
        }
        if is_corp:
            subj = context + "-subject"
            corp_act = row.get("activity")
            if corp_act not in {"CORPORATE_TRADING_MANUFACTURING", "CORPORATE_SERVICE_PROFIT"}:
                corp_act = (
                    "CORPORATE_SERVICE_PROFIT"
                    if corp_act == "BUSINESS_SERVICE"
                    else "CORPORATE_TRADING_MANUFACTURING"
                )
            facts.extend(
                [
                    (subj, "type", "CorporateEntity"),
                    (snap, "type", "SubjectSnapshot"),
                    (snap, "subjectSnapshotOf", subj),
                    (r, "classificationSubjectSnapshot", snap),
                    (snap, "corporateActivityCode", "s:" + corp_act),
                ]
            )
            if row.get("corporate_legal_form") and row["corporate_legal_form"] != "UNKNOWN":
                facts.append((snap, "corporateLegalForm", "s:" + row["corporate_legal_form"]))
        else:
            activity = {"MANUFACTURING": "GOODS_PRODUCTION", "BUSINESS_SERVICE": "SERVICE_PRODUCTION"}.get(
                row["activity"]
            )
            if activity:
                facts.extend(
                    [(r, "classificationSubjectSnapshot", snap), (snap, "businessActivityCode", "s:" + activity)]
                )
            if row["activity"] == "PERSONAL_SERVICE":
                facts.extend([(r, "classifiedIncome", obj), (obj, "type", "IncomeEvent")])
            if row["activity"] == "TRADE":
                facts.extend([(r, "classifiedSnapshot", snap), (snap, "hasPurpose", "tradePurpose")])
    if item.collection == "fitrah_requests":
        facts.extend([(r, "classifiedFitrah", obj), (obj, "type", "eventIsFitrah")])


def classify(items, context_ids, conflicts, duplicates, trace, profile, event_links=None):
    from .registry import PROFILE, SIM_PROFILE, HIST_2025_PROFILE, FIT_ALT_PROFILE

    if profile in {SIM_PROFILE, HIST_2025_PROFILE, FIT_ALT_PROFILE}:
        profile = PROFILE
    probes, facts = {}, [(profile, "type", "StandardProfile")]
    for context in context_ids.values():
        facts.append((context, "contextStandard", profile))
    for item in items:
        record_facts(item, context_ids[item.subject], facts, probes)
    link_rids = {}
    for idx, link in enumerate(event_links or []):
        if link.get("kind") == "INTERNAL_TRANSFER":
            tr_r = f"transfer-class-{idx + 1}"
            tr_obj = f"{tr_r}-event"
            link_rids[link["link_id"]] = tr_r
            facts.extend([(tr_r, "type", "ClassificationResult"), (tr_r, "classifiedTransfer", tr_obj), (tr_obj, "type", "TransferEvent"), (tr_obj, "transferInternalFlag", "b:true")])
    queries = [(item.rid, "proposedCategory", cat) for item in items for cat in CLASSIFICATION_RULES]
    queries += [
        (item.rid, "proposedCategoryPolicy", pol)
        for item in items
        if item.collection == "assets" and item.row.get("kind") in {"SHARE", "SUKUK", "MUTUAL_FUND"}
        for pol in (
            "policy_SHARE_MUI_TRADING_PLAIN_securities_v1",
            "policy_SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE_securities_v1",
        )
    ]
    queries += [
        (item.rid, "proposedCategoryPolicy", pol)
        for item in items
        if item.collection == "businesses"
        and (
            item.row.get("entity_kind") == "CORPORATE"
            or item.row.get("activity") in {"CORPORATE_TRADING_MANUFACTURING", "CORPORATE_SERVICE_PROFIT"}
        )
        for pol in (
            "policy_CORP_NET_ASSETS_corporate_v1",
            "policy_CORP_NET_PROFIT_corporate_v1",
        )
    ]
    queries += [
        (item.rid, "proposedDisposition", "dispositionInternalTransfer")
        for item in items
        if item.collection == "income_events" and item.row.get("kind") == "INTERNAL_TRANSFER"
    ]
    queries += [(tr_r, "proposedDisposition", "dispositionInternalTransfer") for tr_r in link_rids.values()]
    answer = execute(facts, list(probes) + queries, trace, "T1")
    owl_steps = {}
    for raw in sorted(answer.intersection(probes)):
        head = tuple(raw)
        item, cls = probes[head]
        owl_steps[head] = trace.step(
            "OWL_ENTAILMENT",
            f"Pellet membuktikan tipe {head[2]} pada {head[0]} melalui {cls}.",
            facts=[item.pointer],
            axioms=[cls + ("-domain-" if cls == "recordOwner" else "-subtype-") + head[2]],
            engine=trace.run + ":Pellet",
        )
        facts.append(head)
    proof = reason(facts, CLASS_RULES, queries, trace, answer - set(probes)) if (items or link_rids) else {}
    for idx, link in enumerate(event_links or []):
        tr_r = link_rids.get(link.get("link_id"))
        if tr_r and (tr_r, "proposedDisposition", "dispositionInternalTransfer") in proof:
            trace.witness(
                (tr_r, "proposedDisposition", "dispositionInternalTransfer"),
                proof[(tr_r, "proposedDisposition", "dispositionInternalTransfer")],
                [f"/event_links/{idx}"],
                [("S47", "Transfer antar rekening milik sendiri bukan penghasilan baru")],
                [],
                owl_steps,
            )
    results = []
    for item in items:
        key = (item.collection, item.id)
        heads = sorted(h for h in proof if h[0] == item.rid and h[1] == "proposedCategory")
        pol_heads = sorted(h for h in proof if h[0] == item.rid and h[1] == "proposedCategoryPolicy")
        disp_heads = sorted(h for h in proof if h[0] == item.rid and h[1] == "proposedDisposition")
        pointers = [item.pointer, *duplicates.get(key, [])]
        fact_step = trace.step(
            "VALIDATION",
            "Proyeksi fakta klasifikasi dari bukti kasus.",
            facts=pointers,
            citations=[("S02", "Pasal 1–3; Bab III")],
            rule_ids=["BP-T1-FACTS", "BP-IDENTITY"],
        )
        steps = [
            trace.witness(head, proof[head], pointers, CATEGORY_SOURCES[head[2]], [fact_step], owl_steps)
            for head in heads
        ]
        recommended_branch = None
        for ph in pol_heads:
            pol_src_key = "corporate" if "CORP_" in ph[2] else "securities"
            steps.append(trace.witness(ph, proof[ph], pointers, CATEGORY_SOURCES[pol_src_key], [fact_step], owl_steps))
            if "LONGTERM" in ph[2]:
                recommended_branch = "SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE"
            elif "TRADING" in ph[2]:
                recommended_branch = "SHARE_MUI_TRADING_PLAIN"
            elif "CORP_NET_ASSETS" in ph[2]:
                recommended_branch = "CORP_NET_ASSETS"
            elif "CORP_NET_PROFIT" in ph[2]:
                recommended_branch = "CORP_NET_PROFIT"
        disposition = None
        for dh in disp_heads:
            steps.append(trace.witness(dh, proof[dh], pointers, [("S47", "Transfer antar rekening milik sendiri bukan penghasilan baru")], [fact_step], owl_steps))
            disposition = "INTERNAL_TRANSFER_EXCLUDED"
        if item.collection == "income_events" and item.row.get("kind") == "LOAN_PROCEED":
            disposition = "LOAN_NOT_INCOME"
        elif item.collection == "assets" and item.row.get("owner", {}).get("relationship") in {"CUSTODY", "BORROWED"}:
            disposition = "CUSTODY_EXCLUDED"
        elif item.collection == "found_objects":
            if item.row.get("context") == "MINING_OUTPUT":
                disposition = "mining_candidate"
            elif item.row.get("context") == "MODERN_LOST_ITEM" or item.row.get("identifiable_owner") == "TRUE":
                disposition = "luqatah_candidate"
            elif item.row.get("heritage_suspected") != "FALSE":
                disposition = "heritage_suspect"
            elif item.row.get("land_ownership") in {"OTHER_PERSON_LAND", "PUBLIC_OR_STATE_LAND"}:
                disposition = "land_ownership_review"
        candidates = [head[2] for head in heads]
        if item.collection == "found_objects" and disposition == "mining_candidate" and "mining" not in candidates:
            candidates = ["mining"]
        selection = candidates[0] if len(candidates) == 1 and key not in conflicts else None
        if item.collection == "found_objects" and disposition in {"luqatah_candidate", "mining_candidate"}:
            selection = None
        if (
            set(candidates)
            in ({"trade", "gold"}, {"trade", "silver"}, {"trade", "otherMetal"}, {"trade", "securities"})
            and item.row.get("purpose") == "RESALE"
            and key not in conflicts
        ):
            selection = "trade"
            steps.append(
                trace.step(
                    "POLICY_SELECTION",
                    "Tujuan jual mengarahkan basis ke lingkup niaga.",
                    facts=pointers,
                    inputs=steps,
                    citations=CATEGORY_SOURCES["trade"],
                    rule_ids=["BP-T1-SELECT"],
                )
            )
        if selection not in {"securities", "corporate"} or len(pol_heads) != 1 or (selection == "securities" and item.row.get("kind") != "SHARE"):
            recommended_branch = None
        # S42 C.1.e and C.4.a overlap here. Preserve the proposal in the witness,
        # but do not promote it to a selected policy.
        if recommended_branch == "SHARE_MUI_TRADING_PLAIN" and item.row["security"]["issuer_sector"] == "AGRICULTURE":
            recommended_branch = None
        if selection and selection not in {"securities", "corporate"} and selection in METHODS["categories"]:
            recommended_branch = METHODS["categories"][selection]["branch"]
        if not steps or key in conflicts:
            context_sources = {
                "found_objects": CATEGORY_SOURCES["rikaz"],
                "businesses": CATEGORY_SOURCES["industrialGoods"],
                "herds": CATEGORY_SOURCES["livestock"],
            }
            sources = context_sources.get(item.collection, [("S02", "Pasal 2–3")])
            code = (
                "CONFLICT"
                if key in conflicts
                else (
                    "MINING_RECLASSIFICATION_REQUIRED"
                    if disposition == "mining_candidate"
                    else ("LUQATAH_NO_RIKAZ" if disposition == "luqatah_candidate" else "CATEGORY_REVIEW")
                )
            )
            issue_pointers = pointers
            if code != "CONFLICT" and disposition in {"INTERNAL_TRANSFER_EXCLUDED", "LOAN_NOT_INCOME", "luqatah_candidate", "mining_candidate"}:
                msg = (
                    "Temuan berupa mineral tambang alami tidak termasuk rikaz 20%; gunakan penilaian Zakat Pertambangan."
                    if disposition == "mining_candidate"
                    else "Temuan/transaksi tidak diklasifikasikan sebagai obyek zakat kategori yang diklaim."
                )
                trace.issue(
                    code,
                    msg,
                    ["T1", "T2", "T3"],
                    sources,
                    issue_pointers,
                    severity="INFO" if disposition == "luqatah_candidate" else "REVIEW",
                    policy="BP-T1-SELECT",
                )
            else:
                trace.issue(
                    code,
                    "Catatan dengan identitas yang sama bertentangan." if key in conflicts else "Fakta belum mendukung satu kategori yang dapat dipilih.",
                    ["T1", "T2", "T3"],
                    sources,
                    issue_pointers,
                    policy="BP-T1-SELECT",
                )
            steps.append(
                trace.step(
                    "VALIDATION",
                    f"Pemilihan kategori diselesaikan dengan disposisi {disposition or 'tinjauan'}.",
                    facts=issue_pointers,
                    inputs=[fact_step],
                    citations=sources,
                    rule_ids=["BP-T1-SELECT"],
                )
            )
        narrative = _classification_narrative(item, selection, candidates, recommended_branch, disposition)
        if key in conflicts:
            narrative.update(explanation="Dua catatan dengan identitas sama memuat fakta berbeda.",
                             consequences="Klasifikasi ditahan sampai perbedaan terselesaikan.",
                             follow_up_needed=["Cocokkan kedua catatan dengan bukti asal."],
                             disposition="CONFLICT", recommended_branch=None)
        results.append(
            {
                "classification_id": item.rid,
                "assessment_context_id": context_ids[item.subject],
                "classified_entity_ids": [item.id],
                "candidate_category_ids": candidates,
                "selected_category_id": selection,
                "status": "UNIQUE"
                if selection
                else "AMBIGUOUS"
                if candidates or key in conflicts
                else "UNCLASSIFIED",
                "reasoning_step_ids": steps,
                **narrative,
            }
        )
    return results
