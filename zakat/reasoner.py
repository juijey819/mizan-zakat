"""T1–T4 orchestration. A decision requires an observed Pellet assertion."""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import sha256
from decimal import Decimal, localcontext
from types import SimpleNamespace
from uuid import uuid4

from .backend_policies import POLICIES
from .classification import collect, classify
from .policy import FIT_ALT_POLICY, policy_id
from .contracts import ContractError, schema_validate, validate_case, timestamp
from .engine import INTEGRATED, EngineError, PELLET, PELLET_POOL
from .methods import Scope, prepare
from .price_store import lookup_admin_price
from .registry import BRANCHES, FIT_ALT_PROFILE, LIVESTOCK, METHODS, read
from .rules import ASSESS_RULES, RULES, reason
from .trace import Trace, dec, fingerprint, measure, stamp

ONTOLOGY_VERSION = "sha256:" + sha256(INTEGRATED.read_bytes()).hexdigest()
RULESET_VERSION = "sha256:" + fingerprint([RULES, METHODS, POLICIES, ONTOLOGY_VERSION])
CRITERIA = [
    "subjectCriterion",
    "ownershipCriterion",
    "lawfulnessCriterion",
    "nisabCriterion",
    "haulCriterion",
    "fitrahTimeCriterion",
    "responsibilityCriterion",
    "fitrahSurplusCriterion",
]
CRITERION_OUTPUT = {
    "subjectCriterion": "muslim",
    "ownershipCriterion": "ownership",
    "lawfulnessCriterion": "lawfulness",
    "nisabCriterion": "nisab",
    "haulCriterion": "haul",
    "fitrahTimeCriterion": "fitrah-time",
    "responsibilityCriterion": "responsibility",
    "fitrahSurplusCriterion": "fitrah-surplus",
}
STATUS = {"met": "SATISFIED", "notMet": "NOT_SATISFIED", "notRequired": "NOT_APPLICABLE"}
OUTCOME = {"decisionEstablished": "ESTABLISHED", "decisionNotEstablished": "NOT_ESTABLISHED"}
UNIT = {"IDR": "IDR", "G_GOLD": "gram", "G_SILVER": "gram", "KG_PADDY": "kg", "HEAD": "head"}
LABEL = {
    "ESTABLISHED": "Kewajiban terbukti dalam lingkup penilaian.",
    "NOT_ESTABLISHED": "Syarat yang diperlukan tidak terpenuhi dalam lingkup penilaian.",
    "UNDETERMINED": "Kewajiban belum dapat diputuskan dalam lingkup penilaian.",
}


def grouping_key(item, category):
    row = item.row
    if item.collection == "assets" and row.get("owner", {}).get("relationship") in {"CUSTODY", "BORROWED"}:
        return ("custody", item.subject, category, item.id)
    if category in {"gold", "silver", "money", "income"}:
        return (item.subject, category)
    if category == "agriculture":
        return (item.subject, category, row.get("harvest_group_event_id") or item.id)
    if category == "livestock":
        return (item.subject, category, row["species"])
    return (item.subject, category, item.id)


def contexts_for(case, run_id, scenario):
    ctx, contexts, context_ids = case["context"], [], {}
    for i, subject in enumerate(case["subjects"], 1):
        sid = subject["subject_id"]
        if sid in context_ids:
            raise ContractError("SUBJECT_ID_CONFLICT", "Identitas subjek harus unik.", ["/subjects"])
        key = f"context-{run_id}-{i}"
        context_ids[sid] = key
        contexts.append(
            {
                "assessment_context_id": key,
                "subject_id": sid,
                "profile_id": ctx["requested_profile_id"],
                "profile_version": "1.0.0",
                "period_start": ctx["period"]["start"],
                "period_end": ctx["period"]["end"],
                "assessment_at": ctx["assessment_at"],
                "jurisdiction_id": ctx["jurisdiction_id"],
                "scenario_id": scenario,
            }
        )
    return contexts, context_ids


