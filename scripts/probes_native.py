"""Standalone v2.1.0 Pellet SWRL probe & test-OWL verifier (preserves evaluation/supplied/ archive)."""

from decimal import Decimal
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD

ROOT = Path(__file__).resolve().parents[1]
Z = Namespace("https://example.org/ahaf/zakat#")
S = Namespace("http://www.w3.org/2003/11/swrl#")
K = Namespace("https://example.org/ahaf/zakat/metadata#")
B = Namespace("http://www.w3.org/2003/11/swrlb#")

VERIFY_JAVA = r"""import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.reasoner.*;
import com.clarkparsia.pellet.owlapiv3.*;

public class Verify {
  static final String z = "https://example.org/ahaf/zakat#";
  static OWLDataFactory df = OWLManager.getOWLDataFactory();
  static OWLNamedIndividual ind(String s) { return df.getOWLNamedIndividual(IRI.create(z + s)); }
  static OWLOntology load(String path) throws Exception {
    return OWLManager.createOWLOntologyManager().loadOntologyFromOntologyDocument(new File(path));
  }
  static void exactly(PelletReasoner r, OWLNamedIndividual subject, String prop, String expected) {
    Set<OWLNamedIndividual> actual = r.getObjectPropertyValues(subject, df.getOWLObjectProperty(IRI.create(z + prop))).getFlattened();
    check(actual.equals(expected == null ? Collections.emptySet() : Collections.singleton(ind(expected))));
  }
  static void check(boolean b) { if (!b) throw new AssertionError(); }
  static Set<OWLAxiom> semantic(OWLOntology o) {
    Set<OWLAxiom> result = new HashSet<>();
    for (OWLAxiom ax : o.getAxioms()) {
      if (!ax.getAnonymousIndividuals().isEmpty()) {
        check(ax instanceof OWLAnnotationAssertionAxiom &&
          ((OWLAnnotationAssertionAxiom) ax).getProperty().getIRI().toString().endsWith("#knowledgeRuleReference"));
        continue;
      }
      result.add(ax instanceof SWRLRule ? ax.getAxiomWithoutAnnotations() : ax);
    }
    return result;
  }
  static void compare(OWLOntology a, OWLOntology b) {
    Set<OWLAxiom> before = semantic(a), after = semantic(b);
    check(after.containsAll(before));
    check(a.getAxiomCount(AxiomType.SWRL_RULE) == 55 && b.getAxiomCount(AxiomType.SWRL_RULE) == 55);
    System.out.println("AUDIT axioms=" + a.getAxiomCount() + " -> " + b.getAxiomCount() + " SWRL_logical_equal=true");
  }
  public static void main(String[] args) throws Exception {
    OWLOntology mainOnt = load("ontology/zakat-integrated.owl");
    OWLOntology testOnt = load("ontology/zakat-integrated-test.owl");
    compare(mainOnt, testOnt);
    OWLOntology o = args.length == 0 ? testOnt : mainOnt;
    if (args.length > 0) {
      OWLOntology f = load(args[0]);
      o.getOWLOntologyManager().addAxioms(o, f.getAxioms());
    }
    PelletReasoner r = PelletReasonerFactory.getInstance().createReasoner(o);
    System.out.println("AUDIT consistent=" + r.isConsistent() + " pelletRules=" + r.getKB().getRules().size() + " normalized=" + r.getKB().getNormalizedRules().size());
    check(r.isConsistent() && r.getKB().getRules().size() == 55);
    List<String> tasks = args.length == 0 ? Arrays.asList(
      "SW_R035 CASE_AGR_RAINFED_001 applicableRate P10",
      "SW_R036 CASE_AGR_COSTIRRIGATION_001 applicableRate P11",
      "NEG CASE_AGR_UNKNOWN_001 applicableRate -",
      "CASE_FIT_JABAR CASE_FITRAH_JABAR_001 selectedFitrahTariff FitrahTariff_JawaBarat_Bandung_1447H",
      "CASE_FIT_FALLBACK CASE_FITRAH_FALLBACK_001 selectedFitrahTariff FitrahTariff_Nasional_1447H",
      "CASE_LIV_CATTLE CASE_LIV_CATTLE_001 selectedLivestockBand LB34",
      "CASE_LIV_BUFFALO CASE_LIV_BUFFALO_001 selectedLivestockBand LB44",
      "CASE_LIV_SHEEP CASE_LIV_SHEEP_001 selectedLivestockBand LB48",
      "CASE_CORP_MIXED CASE_CORP_MIXED_001 decisionStatus decisionEstablished",
      "CASE_CORP_DOUBLE CASE_CORP_MIXED_001 coverageStatus coverageConfirmedSameObligation",
      "CASE_CORP_CLASS CASE_CORP_MIXED_001_CR proposedCategory corporate",
      "CASE_CORP_PROFIT CASE_CORP_PROFIT_001_CR proposedCategoryPolicy policy_CORP_NET_PROFIT_corporate_v1",
      "CASE_PRICE_VALID CASE_PRICE_GOLD_VALID_001_OBS observationStatus priceValid",
      "CASE_PRICE_EXPIRED CASE_PRICE_GOLD_EXPIRED_001_OBS observationStatus priceExpired"
    ) : Files.readAllLines(Paths.get(args[1]));
    int failed = 0;
    for (String line : tasks) {
      String[] part = line.split(" ");
      OWLNamedIndividual x = ind(part[1]);
      OWLObjectProperty p = df.getOWLObjectProperty(IRI.create(z + part[2]));
      check(o.containsIndividualInSignature(x.getIRI()));
      for (OWLObjectPropertyAssertionAxiom ax : o.getObjectPropertyAssertionAxioms(x)) {
        check(!ax.getProperty().equals(p));
      }
      if (args.length == 0 && part[1].startsWith("CASE_AGR_")) {
        String id = part[1], harvest = id + "_HARVEST", ctx = id + "_CTX";
        exactly(r, x, "assessmentHarvest", harvest);
        exactly(r, x, "assessmentContext", ctx);
        exactly(r, ind(ctx), "contextSubject", id + "_SUBJECT");
        exactly(r, ind(ctx), "contextPeriod", id + "_PERIOD");
        exactly(r, ind(harvest), "hasIrrigationMethod", id.contains("RAINFED") ? "rainFed" : id.contains("COSTIRRIGATION") ? "costIrrigation" : null);
        for (String suffix : new String[]{"", "_HARVEST", "_CTX", "_SUBJECT", "_PERIOD"}) {
          check(r.getSameIndividuals(ind(id + suffix)).getEntities().equals(Collections.singleton(ind(id + suffix))));
        }
        System.out.println("ISOLATION " + id + " singletonIdentities=true methodsExact=true");
      }
      Set<String> results = new TreeSet<>();
      for (OWLNamedIndividual v : r.getObjectPropertyValues(x, p).getFlattened()) {
        results.add(v.getIRI().toString().replace(z, ""));
      }
      String actual = results.isEmpty() ? "-" : String.join(",", results);
      boolean pass = part[3].equals("-") ? actual.equals("-") : results.contains(part[3]);
      if (args.length > 0 && part[0].startsWith("SW_") && !actual.equals(part[3])) pass = false;
      System.out.println("RESULT " + line + " " + actual + " " + (pass ? "PASS" : "FAIL"));
      if (!pass) failed++;
    }
    r.dispose();
    check(failed == 0);
  }
}
"""


