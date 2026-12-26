"""Portable structural audit; does not execute OWL, SWRL or zakat domain reasoning."""
from pathlib import Path
from decimal import Decimal
import json

BASE = Path(__file__).resolve().parent

def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))

def main():
    rules = load("rule_readiness.json")
    gaps = load("unresolved.json")
    policies = load("policy_decisions.json")
    params = load("parameter_registry.json")["items"]
    bands = load("livestock_registry.json")["items"]
    criteria = load("category_policy_requirements.json")
    common = load("knowledge_common_contract.json")
    assert {r["rule_id"] for r in rules} == {f"R{i:03}" for i in range(1,142)}
    assert len(rules) == 141
    assert {g["gap_id"] for g in gaps} == {f"G{i:02}" for i in range(1,24)}
    assert len({x["policy_id"] for x in policies}) == len(policies)
    assert {p["parameter_id"] for p in params} == {f"P{i:02}" for i in range(1,42)}
    assert {b["band_id"] for b in bands} == {f"LB{i:02}" for i in range(1,34)}
    pmap = {p["parameter_id"]:p for p in params}
    assert Decimal(pmap["P25"]["value_decimal"]) == 12 * Decimal(pmap["P26"]["value_decimal"])
    assert all(pmap[x]["valid_from_inclusive"] == "2026-02-21" for x in ["P25","P26"])
    assert all(pmap[x]["allowed_domains"] == ["INC"] for x in ["P25","P26"])
    assert pmap["P30"]["activation_state"] == "CONDITIONAL_REVIEW"
    assert all(pmap[x]["value_decimal"] is None for x in ["P34","P35","P38","P39","P40","P41"])
    assert all(p["value_decimal"] is None or isinstance(p["value_decimal"],str) for p in params)
    all_criteria=set(criteria["criterion_catalog"])
    for branch in criteria["branches"]:
        positive=set(branch["requires_met"])
        exempt=set(branch["explicit_not_applicable"])
        assert not positive & exempt
        assert positive | exempt == all_criteria
    assert "NOT_APPLICABLE" not in common["api_status_dimensions"]["decision_status"]
    assert common["profile_iri"] == "https://example.org/ahaf/zakat#profile_ID_MAIN_v1"
    for species in ["CAMEL","GOAT"]:
        active=sorted([b for b in bands if b["species"]==species and b["record_kind"]=="INCLUSIVE_INTEGER_BAND" and b["activation_state"]=="ACTIVE_WITH_POLICY_GUARDS"], key=lambda b:b["minimum_inclusive"])
        assert all(a["maximum_inclusive"] < b["minimum_inclusive"] for a,b in zip(active,active[1:]))
    result={"audit_kind":"STRUCTURAL_SPECIFICATION_ONLY","status":"PASS","rule_count":len(rules),"policy_count":len(policies),"gap_count":len(gaps),"parameter_count":len(params),"livestock_records":len(bands),"criterion_branches":len(criteria["branches"]),"owl_executed":False,"swrl_executed":False,"expert_validated":False}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result

if __name__ == "__main__":
    main()
