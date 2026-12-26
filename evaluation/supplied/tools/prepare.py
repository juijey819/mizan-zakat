"""Run from the release root with python tools/prepare.py input.owl"""
from pathlib import Path
import re, sys, hashlib
from rdflib import Graph,BNode,Namespace,Literal, RDF, OWL, RDFS,XSD,URIRef
def same_named_and_size(a,b):
 def h(graph):
  return {(s,p,o) for s,p,o in graph if not any(isinstance(x,BNode) for x in (s,o))}
 return len(a)==len(b) and h(a)==h(b)
out=Path('ontology')
out.mkdir(exist_ok=True)
src=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(src).hexdigest()=='cc293abafb4e0bd12d4ab59d84d1fceda55e4a35363c50eed63a1bdebc87e5e1'
g=Graph().parse(data=src,format='xml')
Z=Namespace('https://example.org/ahaf/zakat#')
S=Namespace('http://www.w3.org/2003/11/swrl#')
def name(x):return str(x).split('#')[-1]
def require(s,p,o): assert (s,p,o) in g,(s,p,o)
policy,=g.subjects(Z.policyCategory,Z.agriculture)
profile,=g.objects(policy,Z.policyOfProfile)
require(policy,RDF.type,Z.CategoryPolicy)
require(profile,RDF.type,Z.StandardProfile)
for r,m,p in [(Z.R035_v1,Z.rainFed,Z.P10),(Z.R036_v1,Z.costIrrigation,Z.P11)]:
 require(policy,Z.policyAllowsRule,r)
 require(r,Z.ruleEnabled,Literal(True))
 require(policy,Z.policyUsesParameter,p)
 require(p,RDF.type,Z.RateParameter)
 require(m,RDF.type,Z.IrrigationMethod)
 role,=g.objects(p,Z.parameterRole)
 assert str(role)=='rate_'+name(m) and role.datatype in (None,XSD.string)
require(Z.assessmentHarvest,RDFS.range,Z.HarvestEvent)
require(Z.ruleEnabled,RDFS.domain,Z.KnowledgeRule)
def append(data,extra):
 assert data.count('</rdf:RDF>')==1
 return data.replace('</rdf:RDF>',extra+'</rdf:RDF>')
text=src.decode()
for var in ('var_a','var_cp','var_rate','var_harvest'):
 iri=URIRef('https://example.org/ahaf/zakat/'+var)
 require(iri,RDF.type,S.Variable)
 for attr in ['about','resource']:
  text=text.replace(f'rdf:{attr}="{var}"',f'rdf:{attr}="{iri}"')
assert same_named_and_size(g,Graph().parse(data=text,format='xml'))
# Materialize the domain already entailed by ruleEnabled. Keep all IDs.
explicit=sorted(x for x in g.subjects(Z.ruleEnabled,None) if (x,RDF.type,Z.KnowledgeRule) not in g)
for x in explicit:
 require(x,RDF.type,OWL.NamedIndividual)
 g.add((x,RDF.type,Z.KnowledgeRule))
text=append(text,''.join(f'    <z:KnowledgeRule rdf:about="{x}"/>\n' for x in explicit))
# Repair each disconnected KB annotation by its unique rule label.
K=Namespace("https://example.org/ahaf/zakat/metadata#")
rules=list(g.subjects(RDF.type,S.Imp))
assert len(set(g.value(r,RDFS.label) for r in rules))==len(rules)==40
for rule in rules:
 label=str(g.value(rule,RDFS.label))
 rec=Z[label]
 require(rec,RDF.type,Z.KnowledgeRule)
 require(rec,RDFS.label,Literal(label))
 orphan,=g.subjects(K.knowledgeRuleReference,rec)
 assert isinstance(orphan,BNode) and len(list(g.predicate_objects(orphan)))==1 and not list(g.subject_predicates(orphan))
 ref=f'<kb:knowledgeRuleReference rdf:resource="{rec}"/>'
 old='    <rdf:Description>\n        '+ref+'\n    </rdf:Description>\n'
 marker=f'>{label}</rdfs:label>\n        <rdf:type rdf:resource="{S.Imp}"/>'
 assert text.count(old)==text.count(marker)==1,label
 text=text.replace(old,'').replace(marker,marker+'\n        '+ref)
 g.remove((orphan,K.knowledgeRuleReference,rec))
 g.add((rule,K.knowledgeRuleReference,rec))
main=out/'zakat-integrated.owl'
main.write_bytes(text.encode())
assert same_named_and_size(g,Graph().parse(main,format="xml"))
print('explicit KnowledgeRule',len(explicit))
cases=[('CASE_AGR_RAINFED_001',Z.rainFed),('CASE_AGR_COSTIRRIGATION_001',Z.costIrrigation),('CASE_AGR_UNKNOWN_001',None)]
add=Graph()
def individual(key,cls,**links):
 s=Z[key]
 assert not list(g.triples((s,None,None)))
 require(Z[cls],RDF.type,OWL.Class)
 add.add((s,RDF.type,OWL.NamedIndividual))
 add.add((s,RDF.type,Z[cls]))
 for p,v in links.items():
  require(Z[p],RDF.type,OWL.DatatypeProperty if isinstance(v,Literal) else OWL.ObjectProperty)
  add.add((s,Z[p],v))
 return s
for key,method in cases:
 context=individual(key+'_CTX','AssessmentContext',contextStandard=profile,contextSubject=individual(key+'_SUBJECT','Subject'),contextPeriod=individual(key+'_PERIOD','AssessmentPeriod'))
 harvest=individual(key+'_HARVEST','HarvestEvent',**({'hasIrrigationMethod':method} if method else {}))
 individual(key,'ZakatAssessment',assessmentContext=context,assessmentHarvest=harvest,selectedCategoryPolicy=policy,allDataValid=Literal(True))
for suffix in ('','_CTX','_SUBJECT','_PERIOD','_HARVEST'):
 for i,(x,_) in enumerate(cases):
  for y,_ in cases[i+1:]:
   add.add((Z[x+suffix],OWL.differentFrom,Z[y+suffix]))
assert not list(add.triples((None,Z.applicableRate,None)))
extra='    <!-- Synthetic Pellet tests. No rate asserted. -->\n'
for s in sorted(set(add.subjects())):
 extra+=f'    <rdf:Description rdf:about="{s}">\n'
 for p,o in sorted(add.predicate_objects(s)):
  tag='rdf:type' if p==RDF.type else 'owl:differentFrom' if p==OWL.differentFrom else 'z:'+name(p)
  extra+=f'        <{tag} rdf:resource="{o}"/>\n' if isinstance(o,URIRef) else f'        <{tag} rdf:datatype="{o.datatype}">{o}</{tag}>\n'
 extra+='    </rdf:Description>\n'
test=out/'zakat-integrated-test.owl'
test.write_bytes(append(text,extra).encode())
assert same_named_and_size(g+add,Graph().parse(test,format='xml'))
print('Test assertions',len(add))