def _n(x):
    return str(x).split("#")[-1].split("/")[-1]


def _one(it):
    items = list(it)
    assert len(items) == 1, items
    return items[0]


def _compatible(x, r):
    return (
        isinstance(x, Literal)
        and not x.ill_typed
        and (not r or (x.datatype or (RDF.langString if x.language else XSD.string)) == r)
    )


def _audit_and_build_probes(main_owl: Path, test_owl: Path, out_dir: Path):
    def audit_one(path: Path, is_test: bool):
        ET.parse(path)
        g = Graph().parse(path, format="xml")
        individuals = set(g.subjects(RDF.type, OWL.NamedIndividual))
        assert not list(g.objects(None, OWL.imports))
        assert all(not x.ill_typed for x in g.objects() if isinstance(x, Literal))
        assert not list(g.subject_objects(Z.applicableRate))
        logical = set(g.subjects(RDF.type, Z.LogicalKnowledgeRule))
        tasks = sorted(map(_n, g.subjects(RDF.type, Z.AssessmentTask)))
        params = sorted(_n(i) for i in individuals if re.fullmatch(r"P\d\d", _n(i)))
        assert len(set(g.objects(None, Z.logicalRuleID))) == len(logical) == 144
        assert len(tasks) == 4 and len(params) == 47
        if not is_test:
            assert len(individuals) == 1303
        else:
            assert len(individuals) == 1350
        for kind in (OWL.ObjectProperty, OWL.DatatypeProperty):
            for p in sorted(g.subjects(RDF.type, kind)):
                ds = set(g.objects(p, RDFS.domain))
                rs = set(g.objects(p, RDFS.range))
                assert all(d in set(g.subjects(RDF.type, OWL.Class)) for d in ds)
                assert all(
                    (r in set(g.subjects(RDF.type, OWL.Class)) if kind == OWL.ObjectProperty else str(r).startswith(str(XSD)))
                    for r in rs
                )
                for s, o in g.subject_objects(p):
                    assert s in individuals, (s, p)
                    if kind == OWL.ObjectProperty:
                        assert o in individuals, (s, p, o)
                    else:
                        assert isinstance(o, Literal) and all(_compatible(o, r) for r in rs), (p, o, rs)
        return dict(
            file=path.name,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            triples=len(g),
            individuals=len(individuals),
            classes=sum(isinstance(x, URIRef) for x in g.subjects(RDF.type, OWL.Class)),
            imports=0,
            logicalRules=len(logical),
            sources=len(set(g.subjects(RDF.type, Z.KnowledgeSource))),
            passages=len(set(g.subjects(RDF.type, Z.SourcePassage))),
            tasks=tasks,
            parameters=params,
        ), g

    main_summary, g = audit_one(main_owl, False)
    test_summary, _ = audit_one(test_owl, True)
    variables = set(g.subjects(RDF.type, S.Variable))
    supported_builtins = {B.greaterThan, B.lessThan, B.greaterThanOrEqual, B.lessThanOrEqual}

    def atom(a):
        t = _one(g.objects(a, RDF.type))
        if t == S.BuiltinAtom:
            p = _one(g.objects(a, S.builtin))
            assert p in supported_builtins, p
            args = list(g.items(_one(g.objects(a, S.arguments))))
            assert len(args) == 2
            return p, args, "B"
        cl = t == S.ClassAtom
        p = _one(g.objects(a, S.classPredicate if cl else S.propertyPredicate))
        args = [ _one(g.objects(a, S.argument1)) ]
        if not cl:
            args.append(_one(g.objects(a, S.argument2)))
        return p, args, ("C" if cl else ("D" if t == S.DatavaluedPropertyAtom else "O"))

    def eval_builtin(op, x, y):
        vx = Decimal(str(x.toPython()))
        vy = Decimal(str(y.toPython()))
        if op == B.greaterThan:
            return vx > vy
        if op == B.lessThan:
            return vx < vy
        if op == B.greaterThanOrEqual:
            return vx >= vy
        if op == B.lessThanOrEqual:
            return vx <= vy
        raise AssertionError(op)

    fixtures = Graph()
    queries = []
    rules = {}
    cps = sorted(g.subjects(RDF.type, Z.CategoryPolicy))
    regions = sorted(g.subjects(RDF.type, Z.JurisdictionRegion))
    tariffs = sorted(g.subjects(RDF.type, Z.RegionalFitrahTariff))
    bands = sorted(g.subjects(RDF.type, Z.LivestockBand))

    for rule in sorted(g.subjects(RDF.type, S.Imp), key=lambda r: str(g.value(r, RDFS.label))):
        label = str(_one(g.objects(rule, RDFS.label)))
        assert label not in rules and _one(g.objects(rule, K.knowledgeRuleReference)) == Z[label]
        body = [atom(a) for a in g.items(_one(g.objects(rule, S.body)))]
        head = [atom(a) for a in g.items(_one(g.objects(rule, S.head)))]
        assert len(head) == 1
        rules[label] = {
            "passages": sorted(_n(v) for v in g.objects(Z[label], Z.citesPassage)),
            "builtins": sorted(_n(p) for p, _, k in body if k == "B"),
        }
        assert rules[label]["passages"], label

        base_values = {
            "var_n": Literal(1),
            "var_limit": Literal(Decimal("10.0")),
            "var_basis": Literal(Decimal("9.0" if label == "SW_R005" else "10.0")),
            "var_unit": Z.kg,
            "var_rate": Z.P10 if label == "SW_R035" else Z.P11,
            "var_criterion": Z.ownershipCriterion,
            "var_frac": Literal(Decimal("0.7")),
            "var_val": Literal(Decimal("1500000")),
            "var_d": Literal(20260701),
            "var_from": Literal(20260101),
            "var_to": Literal(20260601 if label == "SW_PRICE_ADMIN_EXPIRED" else 20261231),
            "var_sp": Literal("CATTLE"),
            "var_cnt": Literal(35),
            "var_lo": Literal(30),
            "var_hi": Literal(40),
            "var_cash": Literal(Decimal("40000")),
        }

        body_vars = sorted({x for _, args, _ in body for x in args if x in variables}, key=_n)
        cand_lists = {}
        for v in body_vars:
            vn = _n(v)
            if vn == "var_cp":
                cand_lists[v] = cps
            elif vn == "var_p":
                cand_lists[v] = sorted(g.subjects(RDF.type, Z.StandardProfile)) + [Z["PROBE_" + label + "_" + vn]]
            elif vn == "var_reg":
                cand_lists[v] = [Z.RegionJawaBarat, Z.RegionAceh, *regions, Z["PROBE_" + label + "_" + vn]]
            elif vn == "var_t":
                cand_lists[v] = [*tariffs, Z["PROBE_" + label + "_" + vn]]
            elif vn == "var_band":
                cand_lists[v] = [Z.LB34, *bands]
            elif vn in base_values:
                cand_lists[v] = [base_values[vn]]
            else:
                cand_lists[v] = [Z["PROBE_" + label + "_" + vn]]

        keys_order = list(cand_lists.keys())
        for combo in itertools.product(*(cand_lists[k] for k in keys_order)):
            env = dict(zip(keys_order, combo))
            # Auto-fill data vars for matched band/tariff when present in g
            if Z.var_band in env and env[Z.var_band] in bands:
                b_node = env[Z.var_band]
                env[Z.var_lo] = _one(g.objects(b_node, Z.bandLowerInt))
                env[Z.var_hi] = _one(g.objects(b_node, Z.bandUpperExclusiveInt))
                env[Z.var_sp] = _one(g.objects(b_node, Z.bandSpeciesCode))
                if str(env[Z.var_sp]) == "CATTLE" and label == "SW_LIV_INDONESIA_BAND_MATCH":
                    env[Z.var_cnt] = Literal(int(env[Z.var_lo].toPython()) + 1)
            if Z.var_t in env and env[Z.var_t] in tariffs and Z.var_cash in env:
                env[Z.var_cash] = _one(g.objects(env[Z.var_t], Z.fitrahCashPerPersonIDR))
            ok = True
            for p, args, k in body:
                if k == "B":
                    if not eval_builtin(p, env.get(args[0], args[0]), env.get(args[1], args[1])):
                        ok = False
                        break
                    continue
                t = (env.get(args[0], args[0]), RDF.type, p) if k == "C" else (env.get(args[0], args[0]), p, env.get(args[1], args[1]))
                if t in g:
                    continue
                if not _n(t[0]).startswith("PROBE_"):
                    ok = False
                    break
            if ok:
                chosen = env
                break
        assert chosen is not None, f"Could not construct valid probe binding for {label}"

        for p, args, k in body:
            if k == "B":
                continue
            t = (chosen.get(args[0], args[0]), RDF.type, p) if k == "C" else (chosen.get(args[0], args[0]), p, chosen.get(args[1], args[1]))
            if t not in g:
                for v in (t[0], t[2]):
                    if _n(v).startswith("PROBE_"):
                        fixtures.add((v, RDF.type, OWL.NamedIndividual))
                fixtures.add(t)
        hp, hargs, _ = head[0]
        s_node, o_node = chosen.get(hargs[0], hargs[0]), chosen.get(hargs[1], hargs[1])
        assert (s_node, hp, o_node) not in fixtures and (s_node, hp, o_node) not in g
        queries.append(f"{label} {_n(s_node)} {_n(hp)} {_n(o_node)}")

    assert len(rules) == 55
    assert len(list(g.subject_objects(K.knowledgeRuleReference))) == 55

    # 4 Negative controls (unchanged from core contract)
    agri = next(cp for cp in cps if g.value(cp, Z.policyCategory) == Z.agriculture)
    other = next(cp for cp in cps if g.value(cp, Z.policyCategory) == Z.money)
    for key, cp, method, valid in [
        ("INVALID_RAIN", agri, Z.rainFed, False),
        ("INVALID_COST", agri, Z.costIrrigation, False),
        ("OTHER_POLICY", other, Z.rainFed, True),
        ("MIXED", agri, Z.mixedIrrigation, True),
    ]:
        s = Z["CONTROL_" + key]
        h = Z["HARVEST_" + key]
        for ind_n, cls_n in [(s, Z.ZakatAssessment), (h, Z.HarvestEvent)]:
            fixtures.add((ind_n, RDF.type, OWL.NamedIndividual))
            fixtures.add((ind_n, RDF.type, cls_n))
        for t in [
            (s, Z.selectedCategoryPolicy, cp),
            (s, Z.assessmentHarvest, h),
            (s, Z.allDataValid, Literal(valid)),
            (h, Z.hasIrrigationMethod, method),
        ]:
            fixtures.add(t)
        queries.append(f"CONTROL_{key} {_n(s)} applicableRate -")

    for s, p, o in list(fixtures):
        if p == RDF.type:
            if o != OWL.NamedIndividual:
                fixtures.add((o, RDF.type, OWL.Class))
        else:
            fixtures.add((p, RDF.type, OWL.DatatypeProperty if isinstance(o, Literal) else OWL.ObjectProperty))
    out_dir.mkdir(parents=True, exist_ok=True)
    fixtures.serialize(out_dir / "probes.owl", format="xml")
    (out_dir / "queries.txt").write_text("\n".join(queries) + "\n", encoding="utf-8")
    (ROOT / "evaluation/audit.json").write_text(
        json.dumps({"main": main_summary, "test": test_summary, "rules": rules}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"PASS audit {len(rules)} SWRL rules, {len(fixtures)} probe triples, {len(queries)} queries")


def run():
    main_owl = ROOT / "ontology/zakat-integrated.owl"
    test_owl = ROOT / "ontology/zakat-integrated-test.owl"
    with tempfile.TemporaryDirectory(prefix="mizan-probes-v21-") as tmp:
        work = Path(tmp)
        (work / "Verify.java").write_text(VERIFY_JAVA, encoding="utf-8")
        (work / "ontology").mkdir()
        os.link(main_owl, work / "ontology/zakat-integrated.owl") if hasattr(os, "link") else None
        if not (work / "ontology/zakat-integrated.owl").exists():
            (work / "ontology/zakat-integrated.owl").write_bytes(main_owl.read_bytes())
        (work / "ontology/zakat-integrated-test.owl").write_bytes(test_owl.read_bytes())

        _audit_and_build_probes(main_owl, test_owl, work / "fixtures")
        cp = os.pathsep.join([".", str(ROOT / "engine/build/*")])
        subprocess.run(["javac", "-encoding", "UTF-8", "-cp", cp, "Verify.java", "-d", "."], cwd=work, check=True)
        lines = []
        for extra in ([], ["fixtures/probes.owl", "fixtures/queries.txt"]):
            res = subprocess.run(
                [
                    "java",
                    "-Dlogback.configurationFile=" + str(ROOT / "engine/logback.xml"),
                    "-Xmx1600m",
                    "-cp",
                    cp,
                    "Verify",
                    *extra,
                ],
                cwd=work,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            if res.returncode != 0:
                print(res.stdout)
                print(res.stderr, file=sys.stderr)
                res.check_returncode()
            lines.extend(x for x in res.stdout.splitlines() if x.startswith(("AUDIT", "ISOLATION", "RESULT")))
        (ROOT / "evaluation/retested.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
        pass_count = sum(x.startswith("RESULT ") and x.endswith(" PASS") for x in lines)
        fail_count = sum(x.startswith("RESULT ") and x.endswith(" FAIL") for x in lines)
        assert fail_count == 0 and pass_count == 73, f"Expected 73 PASS / 0 FAIL, got {pass_count} PASS / {fail_count} FAIL"


if __name__ == "__main__":
    run()
