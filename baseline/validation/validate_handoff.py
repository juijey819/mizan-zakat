"""Cross-artifact checks for the supplied design. No app or SWRL execution claim.
Run from any directory: python validation/validate_handoff.py
"""
from pathlib import Path
import json, re, hashlib, sys, os
from collections import Counter
from decimal import Decimal
from datetime import datetime, timezone

P=Path(__file__).resolve().parents[1]
if os.environ.get('ZAKAT_TEST_DEPS'):sys.path.insert(0,os.environ['ZAKAT_TEST_DEPS'])
def read(rel):return json.loads((P/rel).read_text())
checks=[]
def check(name,ok,details=None):checks.append({'name':name,'status':'PASS' if ok else 'FAIL','details':details})
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
catalog=read('ontology/schema_catalog.json')
counts=read('validation/artifact_counts.json')
legacy=read('reference/inventory_v0.2_normalized.json')['sheets']
sources=read('knowledge/source_registry.json')['items']
source_ids={x['source_id'] for x in sources}
check('source IDs unique',len(source_ids)==len(sources))
check('original workbook preserved',digest(P/'reference/Zakat_Master_Knowledge_Inventory_v0.2.xlsx')=='5582668bb363d537dcbfbe2a8d564dd603a2bd588dd934a1eef942fb0cd2641b')
rulemap=read('ontology/rule_layer_map.json')['rules'];readiness=read('knowledge/rule_readiness.json')
expected_rules={f'R{x:03d}' for x in range(1,142)}
check('all 141 rule IDs map to a layer once',len(rulemap)==141 and {x['rule_id'] for x in rulemap}==expected_rules)
check('all 141 rule IDs have a knowledge contract once',len(readiness)==141 and {x['rule_id'] for x in readiness}==expected_rules)
trace=read('knowledge/rule_traceability_matrix.json')['rules']
check('traceability covers same 141 IDs',len(trace)==141 and {x['rule_id'] for x in trace}==expected_rules)
old_sets={'class':{r['Class'] for r in legacy['03_Concepts']},'object_property':{r['Object property'] for r in legacy['04_Relations']},'data_property':{r['Data property'] for r in legacy['05_Attributes']},'individual':{r['Individual'] for r in legacy['06_Individuals']}}
migrations=read('ontology/migration_map.json')['items']
for kind,ids in old_sets.items():
    subset=[x for x in migrations if x['kind']==kind]
    check('migration coverage '+kind,len(subset)==len(ids) and {x['old'] for x in subset}==ids,{'expected':len(ids),'mapped':len(subset)})
all_symbols=set()
for kind in ['classes','object_properties','data_properties','individuals']:
    ids={x['id'] for x in catalog[kind]}
    check('catalog uniqueness/count '+kind,len(ids)==len(catalog[kind])==counts[kind] and not(ids&all_symbols))
    all_symbols.update(ids)
unknown_migration=[(x['old'],v) for x in migrations for v in x.get('new',[]) if v not in all_symbols]
check('migration targets resolve',not unknown_migration,unknown_migration)
missing_sources=[]
def walk(value,path):
    if isinstance(value,dict):
        for key,v in value.items():
            if key in {'source_ids','source_id','source_refs','referenced_source_ids'}:
                vals=v if isinstance(v,list) else [v]
                for ident in vals:
                    if isinstance(ident,str) and re.fullmatch(r'(?:S\d+|T\d+|KA_[A-Z0-9_]+|TECH-[A-Z0-9_-]+|ROOT_[A-Z0-9_]+)',ident) and ident not in source_ids:missing_sources.append((str(path),ident))
            walk(v,path)
    elif isinstance(value,list):
        for v in value:walk(v,path)
for sub in ['knowledge','ontology']:
    for path in (P/sub).glob('*.json'):walk(json.loads(path.read_text()),path.relative_to(P))
