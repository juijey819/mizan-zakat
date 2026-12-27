"""Project decisions and their run-local evidence into Indonesian explanations."""

from decimal import Decimal
from datetime import date

from .registry import PARAMETERS
from .backend_policies import POLICIES

CONDITIONS = {
    "muslim": ("Kelayakan subjek", "Subjek Muslim atau kepemilikan usaha Muslim sesuai profil"),
    "ownership": ("Kepemilikan", "Hak milik penuh atas bagian yang dinilai"),
    "lawfulness": ("Asal harta", "Perolehan yang dinyatakan sah pada seluruh komponen"),
    "nisab": ("Nisab", "Dasar penilaian sekurang-kurangnya sama dengan nisab"),
    "haul": ("Haul", "Satu tahun Hijriah menurut kebijakan kelompok"),
    "fitrah-time": ("Waktu fitrah", "Sudah lahir dan masih hidup pada batas akhir Ramadan setempat"),
    "responsibility": ("Tanggungan", "Diri sendiri atau tanggungan yang terbukti dinafkahi"),
    "fitrah-surplus": ("Surplus kebutuhan pokok", "Surplus yang cukup untuk jiwa yang memenuhi syarat"),
}
BASIS = {
    "FITRAH_PERSONS": "Jumlah jiwa yang lolos pemeriksaan waktu, subjek dan tanggungan",
    "PURE_METAL": "Jumlah berat tiap logam sejenis dikalikan fraksi kemurniannya",
    "OTHER_METAL": "Nilai logam lain yang memiliki dasar valuasi yang sesuai",
    "PADDY": "Jumlah bagian panen milik Anda dalam satu kejadian, dalam satuan gabah",
    "OWNED_MONEY": "Jumlah saldo pribadi dalam kelompok setelah mengeluarkan titipan",
    "NET_CURRENT": "Aktiva lancar dikurangi kewajiban jangka pendek yang memenuhi syarat (dikalikan porsi kepemilikan Muslim bila badan usaha campuran)",
    "NET_PROFIT": "Laba bersih sebelum pajak dikalikan porsi kepemilikan Muslim pada perusahaan jasa/al-mustaghallat",
    "HERD_SCHEDULE": "Jumlah ternak sejenis dalam kelompok yang memenuhi syarat pemeliharaan",
    "FISH_EVENT": "Nilai bagian hasil tangkapan atau panen pada satu kejadian",
    "MINING_OUTPUT": "Nilai hasil ekstraksi yang menjadi hak pemilik",
    "GROSS_RECEIPTS": "Jumlah penerimaan bruto yang sudah diterima dalam periode penilaian",
    "GROSS_RECEIPTS_HISTORICAL_2025": "Penerimaan bruto periode profil historis 2025",
    "LAWFUL_FOUND_SHARE": "Nilai bagian temuan yang sah menjadi hak penemu",
    "SHARE_TRADING_WITH_GUARDS": "Nilai pasar posisi saham jual beli pada tanggal penilaian",
    "SHARE_LONGTERM_ATTRIBUTABLE_PROFIT": "Laba bersih yang menjadi hak pemegang saham pada periode ini",
}
UNITS = {"G_GOLD": "g emas", "G_SILVER": "g perak", "KG_PADDY": "kg gabah", "HEAD": "ekor",
         "KG_FOOD": "kg", "L_FOOD": "liter"}
EFFECT = {
    "SATISFIED": "Mendukung penetapan kewajiban.",
    "NOT_SATISFIED": "Syarat wajib ini gagal pada tanggal penilaian.",
    "NOT_YET_SATISFIED": "Syarat waktu belum terpenuhi pada tanggal penilaian.",
    "UNKNOWN": "Belum dapat digunakan sebagai bukti terpenuhi atau gagal.",
    "CONFLICT": "Perbedaan bukti menahan keputusan.",
    "NOT_APPLICABLE": "Tidak memengaruhi keputusan kelompok ini.",
}


