"""Independent result checks over Pellet session logs, including negative controls."""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from zakat.trace import fingerprint
from zakat.rules import body_matches, grounded, STATIC, RULES
from zakat.service import execute_task, catalog
from evaluation.test_master_and_acceptance import panen, asset, EV

OUT = Path("reports/revamp/acceptance")


def fact_id(fact):
    return "fact-" + fingerprint(fact)[:20]


def validate(r):
    audit = r["audit"]
    assert r["execution_status"] == "SUCCESS" and r["input_hash"] == fingerprint(audit["raw"])
    raw = audit["raw"]
    applied = {row["id"]: row for row in audit["policies"] + audit["swrl"]}
    for row in applied.values():
        assert row.get("version") or (row["id"] in RULES and r["ruleset_version"])
        assert row["passages"]
        for pid in row["passages"]:
            ref = audit["references"][pid]
            assert ref["source_id"] and ref["locator"]
    seen = set()
    verified = []
    available = set(STATIC)
    phases = []
    for session in audit["pellet"]:
        assert session["engine"] == "Pellet" and session["consistent"] and session["rules"] == 55
        observations = set(map(tuple, session["observed"]))
        assert observations <= set(map(tuple,session["queries"]))
        available.update(map(tuple,session["assertions"]))
        available.update(observations)
        phases.append((observations, available.copy()))
    for s in r["reasoning_steps"]:
        assert s["kind"] != "RULE_FIRING" and s["step_id"] not in seen
        assert s["input_fact_pointers"] or s["input_step_ids"]
        assert set(s["input_step_ids"]) <= seen
        for pointer in s["input_fact_pointers"]:
            value = raw
            for token in pointer.strip("/").split("/"):
                value = value[int(token)] if isinstance(value, list) else value[token]
        assert s["axiom_ids"] or s["rule_ids"]
        assert set(s["rule_ids"]) <= applied.keys()
        seen.add(s["step_id"])
        if s["kind"] != "SWRL_SUPPORT_WITNESS":
            assert not s.get("witness") and not set(s["rule_ids"]).intersection(RULES)
            continue
        w = s["witness"]
        assert w["run_id"] == r["run_id"] and s["engine_evidence_ref"] == r["run_id"] + ":Pellet"
        assert s["rule_ids"] == [w["rule_id"]]
        rule = RULES[w["rule_id"]]
        binding = {"?"+k:v for k,v in w["variable_bindings"].items()}
        head = grounded(rule["head"][0], binding)
        assert w["head_assertion_ids"] == [fact_id(head)]
        assert any(head in observations and any(
            match == binding and sorted(map(fact_id,facts)) == sorted(w["antecedent_fact_ids"])
            for match, facts in body_matches(rule, support - {head}))
            for observations, support in phases), (head, w["rule_id"])
        verified.append(w["rule_id"])
    assert set(verified) == {x["id"] for x in audit["swrl"]}
    conclusions = [x for key in ("classifications","assessments","comparisons","totals","asset_relationships") for x in r[key]]
    for a in r["assessments"]:
        conclusions.extend(a["criteria"] + a["calculations"])
    for c in conclusions:
        assert c["reasoning_step_ids"] and set(c["reasoning_step_ids"]) <= seen, str(c)[:170]
    for i in r["issues"]:
        assert i["policy_ids"] and set(i["policy_ids"]) <= applied.keys() and i["source_passage_ids"]
    return dict(run=r["run_id"], steps=len(seen), conclusions=len(conclusions), witnesses=verified)


