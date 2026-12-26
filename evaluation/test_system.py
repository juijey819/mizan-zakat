"""Reproducible oracle cases constructed from baseline source passages."""

from copy import deepcopy
from decimal import Decimal
import json
import os
from pathlib import Path
import tempfile
import traceback

from fastapi.testclient import TestClient
from zakat import api
from zakat.contracts import ContractError, validate_case
from zakat.engine import ROOT
from zakat.reasoner import compare, evaluate, scenario_case
from zakat.registry import FIT_ALT_PROFILE, read
from . import fixtures_cases as f
from .audit import build
from .m0 import run as m0

TESTS = []
OBSERVED = {}
ACTUAL = ROOT / "evaluation/runs"
ACTUAL.mkdir(exist_ok=True)


def check(name, domain, tasks, fn, baseline=()):
    TESTS.append((name, domain, tasks, fn, baseline))


def first(case_id, case):
    result = evaluate(case)
    for step in result["reasoning_steps"]:
        for rule in step["rule_ids"]:
            OBSERVED.setdefault(rule, []).append(case_id)
    (ACTUAL / (case_id + ".json")).write_text(
        json.dumps({"input": case, "result": result}, ensure_ascii=False, indent=2) + "\n"
    )
    return result


def positive(case_id, case, category, value, unit="IDR", source="S02"):
    result = first(case_id, case)
    assert category in result["classifications"][0]["candidate_category_ids"], result["classifications"]
    a = result["assessments"][0]
    assert a["category_id"] == category and a["decision_status"] == "ESTABLISHED", a
    assert len(a["calculations"]) == 1, a
    measure = a["calculations"][0]["raw_result"]
    assert (Decimal(measure["value"]), measure["unit"]) == (Decimal(value), unit), measure
    assert any(p["source_id"] == source and p["locator"] for p in result["passages"]), result["passages"]
    assert any(s["kind"] == "SWRL_SUPPORT_WITNESS" and s["witness"] for s in result["reasoning_steps"])
    return result


for name, domain, case, category, value, unit, source, baseline in [
    ("agr-at-threshold", "AGR", f.panen(), "agriculture", "65.3", "KG_PADDY", "S02", ("AT01",)),
    ("fit-mass", "FIT", f.fitrah(), "fitrah", "2.5", "KG_FOOD", "S02", ()),
    ("fit-volume", "FIT", f.fitrah("L_FOOD"), "fitrah", "3.5", "L_FOOD", "S02", ()),
    ("met-gold", "MET", f.logam(), "gold", "2.125", "G_GOLD", "S02", ()),
    ("met-silver", "MET", f.logam("595", "SILVER", "G_SILVER"), "silver", "14.875", "G_SILVER", "S02", ()),
    ("mon-group", "MON", f.uang(), "money", "2500000", "IDR", "S02", ("AT59",)),
    ("mon-share-trading", "MON", f.saham(), "securities", "2250000", "IDR", "S42", ()),
    ("trd-net", "TRD", f.usaha(), "trade", "2250000", "IDR", "S02", ()),
    ("liv-goat", "LIV", f.ternak(), "livestock", "1", "HEAD", "S03", ()),
    ("fsh-event", "FSH", f.ikan("85000000"), "fishery", "2125000", "IDR", "S02", ()),
    ("min-rights", "MIN", f.tambang("85000000"), "mining", "2125000", "IDR", "S02", ()),
    ("ind-goods", "IND", f.usaha("MANUFACTURING"), "industrialGoods", "2250000", "IDR", "S02", ()),
    (
        "ind-services",
        "IND",
        f.usaha("BUSINESS_SERVICE", "5000000", "429000"),
        "industrialService",
        "114275",
        "IDR",
        "S02",
        (),
    ),
    ("inc-2026-month", "INC", f.penghasilan(), "income", "191003.60", "IDR", "KA_SK15_2026", ()),
    ("rik-no-nisab", "RIK", f.rikaz("100"), "rikaz", "20", "IDR", "S02", ()),
    ("liv-goat-301", "LIV", f.ternak(301), "livestock", "3", "HEAD", "S03", ()),
    ("liv-goat-399", "LIV", f.ternak(399), "livestock", "3", "HEAD", "S03", ()),
    ("liv-goat-400", "LIV", f.ternak(400), "livestock", "4", "HEAD", "S03", ()),
    ("agr-paid", "AGR", f.panen("653", "PAID_ONLY"), "agriculture", "32.65", "KG_PADDY", "S02", ()),
]:
    check(
        name,
        domain,
        ["T1", "T2", "T3"],
        lambda n=name, c=case, k=category, v=value, u=unit, s=source: positive(n, c, k, v, u, s),
        baseline,
    )


