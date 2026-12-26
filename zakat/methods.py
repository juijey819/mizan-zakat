"""Deterministic fact preparation and calculation inputs for category policies."""

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from hijridate import Gregorian, Hijri

from .backend_policies import BASIS_POLICY_IDS, GUARD_POLICIES
from .contracts import timestamp
from .kb import FITRAH_TARIFFS, REGION_BY_CODE
from .price_store import lookup_admin_fitrah_override, lookup_admin_price, normalize_region_code
from .registry import BRANCHES, CALENDAR, LIVESTOCK, METHODS, PARAMETERS, registry_value


def amount(quantity, unit):
    if quantity is None or quantity.get("unit", quantity.get("currency")) != unit:
        return None
    return Decimal(quantity["value"]) if quantity["value"] is not None else None


def component_lawfulness(item):
    data = item.row.get("source_facts", {})
    return {"LAWFUL": "met", "UNLAWFUL": "notMet"}.get(data.get("declared_lawfulness"))


def ownership(item):
    row = item.row
    right = row.get("owner") or row.get("asset_rights")
    if right:
        if right["subject_id"] != item.subject:
            return None
        if right["relationship"] in {"CUSTODY", "BORROWED"}:
            return "notMet"
        if (
            right["relationship"] != "OWN"
            or right["disputed"] != "FALSE"
            or right["share_fraction"] is None
            or Decimal(right["share_fraction"]) != 1
        ):
            return None
        if right["control_restricted"] != "FALSE":
            pledge = row.get("pledge")
            if not pledge or not (
                pledge["sharia_contract_declared"] == "TRUE"
                and pledge["ownership_retained"] == "TRUE"
                and pledge["evidence_ids"]
            ):
                return None
        return "met"
    if item.collection == "income_events":
        return "met"
    if (
        item.collection == "found_objects"
        and row.get("legal_right_status") == "DOCUMENTED"
        and row["legal_right_evidence_ids"]
    ):
        return "met"
    return None


@dataclass
class Scope:
    id: str
    category: str
    spec: dict
    case: dict
    items: list
    trace: object
    context: str
    subject: dict
    class_steps: list
    issues: list = field(default_factory=list)
    params: list = field(default_factory=list)
    facts: dict = field(default_factory=dict)
    steps: list = field(default_factory=list)
    basis: Decimal | None = None
    limit: Decimal | None = None
    rate: Decimal | None = None
    unit: str = "UNKNOWN"
    result_unit: str | None = None
    rate_id: str | None = None
    irrigation: str | None = None
    animal: list = field(default_factory=list)
    formula: str = "basis-times-rate"
    selected_band: dict | None = None
    operands: dict = field(default_factory=dict)
    conditional: bool = False
    method_pending: bool = False
    share_coverage: str = "NOT_APPLICABLE"
    accounted_prior: Decimal | None = None
    follow_ups: list = field(default_factory=list)
    admin_price: dict | None = None
    admin_prices_extra: list = field(default_factory=list)
    fitrah_region_iri: str | None = None
    fitrah_expected_tariff_id: str | None = None
    livestock_band_branch: str | None = None
    corporate_anti_double: bool = False

    @property
    def branch(self):
        return self.spec["branch"]

    @property
    def citations(self):
        if self.category == "fitrah" and self.alternative:
            return self.spec["evidence"] + self.alternative["evidence"]
        if self.category == "corporate":
            base = list(self.spec["evidence"])
            if ("S58", "Panduan Zakat Perusahaan BAZNAS") not in base:
                base.append(("S58", "Panduan Zakat Perusahaan BAZNAS"))
            return base
        return self.spec["evidence"]

    @property
    def alternative(self):
        return METHODS.get("alternatives", {}).get(self.case["context"]["requested_profile_id"])

    @property
    def pointers(self):
        return [x.pointer for x in self.items]

    @property
    def when(self):
        return timestamp(self.case["context"]["assessment_at"])

    @property
    def local_day(self):
        return self.when.astimezone(ZoneInfo(self.case["context"]["timezone"])).date()

    @property
    def t2_issue(self):
        return any("T2" in tasks and severity != "INFO" for _, tasks, severity, _ in self.issues)

    @property
    def t3_issue(self):
        return any("T3" in tasks and severity != "INFO" for _, tasks, severity, _ in self.issues)

    @property
    def required(self):
        return BRANCHES[self.branch]["requires_met"]

    def flag(self, code, message, tasks=("T2", "T3"), severity="REVIEW", policy=None):
        if any(old == code for _, _, _, old in self.issues):
            return
        if policy is None:
            basis_policy = BASIS_POLICY_IDS.get(self.spec["basis"])
            if basis_policy and basis_policy in GUARD_POLICIES.get(code, ()):
                policy = basis_policy
        issue = self.trace.issue(
            code,
            message,
            tasks,
            self.citations,
            self.pointers,
            severity,
            policy,
            assessment_id=self.id,
        )
        self.issues.append((issue, tasks, severity, code))

    def ask(self, qid, field_path, question, why_needed, material_effect="", options=None, blocking_tasks=("T2", "T3")):
        if any(q["question_id"] == qid for q in self.follow_ups):
            return
        self.follow_ups.append(
            {
                "question_id": qid,
                "scope_id": self.id,
                "category_id": self.category,
                "field_path": field_path,
                "question": question,
                "why_needed": why_needed,
                "material_effect": material_effect or why_needed,
                "options": list(options or []),
                "blocking_tasks": list(blocking_tasks),
            }
        )

    def parameter(self, code, unit="RATIO", day=None):
        key = self.trace.parameter(code, self.category, unit)
        if key not in self.params:
            self.params.append(key)
        value = registry_value(code, self.branch, day or self.local_day)
        if value is None:
            self.flag(
                "PARAMETER_UNAVAILABLE",
                f"Parameter {code} tidak berlaku atau membutuhkan sumber sesuai scope.",
            )
        return value

    def complete(self, *, inherent=False):
        ctx_period = self.case["context"]["period"]
        ids = {x.id for x in self.items}
        matches = [
            d
            for d in self.case.get("completeness_declarations", [])
            if d["subject_id"] == self.subject["subject_id"]
            and d["domain_hint"] == self.spec["domain"]
            and d["period"] == ctx_period
            and d["all_relevant_items_declared"] == "TRUE"
        ]
        return (inherent and len(self.items) == 1) or any(
            set(d.get("member_entity_ids", [])) == ids
            or (len(self.items) == 1 and len(matches) == 1 and not d.get("member_entity_ids"))
            for d in matches
        )


def subject_criterion(scope):
    row = scope.subject
    if row["subject_type"] == "PERSON":
        if row["age_role"] in {"UNKNOWN", "NOT_APPLICABLE"} and scope.category != "fitrah":
            return None
        if row["age_role"] in {"MINOR", "GUARDED"} and scope.category != "fitrah":
            scope.flag("GUARDIAN_REVIEW", "Profil maal untuk subjek dengan wali memerlukan telaah.")
        return {"TRUE": "met", "FALSE": "notMet"}.get(row["muslim_status"])
    fraction = row.get("business_muslim_ownership_fraction")
    if scope.category == "corporate" and fraction is not None:
        d = Decimal(fraction)
        if d == 0:
            return "notMet"
        if 0 < d <= 1:
            return "met"
        return None
    if fraction is not None and Decimal(fraction) == 1:
        return "met"
    if fraction is not None and Decimal(fraction) == 0:
        return "notMet"
    if fraction is not None:
        scope.flag(
            "JOINT_OWNERSHIP_REVIEW", "Dasar pembebanan pada kepemilikan usaha campuran perlu ditelaah."
        )
    return None


def all_status(values):
    if values and all(x == "met" for x in values):
        return "met"
    if values and all(x == "notMet" for x in values):
        return "notMet"
    return None


def sum_known(values):
    return sum(values, Decimal(0)) if values and all(v is not None for v in values) else None


def annual_anniversary(day):
    h = Gregorian.fromdate(day).to_hijri()
    first_next = Hijri(h.year + 1, h.month, 1)
    return (
        Hijri(first_next.year, first_next.month, min(h.day, first_next.month_length()))
        .to_gregorian()
        .datetuple()
    )


def history_status(scope, rows):
    zone = ZoneInfo(scope.case["context"]["timezone"])
    calendar = scope.case["context"]["period"].get("calendar_dataset_id")
    results, periods, gaps = [], [], []
    for row in rows:
        h = row.get("history") or {}
        if not h.get("start") or not h.get("end") or timestamp(h["end"]) < scope.when:
            gaps.append("riwayat yang mencakup tanggal penilaian")
            continue
        start = timestamp(h["start"])
        events = [(timestamp(e["at"]), e["event_kind"]) for e in h["ownership_events"]
                  if start <= timestamp(e["at"]) <= scope.when]
        last = max((at for at, kind in events if kind == "ACQUIRED"), default=None)
        if last is None:
            gaps.append("tanggal perolehan")
            continue
        if any(kind in {"DISPOSED", "PARTIAL_TRANSFER"} and at >= last for at, kind in events):
            gaps.append("riwayat hak setelah pengalihan")
            continue
        day = last.astimezone(zone).date()
        period = {"start": last.isoformat(), "calendar": calendar, "local_date": day.isoformat(),
                  "elapsed_days": (scope.local_day - day).days, "coverage": h["coverage_declared"]}
        periods.append(period)
        if calendar != CALENDAR:
            gaps.append("kalender Hijriah yang didukung")
            continue
        try:
            anniversary = date(*annual_anniversary(day))
        except (ValueError, OverflowError):
            gaps.append("tanggal dalam jangkauan kalender")
            continue
        period["anniversary"] = anniversary.isoformat()
        period["remaining_days"] = max(0, (anniversary - scope.local_day).days)
        if scope.local_day < anniversary:
            results.append("notMet")
        elif h["coverage_declared"] == "COMPLETE" and h["granularity"] == "EVERY_CHANGE":
            results.append("met")
        else:
            gaps.append("kelengkapan riwayat perubahan kepemilikan")
    if periods:
        scope.operands["haul"] = periods
    if len(set(results)) > 1:
        gaps.append("penentuan masa kepemilikan kelompok dengan tanggal perolehan berbeda")
    if gaps:
        scope.operands["history_gaps"] = list(dict.fromkeys(gaps))
        return None
    return all_status(results)


