import java.io.*;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.*;
import com.clarkparsia.pellet.owlapiv3.*;
import com.fasterxml.jackson.databind.ObjectMapper;
public class Profile {
 public static void main(String[] args)throws Exception{
  OWLOntologyManager m=OWLManager.createOWLOntologyManager();
  OWLOntology o=m.loadOntologyFromOntologyDocument(new File(args[0]));
  OWLOntology core=m.createOntology(o.getAxioms());
  m.removeAxioms(core,core.getAxioms(AxiomType.SWRL_RULE));
  OWLProfileReport profile=new OWL2DLProfile().checkOntology(core);
  Map<String,Object> result=new LinkedHashMap<>();
  result.put("coreAxioms",core.getAxiomCount());result.put("coreDL",profile.isInProfile());
  List<String> violations=new ArrayList<>();
  for(OWLProfileViolation x:profile.getViolations())violations.add(x.toString());
  result.put("violations",violations);
  System.err.println("profile: "+profile.isInProfile()+" "+violations.size()+" "+violations.stream().limit(2).toArray().length);
  if(!violations.isEmpty())System.err.println(violations.get(0));
  PelletReasoner r=PelletReasonerFactory.getInstance().createReasoner(o);
  result.put("java",System.getProperty("java.version"));
  result.put("engine",r.getReasonerName()); result.put("consistent",r.isConsistent());
  result.put("rules",r.getKB().getRules().size());
  result.put("unsatisfiable",r.getUnsatisfiableClasses().getEntitiesMinusBottom().toString());
  OWLDataFactory f=m.getOWLDataFactory();String z="https://example.org/ahaf/zakat#";
  result.put("CashAsset_subclass_MoneyAsset",r.isEntailed(f.getOWLSubClassOfAxiom(f.getOWLClass(IRI.create(z+"CashAsset")),f.getOWLClass(IRI.create(z+"MoneyAsset")))));
  result.put("imports",o.getImportsDeclarations().size());
  new ObjectMapper().writerWithDefaultPrettyPrinter().writeValue(new File("evaluation/profile.json"),result);
  r.dispose();
 }
}