def hold(name, case, state, problem=None, criterion=None):
    result = first(name, case)
    a = result["assessments"][0]
    assert a["decision_status"] == state, a
    assert not a["calculations"] or (
        state == "NOT_ESTABLISHED"
        and all(
            c["kind"] == "NO_AMOUNT_DUE" and Decimal(c["raw_result"]["value"]) == 0 for c in a["calculations"]
        )
    ), a
    if problem:
        assert problem in a["reason_codes"], a
    if criterion:
        assert any((x["criterion_id"], x["status"]) == criterion for x in a["criteria"]), a
    return result


def altered(case, collection, index, **kwargs):
    case[collection][index].update(kwargs)
    return case


negative = [
    ("agr-below", "AGR", f.panen("652"), "NOT_ESTABLISHED", None, ("haul", "NOT_APPLICABLE"), ("AT07",)),
    ("agr-missing", "AGR", f.panen(None), "UNDETERMINED", "CRITERIA_INCOMPLETE", ("nisab", "UNKNOWN"), ()),
    (
        "agr-mixed-irrigation",
        "AGR",
        f.panen("653", "MIXED"),
        "ESTABLISHED",
        "IRRIGATION_REVIEW",
        None,
        ("AT34",),
    ),
    (
        "agr-coffee",
        "AGR",
        altered(f.panen(), "harvests", 0, commodity="COFFEE"),
        "UNDETERMINED",
        "PADDY_CONVERSION_REVIEW",
        None,
        ("AT33",),
    ),
    ("fit-money-held", "FIT", f.fitrah("IDR"), "ESTABLISHED", "FITRAH_TARIFF_UNVERIFIED", None, ("AT70",)),
    ("fit-partial", "FIT", f.fitrah(staple="11"), "UNDETERMINED", "FITRAH_PARTIAL_SURPLUS", None, ()),
    (
        "fit-birth-after",
        "FIT",
        f.fitrah(birth="2026-03-21T03:00:00+07:00"),
        "NOT_ESTABLISHED",
        None,
        None,
        ("AT22",),
    ),
    (
        "fit-no-surplus-proof",
        "FIT",
        f.fitrah("IDR", staple=None),
        "UNDETERMINED",
        "FITRAH_SURPLUS_PROOF",
        None,
        ("AT71",),
    ),
    (
        "met-haul-missing",
        "MET",
        altered(f.logam(), "assets", 0, history=f.unknown_history()),
        "UNDETERMINED",
        "CRITERIA_INCOMPLETE",
        ("haul", "UNKNOWN"),
        (),
    ),
    (
        "met-just-acquired",
        "MET",
        altered(f.logam(), "assets", 0, history=f.historical(f.RECENT)),
        "NOT_ESTABLISHED",
        None,
        ("haul", "NOT_SATISFIED"),
        ("AT05",),
    ),
    (
        "met-low-mass-short-circuit",
        "MET",
        altered(f.logam("84.99"), "assets", 0, history=f.unknown_history()),
        "NOT_ESTABLISHED",
        None,
        ("nisab", "NOT_SATISFIED"),
        (),
    ),
    (
        "met-daily-jewelry",
        "MET",
        altered(f.logam(), "assets", 0, purpose="DAILY_USE"),
        "UNDETERMINED",
        "METAL_REVIEW",
        None,
        ("AT25",),
    ),
    (
        "mon-extrema-not-simultaneous",
        "MON",
        f.uang(minimum="84000000"),
        "UNDETERMINED",
        "CRITERIA_INCOMPLETE",
        ("haul", "UNKNOWN"),
        ("AT60",),
    ),
    (
        "mon-incomplete",
        "MON",
        f.uang("80000000") | {"completeness_declarations": []},
        "UNDETERMINED",
        "GROUP_INCOMPLETE",
        None,
        ("AT06",),
    ),
    (
        "mon-price-missing",
        "MON",
        f.uang() | {"market_observations": []},
        "UNDETERMINED",
        "MARKET_OBSERVATION_REQUIRED",
        None,
        ("AT16",),
    ),
    (
        "mon-price-conflict",
        "MON",
        f.uang()
        | {
            "market_observations": f.uang()["market_observations"]
            + [
                f.uang()["market_observations"][0]
                | {"observation_id": "price-conflicting", "value": "1100000"}
            ]
        },
        "UNDETERMINED",
        "CONFLICT",
        None,
        (),
    ),
    (
        "trd-negative-basis",
        "TRD",
        f.usaha(value="8000000", debt="10000000"),
        "NOT_ESTABLISHED",
        None,
        ("nisab", "NOT_SATISFIED"),
        ("AT31",),
    ),
    (
        "trd-cycle-missing",
        "TRD",
        altered(f.usaha(), "statements", 0, normal_operating_cycle_end=None),
        "UNDETERMINED",
        "OPERATING_CYCLE_REQUIRED",
        None,
        ("AT68",),
    ),
    ("liv-39-goat", "LIV", f.ternak(39), "NOT_ESTABLISHED", None, None, ()),
    ("liv-cattle-120", "LIV", f.ternak(120, "CATTLE"), "ESTABLISHED", "LIVESTOCK_SCHEDULE_REVIEW", None, ()),
    (
        "fsh-cost-conflict",
        "FSH",
        altered(f.ikan(), "fisheries", 0, costs={"declaration": "LISTED", "items": []}),
        "UNDETERMINED",
        "PRODUCTION_COST_REVIEW",
        None,
        ("AT37",),
    ),
    (
        "min-rights-disputed",
        "MIN",
        altered(f.tambang(), "mining_records", 0, rights_status="DISPUTED"),
        "UNDETERMINED",
        "MINING_RIGHTS_REVIEW",
        None,
        ("AT38",),
    ),
    ("ind-below", "IND", f.usaha("BUSINESS_SERVICE", "5000000", "429001"), "NOT_ESTABLISHED", None, None, ()),
    (
        "inc-jan-unavailable",
        "INC",
        f.penghasilan(month=1),
        "UNDETERMINED",
        "INCOME_EFFECTIVE_PERIOD_REVIEW",
        None,
        (),
    ),
    (
        "inc-digital",
        "INC",
        altered(f.penghasilan(), "income_events", 0, kind="DIGITAL_INCOME"),
        "UNDETERMINED",
        "INCOME_METHOD_REVIEW",
        None,
        (),
    ),
    (
        "rik-heritage",
        "RIK",
        altered(f.rikaz(), "found_objects", 0, heritage_suspected="TRUE"),
        "UNDETERMINED",
        "RIKAZ_RIGHT_OR_HERITAGE_REVIEW",
        None,
        (),
    ),
    (
        "rik-no-proof",
        "RIK",
        altered(f.rikaz(), "found_objects", 0, legal_right_status="UNKNOWN"),
        "UNDETERMINED",
        "RIKAZ_RIGHT_OR_HERITAGE_REVIEW",
        None,
        (),
    ),
    (
        "subject-unknown",
        "AGR",
        altered(f.panen(), "subjects", 0, muslim_status="UNKNOWN"),
        "UNDETERMINED",
        "CRITERIA_INCOMPLETE",
        ("muslim", "UNKNOWN"),
        ("AT20",),
    ),
]
for name, domain, case, state, block, criterion, baseline in negative:
    check(
        name,
        domain,
        ["T2", "T3"],
        lambda n=name, c=case, s=state, b=block, k=criterion: hold(n, c, s, b, k),
        baseline,
    )


