import json,pathlib,copy,hashlib,traceback,re
from datetime import datetime, timezone
from jsonschema import Draft202012Validator, FormatChecker
P=pathlib.Path(__file__).parent
load=lambda n:json.loads((P/n).read_text())
checks=[]
def record(id,kind,ok,detail): checks.append({'check_id':id,'kind':kind,'status':'PASS' if ok else 'FAIL','detail':detail})
checker=FormatChecker()
@checker.checks('date-time', raises=(ValueError,TypeError))
def strict_datetime(value):
 if not isinstance(value,str):return True
 if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})',value):return False
 parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
 return parsed.utcoffset() is not None
def val(schema,obj): return list(Draft202012Validator(schema,format_checker=checker).iter_errors(obj))
schemas={n:load(n) for n in ['input_schema.json','output_schema.json','scenario_schema.json']}
for i,(n,s) in enumerate(schemas.items()):
 try: Draft202012Validator.check_schema(s);record(f'META{i+1}','SCHEMA_META_VALIDATION',True,n)
 except Exception as e:record(f'META{i+1}','SCHEMA_META_VALIDATION',False,str(e))
samples={'sample_case.json':'input_schema.json','sample_alternative_case.json':'input_schema.json','sample_result.json':'output_schema.json','sample_alternative_result.json':'output_schema.json','sample_scenario.json':'scenario_schema.json'}
for i,(n,s) in enumerate(samples.items()):
 errors=val(schemas[s],load(n));record(f'SAMPLE{i+1}','SAMPLE_STRUCTURE',not errors,n+(' OK' if not errors else ': '+';'.join(e.message for e in errors)))
case=load('sample_case.json');out=load('sample_result.json')
# Mutation tests are structural checks only; they do not implement zakat reasoning.
mutations=[]
def mutate(name,path,value,expected_valid=False):
 o=copy.deepcopy(case);q=o
 for p in path[:-1]:q=q[p]
 q[path[-1]]=value
 mutations.append((name,o,expected_valid))
mutate('negative_quantity',['harvests',0,'quantity','value'],'-1')
mutate('float_quantity',['harvests',0,'quantity','value'],653.1)
mutate('thousands_separator',['harvests',0,'quantity','value'],'1,000')
mutate('scientific_notation',['harvests',0,'quantity','value'],'6.53e2')
mutate('NaN',['harvests',0,'quantity','value'],'NaN')
mutate('unknown_numeric',['harvests',0,'quantity','value'],None,True)
mutate('explicit_zero',['harvests',0,'quantity','value'],'0',True)
mutate('unknown_truth',['subjects',0,'muslim_status'],'UNKNOWN',True)
mutate('native_boolean_not_enum',['subjects',0,'muslim_status'],True)
mutate('unknown_enum',['subjects',0,'muslim_status'],'MAYBE')
mutate('derived_obligation_injected',['obligation'],'Wajib')
mutate('derived_haul_injected',['harvests',0,'haulSatisfied'],True)
mutate('unregistered_quantity_unit',['harvests',0,'quantity','unit'],'DOLLAR')
mutate('date_without_offset',['context','assessment_at'],'2026-01-01T12:00:00')
mutate('invalid_date',['context','assessment_at'],'2026-02-30T12:00:00+07:00')
mutate('negative_revision',['case_revision'],-1)
mutate('WITA_supported',['context','timezone'],'Asia/Makassar',True)
mutate('unexpected_timezone',['context','timezone'],'Europe/London')
mutate('NONE_costs_with_items',['harvests',0,'costs'],{'declaration':'NONE','items':[{'cost_id':'cost1','description':'x','amount':{'value':'1','currency':'IDR'},'incurred_at':None,'included_in_reported_value':'FALSE','evidence_ids':[]}]})
for i,(name,inst,expected) in enumerate(mutations):
 errors=val(schemas['input_schema.json'],inst);actual=not errors;record(f'MUT{i+1}','SCHEMA_MUTATION',actual==expected,{'name':name,'expected_schema_valid':expected,'actual_schema_valid':actual,'first_error':errors[0].message if errors else None})
