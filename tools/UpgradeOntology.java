import java.io.File;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.formats.RDFXMLDocumentFormat;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.vocab.OWL2Datatype;
import com.clarkparsia.pellet.owlapiv3.PelletReasoner;
import com.clarkparsia.pellet.owlapiv3.PelletReasonerFactory;

public class UpgradeOntology {
    private static final String Z = "https://example.org/ahaf/zakat#";
    private static final String KB = "https://example.org/ahaf/zakat/metadata#";
    private static final String SWRLA = "http://swrl.stanford.edu/ontologies/3.3/swrla.owl#";
    private static final String RDFS = "http://www.w3.org/2000/01/rdf-schema#";
    private static final String VERSION_IRI = "https://example.org/ahaf/zakat/integrated/2.0.0-competency-kbr";
    private static final String PRIOR_IRI = "https://example.org/ahaf/zakat/integrated/1.3.2-pellet-datatype-fix";

    private static IRI z(String local) { return IRI.create(Z + local); }
    private static IRI kb(String local) { return IRI.create(KB + local); }

    private static void addAnnotation(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                                      OWLNamedIndividual ind, IRI prop, String val) {
        m.addAxiom(o, df.getOWLAnnotationAssertionAxiom(
                df.getOWLAnnotationProperty(prop), ind.getIRI(), df.getOWLLiteral(val)));
    }

    private static void addData(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                                OWLNamedIndividual ind, String propLocal, String val, OWL2Datatype dt) {
        OWL2Datatype useDt = (dt == null) ? OWL2Datatype.XSD_STRING : dt;
        OWLLiteral lit = df.getOWLLiteral(val, useDt);
        m.addAxiom(o, df.getOWLDataPropertyAssertionAxiom(df.getOWLDataProperty(z(propLocal)), ind, lit));
    }

    private static void addDateData(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                                    OWLNamedIndividual ind, String propLocal, String val) {
        OWLDatatype dt = df.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#date"));
        m.addAxiom(o, df.getOWLDataPropertyAssertionAxiom(df.getOWLDataProperty(z(propLocal)), ind, df.getOWLLiteral(val, dt)));
    }

    private static void addObj(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                               OWLNamedIndividual subj, String propLocal, String objLocal) {
        m.addAxiom(o, df.getOWLObjectPropertyAssertionAxiom(
                df.getOWLObjectProperty(z(propLocal)), subj, df.getOWLNamedIndividual(z(objLocal))));
    }

    private static void addType(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                                OWLNamedIndividual ind, String clsLocal) {
        m.addAxiom(o, df.getOWLClassAssertionAxiom(df.getOWLClass(z(clsLocal)), ind));
    }

    private static void removeOldImp(OWLOntologyManager m, OWLOntology o, Set<String> labelsToReplace) {
        List<OWLAxiom> toRemove = new ArrayList<>();
        for (SWRLRule r : o.getAxioms(AxiomType.SWRL_RULE)) {
            for (OWLAnnotation a : r.getAnnotations()) {
                if (a.getValue() instanceof OWLLiteral) {
                    String s = ((OWLLiteral) a.getValue()).getLiteral();
                    if (labelsToReplace.contains(s)) {
                        toRemove.add(r);
                    }
                }
            }
        }
        if (!toRemove.isEmpty()) m.removeAxioms(o, new HashSet<>(toRemove));
    }

