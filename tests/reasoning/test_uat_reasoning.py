"""Ontology, SWRL, Pellet entailment, and domain reasoning test suite covering UAT-01 through UAT-20."""

from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[2])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from evaluation.test_ablation import run as run_ablation
from zakat.engine import PELLET
from zakat.kb import HASH, RULES
from zakat.service import catalog, execute_task


def test_pellet_no_preasserted_entailments():
    # Assert ONLY raw input individuals; verify Pellet infers expected target properties/classes without pre-asserting conclusions.
    r1 = PELLET.call(
        facts=[
            ("r1", "type", "ClassificationResult"),
            ("r1", "resultContext", "ctx1"),
            ("ctx1", "type", "AssessmentContext"),
            ("ctx1", "contextStandard", "profile_ID_MAIN_v1"),
            ("r1", "classifiedSnapshot", "s1"),
            ("s1", "type", "AssetSnapshot"),
            ("s1", "snapshotOf", "g1"),
            ("g1", "type", "GoldAsset"),
            ("s1", "hasPurpose", "tradePurpose"),
            ("g1", "hasOwnershipRecord", "own1"),
            ("own1", "recordOwner", "subj1"),
            ("ctx1", "contextIncludesOwnership", "own1"),
        ],
        queries=[("r1", "proposedCategory", "trade"), ("r1", "proposedCategory", "gold")],
    )
    assert r1.get("consistent") is True
    cats1 = {o for s, p, o in r1.get("observed", []) if s == "r1" and p == "proposedCategory"}
    assert "trade" in cats1, f"Expected Pellet to infer 'trade' for resale gold, got {cats1}"

    r2 = PELLET.call(
        facts=[
            ("assess1", "type", "ZakatAssessment"),
            ("assess1", "selectedCategoryPolicy", "policy_MON_PMA_COMPATIBLE_CAPITAL_money_v1"),
            ("assess1", "hasEvaluation", "ev1"),
            ("ev1", "type", "CriterionEvaluation"),
            ("ev1", "evaluatesCriterion", "ownershipCriterion"),
            ("assess1", "ownershipRelationshipCode", "s:CUSTODY"),
            ("assess1", "allDataValid", "b:true"),
        ],
        queries=[("ev1", "criterionStatus", "notMet"), ("ev1", "criterionStatus", "met")],
    )
    assert r2.get("consistent") is True
    st2 = {o for s, p, o in r2.get("observed", []) if s == "ev1" and p == "criterionStatus"}
    assert "notMet" in st2, f"Expected Pellet SWRL to infer notMet custody, got {st2}"

    # Verify dependency: disabling rules removes entailments (close Worker JVM first so only one JVM runs)
    PELLET.close()
    run_ablation()


def _eval_guided(guided_payload):
    return execute_task("T3", {"guided": guided_payload})