def build_scopes(case, items, classes, context_ids, conflicts, trace):
    from copy import copy as _copy
    from .classification import Item as _Item

    groups, sources = defaultdict(list), defaultdict(list)
    segment_scopes = []
    for item, classification in zip(items, classes):
        category = classification["selected_category_id"]
        if (
            item.collection == "businesses"
            and item.row.get("activity") == "MIXED"
            and item.row.get("segments")
        ):
            seg_map = {
                "MANUFACTURING": "industrialGoods",
                "BUSINESS_SERVICE": "industrialService",
                "TRADE": "trade",
            }
            for seg in item.row["segments"]:
                sc = seg_map.get(seg.get("activity"))
                if sc and seg.get("statement_id"):
                    seg_row = dict(item.row, activity=seg["activity"], statement_id=seg["statement_id"])
                    seg_item = _Item(item.collection, f"{item.id}:{seg['segment_id']}", item.index, seg_row, item.subject, item.rid)
                    skey = (item.subject, sc, seg_item.id)
                    groups[skey].append(seg_item)
                    sources[skey].extend(classification["reasoning_step_ids"])
                else:
                    trace.issue(
                        "SEGMENT_ALLOCATION_MISSING",
                        "Segmen usaha campuran memerlukan jenis aktivitas dan ID neraca per segmen.",
                        ["T1", "T2", "T3"],
                        [("S02", "Pasal 23"), ("S43", "Zakat Perusahaan")],
                        [item.pointer],
                    )
            continue
        if (
            item.collection == "businesses"
            and item.row.get("activity") == "MIXED"
            and not item.row.get("segments")
        ):
            trace.issue(
                "SEGMENT_ALLOCATION_MISSING",
                "Usaha campuran (barang & jasa) memerlukan laporan keuangan terpisah per segmen dan tidak memakai satu nisab tunggal.",
                ["T1", "T2", "T3"],
                [("S02", "Pasal 23"), ("S43", "Zakat Perusahaan")],
                [item.pointer],
            )
            continue
        if category:
            key = grouping_key(item, category)
            groups[key].append(item)
            sources[key].extend(classification["reasoning_step_ids"])
    subjects = {s["subject_id"]: s for s in case["subjects"]}
    scopes = []
    same_statement = defaultdict(set)
    monetary_scopes = defaultdict(list)
    fitrah_owners = defaultdict(int)
    unresolved_overlap = {
        item[key]
        for item in case.get("event_links", [])
        if item["kind"] == "SAME_ECONOMIC_ASSET"
        for key in ("from_id", "to_id")
    }
    transfer_targets = {e["to_id"] for e in case.get("event_links", []) if e["kind"] == "INTERNAL_TRANSFER"}
    fitrah_req_by_person: dict[str, list[str]] = {}
    for key, members in groups.items():
        if key[0] != "custody" and key[1] in {"money", "securities"}:
            monetary_scopes[key[0]].append((key, members))
        for item in members:
            if item.row.get("statement_id"):
                same_statement[item.row["statement_id"]].add(key)
            if item.collection == "fitrah_requests":
                for pid in {p["person_id"] for p in item.row["persons"]}:
                    fitrah_owners[pid] += 1
                    fitrah_req_by_person.setdefault(pid, []).append(item.id)

    # Detect genuine monetary/security mixing ambiguity (e.g., TRADING share or shared interval_minima)
    # without falsely blocking LONG_TERM productive al-mustaghallat shares coexisting with personal bank savings.
    mixed_monetary_subjects = set()
    for subj_id, pair_list in monetary_scopes.items():
        if len(pair_list) <= 1:
            continue
        has_money = any(k[1] == "money" for k, _ in pair_list)
        sec_items = [m for k, ms in pair_list if k[1] == "securities" for m in ms]
        if not (has_money and sec_items):
            continue
        sec_ids = {m.id for m in sec_items}
        money_items = [m for k, ms in pair_list if k[1] == "money" for m in ms]
        shared_interval = any(
            set(iv.get("member_asset_ids", [])) & sec_ids
            for mi in money_items
            for iv in mi.row.get("history", {}).get("interval_minima", [])
        )
        non_productive_longterm = any(
            (m.row.get("security") or {}).get("holding_intent") != "LONG_TERM"
            or (m.row.get("security") or {}).get("issuer_sector") not in {"INDUSTRY", "SERVICES", "EXTRACTIVE"}
            for m in sec_items
        )
        if shared_interval or non_productive_longterm:
            mixed_monetary_subjects.add(subj_id)

    for key, members in groups.items():
        if key[0] == "custody":
            _, subject, category, _ = key
        else:
            subject, category, *_ = key
        scope = Scope(
            f"assessment-{len(scopes) + 1}",
            category,
            dict(METHODS["categories"][category]),
            case,
            members,
            trace,
            context_ids[subject],
            subjects[subject],
            sources[key],
        )
        if category in {"securities", "corporate"}:
            classification = next(c for c in classes if c["classification_id"] == members[0].rid)
            branch = classification["recommended_branch"]
            if branch:
                scope.spec = dict(METHODS["branches"][branch])
            else:
                scope.method_pending = True
        elif category == "livestock" and (
            case["context"]["requested_profile_id"] == "profile_ID_BAZNAS_LIVESTOCK_v1"
            or any(i.row.get("policy_table_version") == "BAZNAS-FIQH-2026" for i in members)
        ):
            scope.spec = dict(METHODS["branches"]["LIV_BAZNAS_FIQH_ACTIVE"])
        if any(
            len(same_statement[i.row.get("statement_id")]) > 1 for i in members if i.row.get("statement_id")
        ):
            scope.flag(
                "BUSINESS_SCOPE_OVERLAP",
                "Satu neraca dipakai pada beberapa lingkup. Segmentasi atau cakupan perlu dipastikan.",
            )
        if category in {"money", "securities"} and key[0] != "custody" and subject in mixed_monetary_subjects:
            scope.flag(
                "MONETARY_GROUP_METHOD_REVIEW",
                "Uang dan surat berharga pada pemilik yang sama memerlukan pemeriksaan metode basis dan penggabungan.",
                ("T2", "T3", "T4"),
            )
        if any(i.id in unresolved_overlap for i in members):
            scope.flag(
                "ECONOMIC_ASSET_OVERLAP",
                "Dua entri dirujuk sebagai hak ekonomi yang sama. Pastikan representasi tunggal dan cakupannya.",
                ("T2", "T3", "T4"),
            )
        if category == "fitrah" and any(fitrah_owners[p["person_id"]] > 1 for p in members[0].row["persons"]):
            conflict_ids = sorted(
                {
                    fid
                    for p in members[0].row["persons"]
                    if fitrah_owners[p["person_id"]] > 1
                    for fid in fitrah_req_by_person.get(p["person_id"], [])
                }
            )
            scope.operands["overlapping_fitrah_ids"] = conflict_ids
            scope.flag(
                "FITRAH_SCOPE_OVERLAP",
                "Jiwa yang sama tercantum pada lebih dari satu entri fitrah. Tinjau kedua entri lalu hapus atau gabungkan duplikatnya agar tidak terhitung ganda.",
            )
        if category in {"gold", "silver", "otherMetal"} and key[0] != "custody" and any(
            (other[0] != "custody" and other[0] == subject and other[1] in {"gold", "silver", "otherMetal"} and other[1] != category)
            for other in groups
        ):
            scope.flag(
                "METAL_GROUP_VALUATION_REVIEW",
                "Kelompok beberapa logam memerlukan valuasi kompatibel dan acuan emas maal.",
            )
        if any((item.collection, item.id) in conflicts for item in members):
            scope.flag("CONFLICT", "Fakta berbeda ditemukan untuk identitas ekonomi yang sama.")
        collections = {i.collection for i in members}
        expected = {"trade": "businesses", "income": "income_events"}.get(category)
        if expected and expected not in collections:
            if (
                category == "trade"
                and collections == {"herds"}
                and members[0].row.get("husbandry") == "STALL_FED"
                and members[0].row.get("purpose") == "RESALE"
                and members[0].row.get("count")
            ):
                sp = members[0].row["species"]
                comm = "CATTLE" if sp in {"CATTLE", "BUFFALO"} else ("GOAT_SHEEP" if sp in {"GOAT", "SHEEP"} else None)
                reg_hint = case["context"].get("region_code") or case["context"].get("institution_scope_id")
                ap = lookup_admin_price(comm, "IDR_PER_HEAD", reg_hint, scope.local_day) if comm else None
                if ap and ap["is_valid_window"] and Decimal(ap["value_idr"]) > 0:
                    scope.admin_price = ap
                    est = Decimal(members[0].row["count"]) * Decimal(ap["value_idr"])
                    scope.operands["estimated_livestock_trade_value_idr"] = str(est)
                    scope.operands["admin_price_source_name"] = ap["source_name"]
                    scope.flag(
                        "SEPARATE_SCOPE_REQUIRED",
                        f"Ternak dikandangkan untuk dijual masuk lingkup niaga. Taksiran nilai stok menurut harga Admin ({ap['source_name']}) sebesar Rp{int(est):,}".replace(",", ".")
                        + "; lengkapi neraca usaha/utang dagang pada modul Perniagaan/Perusahaan agar aktiva lancar neto dapat dinilai.",
                    )
                else:
                    scope.flag(
                        "SEPARATE_SCOPE_REQUIRED",
                        "Ternak dikandangkan untuk dijual masuk lingkup niaga. Lengkapi neraca usaha dan harga pasar ternak pada tanggal penilaian.",
                    )
            else:
                scope.flag(
                    "SEPARATE_SCOPE_REQUIRED",
                    "Klasifikasi tersedia. Isi neraca usaha atau ledger yang sesuai untuk asesmen.",
                )
            if category == "trade" and "assets" in collections:
                scope.ask(
                    f"fq-{scope.id}-trade-statement",
                    "/statements",
                    "Aset ini diniatkan untuk diperjualbelikan (masuk kategori niaga). Berapa kas usaha, nilai persediaan, piutang tertagih, utang dagang jangka pendek, serta kapan akhir siklus operasinya?",
                    "Emas/barang yang diperjualbelikan tidak dihitung sebagai emas simpanan melainkan sebagai harta perniagaan berbasis aktiva lancar neto.",
                    "Setelah neraca usaha dilengkapi, zakat perniagaan dinilai 2,5% atas aktiva lancar neto bila >= nilai 85 g emas dan telah melewati 1 tahun haul.",
                )
        elif category == "income" and any(i.id in transfer_targets for i in members):
            scope.flag(
                "INTERNAL_TRANSFER_IN_INCOME",
                "Arus transfer internal tidak memenuhi identitas penerimaan baru.",
            )
        elif scope.alternative and category != "fitrah" and scope.case["context"]["requested_profile_id"] not in {"profile_ID_BAZNAS_2025_v1", "profile_ID_BAZNAS_LIVESTOCK_v1"}:
            scope.flag("UNSUPPORTED", "Profil alternatif ini hanya menilai fitrah massa.")
        else:
            prepare(scope)
        scopes.append(scope)
    # Conflicting members cannot be removed to turn an incomplete group into a valid one.
    for scope in scopes:
        for item, classification in zip(items, classes):
            if (
                (item.collection, item.id) in conflicts
                and item.subject == scope.subject["subject_id"]
                and scope.category in classification["candidate_category_ids"]
            ):
                scope.flag(
                    "CONFLICT",
                    "Anggota kelompok memiliki nilai yang saling bertentangan.",
                    policy="BP-GROUPING",
                )
    return scopes