def fmt(value, unit="IDR"):
    dec_val = Decimal(value)
    if unit in {"KG_PADDY", "KG_FOOD", "L_FOOD"} and dec_val != dec_val.quantize(Decimal("0.01")):
        dec_val = dec_val.quantize(Decimal("0.01"))
    number = format(dec_val, ",f")
    if "." in number:
        number = number.rstrip("0").rstrip(".")
    number = number.translate(str.maketrans(",.", ".,"))
    return "Rp" + number if unit == "IDR" else number + " " + UNITS.get(unit, unit)


def temporal(scope, status, missing):
    op = scope.operands
    periods = op.get("haul", [])
    lines = list(dict.fromkeys(f"Sejak tanggal perolehan {p['local_date']} telah berlalu {p['elapsed_days']} hari." for p in periods))
    for x in op.get("below_threshold_observations", []):
        lines.append(f"Pada {x['at'][:10]} saldo {fmt(x['balance'])} di bawah nisab {fmt(x['threshold'])}. "
                     "Kontinuitas saldo terputus menurut kebijakan tabungan.")
    anchor = op.get("observation_haul")
    if op.get("haul_reset_at"):
        lines.append(f"Perhitungan waktu dimulai kembali sejak saldo pulih pada {op['haul_reset_at']}.")
    elif anchor:
        lines.append(f"Pengamatan saldo yang mencapai nisab dimulai pada {anchor['anchor']}.")
    if op.get("balance_continuity"):
        b = op["balance_continuity"]
        lines.append(f"Saldo minimum {fmt(b['minimum_balance'])} mencapai batas tertinggi {fmt(b['maximum_threshold'])} "
                     f"selama {b['interval'][0][:10]} sampai {b['interval'][1][:10]}.")
    if op.get("declared_balance_pattern") == "ALWAYS_ABOVE":
        lines.append("Menurut pernyataan pemilik, saldo selalu mencapai nisab selama periode ini.")
    if status == "NOT_YET_SATISFIED":
        lines.append("Masa yang dapat dibuktikan belum genap satu tahun Hijriah.")
        end = anchor["anniversary"] if anchor else max((p["anniversary"] for p in periods), default=None)
        if end:
            remaining = (date.fromisoformat(end) - scope.local_day).days
            lines.append(f"Dengan titik awal tersebut, masih tersisa {remaining} hari kalender jika syarat lain terus terpenuhi.")
    elif status == "SATISFIED":
        lines.append("Riwayat yang diterima memenuhi uji satu tahun Hijriah dalam profil ini.")
    elif status == "UNKNOWN":
        missing.extend(op.get("history_gaps") or ["tanggal saldo kembali mencapai nisab" if op.get("declared_balance_pattern") == "DROPPED_BELOW"
                                                 else "bukti kontinuitas saldo" if scope.category == "money" and periods
                                                 else "riwayat kepemilikan pada periode penilaian"])
        lines.append("Haul belum terbukti. Data yang belum tersedia mencakup " + ", ".join(missing) + ".")
    if scope.category == "securities" and periods:
        lines.append("Tanggal perolehan menjadi acuan hitung kalender. Tanggal itu sendiri tidak membuktikan kapan nisab pertama tercapai atau kapan zakat akan wajib.")
    return " ".join(lines)


