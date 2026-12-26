"""End-to-end probes, isolated across assessments and scenarios. All inputs synthetic."""

import json
from pathlib import Path
from copy import deepcopy
from zakat.kb import LIVESTOCK, graph, Z, RDF, terms, POLICIES, PARAMETERS, PASSAGES, RULES, ids, name
from zakat.service import execute_task
from .test_guided import sample


def run():
    folder = Path("evaluation/acceptance")
    checks = []

    def case(key, d, alt=None):
        request = {"guided": d}
        if alt:
            request["alternative"] = alt
        result = execute_task("T4", request)
        (folder / (key + ".json")).write_text(
            json.dumps({"input": request, "result": result}, ensure_ascii=False, indent=2)
        )
        checks.append(key)
        return result

    for p in ids(Z.CategoryPolicy):
        for c in terms(p, Z.policyUsesParameter):
            assert (
                (c in PARAMETERS or c in {x["band_id"] for x in LIVESTOCK})
                and all(x in PASSAGES for x in terms(Z[c], Z.parameterEvidence))
                and terms(Z[c], Z.parameterEvidence)
            )
    for k, v in POLICIES.items():
        assert all(
            v[x]
            for x in (
                "version",
                "input_conditions",
                "conclusion_or_action",
                "scope",
                "test_cases",
                "passages",
                "applicability_period",
                "exceptions",
            )
        )
        assert all(PASSAGES[x]["locator"] for x in v["passages"])
    d = deepcopy(sample("AGR"))
    for method in ["PAID_ONLY", "UNKNOWN"]:
        d["items"].append(d["items"][0] | dict(irrigation=method))
    multi = case("three-harvests", d)
    sessions = multi["audit"]["pellet"]
    rates = {(h[0], h[2]) for r in sessions for h in r["observed"] if h[1] == "applicableRate"}
    assert not any(h[1] == "applicableRate" for r in sessions for h in r["assertions"])
    a, b, c = multi["assessments"]
    assert rates == {(a["assessment_id"], "P10"), (b["assessment_id"], "P11")}, rates
    assert (
        a["calculations"][0]["raw_result"]["value"] == "65.3"
        and b["calculations"][0]["raw_result"]["value"] == "32.65"
    )
    assert not c["calculations"] and c["status"] == "REVIEW_REQUIRED"
    assert {"SW_R035", "SW_R036"} <= {r["id"] for r in multi["audit"]["swrl"]}
    print("PASS independent Pellet rates", rates, flush=True)
    assert not case("unknown-age", sample("AGR") | dict(age="UNKNOWN"))["assessments"][0]["calculations"]
    for key, changes in [("purpose", {"purpose": "DAILY_USE"}), ("owner", {"owner": "CUSTODY"})]:
        orig = deepcopy(sample("MET"))
        alt = deepcopy(orig)
        alt["items"][0].update(changes)
        data = case(key, orig, alt)
        assert data["baseline"]["assessments"][0]["calculations"]
        assert all(
            not a["calculations"] or a["decision_status"] == "NOT_ESTABLISHED"
            for a in data["alternative"]["assessments"]
        )
        for s in data["alternative"]["reasoning_steps"]:
            if s["kind"] == "SCENARIO_COMPARISON":
                assert s["source_passage_ids"]
        print("PASS", key, flush=True)
    linked = deepcopy(sample("INC"))
    linked["items"].append(sample("MON")["items"][0] | dict(link="FROM_INCOME", target="1"))
    r = case("from-income", linked)
    assert "INCOME_ASSET_OVERLAP_REVIEW" in {i["code"] for i in r["issues"]} and not r["totals"]
    print("PASS income link", flush=True)
    (folder / "guards.json").write_text(
        json.dumps(
            {"executed": checks, "status": "PASS", "backend_policies": len(POLICIES), "rules": len(RULES)},
            indent=2,
        )
    )


if __name__ == "__main__":
    run()