def selected_policy_id(scope):
    if scope.method_pending:
        return None
    if scope.alternative and scope.category == "fitrah":
        return FIT_ALT_POLICY
    return policy_id(scope.category, scope.branch)


def materialize(scope):
    a, p = scope.id, selected_policy_id(scope)
    subj_node = scope.context + "-subject"
    subj_snap = scope.context + "-subject-snap"
    subj_type_cls = (
        "Person"
        if scope.subject["subject_type"] == "PERSON"
        else ("CorporateEntity" if scope.category == "corporate" else "BusinessEntity")
    )
    facts = [
        (a, "type", "ObligationAssessment"),
        (a, "type", "ZakatAssessment"),
        (a, "requiredCriteriaClosed", "b:false" if scope.method_pending else "b:true"),
        (a, "allDataValid", "b:false" if scope.method_pending else "b:true"),
        (a, "blockingIssueCount", "i:" + str(int(scope.t2_issue))),
        (a, "assessmentSubjectSnapshot", subj_snap),
        (subj_snap, "type", "SubjectSnapshot"),
        (subj_snap, "subjectSnapshotOf", subj_node),
        (subj_node, "type", subj_type_cls),
        *(([(subj_node, "type", "BusinessEntity")]) if subj_type_cls == "CorporateEntity" else []),
        (scope.context, "type", "AssessmentContext"),
    ]
    if p:
        facts.append((a, "selectedCategoryPolicy", p))
    if scope.category == "corporate" and scope.items:
        row0 = scope.items[0].row
        corp_act = row0.get("activity")
        if corp_act not in {"CORPORATE_TRADING_MANUFACTURING", "CORPORATE_SERVICE_PROFIT"}:
            corp_act = (
                "CORPORATE_SERVICE_PROFIT"
                if corp_act == "BUSINESS_SERVICE"
                else "CORPORATE_TRADING_MANUFACTURING"
            )
        facts.append((subj_snap, "corporateActivityCode", "s:" + corp_act))
        if row0.get("corporate_legal_form") and row0["corporate_legal_form"] != "UNKNOWN":
            facts.append((subj_snap, "corporateLegalForm", "s:" + row0["corporate_legal_form"]))
        frac = scope.subject.get("business_muslim_ownership_fraction")
        frac_dec = Decimal(frac) if frac is not None else Decimal(1)
        if frac_dec == 1 and scope.facts.get("subjectCriterion") == "met":
            facts.append((subj_snap, "muslimOwnedEntityConfirmed", "b:true"))
        elif 0 < frac_dec < 1:
            facts.extend(
                [
                    (subj_snap, "partialMuslimOwnershipConfirmed", "b:true"),
                    (subj_snap, "muslimOwnershipFraction", "d:" + dec(frac_dec)),
                ]
            )
        if scope.corporate_anti_double:
            facts.append((a, "entityZakatSettled", "b:true"))
    elif scope.facts.get("subjectCriterion") == "met":
        facts.append(
            (
                subj_snap,
                "muslimSubject" if scope.subject["subject_type"] == "PERSON" else "muslimOwnedEntityConfirmed",
                "b:true",
            )
        )
    if scope.items and scope.facts.get("lawfulnessCriterion") == "met":
        facts.extend(
            [
                (a, "includedComponentCount", f"i:{len(scope.items)}"),
                (a, "knownLawfulComponentCount", f"i:{len(scope.items)}"),
            ]
        )
    if scope.operands.get("ownership_relationship_code") == "CUSTODY":
        facts.append((a, "ownershipRelationshipCode", "s:CUSTODY"))
    elif scope.items and scope.facts.get("ownershipCriterion") == "met":
        facts.extend(
            [
                (a, "includedComponentCount", f"i:{len(scope.items)}"),
                (a, "fullOwnedComponentCount", f"i:{len(scope.items)}"),
            ]
        )
    if "haulCriterion" in scope.required and scope.facts.get("haulCriterion") in {"met", "notMet"}:
        facts.append(
            (a, "temporalEvaluationCode", "s:" + ("MET" if scope.facts["haulCriterion"] == "met" else "NOT_MET"))
        )

    facts.extend(
        [
            (a, "assessmentContext", scope.context),
            (scope.context, "contextSubject", subj_node),
            (scope.context, "contextPeriod", scope.context + "-period"),
            (scope.context, "contextStandard", scope.case["context"]["requested_profile_id"]),
        ]
    )
    evaluation = {}
    relevant = set(scope.required) | set(BRANCHES[scope.branch]["explicit_not_applicable"])
    for i, criterion in enumerate(CRITERIA, 1):
        if criterion not in relevant:
            continue
        ev = f"{a}-criterion-{i}"
        evaluation[ev] = criterion
        facts += [(a, "hasEvaluation", ev), (ev, "evaluatesCriterion", criterion)]
        status = scope.facts.get(criterion) if criterion in scope.required else "notRequired"
        # Let dedicated Pellet SWRL rules derive criterionStatus from domain facts wherever supported.
        omit_reported = (
            (criterion == "subjectCriterion" and status == "met")
            or (criterion == "lawfulnessCriterion" and status == "met" and bool(scope.items))
            or (criterion == "ownershipCriterion" and (scope.operands.get("ownership_relationship_code") == "CUSTODY" or (status == "met" and bool(scope.items))))
            or (criterion == "haulCriterion" and criterion in scope.required and status in {"met", "notMet"})
            or (status == "notRequired" and criterion in {"haulCriterion", "nisabCriterion"})
        )
        if status and (scope.method_pending or not omit_reported):
            facts.append((ev, "reportedCriterion", status))
    if "nisabCriterion" in scope.required and scope.basis is not None and scope.limit is not None:
        unit = UNIT[scope.unit]
        facts.extend(
            [
                (a, "basisComplete", "b:true"),
                (a, "comparableBasisConfirmed", "b:true"),
                (a, "basisValue", "d:" + dec(scope.basis)),
                (a, "thresholdValue", "d:" + dec(scope.limit)),
                (a, "basisUnit", unit),
                (a, "thresholdUnit", unit),
            ]
        )
    if scope.share_coverage == "MATCHED_FIXTURE":
        facts.append((a, "coverageMatched", "b:true"))
    if scope.irrigation:
        event = f"{a}-event"
        facts += [(a, "assessmentHarvest", event), (event, "hasIrrigationMethod", scope.irrigation)]
    queries = [(ev, "criterionStatus", status) for ev in evaluation for status in STATUS]
    queries += [(a, "decisionStatus", status) for status in OUTCOME]
    if scope.irrigation:
        from .kb import graph, Z, RDF, terms

        queries += [
            (a, "applicableRate", code)
            for code in terms(Z[p], Z.policyUsesParameter)
            if (Z[code], RDF.type, Z.RateParameter) in graph
        ]
    if scope.category in {"securities", "corporate"}:
        queries.append((a, "coverageStatus", "coverageConfirmedSameObligation"))
    if scope.admin_price:
        ap = scope.admin_price
        obs = f"{a}-admin-price-obs"
        pctx = f"{a}-price-ctx"
        reg_iri = ap["region_iri"]
        facts.extend(
            [
                (pctx, "type", "AssessmentContext"),
                (obs, "type", "AdminPriceObservation"),
                (obs, "priceSourceTier", "s:ADMIN_OFFICIAL"),
                (obs, "priceAmountIDR", "d:" + ap["value_idr"]),
                (obs, "appliesToRegion", reg_iri),
                (pctx, "contextEvaluatesPrice", obs),
                (pctx, "assessmentRegion", reg_iri),
                (pctx, "assessmentDateInt", f"i:{ap['assessment_date_int']}"),
                (obs, "priceValidFromInt", f"i:{ap['valid_from_int']}"),
                (obs, "priceValidUntilInt", f"i:{ap['valid_until_int']}"),
            ]
        )
        queries.extend(
            [
                (obs, "observationStatus", "priceValid"),
                (obs, "observationStatus", "priceExpired"),
            ]
        )
    if scope.fitrah_region_iri:
        from .kb import FITRAH_TARIFFS

        facts.append((scope.context, "assessmentRegion", scope.fitrah_region_iri))
        queries.extend((a, "selectedFitrahTariff", t["tariff_id"]) for t in FITRAH_TARIFFS)
    if scope.livestock_band_branch == "LIV_BAZNAS_FIQH_ACTIVE" and scope.basis is not None:
        sp = scope.items[0].row["species"]
        facts.extend(
            [
                (a, "assessmentSpeciesCode", "s:" + sp),
                (a, "livestockHeadCount", "i:" + str(int(scope.basis))),
            ]
        )
        queries.extend(
            (a, "selectedLivestockBand", b["band_id"])
            for b in LIVESTOCK
            if b.get("policy_branch") == "LIV_BAZNAS_FIQH_ACTIVE" and b["species"] == sp
        )
    return facts, queries, evaluation