def threshold(scope, status, missing, derived, issues):
    op = scope.operands
    if status == "CONFLICT":
        return "Harga acuan berbeda untuk lingkup yang sama (" + " dan ".join(fmt(x["value"]) for x in op["conflicting_prices"]) + ")." if op.get("conflicting_prices") else "Bukti nisab bertentangan."
    if status == "UNKNOWN":
        if "MARKET_OBSERVATION_REQUIRED" in issues:
            missing.append("harga gabah per kg" if scope.spec.get("price") == "P35" else "harga emas per gram")
            return f"Konversi nisab memerlukan {missing[0]} pada {scope.local_day}."
        if scope.operands.get("missing_amount_event_ids"):
            missing.append("nominal bruto penerimaan yang masih kosong")
        elif not issues or "CRITERIA_INCOMPLETE" in issues:
            missing.append("nilai dasar kelompok" if scope.basis is None else "ambang yang berlaku")
        blockers = [x["message"] for k, x in issues.items() if k != "CRITERIA_INCOMPLETE" and "T2" in x["blocks_tasks"]]
        if not missing:
            missing.extend(x["message"] for x in issues.values() if x["severity"] == "MISSING")
        if "INCOME_LEDGER_SCOPE" in issues:
            return "Nisab belum dapat diuji karena penerimaan berada di luar periode pilihan."
        return " ".join(blockers) or "Belum dapat membandingkan " + " dan ".join(missing or ["dasar dan ambang yang sepadan"]) + "."
    if scope.limit is None or scope.basis is None:
        return "Hasil uji nisab mengikuti kondisi khusus kelompok ini."
    if op.get("ownership_relationship_code") == "CUSTODY":
        excluded = op.get("custody_excluded_amount")
        amt = fmt(excluded, scope.unit) if excluded is not None else "Rp0"
        return (
            f"Seluruh dana tercatat ({amt}) berstatus bukan milik penuh (titipan/pinjaman), "
            "sehingga dasar wajib zakat pribadi Anda Rp0 dan tidak dibandingkan terhadap nisab."
        )
    if scope.category == "corporate" and op.get("corporate_loss") and status == "NOT_SATISFIED":
        if scope.spec["basis"] == "NET_PROFIT":
            return (
                f"Perusahaan jasa/al-mustaghallat mencatat rugi atau hasil bersih {fmt(scope.basis, scope.unit)} "
                f"(di bawah nisab {fmt(scope.limit, scope.unit)}), sehingga belum ada kewajiban zakat periode ini."
            )
        return (
            f"Aktiva lancar bersih setelah dikurangi utang jangka pendek dan kewajiban pajak ({fmt(scope.basis, scope.unit)}) "
            f"tidak mencapai nisab {fmt(scope.limit, scope.unit)}, sehingga belum wajib zakat."
        )
    diff = scope.basis - scope.limit
    derived.update(basis=str(scope.basis), threshold=str(scope.limit), unit=scope.unit, difference=str(diff))
    if scope.limit > 0:
        derived["ratio_percent"] = f"{scope.basis * 100 / scope.limit:.2f}"
    if diff < 0:
        derived["shortfall"] = str(-diff)
    ratio_str = derived.get("ratio_percent")
    if diff != 0 and ratio_str == "100.00":
        if diff < 0:
            return f"Dasar {fmt(scope.basis, scope.unit)} masih {fmt(-diff, scope.unit)} di bawah nisab {fmt(scope.limit, scope.unit)}."
        return f"Dasar {fmt(scope.basis, scope.unit)} melebihi nisab {fmt(scope.limit, scope.unit)} sebesar {fmt(diff, scope.unit)}."
    ratio = " (" + ratio_str.replace(".", ",") + "%)" if ratio_str is not None else ""
    result = "tepat mencapai" if not diff else "melebihi" if diff > 0 else "di bawah"
    message = f"Dasar {fmt(scope.basis, scope.unit)} {result} nisab {fmt(scope.limit, scope.unit)}{ratio}."
    return message + (f" Kekurangannya {fmt(-diff, scope.unit)}." if diff < 0 else "")