def price_observation(scope, code):
    commodity, unit = {
        "P34": ("GOLD_MAAL", "IDR_PER_G_GOLD"),
        "P35": ("PADDY", "IDR_PER_KG_PADDY"),
        "P44": ("SILVER_999", "IDR_PER_G_SILVER"),
        "P45": ("RICE_MEDIUM", "IDR_PER_KG_FOOD"),
    }.get(code, ("PADDY", "IDR_PER_KG_PADDY"))
    ctx = scope.case["context"]
    zone = ZoneInfo(ctx["timezone"])
    matches = [
        o
        for o in scope.case.get("market_observations", [])
        if o["commodity"] == commodity
        and o["unit"] == unit
        and o["jurisdiction_id"] == ctx["jurisdiction_id"]
        and timestamp(o["at"]).astimezone(zone).date() == scope.local_day
        and timestamp(o["at"]) <= scope.when
    ]
    if len({Decimal(o["value"]) for o in matches}) > 1:
        scope.operands["conflicting_prices"] = [{"id": o["observation_id"], "value": o["value"], "unit": o["unit"]} for o in matches]
        scope.flag(
            "CONFLICT", "Observasi harga yang sama lingkupnya memiliki nilai berbeda.", policy="BP-MARKET"
        )
        return None
    if not matches and ctx.get("use_admin_price") is not False:
        reg_hint = ctx.get("region_code") or ctx.get("institution_scope_id")
        ap = lookup_admin_price(commodity, unit, reg_hint, scope.local_day)
        if ap is not None:
            scope.admin_price = ap
            if ap["is_valid_window"] and Decimal(ap["value_idr"]) > 0:
                scope.params.append(
                    scope.trace.parameter(code, scope.category, supplied=ap["value_idr"], external=ap["id"])
                )
                scope.operands["price_source"] = "ADMIN_OFFICIAL"
                scope.operands["admin_price_source_name"] = ap["source_name"]
                if ap.get("source_url"):
                    scope.operands["admin_price_source_url"] = ap["source_url"]
                scope.operands["admin_price_region"] = ap["region_label"]
                scope.operands["admin_price_valid_until"] = str(ap["valid_until_int"])
                src_id = (
                    "SRC_ANTAM_LOGAM_MULIA"
                    if commodity in {"GOLD_MAAL", "SILVER_999"}
                    else "SRC_BAPANAS_PANEL_HARGA"
                )
                scope.steps.append(
                    scope.trace.step(
                        "VALIDATION",
                        f"Harga resmi Admin aktif ({ap['region_label']}): {ap['source_name']} berlaku untuk tanggal penilaian {ap['assessment_date_int']}.",
                        facts=["/context/assessment_at"],
                        parameters=scope.params[-1:],
                        citations=[(src_id, ap["source_name"])],
                        rule_ids=["BP-MARKET"],
                    )
                )
                return Decimal(ap["value_idr"])
            scope.operands["admin_price_expired"] = True
            scope.flag(
                "ADMIN_PRICE_EXPIRED",
                (
                    f"Harga acuan resmi Admin ({ap['source_name']}) sudah kedaluwarsa per tanggal penilaian "
                    f"{ap['assessment_date_int']} (masa berlaku sampai < {ap['valid_until_int']}). "
                    "Perbarui harga Admin atau masukkan harga pasar manual di formulir."
                ),
                policy="BP-MARKET",
                severity="MISSING",
            )
            return None
    if not matches or Decimal(matches[0]["value"]) <= 0:
        scope.flag(
            "MARKET_OBSERVATION_REQUIRED",
            "Harga acuan pada tanggal dan wilayah asesmen diperlukan.",
            severity="MISSING",
        )
        return None
    obs = matches[0]
    scope.params.append(
        scope.trace.parameter(code, scope.category, supplied=obs["value"], external=obs["observation_id"])
    )
    idx = scope.case.get("market_observations", []).index(obs)
    evidence_index = next(i for i, e in enumerate(scope.case["evidence"]) if e["evidence_id"] == obs["evidence_id"])
    source = scope.case["evidence"][evidence_index]["kind"]
    declared = source == "SELF_REPORT" and ctx["mode"] == "ACADEMIC"
    scope.operands["price_source"] = source
    scope.steps.append(
        scope.trace.step(
            "VALIDATION",
            ("Harga sesuai komoditas, satuan, tanggal dan wilayah. "
             + ("Harga dari isian pengguna, tanpa verifikasi eksternal." if declared else "Nilai berasal dari observasi kasus.")),
            facts=[f"/market_observations/{idx}", f"/evidence/{evidence_index}", "/context/assessment_at"],
            parameters=scope.params[-1:],
            citations=scope.citations,
            rule_ids=["BP-MARKET"],
        )
    )
    if not ctx["synthetic"] and not declared:
        if source not in {"DOCUMENT_REFERENCE", "OFFICIAL_REGISTRY"}:
            scope.flag(
                "MARKET_EVIDENCE_REQUIRED", "Lampirkan rujukan dokumen untuk harga acuan.", severity="MISSING"
            )
            return None
    return Decimal(obs["value"])


def fitrah(scope):
    row = scope.items[0].row
    req_unit = row["requested_unit"]
    scope.unit, scope.result_unit, scope.formula = "HEAD", req_unit, "fitrah-persons-times-amount"
    alternative = scope.alternative
    if alternative and req_unit != alternative["unit"]:
        scope.flag(
            "ALTERNATIVE_OUTPUT_UNSUPPORTED",
            "Perbandingan MUI yang tersedia di sini terbatas pada satuan massa.",
        )
        return

    def portion_for(unit):
        if alternative:
            code = alternative["parameter"]
            if code not in scope.params:
                scope.params.append(code)
            scope.trace.parameter(code, scope.category, "KG_FOOD")
            return Decimal(PARAMETERS[code]["value_decimal"])
        return scope.parameter("P28" if unit == "KG_FOOD" else "P29", unit)

    cutoff = row.get("local_cutoff_at")
    evidence_ids = {
        x["evidence_id"]
        for x in scope.case.get("evidence", [])
        if x["kind"] in {"DOCUMENT_REFERENCE", "OFFICIAL_REGISTRY"}
        or (x["kind"] == "TEST_FIXTURE" and scope.case["context"]["synthetic"])
    }
    when = timestamp(cutoff) if cutoff and row.get("local_cutoff_evidence_id") in evidence_ids else None
    zone = ZoneInfo(scope.case["context"]["timezone"])
    start, end = (timestamp(scope.case["context"]["period"][k]) for k in ("start", "end"))
    if when is None:
        scope.flag("LOCAL_CUTOFF_REQUIRED", "Tanggal dan bukti acuan akhir Ramadan setempat diperlukan.", severity="MISSING")
    elif when.utcoffset() != when.astimezone(zone).utcoffset() or not start <= when < end or scope.when < when:
        scope.flag("CUTOFF_SCOPE", "Acuan akhir Ramadan harus berada pada zona dan periode asesmen yang sudah tercapai.")
        when = None
    checks = []
    seen, eligible, exclusions = {}, [], []
    for person in row["persons"]:
        pid = person["person_id"]
        if pid in seen:
            if seen[pid] != person:
                scope.flag("CONFLICT", "Data satu jiwa berbeda dalam permintaan fitrah.")
            continue
        seen[pid] = person
        muslim = person["muslim_status"]
        birth_at, death_at = person["birth_at"], person["death_at"]
        born = timestamp(birth_at) <= when if birth_at and when else person["birth_event"] != "AFTER_RAMADAN"
        if birth_at is None and person["birth_event"] == "UNKNOWN":
            born = None
        alive = (
            timestamp(death_at) > when
            if death_at and when
            else {"NONE": True, "AFTER_CUTOFF": True, "BEFORE_CUTOFF": False}.get(person["death_event"])
        )
        responsibility = pid == row["payer_subject_id"] and person["relationship_to_supporter"] == "SELF"
        if not responsibility:
            responsibility = (
                person["supporter_subject_id"] == row["payer_subject_id"]
                and person["financial_independence"] == "FALSE"
                and bool(person.get("support_observations"))
            )
        timing = None if when is None else ("notMet" if born is False or alive is False else "met" if born and alive else None)
        checks.append(dict(person_id=pid, subjectCriterion={"TRUE": "met", "FALSE": "notMet"}.get(muslim),
                           fitrahTimeCriterion=timing, responsibilityCriterion="met" if responsibility else
                           "notMet" if person["financial_independence"] == "TRUE" else None))
        if not when:
            continue
        if muslim == "FALSE":
            exclusions.append("subjectCriterion")
            continue
        if born is False or alive is False:
            exclusions.append("fitrahTimeCriterion")
            continue
        if person["financial_independence"] == "TRUE" and not responsibility:
            exclusions.append("responsibilityCriterion")
            continue
        if muslim != "TRUE" or born is None or alive is None or not responsibility:
            gaps = [desc for test, desc in ((muslim != "TRUE", "status subjek"), (born is None, "waktu kelahiran"),
                                           (alive is None, "keberadaan saat batas waktu"), (not responsibility, "bukti nafkah")) if test]
            scope.flag(
                "FITRAH_PERSON_FACTS_REQUIRED", "Data jiwa yang belum diketahui meliputi " + ", ".join(gaps) + ".",
                severity="MISSING",
            )
            continue
        eligible.append(pid)
    scope.operands["person_checks"] = checks
    for criterion in ("subjectCriterion", "fitrahTimeCriterion", "responsibilityCriterion"):
        scope.facts[criterion] = all_status([c[criterion] for c in checks])
    scope.basis = None if scope.t2_issue else Decimal(len(eligible))
    scope.operands["eligible_person_ids"] = eligible
    scope.operands["local_cutoff"] = cutoff
    if not eligible and not scope.t2_issue:
        if len(set(exclusions)) == 1:
            scope.facts[exclusions[0]] = "notMet"
        else:
            scope.flag(
                "FITRAH_SCOPE_REVIEW",
                "Setiap jiwa memerlukan asesmen terpisah ketika alasan pengecualian berbeda.",
            )
    if eligible and not scope.t2_issue:
        scope.facts.update(subjectCriterion="met", responsibilityCriterion="met", fitrahTimeCriterion="met")
    have, need = row.get("available_staple"), row.get("necessary_staple")
    surplus_unit = have.get("unit") if have else None
    pair = (
        (amount(have, surplus_unit), amount(need, surplus_unit))
        if surplus_unit in {"KG_FOOD", "L_FOOD"}
        else (None, None)
    )
    cash_surplus = tuple(amount(row[k], "IDR") for k in ("available_resources", "essential_needs"))
    if None not in pair:
        surplus = pair[0] - pair[1]
        if alternative and surplus_unit != "KG_FOOD":
            scope.flag(
                "ALTERNATIVE_PROOF_MASS_REQUIRED", "Perbandingan MUI memerlukan bukti surplus dalam kilogram."
            )
            return
        portion = portion_for(surplus_unit)
        if portion is None:
            return
        scope.operands["staple_surplus"] = str(surplus)
        if surplus <= 0:
            scope.facts["fitrahSurplusCriterion"] = "notMet"
        elif not eligible or scope.basis is None:
            return
        elif surplus >= scope.basis * portion:
            scope.facts["fitrahSurplusCriterion"] = "met"
        else:
            scope.flag(
                "FITRAH_PARTIAL_SURPLUS",
                "Surplus cukup untuk sebagian jiwa. Prioritas tanggungan memerlukan telaah.",
            )
    elif None not in cash_surplus and cash_surplus[0] <= cash_surplus[1]:
        scope.facts["fitrahSurplusCriterion"] = "notMet"
    elif not eligible and not row.get("surplus_declared"):
        return
    elif row.get("surplus_declared") in {"TRUE", "FALSE"} and not alternative:
        scope.facts["fitrahSurplusCriterion"] = "met" if row["surplus_declared"] == "TRUE" else "notMet"
        scope.operands["surplus_basis"] = "EXPLICIT_PAYER_DECLARATION"
    else:
        scope.flag(
            "FITRAH_SURPLUS_PROOF",
            "Bukti surplus makanan pokok atau tarif yang sesuai diperlukan.",
            severity="MISSING",
        )
    if not eligible or scope.basis is None:
        return
    if req_unit == "IDR":
        scope.trace.parameter("P30", scope.category, "IDR")
        p30_period = PARAMETERS.get("P30", {}).get("source_reporting_period", {})
        if p30_period.get("gregorian_year") and scope.local_day.year != p30_period["gregorian_year"]:
            scope.flag(
                "PARAMETER_OUT_OF_PERIOD",
                f"Tarif fitrah P30 hanya berlabel tahun {p30_period['gregorian_year']}, tidak berlaku untuk tahun penilaian {scope.local_day.year}.",
                ("T2", "T3"),
            )
            return
        local_tariff_id = row.get("local_tariff_record_id") or ""
        jur = scope.case["context"].get("institution_scope_id") or scope.case["context"]["jurisdiction_id"]
        reg_code = normalize_region_code(
            row.get("local_tariff_region_code")
            or scope.case["context"].get("region_code")
            or scope.case["context"].get("institution_scope_id")
        )
        if local_tariff_id and jur and jur.startswith("ID-") and jur not in local_tariff_id and "P30" not in local_tariff_id:
            scope.flag(
                "PARAMETER_OUT_OF_SCOPE",
                f"Tarif lokal ({local_tariff_id}) tidak cocok dengan wilayah kasus ({jur}). Tidak dilakukan fallback diam-diam.",
                ("T2", "T3"),
            )
            return
        if reg_code and reg_code in REGION_BY_CODE and not local_tariff_id:
            override = lookup_admin_fitrah_override(reg_code)
            if override:
                scope.rate = Decimal(override["cash_per_person_idr"])
                scope.operands["fitrah_tariff"] = override
                scope.formula = "fitrah-persons-times-amount"
                scope.params.append(
                    scope.trace.parameter(
                        "P30", scope.category, unit="IDR", supplied=override["cash_per_person_idr"], external=override["tariff_id"]
                    )
                )
                scope.steps.append(
                    scope.trace.step(
                        "POLICY_SELECTION",
                        f"Tarif Fitrah Admin aktif untuk {REGION_BY_CODE[reg_code]['label']}: {override['label']} (Rp{override['cash_per_person_idr']}/jiwa; {override['source_name']}).",
                        facts=scope.pointers,
                        parameters=scope.params[-1:],
                        citations=[("S02", "Pasal 30"), ("SRC_BAZNAS_SK14_2026", override["source_name"])],
                        rule_ids=["BP-FITRAH"],
                    )
                )
                return
            reg_info = REGION_BY_CODE[reg_code]
            direct = next(
                (t for t in FITRAH_TARIFFS if t["enabled"] and t["region_code"] == reg_code),
                None,
            )
            tariff = direct or (
                next((t for t in FITRAH_TARIFFS if t["tariff_id"] == "FitrahTariff_Nasional_1447H"), None)
                if reg_info["uses_national_fallback"]
                else None
            )
            if tariff:
                scope.fitrah_region_iri = reg_info["iri"]
                scope.fitrah_expected_tariff_id = tariff["tariff_id"]
                scope.rate = Decimal(tariff["cash_per_person_idr"])
                scope.operands["fitrah_tariff"] = dict(
                    tariff,
                    requested_region_code=reg_code,
                    requested_region_label=reg_info["label"],
                    used_national_fallback=direct is None,
                )
                scope.formula = "fitrah-persons-times-amount"
                scope.params.append(
                    scope.trace.parameter(
                        "P30",
                        scope.category,
                        unit="IDR",
                        supplied=tariff["cash_per_person_idr"],
                        external=tariff["tariff_id"],
                    )
                )
                return
        scope.flag(
            "FITRAH_TARIFF_UNVERIFIED",
            "Tarif uang P30 perlu instrumen yang terverifikasi untuk wilayah, lembaga, dan periode.",
            ("T3",),
        )
        scope.ask(
            f"fq-{scope.id}-fitrah-cash",
            "/fitrah_requests/*/requested_unit",
            "Apakah Anda merujuk SK BAZNAS daerah setempat untuk nominal uang fitrah tahun ini, atau ingin menunaikan langsung dengan takaran beras 2,5 kg / 3,5 liter per jiwa?",
            "Nominal uang zakat fitrah ditetapkan tiap tahun oleh BAZNAS daerah sesuai harga makanan pokok setempat, sedangkan takaran beras 2,5 kg atau 3,5 liter tidak bergantung SK tarif tahunan.",
            "Pilih provinsi SK Fitrah pada formulir (mis. Jawa Barat Rp40.000, Jawa Timur Pacitan Rp44.800, atau Nasional Rp50.000) atau pilih satuan Beras 2,5 kg per jiwa.",
            options=["Gunakan takaran beras 2,5 kg per jiwa", "Pilih provinsi / SK BAZNAS daerah pada formulir"],
        )
    else:
        scope.rate = portion_for(req_unit)
        if alternative:
            scope.conditional = True
            scope.formula = "fitrah-mui65-conditional-mass"
            scope.flag(
                "ALTERNATIVE_CONDITIONAL",
                "Estimasi bersyarat menurut Fatwa MUI 65/2022, dengan proporsi 2,7 kg per jiwa.",
                (),
                "INFO",
            )


