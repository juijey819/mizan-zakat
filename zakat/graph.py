"""Run-local result graph, SHACL structural check, fixed SPARQL evidence query."""

from rdflib import Graph, Literal, Namespace, RDF, XSD
from pyshacl import validate

from .engine import EngineError, ROOT

Z = Namespace("https://example.org/ahaf/zakat#")
SHAPES = ROOT / "baseline/ontology/shapes_core.ttl"
QUERY = """
PREFIX z: <https://example.org/ahaf/zakat#>
SELECT DISTINCT ?assessment ?step ?kind ?source ?locator ?url WHERE {
  ?assessment z:assessmentContext ?requestedContext ; z:hasReasoningStep ?step .
  ?step z:stepKind ?kind ; z:citesPassage ?passage .
  ?passage z:passageOf ?source ; z:sourceLocator ?locator .
  ?source z:sourceURL ?url .
} ORDER BY ?assessment ?step ?source ?locator
"""
STATUSES = {
    "ESTABLISHED": "decisionEstablished",
    "NOT_ESTABLISHED": "decisionNotEstablished",
    "UNDETERMINED": "decisionUndetermined",
    "SATISFIED": "met",
    "NOT_SATISFIED": "notMet",
    "UNKNOWN": "unknown",
    "NOT_APPLICABLE": "notRequired",
    "CONFLICT": "criterionConflict",
}


def graph_for(result):
    graph = Graph()
    graph.bind("z", Z)
    run = result["run_id"]
    local = lambda x: Z[f"{run}-{x}"]
    for data in result["contexts"]:
        context, subject = Z[data["assessment_context_id"]], local(data["subject_id"])
        profile, period = Z[data["profile_id"]], local(data["assessment_context_id"] + "-period")
        for node, kind in (
            (context, "AssessmentContext"),
            (subject, "Subject"),
            (profile, "StandardProfile"),
            (period, "AssessmentPeriod"),
        ):
            graph.add((node, RDF.type, Z[kind]))
        for relation, node in (
            ("contextSubject", subject),
            ("contextStandard", profile),
            ("contextPeriod", period),
        ):
            graph.add((context, Z[relation], node))
    for row in result["classifications"]:
        node = local(row["classification_id"])
        graph.add((node, RDF.type, Z.ClassificationResult))
        graph.add((node, Z.resultContext, Z[row["assessment_context_id"]]))
        for candidate in row["candidate_category_ids"]:
            graph.add((node, Z.proposedCategory, Z[candidate]))
        if row["selected_category_id"]:
            graph.add((node, Z.selectedCategory, Z[row["selected_category_id"]]))
    step_rows = {s["step_id"]: s for s in result["reasoning_steps"]}
    for row in result["assessments"]:
        node = local(row["assessment_id"])
        graph.add((node, RDF.type, Z.ZakatAssessment))
        graph.add((node, RDF.type, Z.ObligationAssessment))
        graph.add((node, Z.assessmentContext, Z[row["assessment_context_id"]]))
        graph.add((node, Z.decisionStatus, Z[STATUSES[row["decision_status"]]]))
        if row["category_policy_id"]:
            graph.add((node, Z.selectedCategoryPolicy, Z[row["category_policy_id"]]))
        queue = list(row["reasoning_step_ids"])
        for ev in row["criteria"]:
            evaluation = local(row["assessment_id"] + "-" + ev["criterion_id"])
            graph.add((node, Z.hasEvaluation, evaluation))
            graph.add((evaluation, RDF.type, Z.CriterionEvaluation))
            graph.add((evaluation, Z.evaluationOfAssessment, node))
            graph.add((evaluation, Z.criterionStatus, Z[STATUSES[ev["status"]]]))
            queue.extend(ev["reasoning_step_ids"])
        for cal in row["calculations"]:
            output = local(cal["calculation_id"])
            graph.add((node, Z.hasCalculationResult, output))
            graph.add((output, Z.amountDue, Literal(cal["raw_result"]["value"], datatype=XSD.decimal)))
            queue.extend(cal["reasoning_step_ids"])
        visited = set()
        while queue:
            ident = queue.pop()
            if ident in visited:
                continue
            visited.add(ident)
            step, detail = local(ident), step_rows[ident]
            graph.add((node, Z.hasReasoningStep, step))
            graph.add((step, Z.stepKind, Literal(detail["kind"])))
            for rule in detail["rule_ids"]:
                graph.add((step, Z.usesRule, Z[rule]))
            for passage in detail["source_passage_ids"]:
                graph.add((step, Z.citesPassage, local(passage)))
            queue.extend(detail["input_step_ids"])
    for passage in result["passages"]:
        node, source = local(passage["passage_id"]), Z[passage["source_id"]]
        graph.add((node, Z.passageOf, source))
        graph.add((node, Z.sourceLocator, Literal(passage["locator"])))
        graph.add((source, Z.sourceURL, Literal(passage["url"])))
    return graph


def validate_output_graph(result):
    graph = graph_for(result)
    conform, _, _ = validate(graph, shacl_graph=str(SHAPES), inference="none")
    if not conform:
        raise EngineError("TRACE_INCOMPLETE: SHACL pada graph keluaran gagal")
    return graph


def source_rows(result):
    graph = graph_for(result)
    return [
        {str(k): str(v) for k, v in row.asdict().items()}
        for ctx in result["contexts"]
        for row in graph.query(QUERY, initBindings={"requestedContext": Z[ctx["assessment_context_id"]]})
    ]
