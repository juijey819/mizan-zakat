"""Isolated SWRL rule ablation tests proving Pellet deductions disappear when rules are removed."""
import os
from pathlib import Path
import subprocess
import tempfile
from rdflib import Graph, Namespace, RDF, OWL, XSD, Literal

ROOT = Path(__file__).resolve().parents[1]
Z = Namespace("https://example.org/ahaf/zakat#")


def _declare(g, s, p, o):
    g.add((s, RDF.type, OWL.NamedIndividual))
    g.add((s, p, o))


def build_ablation_fixtures(path: Path):
    g = Graph()
    # Common context for profile_ID_MAIN_v1
    ctx = Z["ABL_CTX"]
    g.add((ctx, RDF.type, OWL.NamedIndividual))
    g.add((ctx, RDF.type, Z.AssessmentContext))
    g.add((ctx, Z.contextStandard, Z.profile_ID_MAIN_v1))

    # 1. Gold resale -> trade (SW_MET_RESALE_TO_TRADE)
    r_gold = Z["ABL_RES_GOLD_RESALE"]
    s_gold = Z["ABL_SNAP_GOLD_RESALE"]
    a_gold = Z["ABL_ASSET_GOLD_RESALE"]
    for ind, cls in [(r_gold, Z.ClassificationResult), (s_gold, Z.AssetSnapshot), (a_gold, Z.GoldAsset)]:
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, cls))
    g.add((r_gold, Z.resultContext, ctx))
    g.add((r_gold, Z.classifiedSnapshot, s_gold))
    g.add((s_gold, Z.snapshotOf, a_gold))
    g.add((s_gold, Z.hasPurpose, Z.tradePurpose))

    # 2. Share trading -> policy_SHARE_MUI_TRADING_PLAIN_securities_v1 (SW_SHARE_TRADING_METHOD)
    r_st = Z["ABL_RES_SHARE_TRD"]
    s_st = Z["ABL_SNAP_SHARE_TRD"]
    a_st = Z["ABL_ASSET_SHARE_TRD"]
    for ind, cls in [(r_st, Z.ClassificationResult), (s_st, Z.AssetSnapshot), (a_st, Z.SecurityAsset)]:
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, cls))
    g.add((r_st, Z.resultContext, ctx))
    g.add((r_st, Z.classifiedSnapshot, s_st))
    g.add((s_st, Z.snapshotOf, a_st))
    g.add((s_st, Z.holdingIntentCode, Literal("TRADING", datatype=XSD.string)))

    # 3. Share long-term productive -> policy_SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE_securities_v1 (SW_SHARE_LONGTERM_METHOD)
    r_slt = Z["ABL_RES_SHARE_LT"]
    s_slt = Z["ABL_SNAP_SHARE_LT"]
    a_slt = Z["ABL_ASSET_SHARE_LT"]
    for ind, cls in [(r_slt, Z.ClassificationResult), (s_slt, Z.AssetSnapshot), (a_slt, Z.SecurityAsset)]:
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, cls))
    g.add((r_slt, Z.resultContext, ctx))
    g.add((r_slt, Z.classifiedSnapshot, s_slt))
    g.add((s_slt, Z.snapshotOf, a_slt))
    g.add((s_slt, Z.holdingIntentCode, Literal("LONG_TERM", datatype=XSD.string)))
    g.add((s_slt, Z.issuerSectorGroup, Literal("PRODUCTIVE_NON_TRADING", datatype=XSD.string)))

    # 4. Custody ownership failure (SW_CUSTODY_OWNERSHIP_FAIL)
    assess_c = Z["ABL_ASSESS_CUSTODY"]
    eval_c = Z["ABL_EVAL_CUSTODY"]
    for ind, cls in [(assess_c, Z.ZakatAssessment), (eval_c, Z.CriterionEvaluation)]:
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, cls))
    g.add((assess_c, Z.selectedCategoryPolicy, Z.policy_MON_PMA_COMPATIBLE_CAPITAL_money_v1))
    g.add((assess_c, Z.hasEvaluation, eval_c))
    g.add((eval_c, Z.evaluatesCriterion, Z.ownershipCriterion))
    g.add((assess_c, Z.ownershipRelationshipCode, Literal("CUSTODY", datatype=XSD.string)))
    g.add((assess_c, Z.allDataValid, Literal(True)))

    # 5. Internal transfer excluded from new income (SW_INTERNAL_TRANSFER_EXCLUDED)
    r_tr = Z["ABL_RES_TRANSFER"]
    ev_tr = Z["ABL_TRANSFER_EVENT"]
    for ind, cls in [(r_tr, Z.ClassificationResult), (ev_tr, Z.TransferEvent)]:
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, cls))
    g.add((r_tr, Z.classifiedTransfer, ev_tr))
    g.add((ev_tr, Z.transferInternalFlag, Literal(True)))

    # 6. Nisab met (SW_R004)
    assess_n = Z["ABL_ASSESS_NISAB"]
    eval_n = Z["ABL_EVAL_NISAB"]
    for ind, cls in [(assess_n, Z.ZakatAssessment), (eval_n, Z.CriterionEvaluation)]:
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, cls))
    g.add((assess_n, Z.selectedCategoryPolicy, Z.policy_MET_PMA_PLAIN_gold_v1))
    g.add((assess_n, Z.hasEvaluation, eval_n))
    g.add((eval_n, Z.evaluatesCriterion, Z.nisabCriterion))
    g.add((assess_n, Z.basisComplete, Literal(True)))
    g.add((assess_n, Z.comparableBasisConfirmed, Literal(True)))
    g.add((assess_n, Z.allDataValid, Literal(True)))
    g.add((assess_n, Z.basisUnit, Z.gram))
    g.add((assess_n, Z.thresholdUnit, Z.gram))
    g.add((assess_n, Z.basisValue, Literal("90.0", datatype=XSD.decimal)))
    g.add((assess_n, Z.thresholdValue, Literal("85.0", datatype=XSD.decimal)))

    # Declare predicates for external RDF parser
    for s, p, o in list(g):
        if p == RDF.type and o != OWL.NamedIndividual:
            g.add((o, RDF.type, OWL.Class))
        elif p != RDF.type:
            g.add((p, RDF.type, OWL.DatatypeProperty if isinstance(o, Literal) else OWL.ObjectProperty))
    g.serialize(path, format="xml")