def paddy(scope):
    rows = [i.row for i in scope.items]
    scope.unit = "KG_PADDY"
    ctx = scope.case["context"]
    verified_ev = {
        e["evidence_id"]
        for e in scope.case.get("evidence", [])
        if e["kind"] in {"DOCUMENT_REFERENCE", "OFFICIAL_REGISTRY"}
        or (ctx["synthetic"] and e["kind"] == "TEST_FIXTURE")
    }
    convs = {c["conversion_record_id"]: c for c in scope.case.get("conversion_records", [])}
    converted_qtys = []
    for row in rows:
        if row["commodity"] == "PADDY" and row["moisture_basis"] == "KNOWN_COMPATIBLE":
            converted_qtys.append(amount(row["quantity"], "KG_PADDY"))
            continue
        rec_id = row.get("conversion_record_id")
        rec = convs.get(rec_id) if rec_id else None
        if (
            rec
            and rec["source_commodity"] == row["commodity"]
            and rec["target_unit"] == "KG_PADDY"
            and rec["source_unit"] == row["quantity"].get("unit")
            and Decimal(rec["factor"]) > 0
            and timestamp(rec["valid_from"]) <= timestamp(row["at"]) <= timestamp(rec["valid_to"])
            and all(eid in verified_ev for eid in rec["evidence_ids"])
        ):
            src_qty = amount(row["quantity"], rec["source_unit"])
            if src_qty is None:
                scope.flag("PADDY_CONVERSION_REVIEW", "Konversi komoditas atau mutu gabah belum didukung.")
                return
            converted_qtys.append(src_qty * Decimal(rec["factor"]))
            scope.params.append(
                scope.trace.parameter(
                    "P41",
                    "agriculture",
                    unit="KG_PADDY",
                    supplied=rec["factor"],
                    external=rec_id,
                )
            )
            scope.operands.setdefault("p41_conversions", []).append(
                {
                    "conversion_record_id": rec_id,
                    "source_commodity": row["commodity"],
                    "source_unit": rec["source_unit"],
                    "factor": rec["factor"],
                }
            )
        else:
            scope.flag("PADDY_CONVERSION_REVIEW", "Konversi komoditas atau mutu gabah belum didukung.")
            scope.ask(
                f"fq-{scope.id}-p41",
                "/harvests/*/conversion_record_id",
                "Komoditas ini bukan gabah standar atau kadar air belum kompatibel. Apakah terdapat dokumen konversi resmi setara kg gabah (P41)?",
                "Nisab pertanian PMA 52/2014 mengacu pada 653 kg gabah; komoditas lain memerlukan catatan kesetaraan eksplisit sebelum dihitung.",
            )
            return
    if not scope.complete():
        scope.flag("GROUP_INCOMPLETE", "Nyatakan anggota lengkap untuk kejadian panen.", severity="MISSING")
        return
    if any(timestamp(row["at"]) > scope.when for row in rows):
        scope.flag("HARVEST_NOT_OCCURRED", "Waktu panen melewati waktu asesmen.")
        return
    if len({row["at"] for row in rows}) > 1 or len({row.get("season_id") for row in rows}) > 1:
        scope.flag("CONFLICT", "Tanggal atau musim berbeda untuk satu ID kejadian panen.")
        return
    if any(row["quantity_scope"] == "UNKNOWN" for row in rows):
        scope.flag(
            "QUANTITY_SCOPE_REQUIRED",
            "Tentukan kuantitas total atau porsi yang dimiliki.",
            severity="MISSING",
        )
        return
    scope.basis = sum_known(converted_qtys)
    scope.limit = scope.parameter("P09", scope.unit)
    irrigations = {row["irrigation"] for row in rows}
    if irrigations == {"NATURAL_ONLY"}:
        scope.irrigation = "rainFed"
    elif irrigations == {"PAID_ONLY"}:
        scope.irrigation = "costIrrigation"
    else:
        scope.flag(
            "IRRIGATION_REVIEW",
            "Irigasi campuran, gratis buatan, atau belum jelas memerlukan telaah.",
            ("T3",),
        )
    if any(row["costs"]["declaration"] != "NONE" or row["costs"]["items"] for row in rows):
        scope.flag("HARVEST_COST_REVIEW", "Rincian biaya yang belum lengkap membutuhkan telaah.", ("T3",))


def pure_metal(scope):
    scope.unit = "G_GOLD" if scope.category == "gold" else "G_SILVER"
    rows = [i.row for i in scope.items]
    if not scope.complete():
        scope.flag(
            "GROUP_INCOMPLETE", "Laporan aset logam yang kompatibel perlu lengkap.", severity="MISSING"
        )
        scope.ask(
            f"fq-{scope.id}-group",
            "/completeness_declarations",
            "Apakah seluruh simpanan emas/perak pribadi milik Anda sudah dicatat pada kelompok ini?",
            "Untuk menyimpulkan berada di bawah atau di atas nisab, kelompok logam sejenis harus lengkap.",
        )
        return
    if any(
        row["purpose"] not in {"SAVING", "LONG_TERM_INVESTMENT"}
        or not row.get("metal")
        or row["metal"]["use_pattern"] != "STORED"
        or row["metal"]["purity_fraction"] is None
        or Decimal(row["metal"]["purity_fraction"]) <= 0
        or Decimal(row["metal"]["purity_fraction"]) > 1
        for row in rows
    ):
        has_daily = any(
            row.get("purpose") == "DAILY_USE" or (row.get("metal") or {}).get("use_pattern") == "REGULAR_USE"
            for row in rows
        )
        has_missing_purity = any(
            not row.get("metal")
            or row["metal"].get("purity_fraction") is None
            or Decimal(row["metal"]["purity_fraction"]) <= 0
            or Decimal(row["metal"]["purity_fraction"]) > 1
            for row in rows
        )
        scope.flag(
            "METAL_REVIEW",
            "Perhiasan emas yang dipakai sehari-hari memerlukan pemeriksaan batas kewajaran ('urf) dan niat simpanan sebelum ditetapkan wajib.",
        ) if has_daily else scope.flag(
            "METAL_REVIEW",
            "Tujuan, pemakaian, paduan atau kemurnian logam perlu telaah.",
        )
        if has_daily:
            scope.ask(
                f"fq-{scope.id}-jewelry-urf",
                "/assets/*/purpose",
                "Apakah perhiasan tersebut murni dipakai wajar sehari-hari sesuai kebiasaan setempat ('urf), atau sebagian sengaja disimpan sebagai tabungan/cadangan nilai?",
                "Menurut jumhur ulama dan praktik PMA 52/2014, perhiasan yang dipakai wajar tidak wajib dizakati, sedangkan perhiasan simpanan atau melebihi batas kewajaran mengikuti aturan emas simpanan (nisab 85 g & haul 1 tahun).",
                "Jika diniatkan sebagai simpanan atau investasi, ubah kolom Tujuan perhiasan terkait menjadi Simpanan.",
                options=["Dipakai wajar sehari-hari (bukan simpanan)", "Sebagian/seluruhnya disimpan sebagai cadangan nilai"],
            )
        elif has_missing_purity:
            scope.ask(
                f"fq-{scope.id}-purity",
                "/assets/*/metal/purity_fraction",
                "Berapa kadar kemurnian (karat) logam mulia yang dimiliki?",
                "Kadar kemurnian diperlukan untuk menghitung berat emas/perak murni sebelum dibandingkan dengan nisab.",
                "Isi kolom Kemurnian pada formulir (contoh: 1 untuk 24K, 0,916 untuk 22K, atau 0,75 untuk 18K).",
                options=["24K / murni (1)", "22K (0,916)", "18K (0,75)", "Belum diketahui"],
            )
        return
    pure_weights = []
    adjusted = False
    for row in rows:
        qty = amount(row["quantity"], scope.unit)
        purity = Decimal(row["metal"]["purity_fraction"])
        if qty is None:
            pure_weights.append(None)
        else:
            pure_weights.append(qty * purity)
            if purity < 1:
                adjusted = True
    scope.basis = sum_known(pure_weights)
    if adjusted:
        scope.operands["purity_adjusted_pure_gram"] = str(scope.basis)
    threshold_code = scope.spec.get("threshold")
    known_limit = registry_value(threshold_code, scope.branch, scope.local_day) if threshold_code else None
    haul = history_status(scope, rows)
    # AT64: Complete metal group strictly below nisab settles NOT_ESTABLISHED even if haul history is unknown
    if scope.basis is not None and known_limit is not None and scope.basis < known_limit and haul is None:
        scope.facts["haulCriterion"] = None
        scope.operands["negative_short_circuit"] = "NISAB_NOT_MET_COMPLETE_GROUP"
    else:
        scope.facts["haulCriterion"] = haul
        if haul is None:
            scope.ask(
                f"fq-{scope.id}-haul",
                "/assets/*/history",
                "Kapan aset logam ini mulai dimiliki dan apakah jumlahnya bertahan sepanjang 1 tahun Hijriah?",
                "Jika berat logam mencapai nisab (85 g emas / 595 g perak), haul 1 tahun Hijriah menentukan kewajiban zakat.",
            )


def other_metal(scope):
    scope.unit = "IDR"
    rows = [i.row for i in scope.items]
    if not scope.complete():
        scope.flag("GROUP_INCOMPLETE", "Laporan aset logam mulia lainnya perlu lengkap.", severity="MISSING")
        return
    if any(
        row["purpose"] not in {"SAVING", "LONG_TERM_INVESTMENT"}
        or not row.get("metal")
        or row["metal"]["use_pattern"] != "STORED"
        or not row.get("valuation")
        or timestamp(row["valuation"]["at"]) != scope.when
        for row in rows
    ):
        scope.flag("METAL_GROUP_VALUATION_REVIEW", "Logam mulia lain memerlukan nilai pasar rupiah pada tanggal penilaian dan status simpanan yang jelas.")
        return
    scope.basis = sum_known([amount(row["valuation"]["amount"], "IDR") for row in rows])
    gold_price = price_observation(scope, "P34")
    threshold = scope.parameter("P04", "G_GOLD")
    if gold_price is not None and threshold is not None:
        scope.limit = threshold * gold_price
    scope.facts["haulCriterion"] = history_status(scope, rows)