def rejection(case, expected):
    try:
        validate_case(case)
    except ContractError as error:
        assert error.code == expected, error.code
    else:
        raise AssertionError("Input seharusnya ditolak")


for name, case, code, baseline in [
    ("negative-value", f.panen("-1"), "SCHEMA_INVALID", ("AT08",)),
    ("json-number", f.panen(653), "SCHEMA_INVALID", ("AT09",)),
    ("derived-field", f.panen() | {"amountDue": "65.3"}, "SCHEMA_INVALID", ("AT53",)),
    (
        "unknown-owner",
        altered(f.panen(), "harvests", 0, owner=f.right("missing-subject")),
        "UNKNOWN_SUBJECT",
        ("AT57",),
    ),
    (
        "fixture-public",
        f.panen() | {"context": f.base()["context"] | {"synthetic": False, "mode": "ACADEMIC"}},
        "FIXTURE_FORBIDDEN",
        ("AT58",),
    ),
    (
        "ownership-fraction",
        altered(f.panen(), "harvests", 0, owner=f.right("subject-demo") | {"share_fraction": "1.1"}),
        "FRACTION_OUT_OF_RANGE",
        ("AT65",),
    ),
    (
        "unknown-group-member",
        altered(f.panen(), "completeness_declarations", 0, member_entity_ids=["missing-asset"]),
        "UNKNOWN_GROUP_MEMBER",
        ("AT69",),
    ),
    (
        "dataset-injection",
        f.panen() | {"context": f.panen()["context"] | {"parameter_dataset_id": "fake"}},
        "DATASET_PROFILE_MISMATCH",
        ("AT54",),
    ),
]:
    check(name, "GEN", ["T1", "T2", "T3"], lambda c=case, k=code: rejection(c, k), baseline)