# Multiple financial statement modes are explicitly rejected even before semantic checks.
base_stmt={'statement_id':'st1','subject_id':'subject-demo','at':'2026-01-01T00:00:00+07:00','mode':'TOTAL','current_asset_total':{'value':'10','currency':'IDR'},'components':[{'component_id':'comp1','asset_id':None,'kind':'CASH','amount':{'value':'10','currency':'IDR'},'valuation_at':'2026-01-01T00:00:00+07:00','collectability':'NOT_APPLICABLE'}],'current_liabilities':{'declaration':'NONE','items':[]},'net_profit_before_tax':None,'net_profit_definition':None,'history':{'start':None,'end':None,'granularity':'UNKNOWN','coverage_declared':'UNKNOWN','observations':[],'ownership_events':[],'evidence_ids':[]},'evidence_ids':[]}
o=copy.deepcopy(case);o['statements']=[base_stmt];record('MODE1','SCHEMA_MUTATION',bool(val(schemas['input_schema.json'],o)),'TOTAL plus nonempty components rejected')
o=copy.deepcopy(out);o['execution_status']='SUCCESS';o['generated_at']='2026-12-13T12:00:00+07:00';record('FIXTURE1','SCHEMA_MUTATION',bool(val(schemas['output_schema.json'],o)),'EXPECTED_OUTPUT_FIXTURE cannot claim SUCCESS')
o=copy.deepcopy(out);o['assessments'][0]['calculations'][0]['basis']['value']='-10000000';record('SIGNED1','SCHEMA_MUTATION',not val(schemas['output_schema.json'],o),'Negative derived net basis structurally representable; decision semantic validation separate')
o=copy.deepcopy(out);o['assessments'][0]['calculations'][0]['raw_result']['value']='-1';record('SIGNED2','SCHEMA_MUTATION',bool(val(schemas['output_schema.json'],o)),'Negative amount due rejected')
o=copy.deepcopy(out);o['reasoning_steps'][1]['kind']='SWRL_SUPPORT_WITNESS';o['reasoning_steps'][1]['execution_state']='EXECUTED';record('TRACE1','SCHEMA_MUTATION',bool(val(schemas['output_schema.json'],o)),'Executed support witness cannot omit witness payload')
o=copy.deepcopy(out);o['reasoning_steps'][1]['kind']='RULE_FIRING';o['reasoning_steps'][1]['execution_state']='EXECUTED';record('TRACE2','SCHEMA_MUTATION',bool(val(schemas['output_schema.json'],o)),'Claimed firing cannot omit event evidence ref')
o=copy.deepcopy(out);p=o['parameters'][0];p.update({'parameter_id':'P30-CONTRACT-TEST','value':'50000','unit':'IDR','registry_unit':'IDR','commodity':'STAPLE_FOOD_EQUIVALENT','per_unit':'PERSON','activation_state':'CONDITIONAL_REVIEW','valid_from':None,'valid_to':None,'valid_from_date':None,'valid_to_date':None,'date_precision':'YEAR_ONLY_ORIGINAL_EFFECTIVE_DATE_NOT_VERIFIED'});record('PARAM1','PARAMETER_METADATA_PROJECTION',not val(schemas['output_schema.json'],o),'Held monetary parameter with unknown effective date structurally representable; no final-calculation authorization implied')
o=copy.deepcopy(out);p=o['parameters'][0];p.update({'parameter_id':'P40-CONTRACT-TEST','value':None,'value_datetime':'2026-03-20T18:00:00+07:00','unit':'ISO8601_DATETIME','registry_unit':'ISO8601_DATETIME','commodity':None,'per_unit':None,'valid_from':None,'valid_from_date':'2026-03-20','date_precision':'DAY'});record('PARAM2','PARAMETER_METADATA_PROJECTION',not val(schemas['output_schema.json'],o),'Datetime parameter and day precision retain types without fabricated decimal or midnight')
o=copy.deepcopy(out);a=o['assessments'][0];a.update({'input_status':'INCOMPLETE','decision_status':'UNDETERMINED','completeness':'PARTIAL','calculations':[],'reason_codes':['BASIS_MISSING']});a['criteria'][3].update({'status':'UNKNOWN','basis':None});record('UNKNOWN1','OUTPUT_ABSENCE_REPRESENTATION',not val(schemas['output_schema.json'],o),'UNDETERMINED with calculations=[] and nullable criterion basis is structurally valid; fixture remains NOT_RUN; semantic engine not tested')
o=copy.deepcopy(out);o['assessments'][0]['calculations'][0]['raw_result']['value']=None;record('UNKNOWN2','OUTPUT_ABSENCE_REPRESENTATION',bool(val(schemas['output_schema.json'],o)),'A present final calculation measure cannot encode unknown as value=null')
# Exact paths in field registry must traverse definitions (anyOf and references allowed).
def deref(node,root):
 if '$ref' in node:return deref(root['$defs'][node['$ref'].split('/')[-1]],root)
 return node
