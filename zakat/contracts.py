"""Closed-world validation for public raw facts and the canonical result."""

from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo
from jsonschema import Draft202012Validator, FormatChecker

from .kb import REGION_BY_CODE
from .registry import FIT_ALT_PROFILE, HIST_2025_PROFILE, LIV_BAZNAS_PROFILE, PROFILE, DATASET, SIM_PROFILE, SIM_DATASET, read

INPUT = read("product/input_schema.json")
OUTPUT = read("product/output_schema.json")
OUTPUT["properties"]["audit"] = {
    "type": "object",
    "required": ["pellet", "raw", "policies", "swrl", "scopes", "normalized"],
}
SCENARIO = read("product/scenario_schema.json")
ID = INPUT["$defs"]["id"]
OUTPUT["$defs"]["assessment"]["properties"]["category_policy_id"] = {"anyOf": [ID, {"type": "null"}]}
# Existing stored runs may predate structured explanations.
for record, fields in {
    "classification": "decision_id task scope asserted_fact_pointers inferred_facts source_passage_ids policy missing_facts conflict",
    "assessment": ("decision_id scope tasks asserted_fact_pointers assumptions inferred_facts policy method basis_method "
                   "condition_ids failure_reasons missing_facts operands calculations parameters source_passage_ids "
                   "operational_policies depends_on recommendations"),
    "criterion": ("name applicable status user_fact_pointers derived_facts required_condition reason missing_facts "
                  "source_passage_ids effect"),
    "comparison": "decision_id task policy version source_passage_ids depends_on comparable delta reason_codes",
}.items():
    OUTPUT["$defs"][record]["properties"]["evidence"] = {"type": "object", "required": fields.split()}
OUTPUT["$defs"]["criterion"]["properties"]["evidence"]["properties"] = {
    "applicable": {"type": ["boolean", "null"]},
    "status": {"enum": ["SATISFIED", "NOT_SATISFIED", "NOT_YET_SATISFIED", "UNKNOWN", "NOT_APPLICABLE", "CONFLICT"]},
    "source_passage_ids": {"type": "array", "minItems": 1, "items": ID},
    "reason": {"type": "string", "minLength": 1},
}
DT = {"type": "string", "format": "date-time"}
DEC = INPUT["$defs"]["decimal"]
OUTPUT["$defs"]["issue"]["properties"]["policy_ids"] = {"type": "array", "items": ID}
OUTPUT["$defs"]["issue"]["properties"]["assessment_id"] = {"anyOf": [ID, {"type": "null"}]}
for kind in ("decimal", "signed_decimal"):
    INPUT["$defs"][kind]["maxLength"] = 75


def strict(properties, required=None):
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": properties,
        "required": list(properties if required is None else required),
    }