def assessment(scope, proof, evaluations, calculate=True):
    trace = scope.trace
    origins, criteria = {}, []
    ctx_pointers = scope.pointers + ["/context/assessment_at", "/context/period"]
    notice = "Basis perlu dilengkapi sebelum nominal dapat dihitung."
    for ev, criterion in evaluations.items():
        found = [h for h in proof if h[0] == ev and h[1] == "criterionStatus"]
        reason_codes = []
        if len(found) == 1:
            head = found[0]
            steps = [trace.witness(head, proof[head], ctx_pointers, scope.citations, scope.steps)]
            origins[head] = steps[0]
            status = STATUS[head[2]]
        elif len(found) > 1:
            status = "CONFLICT"
            steps = list(scope.steps)
            scope.flag("CONFLICT", "Satu kriteria memiliki beberapa status yang bertentangan.")
        else:
            status = "UNKNOWN"
            reason_codes.append("FACTS_OR_PARAMETER_REQUIRED")
            steps = [
                trace.step(
                    "VALIDATION",
                    f"Fakta atau parameter untuk {CRITERION_OUTPUT[criterion]} belum cukup.",
                    facts=ctx_pointers,
                    inputs=scope.steps,
                    citations=scope.citations,
                    rule_ids=["BP-ASSESS-BRIDGE"],
                )
            ]
        criteria.append(
            {
                "criterion_id": CRITERION_OUTPUT[criterion],
                "status": status,
                "basis": measure(scope.basis, scope.unit)
                if criterion == "nisabCriterion" and scope.basis is not None and scope.basis >= 0
                else None,
                "threshold": measure(scope.limit, scope.unit)
                if criterion == "nisabCriterion" and scope.limit is not None
                else None,
                "reason_codes": reason_codes,
                "reasoning_step_ids": steps,
            }
        )
    outcomes = [h for h in proof if h[0] == scope.id and h[1] == "decisionStatus"]
    step_inputs = [sid for c in criteria for sid in c["reasoning_step_ids"]]
    if len(outcomes) == 1 and not scope.t2_issue:
        head = outcomes[0]
        decision = OUTCOME[head[2]]
        decision_step = trace.witness(head, proof[head], ctx_pointers, scope.citations, step_inputs, origins)
    else:
        decision = "UNDETERMINED"
        if len(outcomes) > 1:
            scope.flag(
                "CONFLICT",
                "Ada dua keputusan yang bertentangan pada lingkup yang sama.",
                policy="BP-ASSESS-BRIDGE",
            )
        decision_step = trace.step(
            "DECISION_COMBINATION",
            LABEL[decision],
            facts=ctx_pointers,
            inputs=step_inputs + scope.steps,
            citations=scope.citations,
            rule_ids=["BP-ASSESS-BRIDGE"],
        )
    if decision == "UNDETERMINED" and not scope.t2_issue:
        scope.flag("CRITERIA_INCOMPLETE", "Lengkapi bukti kriteria yang belum diketahui.", severity="MISSING")
    coverage = scope.share_coverage
    coverage_head = (scope.id, "coverageStatus", "coverageConfirmedSameObligation")
    if coverage_head in proof:
        coverage = "CONFIRMED_SAME_OBLIGATION"
        scope.steps.append(
            trace.witness(coverage_head, proof[coverage_head], ctx_pointers, scope.citations, [decision_step])
        )
        if scope.category == "securities":
            scope.flag(
                "ISSUER_COVERED_FIXTURE",
                "Cakupan emiten terkonfirmasi dalam fixture pada lingkup ini.",
                ("T3", "T4"),
                "REVIEW",
            )
        elif scope.category == "corporate":
            scope.flag(
                "ISSUER_COVERED_FIXTURE",
                "Pembayaran zakat tingkat entitas ditandai sudah ditunaikan oleh pengguna; verifikasi bukti pembayaran dan kesamaan periode sebelum mengecualikan saham terkait.",
                (),
                "INFO",
            )
    elif coverage == "MATCHED_FIXTURE":
        coverage = "UNVERIFIED"
        scope.flag("TRACE_INCOMPLETE", "Status cakupan zakat emiten belum terkonfirmasi otomatis pada pemeriksaan ini.", ("T3", "T4"))
    if scope.admin_price:
        obs = f"{scope.id}-admin-price-obs"
        ap = scope.admin_price
        valid_h = (obs, "observationStatus", "priceValid")
        exp_h = (obs, "observationStatus", "priceExpired")
        src_id = (
            "SRC_ANTAM_LOGAM_MULIA"
            if ap["commodity"] in {"GOLD_MAAL", "SILVER_999"}
            else "SRC_BAPANAS_PANEL_HARGA"
        )
        if valid_h in proof:
            scope.steps.append(
                trace.witness(valid_h, proof[valid_h], ["/context/assessment_at"], [(src_id, ap["source_name"])], scope.steps)
            )
        elif exp_h in proof:
            scope.steps.append(
                trace.witness(exp_h, proof[exp_h], ["/context/assessment_at"], [(src_id, ap["source_name"])], scope.steps)
            )
        elif ap["is_valid_window"] or scope.operands.get("admin_price_expired"):
            scope.flag("TRACE_INCOMPLETE", "Validasi masa berlaku harga acuan resmi belum terkonfirmasi otomatis. Periksa tanggal dan harga acuan sebelum menggunakan nominal.", ("T2", "T3"))
    if scope.fitrah_expected_tariff_id:
        tf_head = (scope.id, "selectedFitrahTariff", scope.fitrah_expected_tariff_id)
        if tf_head in proof:
            scope.steps.append(
                trace.witness(tf_head, proof[tf_head], ctx_pointers, scope.citations, scope.steps)
            )
        else:
            scope.flag("TRACE_INCOMPLETE", "Pemilihan tarif fitrah daerah belum terkonfirmasi otomatis pada pemeriksaan ini.", ("T3",))
    calculations = compute(scope, proof, decision, decision_step) if calculate else []
    if calculate and decision == "ESTABLISHED" and not calculations and not scope.t3_issue:
        scope.flag("T3_FACTS_REQUIRED", notice, ("T3",), "MISSING")
    readiness = (
        "UNSUPPORTED"
        if any(x[3] == "UNSUPPORTED" for x in scope.issues)
        else ("REVIEW_REQUIRED" if any(x[2] in {"REVIEW", "ERROR"} for x in scope.issues) else "EXECUTABLE")
    )
    incomplete = any(x[2] == "MISSING" for x in scope.issues)
    return {
        "assessment_id": scope.id,
        "assessment_context_id": scope.context,
        "category_id": scope.category,
        "category_policy_id": selected_policy_id(scope),
        "group_member_ids": [i.id for i in scope.items],
        "input_status": "INCOMPLETE" if incomplete else "VALID",
        "decision_status": decision,
        "readiness": readiness,
        "completeness": "PARTIAL" if incomplete or scope.t3_issue else "COMPLETE",
        "coverage_status": coverage,
        "criteria": criteria,
        "calculations": calculations,
        "reason_codes": [x[3] for x in scope.issues],
        "issue_ids": [x[0] for x in scope.issues],
        "reasoning_step_ids": list(dict.fromkeys([*scope.steps, decision_step])),
        "statement": LABEL[decision],
        "summary": LABEL[decision],
    }


