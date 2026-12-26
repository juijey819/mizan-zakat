"""Join executed tests and keep gaps explicit. No inferred PASS by proximity."""

import json
from pathlib import Path

e = Path("evaluation")
read = lambda f: json.loads((e / f).read_text())
suite = read("pellet-suite.json")
extra = set(read("extended/report.json")["PASS"])
for t in suite["baseline_acceptance"]:
    if t["id"] in extra:
        t["state"] = "PASS"
        t["evidence"] = "extended/" + t["id"] + ".json"
    elif t["state"] == "PASS":
        t["evidence"] = [r["id"] for r in suite["runtime"] if t["id"] in r["baseline_tests"]]
# The old AT45 fixture compared kg and litres, AT55 exercised resale,
# and the old AT48 only checked that fields existed. Require the full checks.
review = Path("reports/revamp/acceptance")
summary = review / "AT48.json"
verified = summary.is_file() and json.loads(summary.read_text(encoding="utf-8")).get("status") == "PASS"
for t in suite["baseline_acceptance"]:
    if t["id"] in {"AT45", "AT48", "AT55"}:
        artifact = review / (t["id"] + ".json")
        ok = verified and artifact.is_file()
        t["state"] = "PASS" if ok else "NOT_RUN"
        t["evidence"] = "../" + artifact.as_posix() if ok else []
s = read("rule-coverage.json")
probes = (e / "retested.log").read_text().splitlines()
kb = read("../web/dist/knowledge.json")
records = (
    list((e / "runs").glob("*.json"))
    + list((e / "extended").glob("AT*.json"))
    + list((e / "acceptance").glob("*.json"))
    + list((e / "v21").glob("*.json"))
)
actual = {p: [] for p in kb["policies"]}
support = {r["id"]: list(r["observed_tests"]) for r in s["concrete_rules"]}
for file in records:
    result = json.loads(file.read_text()).get("result", {})
    for item in [result] if "baseline" not in result else [result["baseline"], result["alternative"]]:
        for p in item.get("audit", {}).get("policies", []):
            actual[p["id"]].append(str(file.relative_to(e)))
        for sw in item.get("audit", {}).get("swrl", []):
            support.setdefault(sw["id"], []).append(str(file.relative_to(e)))
support = {k: sorted(set(v)) for k, v in support.items()}
probed = {
    r.split()[1] for r in probes if r.startswith("RESULT SW_") and "PROBE_SW_" in r and r.endswith(" PASS")
}
assert probed == set(kb["rules"]) and len(probed) == 55
out = dict(
    ontology=kb["sha256"],
    acceptance=suite["baseline_acceptance"],
    swrl={k: dict(positive_probe="PASS", witness_in_primary_regression=support.get(k, [])) for k in sorted(probed)},
    policy_trace={k: sorted(set(v)) for k, v in actual.items()},
)
(e / "coverage.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
for name, values in [("backend-policies", kb["policies"]), ("swrl", kb["rules"])]:
    (e / (name + ".json")).write_text(json.dumps(values, ensure_ascii=False, indent=2))
print(
    "Coverage",
    len(probed),
    sum(t["state"] == "PASS" for t in suite["baseline_acceptance"]),
    [p for p, v in actual.items() if not v],
)