INPUT["properties"]["context"]["properties"]["region_code"] = {"anyOf": [ID, {"type": "null"}]}
INPUT["properties"]["context"]["properties"]["use_admin_price"] = {"anyOf": [{"type": "boolean"}, {"type": "null"}]}
INPUT["properties"]["market_observations"] = {
    "type": "array",
    "maxItems": 500,
    "items": strict(
        {
            "observation_id": ID,
            "commodity": {
                "enum": [
                    "GOLD_MAAL",
                    "SILVER_999",
                    "PADDY",
                    "CORN",
                    "RICE_MEDIUM",
                    "RICE_PREMIUM",
                    "CATTLE",
                    "GOAT_SHEEP",
                ]
            },
            "at": DT,
            "value": DEC,
            "unit": {
                "enum": [
                    "IDR_PER_G_GOLD",
                    "IDR_PER_G_SILVER",
                    "IDR_PER_KG_PADDY",
                    "IDR_PER_KG_FOOD",
                    "IDR_PER_HEAD",
                ]
            },
            "jurisdiction_id": ID,
            "region_code": {"anyOf": [ID, {"type": "null"}]},
            "evidence_id": ID,
        },
        required=["observation_id", "commodity", "at", "value", "unit", "jurisdiction_id", "evidence_id"],
    ),
}
INPUT["properties"]["market_interval_observations"] = {
    "type": "array",
    "maxItems": 100,
    "items": strict(
        {
            "observation_id": ID,
            "from": DT,
            "to": DT,
            "maximum_gold_price": DEC,
            "unit": {"const": "IDR_PER_G_GOLD"},
            "jurisdiction_id": ID,
            "evidence_id": ID,
        }
    ),
}
INPUT["properties"]["conversion_records"] = {
    "type": "array",
    "maxItems": 100,
    "items": strict(
        {
            "conversion_record_id": ID,
            "source_commodity": {"type": "string"},
            "source_unit": {"enum": ["KG_FOOD", "L_FOOD", "KG_PADDY", "IDR"]},
            "target_unit": {"enum": ["KG_PADDY", "IDR"]},
            "factor": DEC,
            "valid_from": DT,
            "valid_to": DT,
            "evidence_ids": {"type": "array", "items": ID, "minItems": 1},
        }
    ),
}
INPUT["$defs"]["found_object"]["properties"]["source_facts"] = {"$ref": "#/$defs/source_facts"}
INPUT["$defs"]["found_object"]["properties"]["land_ownership"] = {
    "enum": ["OWN_LAND", "OTHER_PERSON_LAND", "PUBLIC_OR_STATE_LAND", "UNKNOWN"]
}
INPUT["$defs"]["found_object"]["properties"]["identifiable_owner"] = {
    "enum": ["TRUE", "FALSE", "UNKNOWN"]
}
INPUT["$defs"]["income_event"]["properties"]["received_at"]["type"] = ["string", "null"]
INPUT["$defs"]["income_event"]["properties"]["kind"]["enum"] = [
    "SALARY",
    "BONUS",
    "THR",
    "COMMISSION",
    "ALLOWANCE",
    "PROFESSIONAL_FEE",
    "FREELANCE",
    "DIGITAL_INCOME",
    "INTERNAL_TRANSFER",
    "LOAN_PROCEED",
    "OTHER",
    "UNKNOWN",
]
INPUT["$defs"]["business"]["properties"]["asset_rights"] = {"$ref": "#/$defs/owner"}
INPUT["$defs"]["business"]["properties"]["activity"] = {
    "enum": [
        "TRADE",
        "MANUFACTURING",
        "BUSINESS_SERVICE",
        "MIXED",
        "CORPORATE_TRADING_MANUFACTURING",
        "CORPORATE_SERVICE_PROFIT",
        "UNKNOWN",
    ]
}
INPUT["$defs"]["business"]["properties"]["entity_kind"] = {"enum": ["BUSINESS", "CORPORATE", "UNKNOWN"]}
INPUT["$defs"]["business"]["properties"]["corporate_legal_form"] = {
    "enum": ["PT", "CV", "KOPERASI", "SYIRKAH", "UNKNOWN"]
}
INPUT["$defs"]["business"]["properties"]["entity_zakat_settled"] = {"enum": ["TRUE", "FALSE", "UNKNOWN"]}
INPUT["$defs"]["business"]["properties"]["corporate_tax_deductible"] = {"enum": ["TRUE", "FALSE", "UNKNOWN"]}
INPUT["$defs"]["statement"]["properties"]["calendar_basis"] = {"enum": ["HIJRI", "GREGORIAN", "UNKNOWN"]}
INPUT["$defs"]["statement"]["properties"]["sector_code"] = {
    "enum": [
        "TRADING",
        "MANUFACTURING",
        "PROPERTY_SALE",
        "FINANCE_INVESTMENT",
        "SERVICES",
        "HEALTHCARE",
        "PROPERTY_RENTAL",
        "AGRIBUSINESS",
        "UNKNOWN",
    ]
}
INPUT["$defs"]["statement_component"]["properties"]["kind"]["enum"] = [
    "CASH",
    "INVENTORY",
    "RECEIVABLE",
    "SHORT_TERM_INVESTMENT",
    "OTHER_CURRENT",
    "FIXED_OPERATIONAL",
    "FIXED_FOR_SALE",
    "RESTRICTED_GUARANTEE",
    "PREPAID_EXPENSE",
    "DAMAGED_INVENTORY",
    "NON_HALAL_INTEREST",
    "INVESTMENT_PROPERTY",
]
INPUT["$defs"]["debt"]["properties"]["kind"]["enum"] = [
    "PERSONAL",
    "BUSINESS_CURRENT",
    "BUSINESS_LONG_TERM",
    "TAX_PAYABLE",
    "LONG_TERM_CURRENT_PORTION",
    "CUSTOMER_ADVANCE",
    "UNKNOWN",
]
INPUT["$defs"]["herd"]["properties"]["policy_table_version"] = {"anyOf": [{"type": "string", "maxLength": 120}, {"type": "null"}]}
INPUT["$defs"]["history"]["properties"].update({
    "balance_pattern": {"enum": ["ALWAYS_ABOVE", "DROPPED_BELOW"]},
    "recovered_on": {"type": "string", "format": "date"},
})
fit = INPUT["$defs"]["fitrah"]["properties"]
fit["local_cutoff_at"] = DT
fit["local_cutoff_evidence_id"] = ID
fit["local_tariff_region_code"] = {"anyOf": [ID, {"type": "null"}]}
fit["surplus_declared"] = {"enum": ["TRUE", "FALSE", "UNKNOWN"]}
for key in ("available_staple", "necessary_staple"):
    fit[key] = {"$ref": "#/$defs/quantity"}