def compute(scope, proof, decision, decision_step):
    if scope.t3_issue or scope.basis is None:
        return []
    if decision == "NOT_ESTABLISHED" and scope.unit != "UNKNOWN":
        unit = scope.result_unit or scope.unit
        output = measure(Decimal(0), unit)
        basis = measure(scope.basis, scope.unit) if scope.basis >= 0 else None
        formula = "zero-after-proven-failed-criterion"
        step = scope.trace.step(
            "CALCULATION",
            "Besaran nol karena syarat wajib pada lingkup ini terbukti gagal.",
            facts=scope.pointers,
            inputs=[decision_step],
            parameters=scope.params,
            citations=scope.citations,
            rule_ids=["BP-DECIMAL"],
        )
        return [
            {
                "calculation_id": f"calc-{scope.id}-1",
                "kind": "NO_AMOUNT_DUE",
                "basis": basis,
                "rate": None,
                "formula_id": formula,
                "raw_result": output,
                "display_result": output,
                "rounding_policy_id": "EXACT_DECIMAL",
                "parameter_ids": list(scope.params),
                "reasoning_step_ids": [step],
            }
        ]
    if decision != "ESTABLISHED":
        return []
    steps, outputs = [decision_step], []
    if scope.irrigation:
        selected = [h for h in proof if h[:2] == (scope.id, "applicableRate")]
        if len(selected) > 1:
            scope.flag("CONFLICT", "Pellet menghasilkan beberapa tarif pada satu asesmen.", ("T3",))
            return []
        if not selected:
            scope.flag("TRACE_INCOMPLETE", "Penentuan kadar pengairan belum terkonfirmasi otomatis pada pemeriksaan ini.", ("T3",))
            return []
        (rate_head,) = selected
        scope.rate_id = rate_head[2]
        scope.rate = scope.parameter(scope.rate_id)
        if scope.rate is None:
            return []
        steps.append(
            scope.trace.witness(rate_head, proof[rate_head], scope.pointers, scope.citations, scope.steps)
        )
    if scope.animal:
        band = scope.selected_band
        if scope.livestock_band_branch == "LIV_BAZNAS_FIQH_ACTIVE":
            band_head = (scope.id, "selectedLivestockBand", band["band_id"])
            if band_head in proof:
                steps.append(
                    scope.trace.witness(band_head, proof[band_head], scope.pointers, scope.citations, scope.steps)
                )
            else:
                scope.flag("TRACE_INCOMPLETE", "Pemilihan baris tabel zakat ternak belum terkonfirmasi otomatis pada pemeriksaan ini.", ("T3",))
                return []
        for item in scope.animal:
            age = (
                f"umur {item['age_years_operator']} {item['age_years_value']} tahun"
                if item["age_years_operator"]
                else "umur tidak disebutkan pada baris"
            )
            sex = item["sex"] if item["sex"] != "UNSPECIFIED_BY_THIS_ROW" else "tidak disebutkan pada baris"
            spec = f"{band['band_id']}/{band.get('version') or band.get('table_version', '2.1.0')}; {age}; jenis kelamin {sex}"
            outputs.append((Decimal(item["count"]), "HEAD", item["species"], spec))
    elif scope.rate is not None:
        outputs = [(scope.basis * scope.rate, scope.result_unit or scope.unit, None, None)]
    records = []
    for i, (result, unit, species, qualifier) in enumerate(outputs, 1):
        used_formula = (
            scope.formula if not scope.selected_band else f"livestock-{scope.selected_band['band_id']}"
        )
        payload = measure(result, unit, species, qualifier)
        instruction = f"{used_formula}: basis={scope.basis} {scope.unit}, kadar={scope.rate}, hasil mentah={result} {unit}. Presisi desimal exact."
        if qualifier:
            instruction += f" {qualifier}"
        step = scope.trace.step(
            "CALCULATION",
            instruction,
            facts=scope.pointers,
            inputs=steps,
            parameters=scope.params,
            citations=scope.citations,
            rule_ids=["BP-DECIMAL"],
        )
        calc_entry = {
            "calculation_id": f"calc-{scope.id}-{i}",
            "kind": "CONDITIONAL_ESTIMATE"
            if scope.conditional
            else "ASSESSED_AMOUNT"
            if unit == "IDR"
            else "IN_KIND_DUE",
            "basis": measure(scope.basis, scope.unit) if scope.basis >= 0 else None,
            "rate": dec(scope.rate) if scope.rate is not None else None,
            "formula_id": used_formula,
            "raw_result": payload,
            "display_result": payload,
            "rounding_policy_id": "EXACT_DECIMAL",
            "parameter_ids": list(scope.params),
            "reasoning_step_ids": [step],
        }
        if unit == "IDR" and scope.accounted_prior is not None and not scope.conditional:
            rem = max(Decimal(0), result - scope.accounted_prior)
            calc_entry["previously_accounted"] = measure(scope.accounted_prior, "IDR")
            calc_entry["remaining_payable"] = measure(rem, "IDR")
        records.append(calc_entry)
    return records


def _compute_totals(assessments, issues, trace, classes):
    # Group finalized non-conditional, non-issuer-covered due calculations by compatible unit/species/qualifier.
    by_unit = defaultdict(list)
    included_assessments = set()
    all_assessment_ids = [a["assessment_id"] for a in assessments]
    has_blocking_t4 = any(
        i["code"] in {
            "INCOME_ASSET_OVERLAP_REVIEW",
            "MONETARY_GROUP_METHOD_REVIEW",
            "ECONOMIC_ASSET_OVERLAP",
            "BUSINESS_SCOPE_OVERLAP",
            "FITRAH_SCOPE_OVERLAP",
        }
        for i in issues
    )
    if has_blocking_t4:
        return []
    for a in assessments:
        if a["decision_status"] != "ESTABLISHED" or (
            a["coverage_status"] == "CONFIRMED_SAME_OBLIGATION" and a["category_id"] != "corporate"
        ):
            continue
        for c in a["calculations"]:
            if c["kind"] in {"ASSESSED_AMOUNT", "IN_KIND_DUE"}:
                raw = c["raw_result"]
                key = (a["assessment_context_id"], raw["unit"], raw.get("species"), raw.get("qualifier"))
                by_unit[key].append((a["assessment_id"], c["calculation_id"], Decimal(raw["value"]), c["reasoning_step_ids"]))
                included_assessments.add(a["assessment_id"])
    excluded_all = [aid for aid in all_assessment_ids if aid not in included_assessments]
    if not by_unit:
        return []
    totals = []
    single_complete = (
        len(by_unit) == 1
        and all(c["selected_category_id"] for c in classes)
        and not excluded_all
        and not has_blocking_t4
        and all(a["readiness"] == "EXECUTABLE" and a["input_status"] == "VALID" for a in assessments)
    )
    for idx, ((_context, unit, species, qualifier), entries) in enumerate(by_unit.items(), 1):
        val = sum((v for _, _, v, _ in entries), Decimal(0))
        calc_ids = [cid for _, cid, _, _ in entries]
        prior_steps = list(dict.fromkeys(sid for _, _, _, sids in entries for sid in sids))
        a_ids = {aid for aid, _, _, _ in entries}
        excl = [aid for aid in all_assessment_ids if aid not in a_ids]
        kind = "COMPLETE_COMPATIBLE_TOTAL" if single_complete else "KNOWN_SUBTOTAL"
        step = trace.step(
            "AGGREGATION",
            f"Subtotal terverifikasi ({kind}) untuk satuan {unit}: {dec(val)} {unit}; mengecualikan lingkup belum tuntas/beda satuan: {excl or 'tidak ada'}.",
            facts=[],
            inputs=prior_steps,
            citations=[("S02", "Pasal 2; Prinsip agregasi kompatibel")],
            rule_ids=["BP-GROUPING", "BP-DECIMAL"],
        )
        totals.append(
            {
                "total_id": f"total-{idx}",
                "kind": kind,
                "member_calculation_ids": calc_ids,
                "excluded_assessment_ids": excl,
                "amount": measure(val, unit, species, qualifier),
                "completeness": "COMPLETE" if kind == "COMPLETE_COMPATIBLE_TOTAL" else "PARTIAL",
                "reasoning_step_ids": [step],
            }
        )
    return totals