def _evaluate_balance_observations(scope, rows, threshold_gold):
    # Evaluate chronological balance observations + market_observations when interval_minima is not already met.
    zone = ZoneInfo(scope.case["context"]["timezone"])
    gold_prices = {}
    for obs in scope.case.get("market_observations", []):
        if (obs["commodity"] == "GOLD_MAAL" and obs["unit"] == "IDR_PER_G_GOLD"
                and obs["jurisdiction_id"] == scope.case["context"]["jurisdiction_id"]
                and timestamp(obs["at"]) <= scope.when and Decimal(obs["value"]) > 0):
            day = timestamp(obs["at"]).astimezone(zone).date()
            gold_prices.setdefault(day, []).append(obs)
    if threshold_gold is None or len(rows) != 1:
        return None
    for row in rows:
        obs = sorted(row.get("history", {}).get("observations", []), key=lambda x: timestamp(x["at"]))
        if not obs:
            continue
        if row.get("history", {}).get("coverage_declared") != "COMPLETE":
            scope.flag(
                "HISTORY_COVERAGE_GAP",
                "Riwayat saldo belum dinyatakan lengkap untuk pembuktian kontinuitas haul.",
                severity="MISSING",
            )
            return None
        recovery_day = None
        last_below = False
        first_above_day = None
        for pt in obs:
            instant = timestamp(pt["at"])
            if not timestamp(row["history"]["start"]) <= instant <= scope.when:
                return None
            d = instant.astimezone(zone).date()
            bal = amount(pt.get("quantity"), "IDR")
            if bal is None:
                return None
            pr_ids = pt.get("price_record_ids") or []
            matching = [o for o in gold_prices.get(d, []) if not pr_ids or o["observation_id"] in pr_ids]
            if not matching:
                scope.operands["history_gaps"] = [f"harga emas yang sesuai dengan catatan saldo {d}"]
                return None
            values = {Decimal(x["value"]) for x in matching}
            if len(values) != 1:
                scope.operands["history_price_conflict"] = {"date": d.isoformat(), "prices": sorted(map(str, values))}
                scope.flag("CONFLICT", f"Harga emas untuk riwayat saldo pada {d} saling bertentangan.", policy="BP-MARKET")
                return None
            gp, = values
            lim = gp * threshold_gold
            if bal < lim:
                scope.operands.setdefault("below_threshold_observations", []).append(
                    {"at": pt["at"], "balance": str(bal), "threshold": str(lim), "gold_price": str(gp)}
                )
                last_below = True
                recovery_day = None
            else:
                if first_above_day is None:
                    first_above_day = d
                if last_below:
                    recovery_day = d
                    last_below = False
        if last_below:
            scope.operands["history_gaps"] = ["tanggal saldo kembali mencapai nisab"]
            return None
        anchor = recovery_day or first_above_day
        if recovery_day:
            scope.operands["haul_reset_at"] = recovery_day.isoformat()
        if anchor is not None:
            try:
                anniv = date(*annual_anniversary(anchor))
            except (ValueError, OverflowError):
                return None
            scope.operands["observation_haul"] = {"anchor": anchor.isoformat(), "anniversary": anniv.isoformat()}
            return "notMet" if scope.local_day < anniv else "met"
    return None


def money(scope):
    scope.unit = "IDR"
    rows = [i.row for i in scope.items]
    # Separate CUSTODY/BORROWED rows evaluated for ownership exclusion via SW_CUSTODY_OWNERSHIP_FAIL
    if any(row.get("owner", {}).get("relationship") in {"CUSTODY", "BORROWED"} for row in rows):
        raw_custody = sum_known([amount(row["quantity"], "IDR") for row in rows])
        scope.operands["custody_excluded_amount"] = str(raw_custody) if raw_custody is not None else None
        scope.operands["ownership_relationship_code"] = "CUSTODY"
        scope.basis = Decimal(0)
        return
    if not scope.complete():
        scope.flag(
            "GROUP_INCOMPLETE", "Nyatakan semua rekening atau aset uang dalam kelompok.", severity="MISSING"
        )
        scope.ask(
            f"fq-{scope.id}-group",
            "/completeness_declarations",
            "Apakah masih ada rekening bank, deposito, kas, atau dompet digital pribadi lain yang belum dicatat?",
            "Kelompok uang tunai & tabungan harus lengkap agar uji nisab tidak salah.",
        )
        return
    if any(timestamp(row["snapshot_at"]) != scope.when for row in rows):
        scope.flag("BALANCE_DATE_MISMATCH", "Tanggal saldo harus sama dengan saat asesmen.")
        return
    net_balances = []
    custody_deducted = Decimal(0)
    for row in rows:
        qty = amount(row["quantity"], "IDR")
        custody = row.get("custody_amount")
        if qty is not None and custody and custody.get("value") is not None:
            c_amt = amount(custody, "IDR")
            if c_amt is None or c_amt > qty:
                scope.flag("CONFLICT", "Nominal dana titipan melebihi saldo rekening yang dilaporkan.")
                return
            qty = qty - c_amt
            custody_deducted += c_amt
        net_balances.append(qty)
    scope.basis = sum_known(net_balances)
    if scope.basis is not None:
        scope.operands["reported_balance"] = str(scope.basis + custody_deducted)
    if custody_deducted > 0:
        scope.operands["custody_excluded_from_reported_balance"] = str(custody_deducted)
    # A complete change-point declaration and historical threshold evidence are separate facts.
    # A lower minimum than a maximum does not prove a temporal breach.
    scopes = {
        d["scope_id"]
        for d in scope.case.get("completeness_declarations", [])
        if d["subject_id"] == scope.subject["subject_id"]
        and d["domain_hint"] == "MON"
        and set(d.get("member_entity_ids", [])) == {item.id for item in scope.items}
    }
    if any(i.row.get("history") for i in scope.items):
        scope.operands["continuity_scope_ids"] = sorted(scopes)
    ownership_term = history_status(scope, rows)
    scope.facts["haulCriterion"] = "notMet" if ownership_term == "notMet" else None
    if ownership_term == "met":
        continuity(scope, rows, scopes)
        # A single-account declaration describes the personal balance, never the
        # group minimum. Do not invent transaction dates, amounts or spot prices.
        h = rows[0]["history"]
        pattern = h.get("balance_pattern")
        if len(rows) == 1 and pattern and not h.get("interval_minima") and not h["observations"]:
            scope.operands["declared_balance_pattern"] = pattern
            if pattern == "ALWAYS_ABOVE":
                scope.facts["haulCriterion"] = "met"
            elif h.get("recovered_on"):
                day = date.fromisoformat(h["recovered_on"])
                if not date.fromisoformat(h["start"][:10]) <= day <= scope.local_day:
                    scope.flag("CONFLICT", "Tanggal saldo pulih harus berada dalam masa kepemilikan sampai tanggal penilaian.")
                    return
                try:
                    anniversary = date(*annual_anniversary(day))
                except (ValueError, OverflowError):
                    anniversary = None
                if anniversary:
                    scope.operands["haul_reset_at"] = day.isoformat()
                    scope.operands["observation_haul"] = {"anchor": day.isoformat(), "anniversary": anniversary.isoformat()}
                    scope.facts["haulCriterion"] = "met" if scope.local_day >= anniversary else "notMet"
            else:
                scope.ask(f"fq-{scope.id}-recovery", "/assets/*/history/recovered_on",
                          "Kapan saldo pribadi kembali mencapai nisab setelah terakhir turun?",
                          "Tanpa tanggal pemulihan, awal haul baru belum diketahui.")
                return
    if (
        scope.facts.get("haulCriterion") is None
        and ownership_term != "notMet"
        and scope.case["context"]["period"].get("calendar_dataset_id") == CALENDAR
        and all(
            r.get("history", {}).get("observations")
            and r["history"].get("ownership_events")
            and r["history"].get("coverage_declared") == "COMPLETE"
            and r["history"].get("granularity") in {"EVERY_CHANGE", "DAILY", "MONTHLY"}
            for r in rows
        )
    ):
        threshold_gold = registry_value("P05", scope.branch, scope.local_day)
        obs_status = _evaluate_balance_observations(scope, rows, threshold_gold)
        if obs_status is not None:
            scope.facts["haulCriterion"] = obs_status
    if scope.facts.get("haulCriterion") is None and not scope.t2_issue:
        scope.ask(
            f"fq-{scope.id}-haul",
            "/assets/*/history",
            ("Berapa saldo pribadi minimum gabungan seluruh rekening, sejak kapan, dan berapa harga emas tertinggi selama periode itu? Isi rincian pada satu rekening dengan rujukannya."
             if len(rows) > 1 else
             "Apa harga emas pada tanggal pengamatan saldo yang belum memiliki acuan?" if any("harga emas" in x for x in scope.operands.get("history_gaps", [])) else
             "Kapan saldo kembali mencapai nisab?" if scope.operands.get("below_threshold_observations") else
             "Apakah saldo pribadi selalu mencapai nisab sepanjang periode ini?" if ownership_term == "met" else
             "Kapan dana mulai dimiliki?" if not scope.operands.get("haul") else
             "Apakah riwayat perubahan kepemilikan mencakup seluruh periode?"),
            "Riwayat saldo diperlukan untuk menguji kontinuitas menurut kebijakan tabungan.",
        )


def continuity(scope, rows, scope_ids):
    members = {x.id for x in scope.items}
    all_scope_intervals = sorted(
        (
            m
            for row in rows
            for m in row["history"].get("interval_minima", [])
            if m["scope_id"] in scope_ids and set(m["member_asset_ids"]) == members
        ),
        key=lambda x: timestamp(x["from"]),
    )
    if len(all_scope_intervals) > 1:
        for i in range(len(all_scope_intervals) - 1):
            if timestamp(all_scope_intervals[i]["to"]) != timestamp(all_scope_intervals[i + 1]["from"]):
                scope.flag(
                    "HISTORY_COVERAGE_GAP",
                    "Terdapat celah rentang tanggal pada riwayat interval saldo sehingga kontinuitas haul belum terbuktikan.",
                    severity="MISSING",
                )
                return
    minima = [
        m
        for m in all_scope_intervals
        if m["balance_coverage"] == "COMPLETE_INTERVAL"
        and timestamp(m["to"]) == scope.when
        and m["evidence_ids"]
    ]
    registry = scope.case.get("market_interval_observations", [])
    verified = {
        e["evidence_id"]
        for e in scope.case.get("evidence", [])
        if e["kind"] in {"DOCUMENT_REFERENCE", "OFFICIAL_REGISTRY"}
        or e["kind"] == "TEST_FIXTURE"
        and scope.case["context"]["synthetic"]
    }
    threshold_gold = registry_value("P05", scope.branch, scope.local_day)
    latest_acquired = max(timestamp(x["start"]) for x in scope.operands["haul"])
    for m in minima:
        if timestamp(m["from"]) < latest_acquired:
            continue
        try:
            anniversary = date(*annual_anniversary(timestamp(m["from"]).date()))
        except (ValueError, OverflowError):
            continue
        if scope.local_day < anniversary or not all(e in verified for e in m["evidence_ids"]):
            continue
        prices = [
            p
            for p in registry
            if p["observation_id"] == m["maximum_threshold_record_id"]
            and timestamp(p["from"]) == timestamp(m["from"])
            and timestamp(p["to"]) == scope.when
            and p["jurisdiction_id"] == scope.case["context"]["jurisdiction_id"]
            and p["evidence_id"] in verified
            and Decimal(p["maximum_gold_price"]) > 0
        ]
        if len(prices) != 1 or threshold_gold is None:
            continue
        price = prices[0]
        reported = amount(m["minimum_balance"], "IDR")
        maximum_threshold = Decimal(price["maximum_gold_price"]) * threshold_gold
        if (
            reported is not None
            and scope.basis is not None
            and reported <= scope.basis
            and reported >= maximum_threshold
        ):
            scope.facts["haulCriterion"] = "met"
            scope.operands["balance_continuity"] = {
                "minimum_balance": str(reported),
                "maximum_threshold": str(maximum_threshold),
                "interval": [m["from"], m["to"]],
                "record": price["observation_id"],
            }
            scope.params.append(
                scope.trace.parameter(
                    "P39",
                    scope.category,
                    supplied=price["maximum_gold_price"],
                    external=price["observation_id"],
                )
            )
            break


def _business_statement(scope):
    row = scope.items[0].row
    statements = [s for s in scope.case.get("statements", []) if s["statement_id"] == row.get("statement_id")]
    if len(statements) != 1:
        scope.flag(
            "STATEMENT_REQUIRED",
            "Neraca usaha unik belum tersedia untuk basis niaga atau industri.",
            severity="MISSING",
        )
        return None
    s = statements[0]
    if s["subject_id"] != scope.subject["subject_id"] or timestamp(s["at"]) != scope.when:
        scope.flag("STATEMENT_SCOPE", "Pemilik dan tanggal neraca harus sama dengan asesmen.")
        return None
    scope.facts["haulCriterion"] = history_status(scope, [s])
    return s