def split_harvest():
    case = f.panen("300")
    case["harvests"][0]["harvest_group_event_id"] = "same-harvest"
    case["harvests"].append(
        deepcopy(case["harvests"][0])
        | {"harvest_id": "harvest-part-2", "quantity": {"value": "353", "unit": "KG_PADDY"}}
    )
    case["completeness_declarations"][0]["member_entity_ids"] = ["harvest-demo", "harvest-part-2"]
    result = positive("split-harvest", case, "agriculture", "65.3", "KG_PADDY")
    assert len(result["assessments"]) == 1 and len(result["assessments"][0]["group_member_ids"]) == 2


def duplicates():
    case = f.panen()
    case["harvests"].append(deepcopy(case["harvests"][0]))
    result = positive("deduplicate", case, "agriculture", "65.3", "KG_PADDY")
    assert len(result["classifications"]) == 1
    case["harvests"][1]["quantity"]["value"] = "700"
    blocked = first("duplicate-conflict", case)
    assert not blocked["assessments"] and "CONFLICT" in {x["code"] for x in blocked["issues"]}


def scenarios():
    case = f.panen()
    before = positive("scenario-before", case, "agriculture", "65.3", "KG_PADDY")
    request = read("product/sample_scenario.json")
    request["baseline_run_id"] = before["run_id"]
    after = first("scenario-below", scenario_case(case, request))
    assert before["assessments"][0]["decision_status"] == "ESTABLISHED"
    assert after["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"
    assert after["contexts"][0]["assessment_context_id"] != before["contexts"][0]["assessment_context_id"]
    assert Decimal(compare(before, after)[0]["delta"]["value"]) == Decimal("-65.3")
    request["changes"][0]["new_value"] = "753"
    high = positive("scenario-above", scenario_case(case, request), "agriculture", "75.3", "KG_PADDY")
    assert Decimal(compare(before, high)[0]["delta"]["value"]) == 10
    assert case["harvests"][0]["quantity"]["value"] == "653"


def api_paths():
    previous = api.DATABASE
    try:
        with tempfile.TemporaryDirectory() as td:
            api.DATABASE = Path(td) / "app.db"
            with TestClient(api.APP) as client, TestClient(api.APP) as outsider:
                draft = client.post("/v1/cases", json=f.panen())
                assert draft.status_code == 201, draft.text
                payload = draft.json()
                job = client.post("/v1/runs", json=payload, headers={"Idempotency-Key": "oracles"})
                assert job.status_code == 202, job.text
                run = job.json()["run_id"]
                assert client.get(f"/v1/runs/{run}").json()["state"] == "SUCCEEDED"
                assert (
                    client.get(f"/v1/runs/{run}/result").json()["assessments"][0]["decision_status"]
                    == "ESTABLISHED"
                )
                assert any(
                    "Pasal 14" in row["locator"] for row in client.get(f"/v1/runs/{run}/evidence").json()
                )
                assert "decisionEstablished" in client.get(f"/v1/runs/{run}/graph").text
                assert outsider.get(f"/v1/runs/{run}/result").status_code == 404
                assert outsider.get(f"/v1/runs/{run}/explanation").status_code == 404
                assert (
                    client.post("/v1/runs", json=payload, headers={"Idempotency-Key": "oracles"}).json()[
                        "run_id"
                    ]
                    == run
                )
                caseid = payload["case_id"]
                assert (
                    client.put(
                        f"/v1/cases/{caseid}", json=f.panen("652"), headers={"If-Match": '"1"'}
                    ).status_code
                    == 200
                )
                assert (
                    client.put(f"/v1/cases/{caseid}", json=f.panen(), headers={"If-Match": '"1"'}).status_code
                    == 412
                )
                assert client.get("/v1/operator/audit").status_code == 401
                payload = read("product/sample_scenario.json") | {"baseline_run_id": run}
                alternative = client.post("/v1/scenarios", json=payload)
                assert alternative.status_code == 201, alternative.text
                result = client.get(f"/v1/runs/{alternative.json()['run_id']}/result").json()
                assert result["assessments"][0]["decision_status"] == "NOT_ESTABLISHED"
                assert Decimal(result["comparisons"][0]["delta"]["value"]) == Decimal("-65.3")
                assert client.delete(f"/v1/cases/{caseid}").status_code == 204
                assert client.get(f"/v1/runs/{run}").status_code == 404
    finally:
        api.DATABASE = previous


def policy_comparison():
    case = f.fitrah()
    baseline = positive("fit-policy-pma", case, "fitrah", "2.5", "KG_FOOD")
    change = {
        "schema_version": "1.0",
        "baseline_run_id": baseline["run_id"],
        "baseline_case_revision": 1,
        "scenario_id": "fit-mui-comparison",
        "label": "Perbandingan fitrah MUI",
        "comparison_kind": "POLICY_COMPARISON",
        "changes": [],
        "alternative_profile_id": FIT_ALT_PROFILE,
        "alternative_parameter_dataset_id": None,
    }
    alternative = first("fit-policy-mui", scenario_case(case, change))
    calculation = alternative["assessments"][0]["calculations"][0]
    assert calculation["kind"] == "CONDITIONAL_ESTIMATE" and Decimal(
        calculation["raw_result"]["value"]
    ) == Decimal("2.7")
    assert compare(baseline, alternative, "POLICY_COMPARISON")[0]["delta"] is None


def issuer_coverage():
    case = f.saham(covered=True)
    result = first("mon-share-covered", case)
    assessment = result["assessments"][0]
    assert assessment["coverage_status"] == "CONFIRMED_SAME_OBLIGATION", assessment
    assert assessment["decision_status"] == "ESTABLISHED" and not assessment["calculations"]
    case["assets"][0]["security"]["issuer_coverage"]["asset_id"] = "different-asset"
    result = first("mon-share-coverage-mismatch", case)
    assert result["assessments"][0]["coverage_status"] == "UNVERIFIED"


check("policy-comparison", "FIT", ["T1", "T2", "T3", "T4"], policy_comparison)
check("issuer-coverage", "MON", ["T1", "T2", "T3", "T4"], issuer_coverage, ("AT28", "AT29"))
check("split-harvest", "AGR", ["T1", "T2", "T3", "T4"], split_harvest, ("AT67",))
check("duplicates", "AGR", ["T1", "T2", "T3", "T4"], duplicates, ("AT10",))
check("scenarios", "AGR", ["T1", "T2", "T3", "T4"], scenarios, ("AT02",))
check("local-api", "GEN", ["T1", "T2", "T3", "T4"], api_paths, ("AT51", "AT52", "AT56"))


def main():
    if os.environ.get("ZAKAT_SKIP_M0") != "1":
        m0()
    selected = list(filter(None, os.environ.get("ZAKAT_TEST_MATCH", "").split(",")))
    rows = []
    for name, domain, tasks, fn, baseline in TESTS:
        if selected and not any(pattern in name for pattern in selected):
            continue
        try:
            fn()
            state = "PASS"
        except Exception:
            state = "FAIL"
            traceback.print_exc()
        rows.append(
            {"id": name, "domain": domain, "tasks": tasks, "state": state, "baseline_tests": baseline}
        )
        print(state, name, flush=True)
    ran = {}
    for row in rows:
        for id in row["baseline_tests"]:
            ran[id] = row["state"]
    original = [
        {
            "id": x["test_id"],
            "tasks": x["tasks"],
            "title": x["title"],
            "state": ran.get(x["test_id"], "NOT_RUN"),
        }
        for x in read("product/acceptance_tests.json")["tests"]
    ]
    if not selected:
        (ROOT / "evaluation/pellet-suite.json").write_text(
            json.dumps({"runtime": rows, "baseline_acceptance": original}, ensure_ascii=False, indent=2)
            + "\n"
        )
        build(OBSERVED)
    else:
        (ROOT / "evaluation/retest-report.json").write_text(
            json.dumps({"runtime": rows, "observed": OBSERVED}, ensure_ascii=False, indent=2) + "\n"
        )
    assert rows and all(row["state"] == "PASS" for row in rows)


if __name__ == "__main__":
    main()
