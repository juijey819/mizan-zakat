from collections import Counter
import json

from zakat.engine import ROOT
from zakat.kb import PASSAGES
from zakat.registry import SOURCES, read
from zakat.rules import RULES


def build(observed=None):
    observed = observed or {}
    trace = {x["rule_id"]: x for x in read("knowledge/rule_traceability_matrix.json")["rules"]}
    logical = []
    for item in read("ontology/rule_layer_map.json")["rules"]:
        ref = trace[item["rule_id"]]
        mapped = sorted(r["id"] for r in RULES.values() if item["rule_id"] in r["legacy"])
        logical.append(
            {
                "id": item["rule_id"],
                "domain": item["domain"],
                "responsibility": item["primary_layer"],
                "input": item["semantic_inputs"],
                "expected_output": item["original_outcome"],
                "source_ids": ref["source_ids"],
                "locator": ref["source_locator"],
                "unknown_source_ids": sorted(set(ref["source_ids"]) - set(SOURCES)),
                "contract": item["domain_contract"],
                "rules": mapped,
                "expected_tests": ref["legacy_cases"] + ref["new_acceptance_mentions"],
                "observed_tests": sorted({case for rule in mapped for case in observed.get(rule, [])}),
            }
        )
    report = {
        "logical_rules": logical,
        "counts": dict(Counter(x["responsibility"] for x in logical)),
        "concrete_rules": [
            {
                **r,
                "execution_status": "PASS" if r["id"] in observed else "NOT_RUN",
                "observed_tests": observed.get(r["id"], []),
                "evidence": [
                    trace[x]["source_locator"] if x in trace else PASSAGES[p]["locator"]
                    for x in r["legacy"]
                    for p in (r["passages"][:1] if x not in trace else [None])
                ],
            }
            for r in RULES.values()
        ],
        "baseline_acceptance": read("product/acceptance_tests.json")["tests"],
        "unresolved": read("knowledge/unresolved.json"),
    }
    (ROOT / "evaluation/rule-coverage.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    build()
