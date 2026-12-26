import java.io.File;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import com.clarkparsia.pellet.owlapiv3.PelletReasoner;
import com.clarkparsia.pellet.owlapiv3.PelletReasonerFactory;

public class Ablation {
    private static final String Z = "https://example.org/ahaf/zakat#";

    private static boolean entails(OWLOntology ont, OWLDataFactory df, String sLocal, String pLocal, String oLocal) {
        PelletReasoner r = PelletReasonerFactory.getInstance().createNonBufferingReasoner(ont);
        if (!r.isConsistent()) throw new IllegalStateException("Inconsistent ontology during ablation!");
        OWLNamedIndividual subj = df.getOWLNamedIndividual(IRI.create(Z + sLocal));
        OWLObjectProperty prop = df.getOWLObjectProperty(IRI.create(Z + pLocal));
        OWLNamedIndividual obj = df.getOWLNamedIndividual(IRI.create(Z + oLocal));
        return r.getObjectPropertyValues(subj, prop).containsEntity(obj);
    }

    private static OWLOntology cloneWithFixtures(File baseOwl, File fixturesOwl, String ablateRuleLabel) throws Exception {
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        OWLOntology o = m.loadOntologyFromOntologyDocument(baseOwl);
        OWLOntology f = m.loadOntologyFromOntologyDocument(fixturesOwl);
        m.addAxioms(o, f.getAxioms());
        if (ablateRuleLabel != null && !ablateRuleLabel.isEmpty()) {
            Set<String> targets = new HashSet<>(Arrays.asList(ablateRuleLabel.split(",")));
            List<OWLAxiom> toDrop = new ArrayList<>();
            for (SWRLRule r : o.getAxioms(AxiomType.SWRL_RULE)) {
                for (OWLAnnotation a : r.getAnnotations()) {
                    if (a.getValue() instanceof OWLLiteral &&
                        targets.contains(((OWLLiteral) a.getValue()).getLiteral())) {
                        toDrop.add(r);
                    }
                }
            }
            if (toDrop.isEmpty()) throw new IllegalStateException("Rule not found: " + ablateRuleLabel);
            m.removeAxioms(o, new HashSet<>(toDrop));
        }
        return o;
    }

    public static void main(String[] args) throws Exception {
        File baseOwl = new File(args[0]);
        File fixturesOwl = new File(args[1]);
        OWLOntologyManager dfMgr = OWLManager.createOWLOntologyManager();
        OWLDataFactory df = dfMgr.getOWLDataFactory();

        // args[2..]: ruleLabel:subj:prop:obj
        for (int i = 2; i < args.length; i++) {
            String[] parts = args[i].split(":");
            String ruleLabel = parts[0];
            String subj = parts[1];
            String prop = parts[2];
            String obj = parts[3];

            OWLOntology withRule = cloneWithFixtures(baseOwl, fixturesOwl, null);
            boolean before = entails(withRule, df, subj, prop, obj);
            OWLOntology withoutRule = cloneWithFixtures(baseOwl, fixturesOwl, ruleLabel);
            boolean after = entails(withoutRule, df, subj, prop, obj);
            System.out.println("ABLATION " + ruleLabel + " (" + subj + " " + prop + " " + obj + "): with_rule=" + before + " without_rule=" + after);
            if (!before || after) {
                throw new AssertionError("Ablation failed for " + ruleLabel + ": before=" + before + " after=" + after);
            }
        }
        System.out.println("PASS ALL ABLATIONS (" + (args.length - 2) + " rules)");
    }
}