check('normative and technical source ID links resolve',not missing_sources,missing_sources)
kb_ids={x['Knowledge ID'] for x in legacy['02_Knowledge']}
unknown_k=[(x['rule_id'],k) for x in readiness for k in x['knowledge_ids'] if k not in kb_ids]
check('rule to legacy proposition links resolve',not unknown_k,unknown_k)
swrl=read('ontology/swrl_rule_spec.json');concrete=swrl['rules']+swrl['compiled_policy_rules'];swrlids={x['id'] for x in concrete}
check('33 concrete SWRL specifications unique',len(concrete)==len(swrlids)==33)
unknown_swrl=[(r['rule_id'],v) for r in rulemap for v in r.get('formal_rule_ids',[]) if v not in swrlids and v not in {f['family_id'] for f in swrl.get('families',[])}]
check('rule to concrete SWRL or family links resolve',not unknown_swrl,unknown_swrl)
mapping=read('product/transport_mapping.json');vocab={x['id'] for x in catalog['individuals']}
check('eleven domain category mappings present',set(mapping['category_ids'])=={'FIT','MET','MON','TRD','AGR','LIV','FSH','MIN','IND','INC','RIK'})
refs=[v for vals in mapping['category_ids'].values() for v in vals]
for key in ['input_status','readiness','decision_status','execution_status','completeness','coverage_status','classification_status','criterion_status']:refs.extend(mapping[key].values())
check('all bridge category/status individuals declared',set(refs)<=vocab,sorted(set(refs)-vocab))
pm=read('knowledge/profile_manifest.json');bindings=read('ontology/policy_rule_bindings.json')
check('main profile identity is identical across bridge and policy configuration',mapping['main_profile_id']==pm['profile_id']==bindings['profile_individual']=='profile_ID_MAIN_v1' and mapping['main_profile_iri']==pm['profile_iri'] and mapping['namespace']==catalog['namespace'])
pars=read('knowledge/parameter_registry.json')['items'];pb={x['parameter_id']:x for x in pars}
check('41 parameter IDs complete',set(pb)=={f'P{x:02d}' for x in range(1,42)} and len(pars)==41)
check('income 2026 monthly and annual amounts agree',Decimal(pb['P25']['value_decimal'])==12*Decimal(pb['P26']['value_decimal']))
check('income 2026 effective scope preserved',all(pb[k]['valid_from_inclusive']=='2026-02-21' and pb[k]['allowed_domains']==['INC'] for k in ['P25','P26']))
check('unverified cash fitrah remains review-only',pb['P30']['activation_state']=='CONDITIONAL_REVIEW')
checks_knowledge=read('knowledge/knowledge_self_evaluation.json')
check('expert validation not claimed',checks_knowledge['public_release']=='NOT_APPROVED' and all(not s.get('expert_reviewed',False) for s in sources))
ats=read('product/acceptance_tests.json')['tests'];oldtests=read('product/legacy_test_migration.json')['cases']
check('business acceptance tests retain NOT_RUN',len(ats)==counts['acceptance_test_specifications'] and all(t['execution_status']=='NOT_RUN' for t in ats))
check('114 legacy cases retain engine NOT_RUN',len(oldtests)==114 and all(t['execution_status']=='NOT_RUN' for t in oldtests))
for doc in read('evidence/primary_document_manifest.json'):
    path=P/'evidence'/doc['local_file']
    check('primary document hash '+doc['id'],path.exists() and digest(path)==doc['sha256'] and path.stat().st_size==doc['bytes'])
report=read('ontology/ontology_validation_report.json')
check('ontology report is PASS within stated scope',report['status']=='PASS' and report['counts']['fail']==0 and len(report['not_run'])>0)
for name,h in report['source_hashes'].items():check('ontology tested artifact unchanged '+name,digest(P/'ontology'/name)==h)
cr=read('product/contract_validation_report.json')
check('contract report has no failure',cr['summary']['failed']==0 and cr['summary']['engine_acceptance_cases_run']==0)
try:
    from rdflib import Graph, RDF, OWL, Literal, XSD
    from rdflib.compare import isomorphic
except ImportError:
    checks.append({'name':'RDF/XML/Turtle catalog parity','status':'NOT_RUN','details':'Install ontology/requirements-validation.txt or provide ZAKAT_TEST_DEPS to run this part.'})
else:
    ttl=Graph().parse(P/'ontology/ontology_schema_reference.ttl',format='turtle')
    xml=Graph().parse(P/'ontology/ontology_schema_reference.owl',format='xml')
    for kind,typ in [('classes',OWL.Class),('object_properties',OWL.ObjectProperty),('data_properties',OWL.DatatypeProperty),('individuals',OWL.NamedIndividual)]:
        expected={catalog['namespace']+x['id'] for x in catalog[kind]}
        actual={str(n) for n in ttl.subjects(RDF.type,typ) if str(n).startswith(catalog['namespace'])}
        check('RDF declarations match catalog '+kind,actual==expected,{'expected':len(expected),'actual':len(actual)})
    def normalize_decimal_lexical(graph):
        normalized=Graph()
        for s,p,o in graph:
            if isinstance(o,Literal) and o.datatype==XSD.decimal:
                value=format(Decimal(str(o)).normalize(),'f')
                o=Literal(value,datatype=XSD.decimal,normalize=False)
            normalized.add((s,p,o))
        return normalized
    check('Turtle and RDF/XML reference graphs agree after decimal lexical normalization',isomorphic(normalize_decimal_lexical(ttl),normalize_decimal_lexical(xml)),{'raw_rdf_isomorphic':isomorphic(ttl,xml),'normalization':'Only xsd:decimal lexical equivalents, e.g.0 versus0.0; no node/type/property differences are ignored.'})
summary={'scope':'Cross-artifact static integrity only; semantic proof remains in separate ontology report. No SWRLAPI, public app, or expert execution claim.','checked_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,'counts':{'passed':sum(x['status']=='PASS' for x in checks),'failed':sum(x['status']=='FAIL' for x in checks)}}
(P/'validation/handoff_validation_report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'counts':summary['counts'],'failures':[x for x in checks if x['status']=='FAIL']},ensure_ascii=False,indent=2))
sys.exit(1 if summary['counts']['failed'] else 0)
