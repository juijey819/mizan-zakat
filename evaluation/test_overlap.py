"""T4 guards for potentially overlapping economic scopes under PMA 52/2014."""

from evaluation.fixtures_cases import saham, uang
from zakat.engine import ROOT
from zakat.reasoner import evaluate
import json


def run():
    groups = uang()
    groups["assets"] += saham()["assets"]
    groups["completeness_declarations"][0]["member_entity_ids"].append("share-example")
    overlap = uang()
    overlap["event_links"] = [
        {
            "link_id": "overlap-example",
            "from_id": "account-a",
            "to_id": "account-b",
            "kind": "SAME_ECONOMIC_ASSET",
            "at": overlap["context"]["assessment_at"],
            "amount": None,
            "evidence_ids": ["ev-example"],
        }
    ]
    rows = []
    for name, case, count, code in [
        ("mon-mixed-policy-guard", groups, 2, "MONETARY_GROUP_METHOD_REVIEW"),
        ("mon-economic-overlap", overlap, 1, "ECONOMIC_ASSET_OVERLAP"),
    ]:
        result = evaluate(case)
        assert len(result["assessments"]) == count
        assert all(
            a["decision_status"] == "UNDETERMINED" and code in a["reason_codes"] and not a["calculations"]
            for a in result["assessments"]
        ), result["assessments"]
        (ROOT / "evaluation/runs" / (name + ".json")).write_text(
            json.dumps({"input": case, "result": result}, ensure_ascii=False, indent=2) + "\n"
        )
        rows.append({"id": name, "domain": "MON", "tasks": ["T2", "T3", "T4"], "state": "PASS"})
        print("PASS", name)
    (ROOT / "evaluation/overlap-report.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    run()
