"""Portable structural checks; does NOT execute the production SWRLAPI/Drools layer.
Install requirements-validation.txt, or set ZAKAT_TEST_DEPS to an isolated package directory.
Run: python validate_ontology.py
"""
import os,sys,pathlib,json,re,hashlib,platform,datetime
P=pathlib.Path(__file__).resolve().parent
deps=os.environ.get('ZAKAT_TEST_DEPS')
if deps:sys.path.insert(0,deps)
elif (P/'deps').exists():sys.path.insert(0,str(P/'deps'))
from rdflib import Graph,Namespace,RDF,OWL,Literal,URIRef,XSD
from rdflib.plugins.sparql.parser import parseQuery
import rdflib,jpype,owlready2
checks=[]
def check(i,name,actual,expected=True,scope='STRUCTURAL'):
 checks.append({'id':i,'name':name,'status':'PASS' if actual==expected else 'FAIL','actual':actual,'expected':expected,'scope':scope})
c=json.loads((P/'schema_catalog.json').read_text())
s=json.loads((P/'swrl_rule_spec.json').read_text())
m=json.loads((P/'rule_layer_map.json').read_text())
Z=Namespace(c['namespace'])
g=Graph().parse(P/'ontology_schema_reference.ttl',format='turtle')
demo=Graph().parse(P/'axiom_examples.ttl',format='turtle')
shapes=Graph().parse(P/'shapes_core.ttl',format='turtle')
check('V01','RDF/Turtle parse and nonempty schema',len(g)>0)
check('V02','Schema counts exactly match JSON catalog',all(c['counts'][k]==len(c[v]) for k,v in [('classes','classes'),('object_properties','object_properties'),('data_properties','data_properties'),('individuals','individuals')]))
allids={i['id'] for kind in ['classes','object_properties','data_properties','individuals'] for i in c[kind]}
check('V03','No class/property/individual IRI collisions',len(allids)==sum(len(c[k]) for k in ['classes','object_properties','data_properties','individuals']))
check('V04','All141 legacy logical rule IDs mapped once',{r['rule_id'] for r in m['rules']}=={f'R{i:03d}' for i in range(1,142)} and len(m['rules'])==141)
signatures={x['id'] for key in ['classes','object_properties','data_properties'] for x in c[key]}
swrlall=s['rules']+s['compiled_policy_rules'];undef=[];unbound=[]
for rule in swrlall:
 names=set(re.findall(r'(?<![:\w])([A-Za-z][A-Za-z0-9]*)\(',rule['swrl']))
 undef += [(rule['id'],x) for x in names-signatures]
 body=set(re.findall(r'\?[A-Za-z][A-Za-z0-9]*',rule['body']));head=set(re.findall(r'\?[A-Za-z][A-Za-z0-9]*',rule['head']))
 unbound += [(rule['id'],x) for x in head-body]
check('V05','All concrete SWRL predicate signatures declared',undef,[],'STATIC_RULE_SPEC')
check('V06','All SWRL head variables bound in positive body',unbound,[],'STATIC_RULE_SPEC')
check('V07','Concrete SWRL count matches manifest',len(swrlall),s['counts']['total_concrete_rules'],'STATIC_RULE_SPEC')
queries={q.name:q.read_text() for q in sorted((P/'queries').glob('*.rq'))}
for i,(name,text) in enumerate(queries.items()):
 parseQuery(text);check('Q'+str(i+1).zfill(2),name+' parsed',True,True,'SPARQL_PARSE')

# A query fixture is deliberately synthetic; asserted amount is not a domain calculation result.
qg=g+demo
for subj,pred,obj in [
 ('qClass','resultContext','demoContext'),('qClass','classifiedSnapshot','demoSnapshot'),('qClass','proposedCategory','gold'),('qClass','selectedCategory','gold'),('qClass','classificationStatus','classificationUnique'),
 ('demoObligation','selectedCategoryPolicy','qPolicy'),('qPolicy','requiresCriterion','nisabCriterion'),('demoObligation','hasEvaluation','demoEvaluation'),('demoEvaluation','evaluatesCriterion','nisabCriterion'),
 ('demoCalculation','hasCalculationResult','qResult'),('qResult','resultUnit','IDR'),('demoCalculation','usesParameter','qParameter'),
 ('qComparison','baseline','demoCalculation'),('qComparison','alternative','qAlternative'),('qAlternative','assessmentContext','qAltContext'),('demoContext','contextIncludesSnapshot','demoSnapshot'),('demoSnapshot','originatesFromIncome','qIncome'),
 ('demoObligation','hasReasoningStep','demoStep'),('qPolicy','policyAllowsRule','qMissingRule')]:qg.add((Z[subj],Z[pred],Z[obj]))