def run():
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/"AT48.json").write_text(json.dumps(dict(status="NOT_RUN")),encoding="utf-8")
    checks = {}
    def save(name, payload, result):
        (OUT/(name+".json")).write_text(json.dumps(dict(input=payload,result=result),ensure_ascii=False,indent=2),encoding="utf-8")

    kg = dict(date="2026-03-21", muslim="TRUE", age="ADULT", items=[dict(module="FIT", unit="KG_FOOD",
              dependents="2", location="JKT_1447", surplus_declared="TRUE", birth="BEFORE_RAMADAN", death="NONE")])
    cash = deepcopy(kg)
    cash["items"][0]["unit"] = "IDR"
    req = {"guided":kg, "alternative":cash}
    result = execute_task("T4",req)
    save("AT45",req,result)
    cmp = result["comparisons"][0]
    assert cmp["comparable"] is False and cmp["delta"] is None and cmp["reason_codes"] == ["INCOMPARABLE_UNITS"]
    assert not result["alternative"]["assessments"][0]["calculations"]
    print("PASS AT45", flush=True)
    for side in ("baseline","alternative"):
        checks[side] = validate(result[side])

    case = panen("653","PAID_ONLY")
    sid = case["subjects"][0]["subject_id"]
    ev = [case["evidence"][0]["evidence_id"]]
    sec = asset("a-sec", "SHARE", "1", "SHARE", subject=sid)
    sec.update(snapshot_at=case["context"]["assessment_at"], purpose="UNKNOWN", evidence_ids=ev)
    sec["source_facts"]["evidence_ids"] = ev
    sec["security"] = dict(instrument_kind="SHARE",holding_intent="TRADING",issuer_id="issuer-1",
       issuer_sector="UNKNOWN",sharia_evidence_ids=ev,issuer_coverage=dict(declared="UNKNOWN",subject_id=None,
       asset_id=None,period=None,scope_description=None,evidence_ids=[]))
    case["assets"]=[sec]
    if EV[0] not in ev:
        case["evidence"].append(dict(evidence_id=EV[0],kind="TEST_FIXTURE",description="Fixture",source_id="S02",
                                     passage_id=None,document_date=None,issuer=None))
    r = execute_task("T3",{"input":case})
    save("AT55",case,r)
    crop, stock = [next(x for x in r["assessments"] if x["category_id"]==k) for k in ("agriculture","securities")]
    assert crop["decision_status"]=="ESTABLISHED" and Decimal(crop["calculations"][0]["raw_result"]["value"])==Decimal("32.65")
    assert stock["decision_status"]=="UNDETERMINED" and not stock["calculations"]
    t, = r["totals"]
    assert t["kind"]=="KNOWN_SUBTOTAL" and t["completeness"]=="PARTIAL"
    assert t["excluded_assessment_ids"]==[stock["assessment_id"]]
    assert t["member_calculation_ids"]==[crop["calculations"][0]["calculation_id"]]
    assert t["amount"] == crop["calculations"][0]["raw_result"]
    print("PASS AT55", flush=True)
    checks["AT55"]=validate(r)
    for task in ("T1","T2"):
        item = json.loads(Path("evaluation/acceptance/"+task+".json").read_text(encoding="utf-8"))
        checks[task]=validate(item["result"])
    for path in sorted(Path("reports/revamp/cases").glob("*.json")):
        item=json.loads(path.read_text(encoding="utf-8"))
        assert item["status"]=="PASS"
        checks[path.stem]=validate(item["result"])
    for field in ("run_id","antecedent_fact_ids","head_assertion_ids"):
        damaged=deepcopy(r)
        w=next(s["witness"] for s in damaged["reasoning_steps"] if s["witness"])
        w[field]=None if field=="run_id" else ["invalid"]
        try:
            validate(damaged)
        except AssertionError:
            continue
        raise AssertionError(field)
    form = catalog()["master_case_template"]
    master = execute_task("T3",{"guided":form})
    save("master",form,master)
    checks["master"]=validate(master)
    assert "SW_INTERNAL_TRANSFER_EXCLUDED" in checks["master"]["witnesses"]
    (OUT/"AT48.json").write_text(json.dumps(dict(status="PASS",checked=checks,negative_controls=3),indent=2),encoding="utf-8")
    print("PASS AT48",len(checks),"runs",flush=True)


if __name__ == "__main__":
    run()