def other_condition(scope, key, status, missing, derived):
    rows = [item.row for item in scope.items]
    op, row = scope.operands, rows[0]
    ok = status == "SATISFIED"
    if status == "UNKNOWN":
        muslim_gap = (
            "status kedewasaan/perwalian subjek pada data kasus belum dipilih"
            if scope.subject.get("muslim_status") == "TRUE"
            and scope.subject.get("age_role") in {"UNKNOWN", "NOT_APPLICABLE"}
            and scope.subject.get("subject_type") == "PERSON"
            else "status kelayakan subjek yang belum terkonfirmasi"
        )
        gap = {"muslim": muslim_gap,
               "ownership": "hak penuh atas komponen yang belum terkonfirmasi",
               "lawfulness": "asal perolehan yang belum seragam atau belum diketahui",
               "fitrah-time": "batas waktu setempat atau data keberadaan jiwa",
               "responsibility": "hubungan nafkah dengan pembayar",
               "fitrah-surplus": "surplus yang dapat dibuktikan untuk seluruh jiwa"}[key]
        missing.append(gap)
        return "Belum dapat dipastikan karena " + gap + "."
    if key == "muslim":
        if scope.category == "fitrah":
            return "Jiwa yang diperiksa dinyatakan Muslim." if ok else "Jiwa yang diperiksa dinyatakan tidak beragama Islam."
        if scope.subject["subject_type"] == "BUSINESS":
            return "Porsi kepemilikan Muslim yang dilaporkan sebesar " + scope.subject["business_muslim_ownership_fraction"] + " dari 1."
        return "Profil menyatakan subjek Muslim." if ok else "Profil menyatakan subjek tidak beragama Islam."
    if key == "ownership":
        if not ok:
            return "Hak milik berada pada pihak lain. Aset berstatus " + ("pinjaman." if (row.get("owner") or {}).get("relationship") == "BORROWED" else "titipan.")
        if scope.category == "income":
            return "Hak atas penerimaan diatribusikan kepada penerima yang tercatat."
        if scope.category == "rikaz":
            return "Hak atas bagian temuan tercatat dengan rujukan dalam kasus."
        return f"Hak milik penuh tercatat pada {len(rows)} entri yang dinilai." + (" Porsi titipan dipisahkan." if op.get("custody_excluded_from_reported_balance") else "")
    if key == "lawfulness":
        return f"Perolehan {len(rows)} entri dinyatakan sah oleh pemilik." if ok else "Perolehan dinyatakan tidak sah dalam data kasus."
    derived["eligible_person_ids"] = op.get("eligible_person_ids", [])
    derived["person_checks"] = op.get("person_checks", [])
    if key == "fitrah-time":
        return f"Pada batas waktu {op.get('local_cutoff')}, " + ("syarat kelahiran dan keberadaan jiwa yang diperiksa terpenuhi." if ok else "tidak ada jiwa yang memenuhi syarat waktu.")
    if key == "responsibility":
        return "Jiwa yang dihitung adalah pembayar atau tanggungan nafkah yang tercatat." if ok else "Jiwa yang diperiksa mandiri secara finansial dan tidak berada dalam tanggungan pembayar."
    if op.get("staple_surplus") is not None:
        unit = row["available_staple"]["unit"]
        derived["surplus"] = op["staple_surplus"]
        return f"Persediaan {fmt(row['available_staple']['value'], unit)} dikurangi kebutuhan {fmt(row['necessary_staple']['value'], unit)} menyisakan {fmt(op['staple_surplus'], unit)}." + (" Cukup untuk jiwa yang dihitung." if ok else " Tidak ada surplus untuk fitrah.")
    if op.get("surplus_basis"):
        return "Pembayar menyatakan surplus mencukupi." if ok else "Pembayar menyatakan surplus tidak mencukupi."
    return "Sumber daya yang dilaporkan tidak melebihi kebutuhan pokok."


def explain_criterion(scope, criterion, issues, refs, paths):
    key, status = criterion["criterion_id"], criterion["status"]
    name, requirement = CONDITIONS[key]
    op = scope.operands
    if key == "haul" and status == "NOT_SATISFIED":
        status = "NOT_YET_SATISFIED"
    if status == "UNKNOWN" and "CONFLICT" in issues and (
        (key == "nisab" and (op.get("conflicting_prices") or "titipan" in issues["CONFLICT"]["message"]))
        or (key == "haul" and ("pulih" in issues["CONFLICT"]["message"] or op.get("history_price_conflict")))
    ):
        status = "CONFLICT"
    missing, derived = [], {}
    if status == "NOT_APPLICABLE":
        reason = f"{name} tidak disyaratkan oleh metode kelompok ini."
    elif scope.method_pending and key in ("nisab", "haul"):
        issue = issues.get("SHARE_METHOD_REVIEW") or issues.get("UNSUPPORTED") or next(iter(issues.values()))
        reason = "Metode belum dipilih. " + issue["message"]
        missing.extend(q["question"] for q in scope.follow_ups)
    elif status == "CONFLICT" and key != "nisab":
        reason = issues["CONFLICT"]["message"]
        if op.get("history_price_conflict"):
            derived["conflicting_prices"] = op["history_price_conflict"]
            reason += " Nilai yang tercatat " + " dan ".join(fmt(x) for x in derived["conflicting_prices"]["prices"]) + "."
    elif key == "haul":
        derived = {k: op[k] for k in ("haul", "observation_haul", "balance_continuity", "below_threshold_observations", "haul_reset_at") if k in op}
        reason = temporal(scope, status, missing)
    elif key == "nisab":
        reason = threshold(scope, status, missing, derived, issues)
    else:
        reason = other_condition(scope, key, status, missing, derived)
    return dict(name=name, applicable=status != "NOT_APPLICABLE", status=status,
                user_fact_pointers=paths, derived_facts=derived, required_condition=requirement if status != "NOT_APPLICABLE" else None,
                reason=reason, missing_facts=missing, source_passage_ids=refs, effect=EFFECT[status])