def _apply_corporate_share(scope, raw_basis, s, *, rec=None):
    row = scope.items[0].row
    scope.unit = "IDR"
    if scope.category != "corporate":
        scope.basis = raw_basis
        return
    if row.get("corporate_legal_form"):
        scope.operands["corporate_legal_form"] = row["corporate_legal_form"]
    if row.get("entity_zakat_settled") == "TRUE":
        scope.corporate_anti_double = True
        scope.operands["entity_zakat_settled"] = True
    if row.get("corporate_tax_deductible") == "TRUE":
        scope.operands["corporate_tax_deductible"] = True
    cal_basis = s.get("calendar_basis") or "UNKNOWN"
    if cal_basis not in {"HIJRI", "GREGORIAN"}:
        cal_basis = "UNKNOWN"
    scope.operands["corporate_calendar_basis"] = cal_basis
    frac_raw = scope.subject.get("business_muslim_ownership_fraction")
    frac = Decimal(frac_raw) if frac_raw is not None else Decimal(1)
    scope.operands["muslim_ownership_fraction"] = str(frac)
    if frac < 1:
        scope.operands["raw_corporate_basis"] = str(raw_basis)
        scope.basis = raw_basis * frac
    else:
        scope.basis = raw_basis
    if scope.basis <= 0:
        scope.operands["corporate_loss"] = True
    elif cal_basis == "UNKNOWN":
        scope.flag(
            "STATEMENT_CALENDAR_BASIS_REQUIRED",
            "Tahun buku / dasar haul laporan perusahaan (Hijriah 2,5% atau Masehi 2,575%) belum dipilih.",
            severity="MISSING",
        )
        scope.ask(
            f"fq-{scope.id}-calendar-basis",
            "/statements/*/calendar_basis",
            "Apakah tutup buku perusahaan mengikuti tahun Hijriah (2,5%) atau tahun buku Masehi (2,575%)?",
            "Panduan BAZNAS Zakat Perusahaan menetapkan tarif 2,5% untuk tahun Hijriah dan 2,575% untuk tahun buku Masehi.",
            "Pilih opsi tahun Hijriah atau tahun buku Masehi pada kolom Tahun buku / dasar haul laporan.",
        )
    rate_pct = "2,575%" if cal_basis == "GREGORIAN" else ("2,5%" if cal_basis == "HIJRI" else "belum dipilih")
    reconciliation = dict(
        rec or {},
        net_before_share=str(raw_basis),
        muslim_fraction=str(frac),
        basis_after_share=str(scope.basis),
        calendar_basis=cal_basis,
        rate_percent=rate_pct,
    )
    scope.operands["corporate_reconciliation"] = reconciliation


def net_profit(scope):
    s = _business_statement(scope)
    if s is None:
        return
    profit = amount(s.get("net_profit_before_tax"), "IDR")
    if profit is None:
        scope.flag(
            "STATEMENT_AMOUNT_REQUIRED",
            "Laba bersih sebelum pajak perusahaan belum diisi dalam rupiah.",
            severity="MISSING",
        )
        scope.ask(
            f"fq-{scope.id}-net-profit",
            "/statements/*/net_profit_before_tax",
            "Berapa laba bersih tahunan perusahaan sebelum pembagian zakat?",
            "Metode jasa/al-mustaghallat menghitung nisab 85 g emas dan zakat dari laba bersih tahunan perusahaan.",
            "Isi nominal laba bersih (atau 0/negatif jika sedang rugi).",
        )
        return
    scope.operands["statement_id"] = s["statement_id"]
    if s.get("net_profit_definition"):
        scope.operands["profit_definition"] = s["net_profit_definition"]
    tax_items = [
        amount(x["amount"], "IDR")
        for x in s["current_liabilities"]["items"]
        if x["kind"] == "TAX_PAYABLE"
    ]
    tax_total = sum((t for t in tax_items if t is not None), Decimal(0))
    net_val = profit - tax_total
    _apply_corporate_share(
        scope,
        net_val,
        s,
        rec={
            "method_kind": "NET_PROFIT",
            "gross_profit": str(profit),
            "liabilities_tax_payable": str(tax_total),
            "total_liabilities": str(tax_total),
        },
    )


def _classify_statement_components(scope, components):
    """Split statement components into zakatable assets, non-halal purification, and exclusions."""
    if len({c["component_id"] for c in components}) != len(components):
        scope.flag("CONFLICT", "Komponen neraca memiliki ID ganda.")
        return None
    actives = []
    excluded_items = []
    non_halal_total = Decimal(0)
    non_zakatable_kinds = {
        "FIXED_OPERATIONAL",
        "RESTRICTED_GUARANTEE",
        "PREPAID_EXPENSE",
        "DAMAGED_INVENTORY",
        "INVESTMENT_PROPERTY",
    }
    for c in components:
        if timestamp(c["valuation_at"]) != scope.when:
            scope.flag("STATEMENT_SCOPE", "Valuasi komponen harus sesuai tanggal neraca.")
            scope.ask(
                f"fq-{scope.id}-val-date",
                "/statements/*/components/*/valuation_at",
                "Apakah tanggal valuasi seluruh komponen neraca sama dengan tanggal penilaian?",
                "Semua pos aktiva neraca wajib dinilai pada tanggal haul/tutup buku yang sama.",
            )
            return None
        val = amount(c["amount"], "IDR")
        kind = c["kind"]
        if kind in non_zakatable_kinds:
            if kind == "FIXED_OPERATIONAL":
                scope.operands.setdefault("excluded_operational_components", []).append(c["component_id"])
            excluded_items.append({"component_id": c["component_id"], "kind": kind, "amount": str(val or 0)})
            continue
        if kind == "NON_HALAL_INTEREST":
            if val is None:
                scope.flag("STATEMENT_AMOUNT_REQUIRED", "Nilai unsur non-halal yang disisihkan belum lengkap.", severity="MISSING")
                return None
            non_halal_total += val
            excluded_items.append({"component_id": c["component_id"], "kind": kind, "amount": str(val)})
            continue
        if kind == "RECEIVABLE" and c["collectability"] == "DISPUTED":
            if scope.category == "corporate":
                excluded_items.append({"component_id": c["component_id"], "kind": "DOUBTFUL_RECEIVABLE", "amount": str(val or 0)})
                continue
            scope.flag(
                "COMPONENT_REVIEW",
                "Piutang sengketa/diragukan tidak otomatis dinilai nol dan memerlukan telaah penagihan sebelum ditetapkan.",
            )
            scope.ask(
                f"fq-{scope.id}-disputed-rec",
                "/statements/*/components/*/collectability",
                "Apakah piutang sengketa tersebut masih diharapkan tertagih?",
                "Piutang yang disengketakan ditelaah terpisah sebelum masuk atau dikeluarkan dari basis zakat.",
            )
            return None
        if kind == "FIXED_FOR_SALE" or (kind == "RECEIVABLE" and c["collectability"] != "COLLECTABLE"):
            if scope.category == "corporate" and kind == "RECEIVABLE":
                excluded_items.append({"component_id": c["component_id"], "kind": "UNCERTAIN_RECEIVABLE", "amount": str(val or 0)})
                continue
            scope.flag(
                "COMPONENT_REVIEW",
                "Status aset tetap yang akan dijual atau piutang bermasalah perlu telaah.",
            )
            scope.ask(
                f"fq-{scope.id}-comp-review",
                "/statements/*/components",
                "Periksa apakah aset yang akan dijual atau piutang belum lancar ini sudah siap masuk harta lancar.",
                "Komponen aset tetap niaga/piutang non-lancar membutuhkan kejelasan status realisasi pada tanggal neraca.",
            )
            return None
        actives.append(val)
    return actives, excluded_items, non_halal_total


def balance_sheet(scope):
    s = _business_statement(scope)
    if s is None:
        return
    if s.get("normal_operating_cycle_end") is None:
        scope.flag(
            "OPERATING_CYCLE_REQUIRED",
            "Lengkapi tanggal akhir tahun buku atau siklus operasi untuk mengklasifikasikan utang lancar.",
            severity="MISSING",
        )
        scope.ask(
            f"fq-{scope.id}-cycle",
            "/statements/*/normal_operating_cycle_end",
            "Kapan tanggal akhir tahun buku / siklus operasi normal perusahaan ini?",
            "Akhir tahun buku dibutuhkan untuk memisahkan utang yang jatuh tempo pada periode ini sebagai pengurang.",
        )
        return
    if scope.category == "industrialService" and scope.subject["subject_type"] == "PERSON":
        scope.flag(
            "SERVICE_ENTITY_REQUIRED", "Jasa perorangan dan usaha jasa memerlukan klasifikasi terpisah."
        )
        return
    parsed = _classify_statement_components(scope, s["components"])
    if parsed is None:
        return
    comp_actives, excluded_items, non_halal_total = parsed
    if s["mode"] == "TOTAL":
        actives = [amount(s["current_asset_total"], "IDR")]
    else:
        actives = comp_actives
    d = s["current_liabilities"]
    debt_ids = [x["debt_id"] for x in d["items"]]
    due_dates = [timestamp(x["due_at"]) if x["due_at"] else None for x in d["items"]]
    cycle = date.fromisoformat(s["normal_operating_cycle_end"])
    deductible_kinds = {
        "BUSINESS_CURRENT",
        "TAX_PAYABLE",
        "LONG_TERM_CURRENT_PORTION",
        "CUSTOMER_ADVANCE",
    }
    allowed_debt_kinds = deductible_kinds | {"BUSINESS_LONG_TERM"}
    if (
        len(set(debt_ids)) != len(debt_ids)
        or d["declaration"] in {"PARTIAL", "UNKNOWN"}
        or any(
            x["kind"] not in allowed_debt_kinds
            or (x["kind"] in deductible_kinds and (due is None or due.date() > cycle))
            for due, x in zip(due_dates, d["items"])
        )
    ):
        scope.flag(
            "LIABILITIES_REVIEW",
            "Kelengkapan utang jangka pendek, tanggal jatuh tempo, atau kesesuaian akhir tahun buku perlu diperiksa.",
        )
        scope.ask(
            f"fq-{scope.id}-liab",
            "/statements/*/current_liabilities",
            "Apakah seluruh kewajiban yang dicatat memang jatuh tempo sebelum akhir tahun buku berjalan?",
            "Hanya utang jangka pendek, pajak terutang, uang muka pelanggan, dan cicilan jatuh tempo tahun berjalan yang boleh mengurangkan aktiva zakat.",
        )
        return
    debts_by_kind = {k: [] for k in deductible_kinds}
    all_debts = []
    for x in d["items"]:
        if x["kind"] in deductible_kinds:
            dv = amount(x["amount"], "IDR")
            debts_by_kind[x["kind"]].append(dv)
            all_debts.append(dv)
    total_gross = sum_known(actives)
    if total_gross is None or any(x is None for x in all_debts):
        scope.flag(
            "STATEMENT_AMOUNT_REQUIRED",
            "Nilai aktiva lancar atau kewajiban pengurang belum lengkap dalam rupiah.",
            severity="MISSING",
        )
        scope.ask(
            f"fq-{scope.id}-stmt-amt",
            "/statements/*",
            "Lengkapi nominal aktiva lancar dan utang jatuh tempo dalam Rupiah.",
            "Semua komponen neraca yang digunakan harus memiliki angka Rupiah yang jelas (isi 0 bila nihil).",
        )
        return
    zakatable_assets = total_gross - non_halal_total
    debt_trade = sum(debts_by_kind["BUSINESS_CURRENT"], Decimal(0))
    debt_tax = sum(debts_by_kind["TAX_PAYABLE"], Decimal(0))
    debt_lt_curr = sum(debts_by_kind["LONG_TERM_CURRENT_PORTION"], Decimal(0))
    debt_cust = sum(debts_by_kind["CUSTOMER_ADVANCE"], Decimal(0))
    debt_total = debt_trade + debt_tax + debt_lt_curr + debt_cust
    net = zakatable_assets - debt_total
    excluded_total = sum((Decimal(x["amount"]) for x in excluded_items), Decimal(0))
    if excluded_items:
        scope.operands["excluded_components"] = excluded_items
    if non_halal_total > 0:
        scope.operands["non_halal_deduction"] = str(non_halal_total)
    scope.operands.update(
        current_assets=str(zakatable_assets), eligible_liabilities=str(debt_total), statement_id=s["statement_id"]
    )
    _apply_corporate_share(
        scope,
        net,
        s,
        rec={
            "method_kind": "NET_CURRENT",
            "gross_current_assets": str(total_gross),
            "non_halal_deduction": str(non_halal_total),
            "zakatable_current_assets": str(zakatable_assets),
            "excluded_total": str(excluded_total),
            "liabilities_trade": str(debt_trade),
            "liabilities_tax_payable": str(debt_tax),
            "liabilities_long_term_current": str(debt_lt_curr),
            "liabilities_customer_advance": str(debt_cust),
            "total_liabilities": str(debt_total),
        },
    )


