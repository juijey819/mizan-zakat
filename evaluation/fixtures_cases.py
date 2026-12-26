"""Independent synthetic raw facts. Test expectations are in test_system.py."""

from copy import deepcopy
import json

from zakat.registry import CALENDAR, DATASET, PROFILE, read
from zakat.engine import ROOT

ASOF = "2026-12-13T12:00:00+07:00"
START = "2026-12-13T00:00:00+07:00"
END = "2026-12-14T00:00:00+07:00"
ACQUIRED = "2024-01-01T00:00:00+07:00"
RECENT = "2026-09-01T00:00:00+07:00"
EV = ["ev-example"]
EVIDENCE = {
    "evidence_id": EV[0],
    "kind": "TEST_FIXTURE",
    "description": "Fakta hipotetis untuk uji.",
    "source_id": None,
    "passage_id": None,
    "document_date": None,
    "issuer": None,
}
NO_COST = {"declaration": "NONE", "items": []}
LAWFUL = {
    "activity_description": "Kegiatan hipotetis yang halal.",
    "declared_lawfulness": "LAWFUL",
    "evidence_ids": EV,
}


def date_period(start=START, end=END, cal=None):
    return {
        "start": start,
        "end": end,
        "calendar": "HIJRI" if cal else "GREGORIAN",
        "calendar_dataset_id": cal,
        "coverage_declared": "COMPLETE",
    }


def person(id="subject-example", entity=False):
    return {
        "subject_id": id,
        "subject_type": "BUSINESS" if entity else "PERSON",
        "muslim_status": "TRUE",
        "business_muslim_ownership_fraction": "1" if entity else None,
        "age_role": "NOT_APPLICABLE" if entity else "ADULT",
        "guardian_subject_id": None,
        "evidence_ids": EV,
    }


def right(id="subject-example"):
    return {
        "subject_id": id,
        "relationship": "OWN",
        "share_fraction": "1",
        "disputed": "FALSE",
        "control_restricted": "FALSE",
    }


def base(subject=None, period=None, asof=ASOF):
    return {
        "schema_version": "1.0",
        "case_id": "case-example",
        "case_revision": 1,
        "context": {
            "assessment_at": asof,
            "timezone": "Asia/Jakarta",
            "jurisdiction_id": "ID",
            "institution_scope_id": None,
            "requested_profile_id": PROFILE,
            "parameter_dataset_id": DATASET,
            "period": period or date_period(cal=CALENDAR),
            "mode": "SIMULATION",
            "synthetic": True,
        },
        "subjects": [subject or person()],
        "evidence": [deepcopy(EVIDENCE)],
    }


def complete(case, domain, members, owner=None):
    case.setdefault("completeness_declarations", []).append(
        {
            "scope_id": "scope-" + domain + "-" + str(len(case.get("completeness_declarations", []))),
            "subject_id": owner or case["subjects"][0]["subject_id"],
            "domain_hint": domain,
            "period": deepcopy(case["context"]["period"]),
            "all_relevant_items_declared": "TRUE",
            "basis": "TEST_FIXTURE",
            "evidence_ids": EV,
            "member_entity_ids": members,
        }
    )


def quantity(value, unit):
    return {"value": value, "unit": unit}


def cash(value):
    return {"value": value, "currency": "IDR"}


def valuation(value, asof=ASOF):
    return {
        "amount": cash(value),
        "at": asof,
        "price_record_id": None,
        "basis_description": "Valuasi hipotetis porsi.",
        "evidence_ids": EV,
    }


def unknown_history(asof=ASOF):
    return {
        "start": asof,
        "end": asof,
        "granularity": "UNKNOWN",
        "coverage_declared": "UNKNOWN",
        "observations": [],
        "ownership_events": [],
        "evidence_ids": [],
    }


def historical(event=ACQUIRED, asof=ASOF):
    return {
        "start": event,
        "end": asof,
        "granularity": "EVERY_CHANGE",
        "coverage_declared": "COMPLETE",
        "observations": [],
        "ownership_events": [
            {
                "event_id": "acquired-example",
                "at": event,
                "event_kind": "ACQUIRED",
                "quantity": None,
                "counterparty_id": None,
                "evidence_ids": EV,
            }
        ],
        "evidence_ids": EV,
    }


def current_price(case, value="1000000", *, paddy=False):
    case.setdefault("market_observations", []).append(
        {
            "observation_id": "price-paddy" if paddy else "price-gold",
            "commodity": "PADDY" if paddy else "GOLD_MAAL",
            "at": case["context"]["assessment_at"],
            "value": value,
            "unit": "IDR_PER_KG_PADDY" if paddy else "IDR_PER_G_GOLD",
            "jurisdiction_id": "ID",
            "evidence_id": EV[0],
        }
    )


def panen(value="653", irrigation="NATURAL_ONLY"):
    raw = read("product/sample_case.json")
    raw["harvests"][0]["quantity"]["value"] = value
    raw["harvests"][0]["irrigation"] = irrigation
    return raw


