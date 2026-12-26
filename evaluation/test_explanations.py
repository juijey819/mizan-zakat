"""Semantic regression of explanations against real, run-local Pellet evidence."""

import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from evaluation.fixtures_cases import uang, quantity, panen
from evaluation.test_guided import sample, samples
from evaluation.test_trace_consultation import validate
from zakat.service import execute_task

OUT = Path("reports/explanations")
DAY = "2026-12-15"


def stock(**changes):
    d = deepcopy(sample("SHARE"))
    d["date"] = DAY
    d["items"][0].update(dict(price="1500000", held="2026-12-01", sector="UNKNOWN" if changes.get("intent")=="LONG_TERM" else "TRADE") | changes)
    return d


def scenarios():
    for key in samples:
        yield key, "T3", {"guided": sample(key)}
    for name, changes in {
        "both": {}, "short": dict(amount="180000000"), "low": dict(held="2024-01-01"),
        "history": dict(held="", amount="180000000"), "purpose": dict(intent="UNKNOWN"),
        "sector": dict(intent="LONG_TERM"), "unsupported": dict(intent="LONG_TERM", sector="TRADE"),
        "profit": dict(intent="LONG_TERM", sector="SERVICES", net_profit="160000000", held="2024-01-01"),
        "no-profit": dict(intent="LONG_TERM", sector="INDUSTRY"),
        "no-price": dict(price=""), "coverage": dict(issuer="UNKNOWN", amount="180000000", held="2024-01-01"),
    }.items():
        yield name, "T3", {"guided": stock(**changes)}
    yield "agri-trading", "T3", {"guided": stock(sector="AGRICULTURE")}
    case = uang()
    case["market_observations"].append(dict(case["market_observations"][0], observation_id="other", value="1500000"))
    yield "conflict", "T3", {"input": case}
    case = uang()
    h = case["assets"][0]["history"]
    h["interval_minima"] = []
    for day, value in [("2026-05-01", "80000000"), ("2026-10-01", "100000000")]:
        o = dict(case["market_observations"][0], observation_id="gold" + day, at=day + "T12:00:00+07:00")
        case["market_observations"].append(o)
        h["observations"].append(dict(observation_id="saldo" + day, at=o["at"], quantity=quantity(value, "IDR"),
                                      price_record_ids=[o["observation_id"]], evidence_ids=[o["evidence_id"]]))
    yield "partial-history", "T3", {"input": deepcopy(case)}
    case["assets"] = case["assets"][:1]
    case["assets"][0]["quantity"] = quantity("100000000", "IDR")
    case["completeness_declarations"][0]["member_entity_ids"] = ["account-a"]
    yield "drop", "T3", {"input": deepcopy(case)}
    h["observations"][0]["price_record_ids"] = []
    case["market_observations"].append(dict(case["market_observations"][1], observation_id="disputed", value="800000"))
    yield "historical-conflict", "T3", {"input": case}
    multi = stock(intent="UNKNOWN")
    multi["items"].append(samples["AGR"])
    yield "groups", "T3", {"guided": multi}
    d = deepcopy(sample("FIT"))
    d["items"][0].update(stock="2", needs="5", death="BEFORE_CUTOFF")
    yield "fit-fail", "T3", {"guided": d}
    duplicate = panen()
    duplicate["harvests"].append(deepcopy(duplicate["harvests"][0]))
    duplicate["harvests"][1]["quantity"]["value"] = "700"
    yield "ambiguous", "T1", {"input": duplicate}
    future = deepcopy(sample("INC"))
    future["items"].append(dict(future["items"][0], kind="BONUS", amount="", receipt_status="EXPECTED", received="2026-12-28"))
    yield "expected", "T3", {"guided": future}
    yield "classification", "T1", {"guided": stock(intent="UNKNOWN")}
    yield "criteria", "T2", {"guided": stock()}
    yield "comparison", "T4", {"guided": stock(), "alternative": stock(amount="180000000", held="2024-01-01")}