def actions(scope, assessment, conditions, issues, task):
    if scope.method_pending:
        return [q["question"] for q in scope.follow_ups] or [issues["SHARE_METHOD_REVIEW"]["message"] if "SHARE_METHOD_REVIEW" in issues else "Tinjau akad dan metode instrumen bersama amil."]
    result = []
    nisab, haul = conditions.get("nisab", {}), conditions.get("haul", {})
    if nisab.get("status") == "NOT_SATISFIED" and "shortfall" in nisab["derived_facts"]:
        short = fmt(nisab["derived_facts"]["shortfall"], scope.unit)
        result.append(f"Nilai kelompok masih kurang {short}. Nilai ulang jika dasar atau ambang yang berlaku berubah.")
    if haul.get("status") == "NOT_YET_SATISFIED":
        result.append("Periksa kembali setelah satu tahun Hijriah dari awal haul yang sah jika syarat lain tetap terpenuhi.")
    if "CONFLICT" in issues:
        result.append("Cocokkan catatan yang bertentangan sebelum memakai hasil ini. " + issues["CONFLICT"]["message"])
    if assessment["decision_status"] == "ESTABLISHED" and assessment["calculations"]:
        if scope.conditional:
            result.append("Gunakan estimasi ini hanya untuk profil alternatif yang dipilih.")
        elif scope.accounted_prior is not None:
            result.append("Cocokkan sisa setelah pengurang dengan bukti pembayaran periode yang sama.")
        else:
            quantities = [c["raw_result"] for c in assessment["calculations"]]
            amounts = " dan ".join(fmt(q["value"], q["unit"]) for q in quantities)
            unit_scope = {"income": "periode penerimaan", "agriculture": "panen", "fishery": "hasil perikanan",
                          "fitrah": "kelompok jiwa", "rikaz": "bagian temuan", "livestock": "kelompok ternak",
                          "trade": "periode usaha", "industrialGoods": "periode usaha", "industrialService": "periode usaha",
                          "corporate": "tahun buku perusahaan",
                          "securities": "posisi saham", "mining": "hasil tambang"}.get(scope.category, "kelompok harta")
            result.append(f"Tunaikan zakat sebesar {amounts} untuk {unit_scope} ini melalui amil atau lembaga zakat resmi bila belum disalurkan.")
    elif task == "T2" and assessment["decision_status"] == "ESTABLISHED":
        result.append("Gunakan perhitungan T3 untuk menentukan besaran.")
    if assessment["decision_status"] == "NOT_ESTABLISHED":
        if scope.operands.get("ownership_relationship_code") == "CUSTODY":
            return ["Dana titipan atau pinjaman bukan milik penuh Anda sehingga tidak dikenai zakat; jaga atau salurkan sesuai amanah pemilik aslinya."]
        return result or ["Nilai kembali jika fakta yang menyebabkan syarat gagal berubah."]
    result.extend(q["question"] for q in scope.follow_ups if task != "T2" or "T2" in q["blocking_tasks"])
    if "MARKET_OBSERVATION_REQUIRED" in issues:
        result.append(nisab["reason"])
    if not result:
        if "INCOME_LEDGER_SCOPE" in issues:
            result.append("Selaraskan tanggal penerimaan dengan periode penghasilan yang dipilih.")
        elif "ISSUER_COVERED_FIXTURE" in issues:
            result.append("Periksa bukti cakupan emiten untuk menghindari penghitungan ganda atas hak yang sama.")
        elif any(issue["severity"] == "REVIEW" for issue in issues.values()):
            result.append("Tinjau kendala pada kelompok ini bersama amil sebelum menggunakan nominal.")
        else:
            result.extend(issue["message"] for code, issue in issues.items() if code != "CRITERIA_INCOMPLETE" and issue["severity"] != "INFO")
        for e in conditions.values():
            if e["status"] == "UNKNOWN" and e["missing_facts"] and not result:
                result.append("Periksa " + ", ".join(e["missing_facts"]) + ".")
    return list(dict.fromkeys(result))