def rupiah(value):
    return "Rp" + format(Decimal(value), ",f").translate(str.maketrans(",.", ".,"))


def _build_asset_relationships(case, scopes, classes, link_steps):
    rels = []
    items_by_id = {i.id: i for s in scopes for i in s.items}
    # 1. Custody holdings or embedded custody deductions
    for s in scopes:
        if s.operands.get("ownership_relationship_code") == "CUSTODY":
            rels.append(
                {
                    "relationship_id": f"rel-custody-{s.id}",
                    "kind": "CUSTODY_EXCLUSION",
                    "entity_ids": [i.id for i in s.items],
                    "summary": "Dana titipan dipisahkan dari harta pribadi pemilik rekening.",
                    "causal_effect": "Dana tidak dimiliki penuh sehingga tidak dikenai zakat oleh pemegang amanah dan tidak menambah basis tabungan.",
                    "source_ids": ["S02"],
                    "reasoning_step_ids": list(s.steps[:2]),
                }
            )
        if s.operands.get("custody_excluded_from_reported_balance"):
            amt = s.operands["custody_excluded_from_reported_balance"]
            rels.append(
                {
                    "relationship_id": f"rel-custody-split-{s.id}",
                    "kind": "EMBEDDED_CUSTODY_DEDUCTION",
                    "entity_ids": [i.id for i in s.items],
                    "summary": f"Porsi titipan pihak lain sebesar {rupiah(amt)} dikurangkan dari saldo terlapor sebelum menilai nisab tabungan.",
                    "causal_effect": "Hanya porsi milik penuh pemilik yang dibandingkan terhadap nisab 85 g emas.",
                    "source_ids": ["S02"],
                    "reasoning_step_ids": list(s.steps[:2]),
                }
            )
        if s.operands.get("expected_event_ids"):
            rels.append(
                {
                    "relationship_id": f"rel-expected-inc-{s.id}",
                    "kind": "EXPECTED_INCOME_EXCLUDED",
                    "entity_ids": list(s.operands["expected_event_ids"]),
                    "summary": "Penerimaan yang berstatus perkiraan/belum diterima dikeluarkan dari basis penghasilan berjalan.",
                    "causal_effect": (f"Nilai {rupiah(s.operands['expected_amount_idr'])} belum masuk perhitungan karena belum diterima."
                                      if s.operands["expected_amount_idr"] is not None else
                                      "Jumlah rencana belum lengkap. Hanya penghasilan yang sudah diterima masuk dalam dasar perhitungan."),
                    "source_ids": ["KA_SK15_2026"],
                    "reasoning_step_ids": list(s.steps[:2]),
                }
            )
    # 2. Gold/metal saving vs trade resale separation
    gold_save = [s for s in scopes if s.category == "gold"]
    trade_resale = [s for s in scopes if s.category == "trade" and any(
        i.row.get("kind") == "GOLD" and i.row.get("purpose") == "RESALE" for i in s.items)]
    if gold_save and trade_resale:
        rels.append(
            {
                "relationship_id": "rel-gold-purpose-split",
                "kind": "PURPOSE_SPLIT_GOLD_VS_TRADE",
                "entity_ids": [i.id for s in gold_save for i in s.items] + [i.id for s in trade_resale for i in s.items],
                "summary": "Emas simpanan dan stok emas untuk dijual dinilai terpisah.",
                "causal_effect": "Emas simpanan diuji dalam gram murni (85 g), sedangkan emas dagangan masuk aktiva lancar niaga dan tidak digabung bobot gramnya ke simpanan emas pribadi.",
                "source_ids": ["S02", "S09"],
                "reasoning_step_ids": list(dict.fromkeys(step for s in gold_save + trade_resale for step in s.steps)),
            }
        )
    # 2b. Corporate entity settled zakat protecting shareholder securities (anti-double zakat)
    corp_settled = [s for s in scopes if s.category == "corporate" and s.corporate_anti_double]
    share_scopes = [s for s in scopes if s.category == "securities"]
    if corp_settled and share_scopes:
        corp_names = ", ".join(
            i.row.get("activity_description") or "Perusahaan"
            for s in corp_settled
            for i in s.items
        )
        share_names = ", ".join(
            i.row.get("asset_label") or "Saham terkait"
            for s in share_scopes
            for i in s.items
        )
        rels.append(
            {
                "relationship_id": "rel-corp-share-anti-double",
                "kind": "ISSUER_EXCLUSION_REVIEW",
                "entity_ids": [i.id for s in corp_settled for i in s.items] + [i.id for s in share_scopes for i in s.items],
                "summary": f"Anda menandai zakat sudah ditunaikan di tingkat entitas ({corp_names}) sekaligus mencatat {share_names}. Periksa apakah keduanya mencakup periode dan porsi hak yang sama.",
                "causal_effect": "Zakat badan usaha tetap dihitung atas porsi Muslim di level entitas; saham terkait hanya dikecualikan bila bukti pembayaran zakat perusahaan pada periode yang sama sudah terkonfirmasi (bukan sekadar rencana).",
                "source_ids": ["S43", "S01"],
                "reasoning_step_ids": list(dict.fromkeys(step for s in corp_settled + share_scopes for step in s.steps)),
            }
        )
    # 3. Event links (FROM_INCOME, INTERNAL_TRANSFER, SAME_ECONOMIC_ASSET)
    for idx, link in enumerate(case.get("event_links", [])):
        kind = link["kind"]
        if kind == "FROM_INCOME":
            rels.append(
                {
                    "relationship_id": f"rel-link-{idx + 1}",
                    "kind": "FROM_INCOME_PROVENANCE",
                    "entity_ids": [link["from_id"], link["to_id"]],
                    "summary": "Sebagian tabungan berasal dari penghasilan yang dicatat.",
                    "causal_effect": "Asal gaji ini tidak membuat saldo tabungan otomatis bebas zakat sesudah mencapai haul 1 tahun, dan tidak dihitung ulang sebagai pendapatan baru.",
                    "source_ids": ["S02", "S47"],
                    "reasoning_step_ids": [],
                }
            )
        elif kind == "INTERNAL_TRANSFER":
            rels.append(
                {
                    "relationship_id": f"rel-link-{idx + 1}",
                    "kind": "INTERNAL_TRANSFER_NON_INCOME",
                    "entity_ids": [link["from_id"], link["to_id"]],
                    "summary": "Dana dipindahkan antar rekening sendiri.",
                    "causal_effect": "Diperlakukan sebagai perpindahan kas yang sudah ada, bukan tambahan penghasilan baru.",
                    "source_ids": ["S47"],
                    "reasoning_step_ids": [],
                }
            )
        elif kind == "SAME_ECONOMIC_ASSET":
            rels.append(
                {
                    "relationship_id": f"rel-link-{idx + 1}",
                    "kind": "ECONOMIC_ASSET_OVERLAP",
                    "entity_ids": [link["from_id"], link["to_id"]],
                    "summary": "Dua catatan merujuk pada harta yang sama.",
                    "causal_effect": "Ditahan dari penjumlahan ganda agar satu kekayaan tidak dihitung dua kali.",
                    "source_ids": ["S02", "S32"],
                    "reasoning_step_ids": [],
                }
            )
        if idx in link_steps and rels and rels[-1]["relationship_id"] == f"rel-link-{idx + 1}":
            rels[-1]["reasoning_step_ids"] = [link_steps[idx]]
    return rels


