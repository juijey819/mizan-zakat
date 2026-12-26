"""Additional acceptance probes use existing methods and policy IDs only."""

import json
from copy import deepcopy
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from . import fixtures_cases as f
from .test_guided import sample
from zakat.service import execute_task
from zakat.engine import PELLET, EngineError
from zakat.api import APP


def run():
    folder = Path("evaluation/extended")
    folder.mkdir(exist_ok=True)
    passed = []

    def run_case(label, data):
        result = execute_task("T4", data)
        (folder / (label + ".json")).write_text(
            json.dumps({"input": data, "result": result}, ensure_ascii=False, indent=2)
        )
        return result

    def checked(label, ok):
        assert ok, label
        passed.append(label)
        print("PASS", label, flush=True)

    money = f.uang("90000000")
    for r, v in zip(money["assets"], ["60000000", "30000000"]):
        r["quantity"]["value"] = v
    money["event_links"] = [
        dict(
            link_id="transfer",
            from_id="account-a",
            to_id="account-b",
            kind="INTERNAL_TRANSFER",
            at=f.ASOF,
            amount=f.cash("30000000"),
            evidence_ids=f.EV,
        )
    ]
    r = run_case("AT12", dict(input=money))
    checked(
        "AT12",
        len(r["assessments"]) == 1
        and r["assessments"][0]["category_id"] == "money"
        and r["audit"]["scopes"][0]["basis"] == "90000000",
    )
    two = f.base(f.person("p1"))
    two["subjects"].append(f.person("p2"))
    f.current_price(two)
    two["assets"] = []
    for key in ["p1", "p2"]:
        two["assets"].append(f.asset("asset-" + key, "BANK_BALANCE", "60000000", "IDR", key))
        f.complete(two, "MON", ["asset-" + key], key)
    r = run_case("AT13", dict(input=two))
    checked("AT13", len(r["assessments"]) == 2 and {s["basis"] for s in r["audit"]["scopes"]} == {"60000000"})
    fit = deepcopy(sample("FIT"))
    fit["items"][0].update(dependents="3", stock="40")
    lit = deepcopy(fit)
    lit["items"][0]["unit"] = "L_FOOD"
    r = run_case("AT23", dict(guided=fit, alternative=lit))
    checked(
        "AT23",
        [
            (
                k["assessments"][0]["calculations"][0]["raw_result"]["value"],
                k["assessments"][0]["calculations"][0]["raw_result"]["unit"],
            )
            for k in (r["baseline"], r["alternative"])
        ]
        == [("10.0", "KG_FOOD"), ("14.0", "L_FOOD")]
        and not r["comparisons"][0]["comparable"]
        and r["comparisons"][0]["delta"] is None,
    )
    herd = f.ternak()
    herd["herds"][0].update(husbandry="STALL_FED", purpose="RESALE")
    r = run_case("AT35", dict(input=herd))
    checked(
        "AT35",
        "trade" in r["classifications"][0]["candidate_category_ids"]
        and all(not a["calculations"] for a in r["assessments"]),
    )
    gold = sample("MET")
    alt = deepcopy(gold)
    alt["items"][0]["purpose"] = "RESALE"
    r = run_case("AT46", dict(guided=gold, alternative=alt))
    a, b = r["baseline"], r["alternative"]
    checked(
        "AT46",
        a["contexts"][0]["assessment_context_id"] != b["contexts"][0]["assessment_context_id"]
        and a["assessments"][0]["calculations"]
        and b["classifications"][0]["selected_category_id"] == "trade"
        and not b["assessments"][0]["calculations"],
    )
    with patch.object(PELLET, "call", side_effect=EngineError("worker timeout")), TestClient(APP) as client:
        reply = client.post("/v1/tasks/T3", json={"guided": sample("AGR")})
        checked(
            "AT49",
            reply.status_code == 503
            and reply.json()["execution_status"] == "FAILED"
            and "assessments" not in reply.json(),
        )
        (folder / "AT49.json").write_text(
            json.dumps(
                dict(injected="EngineError worker timeout", http=reply.status_code, response=reply.json())
            )
        )
    share = f.panen()
    share["harvests"][0]["quantity_scope"] = "OWNED_SHARE"
    share["harvests"][0]["owner"].update(relationship="JOINT", share_fraction="0.5")
    r = run_case("AT66", dict(input=share))
    checked("AT66", r["audit"]["scopes"][0]["basis"] == "653")
    (folder / "report.json").write_text(json.dumps(dict(PASS=passed), indent=2))


if __name__ == "__main__":
    run()