def fitrah(unit="KG_FOOD", staple="16", birth=None):
    start, end = "2026-03-20T00:00:00+07:00", "2026-03-22T00:00:00+07:00"
    at, cutoff = "2026-03-21T08:00:00+07:00", "2026-03-20T18:05:00+07:00"
    case = base(period=date_period(start, end), asof=at)
    row = {
        "fitrah_request_id": "fitrah-example",
        "payer_subject_id": "subject-example",
        "persons": [
            {
                "person_id": "subject-example",
                "muslim_status": "TRUE",
                "birth_event": "AFTER_RAMADAN" if birth else "BEFORE_RAMADAN",
                "birth_at": birth,
                "death_event": "NONE",
                "death_at": None,
                "supporter_subject_id": "subject-example",
                "financial_independence": "TRUE",
                "relationship_to_supporter": "SELF",
                "evidence_ids": EV,
            }
        ],
        "available_resources": cash("500000"),
        "essential_needs": cash("200000"),
        "needs_description": "Kebutuhan pokok malam dan hari raya.",
        "requested_unit": unit,
        "food_kind": "Beras",
        "local_food_price_record_id": None,
        "local_cutoff_record_id": None,
        "local_tariff_record_id": None,
        "local_cutoff_at": cutoff,
        "local_cutoff_evidence_id": EV[0],
        "available_staple": quantity(staple, "KG_FOOD"),
        "necessary_staple": quantity("10", "KG_FOOD"),
    }
    case["fitrah_requests"] = [row]
    return case


def asset(id, kind="GOLD", value="85", unit="G_GOLD", subject="subject-example"):
    return {
        "asset_id": id,
        "snapshot_id": "snapshot-" + id,
        "snapshot_at": ASOF,
        "kind": kind,
        "purpose": "SAVING",
        "owner": right(subject),
        "source_facts": deepcopy(LAWFUL),
        "quantity": quantity(value, unit),
        "valuation": None,
        "history": historical(),
        "pledge": {
            "state": "NONE",
            "sharia_contract_declared": "UNKNOWN",
            "holder_subject_id": None,
            "ownership_retained": "UNKNOWN",
            "evidence_ids": [],
        },
        "metal": {"purity_fraction": "1", "use_pattern": "STORED", "certificate_evidence_ids": EV}
        if kind in {"GOLD", "SILVER"}
        else None,
        "security": None,
        "evidence_ids": EV,
    }


def logam(value="85", kind="GOLD", unit="G_GOLD"):
    case = base()
    case["assets"] = [asset("metal-example", kind, value, unit)]
    complete(case, "MET", ["metal-example"])
    return case


def uang(value="100000000", minimum="90000000"):
    case = base()
    ids = ["account-a", "account-b"]
    case["assets"] = [
        asset(ids[0], "BANK_BALANCE", "50000000", "IDR"),
        asset(ids[1], "CASH", str(int(value) - 50000000), "IDR"),
    ]
    complete(case, "MON", ids)
    current_price(case)
    case["assets"][0]["history"]["interval_minima"] = [
        {
            "interval_id": "balance-interval",
            "from": ACQUIRED,
            "to": ASOF,
            "scope_id": "scope-MON-0",
            "member_asset_ids": ids,
            "minimum_balance": quantity(minimum, "IDR"),
            "balance_coverage": "COMPLETE_INTERVAL",
            "maximum_threshold_record_id": "gold-history",
            "boundary_convention": "CLOSED_OPEN",
            "evidence_ids": EV,
            "description": "Minimum hipotetis interval.",
        }
    ]
    case["market_interval_observations"] = [
        {
            "observation_id": "gold-history",
            "from": ACQUIRED,
            "to": ASOF,
            "maximum_gold_price": "1000000",
            "unit": "IDR_PER_G_GOLD",
            "jurisdiction_id": "ID",
            "evidence_id": EV[0],
        }
    ]
    return case


def saham(covered=False):
    case = base()
    row = asset("share-example", "SHARE", "150", "SHARE")
    row["valuation"] = valuation("90000000") | {"price_record_id": "share-price-fixture"}
    row["security"] = {
        "instrument_kind": "SHARE",
        "holding_intent": "TRADING",
        "issuer_id": "issuer-fixture",
        "issuer_sector": "INDUSTRY",
        "sharia_evidence_ids": EV,
        "share_quantity": 150,
        "market_price_record_id": "share-price-fixture",
        "net_profit": None,
        "profit_definition": None,
        "issuer_coverage": {
            "declared": "TRUE" if covered else "FALSE",
            "subject_id": "subject-example" if covered else None,
            "asset_id": "share-example" if covered else None,
            "period": case["context"]["period"] if covered else None,
            "scope_description": "Cakupan synthetic hak, periode dan objek yang sama." if covered else None,
            "evidence_ids": EV if covered else [],
        },
    }
    case["assets"] = [row]
    complete(case, "MON", ["share-example"])
    current_price(case)
    return case


