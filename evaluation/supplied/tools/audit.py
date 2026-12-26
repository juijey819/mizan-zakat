from rdflib import Graph,Namespace,URIRef,Literal,OWL,RDF,RDFS,XSD
from collections import Counter
from pathlib import Path
import json, re, sys, hashlib
from decimal import Decimal
from xml.etree import ElementTree as ET
Z=Namespace('https://example.org/ahaf/zakat#')
S=Namespace('http://www.w3.org/2003/11/swrl#')
K=Namespace('https://example.org/ahaf/zakat/metadata#')
B=Namespace('http://www.w3.org/2003/11/swrlb#')
def n(x):return str(x).split('#')[-1].split('/')[-1]
def one(it):a,=it;return a
def compatible(x,r):
 return isinstance(x,Literal) and not x.ill_typed and (not r or (x.datatype or (RDF.langString if x.language else XSD.string))==r)
def audit(path,expected):
 ET.parse(path)
 g=Graph().parse(path,format='xml')
 def typed(t):return set(g.subjects(RDF.type,t))
 individuals=typed(OWL.NamedIndividual)
 assert not list(g.objects(None,OWL.imports))
 assert all(not x.ill_typed for x in g.objects() if isinstance(x,Literal))
 assert not list(g.subject_objects(Z.applicableRate))
 assert len([i for i in individuals if n(i).startswith('CASE_AGR_')])==expected
 assert len(individuals)==1318+expected
 summary=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),triples=len(g),individuals=len(individuals),classes=sum(isinstance(x,URIRef) for x in typed(OWL.Class)),imports=0,assertedRates=0,logicalRules=len(typed(Z.LogicalKnowledgeRule)),sources=len(typed(Z.KnowledgeSource)),passages=len(typed(Z.SourcePassage)),tasks=sorted(map(n,typed(Z.AssessmentTask))),parameters=sorted(n(i) for i in individuals if re.fullmatch(r'P\d\d',n(i))),onlyNamed=sorted(n(x) for x in individuals if set(g.objects(x,RDF.type))=={OWL.NamedIndividual}))
 assert len(set(g.objects(None,Z.logicalRuleID)))==summary['logicalRules']==141 and len(summary['tasks'])==4 and len(summary['parameters'])==43
 for kind in [OWL.ObjectProperty,OWL.DatatypeProperty]:
  stats={}
  for p in sorted(typed(kind)):
   ds=set(g.objects(p,RDFS.domain));rs=set(g.objects(p,RDFS.range))
   assert all(d in typed(OWL.Class) for d in ds)
   assert all((r in typed(OWL.Class) if kind==OWL.ObjectProperty else str(r).startswith(str(XSD))) for r in rs)
   pairs=list(g.subject_objects(p))
   for s,o in pairs:
    assert s in individuals,(s,p)
    if kind==OWL.ObjectProperty:assert o in individuals,(s,p,o)
    else:assert isinstance(o,Literal) and all(compatible(o,r) for r in rs),(p,o,rs)
   stats[n(p)]={'domain':sorted(map(n,ds)),'range':sorted(map(n,rs)),'assertions':len(pairs)}
  summary[n(kind)]=stats
 return summary,g
main,g=audit(Path('ontology/zakat-integrated.owl'),0)
test,_=audit(Path('ontology/zakat-integrated-test.owl'),15)
variables=set(g.subjects(RDF.type,S.Variable))
def atom(a):
 t=one(g.objects(a,RDF.type))
 if t==S.BuiltinAtom:
  p=one(g.objects(a,S.builtin))
  assert p in (B.greaterThan,B.lessThan,B.greaterThanOrEqual)
  args=list(g.items(one(g.objects(a,S.arguments))))
  assert len(args)==2
  return p,args
 cl=t==S.ClassAtom
 p=one(g.objects(a,S.classPredicate if cl else S.propertyPredicate))
 assert (p,RDF.type,{S.ClassAtom:OWL.Class,S.IndividualPropertyAtom:OWL.ObjectProperty,S.DatavaluedPropertyAtom:OWL.DatatypeProperty}[t]) in g
 args=[one(g.objects(a,S.argument1))]
 if not cl:args.append(one(g.objects(a,S.argument2)))
 for k,x in enumerate(args):
  if x in variables:continue
  if k==1 and t==S.DatavaluedPropertyAtom:
   assert compatible(x,g.value(p,RDFS.range)),(p,x,x.datatype)
  else:assert (x,RDF.type,OWL.NamedIndividual) in g,(p,x)
 return p,args
fixtures=Graph()
queries=[]
rules={}
def fmt(a):
 p,args=a
 return n(p)+'('+', '.join(('?'+n(x)) if x in variables else (x.n3() if isinstance(x,Literal) else n(x)) for x in args)+')'
