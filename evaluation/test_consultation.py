"""Regression from guided facts to Pellet decisions, with replayable evidence."""
from decimal import Decimal
import json
from pathlib import Path

from zakat.service import execute_task


def verify_example(r, expected):
    assert {tuple(c["classified_entity_ids"]): c["selected_category_id"] for c in r["classifications"]} == {
        (f"item-{i}",): category for i, category in enumerate(expected["classifications"], 1)
    }
    income, money = [next(a for a in r["assessments"] if a["category_id"] == k) for k in ("income", "money")]
    scopes = {s["assessment"]: s for s in r["audit"]["scopes"]}
    assert income["decision_status"] == "ESTABLISHED"
    assert scopes[income["assessment_id"]]["basis"] == expected["income_basis"]
    assert Decimal(income["calculations"][0]["raw_result"]["value"]) == Decimal(expected["income_due"])
    assert money["decision_status"] == expected["money_decision"] and not money["calculations"]
    personal = scopes[money["assessment_id"]]
    assert personal["basis"] == expected["money_basis"]
    assert personal["operands"]["custody_excluded_from_reported_balance"] == expected["custody"]
    assert len(r["totals"]) == 1 and r["totals"][0]["kind"] == expected["total_kind"]
    assert money["assessment_id"] in r["totals"][0]["excluded_assessment_ids"]
    assert any("history" in q["field_path"] for q in r["follow_up_questions"])


def run():
    example = json.loads(Path("tests/fixtures/consultation.json").read_text())
    target = Path("reports/revamp/cases")
    target.mkdir(parents=True, exist_ok=True)
    failures = []
    def check(name, items, assertion, task="T3", **changes):
        guided = dict(date=example["date"], age="ADULT", muslim="TRUE", items=items)
        request = {"guided": guided, **changes}
        record = {"task": task, "input": request, "status": "FAIL"}
        try:
            result = record["result"] = execute_task(task, request)
            assert assertion(result) is not False
            record["status"] = "PASS"
        except Exception as exc:
            import traceback
            record["error"] = traceback.format_exc()
            print(record["error"])
            failures.append(name)
        (target / (name+".json")).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        print(record["status"], name, flush=True)

    items = example["items"]
    check("benchmark", items, lambda r: verify_example(r, example["expected"]))
    account = dict(items[2], amount="180000000", held="2024-01-01", continuous="TRUE",
                   price="1500000", balance_reset="DROPPED_BELOW", document="Illustrative quote 14 Dec 2026")
    def unknown(r):
        return (r["assessments"][0]["decision_status"] == "UNDETERMINED"
                and not r["assessments"][0]["calculations"])
    check("recovery-unknown", [account], lambda r: unknown(r) and
          not r["audit"]["raw"]["assets"][0]["history"]["observations"] and
          any(q["field_path"].endswith("recovered_on") for q in r["follow_up_questions"]))
    check("recovery-recent", [dict(account, recovery_date="2026-10-01")], lambda r:
          r["assessments"][0]["decision_status"] == "NOT_ESTABLISHED" and
          r["audit"]["scopes"][0]["operands"]["haul_reset_at"] == "2026-10-01")
    stable = dict(account, balance_reset="ALWAYS_ABOVE")
    check("no-document", [dict(stable, document="")], lambda r:
          all(e["kind"] == "SELF_REPORT" for e in r["audit"]["raw"]["evidence"]) and
          r["assessments"][0]["decision_status"] == "ESTABLISHED" and
          Decimal(r["assessments"][0]["calculations"][0]["raw_result"]["value"]) == 4500000 and
          r["audit"]["scopes"][0]["operands"]["price_source"] == "SELF_REPORT")
    check("one-history-two-accounts", [stable, dict(items[3], held="2024-01-01", continuous="TRUE")], unknown)
    check("missing-date", [dict(items[0], received="")], lambda r:
          unknown(r) and r["audit"]["raw"]["income_events"][0]["received_at"] is None)
    check("missing-purpose", items[:2]+[dict(module="MET",kind="GOLD",amount="100",purity="1",owner="OWN",lawful="LAWFUL")],
          lambda r: r["totals"][0]["kind"] == "KNOWN_SUBTOTAL" and Decimal(r["totals"][0]["amount"]["value"]) == 200000)
    check("three-payments", [items[0], items[1], dict(items[1], received="2026-12-13"),
          dict(items[1], received="2027-01-02", receipt_status="EXPECTED")],
          lambda r: Decimal(r["assessments"][0]["calculations"][0]["raw_result"]["value"]) == 250000)
    crop = dict(module="AGR", kind="PADDY", harvest_unit="TON", harvested_on="2026-12-12",
                amount="0,653", irrigation="NATURAL_ONLY", quality="TRUE", costs="NONE", owner="OWN", complete="TRUE", lawful="LAWFUL")
    check("harvest-ton", [crop], lambda r: Decimal(r["assessments"][0]["calculations"][0]["raw_result"]["value"]) == Decimal("65.3")
          and any(["assessment-1", "applicableRate", "P10"] in p["observed"]
                  for p in r["audit"]["pellet"] if p["phase"] == "T2_criteria_swrl")
          and any(w["run_id"] == r["run_id"] and w["rule_id"] == "SW_R035" and
                  w["variable_bindings"]["rate"] == "P10" and w["antecedent_fact_ids"] and w["head_assertion_ids"]
                  for s in r["reasoning_steps"] if (w := s["witness"])))
    check("industrial-components", [dict(module="IND",kind="MANUFACTURING",balance_mode="COMPONENTS",
          fraction="1", raw_materials="150000000", finished_goods="100000000", operating_cash="0", receivables="0",
          fixed_operational="500000000", debt="0", cycle="2026-12-31", price="2000000",
          held="2024-01-01",continuous="TRUE",owner="OWN",lawful="LAWFUL",document="Illustrative statement 14 Dec 2026")],
          lambda r: Decimal(r["assessments"][0]["calculations"][0]["raw_result"]["value"]) == 6250000)
    if failures:
        raise AssertionError(failures)


if __name__ == "__main__":
    run()