def branches(node,root):
 node=deref(node,root)
 if 'anyOf' in node:return [b for n in node['anyOf'] for b in branches(n,root)]
 return [node]
def resolves(node,segs,root):
 if not segs:return True
 for n in branches(node,root):
  if segs[0]=='*' and n.get('type')=='array' and resolves(n['items'],segs[1:],root):return True
  if segs[0] in n.get('properties',{}) and resolves(n['properties'][segs[0]],segs[1:],root):return True
 return False
registry=load('field_registry.json');fields=registry['fields'];supplemental=registry.get('supplemental_fields',[]);bad=[]
for f in fields+supplemental:
 if f.get('location_namespace','CASE_INPUT')=='REFERENCE_REGISTRY':continue
 s=schemas['scenario_schema.json'] if f.get('location_namespace','CASE_INPUT')=='SCENARIO_REQUEST' else schemas['input_schema.json']
 for p in f['pointer_templates']:
  if not resolves(s,p.strip('/').split('/'),s):bad.append((f['field_id'],p))
record('MAP1','FIELD_PATH_MAPPING',not bad,{'fields':len(fields),'supplemental_fields':len(supplemental),'bad_paths':bad,'excluded_registry_field':['F013']})
record('MAP2','FIELD_ID_COVERAGE',set(f['field_id'] for f in fields)==set(f'F{i:03}' for i in range(1,76)),'All75source field IDs mapped once')
# Validate sample trace references, allowing declared result context links only.
for fn in ['sample_result.json','sample_alternative_result.json']:
 r=load(fn);steps={s['step_id'] for s in r['reasoning_steps']};passages={p['passage_id'] for p in r['passages']};params={p['parameter_id'] for p in r['parameters']};contexts={c['assessment_context_id'] for c in r['contexts']};errs=[]
 for s in r['reasoning_steps']:
  for k,ids,target in [('input_step_ids',s['input_step_ids'],steps),('source_passage_ids',s['source_passage_ids'],passages),('parameter_ids',s['parameter_ids'],params)]:
   errs.extend((s['step_id'],k,x) for x in ids if x not in target)
 for a in r['assessments']:
  if a['assessment_context_id'] not in contexts:errs.append(('context',a['assessment_id']))
  for x in a['reasoning_step_ids']:
   if x not in steps:errs.append(('step',x))
  for c in a['calculations']:
   errs.extend(('parameter',x) for x in c['parameter_ids'] if x not in params)
   errs.extend(('step',x) for x in c['reasoning_step_ids'] if x not in steps)
 record('REF_'+fn,'SAMPLE_REFERENCE_INTEGRITY',not errs,errs or 'References resolve within fixture')
# all legacy IDs retained, tests IDs unique, all engine statuses honest.
legacy=load('legacy_test_migration.json')['cases'];ats=load('acceptance_tests.json')['tests']
record('COVER1','LEGACY_ID_COVERAGE',set(x['case_id'] for x in legacy)==set(f'TC{i:02}' for i in range(1,115)),{'count':len(legacy)})
record('COVER2','ACCEPTANCE_ID_UNIQUENESS',len(set(x['test_id'] for x in ats))==len(ats),{'count':len(ats)})
record('LABEL1','EXECUTION_LABEL_TRUTH',all(x['execution_status']=='NOT_RUN' for x in legacy+ats) and all(x['execution_state']=='EXPECTED_NOT_RUN' for x in out['reasoning_steps']),'No acceptance/legacy case labeled engine PASS; expected sample steps NOT_RUN')
report={'report_version':'1.0','checked_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'Contract structure and artifact reference checks only; no OWL/SWRL engine, no domain legal verification, no API server or UI execution.','checks':checks,'summary':{'total':len(checks),'passed':sum(x['status']=='PASS' for x in checks),'failed':sum(x['status']=='FAIL' for x in checks),'engine_acceptance_cases_run':0,'legacy_cases_engine_run':0},'not_tested':['OWL2DL profile','Ontology consistency','SWRL execution','Semantic invariants','Domain truth','Live API','UI','Reference parameter applicability']}
(P/'contract_validation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report['summary']));
for c in checks:
 if c['status']=='FAIL':print(json.dumps(c,ensure_ascii=False))
if report['summary']['failed']:raise SystemExit(1)
