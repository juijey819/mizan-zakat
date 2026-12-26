"""Versioned baseline resources and executable branch specifications."""

import json
from datetime import date
from decimal import Decimal

from .engine import ROOT

BASE = ROOT / "baseline"
PROFILE = "profile_ID_MAIN_v1"
DATASET = "ID-ACADEMIC-2026-v1"
FIT_ALT_PROFILE = "profile_ID_FIT_MUI65_v1"
HIST_2025_PROFILE = "profile_ID_BAZNAS_2025_v1"
LIV_BAZNAS_PROFILE = "profile_ID_BAZNAS_LIVESTOCK_v1"
SIM_PROFILE = "FIXTURE-PMA-AGR-1"
SIM_DATASET = "FIXTURE-AGR-1"
CALENDAR = "UMM_AL_QURA_HIJRIDATE_2_5_0"


def read(path):
    return json.loads((BASE / path).read_text(encoding="utf-8"))


from .kb import PARAMETERS, SOURCES, LIVESTOCK, METHODS, BRANCHES, REGIONS, FITRAH_TARIFFS, COMMODITIES

EVIDENCE = {p["source_id"]: p for p in read("knowledge/evidence_sources.json")}
PRIMARY = {p["source_id"]: p for p in read("evidence/primary_document_manifest.json")}


def method_for(category):
    return METHODS["categories"].get(category)


def registry_value(code, branch, day):
    parameter = PARAMETERS[code]
    start = parameter["valid_from_inclusive"]
    stop = parameter["valid_to_exclusive"]
    effective_branch = (
        "LIV_PMA_SUPPORTED_BAND"
        if branch == "LIV_BAZNAS_FIQH_ACTIVE" and code in {"P12", "P13", "P14", "P15"}
        else branch
    )
    available = (
        effective_branch in parameter["allowed_policy_branches"]
        and (
            parameter["activation_state"] == "STATIC"
            or (parameter["activation_state"] == "HISTORICAL_ONLY" and branch == "INC_BAZNAS_2025_GROSS")
        )
        and (start is None or date.fromisoformat(start[:10]) <= day)
        and (stop is None or day < date.fromisoformat(stop[:10]))
    )
    return Decimal(parameter["value_decimal"]) if available and parameter["value_decimal"] else None
