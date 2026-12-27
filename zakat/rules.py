"""Verify support for actual Pellet entailments against parsed OWL bodies."""

from collections import defaultdict
from decimal import Decimal
from .kb import RULES, STATIC
from .engine import EngineError, PELLET, PELLET_POOL

CLASS_RULES = [
    r
    for r in RULES.values()
    if r["head"][0][1] in {"proposedCategory", "proposedCategoryPolicy", "proposedDisposition"}
]
ASSESS_RULES = [
    r
    for r in RULES.values()
    if r["head"][0][1]
    in {
        "criterionStatus",
        "decisionStatus",
        "applicableRate",
        "coverageStatus",
        "observationStatus",
        "selectedFitrahTariff",
        "selectedLivestockBand",
    }
]


def grounded(atom, binding):
    kind, predicate, *terms = atom
    args = [binding.get(x, x) for x in terms]
    return (args[0], "type", predicate) if kind == "C" else (args[0], predicate, args[1])


def body_matches(rule, facts):
    by_predicate = defaultdict(list)
    for s, p, o in sorted(facts):
        by_predicate[(p, o if p == "type" else None)].append((s, o))
    regular = [a for a in rule["body"] if a[0] != "B"]
    builtins = [a for a in rule["body"] if a[0] == "B"]
    candidates = [({}, [])]
    # Join on already-bound variables before expanding the next criterion.
    known = set()
    while regular:

        def cost(a):
            terms = {v for v in a[2:] if v.startswith("?")}
            key = ("type", a[1]) if a[0] == "C" else (a[1], None)
            return (len(terms - known), len(by_predicate[key]), -len(terms & known))

        atom = min(regular, key=cost)
        regular.remove(atom)
        known.update(x for x in atom[2:] if x.startswith("?"))
        kind, predicate, *terms = atom
        key = ("type", predicate) if kind == "C" else (predicate, None)
        joined = []
        for binding, supporting in candidates:
            for fact in by_predicate[key]:
                match = dict(binding)
                for variable, value in zip(terms, fact):
                    if variable.startswith("?"):
                        if match.setdefault(variable, value) != value:
                            break
                    elif variable != value:
                        break
                else:
                    joined.append((match, supporting + [grounded(atom, match)]))
        candidates = joined
        if not candidates:
            return []
    found = []
    for binding, supporting in candidates:
        for _, compare, left, right in builtins:
            args = [Decimal(binding.get(token, token)[2:]) for token in (left, right)]
            if not {
                "greaterThan": args[0] > args[1],
                "greaterThanOrEqual": args[0] >= args[1],
                "lessThan": args[0] < args[1],
            }[compare]:
                break
        else:
            found.append((binding, supporting))
    return found


def execute(facts, queries, trace, phase):
    raw = sorted(set(map(tuple, facts)))
    reply = PELLET_POOL.call(facts=raw, queries=queries)
    if not reply["consistent"] or reply.get("rules") != len(RULES) or reply["engine"] != "Pellet":
        raise EngineError("TRACE_INCOMPLETE: inconsistent KB or incomplete engine")
    trace.sessions.append(dict(phase=phase, assertions=raw, queries=queries, **reply))
    return set(map(tuple, reply["observed"]))


def reason(facts, rules, queries, trace, observed=None):
    asserted = set(map(tuple, facts)) | STATIC
    if observed is None:
        # Pellet 2.2.0 evaluates numeric swrlb built-ins reliably only before
        # reportedCriterion or derived criterionStatus assertions enter the ABox.
        criteria = [q for q in queries if q[1] not in {"decisionStatus", "coverageStatus"}]
        decisions = [q for q in queries if q[1] in {"decisionStatus", "coverageStatus"}]
        base_facts = [x for x in facts if x[1] != "reportedCriterion"]
        first = execute(base_facts, criteria, trace, "T2_criteria_swrl") if criteria else set()
        settled = {s for s, p, _ in first if p == "criterionStatus"}
        if any(x[1] == "reportedCriterion" and x[0] not in settled for x in facts):
            filtered = [x for x in facts if not (x[1] == "reportedCriterion" and x[0] in settled)]
            reasserted = sorted(x for x in first if x[1] == "criterionStatus")
            # Merge reported-criterion resolution and final decisions into one Pellet session
            # so non-fitrah scopes avoid a redundant third JVM round-trip while keeping phase 1 pure.
            merged = execute(filtered + reasserted, criteria + decisions, trace, "T2_decision")
            if not set(reasserted) <= merged:
                raise EngineError("TRACE_INCOMPLETE: kriteria tidak bertahan")
            observed = first | merged
            trace.sessions[-1]["materialized_from_previous_phase"] = reasserted
        else:
            observed = set(first)
            derived = sorted(x for x in observed if x[1] == "criterionStatus")
            observed |= execute(list(facts) + derived, decisions, trace, "T2_decision")
            trace.sessions[-1]["materialized_from_previous_phase"] = derived
    observed = observed - asserted
    chain = {}
    ranked_rules = sorted(rules, key=lambda r: (-len(r["body"]), r["id"]))
    while observed:
        previous = len(observed)
        for rule in ranked_rules:
            if not any(h[1] == rule["head"][0][1] for h in observed):
                continue
            for binding, support in body_matches(rule, asserted | set(chain)):
                head = grounded(rule["head"][0], binding)
                if head in observed:
                    chain[head] = (rule, binding, support)
                    observed.remove(head)
        if previous == len(observed):
            raise EngineError("TRACE_INCOMPLETE: assertion SWRL tanpa dukungan yang terverifikasi")
    return chain