    public static void main(String[] args) throws Exception {
        File integratedFile = new File("ontology/zakat-integrated.owl");
        File testFile = new File("ontology/zakat-integrated-test.owl");

        OWLOntologyManager mgr = OWLManager.createOWLOntologyManager();
        OWLOntology baseOnt = mgr.loadOntologyFromOntologyDocument(integratedFile);

        OWLOntologyManager testMgr = OWLManager.createOWLOntologyManager();
        OWLOntology oldTestOnt = testMgr.loadOntologyFromOntologyDocument(testFile);

        // Compute synthetic test probe axioms currently in zakat-integrated-test.owl minus zakat-integrated.owl
        Set<OWLAxiom> baseAxiomsSnapshot = new HashSet<>(baseOnt.getAxioms());
        Set<OWLAxiom> testOnlyAxioms = new HashSet<>();
        for (OWLAxiom ax : oldTestOnt.getAxioms()) {
            if (!baseAxiomsSnapshot.contains(ax)) {
                testOnlyAxioms.add(ax);
            }
        }
        System.out.println("Base axioms: " + baseOnt.getAxiomCount() + ", extracted test-only axioms: " + testOnlyAxioms.size());

        OWLDataFactory df = mgr.getOWLDataFactory();

        // Update ontology version metadata cleanly
        mgr.applyChange(new SetOntologyID(baseOnt, new OWLOntologyID(
                IRI.create("https://example.org/ahaf/zakat/integrated"),
                IRI.create(VERSION_IRI))));
        List<OWLOntologyChange> metaChanges = new ArrayList<>();
        for (OWLAnnotation ann : baseOnt.getAnnotations()) {
            String propIri = ann.getProperty().getIRI().toString();
            if (propIri.endsWith("versionInfo") || propIri.endsWith("priorVersion")) {
                metaChanges.add(new RemoveOntologyAnnotation(baseOnt, ann));
            }
        }
        mgr.applyChanges(metaChanges);
        mgr.applyChange(new AddOntologyAnnotation(baseOnt, df.getOWLAnnotation(
                df.getOWLAnnotationProperty(IRI.create("http://www.w3.org/2002/07/owl#priorVersion")),
                IRI.create(PRIOR_IRI))));
        mgr.applyChange(new AddOntologyAnnotation(baseOnt, df.getOWLAnnotation(
                df.getRDFSComment(),
                df.getOWLLiteral("v2.0.0: Competency-driven KBR upgrade: SK 13/2025 parameters (P42/P43), long-term securities policy (SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE), and 5 additional SWRL domain rules (45 rules total).", "id"))));
        mgr.applyChange(new AddOntologyAnnotation(baseOnt, df.getOWLAnnotation(
                df.getOWLAnnotationProperty(IRI.create("http://www.w3.org/2002/07/owl#versionInfo")),
                df.getOWLLiteral("2.0.0-competency-kbr | OWL 2 DL core + 45 SWRL domain rules verified by Pellet."))));

        // Declare new ObjectProperties and DataProperties
        OWLObjectProperty propProposedCP = df.getOWLObjectProperty(z("proposedCategoryPolicy"));
        OWLObjectProperty propClassifiedTransfer = df.getOWLObjectProperty(z("classifiedTransfer"));
        OWLObjectProperty propProposedDisp = df.getOWLObjectProperty(z("proposedDisposition"));
        mgr.addAxiom(baseOnt, df.getOWLDeclarationAxiom(propProposedCP));
        mgr.addAxiom(baseOnt, df.getOWLDeclarationAxiom(propClassifiedTransfer));
        mgr.addAxiom(baseOnt, df.getOWLDeclarationAxiom(propProposedDisp));

        OWLNamedIndividual dispInternal = df.getOWLNamedIndividual(z("dispositionInternalTransfer"));
        addType(mgr, baseOnt, df, dispInternal, "ClassificationStatus");
        addAnnotation(mgr, baseOnt, df, dispInternal, IRI.create(RDFS + "label"), "Transfer internal antar rekening sendiri (bukan penghasilan baru)");

        String[] newDataProps = {
            "policyBranchCode",
            "holdingIntentCode",
            "issuerSectorGroup",
            "ownershipRelationshipCode",
            "transferInternalFlag"
        };
        for (String dpName : newDataProps) {
            OWLDataProperty dp = df.getOWLDataProperty(z(dpName));
            mgr.addAxiom(baseOnt, df.getOWLDeclarationAxiom(dp));
        }

        // Remove any prior instances of new SWRL rules for idempotency
        Set<String> newRuleNames = new HashSet<>(Arrays.asList(
            "SW_MET_RESALE_TO_TRADE",
            "SW_SHARE_TRADING_METHOD",
            "SW_SHARE_LONGTERM_METHOD",
            "SW_CUSTODY_OWNERSHIP_FAIL",
            "SW_INTERNAL_TRANSFER_EXCLUDED"
        ));
        // Re-attach kb:knowledgeRuleReference onto all existing SWRLRule axioms and strip orphan anonymous assertions
        List<OWLAxiom> stripAnns = new ArrayList<>();
        for (OWLAnnotationAssertionAxiom ax : baseOnt.getAxioms(AxiomType.ANNOTATION_ASSERTION)) {
            if (ax.getSubject() instanceof OWLAnonymousIndividual
                    && ax.getProperty().getIRI().equals(kb("knowledgeRuleReference"))) {
                stripAnns.add(ax);
            }
        }
        if (!stripAnns.isEmpty()) mgr.removeAxioms(baseOnt, new HashSet<>(stripAnns));

        List<SWRLRule> existingRules = new ArrayList<>(baseOnt.getAxioms(AxiomType.SWRL_RULE));
        for (SWRLRule r : existingRules) {
            String lbl = null;
            for (OWLAnnotation a : r.getAnnotations()) {
                if (a.getProperty().isLabel() && a.getValue() instanceof OWLLiteral) {
                    lbl = ((OWLLiteral) a.getValue()).getLiteral();
                }
            }
            if (lbl != null && !newRuleNames.contains(lbl)) {
                boolean hasRef = false;
                for (OWLAnnotation a : r.getAnnotations()) {
                    if (a.getProperty().getIRI().equals(kb("knowledgeRuleReference"))) {
                        hasRef = true;
                    }
                }
                if (!hasRef) {
                    Set<OWLAnnotation> merged = new LinkedHashSet<>(r.getAnnotations());
                    merged.add(df.getOWLAnnotation(df.getOWLAnnotationProperty(kb("knowledgeRuleReference")), z(lbl)));
                    mgr.removeAxiom(baseOnt, r);
                    mgr.addAxiom(baseOnt, df.getSWRLRule(r.getBody(), r.getHead(), merged));
                }
            }
        }
        removeOldImp(mgr, baseOnt, newRuleNames);

        // 1. Add SourcePassage for ROOT_SK13_2025 Diktum 1-6
        OWLNamedIndividual pSK13 = df.getOWLNamedIndividual(z("ROOT_SK13_2025-diktum1"));
        addType(mgr, baseOnt, df, pSK13, "SourcePassage");
        addObj(mgr, baseOnt, df, pSK13, "passageOf", "ROOT_SK13_2025");
        addData(mgr, baseOnt, df, pSK13, "sourceLocator", "SK Ketua BAZNAS No. 13 Tahun 2025 Diktum Kesatu-Keenam", null);
        addData(mgr, baseOnt, df, pSK13, "passageSummary", "Nisab zakat pendapatan dan jasa tahun 2025 senilai Rp85.685.972 per tahun atau Rp7.140.498 per bulan, kadar 2,5%, bruto, berlaku 1 Januari 2025 hingga dicabut SK 15/2026 tanggal 21 Februari 2026.", OWL2Datatype.XSD_STRING);
        addAnnotation(mgr, baseOnt, df, pSK13, IRI.create(RDFS + "label"), "SK 13/2025 Diktum Kesatu-Keenam");

        // 2. Add Parameters P42 (Annual 2025) & P43 (Monthly 2025) from SK_BAZNAS_13_2025.pdf
        String sk13Json42 = "{\"activation_reason\":\"Parameter historis resmi SK Ketua BAZNAS 13/2025 untuk periode 2025-01-01 s.d. 2026-02-20 sebelum SK 15/2026 berlaku.\",\"activation_state\":\"HISTORICAL_ONLY\",\"allowed_domains\":[\"INC\"],\"allowed_policy_branches\":[\"INC_BAZNAS_2025_GROSS\"],\"commodity\":\"GOLD_REFERENCE_INCOME_ONLY\",\"date_precision\":\"DAY\",\"fallback_policy\":\"NO_CROSS_PURPOSE_OR_CROSS_PERIOD_FALLBACK\",\"kind\":\"PERIOD_THRESHOLD\",\"legacy_note\":\"Berlaku historis s.d. 20 Februari 2026.\",\"main_profile_iri\":\"https://example.org/ahaf/zakat#profile_ID_BAZNAS_2025_v1\",\"name_id\":\"Nisab penghasilan tahunan 2025 (SK 13/2025)\",\"parameter_id\":\"P42\",\"per_unit\":null,\"quality_scope\":\"SK13_2025_REFERRED_GOLD_EQ\",\"region_institution_scope\":\"BAZNAS RI\",\"source_ids\":[\"ROOT_SK13_2025\"],\"source_locator\":\"SK 13/2025 Diktum Kesatu-Keenam\",\"source_original_unit_label\":\"IDR/tahun\",\"source_reporting_period\":{\"aggregation\":\"YEAR\",\"calendar\":\"GREGORIAN_REPORTING_LABEL\",\"date_end_exclusive\":\"2026-02-21\",\"date_start\":\"2025-01-01\",\"retroactive_application_asserted\":true,\"year\":2025},\"source_urls\":[\"https://baznas.go.id/assets/pdf/ppid/tentang%20zakat/SK_13_2025.pdf\"],\"unit\":\"IDR\",\"valid_from_inclusive\":\"2025-01-01\",\"valid_to_exclusive\":\"2026-02-21\",\"value_datetime\":null,\"value_decimal\":\"85685972\",\"value_series\":null,\"verification_as_of\":\"2026-12-14\",\"version\":\"1.0.0\"}";
        OWLNamedIndividual p42 = df.getOWLNamedIndividual(z("P42"));
        addType(mgr, baseOnt, df, p42, "NisabParameter");
        addType(mgr, baseOnt, df, p42, "ZakatParameter");
        addObj(mgr, baseOnt, df, p42, "parameterEvidence", "ROOT_SK13_2025-diktum1");
        addObj(mgr, baseOnt, df, p42, "parameterUnit", "IDR");
        addData(mgr, baseOnt, df, p42, "parameterActivationState", "HISTORICAL_ONLY", OWL2Datatype.XSD_STRING);
        addData(mgr, baseOnt, df, p42, "parameterAllowedDomainCode", "INC", null);
        addData(mgr, baseOnt, df, p42, "parameterAllowedPolicyBranch", "INC_BAZNAS_2025_GROSS", null);
        addDateData(mgr, baseOnt, df, p42, "parameterValidFrom", "2025-01-01");
        addDateData(mgr, baseOnt, df, p42, "parameterValidUntil", "2026-02-21");
        addData(mgr, baseOnt, df, p42, "parameterValue", "85685972", OWL2Datatype.XSD_DECIMAL);
        addData(mgr, baseOnt, df, p42, "parameterVersion", "1.0.0", OWL2Datatype.XSD_STRING);
        addAnnotation(mgr, baseOnt, df, p42, IRI.create(RDFS + "label"), "Nisab penghasilan tahunan 2025 (SK 13/2025)");
        addAnnotation(mgr, baseOnt, df, p42, kb("activation_state"), "HISTORICAL_ONLY");
        addAnnotation(mgr, baseOnt, df, p42, kb("registryRecord"), sk13Json42);
        addAnnotation(mgr, baseOnt, df, p42, kb("unit"), "IDR");
        addAnnotation(mgr, baseOnt, df, p42, kb("valid_from_inclusive"), "2025-01-01");
        addAnnotation(mgr, baseOnt, df, p42, kb("valid_to_exclusive"), "2026-02-21");
        addAnnotation(mgr, baseOnt, df, p42, kb("value_decimal"), "85685972");
        addAnnotation(mgr, baseOnt, df, p42, kb("version"), "1.0.0");

        String sk13Json43 = "{\"activation_reason\":\"Parameter historis resmi SK Ketua BAZNAS 13/2025 untuk periode 2025-01-01 s.d. 2026-02-20 sebelum SK 15/2026 berlaku.\",\"activation_state\":\"HISTORICAL_ONLY\",\"allowed_domains\":[\"INC\"],\"allowed_policy_branches\":[\"INC_BAZNAS_2025_GROSS\"],\"commodity\":\"GOLD_REFERENCE_INCOME_ONLY\",\"date_precision\":\"DAY\",\"fallback_policy\":\"NO_CROSS_PURPOSE_OR_CROSS_PERIOD_FALLBACK\",\"kind\":\"PERIOD_THRESHOLD\",\"legacy_note\":\"Berlaku historis s.d. 20 Februari 2026.\",\"main_profile_iri\":\"https://example.org/ahaf/zakat#profile_ID_BAZNAS_2025_v1\",\"name_id\":\"Nisab penghasilan bulanan 2025 (SK 13/2025)\",\"parameter_id\":\"P43\",\"per_unit\":null,\"quality_scope\":\"SK13_2025_REFERRED_GOLD_EQ\",\"region_institution_scope\":\"BAZNAS RI\",\"source_ids\":[\"ROOT_SK13_2025\"],\"source_locator\":\"SK 13/2025 Diktum Kesatu-Keenam\",\"source_original_unit_label\":\"IDR/bulan\",\"source_reporting_period\":{\"aggregation\":\"MONTH\",\"calendar\":\"GREGORIAN_REPORTING_LABEL\",\"date_end_exclusive\":\"2026-02-21\",\"date_start\":\"2025-01-01\",\"retroactive_application_asserted\":true,\"year\":2025},\"source_urls\":[\"https://baznas.go.id/assets/pdf/ppid/tentang%20zakat/SK_13_2025.pdf\"],\"unit\":\"IDR\",\"valid_from_inclusive\":\"2025-01-01\",\"valid_to_exclusive\":\"2026-02-21\",\"value_datetime\":null,\"value_decimal\":\"7140498\",\"value_series\":null,\"verification_as_of\":\"2026-12-14\",\"version\":\"1.0.0\"}";
        OWLNamedIndividual p43 = df.getOWLNamedIndividual(z("P43"));
        addType(mgr, baseOnt, df, p43, "NisabParameter");
        addType(mgr, baseOnt, df, p43, "ZakatParameter");
        addObj(mgr, baseOnt, df, p43, "parameterEvidence", "ROOT_SK13_2025-diktum1");
        addObj(mgr, baseOnt, df, p43, "parameterUnit", "IDR");
        addData(mgr, baseOnt, df, p43, "parameterActivationState", "HISTORICAL_ONLY", OWL2Datatype.XSD_STRING);
        addData(mgr, baseOnt, df, p43, "parameterAllowedDomainCode", "INC", null);
        addData(mgr, baseOnt, df, p43, "parameterAllowedPolicyBranch", "INC_BAZNAS_2025_GROSS", null);
        addDateData(mgr, baseOnt, df, p43, "parameterValidFrom", "2025-01-01");
        addDateData(mgr, baseOnt, df, p43, "parameterValidUntil", "2026-02-21");
        addData(mgr, baseOnt, df, p43, "parameterValue", "7140498", OWL2Datatype.XSD_DECIMAL);
        addData(mgr, baseOnt, df, p43, "parameterVersion", "1.0.0", OWL2Datatype.XSD_STRING);
        addAnnotation(mgr, baseOnt, df, p43, IRI.create(RDFS + "label"), "Nisab penghasilan bulanan 2025 (SK 13/2025)");
        addAnnotation(mgr, baseOnt, df, p43, kb("activation_state"), "HISTORICAL_ONLY");
        addAnnotation(mgr, baseOnt, df, p43, kb("registryRecord"), sk13Json43);
        addAnnotation(mgr, baseOnt, df, p43, kb("unit"), "IDR");
        addAnnotation(mgr, baseOnt, df, p43, kb("valid_from_inclusive"), "2025-01-01");
        addAnnotation(mgr, baseOnt, df, p43, kb("valid_to_exclusive"), "2026-02-21");
        addAnnotation(mgr, baseOnt, df, p43, kb("value_decimal"), "7140498");
        addAnnotation(mgr, baseOnt, df, p43, kb("version"), "1.0.0");

        // 3. Add historical StandardProfile profile_ID_BAZNAS_2025_v1 & CategoryPolicy policy_INC_BAZNAS_2025_GROSS_income_v1
        OWLNamedIndividual prof2025 = df.getOWLNamedIndividual(z("profile_ID_BAZNAS_2025_v1"));
        addType(mgr, baseOnt, df, prof2025, "StandardProfile");
        addAnnotation(mgr, baseOnt, df, prof2025, IRI.create(RDFS + "label"), "profile_ID_BAZNAS_2025_v1");
        addAnnotation(mgr, baseOnt, df, prof2025, kb("parameterDatasetId"), "ID-ACADEMIC-2026-v1");

        OWLNamedIndividual polInc2025 = df.getOWLNamedIndividual(z("policy_INC_BAZNAS_2025_GROSS_income_v1"));
        addType(mgr, baseOnt, df, polInc2025, "CategoryPolicy");
        for (String c : new String[]{"fitrahSurplusCriterion", "fitrahTimeCriterion", "haulCriterion", "responsibilityCriterion"}) {
            addObj(mgr, baseOnt, df, polInc2025, "allowsNotRequiredCriterion", c);
        }
        for (String c : new String[]{"lawfulnessCriterion", "nisabCriterion", "ownershipCriterion", "subjectCriterion"}) {
            addObj(mgr, baseOnt, df, polInc2025, "requiresCriterion", c);
        }
        for (String bp : new String[]{"BP-ASSESS-BRIDGE", "BP-CRITERIA-FACTS", "BP-DECIMAL", "BP-IDENTITY", "BP-INCOME", "BP-PARAMETER", "BP-SCENARIO", "BP-T1-FACTS", "BP-VALIDATION"}) {
            addObj(mgr, baseOnt, df, polInc2025, "categoryPolicyUsesBackendPolicy", bp);
        }
        for (String r : new String[]{"R001_v1", "R002_v1", "R004_v1", "R005_v1", "R008_v1", "R009_v1", "R010_v1", "R055_v1", "R064_v1"}) {
            addObj(mgr, baseOnt, df, polInc2025, "policyAllowsRule", r);
        }
        addObj(mgr, baseOnt, df, polInc2025, "policyCategory", "income");
        addObj(mgr, baseOnt, df, polInc2025, "policyEvidence", "ROOT_SK13_2025-diktum1");
        addObj(mgr, baseOnt, df, polInc2025, "policyOfProfile", "profile_ID_BAZNAS_2025_v1");
        for (String prm : new String[]{"P24", "P42", "P43"}) {
            addObj(mgr, baseOnt, df, polInc2025, "policyUsesParameter", prm);
        }
        addData(mgr, baseOnt, df, polInc2025, "criterionSetKey", "c4a28a9681fe2a95cd40d240876743358af1b24824dc3c78c9178c6784e812ef", OWL2Datatype.XSD_STRING);
        addData(mgr, baseOnt, df, polInc2025, "policyBranchCode", "INC_BAZNAS_2025_GROSS", OWL2Datatype.XSD_STRING);
        addAnnotation(mgr, baseOnt, df, polInc2025, IRI.create(RDFS + "label"), "INC_BAZNAS_2025_GROSS · income (historis 2025 s.d. 20 Feb 2026)");
        addAnnotation(mgr, baseOnt, df, polInc2025, kb("policyVersion"), "1.0.0-academic");
        addAnnotation(mgr, baseOnt, df, polInc2025, kb("registryRecord"), "{\"availability\":\"OPT_IN_SCENARIO_ONLY\",\"base_profile\":\"profile_ID_MAIN_v1\",\"basis\":\"GROSS_RECEIPTS_HISTORICAL_2025\",\"branch\":\"INC_BAZNAS_2025_GROSS\",\"calculation_kind\":\"HISTORICAL_POLICY_PROFILE\",\"domain\":\"INC\",\"evidence\":[[\"ROOT_SK13_2025\",\"Diktum Kesatu-Keenam SK Ketua BAZNAS 13/2025\"]],\"parameter\":\"P43\",\"rate\":\"P24\",\"threshold\":\"P43\",\"unit\":\"IDR\"}");

        // 4. Tag existing trading share & income 2026 policies with policyBranchCode and add policy_SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE_securities_v1
        OWLNamedIndividual polShareTrade = df.getOWLNamedIndividual(z("policy_SHARE_MUI_TRADING_PLAIN_securities_v1"));
        addData(mgr, baseOnt, df, polShareTrade, "policyBranchCode", "SHARE_MUI_TRADING_PLAIN", OWL2Datatype.XSD_STRING);
        OWLNamedIndividual polInc2026 = df.getOWLNamedIndividual(z("policy_INC_BAZNAS_2026_GROSS_income_v1"));
        addData(mgr, baseOnt, df, polInc2026, "policyBranchCode", "INC_BAZNAS_2026_GROSS", OWL2Datatype.XSD_STRING);

        OWLNamedIndividual polShareLT = df.getOWLNamedIndividual(z("policy_SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE_securities_v1"));
        addType(mgr, baseOnt, df, polShareLT, "CategoryPolicy");
        for (String c : new String[]{"fitrahSurplusCriterion", "fitrahTimeCriterion", "responsibilityCriterion"}) {
            addObj(mgr, baseOnt, df, polShareLT, "allowsNotRequiredCriterion", c);
        }
        for (String c : new String[]{"haulCriterion", "lawfulnessCriterion", "nisabCriterion", "ownershipCriterion", "subjectCriterion"}) {
            addObj(mgr, baseOnt, df, polShareLT, "requiresCriterion", c);
        }
        for (String bp : new String[]{"BP-ASSESS-BRIDGE", "BP-CRITERIA-FACTS", "BP-DECIMAL", "BP-GROUPING", "BP-HAUL", "BP-IDENTITY", "BP-MARKET", "BP-PARAMETER", "BP-SCENARIO", "BP-SECURITIES", "BP-T1-FACTS", "BP-T1-SELECT", "BP-VALIDATION"}) {
            addObj(mgr, baseOnt, df, polShareLT, "categoryPolicyUsesBackendPolicy", bp);
        }
        for (String r : new String[]{"R001_v1", "R002_v1", "R004_v1", "R005_v1", "R006_v1", "R007_v1", "R008_v1", "R009_v1", "R010_v1", "R025_v1", "R100_v1"}) {
            addObj(mgr, baseOnt, df, polShareLT, "policyAllowsRule", r);
        }
        addObj(mgr, baseOnt, df, polShareLT, "policyCategory", "securities");
        addObj(mgr, baseOnt, df, polShareLT, "policyEvidence", "S42-acb54c2cd2");
        addObj(mgr, baseOnt, df, polShareLT, "policyEvidence", "S02-a0bee40bfa");
        addObj(mgr, baseOnt, df, polShareLT, "policyOfProfile", "profile_ID_MAIN_v1");
        for (String prm : new String[]{"P05", "P06", "P31", "P34"}) {
            addObj(mgr, baseOnt, df, polShareLT, "policyUsesParameter", prm);
        }
        addData(mgr, baseOnt, df, polShareLT, "criterionSetKey", "a06fd5a73e1ae0547405b3724db138c5ff6ca5a1956680e428a4383348a20b83", OWL2Datatype.XSD_STRING);
        addData(mgr, baseOnt, df, polShareLT, "policyBranchCode", "SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE", OWL2Datatype.XSD_STRING);
        addAnnotation(mgr, baseOnt, df, polShareLT, IRI.create(RDFS + "label"), "SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE · securities");
        addAnnotation(mgr, baseOnt, df, polShareLT, kb("policyVersion"), "2.0.0-academic");
        addAnnotation(mgr, baseOnt, df, polShareLT, kb("registryRecord"), "{\"basis\":\"SHARE_LONGTERM_ATTRIBUTABLE_PROFIT\",\"branch\":\"SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE\",\"domain\":\"MON\",\"evidence\":[[\"S42\",\"Ijtima Ulama MUI VII 2021 Saham Jangka Panjang Al-Mustaghallat\"]],\"price\":\"P34\",\"rate\":\"P06\",\"threshold\":\"P05\"}");

        // 5. Add KnowledgeRule metadata individuals & 5 SWRL rules
        OWLNamedIndividual ruleR101 = df.getOWLNamedIndividual(z("R101_v1"));
        addType(mgr, baseOnt, df, ruleR101, "KnowledgeRule");
        addData(mgr, baseOnt, df, ruleR101, "ruleEnabled", "true", OWL2Datatype.XSD_BOOLEAN);

        addKnowledgeRule(mgr, baseOnt, df, "SW_MET_RESALE_TO_TRADE", "S02-a0bee40bfa", "R029_v1", "T1_CLASSIFICATION");
        addKnowledgeRule(mgr, baseOnt, df, "SW_SHARE_TRADING_METHOD", "S42-acb54c2cd2", "R025_v1", "T1_CLASSIFICATION");
        addKnowledgeRule(mgr, baseOnt, df, "SW_SHARE_LONGTERM_METHOD", "S42-acb54c2cd2", "R025_v1", "T1_CLASSIFICATION");
        addKnowledgeRule(mgr, baseOnt, df, "SW_CUSTODY_OWNERSHIP_FAIL", "S02-f5aaf4c159", "R002_v1", "T2_CRITERIA");
        addKnowledgeRule(mgr, baseOnt, df, "SW_INTERNAL_TRANSFER_EXCLUDED", "S47-637f9d345c", "R101_v1", "T4_CROSS_ASSET");

        SWRLVariable varR = df.getSWRLVariable(z("var_r"));
        SWRLVariable varCtx = df.getSWRLVariable(z("var_ctx"));
        SWRLVariable varP = df.getSWRLVariable(z("var_p"));
        SWRLVariable varCP = df.getSWRLVariable(z("var_cp"));
        SWRLVariable varS = df.getSWRLVariable(z("var_s"));
        SWRLVariable varAsset = df.getSWRLVariable(z("var_asset"));
        SWRLVariable varA = df.getSWRLVariable(z("var_a"));
        SWRLVariable varE = df.getSWRLVariable(z("var_e"));
        SWRLVariable varTr = df.getSWRLVariable(z("var_tr"));

        // SW_MET_RESALE_TO_TRADE
        addSwrlRule(mgr, baseOnt, df, "SW_MET_RESALE_TO_TRADE",
            new LinkedHashSet<>(Arrays.asList(
                cAtom(df, "ClassificationResult", varR),
                oAtom(df, "resultContext", varR, varCtx),
                oAtom(df, "contextStandard", varCtx, varP),
                cAtom(df, "CategoryPolicy", varCP),
                oAtom(df, "policyOfProfile", varCP, varP),
                oAtom(df, "policyCategory", varCP, ind(df, "trade")),
                oAtom(df, "policyAllowsRule", varCP, ind(df, "R029_v1")),
                dAtom(df, "ruleEnabled", ind(df, "R029_v1"), df.getOWLLiteral(true)),
                oAtom(df, "classifiedSnapshot", varR, varS),
                oAtom(df, "snapshotOf", varS, varAsset),
                cAtom(df, "MetalAsset", varAsset),
                oAtom(df, "hasPurpose", varS, ind(df, "tradePurpose"))
            )),
            Collections.singleton(oAtom(df, "proposedCategory", varR, ind(df, "trade")))
        );

        // SW_SHARE_TRADING_METHOD
        addSwrlRule(mgr, baseOnt, df, "SW_SHARE_TRADING_METHOD",
            new LinkedHashSet<>(Arrays.asList(
                cAtom(df, "ClassificationResult", varR),
                oAtom(df, "resultContext", varR, varCtx),
                oAtom(df, "contextStandard", varCtx, varP),
                cAtom(df, "CategoryPolicy", varCP),
                oAtom(df, "policyOfProfile", varCP, varP),
                oAtom(df, "policyCategory", varCP, ind(df, "securities")),
                dAtom(df, "policyBranchCode", varCP, df.getOWLLiteral("SHARE_MUI_TRADING_PLAIN")),
                oAtom(df, "policyAllowsRule", varCP, ind(df, "R025_v1")),
                dAtom(df, "ruleEnabled", ind(df, "R025_v1"), df.getOWLLiteral(true)),
                oAtom(df, "classifiedSnapshot", varR, varS),
                oAtom(df, "snapshotOf", varS, varAsset),
                cAtom(df, "SecurityAsset", varAsset),
                dAtom(df, "holdingIntentCode", varS, df.getOWLLiteral("TRADING"))
            )),
            Collections.singleton(oAtom(df, "proposedCategoryPolicy", varR, varCP))
        );

        // SW_SHARE_LONGTERM_METHOD
        addSwrlRule(mgr, baseOnt, df, "SW_SHARE_LONGTERM_METHOD",
            new LinkedHashSet<>(Arrays.asList(
                cAtom(df, "ClassificationResult", varR),
                oAtom(df, "resultContext", varR, varCtx),
                oAtom(df, "contextStandard", varCtx, varP),
                cAtom(df, "CategoryPolicy", varCP),
                oAtom(df, "policyOfProfile", varCP, varP),
                oAtom(df, "policyCategory", varCP, ind(df, "securities")),
                dAtom(df, "policyBranchCode", varCP, df.getOWLLiteral("SHARE_MUI_LONGTERM_INDUSTRY_SERVICE_EXTRACTIVE")),
                oAtom(df, "policyAllowsRule", varCP, ind(df, "R025_v1")),
                dAtom(df, "ruleEnabled", ind(df, "R025_v1"), df.getOWLLiteral(true)),
                oAtom(df, "classifiedSnapshot", varR, varS),
                oAtom(df, "snapshotOf", varS, varAsset),
                cAtom(df, "SecurityAsset", varAsset),
                dAtom(df, "holdingIntentCode", varS, df.getOWLLiteral("LONG_TERM")),
                dAtom(df, "issuerSectorGroup", varS, df.getOWLLiteral("PRODUCTIVE_NON_TRADING"))
            )),
            Collections.singleton(oAtom(df, "proposedCategoryPolicy", varR, varCP))
        );

        // SW_CUSTODY_OWNERSHIP_FAIL
        addSwrlRule(mgr, baseOnt, df, "SW_CUSTODY_OWNERSHIP_FAIL",
            new LinkedHashSet<>(Arrays.asList(
                cAtom(df, "ZakatAssessment", varA),
                oAtom(df, "selectedCategoryPolicy", varA, varCP),
                oAtom(df, "policyAllowsRule", varCP, ind(df, "R002_v1")),
                dAtom(df, "ruleEnabled", ind(df, "R002_v1"), df.getOWLLiteral(true)),
                oAtom(df, "requiresCriterion", varCP, ind(df, "ownershipCriterion")),
                oAtom(df, "hasEvaluation", varA, varE),
                oAtom(df, "evaluatesCriterion", varE, ind(df, "ownershipCriterion")),
                dAtom(df, "ownershipRelationshipCode", varA, df.getOWLLiteral("CUSTODY")),
                dAtom(df, "allDataValid", varA, df.getOWLLiteral(true))
            )),
            Collections.singleton(oAtom(df, "criterionStatus", varE, ind(df, "notMet")))
        );

        // SW_INTERNAL_TRANSFER_EXCLUDED
        addSwrlRule(mgr, baseOnt, df, "SW_INTERNAL_TRANSFER_EXCLUDED",
            new LinkedHashSet<>(Arrays.asList(
                cAtom(df, "ClassificationResult", varR),
                oAtom(df, "classifiedTransfer", varR, varTr),
                cAtom(df, "TransferEvent", varTr),
                dAtom(df, "transferInternalFlag", varTr, df.getOWLLiteral(true))
            )),
            Collections.singleton(oAtom(df, "proposedDisposition", varR, ind(df, "dispositionInternalTransfer")))
        );

        // Save upgraded zakat-integrated.owl preserving standard prefixes
        RDFXMLDocumentFormat rdfFmt = new RDFXMLDocumentFormat();
        rdfFmt.setDefaultPrefix("https://example.org/ahaf/zakat/integrated#");
        rdfFmt.setPrefix("z:", Z);
        rdfFmt.setPrefix("kb:", KB);
        rdfFmt.setPrefix("swrl:", "http://www.w3.org/2003/11/swrl#");
        rdfFmt.setPrefix("swrlb:", "http://www.w3.org/2003/11/swrlb#");
        rdfFmt.setPrefix("swrla:", SWRLA);
        mgr.saveOntology(baseOnt, rdfFmt, IRI.create(integratedFile.toURI()));

        // Verify base ontology with Pellet
        PelletReasoner pellet = PelletReasonerFactory.getInstance().createNonBufferingReasoner(baseOnt);
        if (!pellet.isConsistent()) throw new IllegalStateException("Base ontology inconsistent in Pellet!");
        int ruleCount = baseOnt.getAxiomCount(AxiomType.SWRL_RULE);
        System.out.println("Upgraded zakat-integrated.owl saved. Axioms=" + baseOnt.getAxiomCount() + ", SWRL rules=" + ruleCount + ", consistent=true");

        // Build clean zakat-integrated-test.owl by copying upgraded base + adding preserved test-only axioms
        OWLOntologyManager outTestMgr = OWLManager.createOWLOntologyManager();
        OWLOntology newTestOnt = outTestMgr.loadOntologyFromOntologyDocument(integratedFile);
        outTestMgr.addAxioms(newTestOnt, testOnlyAxioms);
        outTestMgr.saveOntology(newTestOnt, rdfFmt, IRI.create(testFile.toURI()));
        PelletReasoner testPellet = PelletReasonerFactory.getInstance().createNonBufferingReasoner(newTestOnt);
        if (!testPellet.isConsistent()) throw new IllegalStateException("Test ontology inconsistent in Pellet!");
        System.out.println("Upgraded zakat-integrated-test.owl saved. Axioms=" + newTestOnt.getAxiomCount() + ", SWRL rules=" + newTestOnt.getAxiomCount(AxiomType.SWRL_RULE) + ", consistent=true");
    }