def usaha(activity="TRADE", value="100000000", debt="10000000"):
    case = base(person(entity=True))
    case["businesses"] = [
        {
            "business_id": "business-example",
            "subject_id": "subject-example",
            "activity": activity,
            "activity_description": "Aktivitas hipotetis.",
            "segments": [],
            "statement_id": "statement-example",
            "source_facts": deepcopy(LAWFUL),
            "evidence_ids": EV,
            "asset_rights": right(),
        }
    ]
    case["statements"] = [
        {
            "statement_id": "statement-example",
            "subject_id": "subject-example",
            "at": ASOF,
            "mode": "TOTAL",
            "current_asset_total": cash(value),
            "components": [],
            "current_liabilities": {
                "declaration": "LISTED",
                "items": [
                    {
                        "debt_id": "debt-example",
                        "kind": "BUSINESS_CURRENT",
                        "amount": cash(debt),
                        "due_at": "2027-01-01T12:00:00+07:00",
                        "evidence_ids": EV,
                    }
                ],
            },
            "net_profit_before_tax": None,
            "net_profit_definition": None,
            "normal_operating_cycle_end": "2027-12-13",
            "history": historical(),
            "evidence_ids": EV,
        }
    ]
    current_price(case)
    if activity == "BUSINESS_SERVICE":
        current_price(case, "7000", paddy=True)
    return case


def ternak(count=40, species="GOAT"):
    case = base()
    case["herds"] = [
        {
            "herd_id": "herd-example",
            "at": ASOF,
            "owner": right(),
            "species": species,
            "count": count,
            "husbandry": "PUBLIC_GRAZING",
            "purpose": "BREEDING",
            "history": historical(),
            "source_facts": deepcopy(LAWFUL),
            "evidence_ids": EV,
        }
    ]
    complete(case, "LIV", ["herd-example"])
    return case


def ikan(value="100000000"):
    case = base()
    case["fisheries"] = [
        {
            "fishery_id": "fishery-example",
            "at": ASOF,
            "owner": right(),
            "kind": "AQUACULTURE",
            "event_scope": "SINGLE_HARVEST",
            "yield_valuation": valuation(value),
            "costs": deepcopy(NO_COST),
            "source_facts": deepcopy(LAWFUL),
            "evidence_ids": EV,
        }
    ]
    current_price(case)
    return case


def tambang(value="100000000"):
    case = base()
    case["mining_records"] = [
        {
            "mining_id": "mine-example",
            "owner": right(),
            "mineral_description": "Mineral hipotetis",
            "rights_evidence_ids": EV,
            "rights_status": "DOCUMENTED",
            "output_valuation": valuation(value),
            "costs": deepcopy(NO_COST),
            "history": historical(),
            "source_facts": deepcopy(LAWFUL),
        }
    ]
    current_price(case)
    return case


def penghasilan(value="7640144", month=11):
    start, end = f"2026-{month:02d}-01T00:00:00+07:00", f"2026-{month + 1:02d}-01T00:00:00+07:00"
    at = f"2026-{month:02d}-25T12:00:00+07:00"
    case = base(period=date_period(start, end), asof=end)
    case["income_events"] = [
        {
            "event_id": "salary-example",
            "subject_id": "subject-example",
            "received_at": at,
            "kind": "SALARY",
            "amount_gross": cash(value),
            "source_description": "Gaji sintetis",
            "source_facts": deepcopy(LAWFUL),
            "digital_activity_description": None,
            "evidence_ids": EV,
        }
    ]
    complete(case, "INC", ["salary-example"])
    return case


def rikaz(value="10000000"):
    case = base()
    case["found_objects"] = [
        {
            "found_object_id": "found-example",
            "found_at": ASOF,
            "subject_id": "subject-example",
            "context": "OLD_DEPOSIT",
            "context_description": "Asal didokumentasikan dalam fixture.",
            "heritage_suspected": "FALSE",
            "legal_right_status": "DOCUMENTED",
            "legal_right_evidence_ids": EV,
            "legal_share_valuation": valuation(value),
            "evidence_ids": EV,
            "source_facts": deepcopy(LAWFUL),
        }
    ]
    return case


if __name__ == "__main__":
    examples = {
        "panen": panen(),
        "fitrah": fitrah(),
        "penghasilan": penghasilan(),
        "logam": logam(),
        "uang": uang(),
        "niaga": usaha(),
        "ternak": ternak(),
        "ikan": ikan(),
        "tambang": tambang(),
        "industri": usaha("MANUFACTURING"),
        "rikaz": rikaz(),
    }
    for name, case in examples.items():
        (ROOT / "evaluation/fixtures" / (name + ".json")).write_text(
            json.dumps(case, ensure_ascii=False, indent=2) + "\n"
        )