def livestock(scope):
    rows = [i.row for i in scope.items]
    scope.unit, scope.formula = "HEAD", "livestock-schedule"
    species = rows[0]["species"]
    if species not in {"GOAT", "SHEEP", "CAMEL", "CATTLE", "BUFFALO", "HORSE"}:
        scope.flag("LIVESTOCK_SPECIES_REVIEW", "Spesies ini belum memiliki tabel yang didukung.")
        return
    if not scope.complete():
        scope.flag("GROUP_INCOMPLETE", "Nyatakan kelompok ternak yang lengkap.", severity="MISSING")
        return
    if any(timestamp(x["at"]) != scope.when for x in rows):
        scope.flag("HERD_DATE_MISMATCH", "Tanggal hitung ternak harus sesuai asesmen.")
        return
    if any((row.get("policy_table_version") or row.get("table_version")) == "PMA52-2014-original" for row in rows):
        scope.flag("SUPERSEDED_SOURCE", "Tabel ternak PMA 52/2014 asli telah diubah oleh PMA 69/2015.")
        return
    if any(row["purpose"] != "BREEDING" or row["husbandry"] != "PUBLIC_GRAZING" for row in rows):
        scope.flag("LIVESTOCK_PURPOSE_REVIEW", "Tujuan atau pola pemeliharaan membutuhkan telaah.")
        return
    scope.basis = sum_known([Decimal(row["count"]) if row["count"] is not None else None for row in rows])
    threshold = {"GOAT": "P15", "SHEEP": "P15", "CAMEL": "P12", "CATTLE": "P13", "BUFFALO": "P13", "HORSE": "P14"}[species]
    scope.limit = scope.parameter(threshold, "HEAD")
    scope.facts["haulCriterion"] = history_status(scope, rows)
    if scope.basis is None or scope.limit is None or scope.basis < scope.limit:
        return
    current = scope.local_day.isoformat()
    band_branch = "LIV_BAZNAS_FIQH_ACTIVE" if scope.branch == "LIV_BAZNAS_FIQH_ACTIVE" else "LIV_PMA_SUPPORTED_BAND"
    band = [
        b
        for b in LIVESTOCK
        if b["species"] == species
        and (
            b.get("policy_branch") == band_branch
            or (
                band_branch == "LIV_BAZNAS_FIQH_ACTIVE"
                and species in {"GOAT", "CAMEL"}
                and b.get("policy_branch") == "LIV_PMA_SUPPORTED_BAND"
            )
        )
        and b["minimum_inclusive"] is not None
        and b["minimum_inclusive"] <= scope.basis
        and (b["maximum_inclusive"] is None or scope.basis <= b["maximum_inclusive"])
        and b["valid_from_inclusive"] <= current
        and (b["valid_to_exclusive"] is None or current < b["valid_to_exclusive"])
    ]
    if len(band) != 1 or band[0]["activation_state"].startswith("BLOCKED"):
        lookup_species = "CATTLE" if species == "BUFFALO" else ("GOAT" if species == "SHEEP" else species)
        ref_rows = [
            b
            for b in LIVESTOCK
            if b["species"] == lookup_species
            and b.get("policy_branch") != "LIV_BAZNAS_FIQH_ACTIVE"
            and b["minimum_inclusive"] is not None
            and b["minimum_inclusive"] <= scope.basis
            and (b["maximum_inclusive"] is None or scope.basis <= b["maximum_inclusive"])
        ]
        loc = (ref_rows[0].get("source_locator") or ref_rows[0].get("table_version") or "PMA 69/2015") if ref_rows else ""
        pma_note = f" Acuan teks Lampiran PMA 69/2015: '{ref_rows[0]['source_text']}' ({loc})." if ref_rows else ""
        n_val = int(scope.basis)
        if band_branch == "LIV_PMA_SUPPORTED_BAND" and species in {"BUFFALO", "CATTLE", "SHEEP"}:
            switch_hint = (
                " Anda juga dapat mengaktifkan profil Panduan BAZNAS / Fikih Sapi-Kerbau-Domba (`profile_ID_BAZNAS_LIVESTOCK_v1`) "
                "bila menghendaki penetapan sesuai hadis/panduan BAZNAS."
            )
        else:
            switch_hint = ""
        if species in {"BUFFALO", "CATTLE"}:
            if 30 <= n_val <= 39:
                hadis_ref = " Aturan umum hadis (Sunan Abi Dawud 1576): 1 ekor tabi' (umur >1 tahun)."
            elif 40 <= n_val <= 59:
                hadis_ref = " Aturan umum hadis (Sunan Abi Dawud 1576): 1 ekor musinnah (umur >2 tahun)."
            elif n_val == 120:
                hadis_ref = " Aturan umum hadis (kelipatan 30/40): 3 ekor musinnah (>2 thn) atau 4 ekor tabi' (>1 thn)."
            else:
                hadis_ref = " Aturan umum hadis: dihitung kelipatan setiap 30 ekor (1 tabi' >1 thn) dan 40 ekor (1 musinnah >2 thn)."
            if species == "BUFFALO":
                reason = (
                    "di atas 89 ekor kerbau memerlukan penghitungan kelipatan lanjutan"
                    if band_branch == "LIV_BAZNAS_FIQH_ACTIVE"
                    else "Lampiran PMA 69/2015 tidak memuat baris terpisah bagi kerbau dan terdapat perbedaan redaksi sapi vs hadis 30/40 ekor"
                )
                label = "kerbau"
            else:
                reason = (
                    "di atas 129 ekor sapi memerlukan penghitungan kelipatan 30/40 lanjutan"
                    if band_branch == "LIV_BAZNAS_FIQH_ACTIVE"
                    else "perbedaan rentang Lampiran PMA 69/2015 vs hadis 30/40 ekor serta kekosongan baris tepat 120 ekor"
                )
                label = "sapi"
            msg = (
                f"Kewajiban zakat {label} ({n_val} ekor) sudah terpenuhi (>= 30 ekor & genap haul), tetapi penetapannya tidak diotomatiskan karena {reason}."
                f"{pma_note}{hadis_ref}{switch_hint} Acuan umum ini bersifat rujukan awal — keabsahan penetapannya tetap perlu konfirmasi amil/ahli."
            )
        elif species == "SHEEP":
            msg = (
                f"Kewajiban zakat domba ({n_val} ekor) memenuhi ambang >= 40 ekor & haul, tetapi rentang ini belum aktif di profil utama.{switch_hint}"
                if band_branch == "LIV_PMA_SUPPORTED_BAND"
                else f"Domba ({n_val} ekor) berada di atas rentang eksplisit tabel domba (maks. 400 ekor) dan memerlukan konfirmasi amil/ahli."
            )
        elif species == "HORSE":
            msg = (
                f"Kewajiban zakat kuda ({n_val} ekor) memenuhi ambang >= 30 ekor & haul, tetapi tidak diotomatiskan karena perbedaan pendapat fikih atas zakat kuda gembala (jumhur ulama tidak mewajibkan kecuali niaga)."
                f"{pma_note} Acuan ini bersifat rujukan awal — keabsahannya perlu konfirmasi amil/ahli."
            )
        elif species == "CAMEL":
            msg = (
                f"Kewajiban zakat unta ({n_val} ekor) terpenuhi, tetapi di atas 129 ekor terdapat perbedaan penafsiran aturan umum "
                "(tiap tambahan 40 ekor = 1 bintu labun >2 thn atau tiap 50 ekor = 1 hiqqah >3 thn). Keabsahannya perlu konfirmasi amil/ahli."
            )
        else:
            msg = "Band tabel ternak untuk jenis ini memerlukan penelaahan dan keabsahan penetapan dari amil/ahli."
        scope.flag("LIVESTOCK_SCHEDULE_REVIEW", msg, ("T3",))
        scope.ask(
            f"fq-{scope.id}-liv-band",
            "/herds",
            "Gunakan rincian jumlah atau pastikan kesesuaian standar jadwal ternak dengan amil?",
            msg,
            "Untuk Sapi (30–129), Kerbau (30–89), dan Domba (40–400), aktifkan standar BAZNAS & Hadis 30/40; di luar rentang itu perlu konfirmasi kelipatan 30/40 kepada amil.",
        )
        return
    scope.selected_band = band[0]
    if band[0].get("policy_branch") == "LIV_BAZNAS_FIQH_ACTIVE":
        scope.livestock_band_branch = "LIV_BAZNAS_FIQH_ACTIVE"
    scope.animal = [dict(p) for p in band[0]["derived_output_packages"]]
    if band[0]["activation_state"] == "ACTIVE_ACADEMIC_INTERPRETATION":
        scope.flag(
            "ACADEMIC_BAND_INTERPRETATION",
            "Kambing di atas 300 memakai interpretasi akademik floor(jumlah / 100). Perlu telaah sebelum penggunaan publik.",
            (),
            "INFO",
        )
        for package in scope.animal:
            package["count"] = str(int(scope.basis // 100))


def output_event(scope):
    row = scope.items[0].row
    if scope.category == "fishery" and (row["event_scope"] != "SINGLE_HARVEST" or row["kind"] == "UNKNOWN"):
        scope.flag(
            "FISHERY_EVENT_REVIEW",
            "Siklus budidaya atau tangkapan memerlukan identitas satu kejadian yang jelas.",
        )
        return
    if scope.category == "mining" and (
        row["rights_status"] != "DOCUMENTED" or not row["rights_evidence_ids"]
    ):
        scope.flag("MINING_RIGHTS_REVIEW", "Bukti hak atas porsi hasil tambang diperlukan.")
        return
    if row["costs"]["declaration"] != "NONE" or row["costs"]["items"]:
        scope.flag("PRODUCTION_COST_REVIEW", "Basis bruto dan neto belum dipilih untuk komponen biaya ini.")
        scope.ask(
            f"fq-{scope.id}-costs",
            f"/{'fisheries' if scope.category == 'fishery' else 'mining_records'}/*/costs",
            "Apakah nominal hasil usaha ini sudah bersih sesudah biaya operasional langsung, atau masih hasil penjualan kotor?",
            "Terdapat perbedaan pendekatan fikih antara basis hasil kotor (bruto) dan qiyas pertanian/niaga (neto setelah biaya operasional langsung). Sistem menahan angka akhir agar tidak mencampur metode secara sepihak.",
            "Jika ingin membandingkan atau mengisi tanpa biaya yang tercampur, jelaskan rincian biaya langsung secara terpisah atau konsultasikan metode neto/bruto kepada amil.",
            options=["Masih hasil kotor (perlu telaah biaya)", "Tidak ada biaya material yang memengaruhi dasar zakat"],
        )
        return
    valuation = row.get("yield_valuation") or row.get("output_valuation")
    scope.unit = "IDR"
    if valuation and timestamp(valuation["at"]) == scope.when:
        scope.basis = amount(valuation["amount"], scope.unit)
    if scope.category == "mining":
        scope.facts["haulCriterion"] = history_status(scope, [row])


def gross_income(scope):
    all_events = [i.row for i in scope.items if i.collection == "income_events"]
    scope.unit = "IDR"
    period = scope.case["context"]["period"]
    zone = ZoneInfo(scope.case["context"]["timezone"])
    start, end = (timestamp(period[k]).astimezone(zone) for k in ("start", "end"))
    month_boundary = start.month % 12 + 1
    month = (
        start.day == end.day == 1
        and end.month == month_boundary
        and end.year == start.year + (start.month == 12)
    )
    year = start.month == end.month == start.day == end.day == 1 and end.year == start.year + 1

    # Exclude transfers/loans masquerading as income events
    non_income = [x for x in all_events if x["kind"] in {"INTERNAL_TRANSFER", "LOAN_PROCEED"}]
    events = [x for x in all_events if x["kind"] not in {"INTERNAL_TRANSFER", "LOAN_PROCEED"}]
    if non_income:
        scope.operands["excluded_non_income_event_ids"] = [x["event_id"] for x in non_income]
        if not events:
            scope.basis = Decimal(0)
            scope.flag(
                "INTERNAL_TRANSFER_EXCLUDED",
                "Transfer antar rekening atau pinjaman bukan penghasilan baru yang dikenai zakat pendapatan.",
                ("T1", "T2", "T3"),
            )
            return

    if any(not x.get("received_at") or x.get("receipt_status") == "UNKNOWN" for x in events):
        scope.flag("INCOME_PERIOD_REQUIRED", "Lengkapi tanggal dan status penerimaan untuk menentukan bulan penghasilan.", severity="MISSING")
        scope.ask(f"fq-{scope.id}-date", "/income_events/*/received_at",
                  "Kapan penghasilan diterima atau diperkirakan masuk?",
                  "Tanggal dan status memisahkan pembayaran aktual dari perkiraan.")
        return
    # Separate already received income from expected / future income
    expected_events = [
        x
        for x in events
        if x.get("receipt_status") in {"EXPECTED", "NOT_YET_RECEIVED"}
        or timestamp(x["received_at"]) > scope.when
    ]
    received_events = [x for x in events if x not in expected_events]
    if expected_events:
        scope.operands["expected_event_ids"] = [x["event_id"] for x in expected_events]
        exp_sum = sum_known([amount(x["amount_gross"], "IDR") for x in expected_events])
        scope.operands["expected_amount_idr"] = str(exp_sum) if exp_sum is not None else None

    if any(x["kind"] in {"DIGITAL_INCOME", "OTHER", "UNKNOWN"} for x in received_events):
        if any(x["kind"] == "DIGITAL_INCOME" for x in received_events):
            inc_ctxs = [
                c
                for c in scope.case.get("income_contexts", [])
                if c["subject_id"] == scope.subject["subject_id"]
            ]
            if not inc_ctxs or inc_ctxs[0].get("calendar_difficulty_claim") != "TRUE" or not inc_ctxs[0].get("calendar_difficulty_evidence_ids"):
                scope.flag(
                    "SPECIAL_POLICY_CONDITION_MISSING",
                    "Tarif khusus 2,57% tahun buku syamsiyah hanya berlaku bila ada bukti kesulitan kalender qamariyah (Ijtima Ulama 2024).",
                )
        scope.flag(
            "INCOME_METHOD_REVIEW",
            "Metode ekonomi digital atau jenis penerimaan lain memerlukan profil terpisah.",
        )
        return

    req_profile = scope.case["context"]["requested_profile_id"]
    if req_profile == "profile_ID_BAZNAS_2025_v1":
        scope.spec = METHODS["branches"]["INC_BAZNAS_2025_GROSS"]
        code = "P43" if month else "P42"
        entry = PARAMETERS[code]
        eff_start = date.fromisoformat(entry["valid_from_inclusive"])
        eff_end = date.fromisoformat(entry["valid_to_exclusive"])
        if (
            scope.local_day < eff_start
            or scope.local_day >= eff_end
            or start.date() < eff_start
            or end.date() > eff_end
            or any(not (eff_start <= timestamp(x["received_at"]).astimezone(zone).date() < eff_end) for x in received_events)
        ):
            scope.flag(
                "SUPERSEDED_SOURCE",
                "SK BAZNAS 13/2025 berlaku historis untuk 1 Januari 2025 s.d. 20 Februari 2026.",
            )
            return
    else:
        code = "P26" if month else "P25"
        entry = PARAMETERS[code]
        effective = date.fromisoformat(entry["valid_from_inclusive"])
        reporting = entry["source_reporting_period"]
        app_flag = scope.case["context"].get("income_period_applicability")
        if (
            year
            and start.date() < effective <= end.date()
            and app_flag != "SK15_FROM_2026_02_21"
        ):
            scope.flag(
                "CROSS_VERSION_PERIOD_APPLICABILITY_UNRESOLVED",
                "Periode tahunan 2026 melintasi perubahan SK BAZNAS 13/2025 ke SK 15/2026 (21 Feb 2026). Tidak dilakukan prorata otomatis.",
            )
            return
        if (
            scope.local_day.year != reporting["year"]
            or start.date() < effective
            or end.date() > date.fromisoformat(reporting["date_end_exclusive"])
            or any(timestamp(x["received_at"]).astimezone(zone).date() < effective for x in received_events)
        ):
            scope.flag(
                "INCOME_EFFECTIVE_PERIOD_REVIEW",
                "SK BAZNAS 15/2026 berlaku sejak 21 Februari 2026. Untuk periode sebelumnya (1 Jan 2025 - 20 Feb 2026), pilih profil historis SK BAZNAS 13/2025.",
            )
            return

    if not month and not year:
        scope.flag(
            "INCOME_PERIOD_REQUIRED",
            "Pilih satu bulan kalender utuh atau satu tahun kalender utuh.",
            severity="MISSING",
        )
        return
    if any(not start <= timestamp(x["received_at"]) < end for x in received_events):
        scope.flag("INCOME_LEDGER_SCOPE", "Tanggal penerimaan harus termasuk interval periode yang dinilai.")
        return

    limit = scope.parameter(code, "IDR")
    if limit is None:
        return
    scope.limit = limit

    amt_pairs = [(x, amount(x["amount_gross"], scope.unit)) for x in received_events]
    missing_amt_events = [x for x, v in amt_pairs if v is None]
    known_amounts = [v for _, v in amt_pairs if v is not None]
    known_sum = sum(known_amounts, Decimal(0)) if known_amounts else Decimal(0)
    limit_fmt = f"Rp{int(limit):,}".replace(",", ".")
    if missing_amt_events:
        scope.basis = None  # Never interpret missing nominal as Rp0
        missing_names = ", ".join(
            (x.get("source_description") or x["kind"]) for x in missing_amt_events
        )
        scope.operands["missing_amount_event_ids"] = [x["event_id"] for x in missing_amt_events]
        scope.operands["known_received_subtotal_idr"] = str(known_sum)
        known_fmt = f"Rp{int(known_sum):,}".replace(",", ".")
        scope.flag(
            "INCOME_AMOUNT_REQUIRED",
            (
                f"Ada {len(missing_amt_events)} komponen penghasilan ({missing_names}) yang nominal brutonya masih kosong. "
                + (
                    f"Komponen yang sudah terisi berjumlah {known_fmt} (nisab bulanan: {limit_fmt}), "
                    if known_amounts
                    else f"Nisab bulanan aktif adalah {limit_fmt}, "
                )
                + "tetapi perhitungan ditahan karena kolom kosong tidak boleh dianggap Rp0. "
                "Lengkapi nominalnya atau hapus komponen kosong tersebut."
            ),
            severity="MISSING",
        )
        scope.ask(
            f"fq-{scope.id}-missing-amount",
            "/income_events/*/amount_gross",
            f"Komponen penghasilan {missing_names} masih kosong: ingin Anda isi nominalnya atau dihapus?",
            "Setiap komponen penghasilan yang ditambahkan harus memiliki nominal agar total bulanan dapat dihitung tanpa menebak nilai kosong sebagai Rp0.",
            (
                f"Jika komponen terisi ({known_fmt}) sudah merupakan satu-satunya penghasilan bulan ini, hapus komponen kosong agar perhitungan dapat ditetapkan."
                if known_amounts
                else "Isi nominal penghasilan bruto pada komponen yang masih kosong."
            ),
        )
        return

    received_basis = known_sum if received_events else Decimal(0)
    scope.operands["recorded_received_idr"] = str(received_basis)

    # Under SK BAZNAS 15/2026 Diktum KEENAM & PMA 52/2014 Pasal 27, zakat on received income
    # meeting or exceeding monthly nisab settles immediately upon receipt without waiting for month-end.
    if month and received_basis is not None and received_basis >= limit:
        scope.basis = received_basis
        scope.limit = limit
        scope.operands["settlement_basis"] = "ON_RECEIPT_WITHOUT_WAITING_MONTH_END"
        scope.operands["received_event_ids"] = [x["event_id"] for x in received_events]
        prior = sum(
            (amount(x.get("previously_accounted_zakat"), "IDR") or Decimal(0))
            for x in received_events
        )
        if prior > 0:
            scope.accounted_prior = prior
            scope.operands["previously_accounted_zakat_idr"] = str(prior)
        return

    # Below monthly nisab OR annual scope: never claim definitive annual exemption from an open or single low month.
    missing = []
    rec_fmt = f"Rp{int(received_basis):,}".replace(",", ".")
    annual_code = "P42" if code in {"P42", "P43"} else "P25"
    annual_fmt = f"Rp{int(PARAMETERS[annual_code]['value_decimal']):,}".replace(",", ".")
    if not received_events:
        missing.append("Belum ada penerimaan berstatus sudah diterima dalam periode ini.")
    if month and (scope.when < end or not scope.complete() or period["coverage_declared"] != "COMPLETE"):
        if received_events:
            missing.append(
                f"Belum ada zakat penghasilan bulanan saat ini karena total diterima tercatat {rec_fmt}, masih di bawah nisab bulanan {limit_fmt}. "
                f"Status tetap menunggu kelengkapan karena bulan berjalan belum berakhir/lengkap dan perlu dipastikan terhadap akumulasi setahun ({annual_fmt})."
            )
    elif month:
        missing.append(
            f"Belum ada zakat bulanan karena penerimaan ({rec_fmt}) di bawah nisab bulanan ({limit_fmt}), namun tidak membebaskan kewajiban setahun penuh; "
            f"lanjutkan pencatatan akumulasi 12 bulan terhadap nisab tahunan ({annual_fmt})."
        )
    if year and (scope.when < end or not scope.complete() or period["coverage_declared"] != "COMPLETE"):
        missing.append("Tahun pajak/hijriah penghasilan belum berakhir atau daftar penerimaan belum dinyatakan lengkap.")
    if missing:
        scope.flag("INCOME_PERIOD_REQUIRED", " ".join(missing), severity="MISSING")
        scope.ask(
            f"fq-{scope.id}-accum",
            "/income_events",
            "Apakah Anda ingin menambahkan penerimaan lain pada bulan ini atau menghitung akumulasi 12 bulan?",
            f"Penghasilan di bawah nisab bulanan masih perlu diperiksa terhadap nisab tahunan {annual_fmt} sesuai periode berlakunya.",
        )
        return
    scope.basis = received_basis
    scope.limit = limit


def found_share(scope):
    row = scope.items[0].row
    scope.unit = "IDR"
    if row.get("context") == "MINING_OUTPUT":
        scope.flag(
            "MINING_RECLASSIFICATION_REQUIRED",
            "Temuan berupa mineral tambang alami dinilai sebagai Zakat Pertambangan (kadar 2,5% bila memenuhi hak dan nisab 85 g emas), bukan rikaz 20%.",
        )
        return
    if row.get("context") == "MODERN_LOST_ITEM" or row.get("identifiable_owner") == "TRUE":
        scope.flag(
            "LUQATAH_NO_RIKAZ",
            "Benda temuan modern atau yang memiliki ciri pemilik termasuk luqatah yang wajib diumumkan kepada pemiliknya, bukan rikaz 20%.",
        )
        return
    if row.get("land_ownership") == "UNKNOWN" or row.get("identifiable_owner") == "UNKNOWN":
        scope.flag("RIKAZ_RIGHT_OR_HERITAGE_REVIEW",
                   "Pastikan siapa yang menguasai tanah dan apakah ciri pemilik masih dapat dikenali.",
                   severity="MISSING")
        return
    if row.get("land_ownership") in {"OTHER_PERSON_LAND", "PUBLIC_OR_STATE_LAND"}:
        scope.flag(
            "RIKAZ_LAND_OWNERSHIP_REVIEW",
            "Temuan di tanah pihak lain atau tanah negara memerlukan kejelasan hak penguasaan lahan dan temuan terlebih dahulu.",
        )
        return
    if (
        row["heritage_suspected"] != "FALSE"
        or row["legal_right_status"] != "DOCUMENTED"
        or not row["legal_right_evidence_ids"]
    ):
        scope.flag(
            "RIKAZ_RIGHT_OR_HERITAGE_REVIEW",
            "Pastikan asal dan porsi hak atas temuan. Dugaan cagar budaya memerlukan rujukan kepada otoritas.",
        )
        return
    valuation = row["legal_share_valuation"]
    if valuation and timestamp(row["found_at"]) <= scope.when and timestamp(valuation["at"]) <= scope.when:
        scope.basis = amount(valuation["amount"], scope.unit)
        scope.facts["lawfulnessCriterion"] = component_lawfulness(scope.items[0])


def securities(scope):
    item = scope.items[0]
    row = item.row
    scope.share_coverage = "UNVERIFIED"
    if row["kind"] in {"SUKUK", "MUTUAL_FUND"}:
        scope.flag(
            "UNSUPPORTED", "Produk sukuk atau reksa dana perlu metode yang ditautkan ke akad spesifik."
        )
        return
    detail = row.get("security")
    if scope.method_pending:
        intent = (detail or {}).get("holding_intent", "UNKNOWN")
        if intent == "UNKNOWN":
            scope.flag("SHARE_METHOD_REVIEW", "Tujuan kepemilikan saham belum diketahui.", severity="MISSING")
            scope.ask(f"fq-{scope.id}-intent", "/assets/*/security/holding_intent",
                      "Apakah saham ini untuk jual beli atau investasi jangka panjang?",
                      "Tujuan menentukan metode penilaian saham menurut Ijtima Ulama MUI 2021.")
        elif intent == "TRADING" and detail["issuer_sector"] == "AGRICULTURE":
            scope.flag("SHARE_METHOD_REVIEW", "Emiten pertanian dalam portofolio jual beli perlu telaah pengecualian haul menurut Ijtima MUI 2021 C.1.e dan C.4.a.")
        elif intent == "LONG_TERM" and detail["issuer_sector"] == "UNKNOWN":
            scope.flag("SHARE_METHOD_REVIEW", "Sektor emiten investasi jangka panjang belum diketahui.", severity="MISSING")
            scope.ask(f"fq-{scope.id}-sector", "/assets/*/security/issuer_sector",
                      "Apa sektor usaha utama emiten saham ini?", "Sektor menentukan metode investasi jangka panjang.")
        else:
            scope.flag("SHARE_METHOD_REVIEW", "Metode untuk profil, tujuan dan sektor ini perlu telaah. Tidak ada basis yang dipilih.")
        return
    scope.facts["haulCriterion"] = history_status(scope, [row])
    if not detail or detail["instrument_kind"] != "SHARE" or not detail["sharia_evidence_ids"]:
        scope.flag(
            "SECURITY_PROFILE_REVIEW",
            "Bukti kesesuaian syariah instrumen saham belum tersedia.", severity="MISSING")
        scope.ask(f"fq-{scope.id}-sec-profile", "/assets/*/security/sharia_evidence_ids",
                  "Apa rujukan status syariah saham ini?", "Metode saham memerlukan bukti kesesuaian instrumen.")
        return
    intent = detail["holding_intent"]
    sector = detail["issuer_sector"]
    if intent == "TRADING":
        if not scope.complete() or timestamp(row["snapshot_at"]) != scope.when:
            scope.flag(
                "SHARE_SCOPE_REQUIRED",
                "Kelengkapan saham trading dan tanggal valuasi pada haul harus cocok.",
                severity="MISSING",
            )
            return
        value = row.get("valuation")
        if (
            not value
            or timestamp(value["at"]) != scope.when
            or not value["evidence_ids"]
            or not detail["market_price_record_id"]
            or detail["market_price_record_id"] != value["price_record_id"]
        ):
            scope.flag(
                "SHARE_VALUATION_REQUIRED",
                "Valuasi pasar saham trading memerlukan rujukan yang cocok.",
                severity="MISSING",
            )
            return
        scope.unit, scope.basis = "IDR", amount(value["amount"], "IDR")
        scope.operands["share_method"] = "MARKET_VALUE"
    elif intent == "LONG_TERM" and sector in {"INDUSTRY", "SERVICES", "EXTRACTIVE"}:
        scope.operands["share_method"] = "AL_MUSTAGHALLAT_NET_PROFIT"
        scope.operands["issuer_sector"] = sector
        if not scope.complete() or timestamp(row["snapshot_at"]) != scope.when:
            scope.flag(
                "SHARE_SCOPE_REQUIRED",
                "Tanggal posisi saham jangka panjang harus sesuai tanggal penilaian.",
                severity="MISSING",
            )
            return
        net_profit = detail.get("net_profit")
        profit_def = (detail.get("profit_definition") or "").strip()
        if net_profit is None or net_profit.get("value") is None or not profit_def or profit_def.upper() == "UNKNOWN":
            scope.flag(
                "SHARE_METHOD_REVIEW",
                "Dasar laba bersih yang menjadi hak pemegang saham belum lengkap.",
                severity="MISSING",
            )
            scope.ask(
                f"fq-{scope.id}-net-profit",
                "/assets/*/security/net_profit" if not net_profit or net_profit.get("value") is None else "/assets/*/security/profit_definition",
                "Berapa laba bersih yang menjadi hak Anda pada periode ini?" if not net_profit or net_profit.get("value") is None else "Apa definisi laba yang dilaporkan?",
                "Metode investasi jangka panjang ini menilai bagian laba bersih pemegang saham.",
            )
            return
        scope.unit = "IDR"
        scope.basis = amount(net_profit, "IDR")
        scope.operands["profit_definition"] = profit_def
    else:
        scope.flag("SHARE_METHOD_REVIEW", "Inkompatibilitas fakta dan metode saham perlu telaah.")
        return

    claim = detail["issuer_coverage"]
    if claim["declared"] == "FALSE":
        scope.share_coverage = "NONE"
        return
    if claim["declared"] == "UNKNOWN":
        scope.ask(
            f"fq-{scope.id}-issuer-cov",
            "/assets/*/security/issuer_coverage",
            "Apakah pembayaran zakat emiten mencakup porsi saham Anda untuk periode ini?",
            "Menghindari pembayaran ganda bila zakat telah ditunaikan di tingkat perusahaan secara sah atas porsi hak pemegang.",
            blocking_tasks=("T3", "T4"),
            options=["Tidak / belum ada bukti cakupan perusahaan", "Ya, perusahaan sudah mengeluarkan zakat yang mencakup porsi saya"],
        )
    context = scope.case["context"]
    verified_doc = {
        e["evidence_id"]
        for e in scope.case.get("evidence", [])
        if (e["kind"] in {"DOCUMENT_REFERENCE", "OFFICIAL_REGISTRY"} and not e["evidence_id"].startswith("declared-"))
        or (context["synthetic"] and e["kind"] == "TEST_FIXTURE")
    }
    exact_scope = (
        claim["subject_id"] == item.subject
        and claim["asset_id"] == item.id
        and claim["period"] == context["period"]
        and claim["scope_description"]
        and claim["evidence_ids"]
    )
    if (
        claim["declared"] == "TRUE"
        and exact_scope
        and all(id in verified_doc for id in claim["evidence_ids"])
    ):
        scope.share_coverage = "MATCHED_FIXTURE"
    else:
        scope.flag(
            "ISSUER_COVERAGE_REVIEW", "Bukti lingkup emiten yang sama belum terverifikasi.", ("T3", "T4")
        )


HANDLERS = {
    "FITRAH_PERSONS": fitrah,
    "PURE_METAL": pure_metal,
    "OTHER_METAL": other_metal,
    "PADDY": paddy,
    "OWNED_MONEY": money,
    "NET_CURRENT": balance_sheet,
    "NET_PROFIT": net_profit,
    "HERD_SCHEDULE": livestock,
    "FISH_EVENT": output_event,
    "MINING_OUTPUT": output_event,
    "GROSS_RECEIPTS": gross_income,
    "GROSS_RECEIPTS_HISTORICAL_2025": gross_income,
    "LAWFUL_FOUND_SHARE": found_share,
    "SHARE_TRADING_WITH_GUARDS": securities,
    "SHARE_LONGTERM_ATTRIBUTABLE_PROFIT": securities,
}


def prepare(scope):
    if scope.category != "fitrah":
        scope.facts.update(
            subjectCriterion=subject_criterion(scope),
            ownershipCriterion=all_status([ownership(i) for i in scope.items]),
            lawfulnessCriterion=all_status([component_lawfulness(i) for i in scope.items]),
        )
    scope.steps.append(
        scope.trace.step(
            "VALIDATION",
            "Pembentukan fakta kriteria dan pemeriksaan cakupan kelompok.",
            facts=scope.pointers,
            inputs=scope.class_steps,
            citations=scope.citations,
            rule_ids=["BP-GROUPING", "BP-CRITERIA-FACTS"]
            if scope.category != "fitrah"
            else ["BP-GROUPING", "BP-FITRAH"],
        )
    )
    handler = HANDLERS.get(scope.spec["basis"])
    if handler is None:
        scope.flag(
            "METAL_GROUP_VALUATION_REVIEW",
            "Acuan emas maal dan metode valuasi logam lain/campuran perlu ditetapkan.",
        )
    else:
        handler(scope)
    if scope.method_pending:
        return
    # A missing basis must not erase a separately verifiable ownership period.
    if "haulCriterion" in scope.required and "haulCriterion" not in scope.facts and scope.spec["basis"] not in {"NET_CURRENT", "NET_PROFIT"}:
        term = history_status(scope, [item.row for item in scope.items])
        scope.facts["haulCriterion"] = None if scope.category == "money" and term == "met" else term
    if scope.category in {"money", "gold", "silver", "otherMetal", "securities"}:
        debts = [
            d["debts"]
            for d in scope.case.get("personal_debts", [])
            if d["subject_id"] == scope.subject["subject_id"]
        ]
        if any(d["declaration"] != "NONE" or d["items"] for d in debts):
            scope.flag(
                "PERSONAL_DEBT_REVIEW", "Utang pribadi material membutuhkan telaah kebijakan pengurang."
            )
            scope.ask(
                f"fq-{scope.id}-personal-debt",
                "/personal_debts",
                "Apakah utang pribadi tersebut jatuh tempo segera pada waktu asesmen dan wajib dilunasi langsung dari simpanan/logam ini?",
                "Sebagian pendapat mengurangkan utang mendesak yang jatuh tempo sekarang sebelum menghitung nisab, sementara cicilan jangka panjang yang belum jatuh tempo tidak seluruhnya mengurangi saldo wajib zakat.",
                "Jika tidak ada utang mendesak yang mengurangi kemampuan bayar saat ini, kosongkan kolom utang pribadi agar penghitungan dapat dilanjutkan.",
                options=["Utang jatuh tempo sekarang dari kas ini", "Cicilan jangka panjang (tidak mendesak sekarang)"],
            )
    if (
        scope.basis is not None
        and "threshold" in scope.spec
        and scope.limit is None
        and scope.category not in {"agriculture", "otherMetal"}
    ):
        conversion = scope.spec.get("price")
        price = price_observation(scope, conversion) if conversion else Decimal(1)
        if price is not None:
            unit = {"P34": "G_GOLD", "P35": "KG_PADDY"}.get(conversion, scope.unit)
            threshold = scope.parameter(scope.spec["threshold"], unit)
            if threshold is not None:
                scope.limit = threshold * price
                scope.operands["threshold_conversion"] = {
                    "quantity": str(threshold),
                    "unit": unit,
                    "price": str(price),
                }
    if scope.basis is not None and "rate" in scope.spec and scope.rate is None:
        base_rate = scope.parameter(scope.spec["rate"])
        if scope.category == "corporate" and scope.operands.get("corporate_calendar_basis") == "GREGORIAN":
            scope.rate = Decimal("0.02575")
            scope.operands["corporate_rate"] = "0.02575"
        else:
            scope.rate = base_rate
    if scope.limit is not None and scope.basis is not None:
        scope.operands["difference_from_threshold"] = str(scope.basis - scope.limit)
    if scope.operands.get("haul"):
        scope.steps.append(
            scope.trace.step(
                "TEMPORAL_EVALUATION",
                f"Evaluasi kalender {CALENDAR}: {scope.operands['haul']}",
                facts=scope.pointers + ["/context/period/calendar_dataset_id"],
                citations=[("S02", "Pasal 1 angka 7")],
                rule_ids=["BP-HAUL"],
            )
        )
    scope.steps.append(
        scope.trace.step(
            "POLICY_SELECTION",
            f"{scope.branch} · {scope.spec['basis']}",
            facts=scope.pointers,
            inputs=scope.steps,
            citations=scope.citations,
            rule_ids=[BASIS_POLICY_IDS[scope.spec["basis"]], "BP-PARAMETER"],
        )
    )
    if scope.basis is not None:
        compact_operands = {
            k: v
            for k, v in scope.operands.items()
            if k not in {"corporate_reconciliation", "excluded_components"}
        }
        agg_text = f"Basis {scope.basis} {scope.unit}. Operan: {compact_operands}"
        if len(agg_text) > 1800:
            agg_text = agg_text[:1797] + "..."
        scope.steps.append(
            scope.trace.step(
                "AGGREGATION",
                agg_text,
                facts=scope.pointers,
                inputs=scope.steps,
                parameters=scope.params,
                citations=scope.citations,
                rule_ids=["BP-GROUPING", BASIS_POLICY_IDS[scope.spec["basis"]]],
            )
        )
