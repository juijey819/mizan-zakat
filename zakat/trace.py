from datetime import datetime, timezone
from hashlib import sha256
import json

from .backend_policies import GUARD_POLICIES
from .registry import EVIDENCE, PRIMARY, SOURCES, PARAMETERS

ROLE = {"Regulasi": "LEGAL_BASIS"}


def fingerprint(value):
    return sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def dec(value):
    return format(value, "f")


def measure(value, unit, species=None, qualifier=None):
    return {"value": dec(value), "unit": unit, "species": species, "qualifier": qualifier}


class Trace:
    def __init__(self, run, dataset, jurisdiction, synthetic):
        self.run = run
        self.dataset = dataset
        self.jurisdiction = jurisdiction
        self.synthetic = synthetic
        self.steps = []
        self.sessions = []
        self.passages = {}
        self.parameters = {}
        self.issues = []

    def evidence(self, citations):
        result = []
        for source, locator in citations:
            if source not in SOURCES or not locator:
                raise ValueError(f"Locator tidak tersedia: {source}")
            meta, audit, archive = SOURCES[source], EVIDENCE.get(source, {}), PRIMARY.get(source, {})
            key = f"{source}-{fingerprint(locator)[:10]}"
            self.passages[key] = {
                "passage_id": key,
                "source_id": source,
                "title": meta["title"],
                "url": meta["url"],
                "locator": locator,
                "version_label": str(meta.get("publication_date_as_recorded") or "Referensi baseline"),
                "evidence_role": "LEGAL_BASIS"
                if source in {"S01", "S02", "S03", "S04", "S55"}
                else "RELIGIOUS_BASIS"
                if source in {"S40", "S42", "S44", "S24"}
                else "OPERATIONAL_GUIDANCE",
                "paraphrase": audit.get("use_note", "Periksa bagian sumber yang dirujuk."),
                "retrieved_at": None,
                "retrieved_date": archive.get("accessed") or audit.get("access_date"),
                "content_hash": archive.get("sha256"),
                "verification_status": "VERIFIED_PRIMARY"
                if archive
                else "VERIFIED_OFFICIAL_SUMMARY"
                if audit
                else "PENDING_PRIMARY",
            }
            result.append(key)
        return result

    def step(
        self,
        kind,
        text,
        *,
        facts=(),
        inputs=(),
        citations=(),
        parameters=(),
        rule_ids=(),
        axioms=(),
        engine=None,
        witness=None,
    ):
        key = f"step-{len(self.steps) + 1}"
        basis = {"OWL_ENTAILMENT": "VERIFIED_ENTAILMENT", "SWRL_SUPPORT_WITNESS": "SWRL_SUPPORT_WITNESS"}
        self.steps.append(
            {
                "step_id": key,
                "kind": kind,
                "execution_state": "EXECUTED",
                "rule_ids": list(rule_ids),
                "axiom_ids": list(axioms),
                "input_fact_pointers": list(dict.fromkeys(facts)),
                "input_step_ids": list(dict.fromkeys(inputs)),
                "output_statement": text,
                "parameter_ids": list(parameters),
                "source_passage_ids": self.evidence(citations),
                "evidence_basis": basis.get(kind, "INSTRUMENTED_OPERATION"),
                "engine_evidence_ref": engine,
                "witness": witness,
            }
        )
        return key

    def witness(self, head, proof, facts, citations, linked, origins=None):
        rule, binding, antecedents = proof
        from .kb import PASSAGES

        citations = list(citations) + [
            (PASSAGES[p]["source_id"], PASSAGES[p]["locator"]) for p in rule["passages"]
        ]
        inputs = linked + [origins[a] for a in antecedents if origins and a in origins]
        artifact = {
            "rule_id": rule["id"],
            "run_id": self.run,
            "variable_bindings": {k[1:]: v for k, v in binding.items()},
            "antecedent_fact_ids": ["fact-" + fingerprint(x)[:20] for x in antecedents],
            "head_assertion_ids": ["fact-" + fingerprint(head)[:20]],
            "checked_at": stamp(),
            "checker_version": "1.3.2",
            "interpretation": "Verified supporting rule match; not chronological firing claim",
        }
        return self.step(
            "SWRL_SUPPORT_WITNESS",
            f"{head[0]} → {head[1]} → {head[2]}",
            facts=facts,
            inputs=inputs,
            citations=citations,
            rule_ids=[rule["id"]],
            engine=f"{self.run}:Pellet",
            witness=artifact,
        )

    def issue(self, code, message, tasks, citations, pointers, severity="REVIEW", policy=None, assessment_id=None):
        key = f"issue-{len(self.issues) + 1}"
        candidates = GUARD_POLICIES[code]
        if policy is not None and policy not in candidates:
            raise ValueError(f"Kebijakan {policy} tidak mencatat guard {code}")
        self.issues.append(
            {
                "issue_id": key,
                "code": code,
                "severity": severity,
                "policy_ids": [policy] if policy else candidates,
                "assessment_id": assessment_id,
                "message": message,
                "field_pointers": list(pointers),
                "blocks_tasks": list(tasks),
                "required_action": message,
                "source_passage_ids": self.evidence(citations),
            }
        )
        return key

    def parameter(self, code, category, unit=None, *, supplied=None, external=None):
        src = PARAMETERS[code]
        key = code if external is None else f"{code}-{external}"
        current = self.parameters.get(key)
        value = supplied if supplied is not None else src.get("value_decimal")
        start, end = src["valid_from_inclusive"], src["valid_to_exclusive"]
        projection = {
            "parameter_id": key,
            "dataset_id": self.dataset,
            "name": src["name_id"],
            "value": str(value) if value is not None else None,
            "unit": unit or "UNKNOWN",
            "valid_from": None,
            "valid_to": None,
            "jurisdiction_id": self.jurisdiction,
            "category_scope_ids": sorted({category} | set(current["category_scope_ids"] if current else [])),
            "passage_ids": self.evidence([(source, src["source_locator"]) for source in src["source_ids"]]),
            "synthetic": self.synthetic,
            "value_datetime": None,
            "value_series": None,
            "external_record_id": external,
            "registry_unit": src["unit"],
            "commodity": src["commodity"],
            "per_unit": src["per_unit"],
            "activation_state": src["activation_state"],
            "valid_from_date": start if start and len(start) == 10 else None,
            "valid_to_date": end if end and len(end) == 10 else None,
            "date_precision": src["date_precision"],
            "availability_reason": src["activation_reason"],
        }
        self.parameters[key] = projection
        return key