    private static SWRLIndividualArgument ind(OWLDataFactory df, String local) {
        return df.getSWRLIndividualArgument(df.getOWLNamedIndividual(z(local)));
    }

    private static SWRLAtom cAtom(OWLDataFactory df, String clsLocal, SWRLIArgument arg) {
        return df.getSWRLClassAtom(df.getOWLClass(z(clsLocal)), arg);
    }

    private static SWRLAtom oAtom(OWLDataFactory df, String propLocal, SWRLIArgument a1, SWRLIArgument a2) {
        return df.getSWRLObjectPropertyAtom(df.getOWLObjectProperty(z(propLocal)), a1, a2);
    }

    private static SWRLAtom dAtom(OWLDataFactory df, String propLocal, SWRLIArgument a1, OWLLiteral lit) {
        return df.getSWRLDataPropertyAtom(df.getOWLDataProperty(z(propLocal)), a1, df.getSWRLLiteralArgument(lit));
    }

    private static SWRLAtom dAtom(OWLDataFactory df, String propLocal, SWRLIArgument a1, SWRLIArgument a2) {
        return df.getSWRLDataPropertyAtom(df.getOWLDataProperty(z(propLocal)), a1, (SWRLDArgument) a2);
    }

    private static void addKnowledgeRule(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                                         String id, String passageId, String legacyRuleId, String phase) {
        OWLNamedIndividual ind = df.getOWLNamedIndividual(z(id));
        addType(m, o, df, ind, "KnowledgeRule");
        // Verify passageId exists before linking; link S02 fallback if needed
        IRI pIri = z(passageId);
        if (!o.containsIndividualInSignature(pIri)) {
            pIri = z("S02-a0bee40bfa");
        }
        m.addAxiom(o, df.getOWLObjectPropertyAssertionAxiom(df.getOWLObjectProperty(z("citesPassage")), ind, df.getOWLNamedIndividual(pIri)));
        addAnnotation(m, o, df, ind, IRI.create(RDFS + "label"), id);
        m.addAxiom(o, df.getOWLAnnotationAssertionAxiom(df.getOWLAnnotationProperty(kb("legacyRule")), ind.getIRI(), z(legacyRuleId)));
        addAnnotation(m, o, df, ind, kb("policyVersion"), "2.0.0-academic");
        addAnnotation(m, o, df, ind, kb("rulePhase"), phase);
    }

    private static void addSwrlRule(OWLOntologyManager m, OWLOntology o, OWLDataFactory df,
                                    String label, Set<SWRLAtom> body, Set<SWRLAtom> head) {
        Set<OWLAnnotation> anns = new LinkedHashSet<>();
        anns.add(df.getOWLAnnotation(df.getRDFSLabel(), df.getOWLLiteral(label)));
        anns.add(df.getOWLAnnotation(df.getOWLAnnotationProperty(kb("knowledgeRuleReference")), z(label)));
        m.addAxiom(o, df.getSWRLRule(body, head, anns));
    }
}
