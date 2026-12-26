"""Comprehensive executable acceptance suite: Master Case, counterfactuals, SK 15/2026 income, SWRL coverage, and AT03-AT64."""

from copy import deepcopy
from decimal import Decimal
import json

from fastapi.testclient import TestClient

from evaluation.fixtures_cases import (
    ACQUIRED,
    ASOF,
    CALENDAR,
    DATASET,
    END,
    EV,
    LAWFUL,
    PROFILE,
    ROOT,
    START,
    asset,
    base,
    cash,
    complete,
    current_price,
    date_period,
    fitrah,
    historical,
    logam,
    panen,
    penghasilan,
    person,
    quantity,
    right,
    rikaz,
    tambang,
    ternak,
    uang,
    usaha,
    valuation,
)
from zakat.api import APP
from zakat.reasoner import RULESET_VERSION, compare, evaluate
from zakat.registry import HIST_2025_PROFILE

EXTENDED = ROOT / "evaluation" / "extended"
CLIENT = TestClient(APP)


def unknown_history():
    return {
        "start": None,
        "end": None,
        "granularity": "UNKNOWN",
        "coverage_declared": "UNKNOWN",
        "observations": [],
        "ownership_events": [],
        "evidence_ids": [],
    }


def save_artifact(name, case, result):
    EXTENDED.mkdir(parents=True, exist_ok=True)
    (EXTENDED / f"{name}.json").write_text(
        json.dumps({"input": case, "result": result}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def master_case(
    *,
    bonus_status="EXPECTED",
    custody_separate=True,
    embedded_custody=False,
    gold_trade_purpose="RESALE",
    transfer_kind="INTERNAL_TRANSFER",
    transfer_event=True,
    duplicate_savings=False,
    savings_history_mode="UNKNOWN",
    second_owner=False,
    joint_gold=False,
    issuer_covered=False,
    gold_price="1500000",
):
    asof = "2026-12-14T15:00:00+07:00"
    period = date_period("2026-12-01T00:00:00+07:00", "2027-01-01T00:00:00+07:00", CALENDAR)
    c = base(person(), period=period, asof=asof)
    c["case_id"] = "master-competency-case"
    c["context"]["mode"] = "ACADEMIC"
    c["context"]["synthetic"] = False
    subj2_id = "subject-other"
    if second_owner:
        c["subjects"].append(person(subj2_id))
    c["evidence"] = [
        {
            "evidence_id": EV[0],
            "kind": "DOCUMENT_REFERENCE",
            "description": "Slip gaji, sertifikat emas, mutasi bank, dan laporan saham.",
            "source_id": "S02",
            "passage_id": None,
            "document_date": "2026-12-14T00:00:00+07:00",
            "issuer": "Dokumentasi Muzakki",
        }
    ]
    current_price(c, gold_price)
    c["market_observations"][0]["at"] = asof

    # 1. Salary Rp10,000,000 received 2026-12-14 + bonus Rp30,000,000 (expected vs received)
    salary_ev = {
        "event_id": "ev-salary-dec",
        "subject_id": "subject-example",
        "received_at": "2026-12-14T09:00:00+07:00",
        "kind": "SALARY",
        "amount_gross": cash("10000000"),
        "source_description": "Gaji bulanan Desember 2026",
        "source_facts": {**deepcopy(LAWFUL), "activity_description": "Karyawan tetap"},
        "digital_activity_description": None,
        "evidence_ids": EV,
        "receipt_status": "RECEIVED",
    }
    bonus_ev = {
        "event_id": "ev-bonus-dec",
        "subject_id": "subject-example",
        "received_at": "2026-12-28T09:00:00+07:00" if bonus_status == "EXPECTED" else "2026-12-14T10:00:00+07:00",
        "kind": "BONUS",
        "amount_gross": cash("30000000"),
        "source_description": "Bonus tahunan Rp30.000.000",
        "source_facts": {**deepcopy(LAWFUL), "activity_description": "Bonus tahunan"},
        "digital_activity_description": None,
        "evidence_ids": EV,
        "receipt_status": bonus_status,
    }
    income_events = [salary_ev, bonus_ev]

    # 2. Internal bank transfer (or external salary when testing counterfactual)
    if transfer_event:
        income_events.append(
            {
                "event_id": "ev-bank-transfer",
                "subject_id": "subject-example",
                "received_at": "2026-12-10T11:00:00+07:00",
                "kind": transfer_kind,
                "amount_gross": cash("25000000"),
                "source_description": "Pemindahan dana antar rekening pribadi",
                "source_facts": {
                    **deepcopy(LAWFUL),
                    "activity_description": "Transfer internal antar rekening pribadi"
                    if transfer_kind == "INTERNAL_TRANSFER"
                    else "Honor konsultasi eksternal",
                },
                "digital_activity_description": None,
                "evidence_ids": EV,
                "receipt_status": "RECEIVED",
            }
        )
    c["income_events"] = income_events

    # 3. Savings Rp150,000,000 (+ optional custody & history observations)
    savings = asset("asset-savings", "BANK_BALANCE", "170000000" if embedded_custody else "150000000", "IDR")
    savings["snapshot_at"] = asof
    savings["asset_label"] = "Tabungan utama (sebagian dari gaji)"
    if savings_history_mode == "UNKNOWN":
        savings["history"] = unknown_history()
    elif savings_history_mode == "ABOVE_NISAB":
        savings["history"] = {
            **historical("2025-12-01T00:00:00+07:00", asof),
            "granularity": "MONTHLY",
            "observations": [
                {"observation_id": "obs-bal-1", "at": "2025-12-10T00:00:00+07:00", "quantity": quantity("140000000", "IDR"), "price_record_ids": ["gold-price-observation"], "evidence_ids": EV},
                {"observation_id": "obs-bal-2", "at": "2026-06-10T00:00:00+07:00", "quantity": quantity("145000000", "IDR"), "price_record_ids": ["gold-price-observation"], "evidence_ids": EV},
                {"observation_id": "obs-bal-3", "at": asof, "quantity": quantity("150000000", "IDR"), "price_record_ids": ["gold-price-observation"], "evidence_ids": EV},
            ],
            "interval_minima": [],
        }
    elif savings_history_mode == "RESET_BELOW":
        savings["history"] = {
            **historical("2025-12-01T00:00:00+07:00", asof),
            "granularity": "MONTHLY",
            "observations": [
                {"observation_id": "obs-bal-1", "at": "2025-12-10T00:00:00+07:00", "quantity": quantity("140000000", "IDR"), "price_record_ids": ["gold-price-observation"], "evidence_ids": EV},
                {"observation_id": "obs-bal-2", "at": "2026-07-15T00:00:00+07:00", "quantity": quantity("80000000", "IDR"), "price_record_ids": ["gold-price-observation"], "evidence_ids": EV},
                {"observation_id": "obs-bal-3", "at": "2026-10-01T00:00:00+07:00", "quantity": quantity("150000000", "IDR"), "price_record_ids": ["gold-price-observation"], "evidence_ids": EV},
            ],
            "interval_minima": [],
        }
    # Controlled synthetic constant-price series. Each observation has its own
    # dated quote. Today's price alone is not historical evidence.
    for point in savings["history"].get("observations", []):
        reference = c["market_observations"][0]
        if point["at"] != reference["at"]:
            reference = dict(reference, at=point["at"], observation_id="price-" + point["observation_id"])
            c["market_observations"].append(reference)
        point["price_record_ids"] = [reference["observation_id"]]
    if embedded_custody:
        savings["custody_amount"] = cash("20000000")
    assets = [savings]
    mon_ids = ["asset-savings"]

    if custody_separate and not embedded_custody:
        cust = asset("asset-custody", "CASH", "20000000", "IDR")
        cust["snapshot_at"] = asof
        cust["owner"]["relationship"] = "CUSTODY"
        cust["asset_label"] = "Dana titipan milik pihak lain"
        assets.append(cust)

    if duplicate_savings:
        dup = deepcopy(savings)
        dup["asset_id"] = "asset-savings-dup"
        dup["snapshot_id"] = "snapshot-asset-savings-dup"
        assets.append(dup)
        mon_ids.append("asset-savings-dup")

    # 4. Gold 60g savings + Gold 40g resale/savings
    gold_save = asset("asset-gold-save", "GOLD", "60", "G_GOLD")
    gold_save["snapshot_at"] = asof
    gold_save["history"] = historical("2025-01-01T00:00:00+07:00", asof)
    if joint_gold:
        gold_save["owner"]["relationship"] = "JOINT"
        gold_save["owner"]["share_fraction"] = "0.5"

    gold_resale = asset(
        "asset-gold-resale",
        "GOLD",
        "40",
        "G_GOLD",
        subject=subj2_id if second_owner else "subject-example",
    )
    gold_resale["snapshot_at"] = asof
    gold_resale["purpose"] = gold_trade_purpose
    gold_resale["history"] = historical("2025-01-01T00:00:00+07:00", asof)
    gold_resale["metal"]["use_pattern"] = "RESALE" if gold_trade_purpose == "RESALE" else "STORED"
    assets.extend([gold_save, gold_resale])

    # 5. Long-term stock investments Rp50,000,000
    cov = {
        "declared": "TRUE" if issuer_covered else "FALSE",
        "subject_id": "subject-example",
        "asset_id": "asset-stock-lt",
        "period": deepcopy(period),
        "scope_description": "Zakat perusahaan emiten telah dikeluarkan" if issuer_covered else None,
        "evidence_ids": EV if issuer_covered else [],
    }
    sec = {
        "instrument_kind": "SHARE",
        "holding_intent": "LONG_TERM",
        "issuer_id": "issuer-1",
        "issuer_sector": "INDUSTRY",
        "sharia_evidence_ids": EV,
        "issuer_coverage": cov,
    }
    if issuer_covered:
        sec["net_profit"] = cash("140000000")
        sec["profit_definition"] = "Dividen dan laba bersih hak pemegang"
    stock = asset("asset-stock-lt", "SHARE", "1", "SHARE")
    stock["snapshot_at"] = asof
    stock["purpose"] = "LONG_TERM_INVESTMENT"
    stock["history"] = historical("2025-01-01T00:00:00+07:00", asof)
    stock["valuation"] = valuation("50000000", asof)
    stock["security"] = sec
    assets.append(stock)
    c["assets"] = assets

    links = [
        {
            "link_id": "link-sal-to-sav",
            "from_id": "ev-salary-dec",
            "to_id": "asset-savings",
            "kind": "FROM_INCOME",
            "at": "2026-12-14T09:00:00+07:00",
            "amount": cash("10000000"),
            "evidence_ids": EV,
        }
    ]
    if transfer_event and transfer_kind == "INTERNAL_TRANSFER":
        links.append(
            {
                "link_id": "link-internal-xfer",
                "from_id": "asset-savings",
                "to_id": "ev-bank-transfer",
                "kind": "INTERNAL_TRANSFER",
                "at": "2026-12-10T11:00:00+07:00",
                "amount": cash("25000000"),
                "evidence_ids": EV,
            }
        )
    if duplicate_savings:
        links.append(
            {
                "link_id": "link-dup-sav",
                "from_id": "asset-savings",
                "to_id": "asset-savings-dup",
                "kind": "SAME_ECONOMIC_ASSET",
                "at": asof,
                "amount": cash("150000000"),
                "evidence_ids": EV,
            }
        )
    c["event_links"] = links

    gold_members = ["asset-gold-save"]
    if gold_trade_purpose == "SAVING" and not second_owner:
        gold_members.append("asset-gold-resale")
    complete(c, "MON", mon_ids)
    complete(c, "MET", gold_members)
    if gold_trade_purpose == "SAVING" and second_owner:
        complete(c, "MET", ["asset-gold-resale"], owner=subj2_id)
    complete(c, "MON", ["asset-stock-lt"])
    for d in c["completeness_declarations"]:
        d["basis"] = "DOCUMENTED"
    return c


def run_income_regression():
    # 1. SK 15/2026: 2026-12-14 salary Rp10M -> Rp250,000 immediately
    c = penghasilan("10000000", 11)
    c["context"]["assessment_at"] = "2026-12-14T15:00:00+07:00"
    c["context"]["period"] = date_period("2026-12-01T00:00:00+07:00", "2027-01-01T00:00:00+07:00", CALENDAR)
    c["context"]["synthetic"] = False
    c["context"]["mode"] = "ACADEMIC"
    c["evidence"][0]["kind"] = "DOCUMENT_REFERENCE"
    c["income_events"][0]["received_at"] = "2026-12-14T09:00:00+07:00"
    c["completeness_declarations"][0]["period"] = deepcopy(c["context"]["period"])
    c["completeness_declarations"][0]["basis"] = "DOCUMENTED"
    r = evaluate(c)
    inc = [a for a in r["assessments"] if a["category_id"] == "income"][0]
    assert inc["decision_status"] == "ESTABLISHED", inc
    assert Decimal(inc["calculations"][0]["raw_result"]["value"]) == Decimal("250000"), inc["calculations"]
    save_artifact("INCOME_SK15_2026_MIDMONTH", c, r)

    # 2. Salary 10M + Bonus 30M received same month -> 40M -> 1,000,000, less 250,000 prior -> 750,000 payable
    c2 = deepcopy(c)
    c2["income_events"][0]["previously_accounted_zakat"] = cash("250000")
    bonus = deepcopy(c["income_events"][0])
    bonus["event_id"] = "bonus-dec"
    bonus["kind"] = "BONUS"
    bonus["amount_gross"] = cash("30000000")
    bonus["received_at"] = "2026-12-14T11:00:00+07:00"
    bonus["receipt_status"] = "RECEIVED"
    c2["income_events"].append(bonus)
    r2 = evaluate(c2)
    inc2 = [a for a in r2["assessments"] if a["category_id"] == "income"][0]
    assert inc2["decision_status"] == "ESTABLISHED"
    calc2 = inc2["calculations"][0]
    assert Decimal(calc2["basis"]["value"]) == Decimal("40000000")
    assert Decimal(calc2["raw_result"]["value"]) == Decimal("1000000")
    assert Decimal(calc2["previously_accounted"]["value"]) == Decimal("250000")
    assert Decimal(calc2["remaining_payable"]["value"]) == Decimal("750000")

    # 3. Historical SK 13/2025 explicit profile vs pre-effective SK 15/2026 (AT62) & boundary (AT63)
    c_hist = penghasilan("7500000", 11)
    c_hist["context"]["requested_profile_id"] = HIST_2025_PROFILE
    c_hist["context"]["assessment_at"] = "2025-11-30T10:00:00+07:00"
    c_hist["context"]["period"] = date_period("2025-11-01T00:00:00+07:00", "2025-12-01T00:00:00+07:00", CALENDAR)
    c_hist["income_events"][0]["received_at"] = "2025-11-15T09:00:00+07:00"
    c_hist["completeness_declarations"][0]["period"] = deepcopy(c_hist["context"]["period"])
    r_hist = evaluate(c_hist)
    assert r_hist["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert Decimal(r_hist["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("187500")

    c_jan = penghasilan("10000000", 1)
    r_jan = evaluate(c_jan)
    assert "INCOME_EFFECTIVE_PERIOD_REVIEW" in {i["code"] for i in r_jan["issues"]}
    save_artifact("AT62", c_jan, r_jan)

    c_cross = penghasilan("100000000", 3)
    c_cross["context"]["assessment_at"] = "2026-12-31T10:00:00+07:00"
    c_cross["context"]["period"] = date_period("2026-01-01T00:00:00+07:00", "2027-01-01T00:00:00+07:00", CALENDAR)
    c_cross["completeness_declarations"][0]["period"] = deepcopy(c_cross["context"]["period"])
    r_cross = evaluate(c_cross)
    assert "CROSS_VERSION_PERIOD_APPLICABILITY_UNRESOLVED" in {i["code"] for i in r_cross["issues"]}
    save_artifact("AT63", c_cross, r_cross)

    # AT40: one month below monthly nisab -> annual accumulation guidance, not exempt forever
    c_low = deepcopy(c)
    c_low["income_events"][0]["amount_gross"] = cash("5000000")
    r_low = evaluate(c_low)
    assert r_low["assessments"][0]["decision_status"] == "UNDETERMINED"
    assert "INCOME_PERIOD_REQUIRED" in {i["code"] for i in r_low["issues"]}
    assert r_low["follow_up_questions"]
    save_artifact("AT40", c_low, r_low)

    # AT41: digital income without calendar difficulty evidence
    c_dig = deepcopy(c)
    c_dig["income_events"][0]["kind"] = "DIGITAL_INCOME"
    r_dig = evaluate(c_dig)
    assert "SPECIAL_POLICY_CONDITION_MISSING" in {i["code"] for i in r_dig["issues"]}
    assert not r_dig["assessments"][0]["calculations"]
    save_artifact("AT41", c_dig, r_dig)
    print("PASS income regressions (SK 15/2026, SK 13/2025, AT40, AT41, AT62, AT63)")


def run_master_and_counterfactuals():
    base_case = master_case()
    r = evaluate(base_case)
    save_artifact("MASTER_CASE", base_case, r)

    by_member = {m: a for a in r["assessments"] for m in a["group_member_ids"]}
    assert by_member["ev-salary-dec"]["category_id"] == "income"
    assert by_member["ev-salary-dec"]["decision_status"] == "ESTABLISHED"
    assert Decimal(by_member["ev-salary-dec"]["calculations"][0]["raw_result"]["value"]) == Decimal("250000")
    assert by_member["asset-gold-save"]["category_id"] == "gold"
    assert Decimal(by_member["asset-gold-save"]["calculations"][0]["basis"]["value"]) == Decimal("60")
    assert by_member["asset-gold-save"]["decision_status"] == "NOT_ESTABLISHED"
    assert by_member["asset-gold-resale"]["category_id"] == "trade"
    assert "SEPARATE_SCOPE_REQUIRED" in by_member["asset-gold-resale"]["reason_codes"]
    assert by_member["asset-stock-lt"]["category_policy_id"] == "policy_SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE_securities_v1"
    assert "SHARE_METHOD_REVIEW" in by_member["asset-stock-lt"]["reason_codes"]
    assert by_member["asset-custody"]["decision_status"] == "NOT_ESTABLISHED"
    witnessed = {s["witness"]["rule_id"] for s in r["reasoning_steps"] if s["kind"] == "SWRL_SUPPORT_WITNESS"}
    assert {"SW_CUSTODY_OWNERSHIP_FAIL", "SW_MET_RESALE_TO_TRADE", "SW_SHARE_LONGTERM_METHOD", "SW_INTERNAL_TRANSFER_EXCLUDED"} <= witnessed, witnessed
    rels = {rel["kind"] for rel in r["asset_relationships"]}
    assert {"EXPECTED_INCOME_EXCLUDED", "CUSTODY_EXCLUSION", "PURPOSE_SPLIT_GOLD_VS_TRADE", "INTERNAL_TRANSFER_NON_INCOME", "FROM_INCOME_PROVENANCE"} <= rels, rels

    # CF1: Bonus received vs expected
    r_cf1 = evaluate(master_case(bonus_status="RECEIVED"))
    by_cf1 = {m: a for a in r_cf1["assessments"] for m in a["group_member_ids"]}
    assert Decimal(by_cf1["ev-salary-dec"]["calculations"][0]["raw_result"]["value"]) == Decimal("1000000")
    assert by_cf1["asset-gold-save"]["decision_status"] == "NOT_ESTABLISHED"
    assert compare(r, r_cf1)

    # CF2: Custody inside savings (170M total w/ 20M custody -> 150M net)
    r_cf2 = evaluate(master_case(custody_separate=False, embedded_custody=True, savings_history_mode="ABOVE_NISAB"))
    by_cf2 = {m: a for a in r_cf2["assessments"] for m in a["group_member_ids"]}
    assert Decimal(by_cf2["asset-savings"]["calculations"][0]["basis"]["value"]) == Decimal("150000000")
    assert Decimal(by_cf2["asset-savings"]["calculations"][0]["raw_result"]["value"]) == Decimal("3750000")
    assert any(rel["kind"] == "EMBEDDED_CUSTODY_DEDUCTION" for rel in r_cf2["asset_relationships"])

    # CF3: Gold 40g changed to SAVING -> merges with 60g to 100g -> ESTABLISHED 2.5g!
    r_cf3 = evaluate(master_case(gold_trade_purpose="SAVING"))
    by_cf3 = {m: a for a in r_cf3["assessments"] for m in a["group_member_ids"]}
    assert by_cf3["asset-gold-save"]["decision_status"] == "ESTABLISHED"
    assert Decimal(by_cf3["asset-gold-save"]["calculations"][0]["raw_result"]["value"]) == Decimal("2.5")

    # CF4: Internal transfer changed to external SALARY -> income rises!
    r_cf4 = evaluate(master_case(transfer_kind="SALARY"))
    by_cf4 = {m: a for a in r_cf4["assessments"] for m in a["group_member_ids"]}
    assert Decimal(by_cf4["ev-salary-dec"]["calculations"][0]["basis"]["value"]) == Decimal("35000000")
    assert Decimal(by_cf4["ev-salary-dec"]["calculations"][0]["raw_result"]["value"]) == Decimal("875000")

    # CF5: Duplicate asset -> ECONOMIC_ASSET_OVERLAP + blocked totals
    r_cf5 = evaluate(master_case(duplicate_savings=True))
    assert "ECONOMIC_ASSET_OVERLAP" in {i["code"] for i in r_cf5["issues"]}
    assert not r_cf5["totals"]

    # CF6: Savings above nisab all year vs resetting below 85g*1.5M (AT26)
    cf6_ok = evaluate(master_case(savings_history_mode="ABOVE_NISAB"))
    cf6_reset_case = master_case(savings_history_mode="RESET_BELOW")
    cf6_reset = evaluate(cf6_reset_case)
    sav_ok = [a for a in cf6_ok["assessments"] if "asset-savings" in a["group_member_ids"]][0]
    sav_reset = [a for a in cf6_reset["assessments"] if "asset-savings" in a["group_member_ids"]][0]
    assert sav_ok["decision_status"] == "ESTABLISHED"
    assert sav_reset["decision_status"] == "NOT_ESTABLISHED"
    save_artifact("AT26", cf6_reset_case, cf6_reset)

    # CF7: Different owners for gold-resale (when SAVING)
    cf7 = evaluate(master_case(gold_trade_purpose="SAVING", second_owner=True))
    gold_scopes_cf7 = [a for a in cf7["assessments"] if a["category_id"] == "gold"]
    assert len(gold_scopes_cf7) == 2 and all(a["decision_status"] == "NOT_ESTABLISHED" for a in gold_scopes_cf7)

    # CF8: Joint ownership on >=85g gold (100g total -> UNDETERMINED, not attributed as full individual zakat)
    cf8 = evaluate(master_case(gold_trade_purpose="SAVING", joint_gold=True))
    g_cf8 = [a for a in cf8["assessments"] if "asset-gold-save" in a["group_member_ids"]][0]
    assert g_cf8["decision_status"] == "UNDETERMINED" and not g_cf8["calculations"]

    # CF9: Long-term stock issuer covered vs not covered
    cf9 = evaluate(master_case(issuer_covered=True))
    s_cf9 = [a for a in cf9["assessments"] if "asset-stock-lt" in a["group_member_ids"]][0]
    assert s_cf9["coverage_status"] == "CONFIRMED_SAME_OBLIGATION"

    # CF10: Gold price sensitivity 1.5M -> 2.0M pushes 150M savings below 170M nisab!
    cf10_hi = evaluate(master_case(savings_history_mode="ABOVE_NISAB", gold_price="2000000"))
    sav_hi = [a for a in cf10_hi["assessments"] if "asset-savings" in a["group_member_ids"]][0]
    assert sav_hi["decision_status"] == "NOT_ESTABLISHED"
    cmp10 = compare(cf6_ok, cf10_hi, comparison_kind="PARAMETER_SENSITIVITY")
    assert any("sensitivitas parameter" in c["change_summary"].lower() for c in cmp10)
    assert any(c.get("delta") and Decimal(c["delta"]["value"]) < 0 for c in cmp10)
    print("PASS Master Case + all 10 counterfactuals")


def run_at_acceptance():
    passed = []

    # AT03: gold RESALE -> trade
    c3 = base()
    g_resale = asset("a-resale", "GOLD", "100", "G_GOLD")
    g_resale["purpose"] = "RESALE"
    g_resale["metal"]["use_pattern"] = "RESALE"
    c3["assets"] = [g_resale]
    r3 = evaluate(c3)
    assert r3["classifications"][0]["selected_category_id"] == "trade"
    save_artifact("AT03", c3, r3); passed.append("AT03")

    # AT04: gold haul unknown vs notMet
    c4_unk = logam("100", "GOLD", "G_GOLD")
    c4_unk["assets"][0]["history"] = unknown_history()
    r4_unk = evaluate(c4_unk)
    assert r4_unk["assessments"][0]["decision_status"] == "UNDETERMINED" and r4_unk["assessments"][0]["input_status"] == "INCOMPLETE"
    save_artifact("AT04", c4_unk, r4_unk); passed.append("AT04")

    # AT11: conflicting duplicate (neither value wins; conflict blocks totals and scopes)
    c11 = logam("85", "GOLD", "G_GOLD")
    dup = deepcopy(c11["assets"][0])
    dup["quantity"] = quantity("200", "G_GOLD")
    c11["assets"].append(dup)
    r11 = evaluate(c11)
    assert "CONFLICT" in {i["code"] for i in r11["issues"]} and not r11["totals"]
    assert all(a["decision_status"] == "UNDETERMINED" and not a["calculations"] for a in r11["assessments"])
    save_artifact("AT11", c11, r11); passed.append("AT11")

    # AT14 / AT15: fitrah period & jurisdiction guards
    c14 = fitrah("IDR", "16")
    c14["context"]["assessment_at"] = "2027-03-01T10:00:00+07:00"
    c14["context"]["period"] = date_period("2027-02-28T00:00:00+07:00", "2027-03-02T00:00:00+07:00", CALENDAR)
    c14["fitrah_requests"][0]["local_cutoff_at"] = "2027-02-28T18:00:00+07:00"
    r14 = evaluate(c14)
    assert "PARAMETER_OUT_OF_PERIOD" in {i["code"] for i in r14["issues"]} and r14["assessments"][0]["readiness"] == "REVIEW_REQUIRED"
    save_artifact("AT14", c14, r14); passed.append("AT14")

    c15 = fitrah("IDR", "16")
    c15["context"]["institution_scope_id"] = "ID-JB-A"
    c15["fitrah_requests"][0]["local_tariff_record_id"] = "LOCAL-ID-JK"
    r15 = evaluate(c15)
    assert "PARAMETER_OUT_OF_SCOPE" in {i["code"] for i in r15["issues"]} and not r15["assessments"][0]["calculations"]
    save_artifact("AT15", c15, r15); passed.append("AT15")

    # AT17: superseded livestock table
    c17 = ternak(40, "GOAT")
    c17["herds"][0]["policy_table_version"] = "PMA52-2014-original"
    r17 = evaluate(c17)
    assert "SUPERSEDED_SOURCE" in {i["code"] for i in r17["issues"]} and not r17["assessments"][0]["calculations"]
    save_artifact("AT17", c17, r17); passed.append("AT17")

    # AT18: industrial services policy independence
    c18 = usaha("BUSINESS_SERVICE", "100000000", "10000000")
    r18 = evaluate(c18)
    assert r18["assessments"][0]["category_id"] == "industrialService"
    save_artifact("AT18", c18, r18); passed.append("AT18")

    # AT19: conflicting active price observations
    c19 = uang("100000000", "90000000")
    current_price(c19, "1100000")
    c19["market_observations"][1]["observation_id"] = "gold-price-observation-2"
    r19 = evaluate(c19)
    assert "CONFLICT" in {i["code"] for i in r19["issues"]} and not r19["assessments"][0]["calculations"]
    save_artifact("AT19", c19, r19); passed.append("AT19")

    # AT21: fitrah partial surplus
    c21 = fitrah("KG_FOOD", "15")
    c21["fitrah_requests"][0]["persons"].extend([
        {**deepcopy(c21["fitrah_requests"][0]["persons"][0]), "person_id": "p2", "relationship_to_supporter": "CHILD", "financial_independence": "FALSE", "support_observations": EV},
        {**deepcopy(c21["fitrah_requests"][0]["persons"][0]), "person_id": "p3", "relationship_to_supporter": "CHILD", "financial_independence": "FALSE", "support_observations": EV},
    ])
    c21["fitrah_requests"][0]["available_resources"] = cash("150000")
    c21["fitrah_requests"][0]["essential_needs"] = cash("100000")
    c21["fitrah_requests"][0]["available_staple"] = quantity("14", "KG_FOOD")
    c21["fitrah_requests"][0]["necessary_staple"] = quantity("10", "KG_FOOD")
    r21 = evaluate(c21)
    assert not r21["assessments"][0]["calculations"] and "FITRAH_PARTIAL_SURPLUS" in {i["code"] for i in r21["issues"]}
    save_artifact("AT21", c21, r21); passed.append("AT21")

    # AT24: pledged gold + free gold = 90g
    c24 = logam("50", "GOLD", "G_GOLD")
    pledged = asset("a-pledged", "GOLD", "40", "G_GOLD")
    pledged["owner"]["control_restricted"] = "TRUE"
    pledged["pledge"] = {"state": "PLEDGED", "sharia_contract_declared": "TRUE", "holder_subject_id": None, "ownership_retained": "TRUE", "evidence_ids": EV}
    c24["assets"].append(pledged)
    c24["completeness_declarations"][0]["member_entity_ids"] = ["metal-example", "a-pledged"]
    r24 = evaluate(c24)
    assert Decimal(r24["assessments"][0]["calculations"][0]["basis"]["value"]) == Decimal("90")
    save_artifact("AT24", c24, r24); passed.append("AT24")

    # AT27: personal debt not auto-subtracted
    c27 = uang("100000000", "90000000")
    c27["personal_debts"] = [{"subject_id": "subject-example", "debts": {"declaration": "LISTED", "items": [{"debt_id": "d1", "kind": "PERSONAL", "amount": cash("30000000"), "due_at": END, "evidence_ids": EV}]}}]
    r27 = evaluate(c27)
    assert r27["assessments"][0]["readiness"] == "REVIEW_REQUIRED"
    if r27["assessments"][0]["calculations"]:
        assert Decimal(r27["assessments"][0]["calculations"][0]["basis"]["value"]) != Decimal("70000000")
    save_artifact("AT27", c27, r27); passed.append("AT27")

    # AT30: STATEMENT_MODE_CONFLICT HTTP 422
    c30 = usaha("TRADE", "170000000", "10000000")
    c30["statements"][0]["components"] = [{"component_id": "cmp-1", "asset_id": None, "kind": "INVENTORY", "amount": cash("100000000"), "valuation_at": ASOF, "collectability": "NOT_APPLICABLE"}]
    res30 = CLIENT.post("/v1/cases", json=c30)
    assert res30.status_code == 422 and "STATEMENT_MODE_CONFLICT" in str(res30.json())
    save_artifact("AT30", c30, {"http_status": res30.status_code, "detail": res30.json()}); passed.append("AT30")

    # AT32: DISPUTED receivable
    c32 = usaha("TRADE", "100000000", "10000000")
    c32["statements"][0]["mode"] = "COMPONENTS"
    c32["statements"][0]["current_asset_total"] = None
    c32["statements"][0]["components"] = [{"component_id": "c1", "asset_id": None, "kind": "RECEIVABLE", "amount": cash("50000000"), "valuation_at": ASOF, "collectability": "DISPUTED"}]
    r32 = evaluate(c32)
    assert r32["assessments"][0]["readiness"] == "REVIEW_REQUIRED" and r32["assessments"][0]["decision_status"] == "UNDETERMINED"
    save_artifact("AT32", c32, r32); passed.append("AT32")

    # AT36: livestock >120 cattle held
    c36 = ternak(120, "CATTLE")
    r36 = evaluate(c36)
    assert "LIVESTOCK_SCHEDULE_REVIEW" in {i["code"] for i in r36["issues"]} and not r36["assessments"][0]["calculations"]
    save_artifact("AT36", c36, r36); passed.append("AT36")

    # AT39: mixed industrial segments
    c39 = usaha("MIXED", "100000000", "10000000")
    r39 = evaluate(c39)
    assert "SEGMENT_ALLOCATION_MISSING" in {i["code"] for i in r39["issues"]}
    save_artifact("AT39", c39, r39); passed.append("AT39")

    # AT42 & AT43: heritage suspect & modern lost item
    c42 = rikaz("10000000")
    c42["found_objects"][0]["heritage_suspected"] = "TRUE"
    r42 = evaluate(c42)
    assert r42["classifications"][0]["disposition"] == "heritage_suspect"
    save_artifact("AT42", c42, r42); passed.append("AT42")

    c43 = rikaz("10000000")
    c43["found_objects"][0]["context"] = "MODERN_LOST_ITEM"
    c43["found_objects"][0]["legal_right_status"] = "UNKNOWN"
    c43["found_objects"][0]["legal_right_evidence_ids"] = []
    r43 = evaluate(c43)
    assert r43["classifications"][0]["disposition"] == "luqatah_candidate" and not r43["assessments"]
    save_artifact("AT43", c43, r43); passed.append("AT43")

    # AT44: FROM_INCOME overlap warning, distinct assessments
    r44_case = master_case()
    r44 = evaluate(r44_case)
    assert "INCOME_ASSET_OVERLAP_REVIEW" in {i["code"] for i in r44["issues"]} and not r44["totals"]
    save_artifact("AT44", r44_case, r44); passed.append("AT44")

    # AT45: incompatible units comparison (fitrah KG_FOOD vs L_FOOD on same household)
    c45_kg = fitrah("KG_FOOD", "16")
    c45_ltr = fitrah("L_FOOD", "16")
    c45_ltr["fitrah_requests"][0]["available_staple"] = quantity("16", "L_FOOD")
    c45_ltr["fitrah_requests"][0]["necessary_staple"] = quantity("10", "L_FOOD")
    r_paddy = evaluate(panen("653", "PAID_ONLY"))
    cmp45 = compare(evaluate(c45_kg), evaluate(c45_ltr))
    assert not cmp45[0]["comparable"] and "INCOMPARABLE_UNITS" in cmp45[0]["reason_codes"] and cmp45[0]["delta"] is None
    save_artifact("AT45", {"kg": c45_kg, "liter": c45_ltr}, {"comparisons": cmp45}); passed.append("AT45")

    # AT47: sensitivity preserves baseline immutably
    c47_base = uang("100000000", "90000000")
    c47_alt = deepcopy(c47_base)
    c47_alt["market_observations"][0]["value"] = "2000000"
    c47_alt["market_interval_observations"][0]["maximum_gold_price"] = "2000000"
    cmp47 = compare(evaluate(c47_base), evaluate(c47_alt), comparison_kind="PARAMETER_SENSITIVITY")
    assert cmp47[0]["baseline_statement"] != cmp47[0]["alternative_statement"]
    assert Decimal(cmp47[0]["delta"]["value"]) == Decimal("-2500000")
    save_artifact("AT47", c47_base, {"comparisons": cmp47}); passed.append("AT47")

    # AT48: trace completeness & witness verification
    for s in r_paddy["reasoning_steps"]:
        assert s.get("rule_ids") or s.get("axiom_ids"), s
        assert s.get("input_fact_pointers") or s.get("input_step_ids"), s
        if s["kind"] == "SWRL_SUPPORT_WITNESS":
            assert s["rule_ids"] and s["witness"]["rule_id"] and s["witness"]["antecedent_fact_ids"]
    save_artifact("AT48", panen("653", "PAID_ONLY"), r_paddy); passed.append("AT48")

    # AT50: immutable ruleset & versioned replay
    assert r_paddy["ontology_version"] and r_paddy["ruleset_version"] == RULESET_VERSION
    save_artifact("AT50", {"version": RULESET_VERSION}, {"ruleset_version": r_paddy["ruleset_version"], "ontology_version": r_paddy["ontology_version"]}); passed.append("AT50")

    # AT55: partial established subtotal alongside incomplete scope
    c55 = deepcopy(panen("653", "PAID_ONLY"))
    s55 = c55["subjects"][0]["subject_id"]
    ev55 = [c55["evidence"][0]["evidence_id"]]
    sec_a = asset("a-sec", "SHARE", "1", "SHARE", subject=s55)
    sec_a["snapshot_at"] = c55["context"]["assessment_at"]
    sec_a["purpose"] = "RESALE"
    sec_a["evidence_ids"] = ev55
    sec_a["source_facts"]["evidence_ids"] = ev55
    sec_a["security"] = {"instrument_kind": "SHARE", "holding_intent": "TRADING", "issuer_id": "issuer-1", "issuer_sector": "UNKNOWN", "sharia_evidence_ids": ev55, "issuer_coverage": {"declared": "UNKNOWN", "subject_id": None, "asset_id": None, "period": None, "scope_description": None, "evidence_ids": []}}
    c55["assets"] = [sec_a]
    c55["evidence"].append({"evidence_id": EV[0], "kind": "TEST_FIXTURE", "description": "Fixture", "source_id": "S02", "passage_id": None, "document_date": None, "issuer": None})
    r55 = evaluate(c55)
    assert r55["totals"] and r55["totals"][0]["kind"] == "KNOWN_SUBTOTAL"
    save_artifact("AT55", c55, r55); passed.append("AT55")

    # AT61: interval gap
    c61 = uang("100000000", "90000000")
    int0 = deepcopy(c61["assets"][0]["history"]["interval_minima"][0])
    int1 = deepcopy(int0)
    int0["to"] = "2026-06-01T00:00:00+07:00"
    int1["interval_id"] = "balance-interval-2"
    int1["from"] = "2026-07-01T00:00:00+07:00"
    c61["assets"][0]["history"]["interval_minima"] = [int0, int1]
    r61 = evaluate(c61)
    assert "HISTORY_COVERAGE_GAP" in {i["code"] for i in r61["issues"]}
    save_artifact("AT61", c61, r61); passed.append("AT61")

    # AT64: 10g gold complete group short-circuits to NOT_ESTABLISHED even w/o haul
    c64 = logam("10", "GOLD", "G_GOLD")
    c64["assets"][0]["history"] = unknown_history()
    r64 = evaluate(c64)
    assert r64["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"
    save_artifact("AT64", c64, r64); passed.append("AT64")

    # Remaining SWRL rules & domain cases: SW_R018_OTHER, SW_R040, SW_R047, P41 conversion
    c_om = logam("1", "OTHER_PRECIOUS_METAL", "RATIO")
    c_om["assets"][0]["valuation"] = valuation("100000000")
    c_om["assets"][0]["metal"] = {"purity_fraction": "1", "use_pattern": "STORED", "certificate_evidence_ids": EV}
    current_price(c_om)
    r_om = evaluate(c_om)
    assert "SW_R018_OTHER" in {s["witness"]["rule_id"] for s in r_om["reasoning_steps"] if s["kind"] == "SWRL_SUPPORT_WITNESS"}
    save_artifact("OTHER_METAL", c_om, r_om)

    c_liv_trd = ternak(40, "GOAT")
    c_liv_trd["herds"][0]["husbandry"] = "STALL_FED"
    c_liv_trd["herds"][0]["purpose"] = "RESALE"
    r_liv_trd = evaluate(c_liv_trd)
    assert "SW_R040" in {s["witness"]["rule_id"] for s in r_liv_trd["reasoning_steps"] if s["kind"] == "SWRL_SUPPORT_WITNESS"}
    save_artifact("LIVESTOCK_TRADE", c_liv_trd, r_liv_trd)

    c_min = tambang("100000000")
    r_min = evaluate(c_min)
    assert r_min["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert "SW_R047" in {s["witness"]["rule_id"] for s in r_min["reasoning_steps"] if s["kind"] == "SWRL_SUPPORT_WITNESS"}
    save_artifact("MINING_GOLD", c_min, r_min)

    c_p41 = panen("1000", "NATURAL_ONLY")
    p41_ev = [c_p41["evidence"][0]["evidence_id"]]
    c_p41["harvests"][0]["commodity"] = "RICE"
    c_p41["harvests"][0]["quantity"] = quantity("1000", "KG_FOOD")
    c_p41["harvests"][0]["conversion_record_id"] = "conv-rice"
    c_p41["conversion_records"] = [{
        "conversion_record_id": "conv-rice",
        "source_commodity": "RICE",
        "source_unit": "KG_FOOD",
        "target_unit": "KG_PADDY",
        "factor": "1.5",
        "valid_from": "2026-01-01T00:00:00+07:00",
        "valid_to": "2027-01-01T00:00:00+07:00",
        "evidence_ids": p41_ev,
    }]
    r_p41 = evaluate(c_p41)
    assert r_p41["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert Decimal(r_p41["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("150")
    save_artifact("AGR_P41_CONVERSION", c_p41, r_p41)

    for tid in ("AT26", "AT40", "AT41", "AT62", "AT63"):
        passed.append(tid)

    # Preserve existing extended PASSes from test_overlap/test_extended if already recorded
    existing = []
    if (EXTENDED / "report.json").exists():
        existing = json.loads((EXTENDED / "report.json").read_text(encoding="utf-8")).get("PASS", [])
    passed_set = sorted(set(existing) | set(passed))
    (EXTENDED / "report.json").write_text(
        json.dumps({"PASS": passed_set}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"PASS extended acceptance ({len(passed_set)} AT ids): {passed_set}")


def main():
    run_income_regression()
    run_master_and_counterfactuals()
    run_at_acceptance()
    print("PASS MASTER AND ACCEPTANCE SUITE")


if __name__ == "__main__":
    main()