def cross_asset(case, items, trace):
    steps = {}
    entities = {x.id: x for x in items}
    for link_index, link in enumerate(case.get("event_links", [])):
        if link["from_id"] not in entities or link["to_id"] not in entities:
            continue
        steps[link_index] = trace.step(
            "AGGREGATION",
            f"Relasi {link['kind']} menghubungkan {link['from_id']} dan {link['to_id']}. Basis masing-masing scope dipertahankan.",
            facts=[
                f"/event_links/{link_index}",
                entities[link["from_id"]].pointer,
                entities[link["to_id"]].pointer,
            ],
            citations=[("S02", "Pasal 8–10 dan Pasal 26–27")],
            rule_ids=["BP-SCENARIO"],
        )
        if link["kind"] != "INTERNAL_TRANSFER" and {entities[link["from_id"]].collection, entities[link["to_id"]].collection} == {
            "income_events",
            "assets",
        }:
            trace.issue(
                "INCOME_ASSET_OVERLAP_REVIEW",
                "Cakupan pendapatan dan stok simpanan perlu diperiksa sebelum total gabungan.",
                ["T4"],
                [("S02", "Pasal 8–10 dan Pasal 26–27")],
                [f"/event_links/{link_index}"],
            )
    return steps


def evaluate(case, *, run_id=None, scenario_id=None, task="T3"):
    with localcontext() as context:
        context.prec = 256
        return _evaluate(case, run_id=run_id, scenario_id=scenario_id, task=task)


def _evaluate(case, *, run_id=None, scenario_id=None, task="T3"):
    from .graph import validate_output_graph

    validate_case(case)
    run_id = run_id or f"run-{uuid4().hex[:20]}"
    ctx = case["context"]
    trace = Trace(run_id, ctx["parameter_dataset_id"], ctx["jurisdiction_id"], ctx["synthetic"])
    trace.step(
        "VALIDATION",
        "Kontrak input, periode, profil, pemilik, anggota kelompok dan rujukan bukti sudah diperiksa.",
        facts=["/context", "/subjects", "/evidence"],
        citations=POLICIES["BP-VALIDATION"]["citations"],
        rule_ids=["BP-VALIDATION"],
    )
    contexts, ids = contexts_for(case, run_id, scenario_id)
    items, conflicts, duplicates = collect(case)
    classes = classify(items, ids, conflicts, duplicates, trace, ctx["requested_profile_id"], case.get("event_links"))
    scopes = [] if task == "T1" else build_scopes(case, items, classes, ids, conflicts, trace)
    indices = {}
    if not scopes:
        proof = {}
    elif len(scopes) == 1 or "call" in PELLET.__dict__ or PELLET_POOL.size <= 1:
        facts, queries = [], []
        for scope in scopes:
            f, q, evaluations = materialize(scope)
            facts.extend(f)
            queries.extend(q)
            indices[scope.id] = evaluations
        proof = reason(facts, ASSESS_RULES, queries, trace)
    else:
        # Evaluate disjoint scopes in parallel over WorkerPool to avoid cross-product SWRL blowup.
        scope_jobs = [(scope, *materialize(scope)) for scope in scopes]
        for scope, _f, _q, evaluations in scope_jobs:
            indices[scope.id] = evaluations

        def _remap_triple(triple, src, dst):
            return tuple(
                dst + part[len(src):] if (part == src or part.startswith(src + "-")) else part
                for part in triple
            )

        def _reason_scope(job):
            scope, f_i, q_i, _ev = job
            aid = scope.id
            sink = SimpleNamespace(sessions=[])
            if aid == "assessment-1":
                proof_i = reason(f_i, ASSESS_RULES, q_i, sink)
                return proof_i, sink.sessions
            f_canon = [_remap_triple(t, aid, "assessment-1") for t in f_i]
            q_canon = [_remap_triple(t, aid, "assessment-1") for t in q_i]
            proof_canon = reason(f_canon, ASSESS_RULES, q_canon, sink)
            proof_i = {
                _remap_triple(head, "assessment-1", aid): (
                    rule,
                    {
                        k: (aid + v[len("assessment-1"):] if (v == "assessment-1" or v.startswith("assessment-1-")) else v)
                        for k, v in binding.items()
                    },
                    [_remap_triple(sup, "assessment-1", aid) for sup in support],
                )
                for head, (rule, binding, support) in proof_canon.items()
            }
            for sess in sink.sessions:
                for key_name in ("assertions", "queries", "observed", "materialized_from_previous_phase"):
                    if key_name in sess:
                        sess[key_name] = [list(_remap_triple(t, "assessment-1", aid)) for t in sess[key_name]]
            return proof_i, sink.sessions

        with ThreadPoolExecutor(max_workers=min(len(scope_jobs), PELLET_POOL.size)) as pool:
            scope_results = list(pool.map(_reason_scope, scope_jobs))
        proof = {}
        for proof_i, sessions_i in scope_results:
            trace.sessions.extend(sessions_i)
            proof.update(proof_i)
    results = [assessment(scope, proof, indices[scope.id], task != "T2") for scope in scopes]
    from .explanations import explain
    explain(items, classes, scopes, results, trace, task)
    link_steps = cross_asset(case, items, trace)
    follow_ups = [q for scope, a in zip(scopes, results) for q in scope.follow_ups
                  if (task != "T2" or "T2" in q["blocking_tasks"])
                  and not (a["decision_status"] == "NOT_ESTABLISHED" and q["field_path"].endswith("issuer_coverage"))]
    relationships = _build_asset_relationships(case, scopes, classes, link_steps)
    totals = _compute_totals(results, trace.issues, trace, classes)
    result = {
        "schema_version": "1.0",
        "artifact_kind": "ENGINE_RESULT",
        "case_id": case["case_id"],
        "case_revision": case["case_revision"],
        "run_id": run_id,
        "execution_status": "SUCCESS",
        "generated_at": stamp(),
        "ontology_version": ONTOLOGY_VERSION,
        "ruleset_version": RULESET_VERSION,
        "parameter_dataset_ids": [ctx["parameter_dataset_id"]],
        "input_hash": fingerprint(case),
        "profile_ids": [ctx["requested_profile_id"]],
        "synthetic": ctx["synthetic"],
        "contexts": contexts,
        "classifications": classes,
        "assessments": results,
        "issues": trace.issues,
        "reasoning_steps": trace.steps,
        "passages": list(trace.passages.values()),
        "parameters": list(trace.parameters.values()),
        "comparisons": [],
        "totals": totals,
        "follow_up_questions": follow_ups,
        "asset_relationships": relationships,
        "notice": "Penilaian akademik menurut profil dan fakta yang tercatat. Validasi ahli belum dilakukan.",
    }
    from .kb import PARAMETERS, RULES as KB_RULES, PASSAGES

    used = {k for s in trace.steps for k in s["rule_ids"]} | {
        k for i in trace.issues for k in i["policy_ids"]
    }
    result["audit"] = {
        "task": task,
        "pellet": trace.sessions,
        "raw": case,
        "normalized": [
            {"id": x.id, "subject": x.subject, "path": x.pointer, "collection": x.collection} for x in items
        ],
        "scopes": [
            {
                "assessment": s.id,
                "policy": selected_policy_id(s),
                "basis": str(s.basis) if s.basis is not None else None,
                "unit": s.unit,
                "operands": s.operands,
                "criteria_facts": s.facts,
                "threshold": str(s.limit) if s.limit is not None else None,
            }
            for s in scopes
        ],
        "policies": [POLICIES[k] for k in sorted(used) if k in POLICIES],
        "swrl": [KB_RULES[k] for k in sorted(used) if k in KB_RULES],
        "parameter_versions": {k: PARAMETERS[k.split("-")[0]]["version"] for k in trace.parameters},
        "references": {
            p: PASSAGES[p]
            for k in sorted(used)
            for p in (KB_RULES.get(k) or POLICIES.get(k) or {}).get("passages", [])
        },
    }
    import json

    for a in results:
        codes = a["reason_codes"]
        status = (
            "TRACE_INCOMPLETE"
            if "TRACE_INCOMPLETE" in codes
            else "CONFLICT"
            if "CONFLICT" in codes
            else a["readiness"]
            if a["readiness"] != "EXECUTABLE"
            else "UNKNOWN"
            if a["decision_status"] == "UNDETERMINED"
            else a["decision_status"]
        )
        a["status"] = status
    result["audit"] = json.loads(json.dumps(result["audit"], default=str))
    schema_validate("result", result)
    validate_output_graph(result)
    return result


