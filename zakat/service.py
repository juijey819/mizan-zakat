from .forms import modules, COMMON, RELATIONS, guided, MASTER_CASE_TEMPLATE
from .kb import (
    HASH,
    POLICIES,
    PARAMETERS,
    SOURCES,
    PASSAGES,
    BRANCHES,
    METHODS,
    RULES,
    graph,
    Z,
    ids,
    name,
    text,
    terms,
    RDFS,
    LIVESTOCK,
    REGIONS,
    FITRAH_TARIFFS,
    COMMODITIES,
)
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from uuid import uuid4

from .registry import PROFILE, DATASET, FIT_ALT_PROFILE, HIST_2025_PROFILE, LIV_BAZNAS_PROFILE, read
from .contracts import ContractError
from .engine import PELLET, PELLET_POOL
from .reasoner import evaluate, compare, scenario_case
from .education import build_education


@lru_cache
def catalog():
    logical = [
        dict(
            id=text(s, Z.logicalRuleID),
            label=text(s, RDFS.label),
            outcome=text(s, Z.logicalRuleExpectedOutcome),
            rules=terms(s, Z.logicalRuleImplementedByRule),
            sources=terms(s, Z.logicalRuleCitesPassage),
        )
        for s in ids(Z.LogicalKnowledgeRule)
    ]
    return dict(
        version="2.1.0",
        sha256=HASH,
        profile=PROFILE,
        dataset=DATASET,
        profiles=[
            dict(
                id=PROFILE,
                label="Standar Operasional Indonesia & BAZNAS 2026 (Bawaan Umum)",
                effective="Penghasilan SK 15/2026 (mulai 21 Feb 2026), Fitrah SK 14/2026, & PMA 52/2014",
            ),
            dict(
                id=LIV_BAZNAS_PROFILE,
                label="Peternakan Indonesia BAZNAS & Hadis 30/40 (Otomatis aktif di formulir ternak)",
                effective="Sapi 30–129, Kerbau 30–89, Domba 40–400, Kambing 40+, Unta 5–129",
            ),
            dict(
                id=HIST_2025_PROFILE,
                label="[Mode Akademik] Historis Penghasilan 2025 (SK BAZNAS No. 13/2025)",
                effective="1 Januari 2025 s.d. 20 Februari 2026 (Rp7.140.498/bln)",
            ),
            dict(
                id=FIT_ALT_PROFILE,
                label="[Mode Akademik] Pembanding Fitrah Fatwa MUI No. 65 Tahun 2022",
                effective="Estimasi bersyarat 2,7 kg beras per jiwa",
            ),
        ],
        modules=list(modules.values()),
        common=COMMON,
        relation=RELATIONS,
        competency_matrix=read("knowledge/competency_matrix_v2.json"),
        master_case_template=MASTER_CASE_TEMPLATE,
        policies=POLICIES,
        rules=RULES,
        parameters=PARAMETERS,
        passages=PASSAGES,
        sources=SOURCES,
        logical=logical,
        methods=METHODS,
        bands=LIVESTOCK,
        regions=REGIONS,
        regional_fitrah_tariffs=FITRAH_TARIFFS,
        commodities=COMMODITIES,
        parametersToPassages={
            k: terms(Z[k], Z.parameterEvidence) for k in [*PARAMETERS, *[v["band_id"] for v in LIVESTOCK]]
        },
        education=build_education(PARAMETERS, LIVESTOCK, SOURCES, PASSAGES, METHODS),
    )


def execute_task(task, payload):
    if task not in ("T1", "T2", "T3", "T4"):
        raise ContractError("SCHEMA_INVALID", "Pilih T1 sampai T4.")
    if set(payload) - {"input", "guided", "alternative", "scenario", "comparison_kind"} or ("guided" in payload) == (
        "input" in payload
    ):
        raise ContractError("SCHEMA_INVALID", "Kirim satu input mentah atau formulir.")
    if task != "T4" and ("alternative" in payload or "scenario" in payload):
        raise ContractError("SCHEMA_INVALID", "Perubahan fakta hanya pada T4.")
    case = guided(payload["guided"]) if "guided" in payload else payload["input"]
    if "alternative" in payload:
        if "guided" not in payload:
            raise ContractError(
                "SCENARIO_TARGET",
                "Perbandingan formulir terpandu memerlukan entri dasar terpandu.",
            )
        other = guided(payload["alternative"])
    if task != "T4":
        result = evaluate(case, task=task)
        if "guided" in payload:
            result["audit"]["submitted_form"] = payload["guided"]
        return result
    if "alternative" in payload and "scenario" in payload:
        raise ContractError("SCHEMA_INVALID", "Pilih satu perubahan atau profil.")
    if "alternative" not in payload and "scenario" not in payload:
        result = evaluate(case, task=task)
        if "guided" in payload:
            result["audit"]["submitted_form"] = payload["guided"]
        return result
    base_run_id = f"run-{uuid4().hex[:20]}"
    if "alternative" in payload:
        alternative = other
        kind = payload.get("comparison_kind") or "FACT_CHANGE"
    else:
        scenario = payload["scenario"]
        if not isinstance(scenario, dict):
            raise ContractError("SCHEMA_INVALID", "Skenario tidak valid.")
        scenario = scenario | dict(
            baseline_run_id=base_run_id, baseline_case_revision=case["case_revision"]
        )
        alternative = scenario_case(case, scenario)
        kind = scenario["comparison_kind"]
    if "call" not in PELLET.__dict__ and PELLET_POOL.size > 1:
        with ThreadPoolExecutor(max_workers=2) as pool:
            f_base = pool.submit(evaluate, case, run_id=base_run_id, task="T4")
            f_alt = pool.submit(evaluate, alternative, task="T4", scenario_id="scenario-comparison")
            result = f_base.result()
            after = f_alt.result()
    else:
        result = evaluate(case, run_id=base_run_id, task="T4")
        after = evaluate(alternative, task="T4", scenario_id="scenario-comparison")
    if "guided" in payload:
        result["audit"]["submitted_form"] = payload["guided"]
    if "alternative" in payload:
        after["audit"]["submitted_form"] = payload["alternative"]
    from .api import attach_comparison

    attach_comparison(result, after, kind)
    return dict(baseline=result, alternative=after, comparisons=after["comparisons"])
