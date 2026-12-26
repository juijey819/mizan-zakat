import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.reasoner.*;
import com.clarkparsia.pellet.owlapiv3.*;
public class Verify {
 static final String z="https://example.org/ahaf/zakat#";
 static OWLDataFactory df=OWLManager.getOWLDataFactory();
 static OWLNamedIndividual ind(String s){return df.getOWLNamedIndividual(IRI.create(z+s));}
 static OWLOntology load(String path)throws Exception{
 return OWLManager.createOWLOntologyManager().loadOntologyFromOntologyDocument(new File(path));}
 static void exactly(PelletReasoner r,OWLNamedIndividual subject,String prop,String expected){
 Set<OWLNamedIndividual> actual=r.getObjectPropertyValues(subject,df.getOWLObjectProperty(IRI.create(z+prop))).getFlattened();
 check(actual.equals(expected==null?Collections.emptySet():Collections.singleton(ind(expected))));}
 static void check(boolean b){if(!b)throw new AssertionError();}
 static Set<OWLAxiom> semantic(OWLOntology o){
 Set<OWLAxiom> result=new HashSet<>();
 for(OWLAxiom ax:o.getAxioms()){
 if(!ax.getAnonymousIndividuals().isEmpty()){
 check(ax instanceof OWLAnnotationAssertionAxiom &&
 ((OWLAnnotationAssertionAxiom)ax).getProperty().getIRI().toString().endsWith("#knowledgeRuleReference"));
 continue;}
 result.add(ax instanceof SWRLRule?ax.getAxiomWithoutAnnotations():ax);}
 return result;}
 static void compare(OWLOntology a,OWLOntology b,int added){
 Set<OWLAxiom> before=semantic(a),after=semantic(b);
 check(after.containsAll(before));check(after.size()==before.size()+added);
 check(a.getAxiomCount(AxiomType.SWRL_RULE)==45&&b.getAxiomCount(AxiomType.SWRL_RULE)==45);
 System.out.println("AUDIT axioms="+a.getAxiomCount()+" -> "+b.getAxiomCount()+" added="+added+" SWRL_logical_equal=true");}
 public static void main(String[] args)throws Exception{
 OWLOntology src=load(args[0]),main=load("ontology/zakat-integrated.owl"),test=load("ontology/zakat-integrated-test.owl");
 compare(src,main,0);compare(main,test,68);
 OWLOntology o=args.length==1?test:main;
 if(args.length>1){
  OWLOntology f=load(args[1]);
  o.getOWLOntologyManager().addAxioms(o,f.getAxioms());}
 PelletReasoner r=PelletReasonerFactory.getInstance().createReasoner(o);
 System.out.println("AUDIT consistent="+r.isConsistent()+" pelletRules="+r.getKB().getRules().size()+" normalized="+r.getKB().getNormalizedRules().size());
 check(r.isConsistent() && r.getKB().getRules().size()==45);
 List<String> tasks=args.length==1?Arrays.asList("SW_R035 CASE_AGR_RAINFED_001 applicableRate P10","SW_R036 CASE_AGR_COSTIRRIGATION_001 applicableRate P11","NEG CASE_AGR_UNKNOWN_001 applicableRate -"):Files.readAllLines(Paths.get(args[2]));
 int failed=0;
 for(String line:tasks){
  String[] part=line.split(" ");
  OWLNamedIndividual x=ind(part[1]);
  OWLObjectProperty p=df.getOWLObjectProperty(IRI.create(z+part[2]));
  check(o.containsIndividualInSignature(x.getIRI()));
  for(OWLObjectPropertyAssertionAxiom ax:o.getObjectPropertyAssertionAxioms(x))check(!ax.getProperty().equals(p));
  if(args.length==1){
   String id=part[1],harvest=id+"_HARVEST",ctx=id+"_CTX";
   exactly(r,x,"assessmentHarvest",harvest);
   exactly(r,x,"assessmentContext",ctx);
   exactly(r,ind(ctx),"contextSubject",id+"_SUBJECT");
   exactly(r,ind(ctx),"contextPeriod",id+"_PERIOD");
   exactly(r,ind(harvest),"hasIrrigationMethod",id.contains("RAINFED")?"rainFed":id.contains("COSTIRRIGATION")?"costIrrigation":null);
   for(String suffix:new String[]{"","_HARVEST","_CTX","_SUBJECT","_PERIOD"})
    check(r.getSameIndividuals(ind(id+suffix)).getEntities().equals(Collections.singleton(ind(id+suffix))));
   System.out.println("ISOLATION "+id+" singletonIdentities=true uniqueContextSubjectPeriodHarvest=true methodsExact=true");
  }
  Set<String> results=new TreeSet<>();
  for(OWLNamedIndividual v:r.getObjectPropertyValues(x,p).getFlattened())results.add(v.getIRI().toString().replace(z,""));
  String actual=results.isEmpty()?"-":String.join(",",results);
  boolean pass=actual.equals(part[3]);
  System.out.println("RESULT "+line+" "+actual+" "+(pass?"PASS":"FAIL"));
  if(!pass)failed++;
 }
 r.dispose();check(failed==0);
 }
}