def scenario_case(baseline, scenario):
    from .contracts import ENTITY_IDS

    schema_validate("scenario", scenario)
    if scenario["baseline_case_revision"] != baseline["case_revision"]:
        raise ContractError("STALE_SCENARIO", "Revisi kasus skenario sudah berubah.")
    alternative = deepcopy(baseline)
    if scenario["comparison_kind"] == "POLICY_COMPARISON":
        if (
            scenario["alternative_profile_id"] != FIT_ALT_PROFILE
            or scenario["changes"]
            or not baseline.get("fitrah_requests")
        ):
            raise ContractError(
                "ALTERNATIVE_PROFILE_UNAVAILABLE",
                "Pilihan alternatif tersedia untuk fitrah massa MUI 65/2022.",
            )
        if scenario["alternative_parameter_dataset_id"] not in (
            None,
            baseline["context"]["parameter_dataset_id"],
        ):
            raise ContractError(
                "ALTERNATIVE_PROFILE_UNAVAILABLE",
                "Dataset aktif tidak dapat diganti pada perbandingan profil.",
            )
        alternative["context"]["requested_profile_id"] = FIT_ALT_PROFILE
        validate_case(alternative)
        return alternative
    allowed = {
        "owner",
        "history",
        "asset_rights",
        "quantity",
        "purpose",
        "harvest_group_event_id",
        "irrigation",
        "count",
        "amount_gross",
        "requested_unit",
        "available_staple",
        "necessary_staple",
        "value",
        "event_scope",
    }
    for change in scenario["changes"]:
        entity_id = change["target_entity_id"]
        candidates = [
            x for c, id_key in ENTITY_IDS.items() for x in alternative.get(c, []) if x[id_key] == entity_id
        ]
        if len(candidates) != 1:
            raise ContractError("SCENARIO_TARGET", "Identitas perubahan skenario harus unik.")
        tokens = change["field_path"].strip("/").split("/")
        if not tokens or tokens[0] not in allowed:
            raise ContractError(
                "SCENARIO_FIELD", "Perubahan skenario hanya berlaku untuk fakta yang dapat dibandingkan."
            )
        cursor = candidates[0]
        for token in tokens[:-1]:
            cursor = cursor.get(token) if isinstance(cursor, dict) else None
        key = tokens[-1]
        if not isinstance(cursor, dict) or key not in cursor or cursor[key] != change["expected_old_value"]:
            raise ContractError("STALE_SCENARIO", "Nilai awal berbeda dari snapshot.")
        cursor[key] = change["new_value"]
        if timestamp(change["effective_at"]) > timestamp(alternative["context"]["assessment_at"]):
            raise ContractError("SCENARIO_TIME", "Waktu perubahan melewati waktu asesmen.")
    if scenario["comparison_kind"] == "PARAMETER_SENSITIVITY":
        alternative["context"].update(mode="SIMULATION", synthetic=True)
    validate_case(alternative)
    return alternative


def compare(baseline, alternative, comparison_kind="FACT_CHANGE"):
    results = []
    for before in baseline["assessments"]:
        after = next(
            (a for a in alternative["assessments"] if a["group_member_ids"] == before["group_member_ids"]),
            None,
        )
        if after is None:
            continue
        a, b = before["calculations"], after["calculations"]
        same_policy = (
            all(c["kind"] != "CONDITIONAL_ESTIMATE" for c in a + b)
            and before["category_policy_id"] == after["category_policy_id"]
            and baseline["profile_ids"] == alternative["profile_ids"]
        )
        left, right = (
            a[0]["raw_result"] if len(a) == 1 else None,
            b[0]["raw_result"] if len(b) == 1 else None,
        )
        comparable = bool(
            same_policy
            and left
            and right
            and (left["unit"], left["species"], left["qualifier"])
            == (right["unit"], right["species"], right["qualifier"])
        )
        delta = None
        if comparable:
            with localcontext() as context:
                context.prec = 256
                delta = {"value": dec(Decimal(right["value"]) - Decimal(left["value"])), "unit": left["unit"]}
        lctx = next(
            x for x in baseline["contexts"] if x["assessment_context_id"] == before["assessment_context_id"]
        )
        rctx = next(
            x for x in alternative["contexts"] if x["assessment_context_id"] == after["assessment_context_id"]
        )
        same_scope = all(
            lctx[k] == rctx[k] for k in ("subject_id", "period_start", "period_end", "jurisdiction_id")
        )
        comparable = comparable and same_scope
        # A requested fitrah unit is a fact even when no local cash
        # tariff is authorized. Never fabricate a cash amount for comparison.
        def requested_unit(result, assessment):
            if assessment["category_id"] == "fitrah":
                return next((row["requested_unit"] for row in result["audit"]["raw"]["fitrah_requests"]
                             if row["fitrah_request_id"] in assessment["group_member_ids"]), None)
        units_differ = requested_unit(baseline, before) != requested_unit(alternative, after) or bool(
            left
            and right
            and (left["unit"], left["species"], left["qualifier"])
            != (right["unit"], right["species"], right["qualifier"])
        )
        comparable = comparable and not units_differ
        reason_codes = []
        if not comparable:
            reason_codes = ["INCOMPARABLE_UNITS"] if units_differ else ["DIFFERENT_SCOPE_OR_MISSING_COMPATIBLE_AMOUNT"]
        summary_note = f"{before['category_id']} → {after['category_id']}"
        if before["decision_status"] != after["decision_status"]:
            summary_note += f" (status berubah: {before['decision_status']} → {after['decision_status']})"
        if comparable and delta is not None and Decimal(delta["value"]) != 0:
            summary_note += f" (selisih {delta['value']} {delta['unit']})"
        if comparison_kind == "PARAMETER_SENSITIVITY":
            summary_note += " (sensitivitas parameter akhir; histori dasar tetap tidak berubah)"
        results.append(
            {
                "comparison_id": f"comparison-{len(results) + 1}",
                "baseline_assessment_id": before["assessment_id"],
                "alternative_assessment_id": after["assessment_id"],
                "comparable": comparable,
                "comparison_kind": comparison_kind,
                "delta": delta if comparable else None,
                "change_summary": summary_note,
                "baseline_statement": before["statement"],
                "alternative_statement": after["statement"],
                "reason_codes": reason_codes,
                "reasoning_step_ids": [],
            }
        )
    return results