person = INPUT["$defs"]["fitrah_person"]["properties"]
person["support_observations"] = {"type": "array", "items": ID}

for value in OUTPUT["$defs"].values():
    if "decision_status" in value.get("properties", {}):
        value["properties"]["status"] = {"type": "string"}
VALIDATORS = {
    name: Draft202012Validator(s, format_checker=FormatChecker())
    for name, s in [("case", INPUT), ("result", OUTPUT), ("scenario", SCENARIO)]
}

ENTITY_IDS = {
    "subjects": "subject_id",
    "assets": "asset_id",
    "fitrah_requests": "fitrah_request_id",
    "statements": "statement_id",
    "harvests": "harvest_id",
    "herds": "herd_id",
    "fisheries": "fishery_id",
    "mining_records": "mining_id",
    "businesses": "business_id",
    "income_events": "event_id",
    "found_objects": "found_object_id",
    "event_links": "link_id",
    "evidence": "evidence_id",
    "market_observations": "observation_id",
    "market_interval_observations": "observation_id",
    "completeness_declarations": "scope_id",
}


class ContractError(ValueError):
    def __init__(self, code, message, pointers=()):
        super().__init__(message)
        self.code, self.pointers = code, list(pointers)


def schema_validate(kind, obj):
    error = next(VALIDATORS[kind].iter_errors(obj), None)
    if error:
        path = "/" + "/".join(str(y).replace("~", "~0").replace("/", "~1") for y in error.absolute_path)
        raise ContractError("SCHEMA_INVALID", "Struktur atau nilai tidak sesuai kontrak.", [path])


def timestamp(raw):
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