def verify_links(result):
    steps = {s["step_id"]: s for s in result["reasoning_steps"]}
    refs = {p["passage_id"]: p for p in result["passages"]}
    for decision in result["classifications"] + result["assessments"]:
        record = decision["evidence"]
        for fact in record["inferred_facts"]:
            step = steps[fact["step_id"]]
            assert step["output_statement"] == fact["assertion"]
            assert step["engine_evidence_ref"] == result["run_id"] + ":Pellet"
        for evidence in [record] + [x["evidence"] for x in decision.get("criteria", [])]:
            for pointer in evidence.get("user_fact_pointers", evidence.get("asserted_fact_pointers", [])):
                value = result["audit"]["raw"]
                for part in pointer[1:].split("/"):
                    value = value[int(part)] if isinstance(value, list) else value[part]
            sources = evidence["source_passage_ids"]
            if isinstance(sources, dict):
                sources = [ref for topic in sources.values() for ref in topic]
            for ref in sources:
                assert refs[ref]["locator"] and refs[ref]["version_label"]


def verify(name, response):
    if name == "comparison":
        cmp, = response["comparisons"]
        assert Decimal(cmp["delta"]["value"]) == 4500000
        assert [x["run_id"] for x in cmp["evidence"]["depends_on"]] == [response[k]["run_id"] for k in ("baseline", "alternative")]
        for key in ("baseline", "alternative"):
            validate(response[key])
            verify_links(response[key])
        return
    r = response
    validate(r)
    verify_links(r)
    c = r["classifications"][0]
    if name in ("purpose", "classification", "sector", "unsupported"):
        assert not c["recommended_branch"] and not c["evidence"]["policy"]
        assert not any("proposedCategoryPolicy" in i["assertion"] for i in c["evidence"]["inferred_facts"])
    if name == "ambiguous":
        assert c["status"] == "AMBIGUOUS" and not c["selected_category_id"] and c["evidence"]["conflict"]
        assert c["evidence"]["asserted_fact_pointers"] == ["/harvests/0", "/harvests/1"]
        assert not r["assessments"]
        return
    if name == "classification":
        assert not r["assessments"] and len(c["follow_up_needed"]) == 1
        return
    for a in r["assessments"]:
        ev = a["evidence"]
        assert ev["depends_on"] and ev["inferred_facts"] and ev["asserted_fact_pointers"]
        assert ev["policy"] == a["category_policy_id"]
        for criterion in a["criteria"]:
            e = criterion["evidence"]
            if not ev["policy"] and criterion["criterion_id"] in ("nisab", "haul"):
                assert e["applicable"] is None and not e["required_condition"]
            else:
                assert e["applicable"] == (criterion["status"] != "NOT_APPLICABLE")
            assert e["source_passage_ids"] and e["user_fact_pointers"] and e["effect"]
        if a["decision_status"] == "UNDETERMINED":
            assert not a["calculations"]
    a = r["assessments"][0]
    ev = a["evidence"]
    conditions = {x["criterion_id"]: x["evidence"] for x in a["criteria"]}
    n, h = conditions["nisab"], conditions["haul"]
    actions = " ".join(ev["recommendations"])
    questions = [q["field_path"].split("/")[-1] for q in r["follow_up_questions"]]
    if name in samples:
        assert a["decision_status"] == "ESTABLISHED" and a["calculations"]
        assert not ev["failure_reasons"] and not ev["missing_facts"] and not questions and "Lengkapi" not in actions
        assert ev["basis_method"] and ev["method"]
        if name == "AGR":
            assert h["status"] == "NOT_APPLICABLE" and Decimal(a["calculations"][0]["raw_result"]["value"]) == Decimal("65.3")
            assert any("applicableRate → P10" in f["assertion"] for f in ev["inferred_facts"])
        if name == "SHARE":
            assert "TRADING" in ev["policy"] and "laba" not in actions and "tujuan" not in actions
    elif name in ("both", "criteria", "short", "low"):
        assert a["decision_status"] == "NOT_ESTABLISHED" and not questions
        assert len(ev["failure_reasons"]) == (2 if name in ("both", "criteria") else 1)
        assert n["status"] == ("SATISFIED" if name == "short" else "NOT_SATISFIED")
        assert h["status"] == ("SATISFIED" if name == "low" else "NOT_YET_SATISFIED")
        assert ("kurang" in actions) == (name != "short") and ("tahun Hijriah" in actions) == (name != "low")
        if name in ("both", "criteria"):
            assert n["derived_facts"] == dict(basis="100000000", threshold="127500000", unit="IDR",
                                               difference="-27500000", ratio_percent="78.43", shortfall="27500000")
            assert h["derived_facts"]["haul"][0]["elapsed_days"] == 14
            assert all(x in a["summary"] for x in ("78,43%", "Rp27.500.000", "14 hari", "tidak membuktikan"))
            assert not any(x in a["summary"] + actions for x in ("saldo turun", "2027-", "tujuan", "laba"))
            assert bool(a["calculations"]) == (name == "both")
    elif name == "expected":
        assert not questions and ev["operands"]["expected_amount_idr"] is None
        assert Decimal(a["calculations"][0]["raw_result"]["value"]) == 250000
        assert not any("Rp0" in rel["causal_effect"] for rel in r["asset_relationships"])
    elif name == "history":
        assert h["status"] == "UNKNOWN" and h["missing_facts"] == ["tanggal perolehan"] and "turun" not in h["reason"]
    elif name in ("purpose", "sector", "unsupported"):
        assert not ev["policy"] and not ev["basis_method"] and not r["audit"]["scopes"][0]["policy"]
        assert not any(p == "selectedCategoryPolicy" for session in r["audit"]["pellet"] for _, p, _ in session["assertions"])
        assert questions == {"purpose": ["holding_intent"], "sector": ["issuer_sector"], "unsupported": []}[name]
        assert not a["calculations"] and "laba" not in actions
    elif name == "agri-trading":
        assert not ev["policy"] and not a["calculations"] and a["readiness"] == "REVIEW_REQUIRED"
        assert any("proposedCategoryPolicy" in f["assertion"] for f in c["evidence"]["inferred_facts"])
        assert "C.1.e" in a["summary"] and not questions
    elif name == "profit":
        assert "LONGTERM" in ev["policy"] and not questions
        assert Decimal(a["calculations"][0]["raw_result"]["value"]) == 4000000
    elif name == "no-profit":
        assert questions == ["net_profit"] and h["status"] == "NOT_YET_SATISFIED"
    elif name == "no-price":
        assert h["status"] == "NOT_YET_SATISFIED" and n["missing_facts"] == ["harga emas per gram"]
    elif name == "coverage":
        assert questions == ["issuer_coverage"] and not a["calculations"]
    elif name == "conflict":
        assert n["status"] == "CONFLICT" and "Rp1.500.000" in n["reason"] and not a["calculations"]
    elif name == "historical-conflict":
        assert h["status"] == "CONFLICT" and n["status"] == "SATISFIED" and "terputus" not in h["reason"]
        assert not a["calculations"] and "2026-05-01" in h["reason"]
    elif name == "partial-history":
        assert h["status"] == "UNKNOWN" and "terputus" not in h["reason"]
    elif name == "drop":
        assert all(x in h["reason"] for x in ("2026-05-01", "Rp80.000.000", "Rp85.000.000", "2026-10-01"))
        assert h["status"] == "NOT_YET_SATISFIED" and not questions
    elif name == "groups":
        assert {x["decision_status"] for x in r["assessments"]} == {"ESTABLISHED", "UNDETERMINED"}
        assert r["totals"][0]["kind"] == "KNOWN_SUBTOTAL" and len(r["totals"][0]["excluded_assessment_ids"]) == 1
    elif name == "fit-fail":
        assert conditions["fitrah-time"]["status"] == conditions["fitrah-surplus"]["status"] == "NOT_SATISFIED"


def run():
    OUT.mkdir(exist_ok=True, parents=True)
    cases = list(scenarios())
    status = {k: "NOT_RUN" for k, _, _ in cases}
    for key, task, request in cases:
        record = {"task": task, "request": request}
        try:
            record["result"] = execute_task(task, request)
            verify(key, record["result"])
            status[key] = "PASS"
        except Exception:
            import traceback
            record["error"] = traceback.format_exc()
            print(record["error"])
            status[key] = "FAIL"
        print(status[key], key, flush=True)
        record["status"] = status[key]
        (OUT / f"{key}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        (OUT / "summary.json").write_text(json.dumps(status, indent=2))
    assert set(status.values()) == {"PASS"}


if __name__ == "__main__":
    run()