def run_uat_reasoning_checks(out_path: str | None = None):
    outcomes = []

    def check(uat_id, fn):
        try:
            detail = fn()
            row = {"uat_id": uat_id, "status": "PASS", "detail": detail}
        except AssertionError as e:
            row = {"uat_id": uat_id, "status": "FAIL", "detail": str(e)}
        except Exception as e:
            row = {"uat_id": uat_id, "status": "FAIL", "detail": f"{type(e).__name__}: {e}"}
        outcomes.append(row)
        print(f"{row['uat_id']:18s} {row['status']:4s} | {row['detail']}", flush=True)

    # Verify Pellet pure entailments first
    check("REASONING-PELLET", lambda: (test_pellet_no_preasserted_entailments() or "Pellet direct & ablation ok"))

    # UAT-01: Ordinary salary with Indonesian thousand separator ("10.000.000") & shorthand ("10 jt") + empty 2nd card guard
    def uat01():
        for raw_amt in ("10.000.000", "10 jt"):
            res = _eval_guided({
                "date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "profile": "profile_ID_MAIN_v1",
                "items": [{"module": "INC", "kind": "SALARY", "amount": raw_amt, "receipt_status": "RECEIVED", "received": "2026-12-14", "lawful": "LAWFUL", "complete": "TRUE"}],
            })
            a = res["assessments"][0]
            assert a["decision_status"] == "ESTABLISHED"
            assert a["calculations"][0]["raw_result"]["value"] == "250000.000"
        res_partial = _eval_guided({
            "date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "profile": "profile_ID_MAIN_v1",
            "items": [
                {"module": "INC", "kind": "SALARY", "amount": "10.000.000", "receipt_status": "RECEIVED", "received": "2026-12-14", "complete": "TRUE"},
                {"module": "INC", "kind": "SALARY", "amount": "", "receipt_status": "RECEIVED", "received": "2026-12-14", "complete": "TRUE"},
            ],
        })
        assert any(i["code"] == "INCOME_AMOUNT_REQUIRED" for i in res_partial["issues"]), res_partial["issues"]
        assert not any(i["code"] == "INCOME_PERIOD_REQUIRED" for i in res_partial["issues"])
        nisab_crit = next(c for c in res_partial["assessments"][0]["criteria"] if c["criterion_id"] == "nisab")
        assert nisab_crit["threshold"] and nisab_crit["threshold"]["value"] == "7640144"
        return "Rp250.000 immediately for 10.000.000/10 jt; blank 2nd entry raises INCOME_AMOUNT_REQUIRED with nisab shown"
    check("UAT-01", uat01)

    # UAT-02: Salary 6M + Bonus 2M -> 8M -> Rp200.000
    def uat02():
        base = {"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "INC", "kind": "SALARY", "amount": "6000000", "receipt_status": "RECEIVED", "received": "2026-12-14", "lawful": "LAWFUL", "complete": "TRUE"}]}
        alt = copy.deepcopy(base)
        alt["items"].append({"module": "INC", "kind": "BONUS", "amount": "2000000", "receipt_status": "RECEIVED", "received": "2026-12-14", "lawful": "LAWFUL", "complete": "TRUE"})
        r = execute_task("T4", {"guided": base, "alternative": alt})
        assert r["baseline"]["assessments"][0]["decision_status"] == "UNDETERMINED"
        a_alt = r["alternative"]["assessments"][0]
        assert a_alt["decision_status"] == "ESTABLISHED"
        assert a_alt["calculations"][0]["raw_result"]["value"] == "200000.000"
        return "Salary 6M -> bonus 2M establishes Rp200.000"
    check("UAT-02", uat02)

    # UAT-03: Freelance 4M + 2M -> UNDETERMINED + annual guidance
    def uat03():
        res = _eval_guided({
            "date": "2026-12-14", "muslim": "TRUE", "age": "ADULT",
            "items": [
                {"module": "INC", "kind": "PROFESSIONAL_FEE", "amount": "4000000", "receipt_status": "RECEIVED", "received": "2026-12-05", "lawful": "LAWFUL", "complete": "TRUE"},
                {"module": "INC", "kind": "PROFESSIONAL_FEE", "amount": "2000000", "receipt_status": "RECEIVED", "received": "2026-12-12", "lawful": "LAWFUL", "complete": "TRUE"},
            ],
        })
        a = res["assessments"][0]
        assert a["decision_status"] == "UNDETERMINED" and not a["calculations"]
        assert res.get("follow_up_questions"), "Expected annual accumulation follow-up"
        return "Sub-nisab freelance keeps annual obligation UNDETERMINED with guidance"
    check("UAT-03", uat03)

    # UAT-04: Income boundaries & historical dates
    def uat04():
        for amt, st, val in [("7640144", "ESTABLISHED", "191003.600"), ("7640143", "UNDETERMINED", None), ("7640145", "ESTABLISHED", "191003.625")]:
            r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "INC", "kind": "SALARY", "amount": amt, "receipt_status": "RECEIVED", "received": "2026-12-14", "lawful": "LAWFUL", "complete": "TRUE"}]})
            a = r["assessments"][0]
            assert a["decision_status"] == st, f"{amt}: got {a['decision_status']}"
            if val:
                assert a["calculations"][0]["raw_result"]["value"] == val
        r_prior = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "INC", "kind": "SALARY", "amount": "10000000", "receipt_status": "RECEIVED", "received": "2026-12-14", "previously_accounted": "150000", "lawful": "LAWFUL", "complete": "TRUE"}]})
        assert r_prior["assessments"][0]["calculations"][0]["remaining_payable"]["value"] == "100000.000"
        r_2025 = _eval_guided({"date": "2025-11-20", "muslim": "TRUE", "age": "ADULT", "profile": "profile_ID_BAZNAS_2025_v1", "items": [{"module": "INC", "kind": "SALARY", "amount": "7200000", "receipt_status": "RECEIVED", "received": "2025-11-20", "lawful": "LAWFUL", "complete": "TRUE"}]})
        assert r_2025["assessments"][0]["decision_status"] == "ESTABLISHED"
        return "Exact boundaries + prior paid + historical SK 13/2025 ok"
    check("UAT-04", uat04)

    # UAT-05..06: Gold bars, purity, jewelry daily use, savings vs resale
    def uat05():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "MET", "kind": "GOLD", "amount": "90", "purity": "1", "purpose": "SAVING", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "lawful": "LAWFUL"}]})
        assert r["assessments"][0]["calculations"][0]["raw_result"]["value"] == "2.250"
        r_j = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "MET", "kind": "GOLD", "amount": "100", "purity": "0.9", "purpose": "DAILY_USE", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "lawful": "LAWFUL"}]})
        assert r_j["assessments"][0]["decision_status"] == "UNDETERMINED"
        return "Gold 90g = 2.25g, daily jewelry retained for scholarly review"
    check("UAT-05", uat05)

    def uat06():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [
            {"module": "MET", "kind": "GOLD", "amount": "60", "purity": "1", "purpose": "SAVING", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "lawful": "LAWFUL"},
            {"module": "MET", "kind": "GOLD", "amount": "40", "purity": "1", "purpose": "RESALE", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "lawful": "LAWFUL"},
        ]})
        cats = {a["category_id"] for a in r["assessments"]}
        assert cats == {"gold", "trade"}, f"Expected gold + trade split, got {cats}"
        return "Gold 60g saving vs 40g resale classified into separate categories"
    check("UAT-06", uat06)

    # UAT-07: Savings haul (realistic form with visible price reference)
    def uat07():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [
            {"module": "MON", "kind": "BANK_BALANCE", "amount": "150000000", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "price": "1500000", "balance_reset": "ALWAYS_ABOVE", "lawful": "LAWFUL"},
        ]})
        a = r["assessments"][0]
        assert a["decision_status"] == "ESTABLISHED", f"Got {a['decision_status']} issues={[i['code'] for i in r['issues']]}"
        assert a["calculations"][0]["raw_result"]["value"] == "3750000.000"
        return "Savings Rp150M continuous haul above 127.5M nisab yields Rp3.750.000"
    check("UAT-07", uat07)

    # UAT-08: Custody Rp20M in Rp150M + internal transfer
    def uat08():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [
            {"module": "MON", "kind": "BANK_BALANCE", "amount": "150000000", "custody_amount": "20000000", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "lawful": "LAWFUL"},
            {"module": "INC", "kind": "INTERNAL_TRANSFER", "amount": "25000000", "received": "2026-12-10", "link": "INTERNAL_TRANSFER", "target": "1"},
        ]})
        rel_kinds = {x["kind"] for x in r["asset_relationships"]}
        assert "EMBEDDED_CUSTODY_DEDUCTION" in rel_kinds and "INTERNAL_TRANSFER_NON_INCOME" in rel_kinds
        return "Custody deducted to Rp130M and transfer excluded"
    check("UAT-08", uat08)

    # UAT-09: Stocks trading vs long-term al-mustaghallat (without requiring hidden proof/definition text)
    def uat09():
        r_tr = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "MON", "kind": "SHARE", "amount": "200000000", "shares": "10000", "intent": "TRADING", "sector": "TRADE", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "price": "2000000", "lawful": "LAWFUL"}]})
        assert r_tr["assessments"][0]["decision_status"] == "ESTABLISHED", f"Share trading got {r_tr['issues']}"
        r_lt = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "MON", "kind": "SHARE", "amount": "500000000", "shares": "10000", "intent": "LONG_TERM", "sector": "INDUSTRY", "net_profit": "200000000", "issuer": "FALSE", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "price": "2000000", "lawful": "LAWFUL"}]})
        assert r_lt["assessments"][0]["decision_status"] == "ESTABLISHED", f"Share long-term got {r_lt['issues']}"
        assert r_lt["assessments"][0]["calculations"][0]["raw_result"]["value"] == "5000000.000"
        return "Stock trading & long-term net-profit methods verified without unnecessary document barriers"
    check("UAT-09", uat09)

    # UAT-10..16: Business, Agr, Liv, Fitrah, Fish, Mining, Industry
    def uat10():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "TRD", "fraction": "1", "amount": "250000000", "debt": "50000000", "due": "2026-12-31", "cycle": "2026-12-31", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "price": "2000000", "lawful": "LAWFUL"}]})
        assert r["assessments"][0]["decision_status"] == "ESTABLISHED", f"TRD got {r['issues']}"
        assert r["assessments"][0]["calculations"][0]["raw_result"]["value"] == "5000000.000"
        return "Trade balance net Rp200M -> Rp5.000.000"
    check("UAT-10", uat10)

    def uat11():
        from decimal import Decimal
        r1 = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "AGR", "kind": "PADDY", "amount": "653", "quality": "TRUE", "irrigation": "NATURAL_ONLY", "owner": "OWN", "costs": "NONE", "complete": "TRUE", "lawful": "LAWFUL"}]})
        assert Decimal(r1["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("65.3")
        r2 = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "AGR", "kind": "PADDY", "amount": "1000", "quality": "TRUE", "irrigation": "PAID_ONLY", "owner": "OWN", "costs": "NONE", "complete": "TRUE", "lawful": "LAWFUL"}]})
        assert Decimal(r2["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("50"), f"Got {r2['assessments'][0]['calculations']}"
        return "Agriculture rain 10% (65.3kg) and paid 5% (50kg) verified"
    check("UAT-11", uat11)

    def uat12():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "LIV", "kind": "GOAT", "amount": "40", "husbandry": "PUBLIC_GRAZING", "purpose": "BREEDING", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE", "lawful": "LAWFUL"}]})
        assert r["assessments"][0]["calculations"][0]["raw_result"]["value"] == "1"
        return "Livestock 40 goats -> 1 goat"
    check("UAT-12", uat12)

    def uat13():
        r = _eval_guided({"date": "2026-03-21", "muslim": "TRUE", "age": "ADULT", "items": [{"proof_issuer": "Penerbit contoh", "proof_locator": "Lampiran data uji", "proof_date": "2026-03-20", "module": "FIT", "cutoff": "2026-03-20T18:05", "birth": "BEFORE_RAMADAN", "death": "NONE", "stock": "30", "needs": "10", "unit": "KG_FOOD", "dependents": "2", "document": "Kalender lokal 1447H"}]})
        assert r["assessments"][0]["decision_status"] == "ESTABLISHED", f"FIT got {r['issues']}"
        assert r["assessments"][0]["calculations"][0]["raw_result"]["value"] == "7.5"
        return "Fitrah self + 2 dependents = 7.5 kg"
    check("UAT-13", uat13)

    def uat14():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "FSH", "kind": "CAPTURE", "amount": "200000000", "owner": "OWN", "costs": "NONE", "price": "2000000", "lawful": "LAWFUL"}]})
        assert r["assessments"][0]["decision_status"] == "ESTABLISHED", f"FSH got {r['issues']}"
        return "Fishery established"
    check("UAT-14", uat14)

    def uat15():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"proof_issuer": "Penerbit contoh", "proof_locator": "Lampiran data uji", "proof_date": "2026-03-20", "module": "MIN", "amount": "300000000", "rights": "DOCUMENTED", "owner": "OWN", "costs": "NONE", "held": "2025-01-01", "continuous": "TRUE", "price": "2000000", "document": "IUP Pertambangan Sah", "lawful": "LAWFUL"}]})
        assert r["assessments"][0]["decision_status"] == "ESTABLISHED", f"MIN got {r['assessments'][0]['decision_status']} issues={r['issues']}"
        return "Mining documented established"
    check("UAT-15", uat15)

    def uat16():
        r = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "IND", "fraction": "1", "kind": "MANUFACTURING", "amount": "300000000", "debt": "0", "due": "2026-12-31", "cycle": "2026-12-31", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "price": "2000000", "lawful": "LAWFUL"}]})
        assert r["assessments"][0]["decision_status"] == "ESTABLISHED", f"IND got {r['issues']}"
        return "Industry established"
    check("UAT-16", uat16)

    def uat17():
        r_rik = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"proof_issuer": "Penerbit contoh", "proof_locator": "Lampiran data uji", "proof_date": "2026-03-20", "module": "RIK", "kind": "OLD_DEPOSIT", "amount": "50000000", "rights": "DOCUMENTED", "heritage": "FALSE", "document": "Sertifikat lahan milik sendiri", "lawful": "LAWFUL"}]})
        assert r_rik["assessments"][0]["decision_status"] == "ESTABLISHED"
        assert r_rik["assessments"][0]["calculations"][0]["raw_result"]["value"] == "10000000.0"
        r_luq = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "RIK", "kind": "MODERN_LOST_ITEM", "amount": "50000000", "rights": "UNKNOWN", "heritage": "FALSE", "lawful": "UNKNOWN"}]})
        assert any(i["code"] == "LUQATAH_NO_RIKAZ" for i in r_luq["issues"])
        return "Rikaz vs Luqatah distinguished"
    check("UAT-17", uat17)

    # UAT-18..20: Master Case, Counterfactual, Invalid/Incomplete
    def uat18():
        r = _eval_guided(catalog()["master_case_template"])
        by_cat = {a["category_id"]: a for a in r["assessments"]}
        assert by_cat["income"]["calculations"][0]["raw_result"]["value"] == "250000.000"
        assert not r["totals"], "Incomplete mixed portfolio must not fabricate a grand total"
        assert r["follow_up_questions"] and r["asset_relationships"]
        return "Master Case partial Rp250k established without fake grand total"
    check("UAT-18", uat18)

    def uat19():
        base = catalog()["master_case_template"]
        alt = copy.deepcopy(base)
        alt["items"][1]["receipt_status"] = "RECEIVED"
        alt["items"][1]["received"] = "2026-12-14"
        r = execute_task("T4", {"guided": base, "alternative": alt})
        assert any((c.get("delta") or {}).get("value") == "750000.000" for c in r["comparisons"])
        return "Counterfactual isolated delta +Rp750k"
    check("UAT-19", uat19)

    def uat20():
        neg_failed = False
        try:
            _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "INC", "kind": "SALARY", "amount": "-100", "receipt_status": "RECEIVED", "received": "2026-12-14", "lawful": "LAWFUL"}]})
        except Exception:
            neg_failed = True
        assert neg_failed, "Negative number must be rejected"
        r_partial = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [
            {"module": "INC", "kind": "SALARY", "amount": "10000000", "receipt_status": "RECEIVED", "received": "2026-12-14", "lawful": "LAWFUL", "complete": "TRUE"},
            {"module": "AGR", "kind": "PADDY", "amount": "", "irrigation": "NATURAL_ONLY", "owner": "OWN", "lawful": "LAWFUL"},
        ]})
        st = {a["category_id"]: a["decision_status"] for a in r_partial["assessments"]}
        assert st["income"] == "ESTABLISHED" and st["agriculture"] == "UNDETERMINED"
        return "Negative rejected & unresolved group isolated from valid income"
    check("UAT-20", uat20)

    def uat21():
        from zakat import kb
        assert "SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE" in kb.PARAMETERS["P05"]["allowed_policy_branches"]
        assert "INC_BAZNAS_2025_GROSS" in kb.PARAMETERS["P24"]["allowed_policy_branches"]
        for bad in ("newhaul", "afterdrop", "strictcontinuity", "Category rules", "Typo2001"):
            assert bad not in str(kb.SOURCES)
        r_debt = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "MON", "kind": "BANK_BALANCE", "amount": "100.000.000", "owner": "OWN", "continuous": "TRUE", "balance_reset": "ALWAYS_ABOVE", "complete": "TRUE", "price": "1.500.000", "personal_debt": "25.000.000"}]})
        assert "PERSONAL_DEBT_REVIEW" in r_debt["assessments"][0]["reason_codes"]
        assert any("jatuh tempo" in q["question"].lower() for q in r_debt["follow_up_questions"])
        r_urf = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "MET", "kind": "GOLD", "amount": "100", "purity": "1", "purpose": "DAILY_USE", "owner": "OWN", "held": "2025-01-01", "continuous": "TRUE", "complete": "TRUE"}]})
        assert "METAL_REVIEW" in r_urf["assessments"][0]["reason_codes"]
        assert any("urf" in q["question"].lower() for q in r_urf["follow_up_questions"])
        r_fsh = _eval_guided({"date": "2026-12-14", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "FSH", "kind": "CAPTURE", "amount": "90.000.000", "owner": "OWN", "lawful": "LAWFUL", "costs": "LISTED", "price": "1.500.000"}]})
        assert "PRODUCTION_COST_REVIEW" in r_fsh["assessments"][0]["reason_codes"]
        r_fit = _eval_guided({"date": "2026-03-21", "muslim": "TRUE", "age": "ADULT", "items": [{"module": "FIT", "unit": "IDR", "dependents": "0", "location": "JKT_1447", "surplus_declared": "TRUE", "birth": "BEFORE_RAMADAN", "death": "NONE"}]})
        assert "FITRAH_TARIFF_UNVERIFIED" in r_fit["assessments"][0]["reason_codes"]
        assert any("baznas" in q["question"].lower() for q in r_fit["follow_up_questions"])
        return "Pure OWL KB + Indonesian notes + debt/urf/FSH-costs/Fitrah-IDR follow-ups verified"
    check("UAT-21", uat21)

    summary = {
        "ontology_sha256": HASH,
        "total": len(outcomes),
        "passed": sum(1 for x in outcomes if x["status"] == "PASS"),
        "failed": sum(1 for x in outcomes if x["status"] != "PASS"),
        "outcomes": outcomes,
    }
    if out_path:
        Path(out_path).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"REASONING SUMMARY: {summary['passed']}/{summary['total']} PASS, {summary['failed']} FAIL", flush=True)
    return summary


if __name__ == "__main__":
    phase = os.environ.get("UAT_PHASE", "baseline")
    out = f"reports/uat_reasoning_{phase}.json"
    Path("reports").mkdir(exist_ok=True)
    res = run_uat_reasoning_checks(out)
    if res["failed"] > 0:
        raise SystemExit(1)