def validate_case(case):
    schema_validate("case", case)
    ctx = case["context"]
    if ctx["jurisdiction_id"] != "ID":
        raise ContractError("DATASET_PROFILE_MISMATCH", "Profil hanya tersedia untuk Indonesia.")
    pairs = {(PROFILE, DATASET)}
    if ctx["requested_profile_id"] == FIT_ALT_PROFILE and case.get("fitrah_requests"):
        pairs.add((FIT_ALT_PROFILE, DATASET))
    if ctx["requested_profile_id"] == HIST_2025_PROFILE and case.get("income_events"):
        pairs.add((HIST_2025_PROFILE, DATASET))
    if ctx["requested_profile_id"] == LIV_BAZNAS_PROFILE and case.get("herds"):
        pairs.add((LIV_BAZNAS_PROFILE, DATASET))
    if ctx["synthetic"] and ctx["mode"] == "SIMULATION":
        pairs.add((SIM_PROFILE, SIM_DATASET))
    if (ctx["requested_profile_id"], ctx["parameter_dataset_id"]) not in pairs:
        raise ContractError(
            "DATASET_PROFILE_MISMATCH", "Profil dan dataset tidak cocok atau belum tersedia.", ["/context"]
        )
    if ctx.get("region_code") and ctx["region_code"] not in REGION_BY_CODE:
        raise ContractError("SCHEMA_INVALID", "Kode wilayah konteks tidak dikenal.", ["/context/region_code"])
    if (ctx["mode"] == "SIMULATION") != ctx["synthetic"]:
        raise ContractError("MODE_MISMATCH", "Simulasi memerlukan penandaan data sintetis.", ["/context"])
    if ctx["synthetic"] is False and any(e["kind"] == "TEST_FIXTURE" for e in case.get("evidence", [])):
        raise ContractError("FIXTURE_FORBIDDEN", "Bukti sintetis memerlukan mode simulasi.", ["/evidence"])
    local = ZoneInfo(ctx["timezone"])
    when = timestamp(ctx["assessment_at"])
    if when.utcoffset() != when.astimezone(local).utcoffset():
        raise ContractError(
            "TIMEZONE_MISMATCH", "Offset asesmen harus sesuai zona waktu lokal.", ["/context/assessment_at"]
        )
    period = ctx["period"]
    if timestamp(period["start"]) >= timestamp(period["end"]):
        raise ContractError(
            "PERIOD_INVALID", "Awal periode harus sebelum akhir periode.", ["/context/period"]
        )
    if sum(len(case.get(key, [])) for key in ENTITY_IDS) > 250:
        raise ContractError("CASE_LIMIT", "Satu kasus dibatasi 250 entri.")
    known_subjects = {s["subject_id"] for s in case["subjects"]}
    known_evidence = {e["evidence_id"] for e in case.get("evidence", [])}
    validate_references(case, known_subjects, known_evidence)
    members = {row[id_key] for collection, id_key in ENTITY_IDS.items() for row in case.get(collection, [])}
    for i, declaration in enumerate(case.get("completeness_declarations", [])):
        listed = declaration.get("member_entity_ids", [])
        if len(listed) != len(set(listed)) or set(listed) - members:
            raise ContractError(
                "UNKNOWN_GROUP_MEMBER",
                "Daftar anggota scope harus menunjuk entri unik di kasus.",
                [f"/completeness_declarations/{i}/member_entity_ids"],
            )
    for i, s in enumerate(case.get("statements", [])):
        if (s["mode"] == "TOTAL" and s["components"]) or (
            s["mode"] == "COMPONENTS" and s["current_asset_total"] is not None
        ):
            raise ContractError(
                "STATEMENT_MODE_CONFLICT",
                "Pilih Total atau Komponen aktiva, hanya satu mode.",
                [f"/statements/{i}"],
            )


def validate_references(node, subjects, evidence, at=""):
    if isinstance(node, list):
        for i, item in enumerate(node):
            validate_references(item, subjects, evidence, f"{at}/{i}")
    if not isinstance(node, dict):
        return
    for key, value in node.items():
        pointer = f"{at}/{key}"
        if (
            key in {"share_fraction", "purity_fraction", "business_muslim_ownership_fraction"}
            and value is not None
        ):
            if Decimal(value) > 1:
                raise ContractError("FRACTION_OUT_OF_RANGE", "Fraksi harus antara nol dan satu.", [pointer])
        subject_ref = key in {
            "subject_id",
            "payer_subject_id",
            "supporter_subject_id",
            "guardian_subject_id",
            "holder_subject_id",
        }
        if subject_ref and value is not None and value not in subjects:
            raise ContractError("UNKNOWN_SUBJECT", "ID subjek tidak ditemukan pada kasus ini.", [pointer])
        evidence_ref = key.endswith("evidence_ids") or key == "support_observations"
        ids = value if evidence_ref else ([value] if key in {"local_cutoff_evidence_id"} else [])
        if key == "evidence_id" and at.startswith(
            ("/market_observations/", "/market_interval_observations/")
        ):
            ids = [value]
        if ids and any(x not in evidence for x in ids):
            raise ContractError("UNKNOWN_EVIDENCE", "ID bukti tidak ditemukan pada kasus ini.", [pointer])
        validate_references(value, subjects, evidence, pointer)