for subj,cls in [('qClass','ClassificationResult'),('qComparison','ScenarioComparison')]:qg.add((Z[subj],RDF.type,Z[cls]))
qg.add((Z.qResult,Z.amountDue,Literal('25.00',datatype=XSD.decimal)))
qg.add((Z.qParameter,Z.parameterVersion,Literal('SYNTHETIC-ONLY')))
qg.add((Z.demoStep,Z.stepKind,Literal('OWL_ENTAILMENT')))
qg.add((Z.qMissingRule,Z.ruleEnabled,Literal(True)))
expected_counts=[1,1,2,2,1,1] # Q03 includes obligation row with no result; distinguishes unknown from0.
for i,(name,text) in enumerate(queries.items()):
 rows=list(qg.query(text,initBindings={'requestedContext':Z.demoContext}))
 check('QR'+str(i+1).zfill(2),name+' synthetic row count',len(rows),expected_counts[i],'SPARQL_SYNTHETIC_FIXTURE')
 check('QB'+str(i+1).zfill(2),name+' unbound context returns no rows',len(list(qg.query(text))),0,'SPARQL_CONTEXT_GUARD')

jar=pathlib.Path(os.environ.get('ZAKAT_HERMIT_JAR',str(pathlib.Path(owlready2.__file__).resolve().parent/'hermit'/'HermiT.jar')))
jpype.startJVM('-Xmx1g',classpath=[str(jar)],convertStrings=True)
J=jpype.JClass;OWLManager=J('org.semanticweb.owlapi.apibinding.OWLManager');IRI=J('org.semanticweb.owlapi.model.IRI');File=J('java.io.File')
manager=OWLManager.createOWLOntologyManager();ont=manager.loadOntologyFromOntologyDocument(File(str(P/'axiom_smoke_combined.owl')))
D=manager.getOWLDataFactory();factory=J('org.semanticweb.HermiT.Reasoner$ReasonerFactory')();profile=J('org.semanticweb.owlapi.profiles.OWL2DLProfile')
I=lambda n:D.getOWLNamedIndividual(IRI.create(str(Z[n])))
C=lambda n:D.getOWLClass(IRI.create(str(Z[n])))
O=lambda n:D.getOWLObjectProperty(IRI.create(str(Z[n])))
rep=profile().checkOntology(ont);check('DL01','OWLAPI OWL2DLProfile on schema+fixture',bool(rep.isInProfile()),True,'OWL2DL_PROFILE_ACTUAL')
reasoner=factory.createReasoner(ont)
check('DL02','HermiT consistency',bool(reasoner.isConsistent()),True,'HERMIT_ACTUAL')
check('DL03','No unsatisfiable named classes',int(reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().size()),0,'HERMIT_ACTUAL')
entailments=[
 ('DL04','GoldAsset entails MetalAsset',D.getOWLClassAssertionAxiom(C('MetalAsset'),I('demoAsset')),True),
 ('DL05','met entails AcceptableCriterionEvaluation',D.getOWLClassAssertionAxiom(C('AcceptableCriterionEvaluation'),I('demoEvaluation')),True),
 ('DL06','met does not entail FailedCriterionEvaluation',D.getOWLClassAssertionAxiom(C('FailedCriterionEvaluation'),I('demoEvaluation')),False),
 ('DL07','CalculationPermitted defined-class inference',D.getOWLClassAssertionAxiom(C('CalculationPermittedAssessment'),I('demoCalculation')),True),
 ('DL08','Inverse snapshot property',D.getOWLObjectPropertyAssertionAxiom(O('hasSnapshot'),I('demoAsset'),I('demoSnapshot')),True),
 ('DL09','Provenance property chain',D.getOWLObjectPropertyAssertionAxiom(O('hasEvidenceSource'),I('demoStep'),I('demoSource')),True),
 ('DL10','Transitive category relation',D.getOWLObjectPropertyAssertionAxiom(O('broaderCategory'),I('gold'),I('maal')),True),
 ('DL11','No opposite obligation decision entailed',D.getOWLObjectPropertyAssertionAxiom(O('decisionStatus'),I('demoObligation'),I('decisionNotEstablished')),False),
]
for ident,name,ax,expected in entailments:check(ident,name,bool(reasoner.isEntailed(ax)),expected,'HERMIT_ACTUAL')
reasoner.dispose()
bad=D.getOWLObjectPropertyAssertionAxiom(O('criterionStatus'),I('demoEvaluation'),I('notMet'));manager.addAxiom(ont,bad);r=factory.createReasoner(ont)
check('DL12','Contradictory functional status rejected',bool(r.isConsistent()),False,'HERMIT_NEGATIVE_FIXTURE');r.dispose();manager.removeAxiom(ont,bad)
profile_bad=D.getOWLFunctionalObjectPropertyAxiom(O('hasEvidenceSource'));manager.addAxiom(ont,profile_bad)
check('DL13','Non-simple functional role rejected by profile checker',bool(profile().checkOntology(ont).isInProfile()),False,'OWL2DL_NEGATIVE_FIXTURE');manager.removeAxiom(ont,profile_bad)
missing=D.getOWLObjectPropertyAssertionAxiom(O('contextStandard'),I('demoContext'),I('demoProfile'));manager.removeAxiom(ont,missing);r=factory.createReasoner(ont)
check('DL14','Missing named profile remains OWL consistent (OWA)',bool(r.isConsistent()),True,'HERMIT_OPEN_WORLD_FIXTURE');r.dispose();manager.addAxiom(ont,missing)
equivs=list(ont.getEquivalentClassesAxioms(C('AcceptableCriterionEvaluation')))
for ax in equivs:manager.removeAxiom(ont,ax)
r=factory.createReasoner(ont)
check('DL15','Removing acceptable axiom removes entailment',bool(r.isEntailed(D.getOWLClassAssertionAxiom(C('AcceptableCriterionEvaluation'),I('demoEvaluation')))),False,'HERMIT_AXIOM_ABLATION');r.dispose()
for ax in equivs:manager.addAxiom(ont,ax)
manifest={'python':platform.python_version(),'rdflib':rdflib.__version__,'owlready2':getattr(owlready2,'VERSION','unknown'),'jpype':jpype.__version__,'java':str(J('java.lang.System').getProperty('java.version')),'hermit_jar_sha256':hashlib.sha256(jar.read_bytes()).hexdigest(),'hermit_cli_version':'1.3.8.1099 (separately observed before harness)','embedded_owlapi_package_manifest_label':str(J('org.semanticweb.owlapi.apibinding.OWLManager').class_.getPackage().getImplementationVersion()),'embedded_owlapi_version_note':'Manifest label belongs to bundled JAR and must not be interpreted as standalone OWLAPI version.'}
jpype.shutdownJVM()
report={'report_date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'FAIL','artifact_scope':'Reference schema with selected structural axioms plus synthetic technical ABox; NOT all zakat rules or a deployed application.','checks':checks,'counts':{'pass':sum(x['status']=='PASS' for x in checks),'fail':sum(x['status']=='FAIL' for x in checks)},'manifest':manifest,'schema_counts':c['counts'],'concrete_swrl_count':s['counts']['total_concrete_rules'],'source_hashes':{x:hashlib.sha256((P/x).read_bytes()).hexdigest() for x in ['schema_catalog.json','ontology_schema_reference.owl','axiom_smoke_combined.owl','swrl_rule_spec.json','rule_layer_map.json']},'not_run':['SWRLAPI/Drools parse and execution of33rules','Production worker bridge parity','SWRL rule ablation','Full domain acceptance suite','Protégé GUI open/classify parity','Independent expert/fiqh verification','SHACL semantic execution (shapes parsed only)']}
(P/'ontology_validation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps({'status':report['status'],'counts':report['counts'],'manifest':manifest,'failed':[x for x in checks if x['status']=='FAIL']},ensure_ascii=False,indent=2))
sys.exit(0 if report['status']=='PASS' else 1)