for rule in sorted(g.subjects(RDF.type,S.Imp),key=lambda r:str(g.value(r,RDFS.label))):
 label=str(one(g.objects(rule,RDFS.label)))
 assert label not in rules and one(g.objects(rule,K.knowledgeRuleReference))==Z[label]
 body,head=[[atom(a) for a in g.items(one(g.objects(rule,key)))] for key in [S.body,S.head]]
 bound=set();dv=set();iv=set();needed=set()
 for p,args in body:
  if str(p).startswith(str(B)):
   needed.update(set(args)&variables);continue
  for pos,x in enumerate(args):
   if x in variables:
    bound.add(x)
    (dv if pos==1 and (p,RDF.type,OWL.DatatypeProperty) in g else iv).add(x)
 assert not dv&iv and needed<=dv and (set(head[0][1])&variables)<=iv and len(head)==1
 assert len(set(map(n,bound)))==len(bound)
 rules[label]=dict(body=list(map(fmt,body)),head=fmt(head[0]),bound=sorted(map(n,bound)),builtins=sorted(n(p) for p,_ in body if str(p).startswith(str(B))),passages=sorted(n(v) for v in g.objects(Z[label],Z.citesPassage)))
 # Select existing policy by matching the actual body. Never assert new policy or parameter facts.
 values={'var_n':Literal(1),'var_limit':Literal(Decimal('10.0')),'var_basis':Literal(Decimal('9.0' if label=='SW_R005' else '10.0')),'var_unit':Z.kg,'var_rate':Z.P10 if label=='SW_R035' else Z.P11,'var_criterion':Z.ownershipCriterion}
 def bind(x):
  if x not in variables:return x
  return values.get(n(x),Z['PROBE_'+label+'_'+n(x)])
 def facts():
  for p,args in body:
   if str(p).startswith(str(B)):continue
   if len(args)==1:yield bind(args[0]),RDF.type,p
   else:yield bind(args[0]),p,bind(args[1])
 for cp in sorted(g.subjects(RDF.type,Z.CategoryPolicy)):
  values.update(var_cp=cp,var_p=one(g.objects(cp,Z.policyOfProfile)))
  if all(n(t[0]).startswith('PROBE_') or t in g for t in facts()):break
 else:raise AssertionError(label)
 for t in facts():
  if t not in g:
   for v in [t[0],t[2]]:
    if n(v).startswith('PROBE_'):fixtures.add((v,RDF.type,OWL.NamedIndividual))
   fixtures.add(t)
 p,args=head[0];s,o=map(bind,args)
 assert (s,p,o) not in fixtures and (s,p,o) not in g
 queries.append(' '.join([label,n(s),n(p),n(o)]))
assert len(rules)==45
assert {k for k,v in rules.items() if v['head'].startswith('applicableRate(')}=={'SW_R035','SW_R036'}
assert all(v['passages'] for v in rules.values())
assert len(list(g.subject_objects(K.knowledgeRuleReference)))==45
assert not any(x.toPython() is False for x in g.objects(None,URIRef("http://swrl.stanford.edu/ontologies/3.3/swrla.owl#isRuleEnabled")))
# Controls on transient ABox only, no rule or KB change.
agri=one(g.subjects(Z.policyCategory,Z.agriculture))
other=one(g.subjects(Z.policyCategory,Z.money))
for key,cp,method,valid in [('INVALID_RAIN',agri,Z.rainFed,False),('INVALID_COST',agri,Z.costIrrigation,False),('OTHER_POLICY',other,Z.rainFed,True),('MIXED',agri,Z.mixedIrrigation,True)]:
 s=Z['CONTROL_'+key]
 h=Z['HARVEST_'+key]
 for pair in [(s,Z.ZakatAssessment),(h,Z.HarvestEvent)]:
  fixtures.add((pair[0],RDF.type,OWL.NamedIndividual))
  fixtures.add((pair[0],RDF.type,pair[1]))
 for t in [(s,Z.selectedCategoryPolicy,cp),(s,Z.assessmentHarvest,h),(s,Z.allDataValid,Literal(valid)),(h,Z.hasIrrigationMethod,method)]:fixtures.add(t)
 queries.append('CONTROL_'+key+' '+n(s)+' applicableRate -')
folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True)
# OWLAPI parses external RDF without access to the main signature. Declare every predicate in the temporary probe input.
for s,p,o in list(fixtures):
 if p==RDF.type:
  if o!=OWL.NamedIndividual: fixtures.add((o,RDF.type,OWL.Class))
 else: fixtures.add((p,RDF.type,OWL.DatatypeProperty if isinstance(o,Literal) else OWL.ObjectProperty))
fixtures.serialize(folder/'probes.owl',format='xml')
(folder/'queries.txt').write_text('\n'.join(queries)+'\n')
Path('evaluation/audit.json').write_text(json.dumps(dict(main=main,test=test,rules=rules),indent=2,ensure_ascii=False)+'\n')
print('PASS',len(rules),'rules',len(fixtures),'fixture triples')