def run():
    cp = os.pathsep.join([str(ROOT / "engine/build"), str(ROOT / "engine/build/*")])
    subprocess.run(
        ["javac", "-encoding", "UTF-8", "-cp", cp, str(ROOT / "tools/Ablation.java"), "-d", str(ROOT / "engine/build")],
        check=True,
    )
    with tempfile.TemporaryDirectory(prefix="mizan-ablation-") as tmp:
        fx = Path(tmp) / "ablation.owl"
        build_ablation_fixtures(fx)
        checks = [
            "SW_MET_RESALE_TO_TRADE,SW_R029:ABL_RES_GOLD_RESALE:proposedCategory:trade",
            "SW_SHARE_TRADING_METHOD:ABL_RES_SHARE_TRD:proposedCategoryPolicy:policy_SHARE_MUI_TRADING_PLAIN_securities_v1",
            "SW_SHARE_LONGTERM_METHOD:ABL_RES_SHARE_LT:proposedCategoryPolicy:policy_SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE_securities_v1",
            "SW_CUSTODY_OWNERSHIP_FAIL:ABL_EVAL_CUSTODY:criterionStatus:notMet",
            "SW_INTERNAL_TRANSFER_EXCLUDED:ABL_RES_TRANSFER:proposedDisposition:dispositionInternalTransfer",
            "SW_R004:ABL_EVAL_NISAB:criterionStatus:met",
        ]
        res = subprocess.run(
            [
                "java",
                "-Dlogback.configurationFile=" + str(ROOT / "engine/logback.xml"),
                "-Xmx1600m",
                "-cp",
                cp,
                "Ablation",
                str(ROOT / "ontology/zakat-integrated.owl"),
                str(fx),
                *checks,
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        print(res.stdout.strip())


if __name__ == "__main__":
    run()