def lineage(steps, ids):
    linked = set(ids)
    for i in reversed(steps):
        if i in linked:
            linked.update(steps[i]["input_step_ids"])
    return [i for i in steps if i in linked]


def inferred(steps, ids):
    return [{"step_id": i, "assertion": steps[i]["output_statement"]} for i in lineage(steps, ids)
            if steps[i]["kind"] in ("OWL_ENTAILMENT", "SWRL_SUPPORT_WITNESS")]


def explain(items, classes, scopes, assessments, trace, task):
    steps = {s["step_id"]: s for s in trace.steps}
    for item, c in zip(items, classes):
        ids = c["reasoning_step_ids"]
        refs = list(dict.fromkeys(ref for i in ids for ref in steps[i]["source_passage_ids"]))
        c["evidence"] = dict(decision_id=c["classification_id"], task="T1", scope=c["classified_entity_ids"],
                             asserted_fact_pointers=list(dict.fromkeys([item.pointer] + [
                                 path for i in ids for path in steps[i]["input_fact_pointers"]
                                 if path.startswith("/" + item.collection + "/")])), inferred_facts=inferred(steps, ids),
                             source_passage_ids=refs, policy=c["recommended_branch"],
                             missing_facts=c["follow_up_needed"], conflict=c["disposition"] == "CONFLICT")
    for scope, a in zip(scopes, assessments):
        issues = {i["code"]: i for i in trace.issues if i["issue_id"] in a["issue_ids"]}
        deps = [c for c in classes if any(i.rid == c["classification_id"] for i in scope.items)]
        paths = scope.pointers + ["/context/assessment_at", "/context/period"]
        subject_path = "/subjects/" + str(scope.case["subjects"].index(scope.subject))
        if scope.spec["basis"] in {"NET_CURRENT", "NET_PROFIT"}:
            paths += [f"/statements/{idx}" for idx, s in enumerate(scope.case.get("statements", []))
                      if s["statement_id"] == scope.items[0].row.get("statement_id")]
        category_refs = trace.evidence(scope.citations)
        if scope.category == "securities" and scope.items[0].row.get("kind") == "SHARE":
            locator = "C.4 (pemilihan metode)"
            if not scope.method_pending:
                locator = "C.4.a (jual beli)" if scope.spec["basis"] == "SHARE_TRADING_WITH_GUARDS" else "C.4.b.1 (investasi sektor produktif)"
            elif (scope.items[0].row.get("security") or {}).get("issuer_sector") == "AGRICULTURE":
                locator = "C.1.e dan C.4 (pertanian)"
            category_refs = trace.evidence([("S42", locator)])
        refs = {"method": category_refs, "aggregation": trace.evidence(POLICIES["BP-GROUPING"]["citations"])}
        params = []
        for pid in dict.fromkeys(scope.params):
            p = trace.parameters[pid]
            code = pid.split("-")[0]
            kind = PARAMETERS[code]["kind"]
            purpose = ("rate" if kind in ("RATIO", "FITRAH_QUANTITY") else "conversion" if code == "P41"
                       else "price" if p["external_record_id"] else "nisab")
            refs.setdefault(purpose, []).extend(p["passage_ids"])
            params.append(dict(id=pid, purpose=purpose, version=PARAMETERS[code]["version"],
                               source="CASE" if p["external_record_id"] else "REGISTRY",
                               value=p["value"], unit=p["unit"], source_passage_ids=p["passage_ids"]))
        conditions = {}
        for c in a["criteria"]:
            key = c["criterion_id"]
            support = category_refs
            fact_paths = paths.copy()
            if c["status"] != "NOT_APPLICABLE" and scope.category != "fitrah":
                if key == "muslim":
                    fact_paths = [subject_path]
                    support = trace.evidence([("S01", "Pasal 1 angka 5")])
                elif key in ("ownership", "lawfulness"):
                    support = trace.evidence([("S02", "Pasal 2(2) a-b")])
                elif key == "nisab":
                    support = refs.get("nisab") or category_refs
                    fact_paths += [f"/market_observations/{i}" for i, x in enumerate(scope.case.get("market_observations", []))
                                   if x["commodity"] == {"P34": "GOLD_MAAL", "P35": "PADDY"}.get(scope.spec.get("price"))]
                elif key == "haul":
                    support = trace.evidence([("S02", "Pasal 1 angka 7")]) + category_refs
                    if scope.category == "securities":
                        support = trace.evidence([("S42", "C.1.c–e dan C.3.d (haul dan kalender Hijriah)")])
                    if scope.category == "money":
                        fact_paths.extend("/market_observations/" + str(i) for i, x in enumerate(scope.case.get("market_observations", []))
                                          if x["commodity"] == "GOLD_MAAL")
                        if "balance_continuity" in scope.operands:
                            fact_paths.append("/market_interval_observations")
            evidence = explain_criterion(scope, c, issues, list(dict.fromkeys(support)), fact_paths)
            if key in {"muslim", "ownership", "lawfulness"} and evidence["applicable"]:
                evidence["derived_facts"]["component_count"] = len(scope.items)
            if scope.method_pending and key in {"nisab", "haul"}:
                evidence.update(applicable=None, required_condition=None)
            c["evidence"] = conditions[key] = evidence
        failures = [e["reason"] for e in conditions.values() if e["status"] in ("NOT_SATISFIED", "NOT_YET_SATISFIED")]
        gaps = [e["reason"] for e in conditions.values() if e["status"] in ("UNKNOWN", "CONFLICT")]
        reasons = [x["message"] for k, x in issues.items() if k != "CRITERIA_INCOMPLETE" and x["severity"] != "INFO"]
        established = [e["reason"] for key, e in conditions.items() if e["status"] == "SATISFIED"
                       and key in ("nisab", "haul", "fitrah-surplus")]
        summary = failures + established + gaps + [msg for msg in reasons if not any(msg in x for x in gaps)]
        if scope.category == "rikaz" and a["decision_status"] == "ESTABLISHED":
            summary.append(conditions["ownership"]["reason"])
        for calc in a["calculations"]:
            if calc["kind"] not in ("NO_AMOUNT_DUE", "CONDITIONAL_ESTIMATE"):
                v = calc["raw_result"]
                if scope.accounted_prior is not None:
                    summary.append("Besaran yang dinilai sebelum pengurang pembayaran sebesar " + fmt(v["value"], v["unit"]) + ".")
                else:
                    summary.append("Zakat yang ditetapkan sebesar " + fmt(v["value"], v["unit"]) + ".")
        a["summary"] = " ".join(dict.fromkeys(summary)) or a["statement"]
        ids = a["reasoning_step_ids"] + [i for c in a["criteria"] + a["calculations"] for i in c["reasoning_step_ids"]]
        rules = sorted({r for i in ids for r in steps[i]["rule_ids"] if r in POLICIES})
        assumptions = []
        if scope.subject.get("muslim_status") == "TRUE" and scope.subject.get("age_role") == "ADULT":
            assumptions.append("Profil perorangan Muslim dewasa sesuai data kasus.")
        if scope.facts.get("lawfulnessCriterion") == "met":
            assumptions.append("Asal harta dinyatakan sah dalam data kasus.")
        if scope.operands.get("price_source") == "SELF_REPORT":
            assumptions.append("Harga acuan berasal dari isian pengguna dan belum diverifikasi secara eksternal.")
        elif scope.operands.get("price_source") == "ADMIN_OFFICIAL":
            assumptions.append(
                f"Harga acuan berasal dari registri resmi Admin ({scope.operands.get('admin_price_source_name')}; wilayah {scope.operands.get('admin_price_region')})."
            )
        if scope.operands.get("fitrah_tariff"):
            tf = scope.operands["fitrah_tariff"]
            assumptions.append(
                f"Tarif uang Fitrah memakai {tf['label']} ({'fallback nasional sesuai aturan daerah' if tf.get('used_national_fallback') else 'ketetapan wilayah aktif'})."
            )
        if scope.category == "corporate":
            frac = scope.operands.get("muslim_ownership_fraction", "1")
            cal_note = (
                "Tahun buku Masehi (kadar 2,575% per BAZNAS S58)"
                if scope.operands.get("corporate_calendar_basis") == "GREGORIAN"
                else "Haul Hijriah (kadar 2,5%)"
            )
            assumptions.append(
                f"Badan usaha {scope.operands.get('corporate_legal_form', 'perusahaan')} dihitung proporsional atas porsi kepemilikan Muslim ({frac} dari 1) dengan basis {cal_note}."
            )
            if scope.operands.get("corporate_tax_deductible"):
                assumptions.append("Catatan pengurang penghasilan kena pajak (UU No. 23/2011 Pasal 22) diaktifkan bila disalurkan melalui BAZNAS/LAZ resmi.")
            if scope.operands.get("entity_zakat_settled"):
                assumptions.append("Pengguna menyatakan zakat sudah ditunaikan di tingkat entitas perusahaan pada periode ini; konfirmasikan bukti bayar sebelum mengecualikan saham terkait.")
            rec = scope.operands.get("corporate_reconciliation") or {}
            if Decimal(rec.get("non_halal_deduction", "0")) > 0:
                assumptions.append(
                    f"Dana non-halal/bunga konvensional sebesar {fmt(rec['non_halal_deduction'])} dipisahkan dari harta zakat untuk disalurkan ke pos sosial umum."
                )
        if any(x["evidence_id"] == "declared-" + item.id for x in scope.case.get("evidence", []) for item in scope.items):
            assumptions.append("Rujukan mandiri tidak membuktikan verifikasi dokumen eksternal.")
        if scope.category == "securities" and not scope.method_pending:
            if (scope.items[0].row.get("security") or {}).get("issuer_sector") == "UNKNOWN":
                assumptions.append("Sektor belum dicatat. Hasil jual beli berlaku dengan asumsi emiten tidak termasuk pengecualian haul C.1.e.")
            refs["coverage"] = trace.evidence([("S42", "C.3.a–c (cakupan pembayaran emiten)")])
        if scope.category == "securities" and scope.operands.get("haul"):
            assumptions.append("Tanggal akuisisi dipakai sebagai acuan kalender operasional. Awal nisab tidak ditetapkan dari tanggal ini.")
        a["evidence"] = dict(
            decision_id=scope.id, scope=a["group_member_ids"], tasks=["T2"] + (["T3"] if task != "T2" else []),
            asserted_fact_pointers=paths + [subject_path], assumptions=assumptions,
            inferred_facts=inferred(steps, ids), policy=a["category_policy_id"],
            method=" ".join(dict.fromkeys(c["explanation"] for c in deps)),
            basis_method=None if scope.method_pending else BASIS.get(scope.spec["basis"]),
            condition_ids=list(conditions), failure_reasons=failures,
            calculations=[{"calculation_id": c["calculation_id"], "basis": c["basis"], "rate": c["rate"],
                           "assessed": c["raw_result"], "kind": c["kind"], "remaining": c.get("remaining_payable"),
                           "reasoning_step_ids": c["reasoning_step_ids"]} for c in a["calculations"]],
            missing_facts=list(dict.fromkeys([x for e in conditions.values() for x in e["missing_facts"]] +
                                             [q["question"] for q in scope.follow_ups])),
            issues=a["issue_ids"], operands=scope.operands, parameters=params,
            source_passage_ids=refs, operational_policies=[{"id": k, "version": POLICIES[k]["version"]} for k in rules],
            depends_on=[c["classification_id"] for c in deps],
            recommendations=actions(scope, a, conditions, issues, task),
        )
