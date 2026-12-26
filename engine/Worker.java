import com.clarkparsia.pellet.owlapiv3.*;
import com.fasterxml.jackson.databind.*;
import java.io.*;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.vocab.OWL2Datatype;

/** One immutable ontology snapshot. Fresh reasoner and ABox per request, no rule text from clients. */
public class Worker {
 static final String Z="https://example.org/ahaf/zakat#";
 final ObjectMapper json=new ObjectMapper();
 final OWLDataFactory df=OWLManager.getOWLDataFactory();
 final List<OWLAxiom> baseNonRules=new ArrayList<>();
 final List<OWLAxiom> baseRules=new ArrayList<>();
 final OWLOntology source;
 Worker(String path) throws Exception {
  source=OWLManager.createOWLOntologyManager().loadOntologyFromOntologyDocument(new File(path));
  if(source.getAxiomCount(AxiomType.SWRL_RULE)!=55||!source.getImportsDeclarations().isEmpty())throw new IllegalStateException("Snapshot mismatch");
  for(OWLAxiom ax:source.getAxioms()){
   if(ax instanceof OWLAnnotationAxiom)continue;
   if(ax instanceof SWRLRule)baseRules.add(ax);
   else baseNonRules.add(ax);
  }
  baseNonRules.sort(Comparator.comparing(a->(a instanceof OWLDeclarationAxiom?"0:":a instanceof OWLLogicalAxiom&&!(a instanceof OWLIndividualAxiom)?"1:":"2:")+a.toString()));
  baseRules.sort(Comparator.comparing(OWLAxiom::toString));
 }
 IRI iri(String value){if(!value.matches("[A-Za-z0-9._-]+"))throw new IllegalArgumentException("Bad ID");return IRI.create(Z+value);}
 OWLNamedIndividual ind(String id){return df.getOWLNamedIndividual(iri(id));}
 OWLAxiom fact(JsonNode a){
  OWLNamedIndividual s=ind(a.get(0).asText());String p=a.get(1).asText(),o=a.get(2).asText();
  if("type".equals(p)){
   if(!source.containsClassInSignature(iri(o)))throw new IllegalArgumentException(o);
   return df.getOWLClassAssertionAxiom(df.getOWLClass(iri(o)),s);
  }
  if(source.containsObjectPropertyInSignature(iri(p)))
   return df.getOWLObjectPropertyAssertionAxiom(df.getOWLObjectProperty(iri(p)),s,ind(o));
  if(!source.containsDataPropertyInSignature(iri(p)))throw new IllegalArgumentException(p);
  OWL2Datatype type;
  switch(o.substring(0,2)){
   case "b:":type=OWL2Datatype.XSD_BOOLEAN;break;
   case "i:":type=OWL2Datatype.XSD_INTEGER;break;
   case "d:":type=OWL2Datatype.XSD_DECIMAL;break;
   case "s:":type=OWL2Datatype.XSD_STRING;break;
   default:throw new IllegalArgumentException("datatype");
  }
  return df.getOWLDataPropertyAssertionAxiom(df.getOWLDataProperty(iri(p)),s,df.getOWLLiteral(o.substring(2),type));
 }
 Map<String,Object> run(JsonNode req)throws Exception{
  long t=System.nanoTime();
  OWLOntologyManager m=OWLManager.createOWLOntologyManager();
  Set<OWLAxiom> axioms=new LinkedHashSet<>(baseNonRules);
  for(JsonNode a:req.path("facts"))axioms.add(fact(a));
  axioms.addAll(baseRules);
  OWLOntology o=m.createOntology(axioms);
  PelletReasoner r=PelletReasonerFactory.getInstance().createReasoner(o);
  try{
   Map<String,Object> result=new LinkedHashMap<>();
   result.put("consistent",r.isConsistent());
   result.put("rules",r.getKB().getRules().size());
   result.put("engine",r.getReasonerName());
   if(r.isConsistent()){
    List<JsonNode> out=new ArrayList<>();
    Map<String,Set<OWLNamedIndividual>> cache=new HashMap<>();
    for(JsonNode a:req.path("queries")){
     String s=a.get(0).asText(),p=a.get(1).asText(),v=a.get(2).asText();
     if("type".equals(p)){
      if(r.isEntailed(fact(a)))out.add(a);
     }else{
      Set<OWLNamedIndividual> found=cache.computeIfAbsent(s+" "+p,k->r.getObjectPropertyValues(ind(s),df.getOWLObjectProperty(iri(p))).getFlattened());
      if(found.contains(ind(v)))out.add(a);
     }
    }
    result.put("observed",out);
   }
   result.put("milliseconds",(System.nanoTime()-t)/1000000);
   return result;
  }finally{r.dispose();m.removeOntology(o);}
 }
 public static void main(String[] args)throws Exception{
  Worker w=new Worker(args[0]);
  BufferedReader reader=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));
  String line;
  while((line=reader.readLine())!=null){
   try{System.out.println(w.json.writeValueAsString(w.run(w.json.readTree(line))));}
   catch(Exception e){System.out.println(w.json.writeValueAsString(Collections.singletonMap("error",e.toString())));}
  }
 }
}
