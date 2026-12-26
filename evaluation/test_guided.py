from zakat.forms import guided
from zakat.contracts import ContractError
from zakat.service import catalog
from pathlib import Path
from copy import deepcopy
import json

base = dict(synthetic=True, date="2026-12-13", muslim="TRUE", age="ADULT")
common = dict(
    owner="OWN",
    lawful="LAWFUL",
    held="2024-01-01",
    continuous="TRUE",
    complete="TRUE",
    proof_issuer="Lembaga contoh",
    proof_date="2026-03-20",
    proof_locator="Lampiran fakta uji sintetis",
    price="1000000",
    costs="NONE",
    rights="DOCUMENTED",
    amount="100000000",
)


def row(k, **extra):
    m = next(m for m in catalog()["modules"] if m["key"] == k)
    return dict(module=k, **{f["key"]: common[f["key"]] for f in m["fields"] if f["key"] in common}) | extra


samples = {
    "AGR": row("AGR", kind="PADDY", amount="653", quality="TRUE", irrigation="NATURAL_ONLY"),
    "FIT": row(
        "FIT",
        birth="BEFORE_RAMADAN",
        death="NONE",
        dependents="0",
        cutoff="2026-03-20T18:05",
        stock="20",
        needs="10",
        unit="KG_FOOD",
    ),
    "INC": row("INC", kind="SALARY", month="2026-11", received="2026-11-25", amount="10000000"),
    "MET": row("MET", kind="GOLD", purity="1", purpose="SAVING", amount="85"),
    "MON": row("MON", kind="BANK_BALANCE", minimum="90000000", since="2024-01-01", peak="1000000"),
    "TRD": row("TRD", fraction="1", cycle="2027-12-13", debt="0"),
    "IND": row("IND", fraction="1", cycle="2027-12-13", debt="0", kind="MANUFACTURING"),
    "LIV": row("LIV", kind="GOAT", husbandry="PUBLIC_GRAZING", purpose="BREEDING", amount="40"),
    "FSH": row("FSH", kind="CAPTURE"),
    "MIN": row("MIN"),
    "RIK": row("RIK", kind="OLD_DEPOSIT", heritage="FALSE"),
    "CORP": row(
        "CORP",
        legal_form="PT",
        kind="CORPORATE_TRADING_MANUFACTURING",
        calendar_basis="HIJRI",
        fraction="1",
        balance_mode="TOTAL",
        cycle="2027-12-13",
        debt="0",
    ),
    "SHARE": row("MON", kind="SHARE", intent="TRADING", issuerId="demo", issuer="FALSE", shares="150"),
}


def sample(key):
    return dict(base, items=[samples[key]]) | ({"date": "2026-03-21"} if key == "FIT" else {})


def run():
    from zakat.service import execute_task

    results = []
    for k in samples:
        r = execute_task("T3", {"guided": sample(k)})
        a = r["assessments"][0]
        print(k, a["status"], a["reason_codes"], [c["display_result"] for c in a["calculations"]], flush=True)
        results.append(
            dict(
                module=k, decision=a["decision_status"], amounts=[c["raw_result"] for c in a["calculations"]]
            )
        )
    Path("evaluation/guided.json").write_text(json.dumps(results, indent=2))
    assert all(x["decision"] == "ESTABLISHED" and x["amounts"] for x in results)


if __name__ == "__main__":
    run()
